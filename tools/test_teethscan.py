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
        self.assertRegex(text, r"cylinder 1 less 4: .*\n(      .*\n)*      NO DIFFERENCE RESOLVED")
        self.assertIn("CYLINDER 4 GIVES BACK LESS than 1", self.read(loss={4: 3.0}))

    def test_sound_cylinders_are_not_named_and_a_short_overrun_is_not_enough(self):
        text = self.read()
        self.assertEqual(text.count("NO DIFFERENCE RESOLVED"), 2)
        self.assertEqual(self.read(seconds=8.0, loss={3: 3.0}).count("NOT ENOUGH YET"), 2)

    def test_a_step_that_cannot_be_one_is_not_read(self):
        """The audit's A035.6: a count fallen back to nought, and a sum past a signed word's reach."""
        def frame(track, at, n, net):
            track.speed(at, 2000.0)
            track.frame(at, m59bus.decode(m59bus.REST, bytes((0xCF, 3, net & 255, net >> 8 & 255, 0, 0, n, n))))
        track = teethscan.Track()
        frame(track, 0.0, 80, 0)
        frame(track, 0.96, 0, 0)                   # 176 segments in 0.96 s: some 16 at 2,000 rpm
        self.assertEqual((track.rows, track.dropped), ([], 1))
        frame(track, 1.92, 16, 16 * 20)            # ... and read on from the frame that fell back
        self.assertEqual([(r[2], r[4]) for r in track.rows], [(16, 20.0)])
        track = teethscan.Track()
        frame(track, 0.0, 0, 0)
        frame(track, 4.80, 80, 80 * 420)           # 80 of +420 us: the word reads -31,936
        self.assertEqual((track.rows, track.dropped), ([], 1))

    def test_a_third_at_nought_has_no_sign_for_either_cylinder(self):
        for sign in (-1, 1):
            steps = [(0.96 * i, 1, 16, 16, 0 if i < 10 else sign * 3, 0, 2000.0) for i in range(30)]
            self.assertEqual(teethscan.judge(teethscan.figure(steps)), "none")
        steps = [(0.96 * i, 1, 16, 16, 3 + 0.1 * (i % 3), 0, 2000.0) for i in range(30)]
        self.assertEqual(teethscan.judge(teethscan.figure(steps)), "first")

    def test_no_difference_is_said_with_what_it_rules_out(self):
        got, bursts = rows(loss={}, seed=3)
        out = io.StringIO()
        with unittest.mock.patch.object(ecuframe, "read_both", return_value=([], bursts, got)):
            teethscan.report("x_z1.txt", out)
        self.assertRegex(out.getvalue(), r"NO DIFFERENCE RESOLVED: .* one under \d+\.\d\d rpm is not ruled out, "
                                         r"at 1,700-1,700 rpm")

    def test_a_capture_without_the_page_says_so(self):
        with unittest.mock.patch.object(ecuframe, "read_both", return_value=([], [], [ecuframe.Row(0.0, 0, 0, {})])):
            out = io.StringIO()
            self.assertFalse(teethscan.report("x_z1.txt", out))
        self.assertIn("an image before release 19", out.getvalue())

    def test_a_charge_lost_in_some_overruns_and_not_in_others(self):
        def drive(lost):
            rng, rows, t = random.Random(4), [], 0.0
            for k in range(40):
                for _ in range(8):
                    t += 1.0
                    a = rng.gauss(0.0, 4.5 / 13 ** 0.5) + (lost if k % 3 == 0 else 0.0)
                    rows.append((t, 0, 13, 13, a, 0.0, 1500.0 + 100 * (k % 8)))
                t += 30.0
            return teethscan.by_overrun(rows)
        n, chi2, _ = drive(0.0)
        self.assertEqual(n, 40)
        self.assertLess(chi2, n + 4 * (2 * n) ** 0.5)
        n, chi2, _ = drive(4.0)
        self.assertGreater(chi2, n + 4 * (2 * n) ** 0.5)
        self.assertIsNone(teethscan.by_overrun([]))

    def test_the_figure_as_rpm(self):
        # 9 us over nine teeth of 500 us each at 2,000 rpm: 0.2 % of the speed
        self.assertAlmostEqual(teethscan.as_rpm(9.0, 2000.0), 4.0)
        self.assertEqual(teethscan.TEETH, teethscan.m59bus.t.TEETH_SIDE)


if __name__ == "__main__":
    unittest.main()
