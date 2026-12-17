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
            self.assertEqual(run.cyl(slot), cylscan.MARK_CYLINDER)


class OnTheCaptures(unittest.TestCase):
    def test_20_is_named_with_two_the_strongest(self):
        """The original image: the mark's cylinder 2 is the strongest
        stroke, the rule every capture through `75` was named by."""
        data = cylscan.read(os.path.join(FIX, "20_postfix_final_z1.txt"))
        run, = cylscan.idle_runs(data)
        self.assertTrue(run.named)
        self.assertGreater(run.margin, 0.7)
        d = cylscan.deviation(run)
        self.assertEqual(max(d, key=d.get), 2)

    def test_85_the_cut_of_four_is_four_by_the_mark(self):
        """An image that feeds the cylinders differently: the slot that
        goes dead when the owner pulls injector 4 is the mark's cylinder
        4, and every standing run of the drive is named."""
        path = os.path.join(FIX, "85_image_z1.txt")
        self.assertEqual(cammark.report(path, out=open(os.devnull, "w")),
                         (4, 4, 0))
        data = cylscan.read(path)
        run, = [r for r in cylscan.idle_runs(data) if r.known_cut]
        self.assertEqual(cylscan.cut_cylinder(run), 4)


if __name__ == "__main__":
    unittest.main()
