"""cammark.py: cylinder 4's stroke from the timing of 0x280's frames."""
import os
import random
import unittest

import cammark
import cylscan

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "..", "test", "fixtures")


def synthetic(late_slot, late_ms, n=2400, seed=3):
    """`spans()`'s list for strokes whose span is 19.2 ms with the
    adapter's whole milliseconds and the captures' scatter (1.35 ms),
    `late_ms` more in one slot."""
    rnd = random.Random(seed)
    return [(i, float(round(19.2 + rnd.gauss(0.0, 1.35)
                            + (late_ms if i % 4 == late_slot else 0.0))))
            for i in range(2, n)]


class Synthetic(unittest.TestCase):
    def test_the_late_slot_is_found_wherever_it_is(self):
        for slot in range(4):
            got, margin, means = cammark.mark(synthetic(slot, 0.9))
            self.assertEqual(got, slot)
            self.assertGreaterEqual(margin, cammark.NAMED_MS)
            self.assertAlmostEqual(means[slot] - 19.2, 0.9, delta=0.35)

    def test_no_late_slot_is_not_a_name(self):
        _, margin, _ = cammark.mark(synthetic(0, 0.0))
        self.assertLess(margin, cammark.NAMED_MS)

    def test_too_few_spans_are_not_read(self):
        self.assertEqual(cammark.mark(synthetic(1, 0.9, n=40))[0], None)

    def test_the_converters_rounds_find_it_and_say_when(self):
        for slot in range(4):
            got, strokes = cammark.rounds(synthetic(slot, 0.9))
            self.assertEqual(got, slot)
            self.assertLess(strokes, 1100)
        for seed in range(20):       # no mark: no name, however long
            self.assertEqual(cammark.rounds(synthetic(0, 0.0, n=40000,
                                                      seed=seed)),
                             (None, None))

    def test_the_late_slot_is_the_marks_cylinder(self):
        run = cylscan.Run.__new__(cylscan.Run)
        for slot in range(4):
            run.slot2 = cammark.slot2_of(slot)
            self.assertEqual(run.cyl(slot), cammark.MARK_CYLINDER)


class OnTheCaptures(unittest.TestCase):
    def runs(self, name):
        data = cylscan.read(os.path.join(FIX, name))
        return [(run, cammark.mark(cammark.spans(data, run)))
                for run in cylscan.idle_runs(data)]

    def test_20_the_rule_and_the_mark_agree(self):
        (run, (slot, margin, _)), = self.runs("20_postfix_final_z1.txt")
        self.assertTrue(run.named)
        self.assertEqual(cammark.slot2_of(slot), run.slot2)
        self.assertGreater(margin, 0.7)

    def test_87_block_202_and_the_mark_agree_and_every_stop_is_named(self):
        """The stop 202 names holds the same cylinders by the mark, and the
        four short stops no rule names (an image that moves the fuel
        between cylinders) are named by it."""
        runs = self.runs("87_wot3_z1.txt")
        by_202 = [(r, m) for r, m in runs if r.by_202]
        self.assertEqual(len(by_202), 1)
        run, (slot, margin, _) = by_202[0]
        self.assertEqual(cammark.slot2_of(slot), run.slot2)
        self.assertGreater(margin, 0.7)
        others = [m for r, m in runs if not r.by_202]
        self.assertEqual(len(others), 4)
        for slot, margin, _ in others:
            self.assertGreaterEqual(margin, cammark.NAMED_MS)


if __name__ == "__main__":
    unittest.main()
