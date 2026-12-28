"""knockbus.py: the knock control's retard from 0x280's b4 - b1."""
import fixturecache  # noqa: F401  (first: it memoises canlog.parse_file)

import os
import sys
import unittest

import idledips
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


def drive(diffs, kmh, throttle=218, b4=194, t0=0.0, rpm=5000.0):
    """`tipinscan.read()`'s rows: `frames()` with b7, the traction
    control's bit and the road speed after them."""
    return [r + (150, 0, kmh) for r in frames(diffs, throttle, b4, t0, rpm)]


class ByGear(unittest.TestCase):
    def test_the_gear_is_road_speed_over_engine_speed(self):
        # 5,000 rpm: 2nd about 67 km/h, 3rd 100, 4th 133, 5th 163
        self.assertEqual([knockbus.gear_of(5000.0, v) for v in (40, 67, 100, 133, 163)],
                         [1, 2, 3, 4, 5])

    def test_a_standstill_and_a_stopped_engine_have_no_gear(self):
        self.assertEqual(knockbus.gear_of(800.0, 0.0), 0)
        self.assertEqual(knockbus.gear_of(0.0, 50.0), 0)

    def test_the_seconds_are_the_frames_the_scan_reads(self):
        d = knockbus.Drive(drive([0] * 600, 163.0))
        (key, s), = d.seconds().items()
        self.assertEqual(key, (4800, 5))
        self.assertAlmostEqual(s, (600 - knockbus.HOLD_FRAMES - 1) * 0.01, places=6)

    def test_a_lift_starts_the_hold_again_and_a_part_throttle_counts_nothing(self):
        rows = (drive([0] * 300, 133.0) + drive([0] * 300, 133.0, throttle=120, t0=3.0)
                + drive([0] * 300, 133.0, t0=6.0))
        d = knockbus.Drive(rows)
        self.assertAlmostEqual(d.seconds()[(4800, 4)],
                               2 * (300 - knockbus.HOLD_FRAMES) * 0.01 - 0.01, places=6)
        self.assertIsNone(d.at(4.0)[2])
        self.assertAlmostEqual(d.at(7.0)[2], 1.0, places=6)

    def test_a_knock_goes_to_its_rows_stretch_and_its_gear(self):
        rows = drive([0] * 300 + one_cylinder(4, 300), 163.0, rpm=5100.0)
        d = knockbus.Drive(rows)
        _, events = knockbus.scan([r[:5] for r in rows])
        placed, counts = knockbus.by_gear(d, [e[0] for e in events])
        self.assertEqual(len(events), 1)
        self.assertEqual(counts, {(4800, 5): [0]})
        (t, rpm, gear, since), = placed
        self.assertEqual((rpm, gear), (5100.0, 5))
        self.assertAlmostEqual(since, t, places=6)

    def test_a_knock_off_full_throttle_is_placed_and_not_counted(self):
        d = knockbus.Drive(drive([0] * 300, 100.0, throttle=120))
        placed, counts = knockbus.by_gear(d, [1.5])
        self.assertEqual((placed[0][2], placed[0][3], counts), (3, None, {}))

    def test_the_report_gives_a_rate_only_from_forty_seconds(self):
        import io
        rows = (drive([0] * 300 + one_cylinder(4, 5000), 163.0, rpm=5100.0)
                + drive([0] * 50, 100.0, throttle=35, t0=53.0)
                + drive([0] * 300 + one_cylinder(4, 300), 100.0, t0=54.0, rpm=5100.0))
        d = knockbus.Drive(rows)
        out = io.StringIO()
        knockbus.report_gears("x_z1.txt", d, knockbus.scan([r[:5] for r in rows])[1],
                              out=out)
        text = out.getvalue()
        self.assertIn("x_z1.txt: 2 knocks at least, by gear", text)
        line = next(l for l in text.splitlines() if "4,800-5,300 rpm" in l)
        self.assertIn("5:  52.0 s 1 (0.19)", line)
        self.assertIn("3:   5.0 s 1", line)
        self.assertNotIn("3:   5.0 s 1 (", line)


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


class ACylindersOwnSpark(unittest.TestCase):
    """Release 16 on: b1 carries the computed cylinder's own step, b4 does not."""

    def test_two_cylinders_stepped_earlier_read_as_spikes_of_the_others(self):
        pulls, _ = knockbus.scan(frames([-3, 0, -3, 0] * 200))        # 1 and 4 at +3, in the firing order
        self.assertGreater(pulls[0].knocks, 0)                        # none of it is the knock control's
        pulls, _ = knockbus.scan(frames([0, 0, 0, 0] * 200))
        self.assertEqual(pulls[0].knocks, 0)

    def test_the_report_says_so_first(self):
        said = knockbus.own_words({4: 3, 1: -1})
        self.assertIn("cyl 1 -1, cyl 4 +3", said)
        self.assertIn("ecuframe.py --knocks", said)

    def test_the_gears_say_so_first_too(self):
        """The audit's A027.6: `--gears` went on before the line, and a
        cylinder's own step read as a knock by gear with no word of it."""
        import contextlib
        import io
        import tempfile
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ecu"))
        import m59bus as bus
        import m59tune
        rec = m59tune.record(cells={m59tune.cell_of("cyl", 1): 3, m59tune.cell_of("cyl", 4): 3},
                             kind=m59tune.TEMP, release=16)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "gears_z1.txt")
            with open(path, "w") as out:
                def emit(key, payload):
                    print(f"t{key:03x}8{payload.hex()}{n * 10:04x}", file=out)
                for n in range(800):
                    if n % 16 == 8:
                        emit(0x6B2, bytes.fromhex("6010818a827f009e"))
                    emit(0x1A0, bytes.fromhex("0000206700000000"))
                    emit(0x280, bytes.fromhex("00c2204ec2da0096" if n % 2 else "00c5204ec2da0096"))
                    emit(bus.FAST, bus.encode(bus.FAST, n, {}))
                    emit(bus.CYL, bus.encode(bus.CYL, n, {}))
                    if n % 4 == 1:
                        emit(bus.REST, bus.encode(bus.REST, n, {"page": 0, "load": 14200}))
                    if n % 40 == 27:
                        emit(bus.REST, bytes([112 + n % 16]) + rec[:7])
                    if n % 40 == 31:
                        emit(bus.REST, bytes([128 + n % 16]) + rec[7:])
            self.assertEqual(knockbus.own_steps(path), {1: 3, 4: 3})
            for more in ([], ["--gears"]):
                said = io.StringIO()
                with contextlib.redirect_stdout(said):
                    knockbus.main(more + [path])
                self.assertIn("A SPARK OF A CYLINDER'S OWN STOOD (cyl 1 +3, cyl 4 +3)", said.getvalue().splitlines()[1])
                self.assertIn("ecuframe.py --knocks", said.getvalue())

    def test_an_image_before_it_has_none(self):
        self.assertEqual(knockbus.own_steps(os.path.join(FIX, "146_tel9r15drive_z1.txt")), {})
        self.assertEqual(knockbus.own_steps(os.path.join(FIX, "55_8ad_harness_drive_z1.txt")), {})


