"""`strokes.py`: a row a warm standing half turn, with what the ECU said
round it -- on a capture of the corpus."""
import os
import sys
import tempfile
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strokes  # noqa: E402
import tables  # noqa: E402


class Mean(unittest.TestCase):
    def test_a_window_with_nothing_heard_in_it_is_not_known(self):
        t, v = np.array([0.0, 1.0, 2.0, 3.0]), np.array([10.0, 20.0, 30.0, 40.0])
        got = strokes._mean(t, v, np.array([0.5, 2.5, 5.0]), np.array([2.5, 3.5, 6.0]))
        self.assertAlmostEqual(got[0], 25.0)
        self.assertAlmostEqual(got[1], 40.0)
        self.assertTrue(np.isnan(got[2]))

    def test_a_column_some_half_turns_before_stays_inside_its_stop(self):
        table = {"capture": np.array([1, 1, 1, 1, 1, 1]), "stop": np.array([0, 0, 0, 1, 1, 1]),
                 "lam": np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])}
        got = strokes.lagged(table, "lam", 1)
        self.assertTrue(np.isnan(got[0]) and np.isnan(got[3]))
        self.assertEqual(got[[1, 2, 4, 5]].tolist(), [1.0, 2.0, 4.0, 5.0])


class Capture(unittest.TestCase):
    """`126`: release 10, a warm stop of two minutes."""

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            cls.table = strokes.table_of(tables.find(126), d)

    def test_every_column_a_row_a_half_turn(self):
        self.assertEqual(set(self.table), set(strokes.COLUMNS))
        n = len(self.table["t"])
        self.assertGreater(n, 3000)
        self.assertTrue(all(len(v) == n for v in self.table.values()))
        self.assertTrue(np.all(np.diff(self.table["t"]) > 0))

    def test_the_four_fire_in_their_order(self):
        cyl = self.table["cyl"].astype(int)
        self.assertEqual(set(cyl.tolist()), {1, 2, 3, 4})
        after = {1: 3, 3: 4, 4: 2, 2: 1}
        self.assertGreater(np.mean([after[a] == b for a, b in zip(cyl, cyl[1:])]), 0.99)

    def test_it_is_a_warm_idle_that_the_ecu_spoke_of(self):
        t = self.table
        self.assertTrue(700 < np.nanmedian(t["rpm"]) < 900)
        self.assertTrue(120 < np.nanmedian(t["factor"]) < 142)
        self.assertGreater(np.nanmin(t["oil"]), 89)
        self.assertLess(np.mean(np.isnan(t["lam"])), 0.02)
        self.assertLess(abs(np.nanmean(t["lam"])), 3.0)
        # a cylinder's own factor is the one of the four that is its
        own = np.stack([t[f"factor{c}"] for c in (1, 2, 3, 4)], 1)[np.arange(len(t["t"])), t["cyl"].astype(int) - 1]
        known = ~np.isnan(own)
        self.assertTrue(np.array_equal(own[known], t["factor"][known]))

    def test_what_no_forecast_has_is_idletwins(self):
        off = self.table["off"]
        self.assertTrue(1.5 < np.nanstd(off) < 4.0)
        self.assertLess(abs(np.nanmean(off)), 0.2)


class Release13(unittest.TestCase):
    """`142`: the ECU's order of release 13's own idle against `rich550`,
    whose setting has the seventh bit."""

    def test_the_setting_keeps_its_seventh_bit(self):
        with tempfile.TemporaryDirectory() as d:
            table = strokes.table_of(tables.find(142), d)
        known = table["setting"][~np.isnan(table["setting"])].astype(int)
        self.assertEqual(sorted(set(known.tolist())), [49, 117])
        self.assertEqual(117 & 63, 53)                     # what a mask of six bits made of it
        self.assertTrue(np.all(table["order"][~np.isnan(table["order"])] <= 1))


if __name__ == "__main__":
    unittest.main()
