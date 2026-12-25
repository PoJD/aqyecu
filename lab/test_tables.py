"""`tables.py`: a capture's table has a row for every 0x6B4 frame, the lost
passes counted and the other frames' values set beside it."""
import os
import sys
import tempfile
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tables  # noqa: E402

IDLE = "127"            # `tel9r10spark1`: 97 s of a warm standing idle on release 10


class Lost(unittest.TestCase):
    def test_by_the_counter_and_the_clock(self):
        t = np.array([0.0, 0.010, 0.030, 0.200, 0.210, 0.540])
        counter = np.array([14, 15, 1, 2, 3, 4])        # one lost; a turn of sixteen; two turns
        lost = tables._lost(t, counter)
        self.assertEqual(lost[0], tables.LONG)
        self.assertEqual(list(lost[1:]), [0, 1, 16, 0, 32])

    def test_a_slow_pass_is_not_a_lost_one(self):
        t = np.cumsum(np.full(40, 0.012))               # 6,150 rpm: a pass of 12 ms
        self.assertEqual(float(tables._lost(t, np.arange(40) % 16)[1:].max()), 0.0)


class Held(unittest.TestCase):
    def test_the_last_heard_and_no_older_than_the_limit(self):
        got = tables._held([1.0, 2.0], [[10.0], [20.0]], np.array([0.5, 1.0, 1.4, 1.6, 2.1]), 0.5)
        self.assertTrue(np.isnan(got[0, 0]) and np.isnan(got[3, 0]))
        self.assertEqual([got[1, 0], got[2, 0], got[4, 0]], [10.0, 10.0, 20.0])

    def test_nothing_heard(self):
        self.assertTrue(np.isnan(tables._held([], np.zeros((0, 2)), np.array([1.0]), 1.0)).all())


class Capture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.path = tables.find(IDLE)
        cls.table = tables.table_of(cls.path, cls.dir.name)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_a_row_for_every_frame_of_0x6B4(self):
        with open(self.path) as fh:
            frames = sum(1 for line in fh if line.startswith("t6B48"))
        self.assertEqual(len(self.table["t"]), frames)
        self.assertEqual(set(self.table), set(tables.COLUMNS))

    def test_the_lost_passes_make_up_the_time(self):
        t, lost = self.table["t"], self.table["lost"]
        passes = (lost[1:] + 1).sum()
        self.assertAlmostEqual(passes * tables.PASS_S, t[-1] - t[0], delta=0.01 * (t[-1] - t[0]))
        self.assertLess(np.mean(lost[1:] > 0), 0.15)

    def test_a_warm_standing_idle_reads_as_one(self):
        tb = self.table
        self.assertGreater(np.mean(~np.isnan(tb["rpm"])), 0.85)
        for name, low, high in (("rpm", 700, 900), ("air", 2.2, 3.5), ("plate", 0.8, 3.0),
                                ("coolant", 80, 105), ("load", 25, 35), ("supply", 12, 15),
                                ("front", 0.0, 1.0), ("kmh", 0, 0.01), ("gear", 0, 0),    # 0x1A0 says 1 count standing
                                ("cut", 0, 0)):                                         # no overrun at a stop
            v = tb[name][~np.isnan(tb[name])]
            self.assertTrue(len(v) and low <= v.min() and v.max() <= high, (name, v.min(), v.max()))

    def test_the_table_is_kept_and_read_again(self):
        kept = os.listdir(self.dir.name)
        self.assertEqual(len(kept), 1)
        again = tables.table_of(self.path, self.dir.name)
        np.testing.assert_array_equal(again["air"], self.table["air"])

    def test_runs_cover_every_row_once(self):
        whole = tables.runs(self.table, most=3)
        self.assertEqual(whole[0][0], 0)
        self.assertEqual(whole[-1][1], len(self.table["t"]))
        for (_, b), (a, _) in zip(whole, whole[1:]):
            self.assertEqual(a, b)
        self.assertGreaterEqual(len(tables.runs(self.table)), len(whole))


class Split(unittest.TestCase):
    def test_a_release_is_the_tests_whole(self):
        train, test = tables.split(12)
        self.assertEqual(test, [133, 134, 135])
        self.assertFalse(set(train) & set(test))
        for n in train + test:
            self.assertTrue(os.path.isfile(tables.find(n)))


if __name__ == "__main__":
    unittest.main()
