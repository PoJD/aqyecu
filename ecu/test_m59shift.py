"""m59shift.py: the upshift at every moment, its lines and, with the owner's
original at hand, one upshift on the desk."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59ecu    # noqa: E402
import m59shift  # noqa: E402

M = m59shift.Moment
HOME = os.path.dirname(os.environ.get(m59ecu.WHERE, ""))


class TheLines(unittest.TestCase):
    """What is said of an image, from the moments alone."""
    GOT = [M(0.00, 0.0, 148, 148, 0.05, 0.0, False, ""),        # the model's load for a moment, the meter's at the end
           M(0.01, 0.0, 132, 132, 0.90, 1.06, False, "high"),
           M(0.02, 0.3, 148, 147, 0.0, 0.0, False, ""),
           M(0.03, 0.0, 132, 132, 0.89, 3.0, True, "low")]

    def test_the_moments_that_end_on_the_model_s_load(self):
        self.assertEqual([m.at for m in m59shift.kept_model(self.GOT)], [0.01, 0.03])
        self.assertEqual(m59shift.kept_model(self.GOT[:1] + self.GOT[2:3]), [])

    def test_a_batch_all_on_the_model_s_load_is_all_of_it(self):
        # the audit's A027.2: by the load beside the batch's highest not one of these was named
        got = [M(i / 100, 0.0, 132, 132, 0.9, 3.0, True, "low") for i in range(100)]
        self.assertEqual(len(m59shift.kept_model(got)), 100)
        self.assertIn("at 100 of 100 moments", m59shift.line("x", 124, got, 16.5, 0))
        self.assertIn("at 100 of them still 3 s on", m59shift.line("x", 124, got, 16.5, 0))
        near = [M(0.0, 0.0, 147, 147, 0.9, 1.4, False, "high"), M(0.01, 0.0, 148, 148, 0.0, 0.0, False, "")]
        self.assertEqual([m.at for m in m59shift.kept_model(near)], [0.0])   # the model near the meter: still named

    def test_a_low_load_with_the_guard_clear_is_said(self):
        self.assertEqual(m59shift.low_end(self.GOT), [])
        got = self.GOT + [M(0.04, 0.0, 139, 139, 0.0, 0.0, False, "")]
        self.assertEqual([m.at for m in m59shift.low_end(got)], [0.04])
        self.assertIn("THE GUARD CLEAR AND THE LOAD 139 AT THE END at 1 (0.04 s)", m59shift.line("x", 124, got, 16.5, 0))
        self.assertNotIn("GUARD CLEAR", m59shift.line("x", 124, self.GOT, 16.5, 0))

    def test_an_image_in_a_line(self):
        words = m59shift.line("r15", 124, self.GOT, 16.5, 0)
        self.assertIn("C00D 124 (0.97), the model 16.5 under the meter", words)
        self.assertIn("at 2 of 4 moments (0.01, 0.03 s), the load 132 for 148 at the end", words)
        self.assertIn("at 1 of them still 3 s on", words)
        self.assertIn("cut to an old cap 0.30 s at the most", words)
        self.assertNotIn("RESETS", words)
        clean = m59shift.line("original", 115, self.GOT[:1] + self.GOT[2:3], 26.5, 1)
        self.assertIn("the model's load in the meter's place at none of 2 moments", clean)
        self.assertTrue(clean.endswith("RESETS 1"))
        gone = m59shift.line("r13", 124, self.GOT[:3], 16.5, 0)
        self.assertIn("the meter's again within 1.06 s more", gone)

    def test_each_moment_says_what_the_diagnosis_found(self):
        got = list(m59shift.each(self.GOT))
        self.assertEqual(len(got), 2)
        self.assertIn("0.01 s (the meter's diagnosis: the air over the ceiling for the plate)", got[0])
        self.assertIn("the meter's again 1.06 s on", got[0])
        self.assertIn("the air under its floor", got[1])
        self.assertIn("still its 3 s on", got[1])

    def test_the_factor_by_its_word_or_its_number(self):
        self.assertEqual([m59shift.factor_of(x) for x in ("reset", "learnt", "120")], [115, 124, 120])

    def test_without_the_side_file_nothing_is_run(self):
        was = os.environ.pop(m59ecu.WHERE, None)
        try:
            with self.assertRaises(SystemExit) as stop:
                m59shift.main(["/nowhere/original.bin"])
            self.assertIn(m59ecu.EXTRAS, str(stop.exception))
        finally:
            if was is not None:
                os.environ[m59ecu.WHERE] = was


@unittest.skipUnless(HOME and os.path.exists(os.path.join(HOME, "original.bin")),
                     "needs the owner's side file (M59_DESK_EXTRAS) and original.bin beside it")
class OnTheDesk(unittest.TestCase):
    def test_an_upshift_the_meter_keeps(self):
        with open(os.path.join(HOME, "original.bin"), "rb") as f:
            got, gap, resets = m59shift.shifts(f.read(), [0.5])
        self.assertEqual(resets, 0)
        self.assertAlmostEqual(gap, 16.5, delta=0.5)        # the factor learnt: 132 for 148 at 4,600 rpm
        self.assertGreaterEqual(got[0].end, 146)            # the meter's 148, a unit or two of its noise
        self.assertEqual((got[0].why, got[0].stuck), ("", False))
        self.assertEqual(m59shift.kept_model(got), [])


if __name__ == "__main__":
    unittest.main()
