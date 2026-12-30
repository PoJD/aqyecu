#!/usr/bin/env python3
"""revmatch.py: a shift is found between two gears held, and its miss is read before the lock."""
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revmatch  # noqa: E402
import tipinscan  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def drive(free_rpm, blip=False, g0=4, g1=3, kmh=60.0):
    """Two seconds in g0, a second with the clutch out at `free_rpm` (the last 0.1 s drawn to the new gear), two in g1."""
    rows, t = [], 0.0

    def row(rpm, throttle=20):
        nonlocal t
        rows.append((t, rpm, throttle, 0, 0, 0, 0, kmh))
        t += 0.01
    for _ in range(200):
        row(kmh * revmatch.RATIOS[g0])
    for k in range(100):
        want = kmh * revmatch.RATIOS[g1]
        row(free_rpm if k < 90 else free_rpm + (want - free_rpm) * (k - 89) / 10, 60 if blip and k < 50 else 20)
    for _ in range(200):
        row(kmh * revmatch.RATIOS[g1])
    return rows


class TheShifts(unittest.TestCase):
    def test_a_downshift_with_no_blip_is_low(self):
        got = revmatch.shifts(drive(60.0 * revmatch.RATIOS[4] - 200))             # the engine falling, the clutch out
        self.assertEqual(len(got), 1)
        s = got[0]
        self.assertEqual((s["from"], s["to"], s["grade"], s["blip"]), (4, 3, "LOW", False))
        self.assertAlmostEqual(s["miss"], 60.0 * (revmatch.RATIOS[4] - revmatch.RATIOS[3]) - 200, delta=5)
        self.assertAlmostEqual(s["want"], 60.0 * revmatch.RATIOS[3], delta=1)

    def test_a_matched_one_is_clean_and_an_overdone_one_high(self):
        want = 60.0 * revmatch.RATIOS[3]
        s = revmatch.shifts(drive(want - 100, blip=True))[0]
        self.assertEqual((s["grade"], s["blip"]), ("CLEAN", True))
        self.assertEqual(revmatch.shifts(drive(want + 600, blip=True))[0]["grade"], "HIGH")
        self.assertEqual(revmatch.shifts(drive(want - 300, blip=True))[0]["grade"], "FAIR")

    def test_the_miss_is_not_read_behind_the_lock(self):
        # locked, the two differ by nothing: the figure is the free engine's, a quarter second before
        s = revmatch.shifts(drive(2000.0))[0]
        self.assertLess(s["miss"], -900)

    def test_an_upshift_and_what_is_no_shift(self):
        s = revmatch.shifts(drive(60.0 * revmatch.RATIOS[3] - 100, g0=3, g1=4))[0]
        self.assertEqual((s["from"], s["to"]), (3, 4))
        self.assertGreater(s["miss"], 500)
        rows = drive(60.0 * revmatch.RATIOS[4] - 500)                               # 500 rpm low ...
        lock = revmatch.shifts(rows)[0]["t"]
        self.assertEqual(revmatch.shifts(rows)[0]["grade"], "LOW")
        for gone in (0.27, 0.40):               # ... and the frames before the lock lost: no grade (A035.11)
            got = revmatch.shifts([r for r in rows if not lock - gone <= r[0] < lock])
            self.assertEqual([s["grade"] for s in got], [None])
        self.assertEqual(revmatch.shifts(drive(2000.0, g0=4, g1=4)), [])          # the clutch dipped, the gear kept
        self.assertEqual(revmatch.shifts(drive(700.0, kmh=10.0)), [])              # under the speed it is read at
        self.assertEqual(revmatch.gear_at(60 * 49.55, 60.0), 3)
        self.assertEqual(revmatch.gear_at(60 * 43.0, 60.0), 0)

    def test_a_capture_reads(self):
        out = io.StringIO()
        got = revmatch.report(os.path.join(HERE, "..", "test", "fixtures", "164_tel9r18spark3_z1.txt"), out, lang="cs")
        self.assertEqual((sum(1 for s in got if s["to"] < s["from"]), sum(1 for s in got if s["to"] > s["from"])),
                         (8, 15))
        self.assertIn("MÁLO PLYNU", out.getvalue())
        self.assertEqual(revmatch.RATIOS[3], 49.55)                                 # lab/road.py's, kept alike by hand


if __name__ == "__main__":
    unittest.main()
