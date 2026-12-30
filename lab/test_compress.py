#!/usr/bin/env python3
"""lab/compress.py: the audit's pass condition for a relative compression read on the overrun, on a synthetic crank."""
import os
import sys
import unittest

try:
    import numpy as np
except ImportError:
    np = None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import numpy  # noqa: F401
    import compress
except ImportError:                                       # pragma: no cover
    compress = None


@unittest.skipIf(compress is None, "numpy not installed")
class Compress(unittest.TestCase):
    def test_gauge(self):
        """A sound cylinder reads what a workshop expects of this engine, and a leak is worth less the faster it turns."""
        self.assertTrue(12.0 < compress.gauge(0.0) < 14.0)
        self.assertTrue(compress.gauge(0.8) < compress.gauge(0.4) < compress.gauge(0.0))
        self.assertTrue(compress.work(0.8, 1600) > compress.work(0.8, 2200) > compress.work(0.8, 3000) > 0)

    def test_pass_condition(self):
        """No disturbance alone names a cylinder; a planted leak names its own, and its partner with the names exchanged."""
        lines = []
        self.assertTrue(compress.passes(seeds=1, out=lines.append), "\n".join(lines))

    def test_release_19s_four_stamps_name_the_leaking_cylinder(self):
        """Four stamps a segment, summed by cylinder a frame: cylinder 3 against 2 well off nought, 1 against 4 not."""
        rng = np.random.default_rng(31)
        stamp, tooth, _, first = compress.run(rng, rpm=1900.0, seconds=20.0, leaks=(0, 0, 1.5, 0),
                                              wheel=compress.Wheel(rng), fall=30.0, shuffle=20.0)
        got = compress.four_stamps(stamp, tooth, first, rng=rng)
        self.assertGreater(got[(3, 2)][0], 5 * got[(3, 2)][1])
        self.assertLess(abs(got[(1, 4)][0]), 4 * got[(1, 4)][1])

    def test_segments_read_the_next_cylinder(self):
        """The ECU's 180 deg segments leave a weak cylinder's own pair at nought and put it into the other."""
        _, _, (stamp, tooth, ang, mean) = compress.one(400, leaks=(0, 0, 1.5, 0), rpm=1900.0, seconds=12.0, fall=30.0,
                                                      grain=0, jitter=0, wheel=(0.0, 0.0))
        seg = compress.segments(stamp, tooth, ang, mean)
        self.assertTrue(abs(seg[(3, 2)][0]) < 0.2 * abs(seg[(1, 4)][0]))
        self.assertTrue(seg[(1, 4)][0] > 0.5)             # 4, which fires behind 3, is the slow one


if __name__ == "__main__":
    unittest.main()
