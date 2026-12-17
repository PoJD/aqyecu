#!/usr/bin/env python3
"""The firmware's cylinder oracle against the measurement it was cut down from.

`idledips.py` is canfuel's (`sibling.py`): `cylinders()` and `drive_summary()`
are the oracle canfuel's `compute.c` is diffed against for frames 0x605 and 0x606, and
canfuel's own `test_idledips.py` holds them to `src/config.h`. Their constants
were **derived from `cylscan.py`**, which lives here -- so the three tests
that hold the two together live here too, where both can be seen. They were
in canfuel's `test_idledips.py` until the split of 17/12/2026.

A failure here means one side moved alone: a constant of `cylscan.py` that
the firmware carries a derivative of, or the oracle in canfuel.
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import os
import unittest

import cylscan
import idledips as i
from idledips import FIXTURES
from idledips import series as read_log


class Cylinders(unittest.TestCase):
    def test_the_constants_come_from_cylscan(self):
        """Derived, not copied: the inverse of OWN_SHARE over STROKE_RPM in
        half per cents of the block sums' units, and WHEEL_ALT in 2**-16."""
        a, b = cylscan.OWN_SHARE, 1.0 - cylscan.OWN_SHARE
        c = [a ** 3, -a * a * b, a * b * b, -b ** 3]
        den = a ** 4 - b ** 4
        # A block sum is 128 steps of 0.25 rpm, four of them less their total
        # is four times that: 2048 counts an rpm. Half per cents: x 200.
        scale = 200.0 / cylscan.STROKE_RPM / 2048.0 * 2 ** 20
        self.assertEqual(tuple(round(x / den * scale) for x in c), i.CYL_K)
        self.assertEqual(round(cylscan.WHEEL_ALT * 2 ** 16), i.CYL_WHEEL_Q16)
        self.assertEqual(round(cylscan.NAME_MARGIN_RPM * 512), i.CYL_NAME_MARGIN)
        self.assertEqual(i.CYL_BLOCK_STROKES // 4, 128)

    def test_it_reads_as_cylscan_does(self):
        """Every standing idle of two captures that holds three blocks or
        more: the blocks' mean against cylscan.deviation() over the run,
        every cylinder within a per cent and a half of a stroke. Measured
        when this was written: within 1.2 over the 18 runs of `50`-`54`."""
        for name in ("53_8h_loads_z1.txt", "54_8z_first_drive_z1.txt"):
            path = os.path.join(FIXTURES, name)
            blocks = i.cylinder_blocks(read_log(path)[3])
            runs = 0
            for run in cylscan.idle_runs(cylscan.read(path)):
                dev = cylscan.deviation(run)
                inside = [x for x in blocks if run.T[1] <= x[0] <= run.T[-1]]
                if dev is None or len(inside) < 3:
                    continue
                runs += 1
                for cyl in (1, 2, 3, 4):
                    mean = sum((x[1][cyl - 1] - 128) / 2.0
                               for x in inside) / len(inside)
                    self.assertAlmostEqual(mean, dev[cyl], delta=1.5,
                                           msg=f"{name} {run.T[1]:.0f} s c{cyl}")
            self.assertGreater(runs, 0, name)


class DriveSummary(unittest.TestCase):
    def test_warm_is_cylscans_warm(self):
        self.assertEqual(float(i.HIST_WARM_OIL_C), cylscan.WARM_OIL_C)


if __name__ == "__main__":
    unittest.main()
