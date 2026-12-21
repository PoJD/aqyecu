#!/usr/bin/env python3
"""bursttime.py: the period of the ECU's burst, on made-up frames."""
import collections
import io
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bursttime  # noqa: E402
import m59tel  # noqa: E402

Frame = collections.namedtuple("Frame", "ts_ms can_id data")


def burst(ms, rpm):
    q = int(rpm * 4)
    return Frame(ms, 0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0)))


class Periods(unittest.TestCase):
    def test_a_period_is_the_time_since_the_burst_before(self):
        frames = [burst(1000, 800), Frame(1002, 0x288, bytes(8)), burst(1010, 800),
                  burst(1030, 800), burst(5000, 800), burst(5010, 3000)]
        rows = bursttime.periods(frames)
        # the gap of four seconds is no period; the first frame dates the rest
        self.assertEqual(rows, [(0.01, 800.0, 10), (0.03, 800.0, 20), (4.01, 3000.0, 10)])
        self.assertEqual(bursttime.periods([]), [])

    def test_the_bands_and_the_late_ones(self):
        rows = [(k / 100.0, 800.0, 20 if k % 10 == 0 else 10) for k in range(1000)]
        rows += [(20.0 + k / 100.0, 5500.0, 11) for k in range(100)]
        got = bursttime.by_band(rows)
        self.assertEqual(list(got), [(600, 1000)])          # 100 above 5,200: too few
        n, mean, p99, top, late = got[(600, 1000)]
        self.assertEqual((n, mean, p99, top, late), (1000, 11.0, 20, 20, 100.0))

    def test_the_longest_period_near_a_moment(self):
        rows = [(1.00, 800.0, 10), (1.01, 800.0, 10), (1.03, 800.0, 20), (2.00, 800.0, 10)]
        self.assertEqual(bursttime.longest_near(rows, [1.0, 1.99, 3.0]), [20, 10, None])

    def test_the_steps_of_a_trimming_capture(self):
        def line(ms, can_id, data):
            return f"t{can_id:03X}8{bytes(data).hex().upper()}{ms % 60000:04X}"

        s6 = lambda four, locked=True: m59tel.state6(  # noqa: E731
            four, m59tel.SRC_IMAGE, 4, 0, locked)
        B, B1, B2 = (128, 138, 134, 128), (128, 139, 134, 127), (129, 139, 133, 127)
        lines = [line(1000 + 10 * k, 0x280, bytes(8)) for k in range(20)]
        lines.insert(5, line(1052, m59tel.CAN_ID3, s6(B, False)))
        lines.insert(10, line(1102, m59tel.CAN_ID3, s6(B, False)))
        ms = 1300
        for k in range(300):                              # the engine turning, 3 s
            step = 13 if k in (100, 200) else 10          # the pass of each step late
            ms += step
            lines.append(line(ms, 0x280, (0, 0, 0x80, 0x0C, 0, 0, 0, 0)))
            if k in (100, 200):
                lines.append(line(ms + 1, m59tel.CAN_ID3, s6(B1 if k == 100 else B2)))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "104_trim_z1.txt")
            with open(path, "w", encoding="ascii") as fh:
                fh.write("".join(x + "\n" for x in lines))
            out = io.StringIO()
            self.assertTrue(bursttime.report_steps(path, out))
            text = out.getvalue()
            self.assertIn("(2 changes)", text)
            self.assertIn("round a change (a record written)  n    2  median  13 ms  "
                          "longest  13 ms  13 ms and more: 2", text)
            self.assertIn("half way between two changes       n    1  median  10 ms", text)
            # a capture with no step says so
            still = os.path.join(tmp, "105_still_z1.txt")
            with open(still, "w", encoding="ascii") as fh:
                fh.write("".join(x + "\n" for x in lines[:22]))
            out = io.StringIO()
            self.assertFalse(bursttime.report_steps(still, out))
            self.assertIn("no change of 0x6B2's four", out.getvalue())
            self.assertEqual(bursttime.main([path]), 0)


if __name__ == "__main__":
    unittest.main()
