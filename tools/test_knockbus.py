"""knockbus.py: the knock control's retard from 0x280's b4 - b1."""
import fixturecache  # noqa: F401  (first: it memoises canlog.parse_file)

import os
import unittest

import knockbus

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "..", "test", "fixtures")
VCDS = os.path.join(FIX, "vcds")


def frames(diffs, throttle=218, b4=194, t0=0.0, rpm=5000.0):
    """`read()`'s rows for these values of b4 - b1, a frame every 10 ms."""
    return [(t0 + 0.01 * i, rpm, throttle, b4 - d, b4)
            for i, d in enumerate(diffs)]


def one_cylinder(bits, n, every=4):
    return [bits if i % every == 3 else 0 for i in range(n)]


class Synthetic(unittest.TestCase):
    def test_one_cylinders_retard_is_one_knock_at_its_size(self):
        hold = [0] * (knockbus.HOLD_FRAMES + 200)
        pulls, events = knockbus.scan(frames(hold + one_cylinder(3, 400)))
        self.assertEqual(len(pulls), 1)
        self.assertEqual((pulls[0].retard, pulls[0].knocks), (3, 1))
        self.assertEqual([e[2:] for e in events], [("onset", 3)])

    def test_the_other_cylinders_reading_over_does_not_change_it(self):
        """b4 holds the four's mean retard, so the three cylinders without
        one read a bit or two the other way (ecu/README.md)."""
        d = [5 if i % 4 == 3 else -2 for i in range(400)]
        pulls, _ = knockbus.scan(frames([0] * 300 + d))
        self.assertEqual((pulls[0].retard, pulls[0].knocks), (7, 1))

    def test_a_second_knock_on_the_cylinder_is_counted(self):
        d = [0] * 300 + one_cylinder(3, 300) + one_cylinder(6, 300)
        pulls, events = knockbus.scan(frames(d))
        self.assertEqual((pulls[0].retard, pulls[0].knocks), (6, 2))
        self.assertEqual([e[2] for e in events], ["onset", "step"])

    def test_a_retard_gone_and_back_is_two(self):
        d = ([0] * 300 + one_cylinder(3, 200) + [0] * 200
             + one_cylinder(3, 200))
        pulls, _ = knockbus.scan(frames(d))
        self.assertEqual(pulls[0].knocks, 2)

    def test_what_every_cylinder_shares_is_no_knock(self):
        pulls, _ = knockbus.scan(frames([0] * 300 + [2] * 600))
        self.assertEqual((pulls[0].spikes, pulls[0].knocks), (0, 0))

    def test_a_rounding_that_comes_in_runs_is_no_knock(self):
        d = [0] * 300
        for k in range(40):                 # runs of 3 to 12 frames
            d += [2 if k % 2 else 0] * (3 + (k * 7) % 10)
        pulls, _ = knockbus.scan(frames(d))
        self.assertEqual(pulls[0].knocks, 0)

    def test_a_stray_spike_now_and_then_is_no_knock(self):
        d = [0] * 300 + one_cylinder(2, 600, every=25)
        pulls, _ = knockbus.scan(frames(d))
        self.assertEqual(pulls[0].spikes, 24)
        self.assertEqual(pulls[0].knocks, 0)

    def test_the_tip_in_is_not_read(self):
        n = knockbus.HOLD_FRAMES
        pulls, _ = knockbus.scan(frames(one_cylinder(6, n) + [0] * 300))
        self.assertEqual(pulls[0].knocks, 0)
        self.assertAlmostEqual(pulls[0].t0, 0.01 * n, places=6)

    def test_the_limiter_and_a_gear_change_are_not_the_knock_control(self):
        pulls, _ = knockbus.scan(frames([0] * 300 + one_cylinder(43, 400)))
        self.assertEqual(pulls[0].knocks, 0)

    def test_lifting_ends_the_pull_and_the_next_holds_again(self):
        rows = (frames([0] * 300 + one_cylinder(3, 300))
                + frames([0] * 50, throttle=35, t0=6.0)
                + frames(one_cylinder(3, 90) + [0] * 400, t0=6.5))
        pulls, _ = knockbus.scan(rows)
        self.assertEqual([p.knocks for p in pulls], [1, 0])

    def test_a_short_pull_is_not_reported(self):
        n = knockbus.HOLD_FRAMES + knockbus.PULL_MIN_FRAMES - 1
        self.assertEqual(knockbus.scan(frames([0] * n))[0], [])


class Against020(unittest.TestCase):
    """The captures' offsets are test/fixtures/README.md's, to 0.05 s."""

    def beside(self, capture, logs):
        rows = knockbus.read(os.path.join(FIX, capture))
        pulls, _ = knockbus.scan(rows)
        samples, rises = [], []
        for name, offset in logs:
            s, r, _ = knockbus.read_020(os.path.join(VCDS, name), rows,
                                        offset)
            samples += s
            rises += r
        return knockbus.against(pulls, sorted(samples), sorted(rises))

    def test_88_every_pull_with_a_retard_and_none_without(self):
        got = self.beside("88_wot3b_z1.txt",
                          [("vcds-wot3b-014-003-020.csv", 127.83)])
        self.assertEqual(knockbus.tally(got), (3, 3, 9, 0))
        # 020's 4.5 degCA at 5,000 rpm, one knock: five bits, one knock.
        pull, largest, rises = next(g for g in got if 1130 < g[0].t0 < 1140)
        self.assertEqual((largest, rises), (4.5, 1))
        self.assertEqual((pull.retard, pull.knocks), (5, 1))

    def test_86_the_one_missed_is_at_the_top_of_the_advanced_map(self):
        got = self.beside("86_gate_z1.txt",
                          [("vcds-gate-014-003-020.csv", 768.33),
                           ("vcds-gate-way-014-003-020.csv", 3810.88)])
        self.assertEqual(knockbus.tally(got), (9, 8, 7, 0))
        missed = [(p, largest) for p, largest, _ in got
                  if largest and largest >= knockbus.SHOWN_DEG
                  and not p.knocks]
        (pull, largest), = missed
        self.assertEqual(largest, 3.0)
        self.assertGreater(pull.top, 6300)

    def test_55_the_original_calibration_is_blind_at_the_top(self):
        """Three cylinders at 3 to 4.5 degCA above 6,000 rpm (the pull from
        1,415 s) and b1 is b4 in every frame; the retards about 5,000 rpm
        show as on the later images."""
        got = self.beside("55_8ad_harness_drive_z1.txt",
                          [("vcds-step8ad-drive-b-014-020-033.csv", 393.52)])
        self.assertEqual(knockbus.tally(got), (11, 6, 1, 0))
        pull, largest, rises = next(g for g in got if 1410 < g[0].t0 < 1420)
        self.assertEqual((largest, rises), (4.5, 5))
        self.assertEqual((pull.spikes, pull.knocks), (3, 0))


if __name__ == "__main__":
    unittest.main()
