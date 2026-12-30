#!/usr/bin/env python3
"""`teethscan.py`: the crank's teeth on the fuel cut, 0x6B6's page 12."""

import io
import random
import unittest
import unittest.mock

import ecuframe
import teethscan
from busframes import m59bus


def rows(seconds=120.0, rpm=1700.0, loss=None, noise=6.0, seed=1, start=(0, 0, 0, 0), counted=(0, 0, 0, 0)):
    """(the page's rows, [(t, rpm)]) of an overrun: every 0.48 s a frame of
    the other pair, each cylinder's sum up by its segments' figures --
    `loss` us a segment by cylinder over a fall common to all, with `noise`."""
    rnd = random.Random(seed)
    loss = loss or {}
    sums = dict(zip((1, 3, 4, 2), start))
    seen = dict(zip((1, 3, 4, 2), counted))
    out, bursts, t, pair = [], [], 0.0, 0
    while t < seconds:
        t += 0.48
        for c in (1, 2, 3, 4):
            for _ in range(int(rpm / 120 * 0.48 + rnd.random())):
                sums[c] = sums[c] + round(9.0 + loss.get(c, 0.0) + rnd.gauss(0, noise)) & 0xFFFF
                seen[c] = seen[c] + 1 & 0xFF
        a, b = m59bus.TEETH_PAIRS[pair]
        data = bytes((0xC0, pair | 2, sums[a] & 0xFF, sums[a] >> 8, sums[b] & 0xFF, sums[b] >> 8, seen[a], seen[b]))
        out.append(ecuframe.Row(t, 0, 0, m59bus.decode(m59bus.REST, data)))
        bursts += [(t - 0.3, rpm), (t - 0.1, rpm)]
        pair ^= 1
    return out, bursts


class TheSteps(unittest.TestCase):
    def test_a_step_is_two_frames_of_one_pair_and_the_sums_turn_over(self):
        got, bursts = rows(seconds=4.0, loss={3: 20.0}, noise=0.0, start=(65500, 65530, 5, 100), counted=(250, 251, 3, 4))
        steps = teethscan.steps(got, bursts)
        self.assertEqual({s[1] for s in steps}, {0, 1})
        for _, pair, na, nb, a, b, rpm in steps:
            self.assertGreater(min(na, nb), 5)
            self.assertEqual((a, b), ((9.0, 9.0), (29.0, 9.0))[pair])     # 3 less 2 by its loss, 1 and 4 alike
            self.assertEqual(rpm, 1700.0)

    def test_nothing_is_read_off_the_speeds_or_over_a_long_gap(self):
        got, bursts = rows(seconds=4.0)
        self.assertEqual(teethscan.steps(got, [(t, 900.0) for t, _ in bursts]), [])
        far = [ecuframe.Row(r.t * 20, r.counter, r.page, r.fields) for r in got]
        self.assertEqual(teethscan.steps(far, [(t * 20, v) for t, v in bursts]), [])


class TheVerdict(unittest.TestCase):
    def read(self, **kw):
        got, bursts = rows(**kw)
        with unittest.mock.patch.object(ecuframe, "read_both", return_value=([], bursts, got)):
            out = io.StringIO()
            teethscan.report("x_z1.txt", out)
        return out.getvalue()

    def test_a_cylinder_that_gives_back_less_is_named(self):
        text = self.read(loss={3: 3.0})
        self.assertIn("CYLINDER 3 GIVES BACK LESS than 2", text)
        self.assertRegex(text, r"cylinder 1 less 4: .*\n(      .*\n)*      NO DIFFERENCE FOUND")
        self.assertIn("CYLINDER 4 GIVES BACK LESS than 1", self.read(loss={4: 3.0}))

    def test_sound_cylinders_are_not_named_and_a_short_overrun_is_not_enough(self):
        text = self.read()
        self.assertEqual(text.count("NO DIFFERENCE FOUND"), 2)
        self.assertEqual(self.read(seconds=8.0, loss={3: 3.0}).count("NOT ENOUGH YET"), 2)

    def test_a_capture_without_the_page_says_so(self):
        with unittest.mock.patch.object(ecuframe, "read_both", return_value=([], [], [ecuframe.Row(0.0, 0, 0, {})])):
            out = io.StringIO()
            self.assertFalse(teethscan.report("x_z1.txt", out))
        self.assertIn("an image before release 19", out.getvalue())

    def test_the_figure_as_rpm(self):
        # 9 us over nine teeth of 500 us each at 2,000 rpm: 0.2 % of the speed
        self.assertAlmostEqual(teethscan.as_rpm(9.0, 2000.0), 4.0)
        self.assertEqual(teethscan.TEETH, teethscan.m59bus.t.TEETH_SIDE)


if __name__ == "__main__":
    unittest.main()
