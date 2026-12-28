"""`held.py`: the kept models held to captures none of them saw -- the
weights frozen, the rules as they were written before the score was read
(the audit's A019)."""
import json
import os
import sys
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import airnet  # noqa: E402
import burn  # noqa: E402
import engine  # noqa: E402
import held  # noqa: E402
import knock  # noqa: E402
import pull  # noqa: E402
import tables  # noqa: E402


class Frozen(unittest.TestCase):
    def test_the_kept_weights_are_the_frozen_ones(self):
        """A model taught again changes its digest, and `held.py` then
        scores nothing: its new captures are no longer new to it."""
        self.assertEqual(held.weights(), held.FROZEN)

    def test_another_weight_and_nothing_is_scored(self):
        was = dict(held.FROZEN)
        held.FROZEN["crank"] = "0" * 64
        try:
            with self.assertRaises(SystemExit):
                held.frozen(["air", "crank"])
            held.frozen(["air", "engine"])
        finally:
            held.FROZEN.update(was)

    def test_the_new_captures_are_no_part_of_any_teaching(self):
        taught = {n for ns in tables.RELEASES.values() for n in ns}
        self.assertFalse(set(held.NEW) & taught)
        self.assertFalse(set(held.NEW) & set(engine.TEST))
        with open(burn.KEPT, encoding="utf-8") as fh:
            import json
            self.assertFalse(set(held.NEW_BURN) & set(json.load(fh)["learnt_from"]))
        self.assertTrue(set(held.NEW_BURN) <= set(held.NEW))


def _scores(a, b, tail_a=5.0, tail_b=5.0, passes=1000):
    """Three captures: `a`'s and `b`'s medians in one cell."""
    by = {n: {"a": {"c": [p, x, 0.0]}, "b": {"c": [p, y, 0.0]}} for n, (x, y, p) in enumerate(zip(a, b, passes if isinstance(
        passes, (list, tuple)) else [passes] * len(a)))}
    return by, {"a": {"c": [0, 0.0, tail_a]}, "b": {"c": [0, 0.0, tail_b]}}


class OneModelAgainstAnother(unittest.TestCase):
    """S1."""

    def test_two_thirds_of_the_captures_and_no_worse_a_tail(self):
        self.assertEqual(held.gains(*_scores((1, 1, 3), (2, 2, 2)), "a", "b", "c"), ("gains", 2, 3))
        self.assertEqual(held.gains(*_scores((1, 3, 3), (2, 2, 2)), "a", "b", "c"), ("loses", 1, 3))

    def test_a_tail_a_tenth_worse_and_nothing_is_shown(self):
        self.assertEqual(held.gains(*_scores((1, 1, 1), (2, 2, 2), tail_a=5.4), "a", "b", "c")[0], "gains")
        self.assertEqual(held.gains(*_scores((1, 1, 1), (2, 2, 2), tail_a=5.6), "a", "b", "c")[0], "nothing shown")

    def test_a_capture_with_few_passes_has_no_voice(self):
        got = held.gains(*_scores((1, 1, 1), (2, 2, 2), passes=[1000, 1000, held.LEAST - 1]), "a", "b", "c")
        self.assertEqual(got, ("too few captures", 2, 2))

    def test_four_captures_want_three(self):
        self.assertEqual(held.gains(*_scores((1, 1, 3, 3), (2, 2, 2, 2)), "a", "b", "c")[0], "nothing shown")
        self.assertEqual(held.gains(*_scores((1, 1, 1, 3), (2, 2, 2, 2)), "a", "b", "c")[0], "gains")


