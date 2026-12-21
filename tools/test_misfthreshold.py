"""misfthreshold.py: the roughness at which the ECU counts, on frames made
here (the counts given to the evaluation that caused them) and on a real
capture (`100`, set F: 3's counts all at 4 units and over)."""
import collections
import glob
import os
import unittest

import ecuframe
import misfthreshold as mt

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(os.path.dirname(HERE), "test", "fixtures")


def page0(t, batch, r1=0, r3=0, load=30, counting=True):
    return ecuframe.Row(t, 0, 0, dict(rough1=r1, rough3=r3, batch=batch, cyl=0,
                                      counting=counting, band1=True, load=load, pass_=0))


def page1(t, r4=0, r2=0):
    return ecuframe.Row(t, 1, 1, dict(rough4=r4, rough2=r2))


def page3(t, m1=0, m3=0, m4=0, m2=0):
    return ecuframe.Row(t, 3, 3, dict(misf1=m1, misf3=m3, misf4=m4, misf2=m2))


class Made(unittest.TestCase):
    def rows(self):
        # three evaluations 150 ms apart; 3 at 4.5 units on the second,
        # counted (page 3 shows it 30 ms later); then a count window ends
        return [page0(0.00, 0, r3=256), page1(0.01), page3(0.02),
                page0(0.04, 0, r3=256), page3(0.06),
                page0(0.15, 1, r3=int(4.5 * 256)), page1(0.16, r2=-3 * 256),
                page3(0.18, m3=1),
                page0(0.30, 2, r3=3 * 256 + 255), page1(0.31, r4=5 * 256),
                page3(0.34, m3=1, m4=1),
                page3(0.38, m3=0, m4=0),            # the window's end
                page0(0.45, 3, r1=6 * 256, counting=False), page3(0.48)]

    def test_one_evaluation_for_each_step_of_the_batch(self):
        ev = mt.evaluations(self.rows(), [(0.0, 800)], [(0.0, 90.0)])
        self.assertEqual([e.t for e in ev], [0.0, 0.15, 0.30, 0.45])
        self.assertEqual(ev[1].rough, {1: 0, 3: 4, 4: 0, 2: -3})
        self.assertEqual(ev[2].rough[3], 3)       # 3.996 is 3: the high byte
        self.assertTrue(ev[0].warm)
        self.assertEqual(ev[3].rough, {1: 6, 3: 0})   # no page 1 after it

    def test_a_count_goes_to_the_evaluation_that_made_it(self):
        rows = self.rows()
        ev = mt.evaluations(rows, [(0.0, 800)], [(0.0, 90.0)])
        counts = mt.rises(rows)
        self.assertEqual(counts, [(0.18, 3), (0.34, 4)])
        counted, unmatched = mt.match(ev, counts)
        self.assertEqual((counted, unmatched), ({(1, 3), (2, 4)}, 0))
        table, off = mt.tally(ev, counted)
        self.assertEqual(table[("warm", "0-1100", 24, 4)], [1, 1])
        self.assertEqual(table[("warm", "0-1100", 24, 5)], [1, 1])
        self.assertEqual(table[("warm", "0-1100", 24, 3)], [1, 0])
        self.assertEqual(table[("warm", "0-1100", 24, 1)], [9, 0])   # 1 and under
        self.assertEqual(off[6], 1)               # not counting: never in the table

    def test_the_threshold_is_the_first_unit_counted(self):
        self.assertEqual(mt.threshold({2: [500, 0], 3: [100, 1], 4: [20, 18],
                                       5: [4, 4]}), 4)
        self.assertIsNone(mt.threshold({3: [100, 40], 4: [20, 18]}))
        self.assertIsNone(mt.threshold({2: [10, 0], 3: [5, 0]}))


class OnF(unittest.TestCase):
    def test_set_fs_counts_are_3s_and_at_4_units_and_over(self):
        path = glob.glob(os.path.join(FIX, "100_*_z1.txt"))[0]
        ev, counts, counted, unmatched = mt.read(path)
        self.assertEqual(unmatched, 0)
        by = collections.Counter(c for _, c in counts)
        self.assertEqual((by[3], len(counts)), (94, 100))
        # 98 at 4 units and over; two given to a low evaluation where the
        # adapter lost the page 0 frame of the one that made them
        self.assertEqual(sum(ev[i].rough[c] >= 4 for i, c in counted), 98)
        table, _ = mt.tally(ev, counted)
        idle = {u: v for (w, rb, lb, u), v in table.items()
                if (w, rb, lb) == ("warm", "0-1100", 24)}
        self.assertEqual(mt.threshold(idle), 4)


if __name__ == "__main__":
    unittest.main()
