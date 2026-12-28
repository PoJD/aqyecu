"""catscan.py: the catalytic converter from the two probes.

- the rule on made-up windows: where a window stands (`kind`), when the rear
  probe follows the front (`follows`), an idle that lets it through from
  some minute on and one that never does (`stops`), and the driving after
  such an idle -- quiet again, or full throttle first (`back`);
- the readiness byte as it closes (`readiness`);
- one capture, `130` (release 10, 23/12/2026): a standing idle of sixteen
  minutes in which the rear probe begins to follow the front."""
import collections
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "ecu")]

import catscan  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(HERE), "test", "fixtures")
W = catscan.WINDOW_S


def idle(t, rear_swing, front_swing=0.58, rear=0.5):
    return catscan.Window(t, 790, 810, 28, 31, True, 31, rear, rear_swing, front_swing)


def load(t, rear_swing, a6=(40, 60), loop=True, front_swing=0.63):
    return catscan.Window(t, 2100, 2400, a6[0], a6[1], loop, a6[1], 0.58,
                          rear_swing, front_swing)


class Rule(unittest.TestCase):

    def test_where_a_window_stands(self):
        self.assertEqual(catscan.kind(idle(0, 0.02)), "idle")
        self.assertEqual(catscan.kind(load(0, 0.02)), "load")
        self.assertIsNone(catscan.kind(load(0, 0.02, loop=False)))
        self.assertIsNone(catscan.kind(load(0, 0.02, a6=(40, 130))))
        # an engine speed that leaves the band inside the window is neither
        w = idle(0, 0.02)._replace(rpm_hi=1250)
        self.assertIsNone(catscan.kind(w))

    def test_the_rear_probe_follows_only_with_a_swing_of_its_own(self):
        self.assertTrue(catscan.follows(idle(0, 0.60)))
        self.assertFalse(catscan.follows(idle(0, 0.20)))
        # 0.3 V against a front probe swinging 0.8 V is under half of it
        self.assertFalse(catscan.follows(idle(0, 0.32, front_swing=0.8)))

    def test_an_idle_that_goes_out(self):
        ws = [idle(i * W, 0.02) for i in range(90)]            # six minutes quiet
        ws += [idle((90 + i) * W, 0.60) for i in range(60)]    # then four following
        (t0, t1, at, share), = catscan.stops(ws)
        self.assertEqual((t0, t1), (0.0, 150 * W))
        self.assertEqual(at, 90 * W)
        self.assertEqual(share, 1.0)

    def test_a_few_windows_are_not_the_converter_gone_out(self):
        ws = [idle(i * W, 0.60 if i in (20, 21, 22, 40) else 0.02) for i in range(100)]
        (_, _, at, share), = catscan.stops(ws)
        self.assertIsNone(at)
        self.assertEqual(share, 0.0)

    def test_a_short_idle_is_no_stop_and_a_touch_of_the_pedal_does_not_end_one(self):
        self.assertEqual(catscan.stops([idle(i * W, 0.6) for i in range(30)]), [])
        ws = [idle(i * W, 0.02) for i in range(100) if i not in (50, 51)]
        (t0, t1, _, _), = catscan.stops(ws)
        self.assertEqual((t0, t1), (0.0, 100 * W))
        # a gap of half a minute does
        ws = [idle(i * W, 0.02) for i in range(120) if not 50 <= i < 58]
        self.assertEqual(len(catscan.stops(ws)), 2)

    def test_the_driving_after(self):
        drive = [load(1000 + i * W, 0.65 if i < 12 else 0.05) for i in range(40)]
        seconds, first = catscan.back(drive, 1000, float("inf"))
        self.assertEqual((seconds, first), (12 * W, None))
        # full throttle before it has quietened
        drive = [load(1000 + i * W, 0.65) for i in range(10)]
        drive += [load(1040 + i * W, 0.02, a6=(125, 138), loop=False) for i in range(5)]
        drive += [load(1060 + i * W, 0.02) for i in range(20)]
        seconds, first = catscan.back(drive, 1000, float("inf"))
        self.assertIsNone(seconds)
        self.assertEqual(first, ("full throttle", 1040.0))
        # never quiet, and the next idle came
        drive = [load(1000 + i * W, 0.65) for i in range(10)]
        self.assertEqual(catscan.back(drive, 1000, 1040.0),
                         (None, ("the next idle", 1040.0)))
        self.assertEqual(catscan.back(drive, 1000, float("inf")),
                         (None, ("the capture's end", 1040.0)))

    def test_readiness_as_it_closes(self):
        Row = collections.namedtuple("Row", "t fields")
        second = [Row(0.5, {"ready": 0x6D}), Row(1.0, {"ready": 0x6D}), Row(2.0, {}),
                  Row(109.0, {"ready": 0x65}), Row(831.0, {"ready": 0x01})]
        self.assertEqual(catscan.readiness(second),
                         [(0.5, 0x6D), (109.0, 0x65), (831.0, 0x01)])


class Capture(unittest.TestCase):

    def test_130_the_rear_probe_follows_in_a_long_idle(self):
        out = io.StringIO()
        catscan.report(os.path.join(FIXTURES, "130_tel9r10spark4_z1.txt"), out)
        text = out.getvalue()
        self.assertIn("open at the end: the secondary air's", text)
        line = next(x for x in text.splitlines() if "follows the front" in x)
        minutes = float(line.split("from ")[1].split(" min")[0])
        self.assertTrue(3.0 <= minutes <= 6.0, line)
        part = next(x for x in text.splitlines() if "at a part load" in x)
        self.assertLess(float(part.split("swing ")[1].split(" V")[0]), 0.10, part)


if __name__ == "__main__":
    unittest.main()