class TheAir(unittest.TestCase):
    """A1 and A2."""

    def found(self, lower, voices, mine, other, small=(2.2, 2.3, 2.4), larger=(2.2, 2.2, 2.2)):
        rival, net = airnet.MapIntake.name, airnet.Air.name
        return {"lower_on": {r: {rival: [lower, voices]} for r, _, _ in airnet.REGIONS},
                "pooled": {r: {net: [9, 2.0, mine], rival: [9, 3.0, other]} for r, _, _ in airnet.REGIONS},
                "starts": {"small": list(small), "larger": list(larger)}}

    def test_all_but_one_capture_and_the_tail(self):
        self.assertEqual(held.air_rules(self.found(5, 6, 5.0, 6.0))["A1"]["idle"][0], "stands")
        self.assertEqual(held.air_rules(self.found(4, 6, 5.0, 6.0))["A1"]["idle"][0], "does not stand")
        self.assertEqual(held.air_rules(self.found(6, 6, 7.0, 6.0))["A1"]["idle"][0], "does not stand")
        self.assertEqual(held.air_rules(self.found(2, 2, 5.0, 6.0))["A1"]["idle"][0], "too few captures")

    def test_a_larger_network_has_to_beat_the_starts_own_range(self):
        self.assertEqual(held.air_rules(self.found(5, 6, 5, 6))["A2"][0], "the 41 weights stay")          # 0.1 better, 0.2 between starts
        self.assertEqual(held.air_rules(self.found(5, 6, 5, 6, larger=(2.0, 2.0, 2.0)))["A2"][0], "the larger one is taken")


class TheSpeed(unittest.TestCase):
    def setUp(self):
        self.passes = engine.WARM + 2900
        self.asked = np.ones((2, self.passes, 2), dtype=bool)
        self.kind = np.zeros((2, self.passes, 3), dtype=bool)
        self.kind[0, :, :2] = True                                   # the first run a calm standing idle, the second lively
        self.since = np.zeros((2, self.passes), dtype=np.int32)
        self.since[:, engine.WARM:] = np.arange(1, 2901)
        self.miss = np.ones((2, self.passes, 2))

    def test_a_pass_by_how_long_ago_the_speed_was_given(self):
        self.asked[:, :engine.WARM] = False
        got = held.speed_cells(self.miss, self.asked, self.kind, self.since)
        self.assertEqual([len(got[f"calm {b}"]) for b, _, _ in held.BANDS], [100, 400, 2400, 20, 100, 200])
        self.assertEqual(len(got["lively 5-30 s"]), 2400)
        self.assertEqual(len(got["air standing"]), 2900)
        self.assertEqual(len(got["calm 0-1 s A/C"]), 0)

    def test_forced_scored_and_lost(self):
        self.since[1, engine.WARM + 100:engine.WARM + 600] = 0       # five seconds in a gear
        self.asked[1, engine.WARM + 100:engine.WARM + 600, 1] = False
        self.asked[0, engine.WARM:engine.WARM + 50, 1] = False       # half a second lost by the adapter
        got = held.passes(self.asked, self.since, self.kind)
        self.assertEqual(got, {"all": 5800, "forced": 500, "scored": 5250, "lost": 50, "ac": 0})


class TheBurn(unittest.TestCase):
    """B1, B2, and the line a network has to beat."""

    def test_two_of_three_and_over_all(self):
        net = {1: [1, 1, -1], 2: [1, -1, -1], 3: [-1, 1, 1], "all": [1, -1, 1]}
        line = {1: [0, 0, 0], 2: [2, 0, 0], 3: [0, 0, 0], "all": [2, 0, 0]}
        got = held.burn_rules(net, line, [1, 2, 3])
        self.assertEqual(got["spread"], ("holds", "no more than the line"))             # over the line on one capture alone
        self.assertEqual(got["weak"], ("does not hold", "no more than the line"))       # two of three, not over all
        self.assertEqual(got["fall"], ("does not hold", "no more than the line"))       # one of three
        self.assertEqual(held.burn_rules(net, line, [1, 2])["spread"][0], "does not hold")     # three captures wanted

    def test_the_line_finds_a_slope_planted(self):
        rng = np.random.default_rng(4)
        n = 60000
        lam = rng.normal(0.0, 0.5, n)
        x = np.zeros((n, len(burn.FEATURES)))
        x[:, burn.FEATURES.index("lam")] = lam
        f = {"x": x, "off": rng.normal(0.0, 2.0 * np.exp(-0.1 * lam)), "cyl": 1 + np.arange(n) % 4, "block": np.arange(n) // 6000,
             "capture": np.full(n, 7), "weak": (rng.random(n) < 0.05 * np.exp(-0.4 * lam)).astype(float),
             "fall": (rng.random(n) < 0.05).astype(float)}
        got = held.Controller.fitted(f, np.ones(n, dtype=bool)).slopes
        self.assertAlmostEqual(got[0], -0.1, delta=0.02)
        self.assertAlmostEqual(got[1], -0.4, delta=0.15)
        self.assertAlmostEqual(got[2], 0.0, delta=0.15)
        gain = held.burn_gain(f, held.Controller(got), np.ones(n, dtype=bool), [7])
        self.assertGreater(gain[7][0], 0.5)                                    # it is likelier than no condition known
        self.assertEqual(gain[7], gain["all"])


