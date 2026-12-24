"""tipinscan.py: the ECU's torque after the pedal is floored again (refuted.md D20)."""
import fixturecache  # noqa: F401  (first: it memoises canlog.parse_file)

import os
import unittest

import tipinscan

FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test",
                   "fixtures")


def rows(b7_after, lag_frames=0, rpm=5000.0, kmh=132.0, traction=0):
    """A lift of a second, then the plate open with b7 at `b7_after` from
    `lag_frames` on (100 before it), a frame every 10 ms."""
    out = []
    for i in range(100):
        out.append((0.01 * i, rpm, 35, 10, 10, 8, 0, kmh))
    for i in range(300):
        b7 = b7_after if i >= lag_frames else 100
        out.append((1.0 + 0.01 * i, rpm, 218, b7, b7, b7, traction, kmh))
    return out


class Synthetic(unittest.TestCase):
    def test_a_quick_return_is_not_slow(self):
        (e,) = tipinscan.scan(rows(170))
        self.assertEqual(e["gear"], 4)
        self.assertAlmostEqual(e["t95"], 0.0)
        self.assertFalse(tipinscan.slow(e))

    def test_a_lag_is_timed_and_its_torque_missing(self):
        (e,) = tipinscan.scan(rows(170, lag_frames=70))
        self.assertAlmostEqual(e["t95"], 0.70, places=2)
        self.assertTrue(tipinscan.slow(e))
        self.assertAlmostEqual(e["missing"], 0.7 * (1 - 100 / 170), places=2)
        self.assertTrue(tipinscan.top(e))

    def test_no_lift_before_it_is_no_reopening(self):
        r = [(t, rpm, 150, b1, b4, b7, tr, v)
             for t, rpm, _, b1, b4, b7, tr, v in rows(170)[:100]]
        self.assertEqual(tipinscan.scan(r + rows(170)[100:]), [])

    def test_the_traction_control_is_marked_and_kept_apart(self):
        (e,) = tipinscan.scan(rows(170, kmh=64.0, traction=1))
        self.assertEqual(e["gear"], 2)
        self.assertTrue(e["traction"])
        self.assertFalse(tipinscan.top(e))


class Captures(unittest.TestCase):
    """The reopenings refuted.md D18 names."""

    def scan(self, name):
        return tipinscan.scan(tipinscan.read(os.path.join(FIX, name)))

    def test_55_3rd_to_4th_at_6200_rpm(self):
        e = next(e for e in self.scan("55_8ad_harness_drive_z1.txt")
                 if abs(e["t"] - 1290.2) < 0.1)
        self.assertEqual(e["gear"], 4)
        self.assertAlmostEqual(e["t95"], 0.76, places=2)
        self.assertGreaterEqual(e["missing"], 0.15)

    def test_82_the_traction_control_in_2nd(self):
        hits = [e for e in self.scan("82_alt1_z1.txt") if e["traction"]]
        self.assertEqual([(round(e["t"], 1), e["gear"]) for e in hits],
                         [(2446.4, 2)])

    def test_88_on_the_fitted_model_nothing_slow_in_the_higher_gears(self):
        sel = [e for e in self.scan("88_wot3b_z1.txt") if tipinscan.top(e)]
        self.assertTrue(sel)
        self.assertFalse([e for e in sel if tipinscan.slow(e)])


if __name__ == "__main__":
    unittest.main()
