"""third.py: the third round's rules on figures made up, what is frozen, and
the kept score held to its own rules."""
import json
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
    import held
    import knock
    import pull
    import pulls
    import third


@unittest.skipIf(np is None, "numpy is not installed")
class Rules(unittest.TestCase):
    def test_the_heat_wants_both_evenings_drives_and_its_own_doubt(self):
        self.assertEqual(third.heat_rule(0.5, {162: 0.4, 164: 0.6}, 0.3), "foretells")
        self.assertEqual(third.heat_rule(0.5, {162: 0.4, 164: 0.6}, 0.7), "nothing is shown")
        self.assertEqual(third.heat_rule(0.5, {162: 1.4, 164: -0.4}, 0.3), "nothing is shown")
        self.assertEqual(third.heat_rule(-0.5, {162: -0.4, 164: -0.6}, 0.3), "is against it")
        self.assertEqual(third.heat_rule(0.5, {162: 0.4}, 0.3), "too few captures")

    def test_a_learnt_idle_air_on_a_writes_word_is_fresh_while_it_was_last_heard(self):
        times, values = np.array([1.0, 2.0, 3.0]), np.array([0x7800, 0x7800, 0x7A00])
        got = third.fresh(np.array([0.5, 1.5, 2.9, 3.1, 40.0]), times, values, {0x8000, 0x7800})
        self.assertEqual(got.tolist(), [False, True, True, False, False])
        self.assertFalse(third.fresh(np.array([1.0]), np.zeros(0), np.zeros(0), {0x8000}).any())

    def test_release_18_leaves_a_word_of_its_own(self):
        self.assertEqual(third.word_values(17), {0x8000})
        self.assertEqual(third.word_values(18), {0x8000, 0x7800})
        self.assertEqual(third.word_values(None), {0x8000})


@unittest.skipIf(np is None, "numpy is not installed")
class Heat(unittest.TestCase):
    """`knock.hot()` on an evening made up."""

    def setUp(self):
        self.kept = pulls.table_of, pulls.captures
        n = 10

        def table(c, _=None):
            t = {k: np.zeros(n) for k in pulls.COLUMNS}
            t.update(t=np.arange(n) * 0.5, rpm=np.full(n, 4000.0), throttle=np.full(n, 218.0), wide=np.arange(n) * 0.5 + 0.1)
            if c == 163:
                t["rpm"][:] = 2000.0                 # an idle and an easy drive: nothing of it counts
            return t
        pulls.table_of, pulls.captures = table, lambda a, b: list(range(a, b + 1))

    def tearDown(self):
        pulls.table_of, pulls.captures = self.kept

    def test_what_the_evening_had_made_before_a_row(self):
        r = {"x": np.zeros((3, 5)), "k": np.zeros(3), "capture": np.array([162.0, 162.0, 164.0]), "t": np.array([0.0, 2.0, 1.0]),
             "oil": np.array([102.0, np.nan, 107.0]), "s": 0.5}
        h = knock.hot(r)
        self.assertEqual(h["made"].tolist(), [0.0, 2.0, 6.0])        # `162`'s five seconds and `164`'s first one
        self.assertEqual(h["x"].shape, (3, 7))
        self.assertAlmostEqual(h["x"][0, 5], -knock.MADE_AT)
        self.assertEqual(h["x"][:, 6].tolist(), [0.0, 0.0, 1.0])

    def test_an_evening_begins_with_its_first_capture(self):
        self.assertEqual(list(knock.EVENINGS), sorted(set(knock.EVENINGS)))
        self.assertIn(third.HEAT_ON[0], knock.EVENINGS)


@unittest.skipIf(np is None, "numpy is not installed")
class Frozen(unittest.TestCase):
    def test_the_captures_are_every_one_since_the_last_round(self):
        self.assertEqual(third.NEXT3[0], held.NEXT[-1] + 1)
        self.assertFalse(set(third.NEXT3) & set(third.TO_146))
        self.assertFalse(set(third.HEAT_ON) & set(third.TO_161))
        self.assertEqual(max(third.TO_146), 146)

    def test_what_is_frozen_is_what_is_kept(self):
        self.assertEqual(third.digests(), third.FROZEN)

    def test_the_rivals_are_the_lines_named(self):
        for name, (line, draws) in third.rivals().items():
            self.assertEqual(line.use, tuple(third.LINES[name][1]))
            self.assertEqual(len(line.w), 4 + len(line.use))
            self.assertEqual(len(draws), knock.DRAWS)
        self.assertGreater(third.rivals()["load"][0].slope(1), 0.0)      # more spark, more knocks
        self.assertEqual(pull.HELD[-1], 146)


@unittest.skipIf(np is None, "numpy is not installed")
class TheScore(unittest.TestCase):
    """`lab/held-third.json`: the frozen weights on `147` to `164`, its
    verdicts those of the rules on its own figures."""

    @classmethod
    def setUpClass(cls):
        with open(third.KEPT, encoding="utf-8") as fh:
            cls.kept = json.load(fh)

    def test_the_frozen_weights_and_the_captures(self):
        self.assertEqual(self.kept["frozen"], {**held.FROZEN, **held.FROZEN_DRIVE, **third.FROZEN})
        self.assertEqual(tuple(self.kept["captures"]), third.NEXT3)
        self.assertEqual(set(third.PARTS), set(self.kept) - {"what", "frozen", "captures"})

    def test_the_airs_and_the_speeds_verdicts(self):
        air, speed = self.kept["air"], self.kept["speed"]
        again = held.air_rules(air, air["rival"])["A1"]
        self.assertEqual({r: list(v) for r, v in again.items()}, air["rules"]["A1'"])
        for cell, pairs in speed["rules"].items():
            for pair, verdict in pairs.items():
                a, b = pair.split(" | ")
                self.assertEqual(list(held.gains(speed["by_capture"], speed["pooled"], a, b, cell)), verdict, (cell, pair))
        s3 = speed["S3"]
        again = held.calm_rule(speed["by_capture"], {n: v[:2] for n, v in s3["inside"].items()}, "the cell, taught running free", "nothing changes")
        self.assertEqual({k: (list(v) if isinstance(v, tuple) else v) for k, v in again.items()}, s3["rule"])

    def test_the_burns_and_the_knocks_verdicts(self):
        b = self.kept["burn"]
        again = held.burn_rules_next(b["the network"], b["doubt"], b[held.Controller.name], [str(c) for c in b["captures"]])
        self.assertEqual({k: list(v) for k, v in again.items()}, b["rules"])
        for heat in ("made", "oil"):
            h = self.kept["knock"]["heat"][heat]
            self.assertEqual(third.heat_rule(h["gain"], h["captures"], h["spread"]), h["verdict"])
        self.assertEqual(sum(self.kept["knock"]["kept"]["knocks"]), self.kept["knock"]["kept"]["k3"]["the four"]["counted"])



if __name__ == "__main__":
    unittest.main()