class ToldApart(unittest.TestCase):
    def test_one_stands_and_the_other_does_not(self):
        far, apart = held.told_apart(0.08, 0.06, {"crossings": 0.07, "twin": 0.53})
        self.assertEqual(apart, [("crossings", "twin")])
        self.assertLess(far["crossings"], 1.0)

    def test_two_rivals_a_hair_apart_are_not_told_apart(self):
        """Both two errors off, on either side of the line: nothing is said."""
        _, apart = held.told_apart(39.0, 20.0, {"the network": -2.0, "no network": 0.0})
        self.assertEqual(apart, [])

    def test_both_inside(self):
        self.assertEqual(held.told_apart(1.0, 2.0, {"a": 0.0, "b": 1.5})[1], [])


class TheNextRoundsRules(unittest.TestCase):
    """A1', S3 and B1', as `lab/README.md` wrote them before a capture
    after `142` was read."""

    def test_a1_has_the_map_read_between_its_points_for_a_rival(self):
        rival, net = airnet.MapLines.name, airnet.Air.name
        found = {"lower_on": {r: {rival: [3, 4]} for r, _, _ in airnet.REGIONS},
                 "pooled": {r: {net: [9, 2.0, 5.0], rival: [9, 3.0, 6.0]} for r, _, _ in airnet.REGIONS}}
        self.assertEqual(held.air_rules(found, rival)["A1"]["idle"][0], "stands")
        found["lower_on"]["idle"][rival] = [2, 4]
        self.assertEqual(held.air_rules(found, rival)["A1"]["idle"][0], "does not stand")
        self.assertNotIn("A2", held.air_rules(found, rival))             # settled: the 41 weights stay

    def by(self, cell, nothing):
        return {n: {"cell": {held.S3_CELL: [900, c, 9.0]}, "nothing": {held.S3_CELL: [900, o, 9.0]}}
                for n, (c, o) in enumerate(zip(cell, nothing), 1)}

    def test_s3_within_twice_nothing_changes_where_it_was_shown(self):
        inside = {1: [900, 1.0], 2: [900, 0.95], 3: [900, 0.2]}
        got = held.calm_rule(self.by((1.5, 1.6, 8.0), (0.8, 0.8, 0.8)), inside, "cell", "nothing")
        self.assertEqual(got["S3"], "holds")                             # the third is hot and not asked
        self.assertEqual(got[1][0], "within")
        self.assertTrue(got[3][0].startswith("not asked"))
        got = held.calm_rule(self.by((1.5, 1.7, 8.0), (0.8, 0.8, 0.8)), inside, "cell", "nothing")
        self.assertEqual((got["S3"], got[2][0]), ("does not hold", "over"))

    def test_s3_is_not_asked_with_no_capture_inside(self):
        got = held.calm_rule(self.by((9.0,), (0.8,)), {1: [900, 0.5]}, "cell", "nothing")
        self.assertEqual(got["S3"], "not asked")
        got = held.calm_rule(self.by((9.0,), (0.8,)), {1: [200, 1.0]}, "cell", "nothing")
        self.assertEqual((got["S3"], got[1][0]), ("not asked", "too few passes"))

    def test_b1_wants_a_gain_over_its_own_doubt(self):
        net = {1: [0.4, 0.01, 0.3], 2: [0.5, 0.02, -0.1], 3: [-0.1, 0.01, 0.3], "all": [0.3, 0.01, 0.2]}
        doubt = {c: [0.2, 0.03, 0.1] for c in net}
        line = {c: [0.0, 0.0, 0.5] for c in net}
        got = held.burn_rules_next(net, doubt, line, [1, 2, 3])
        self.assertEqual(got["spread"], ("holds", "worth its weights"))
        self.assertEqual(got["weak"][0], "does not hold")                # over nought, inside its doubt: no finding
        self.assertEqual(got["fall"], ("holds", "no more than the line"))
        self.assertEqual(held.burn_rules_next(net, doubt, line, [1, 2])["spread"][0], "too few captures")

    def test_the_captures_are_every_one_after_142_with_an_engine_running(self):
        self.assertEqual(held.NEXT, (143, 144, 145, 146))
        self.assertFalse(set(held.NEXT) & set(held.NEW))
        with open(burn.KEPT, encoding="utf-8") as fh:
            self.assertFalse(set(held.NEXT) & set(json.load(fh)["learnt_from"]))
        self.assertFalse(set(held.NEXT) & set(engine.learnt_from()))


