"""`m59replay.py`: the recording as the board wants it and the two sides set
beside each other, without an image; the replay itself where the owner's
build and side file are at hand (`M59_DESK_EXTRAS`, `M59_REPLAY_IMAGE`)."""
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59replay as r  # noqa: E402

FIXTURES = os.path.join(HERE, "..", "test", "fixtures")
SHORT = os.path.join(FIXTURES, "127_tel9r10spark1_z1.txt")
IMAGE = os.environ.get("M59_REPLAY_IMAGE", "")


class FakeEcu:
    """A channel read into a cell as the ECU's plate is: 212 less a quarter
    of the reading, no lower than 7."""

    def __init__(self):
        self.analog, self.m = {3: 500}, {0xB9: 0}

    def run(self, _seconds):
        self.m[0xB9] = max(212 - self.analog[3] // 4, 7)


class TheBoard(unittest.TestCase):
    def test_a_reading_is_found_for_a_cells_value(self):
        e = FakeEcu()
        reads = r.calibrated(e, 3, 0xB9, least=38)
        self.assertEqual(e.analog[3], 500)                   # put back
        for cell in (20, 47, 100, 187, 202):
            e.analog[3] = reads(cell)
            e.run(0)
            self.assertLessEqual(abs(e.m[0xB9] - cell), 1, cell)
        self.assertGreaterEqual(reads(250), 38)              # never past the range's end

    def test_the_intake_airs_reading_falls_as_it_warms(self):
        cold, warm = r.intake_reading(64), r.intake_reading(104)     # 0 and 30 degC
        self.assertEqual(cold, r.p.INTAKE_AT[0])
        self.assertTrue(r.p.INTAKE_AT[40] < warm < r.p.INTAKE_AT[20])

    def test_the_recording_gives_every_input(self):
        board, car, learnt = r.recording(SHORT, 20.0, 30.0)
        self.assertGreater(len(board), 200)                  # 0x6B4, as the adapter caught it
        for key in ("t", "rpm", "kmh", "maf", "plate", "front", "ctl", "intake", "closed", "rear"):
            self.assertIn(key, board[0])
        self.assertTrue(all(20.0 <= s["t"] <= 30.0 for s in board))
        self.assertTrue(all(a["t"] < b["t"] for a, b in zip(board, board[1:])))
        self.assertIn("altitude", learnt)
        self.assertIn("load_word", car)


class BesideEachOther(unittest.TestCase):
    def test_each_of_the_cars_values_meets_the_desks_nearest(self):
        car = {"load_word": [(100.0, 5000), (100.5, 6000)], "spark": [(100.0, 40), (100.2, 40)]}
        mine = {"load_word": [(0.01, 5100), (0.49, 5900)], "spark": [(0.0, 41), (0.5, 60)]}
        rows = {x[0]: x for x in r.beside(car, mine, 100.0)}
        self.assertEqual(rows["load"][3], 2)
        self.assertAlmostEqual(rows["load"][4], 0.0)         # +1.00 and -1.00
        self.assertAlmostEqual(rows["load"][5], 1.0)
        self.assertEqual(rows["spark"][3], 1)                # the second has no neighbour within 30 ms
        self.assertAlmostEqual(rows["spark"][6], -0.75)      # a byte more is 0.75 deg later
        self.assertEqual(rows["lambda"][3], 0)

    def test_the_report_says_inputs_and_answers_apart(self):
        out = io.StringIO()
        r.report(r.beside({"maf": [(1.0, 500)], "load_word": [(1.0, 5000)]},
                          {"maf": [(1.0, 510)], "load_word": [(1.0, 5050)]}, 0.0), out)
        text = out.getvalue()
        self.assertLess(text.index("the inputs"), text.index("the meter's air"))
        self.assertLess(text.index("the answers"), text.index("the load the maps read"))
        self.assertIn("+10.00", text)
        self.assertIn("+0.50", text)
        self.assertIn("no pairs", text)


class TheLoopThroughALift(unittest.TestCase):
    BOARD = [{"t": 10.0 + 0.1 * k, "closed": 3 <= k < 9, "plate": 190 if k < 3 or k >= 10 else 40} for k in range(20)]

    def test_the_lift_is_the_switch_closing_and_the_plate_wide_again(self):
        shut, wide = r.lift_of(self.BOARD)
        self.assertAlmostEqual(shut, 10.3)
        self.assertAlmostEqual(wide, 11.0)
        self.assertIsNone(r.lift_of(self.BOARD, 10.5))        # none begins behind that second
        self.assertIsNone(r.lift_of(self.BOARD[:8]))          # the plate never wide again

    def test_a_loop_closed_in_the_lift_is_carried_into_the_pull(self):
        seen = [(10.0 + 0.05 * k, 7 <= k < 34, -1.25 * max(0, min(k, 27) - 7) if 7 <= k < 34 else 0.0) for k in range(60)]
        closes, opens, plate, low = r.carry(seen, 10.3, 11.0)
        self.assertAlmostEqual(closes, 0.05)                  # 10.35 behind the switch's 10.3
        self.assertAlmostEqual(opens, 0.70)                   # open at 11.7
        self.assertAlmostEqual(plate, -16.25)                 # at 11.0, 13 updates in
        self.assertAlmostEqual(low, -25.0)
        self.assertIn("0.70 s behind it", r.said((closes, opens, plate, low)))

    def test_the_seconds_lean_behind_the_plate_whatever_the_loop(self):
        """A controller held at nought with the loop still called closed is not lean, and
        one run lean with it called open is (release 16's hold at full load: C71 B)."""
        held = [(10.0 + 0.05 * k, True, -20.0 if k < 21 else 0.0) for k in range(60)]
        self.assertAlmostEqual(r.lean_for(held, 11.0), 0.05)
        ran = [(10.0 + 0.05 * k, k < 22, -20.0 if k < 30 else -4.0) for k in range(60)]
        self.assertAlmostEqual(r.lean_for(ran, 11.0), 0.5)
        self.assertEqual(r.lean_for(ran, 11.0, under=-30.0), 0)

    def test_a_loop_left_open_says_so(self):
        got = r.carry([(10.0 + 0.05 * k, False, 0.0) for k in range(60)], 10.3, 11.0)
        self.assertEqual(got, (None, None, 0.0, 0.0))
        self.assertIn("not closed", r.said(got))

    def test_a_loop_open_before_the_plate(self):
        seen = [(10.0 + 0.05 * k, 7 <= k < 15, -1.0 if 7 <= k < 15 else 0.0) for k in range(60)]
        closes, opens, plate, low = r.carry(seen, 10.3, 11.0)
        self.assertEqual((plate, low), (0.0, 0.0))            # open again at 10.75
        self.assertIn("before it", r.said((closes, opens, plate, low)))


@unittest.skipUnless(IMAGE and os.path.exists(IMAGE) and r.m59ecu.extras(beside=IMAGE),
                     "the owner's build and side file are not here")
class OnTheDesk(unittest.TestCase):
    def test_a_part_load_stretch_stands_on_the_cars(self):
        with open(IMAGE, "rb") as f:
            img = f.read()
        board, car, learnt = r.recording(SHORT, 37.0, 42.0)
        e, reads = r.desk(img, board, learnt, settle_s=3.0)
        known = set(r.memory(e))
        since, took, _ = r.replay(e, reads, r.meter_of(img), board, 2.0)
        self.assertEqual(took, 0.0)
        self.assertEqual(set(r.memory(e)), known)            # no fault of the desk's own
        rows = {x[0]: x for x in r.beside({k: [(t, v) for t, v in vs if t >= 39.0] for k, vs in car.items()},
                                          r.answers(e, since), 39.0)}
        self.assertGreater(rows["air"][3], 50)
        self.assertLess(rows["air"][5], 25)
        self.assertLess(rows["plate"][5], 4)

    def test_the_stretch_s_start_is_the_recording_s_own_second(self):
        """The audit's A027.5: the board begins at the first frame caught at or
        behind the lead's start, and the desk's time was laid from that frame."""
        with open(IMAGE, "rb") as f:
            img = f.read()
        board, _, learnt = r.recording(SHORT, 37.0, 39.5)
        e, reads = r.desk(img, board, learnt, settle_s=3.0)
        was = e.save()
        by_frame, _, _ = r.replay(e, reads, r.meter_of(img), board, 2.0)
        e.back(was)
        by_clock, _, _ = r.replay(e, reads, r.meter_of(img), board, 2.0, start=39.0)
        self.assertGreaterEqual(board[0]["t"], 37.0)
        self.assertAlmostEqual(by_frame - by_clock, board[0]["t"] - 37.0, places=6)


if __name__ == "__main__":
    unittest.main()
