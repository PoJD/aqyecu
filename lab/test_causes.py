"""causes.py: an order nobody answered put on a window, and the rules."""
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
    import causes
    import crank


def idle(n=6, length=400, rpm=790.0):
    x = np.zeros((n, length, len(causes._X)))
    x[:, :, causes.SPARK], x[:, :, causes.PLATE], x[:, :, causes.LPLATE] = 8.4, 2.6, np.log(2.6)
    x[:, :, crank.COOLANT] = 95.0
    y = np.zeros((n, length + 1, 2))
    y[..., 0], y[..., 1] = np.log(2.76), np.log(rpm)
    steady = np.stack([x[:, :, causes.PLATE], np.full((n, length), 30.0)], 2)
    return {"x": x, "y": y, "steady": steady, "closed": np.zeros((n, length + 1), dtype=bool)}


@unittest.skipIf(np is None, "numpy is not installed")
class Simulated(unittest.TestCase):
    def test_an_earlier_spark_puts_the_speed_up_and_the_recording_stays_before_it(self):
        w, rng = idle(), np.random.default_rng(3)
        got, good = causes.simulated(w, crank.Crank.kept(), rng)
        self.assertTrue(good.all())
        self.assertTrue(np.array_equal(got["y"][:, :51], w["y"][:, :51]))
        spark = got["x"][:, :, causes.SPARK] - 8.4
        plate = got["steady"][:, :, 0] - 2.6
        only = [k for k in range(len(spark)) if np.abs(spark[k]).max() > 1 and np.abs(plate[k]).max() == 0]
        self.assertTrue(only)
        for k in only:
            at = int(np.flatnonzero(spark[k])[0])
            gained = got["y"][k, at + 40, 1] - w["y"][k, at + 40, 1]
            self.assertGreater(gained * spark[k, at], 0)

    def test_nothing_is_moved_behind_a_closed_driveline(self):
        w = idle(40)
        w["closed"][:, 100:] = True
        spark, plate = causes.moved(w, np.random.default_rng(1), 50)
        self.assertEqual(float(np.abs(spark[:, 100:]).max() + np.abs(plate[:, 100:]).max()), 0.0)


@unittest.skipIf(np is None, "numpy is not installed")
class Rules(unittest.TestCase):
    def test_c1(self):
        ok = {"up_1s": 1.0, "up_share": 0.95, "rpm_6s": 28.0}
        self.assertEqual(causes.cause(ok), "holds")
        for bad in ({"rpm_6s": -20.0}, {"rpm_6s": 60.0}, {"up_1s": 0.5}, {"up_share": 0.8}):
            self.assertEqual(causes.cause(dict(ok, **bad)), "does not hold")

    def test_c2(self):
        kept = {("speed", "calm", 0): (0.5, 1, 9), ("speed", "lively", 500): (20.0, 1, 9), ("air", "moving"): (2.0, 1, 9)}
        self.assertEqual(causes.price({**kept, ("speed", "calm", 0): (0.6, 1, 9), ("speed", "lively", 500): (21.9, 1, 9)}, kept)[0], "holds")
        self.assertEqual(causes.price({**kept, ("speed", "lively", 500): (22.5, 1, 9)}, kept)[1], ["lively 500"])

    def test_no_capture_tested_is_learnt_from(self):
        import engine
        self.assertFalse(set(causes.TESTED) & (set(engine.learnt_from()) | set(causes.ORDERED)))

    def test_the_kept_verdicts_are_the_rules_on_the_kept_figures(self):
        import json
        import engine
        with open(causes.KEPT, encoding="utf-8") as fh:
            kept = json.load(fh)
        ways = kept["ways"]
        self.assertEqual(set(ways), {"kept", *causes.WAYS})
        for n in causes.WAYS:
            self.assertEqual(causes.cause(ways[n]["nudge"]["spark"]), ways[n]["C1"])
            self.assertEqual(causes.price(engine.from_rows(ways[n]["score"]), engine.from_rows(ways["kept"]["score"]))[0], ways[n]["C2"])
            self.assertEqual(all(v[0] != "loses" for v in ways[n]["C3"].values()), ways[n]["C3_holds"])


if __name__ == "__main__":
    unittest.main()