class TheScore(unittest.TestCase):
    """`lab/held.json`: the score of the weights as frozen, on the captures
    named, and its verdicts those of the rules on its own figures."""

    @classmethod
    def setUpClass(cls):
        with open(held.KEPT, encoding="utf-8") as fh:
            cls.kept = json.load(fh)

    def test_it_is_the_frozen_weights_score_on_the_captures_named(self):
        k = self.kept
        self.assertEqual(k["frozen"], held.FROZEN)
        self.assertEqual(k["frozen"], held.weights())
        self.assertEqual(tuple(k["air"]["captures"]), held.NEW)
        self.assertEqual(tuple(k["speed"]["captures"]), held.NEW)
        self.assertEqual(tuple(k["burn"]["captures"]), held.NEW_BURN)
        self.assertEqual(k["order"]["capture"], held.ORDER)

    def test_the_airs_verdicts_are_the_rules_on_its_figures(self):
        air = self.kept["air"]
        again = held.air_rules(air)
        self.assertEqual({r: list(v) for r, v in again["A1"].items()}, air["rules"]["A1"])
        self.assertEqual(list(again["A2"]), air["rules"]["A2"])

    def test_the_speeds_verdicts_are_the_rules_on_its_figures(self):
        speed = self.kept["speed"]
        for cell, pairs in speed["rules"].items():
            for pair, verdict in pairs.items():
                a, b = pair.split(" | ")
                self.assertEqual(list(held.gains(speed["by_capture"], speed["pooled"], a, b, cell)), verdict, (cell, pair))

    def test_the_burns_verdicts_are_the_rules_on_its_figures(self):
        b = self.kept["burn"]
        again = held.burn_rules(b["the network"], b["a line in the controller alone"], [str(c) for c in b["captures"]])
        self.assertEqual({k: list(v) for k, v in again.items()}, b["rules"])

    def test_the_touches_verdict(self):
        t = self.kept["touch"]
        miss = t["peak_miss_pct"]
        hybrid = miss["the crank's law, the burn learnt"]
        holds = t["touches"] >= held.TOUCHES and all(hybrid < v for k, v in miss.items() if k != "the crank's law, the burn learnt")
        self.assertEqual(t["S2"], "holds" if holds else "does not hold")

    def test_what_was_read_after_the_score_says_so_and_decides_nothing(self):
        late = self.kept["air"]["after_the_score"]
        self.assertIn("no part of rule A1", late["what"])
        self.assertEqual(late["rival"], airnet.MapLines.name)
        self.assertNotIn(airnet.MapLines.name, self.kept["air"]["pooled"]["all"])
        self.assertNotIn(airnet.MapLines.name, json.dumps(self.kept["air"]["rules"]))


