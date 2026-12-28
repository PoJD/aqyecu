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


class TheLoop(unittest.TestCase):
    """The lambda loop as the plate opens (28/12/2026)."""

    def series(self, closed_s, low):
        loop = [(0.01 * i, 1 if i < 100 * closed_s else 0) for i in range(400)]
        lam = [(0.01 * i, low if i < 100 * closed_s else 0.0) for i in range(400)]
        return lam, loop

    def test_open_as_the_plate_opens(self):
        self.assertEqual(tipinscan.into_the_pull(0.0, *self.series(0, 0.0)), (0.0, None))

    def test_closed_into_the_pull_with_the_controller_low(self):
        closed, low = tipinscan.into_the_pull(0.0, *self.series(1.1, -25.0))
        self.assertAlmostEqual(closed, 1.1, delta=0.02)
        self.assertEqual(low, -25.0)

    def test_lean_is_the_controller_s_seconds_not_the_loop_s(self):
        """Release 16: the loop still called closed into the pull, the controller
        at nought from the full-load flag on."""
        lam, loop = self.series(1.1, -25.0)
        self.assertAlmostEqual(tipinscan.low_for(0.0, lam, loop), 1.1, delta=0.02)
        held = [(t, v if t < 0.04 else 0.0) for t, v in lam]              # low for 40 ms, then held at nought
        self.assertAlmostEqual(tipinscan.low_for(0.0, held, loop), 0.04, delta=0.011)
        self.assertEqual(tipinscan.into_the_pull(0.0, held, loop)[1], -25.0)
        self.assertEqual(tipinscan.low_for(0.0, *self.series(0, 0.0)), 0.0)
        self.assertEqual(tipinscan.low_for(50.0, lam, loop), 0.0)

    def test_nothing_to_read(self):
        self.assertEqual(tipinscan.into_the_pull(50.0, *self.series(1, -25.0)), (None, None))

    def test_146_4th_to_5th_as_the_owner_felt_it(self):
        """The plate open again at 2,758.7 s with the loop closed and the
        controller on its lean limit for 1.1 s; b7 back in 0.07 s."""
        import canlog
        path = os.path.join(FIX, "146_tel9r15drive_z1.txt")
        frames = canlog.parse_file(path)
        events = tipinscan.scan(tipinscan.read(path, frames))
        self.assertTrue(tipinscan.with_the_loop(path, events, frames))
        e = next(e for e in events if abs(e["t"] - 2758.7) < 0.2)
        self.assertEqual(e["gear"], 5)
        self.assertFalse(tipinscan.slow(e))
        self.assertTrue(e["lean"])
        self.assertAlmostEqual(e["low_s"], e["closed"], delta=0.1)       # release 15: the same seconds
        self.assertAlmostEqual(e["closed"], 1.14, delta=0.1)
        self.assertAlmostEqual(e["lam"], -25.0, delta=0.1)
        self.assertEqual([round(x["t"]) for x in events if x["lean"]], [2759, 2912])

    def test_a_capture_without_the_frame(self):
        path = os.path.join(FIX, "88_wot3b_z1.txt")
        import canlog
        frames = canlog.parse_file(path)
        self.assertFalse(tipinscan.with_the_loop(path, tipinscan.scan(tipinscan.read(path, frames)), frames))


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
