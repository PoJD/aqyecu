"""pulls.py: the drive in half seconds -- what a row is, what counts as a
pull at full throttle, and what each cylinder was fed there."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    import numpy as np
except ImportError:                                  # the lab's own dependency
    np = None

if np is not None:
    import pulls
    import tables

SMALL = 130      # a drive of release 10's spark search: 80 s of pulls, one knock


def _table(n, **columns):
    t = {k: np.zeros(n) for k in pulls.COLUMNS}
    for c in pulls.CYLINDERS:
        t[f"factor{c}"] = np.full(n, np.nan)
    t.update({k: np.asarray(v, dtype=np.float64) for k, v in columns.items()})
    return t


@unittest.skipIf(np is None, "numpy is not installed")
class Held(unittest.TestCase):
    def test_the_mean_of_a_stretch_and_the_last_heard_where_it_holds_none(self):
        h = pulls._Held([0.0, 0.2, 0.4, 3.0], [1.0, 3.0, 5.0, 9.0])
        self.assertEqual(h.mean(0.0, 0.5), 3.0)
        self.assertEqual(h.mean(0.5, 1.0), 5.0)              # nothing in it: the last heard, 0.1 s old
        self.assertTrue(np.isnan(h.mean(2.0, 2.5)))          # and that one is too old
        self.assertEqual(h.count(0.0, 0.5), 3)
        self.assertEqual(h.low(0.0, 0.5), 1.0)


@unittest.skipIf(np is None, "numpy is not installed")
class Full(unittest.TestCase):
    def test_the_pedal_on_the_floor_a_second_and_no_fuel_cut(self):
        t = _table(5, throttle=[218, 218, 218, 150, 218], wide=[0.0, 0.5, 1.0, 0.0, 2.0], cut=[0, 0, 0, 0, 0.5])
        self.assertEqual(pulls.full(t).tolist(), [False, False, True, False, False])
        self.assertEqual(pulls.full(t, 0.0).tolist(), [True, True, True, False, False])


@unittest.skipIf(np is None, "numpy is not installed")
class Fuel(unittest.TestCase):
    def test_the_maps_before_the_factor_was_on_the_bus(self):
        t = _table(4, capture=[100, 100, 100, 116], rpm=[5000, 3500, 5000, 5000], throttle=[218, 218, 100, 218], wide=[2, 2, 0, 2])
        fed = pulls.fuel(t)
        self.assertEqual(fed[0].tolist(), [128, 128, 132, 132])     # 3 and 4 on the factory's map, 1 and 2 on 1.0
        self.assertTrue(np.isnan(fed[1]).all())                     # under the maps' last row
        self.assertTrue(np.isnan(fed[2]).all())                     # off full throttle
        self.assertEqual(fed[3].tolist(), [132, 132, 132, 132])     # release 9: all four alike

    def test_the_bus_where_it_carries_the_factor(self):
        t = _table(1, capture=[130], rpm=[5000], throttle=[218], wide=[2])
        for c, v in zip(pulls.CYLINDERS, (131, 132, 133, 134)):
            t[f"factor{c}"] = np.array([float(v)])
        self.assertEqual(pulls.fuel(t)[0].tolist(), [131, 132, 133, 134])

    def test_the_images_before_release_9_are_the_only_ones_named(self):
        named = sorted(n for r in pulls.FED for n in r)
        self.assertEqual((named[0], named[-1]), (pulls.FIRST, pulls.TEL9 - 1))


@unittest.skipIf(np is None, "numpy is not installed")
class Capture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.table = pulls.table_of(SMALL, cls.dir.name)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_every_column_and_rows_half_a_second_apart_in_one_gear(self):
        t = self.table
        self.assertEqual(set(t), set(pulls.COLUMNS))
        self.assertTrue(set(np.unique(t["gear"]).astype(int)) <= {2, 3, 4, 5})
        steps = np.diff(t["t"])
        self.assertAlmostEqual(float(steps.min()), pulls.ROW_S, places=3)
        ratio = t["rpm"] / (t["v"] * 3.6)
        want = np.array([pulls.road.RATIOS[int(g)] for g in t["gear"]])
        self.assertLess(np.abs(ratio / want - 1).max(), 0.06)

    def test_its_pulls(self):
        t = self.table
        wot = pulls.full(t)
        self.assertEqual(wot.sum() * pulls.ROW_S, 80.0)
        self.assertEqual([int(t[f"knock{c}"][wot].sum()) for c in pulls.CYLINDERS], [1, 0, 0, 0])
        self.assertTrue((t["throttle"][wot] >= pulls.FLOOR).all())
        self.assertTrue((t["load"][wot] > 100).all())
        top = wot & (t["rpm"] >= pulls.TOP_ROW)
        self.assertEqual(float(np.max(pulls.fuel(t)[top])), 132.0)      # the image's own byte, off the bus

    def test_the_two_accelerations_agree_in_a_pull(self):
        t = self.table
        wot = pulls.full(t) & (t["gear"] >= 4)
        self.assertLess(abs(float(np.mean(t["a"][wot] - t["ar"][wot]))), 0.05)

    def test_the_table_is_kept_and_read_again(self):
        kept = [n for n in os.listdir(self.dir.name) if n.endswith(f"-pulls{pulls.LAYOUT}.npz")]
        self.assertEqual(len(kept), 1)
        again = pulls.table_of(SMALL, self.dir.name)
        self.assertTrue(np.array_equal(again["rpm"], self.table["rpm"]))
        self.assertEqual(len(pulls.gather([SMALL], self.dir.name)["t"]), len(self.table["t"]))
        self.assertTrue(os.path.isfile(tables.find(SMALL)))


if __name__ == "__main__":
    unittest.main()