class TheNextScore(unittest.TestCase):
    """`lab/held-next.json`: the frozen weights on the captures after `142`,
    its verdicts those of the rules on its own figures."""

    @classmethod
    def setUpClass(cls):
        with open(held.KEPT_NEXT, encoding="utf-8") as fh:
            cls.kept = json.load(fh)

    def test_it_is_the_frozen_weights_score_on_the_captures_named(self):
        k = self.kept
        self.assertEqual(k["frozen"], held.FROZEN)
        self.assertEqual(k["frozen"], held.weights())
        self.assertEqual(tuple(k["captures"]), held.NEXT)
        self.assertEqual(tuple(k["air"]["captures"]) if "captures" in k["air"] else held.NEXT, held.NEXT)
        self.assertEqual(tuple(k["speed"]["captures"]), held.NEXT)
        self.assertTrue(set(k["burn"]["captures"]) <= set(held.NEXT))

    def test_the_airs_rival_is_the_map_read_between_its_points(self):
        air = self.kept["air"]
        self.assertEqual(air["rival"], airnet.MapLines.name)
        again = held.air_rules(air, air["rival"])["A1"]
        self.assertEqual({r: list(v) for r, v in again.items()}, air["rules"]["A1'"])

    def test_the_speeds_verdicts_are_the_rules_on_its_figures(self):
        speed = self.kept["speed"]
        for cell, pairs in speed["rules"].items():
            for pair, verdict in pairs.items():
                a, b = pair.split(" | ")
                self.assertEqual(list(held.gains(speed["by_capture"], speed["pooled"], a, b, cell)), verdict, (cell, pair))
        s3 = speed["S3"]
        again = held.calm_rule(speed["by_capture"], s3["inside"], "the cell, taught running free", "nothing changes")
        self.assertEqual({k: (list(v) if isinstance(v, tuple) else v) for k, v in again.items()}, s3["rule"])

    def test_the_burns_verdicts_are_the_rules_on_its_figures(self):
        b = self.kept["burn"]
        again = held.burn_rules_next(b["the network"], b["doubt"], b[held.Controller.name], [str(c) for c in b["captures"]])
        self.assertEqual({k: list(v) for k, v in again.items()}, b["rules"])

    def test_the_touches_verdict(self):
        t = self.kept["touch"]
        miss = t["peak_miss_pct"]
        hybrid = miss["the crank's law, the burn learnt"]
        holds = t["touches"] >= held.TOUCHES and all(hybrid < v for k, v in miss.items() if k != "the crank's law, the burn learnt")
        self.assertEqual(t["S2"], "holds" if holds else "does not hold")


class Drive(unittest.TestCase):
    """Step 7's rules, on figures made up."""

    def test_the_kept_weights_are_the_frozen_ones(self):
        self.assertEqual(held.weights_drive(), held.FROZEN_DRIVE)
        self.assertEqual(held.DRIVE, pull.HELD)
        self.assertFalse(set(held.DRIVE) & set(pull.TAUGHT))

    def test_another_weight_and_nothing_is_scored(self):
        was = dict(held.FROZEN_DRIVE)
        held.FROZEN_DRIVE["knock"] = "0" * 64
        try:
            with self.assertRaises(SystemExit):
                held.frozen_drive(["knock"])
            held.frozen_drive(["pull"])
        finally:
            held.FROZEN_DRIVE.update(was)

    def test_p1_two_thirds_of_the_captures_and_no_worse_a_tail(self):
        a = {c: np.array([4.0, 5.0, 6.0]) for c in (1, 2, 3)}
        b = {c: np.array([8.0, 9.0, 10.0]) for c in (1, 2, 3)}
        self.assertEqual(held.pull_gains({"a": a, "b": b}, "a", "b"), ("gains", 3, 3))
        self.assertEqual(held.pull_gains({"a": a, "b": b}, "b", "a"), ("loses", 0, 3))
        wild = dict(a)
        wild[3] = np.array([4.0, 5.0, 40.0, 40.0])           # the lower median still, and a tail far over
        self.assertEqual(held.pull_gains({"a": wild, "b": b}, "a", "b")[0], "nothing shown")
        two = {"a": {1: a[1], 2: a[2]}, "b": {1: b[1], 2: b[2]}}
        self.assertEqual(held.pull_gains(two, "a", "b")[0], "too few captures")

    def test_p2_the_top(self):
        self.assertEqual(held.top_rule([1.0, -2.0, 3.0, -1.0, 0.5, -0.5])[0], "holds the top")
        self.assertEqual(held.top_rule([12.0, 14.0, 11.0, 13.0, 15.0])[0], "misses the top")
        self.assertEqual(held.top_rule([30.0, -12.0, 25.0, -8.0, 20.0])[0], "nothing shown")      # 11 Nm off, and as unsure
        self.assertEqual(held.top_rule([1.0, 2.0])[0], "too few pulls")

    def test_p3_a_pull_let_go(self):
        self.assertEqual(held.go_rule([0.05, -0.08, 0.02] * 4)[0], "foretells a pull")
        self.assertEqual(held.go_rule([0.15, -0.18, 0.12] * 4)[0], "does not")
        self.assertEqual(held.go_rule([0.01] * 9)[0], "too few pulls")

    def test_k1_over_all_and_on_two_thirds(self):
        self.assertEqual(held.knock_gains(1.0, {1: 0.5, 2: 0.2, 3: -0.1}), ("holds", 2, 3))
        self.assertEqual(held.knock_gains(-0.1, {1: 0.5, 2: 0.2, 3: -3.0})[0], "does not hold")
        self.assertEqual(held.knock_gains(1.0, {1: 0.5, 2: -0.2, 3: -0.1})[0], "does not hold")
        self.assertEqual(held.knock_gains(1.0, {1: 0.5, 2: 0.2})[0], "too few captures")

    def test_k3_inside_nine_tenths_of_what_was_foretold(self):
        fits = np.full(50, 10.0)
        self.assertTrue(held.count_inside(10, fits)[0])
        self.assertTrue(held.count_inside(6, fits)[0])       # so few or fewer one time in eight
        self.assertFalse(held.count_inside(3, fits)[0])
        self.assertFalse(held.count_inside(20, fits)[0])
        wide = np.concatenate([np.full(25, 4.0), np.full(25, 25.0)])              # the fits themselves apart
        self.assertTrue(held.count_inside(20, wide)[0])
        self.assertTrue(held.count_inside(0, np.full(5, 0.5))[0])
        few, many = held.count_inside(10, fits)[1:]
        self.assertAlmostEqual(few + many - 1.0, float(np.exp(-10.0) * 10.0 ** 10 / 3628800), places=9)


