#!/usr/bin/env python3
"""The firmware's cylinder oracle against the measurement it was cut down from.

`idledips.py` is canfuel's (`sibling.py`): `CylTrack` and `drive_summary()`
are the oracle canfuel's `compute.c` is diffed against for frames 0x605 and
0x606, and canfuel's own `test_idledips.py` holds them to `src/config.h`.
Their constants were **derived from `cylscan.py` and `cammark.py`**, which
live here -- so the tests that hold the two together live here too, where
both can be seen.

Since 18/12/2026 the converter names the cylinders by the camshaft's mark,
as `cylscan.py` does, and follows every idling stroke with a running mean.
A failure here means one side moved alone: a constant the firmware carries
a derivative of, or the oracle in canfuel.
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import bisect
import os
import unittest

import cammark
import canlog
import cylscan
import idledips as i
from idledips import FIXTURES


def converter(path):
    """(the oracle fed every 0x280 of the capture as the converter is,
    the capture's first timestamp in ms)."""
    frames = canlog.parse_file(path)
    t0 = frames[0].ts_ms
    c = i.CylTrack()
    for f in frames:
        if f.can_id == 0x280 and len(f.data) >= 8:
            c.frame(f.ts_ms - t0, f.data[2] | f.data[3] << 8, f.data[5])
    return c


class Cylinders(unittest.TestCase):
    def test_the_constants_come_from_cylscan(self):
        """Derived, not copied: the inverse of OWN_SHARE over STROKE_RPM in
        half per cents of the block sums' units, and WHEEL_ALT in 2**-16."""
        a, b = cylscan.OWN_SHARE, 1.0 - cylscan.OWN_SHARE
        c = [a ** 3, -a * a * b, a * b * b, -b ** 3]
        den = a ** 4 - b ** 4
        # A sum of 512 strokes is 128 steps of 0.25 rpm a slot, four of them
        # less their total is four times that: 2048 counts an rpm. Half per
        # cents: x 200.
        scale = 200.0 / cylscan.STROKE_RPM / 2048.0 * 2 ** 20
        self.assertEqual(tuple(round(x / den * scale) for x in c), i.CYL_K)
        self.assertEqual(round(cylscan.WHEEL_ALT * 2 ** 16), i.CYL_WHEEL_Q16)
        self.assertEqual(i.CYL_SUB_STROKES * i.CYL_ACC_SUBS, 512)

    def test_the_mark_is_cammarks(self):
        """The converter's rounds are cammark.py's, which were tried on every
        standing run of the corpus with and without the mark."""
        self.assertEqual(i.CYL_MARK_LOST_MS, cylscan.LOST_MS)
        self.assertEqual(i.CYL_MARK_ROUND, cammark.ROUND_SPANS)
        self.assertEqual(i.CYL_MARK_FLOOR_MS, cammark.ROUND_FLOOR_MS)
        self.assertEqual(i.CYL_MARK_SLOPE_MS, cammark.ROUND_SLOPE_MS)
        self.assertEqual(i.CYL_MARK_LIMIT, cammark.ROUND_LIMIT)

    def test_it_reads_as_cylscan_does(self):
        """Through a whole drive, as the converter runs: every named standing
        idle of over two minutes, the converter's last figure in it against
        cylscan.deviation() over the same last 700 strokes, every cylinder
        within two per cent of a stroke -- names included, since a wrong
        name moves the figures by far more. `54` on the 2018 remap, `86` on
        an image that moves fuel between cylinders, where the strongest
        slot is not cylinder 2. Measured when this was written: within 0.5
        on both; 3.1 at worst over 126 such stops of the corpus."""
        for name in ("54_8z_first_drive_z1.txt", "86_gate_z1.txt"):
            path = os.path.join(FIXTURES, name)
            c = converter(path)
            self.assertTrue(c.out, name)
            times = [ms / 1000.0 for ms, *_ in c.out]
            runs = 0
            for run in cylscan.idle_runs(cylscan.read(path)):
                if not run.named or run.T[-1] - run.T[1] < 120:
                    continue
                j = bisect.bisect_right(times, run.T[-1] - 1) - 1
                if j < 0 or times[j] < run.T[1] + 60:
                    continue
                k = bisect.bisect_left(run.T, times[j])
                dev = cylscan.deviation(run, max(1, k - 700), k)
                if dev is None:
                    continue
                runs += 1
                for cyl in (1, 2, 3, 4):
                    self.assertAlmostEqual(
                        c.out[j][1][cyl - 1] * 0.5 - 64, dev[cyl], delta=2.0,
                        msg=f"{name} {run.T[1]:.0f} s c{cyl}")
            self.assertGreater(runs, 0, name)


class DriveSummary(unittest.TestCase):
    def test_warm_is_cylscans_warm(self):
        self.assertEqual(float(i.HIST_WARM_OIL_C), cylscan.WARM_OIL_C)


if __name__ == "__main__":
    unittest.main()
