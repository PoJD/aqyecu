"""light.py: drives made up with a known price of cylinder 4's fuel, and the price given back."""
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    import numpy as np
except ImportError:                                  # the lab's own dependency
    np = None

if np is not None:
    import light

FED = {"releases 1-10": (0, 0, 3, 3), "releases 11-12": (3, 2, 2, -1), "releases 13-20": (1, 2, 2, 1),
       "release 21 on": (1, 2, 2, 4)}
LEAN, RATE = -0.12, -0.45            # 4's roughness and the log of its counts, a step of its fuel less the mean


def _drives(captures=(97, 98, 99, 101, 132, 136, 137, 138, 140, 144, 166, 168, 169, 170, 171, 172), minutes=6, seed=3):
    rng = np.random.default_rng(seed)
    parts = {k: [] for k in light.KINDS}
    for n in captures:
        fed = np.array(FED[light.group(n)], dtype=float)
        rel = fed - fed.mean()

        def state(t, a6, rpm, lam):
            k = len(t)
            s = np.stack([rpm, a6, np.full(k, 15.0), 28 + rng.normal(0, 1, k), lam, np.full(k, 5.0), np.ones(k),
                          np.full(k, 9.0), np.ones(k)], axis=1)
            return np.concatenate([s, np.tile(fed, (k, 1))], axis=1)

        def road(t):
            return 41 + 6 * np.sin(t / 17), 2250 + 300 * np.sin(t / 41)
        t = np.arange(0, 60 * minutes, light.GRID_S)
        a6, rpm = road(t)
        a6 = np.where(t > 40 * minutes, 60.0, a6)            # the last third at the next load
        parts["grid"].append((n, np.c_[t, state(t, a6, rpm, rng.normal(0.3, 1.0, len(t)))]))
        te = np.arange(0, 40 * minutes, 0.05)
        a6, rpm = road(te)
        s = state(te, a6, rpm, np.zeros(len(te)))
        for c in light.CYLINDERS:
            level = (-0.3, -0.7, 0.1, 0.95)[c - 1] + LEAN * rel[c - 1]
            parts["evals"].append((n, np.c_[te, np.full(len(te), c), level + rng.normal(0, 0.7, len(te)), s]))
        tc = np.sort(rng.uniform(0, 40 * minutes, rng.poisson(8 * np.exp(RATE * rel[3]))))
        a6, rpm = road(tc)
        parts["counts"].append((n, np.c_[tc, np.full(len(tc), 4), state(tc, a6, rpm, np.zeros(len(tc)))]))
    got = {}
    for kind, own in light.KINDS.items():
        a = np.concatenate([p for _, p in parts[kind]])
        got[kind] = {name: a[:, i] for i, name in enumerate(own + light.STATE)}
        got[kind]["capture"] = np.concatenate([np.full(len(p), n) for n, p in parts[kind]])
    return got


@unittest.skipIf(np is None, "numpy")
class TestLight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = _drives()

    def test_the_groups(self):
        self.assertEqual([light.group(n) for n in (97, 120, 121, 122, 130, 131, 138, 139, 168, 169)],
                         ["releases 1-10"] * 2 + ["the search over CAN", "releases 1-10", "the search over CAN"]
                         + ["releases 11-12"] * 2 + ["releases 13-20"] * 2 + ["release 21 on"])

    def test_what_the_loop_leaves_of_a_step(self):
        self.assertAlmostEqual(light.given(2).sum(), 0.0)
        self.assertAlmostEqual(light.given(2)[3], 1.5)
        f = np.array([[1.0, 2.0, 2.0, 1.0]])
        more = f + np.array([[0, 0, 0, 2.0]])
        np.testing.assert_allclose(light.over_mean(more) - light.over_mean(f), light.given(2)[None])

    def test_no_shift_of_the_lambda_is_read_where_there_is_none(self):
        for name, n, _, _, _, d, error, _, mean, _ in light.lam(self.got):
            self.assertEqual(n, 4)
            self.assertLess(abs(d), 0.1, name)
            self.assertLess(error, 0.1)
            self.assertAlmostEqual(mean, 2.25 if name == "release 21 on" else 1.5)

    def test_the_dose_by_group(self):
        rows = {r[0]: r for r in light.dose(self.got)}
        self.assertAlmostEqual(rows["releases 11-12"][3], -2.5)
        self.assertAlmostEqual(rows["releases 11-12"][4], 0.95 - 2.5 * LEAN, delta=0.03)
        self.assertGreater(rows["releases 11-12"][6][3], rows["releases 1-10"][6][3])
        self.assertEqual(rows["release 21 on"][6][:3], [0, 0, 0])

    def test_the_rate_of_the_counts(self):
        _, slope, drawn = light.rates(self.got, draws=8)["counted by the ECU, a minute"]
        self.assertAlmostEqual(slope, RATE, delta=0.15)
        self.assertEqual(len(drawn), 8)
        self.assertAlmostEqual(light.ratio(-0.5, 2), np.exp(-0.75))

    def test_the_line_and_the_network_find_the_price_of_a_step(self):
        x, y, cap, cyl = light.seconds(self.got)
        now = np.array([light.group(c) == "releases 13-20" for c in cap])      # two steps more stay inside what was driven
        line = light.Line(x, y)
        self.assertAlmostEqual(line.slope, LEAN, delta=0.01)
        for model in (line, light.Several(x, y, 2)):
            d = light.more(model, x[now], cyl[now], 2)
            self.assertAlmostEqual(d[3], 1.5 * LEAN, delta=0.03)
            np.testing.assert_allclose(d[:3], -0.5 * LEAN, atol=0.03)

    def test_a_capture_never_seen(self):
        missed = light.held(*light.seconds(self.got), folds=3)
        self.assertLess(max(missed["a line"]), 0.05)
        self.assertGreater(missed["its mean"][3], 0.1)

    def test_the_words(self):
        out = io.StringIO()
        light.report_lam(self.got, out)
        light.report_dose(self.got, out)
        self.assertIn("release 21 on", out.getvalue())


if __name__ == "__main__":
    unittest.main()