class DriveScore(unittest.TestCase):
    """`lab/held-drive.json`: step 7's score, as the rules read its figures."""

    @classmethod
    def setUpClass(cls):
        with open(held.KEPT_DRIVE, encoding="utf-8") as fh:
            cls.kept = json.load(fh)

    def test_it_is_the_frozen_weights_score_on_the_captures_named(self):
        k = self.kept
        self.assertEqual(k["frozen"], held.FROZEN_DRIVE)
        self.assertEqual(k["frozen"], held.weights_drive())
        self.assertEqual(tuple(k["pull"]["captures"]), held.DRIVE)
        self.assertEqual(tuple(k["knock"]["captures"]), held.DRIVE)

    def test_the_knocks_verdicts_are_the_rules_on_its_figures(self):
        k = self.kept["knock"]
        for rule, rival in (("k1", "rate"), ("k2", "table")):
            voices = {int(c): v for c, v in k["gain"][rival]["captures"].items()}
            self.assertEqual(list(held.knock_gains(k["gain"][rival]["all"], voices)), k[rule])
        self.assertEqual(sum(k["knocks"]), k["k3"]["the four"]["counted"])
        for name, cell in k["k3"].items():
            edge = (1.0 - held.INSIDE) / 2.0
            self.assertEqual(cell["inside"], cell["few"] >= edge and cell["many"] >= edge, name)
            self.assertLessEqual(cell["low"], cell["high"])

    def test_the_pulls_verdicts(self):
        p = self.kept["pull"]
        self.assertEqual(set(p["models"]), {"the ECU's own figure", "step 4's law", "the curve", "the network"})
        for name, (verdict, mean, err, n) in p["p2"].items():
            if n >= held.TOP_PULLS:
                want = "misses the top" if abs(mean) > 2 * err else "holds the top" if abs(mean) <= held.TOP_NM else "nothing shown"
                self.assertEqual(verdict, want, name)
        verdict, median, n = p["p3"]
        self.assertEqual(verdict, "foretells a pull" if median <= held.GO_SHARE else "does not")
        self.assertGreaterEqual(n, held.GO_PULLS)

    def test_what_was_read_after_the_score_says_so_and_decides_nothing(self):
        late = self.kept["knock"]["after_the_score"]
        self.assertIn("no part of rules K1 to K3", late["what"])
        self.assertEqual(tuple(late["use"]), knock.LOAD_USE)
        self.assertNotEqual(tuple(late["use"]), knock.USE)


if __name__ == "__main__":
    unittest.main()
