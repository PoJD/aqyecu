"""`burn.py`: the half turns as the network is asked of them, a condition
other, the level of each five minutes -- and the kept network held to what
the stops themselves say; `calm.py`'s knobs and counts."""
import json
import os
import sys
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import burn  # noqa: E402
import calm  # noqa: E402
import net as netlib  # noqa: E402
import strokes  # noqa: E402


def _table(n=4000, seed=2, stops=2):
    """Half turns as `strokes.py` has them: `stops` stretches of `n`, the
    four in their order, cylinder 3 a step up half way through the first."""
    rng = np.random.default_rng(seed)
    t = {name: np.zeros(n * stops, dtype=np.float32) for name in strokes.COLUMNS}
    t["capture"][:] = 200
    t["stop"] = np.repeat(np.arange(stops), n).astype(np.float32)
    t["t"] = np.arange(n * stops) * 0.0385
    t["since"] = np.tile(np.arange(n) * 0.0385, stops).astype(np.float32)
    t["cyl"] = np.tile([1, 3, 4, 2], n * stops // 4).astype(np.float32)
    t["off"] = rng.normal(0, 2.5, n * stops).astype(np.float32)
    t["step"] = rng.normal(0, 2.7, n * stops).astype(np.float32)
    t["lam"] = (2.0 * np.sin(np.arange(n * stops) / 6.0)).astype(np.float32)
    for c, v in zip((1, 2, 3, 4), (128, 131, 137, 132)):
        t[f"factor{c}"][:] = v
    t["factor3"][n // 2:n] = 138
    own = np.stack([t[f"factor{c}"] for c in (1, 2, 3, 4)], 1)
    t["factor"] = own[np.arange(n * stops), t["cyl"].astype(int) - 1]
    t["setting"][:] = 1 | 6 << 3                # the last tooth heard, the injection 30 teeth earlier
    for name in ("oil", "coolant"):
        t[name][:] = 96.0
    t["intake"][:], t["supply"][:], t["air"][:] = 30.0, 13.4, 2.8
    return t


class Features(unittest.TestCase):
    def setUp(self):
        self.table = _table()
        self.f = burn.features(self.table)
        self.at = burn.FEATURES.index

    def test_a_cylinders_fuel_is_its_own_against_the_fours_mean_and_the_images_four(self):
        x, cyl = self.f["x"], self.f["cyl"]
        self.assertTrue(np.allclose(x[4000:, self.at("rel")], 0.0))                 # the image's own four: nought
        first = x[:2000, self.at("rel")]
        self.assertTrue(np.allclose(first, 0.0))
        up = x[2000:4000, self.at("rel")]
        self.assertTrue(np.allclose(up[cyl[2000:4000] == 3], 0.75))                 # a step, less its quarter of the mean
        self.assertTrue(np.allclose(up[cyl[2000:4000] != 3], -0.25))

    def test_the_controller_where_the_fuel_was_reckoned_against_its_level(self):
        lam = self.f["x"][:, self.at("lam")]
        self.assertTrue(np.all(np.isnan(lam[:burn.FUEL_AT])) and np.all(np.isnan(lam[4000:4000 + burn.FUEL_AT])))
        raw = self.table["lam"].astype(float)
        self.assertAlmostEqual(lam[1000], raw[1000 - burn.FUEL_AT], delta=0.1)       # its level over 15 s: nought
        self.assertLess(abs(np.nanmean(lam)), 0.05)

    def test_the_setting_as_what_it_does(self):
        self.assertTrue(np.all(self.f["x"][:, self.at("tooth")] == 1.0))
        self.assertTrue(np.all(self.f["x"][:, self.at("early")] == 30.0))

    def test_a_stop_is_its_own_stretch_and_blocks(self):
        self.assertEqual(len(set(self.f["stretch"].tolist())), 2)
        self.assertEqual(len(set(self.f["block"].tolist())), 2)                      # 4,000 half turns: one block each
        long = burn.features(_table(n=20000, stops=1))
        self.assertEqual(len(set(long["block"].tolist())), 2)                        # 20,000: two (of 8,000) and a half

    def test_a_condition_other(self):
        x = burn.changed(self.f, mixture=0.5, factor={2: 2.0}, early=0.0)
        d = x - self.f["x"]
        ok = self.f["ok"]
        self.assertTrue(np.allclose(d[ok, self.at("lam")], 0.5))
        self.assertTrue(np.allclose(d[ok & (self.f["cyl"] == 2), self.at("rel")], 1.5))
        self.assertTrue(np.allclose(d[ok & (self.f["cyl"] != 2), self.at("rel")], -0.5))
        self.assertTrue(np.all(x[:, self.at("early")] == 0.0))


class Levels(unittest.TestCase):
    def test_answers_are_set_on_each_five_minutes_own_level(self):
        """Whatever the answers' own size, the spread said comes out as
        the block's measured one, and the chances sum to its count."""
        f = burn.features(_table())
        rows = f["ok"]
        for answers in ((1.0, 1.0, 1.0), (7.0, 0.001, 0.2)):
            sd, weak, fall = burn.within(answers, f, rows)
            for c in (1, 2, 3, 4):
                m = rows & (f["block"] == 0) & (f["cyl"] == c)
                self.assertAlmostEqual(float(np.sqrt(np.mean(f["off"][m] ** 2))), float(sd[m][0]), places=6)
                self.assertTrue(np.allclose(weak[m], weak[m][0]))
        # a network that knows which half turns scatter more is more likely than the level alone
        wide = rows & (f["x"][:, burn.FEATURES.index("lam")] < 0)
        f["off"] = np.where(wide, f["off"] * 1.5, f["off"])
        knows = (np.where(wide, 1.5, 1.0), np.ones(len(rows)), np.ones(len(rows)))
        a = burn.likelihood(burn.within(knows, f, rows), f, rows)[0]
        b = burn.likelihood(burn.within((1.0, 1.0, 1.0), f, rows), f, rows)[0]
        self.assertLess(a, b - 0.01)


class Kept(unittest.TestCase):
    """`burn-net.json`: the network and what it was held to."""

    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(burn.KEPT):
            raise unittest.SkipTest("no kept network")
        with open(burn.KEPT, encoding="utf-8") as fh:
            cls.kept = json.load(fh)
        cls.f = burn.features(_table())

    def test_it_is_the_network_the_code_asks(self):
        self.assertEqual(self.kept["inputs"], list(burn.FEATURES))
        model = burn.Burn.kept()
        self.assertEqual(model.net.sizes, burn.SIZES)
        self.assertEqual(model.weights(), self.kept["weights"])
        self.assertEqual(sorted(burn.Burn.left()), self.kept["learnt_from"])
        self.assertTrue(set(self.kept["learnt_from"]) <= set(strokes.captures()))

    def test_no_change_no_answer_and_richer_is_calmer(self):
        model, f = burn.Burn.kept(), self.f
        self.assertEqual(burn.ratios(model, f, f["ok"], f["x"]), (1.0, 1.0, 1.0))
        spread, weak, fall = burn.ratios(model, f, f["ok"], burn.changed(f, mixture=1.0))
        self.assertLess(weak, 0.9)
        self.assertLess(spread, 1.0)
        lean = burn.ratios(model, f, f["ok"], burn.changed(f, mixture=-1.0))
        self.assertGreater(lean[1], 1.1)

    def test_what_it_says_stands_beside_what_the_stops_say(self):
        """The controller over its level against under it, inside a stop:
        the network's answer for a per cent has the stops' own sign and
        is of their size."""
        rich = self.kept["inside"]["rich"]
        self.assertLess(rich[0][1], -3 * rich[1][1])                 # the stops: fewer weak strokes, three errors clear
        said = self.kept["learnt"]["the mixture 1 % richer"]
        self.assertLess(said[0][1], -10.0)
        self.assertGreater(said[0][1], -60.0)

    def test_on_a_capture_it_never_saw_it_knows_the_half_turns_apart(self):
        """And the first network, asked of the day's conditions too, did not."""
        score, first = self.kept["score"], self.kept["first"]
        self.assertGreater(score["gain"][1], 0.0)
        self.assertGreater(score["better_on"][1], score["captures"] // 2)
        self.assertLess(first["gain"][0], score["gain"][0])


class Teaching(unittest.TestCase):
    """`teach.py --burn`: PyTorch's."""

    def test_what_differs_inside_a_stop_is_learnt_and_handed_over(self):
        try:
            import teach
        except ImportError:
            self.skipTest("PyTorch is not installed")
        f = burn.features(_table(n=8000))
        lean = f["x"][:, burn.FEATURES.index("lam")] < 0
        f["off"] = np.where(lean, f["off"] * 1.4, f["off"])               # the lean half of the swing scatters more
        f["weak"] = (f["off"] < -8.0).astype(np.float64)
        model = teach.teach_burn(f, f["ok"], steps=200)
        self.assertEqual(model.net.sizes, burn.SIZES)
        spread, weak, _ = burn.ratios(model, f, f["ok"], burn.changed(f, mixture=3.0))
        self.assertLess(spread, 0.9)
        self.assertLess(weak, 0.8)
        # a stop's own level is not the network's: twice the scatter everywhere, the same ratios
        g = dict(f, off=f["off"] * 2.0)
        again = teach.teach_burn(g, g["ok"], steps=200)
        self.assertAlmostEqual(burn.ratios(again, g, g["ok"], burn.changed(g, mixture=3.0))[0], spread, delta=0.05)


class TheLineInTheNetworksPlace(unittest.TestCase):
    """`calm.py` asks a line in the controller since 28/12/2026 (`lab/README.md`,
    *The next round, scored*): as the twin is told a burn by it."""

    @classmethod
    def setUpClass(cls):
        import held
        cls.said = calm.Said(held.Controller((-0.02, -0.34, -0.24)), burn.features(_table()))

    def test_a_per_cent_richer_is_a_third_fewer_weak_strokes_whatever_the_cylinder(self):
        i = {v: int(np.argmin(np.abs(calm.DEV - v))) for v in (-1.0, 0.0, 1.0)}
        for c in range(4):
            self.assertAlmostEqual(self.said.weak[c, i[1.0]] / self.said.weak[c, i[0.0]], np.exp(-0.34), delta=0.03)
            self.assertAlmostEqual(self.said.weak[c, i[-1.0]] / self.said.weak[c, i[0.0]], np.exp(0.34), delta=0.03)

    def test_a_line_fitted_and_one_without_each_capture(self):
        t = _table(stops=2)
        t["capture"][: len(t["t"]) // 2] = 201
        f = burn.features(t)
        found = calm.lines(f)
        self.assertEqual(set(found), {"kept", 200, 201})
        self.assertEqual(len(found["kept"].slopes), 3)

    def test_the_kept_search_is_the_lines(self):
        import json
        with open(calm.KEPT, encoding="utf-8") as fh:
            kept = json.load(fh)
        self.assertIn("a line in the lambda controller", kept["what"])
        self.assertEqual(len(kept["rules"]), 13)
        for row in kept["rules"].values():                    # richer by a threshold or a hold: fewer weak strokes
            if row["lam"][0] > 0.1:
                self.assertLess(row["weak"][0] + row["weak"][1], 0.0)


class Search(unittest.TestCase):
    """`calm.py`: what the kept network says of a burn, as the twin is told it."""

    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(burn.KEPT):
            raise unittest.SkipTest("no kept network")
        cls.said = calm.Said(burn.Burn.kept(), burn.features(_table()))

    def test_richer_burns_are_weak_less_often_cylinder_by_cylinder(self):
        i = {v: int(np.argmin(np.abs(calm.DEV - v))) for v in (-1.0, 0.0, 1.0)}
        for c in range(4):
            self.assertGreater(self.said.weak[c, i[-1.0]], self.said.weak[c, i[0.0]])
            self.assertGreater(self.said.weak[c, i[0.0]], self.said.weak[c, i[1.0]])

    def test_reckoned_over_burns_where_the_controller_stood(self):
        cyl = np.tile([1, 3, 4, 2], 500)
        swing = np.sin(np.arange(2000) / 6.0)
        same = self.said.reckoned(cyl, swing, 0.0)
        richer = self.said.reckoned(cyl, swing + 0.3, 0.0)
        self.assertEqual(self.said.reckoned(cyl, swing + 0.3, 0.3), same)             # against its own level: nothing
        self.assertLess(richer[1], 0.97 * same[1])
        self.assertGreater(richer[1], 0.80 * same[1])

    def test_the_twins_luck_is_the_networks_answer_through_the_knobs(self):
        k = calm.Knobs.__new__(calm.Knobs)
        k.m = np.array([[0.25, 0.15], [0.3, 1.0]])
        k.inverse = np.linalg.inv(k.m)
        luck = calm.Luck(self.said, k, level=1.5)
        wider, oftener = luck(2, 1.5 + 1.0)
        i = int(np.argmin(np.abs(calm.DEV - 1.0)))
        back = np.exp(k.m @ np.log([wider, oftener]))
        self.assertAlmostEqual(float(back[1]), float(self.said.weak[1, i]), places=6)
        self.assertEqual(luck(2, 99.0), luck(2, 1.5 + calm.DEV[-1]))                  # off the grid: its end


class Knobs(unittest.TestCase):
    def test_the_pair_that_moves_both_as_asked(self):
        k = calm.Knobs.__new__(calm.Knobs)
        k.m = np.array([[0.25, 0.15], [0.3, 1.0]])
        k.inverse = np.linalg.inv(k.m)
        a, b = k.pair(np.array([1.0, 0.96]), np.array([1.0, 0.6]))
        self.assertAlmostEqual(float(a[0]), 1.0)
        self.assertAlmostEqual(float(b[0]), 1.0)
        back = k.m @ np.log([a[1], b[1]])
        self.assertTrue(np.allclose(np.exp(back), [0.96, 0.6]))

    def test_a_count_goes_to_the_deepest_half_turn_before_it(self):
        t = _table(n=4000, stops=1)
        t["off"][1000] = -14.0                   # cylinder 1's
        t["misf1"][1010:] = 1
        t["off"][np.arange(len(t["off"])) != 1000] = np.clip(t["off"][np.arange(len(t["off"])) != 1000], -5.0, 5.0)
        f = burn.features(t)
        c = calm.Counted(t, f)
        self.assertEqual(c.counts, 1.0)
        self.assertEqual(c.rate[0, np.digitize(14.0, calm.DEPTHS)], 1.0)
        self.assertEqual(c.rate[1:].sum(), 0.0)
        self.assertAlmostEqual(c.a_minute([-14.0, -3.0], [1, 1], 2.0), 0.5)


if __name__ == "__main__":
    unittest.main()