class TheConverter(unittest.TestCase):
    """canfuel's firmware keeps this rule from version 3.0: 0x605 b6 and
    Knocks on 0x606 (its docs/firmware/frames.md, *The knock control's
    retard through a pull*). `idledips.KnockTrack` is the oracle its C is
    held against, frame for frame; here that oracle is held against
    `scan()`, so the tool that reads a drive beside 020 and the figure on
    the display cannot drift apart."""

    @staticmethod
    def converter(rows):
        k = idledips.KnockTrack()
        for _, _, throttle, b1, b4 in rows:
            k.frame(throttle, b1, b4)
        return k

    def same(self, rows):
        """(DrvRetard, PullRetard, Knocks) by the converter, each checked
        against `scan()` with no pull left out."""
        pulls, events = knockbus.scan(rows, shortest=0)
        k = self.converter(rows)
        if not pulls:
            return k.drv_bits, k.pull_bits, k.knocks
        top = idledips.KNOCK_NIBBLE_MAX
        self.assertEqual(k.knocks, min(len(events), idledips.KNOCK_COUNT_MAX))
        self.assertEqual(k.knocks, sum(p.knocks for p in pulls))
        self.assertEqual(k.drv_bits, min(max(p.retard for p in pulls), top))
        self.assertEqual(k.pull_bits, min(pulls[-1].retard, top))
        return k.drv_bits, k.pull_bits, k.knocks

    def test_the_constants_are_one_rule(self):
        self.assertEqual(
            (idledips.KNOCK_PULL_THROTTLE, idledips.KNOCK_HOLD_FRAMES,
             -idledips.KNOCK_D_BIAS,
             idledips.KNOCK_D_SPAN - idledips.KNOCK_D_BIAS,
             idledips.KNOCK_SPIKE, idledips.KNOCK_GAIN, idledips.KNOCK_CEIL,
             idledips.KNOCK_PRESENT, idledips.KNOCK_STEP),
            (knockbus.PULL_THROTTLE, knockbus.HOLD_FRAMES, knockbus.D_MIN,
             knockbus.D_MAX, knockbus.SPIKE, knockbus.GAIN, knockbus.CEIL,
             knockbus.PRESENT, knockbus.STEP))

    def test_a_knock_a_second_one_and_a_clean_pull_after(self):
        hold = [0] * 300
        d = hold + one_cylinder(3, 300) + one_cylinder(6, 300)
        rows = frames(d) + frames([0] * 50, throttle=40, t0=10.0)
        self.assertEqual(self.same(rows), (6, 6, 2))
        rows += frames(hold, t0=11.0)
        self.assertEqual(self.same(rows), (6, 0, 2))

    def test_the_display_stops_at_fourteen_bits(self):
        """`54` at 2,881 s: one cylinder at 22 bits about 5,000 rpm on the
        original calibration. `scan()` keeps the size, the nibble cannot."""
        rows = frames([0] * 300 + one_cylinder(22, 300))
        pulls, _ = knockbus.scan(rows)
        self.assertEqual(pulls[0].retard, 22)
        self.assertEqual(self.same(rows), (14, 14, 1))

    def test_no_pull_is_not_known_and_a_clean_one_is_zero(self):
        unknown = idledips.KNOCK_UNKNOWN
        short = frames([0] * knockbus.HOLD_FRAMES + one_cylinder(5, 99))
        lifted = frames([0] * 99, throttle=40)
        self.assertEqual(self.same(lifted), (unknown, unknown, unknown))
        self.assertEqual(self.same(frames([0] * 400)), (0, 0, 0))
        # A pull too short for the report is still a pull on the display.
        self.assertEqual(knockbus.scan(short)[0], [])
        self.assertEqual(self.same(short), (5, 5, 1))

    def test_the_captures_read_the_same_through_both(self):
        for capture, drive, last, knocks in (
                ("55_8ad_harness_drive_z1.txt", 4, 0, 17),
                ("86_gate_z1.txt", 6, 3, 14),
                ("88_wot3b_z1.txt", 5, 4, 6)):
            with self.subTest(capture):
                rows = knockbus.read(os.path.join(FIX, capture))
                self.assertEqual(self.same(rows), (drive, last, knocks))


if __name__ == "__main__":
    unittest.main()
