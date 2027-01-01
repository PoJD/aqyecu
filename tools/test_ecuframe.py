"""ecuframe.py: the ECU's own frame, 0x6B0, read from a capture.

The frames here are made by `m59tel.encode()`, which `ecu/test_m59tel.py`
holds against the patch's own bytes on every page. One capture holds the
frame, `89` (18/12/2026 night, the first image written that sends it):
with the ignition on and the engine stopped only, for that image's two
changed calls stand in a loop the ECU leaves when the engine starts
(`TheFirstCapture`, below; ecu/README.md, *The first write*).
"""
import collections
import contextlib
import errno
import io
import json
import os
import random
import tempfile
import unittest
import unittest.mock

import ecuframe
import m59tel
from busframes import m59bus
from canlog import Frame


def burst(ms, rpm=800.0):
    q = int(rpm * 4)
    return Frame(ms, 0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0)))


def capture(n, cells=lambda k: {}, lose=(), after=5, rpm=800.0, first=0,
            start_ms=1000):
    """`n` of the ECU's bursts, 10 ms apart, each with its frame `after` ms
    later: burst k (its counter `first` + k) carries `cells(k)`. The
    bursts in `lose` have no frame, as when the adapter drops one."""
    out = []
    for k in range(n):
        ms = start_ms + 10 * k
        out.append(burst(ms, rpm))
        if k not in lose:
            out.append(Frame(ms + after, m59tel.CAN_ID,
                             m59tel.encode((first + k) & 15, cells(k))))
    return out


def rows_of(frames):
    return ecuframe.read("synthetic", frames)


class Read(unittest.TestCase):
    def test_every_frame_is_decoded_on_the_captures_clock(self):
        rows, bursts = rows_of(capture(8, lambda k: {"rough1": -300, "load": 31,
                                                     "retard2": 4, "misf3": 7}))
        self.assertEqual([r.counter for r in rows], list(range(8)))
        self.assertEqual([r.page for r in rows], [0, 1, 2, 3] * 2)
        self.assertEqual(rows[0].t, 0.005)
        self.assertEqual(rows[0].fields["rough1"], -300)
        self.assertEqual(rows[0].fields["load"], 31)
        self.assertEqual(rows[2].fields["retard2"], 4)
        self.assertEqual(rows[3].fields["misf3"], 7)
        self.assertEqual(bursts[:2], [(0.0, 800.0), (0.01, 800.0)])

    def test_another_units_frame_and_a_short_one_are_not_the_ecus(self):
        frames = capture(4)
        frames.insert(3, Frame(1012, 0x6B2, bytes(8)))
        frames.insert(3, Frame(1012, m59tel.CAN_ID, bytes(4)))
        rows, _ = rows_of(frames)
        self.assertEqual(len(rows), 4)

    def test_a_capture_without_the_adapters_clock_is_refused(self):
        with self.assertRaises(SystemExit):
            ecuframe.read("x", [Frame(None, 0x280, bytes(8))])


def probe_capture(n, probe=lambda k: 100 + k % 50, lose=(), place=12, first=0,
                  start_ms=1000, cyl=lambda k: k % 4):
    """`capture()`'s bursts with the front probe's frame of a `...-tel7`
    image: on the pass of every burst 2 of four, 0x6B3 with the probe of
    that pass and the five before (`probe(k)` at burst k), 7 ms after the
    burst; 0x6B0's page 2 carries the same pass's probe."""
    out = []
    for k in range(n):
        ms = start_ms + 10 * k
        counter = (first + k) & 15          # `D0DE` counts the bursts 0 to 15
        out.append(burst(ms))
        out.append(Frame(ms + 5, m59tel.CAN_ID,
                         m59tel.encode(counter & 15, {"front": probe(k)}
                                       if counter % 4 == 2 else {})))
        if counter % 4 == m59tel.PROBE_STEP and k not in lose:
            six = [probe(j) if j >= 0 else 0 for j in range(k - 5, k + 1)]
            out.append(Frame(ms + 7, m59tel.CAN_ID4,
                             m59tel.encode_probe(counter, six, place, cyl(k))))
    return out


class Probe(unittest.TestCase):
    """0x6B3, the front probe at every conversion (`...-tel7`)."""

    def test_every_frame_is_read_with_its_six_place_and_cylinder(self):
        rows = ecuframe.read_probe("synthetic", probe_capture(40))
        self.assertEqual(len(rows), 10)
        self.assertEqual([r.counter for r in rows[:3]], [2, 6, 10])
        self.assertEqual(rows[1].six, (101, 102, 103, 104, 105, 106))
        self.assertEqual((rows[1].place, rows[1].cyl, rows[1].t), (12, 2, 0.067))
        self.assertEqual(ecuframe.read_probe("synthetic", capture(40)), [])
        short = [Frame(1000, 0x280, bytes(8)), Frame(1007, m59tel.CAN_ID4, bytes(5))]
        self.assertEqual(ecuframe.read_probe("synthetic", short), [])

    def test_the_frames_that_follow_give_every_pass_once(self):
        rows = ecuframe.read_probe("synthetic", probe_capture(400))
        samples, fig = ecuframe.probe_samples(rows)
        self.assertEqual(fig, {"frames": 100, "follow": 99, "breaks": 0, "torn": 0,
                               "missing": 0})
        self.assertEqual(len(samples), 6 + 4 * 99)
        # every pass from the first frame's oldest on, once and in order
        self.assertEqual([v for _, v in samples[5:]],
                         [100 + k % 50 for k in range(2, 399)])
        steps = {round(b[0] - a[0], 4) for a, b in zip(samples, samples[1:])}
        self.assertEqual(steps, {0.01})
        # the last sample of a frame: converted the place's age before it
        self.assertEqual(m59tel.probe_age(12), 0)
        self.assertAlmostEqual(samples[5][0], rows[0].t)
        late, _ = ecuframe.probe_samples(
            ecuframe.read_probe("synthetic", probe_capture(8, place=8)))
        self.assertAlmostEqual(late[5][0], rows[0].t - 0.006)

    def test_the_counter_turns_at_sixteen_and_no_pass_comes_twice(self):
        """`102`, `103`: b0 counts 0 to 15. Read as an eight-bit counter,
        every turn -- one frame in four -- started afresh and gave two
        passes twice: 104-106 samples a second, 68 % of the frames
        following."""
        rows = ecuframe.read_probe("synthetic", probe_capture(400))
        self.assertEqual({r.counter for r in rows}, {2, 6, 10, 14})
        ring, fig = ecuframe.probe_ring(rows)
        self.assertEqual((fig["follow"], fig["breaks"], fig["torn"], fig["missing"]),
                         (99, 0, 0, 0))
        self.assertEqual([n for n, _, _, _ in ring], list(range(len(ring))))
        self.assertEqual(len(ring), 6 + 4 * 99)
        # the time of the pass, and the probe's age at the frame's
        self.assertAlmostEqual(ring[5][1], rows[0].t)
        self.assertAlmostEqual(ring[0][1], rows[0].t - 0.05)
        self.assertEqual({age for _, _, _, age in ring}, {0})

    def test_frames_lost_are_numbered_by_the_counter_and_the_clock(self):
        # one frame lost across the counter's turn (bursts 14 -> 6), and
        # four in a row: sixteen passes on, the same count -- the clock's
        lose = {110} | {202, 206, 210, 214}
        rows = ecuframe.read_probe("synthetic", probe_capture(400, lose=lose))
        ring, fig = ecuframe.probe_ring(rows)
        self.assertEqual((fig["follow"], fig["breaks"], fig["torn"]), (92, 2, 0))
        self.assertEqual(fig["missing"], 2 + 14)
        numbers = [n for n, _, _, _ in ring]
        self.assertEqual(numbers, sorted(set(numbers)))
        steps = [b - a for a, b in zip(numbers, numbers[1:])]
        self.assertEqual(sorted(s for s in steps if s != 1), [3, 15])
        # every pass kept carries its own burst's probe
        for n, _, v, _ in ring[3:]:             # the first three: before burst 0
            self.assertEqual(v, 100 + (n - 3) % 50)

    def test_a_frame_lost_starts_afresh_and_loses_two_passes(self):
        rows = ecuframe.read_probe("synthetic", probe_capture(400, lose={102}))
        samples, fig = ecuframe.probe_samples(rows)
        self.assertEqual((fig["frames"], fig["follow"], fig["breaks"], fig["torn"]),
                         (99, 97, 1, 0))
        self.assertEqual(len(samples), 6 + 4 * 97 + 6)
        got = [v for _, v in samples]
        # frames at bursts 2, 6 ... 98, then 106: passes 99 and 100 are gone
        self.assertEqual(got[5:5 + 97 + 6], [100 + k % 50 for k in range(2, 99)]
                         + [100 + k % 50 for k in range(101, 107)])

    def test_shared_bytes_apart_are_counted_and_all_six_taken(self):
        frames = probe_capture(40)
        i = [k for k, f in enumerate(frames) if f.can_id == m59tel.CAN_ID4][3]
        data = bytearray(frames[i].data)
        data[1] ^= 0x10
        frames[i] = Frame(frames[i].ts_ms, m59tel.CAN_ID4, bytes(data))
        samples, fig = ecuframe.probe_samples(ecuframe.read_probe("synthetic", frames))
        self.assertEqual((fig["follow"], fig["torn"], fig["breaks"]), (8, 1, 0))
        self.assertEqual(len(samples), 6 + 4 * 8 + 6)

    def test_the_report_and_the_exit(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "110_tel7_z1.txt")
            write_capture(path, probe_capture(800))
            out = io.StringIO()
            self.assertTrue(ecuframe.report_probe(path, out))
            text = out.getvalue()
            self.assertIn("200 frames over 8 s", text)
            self.assertIn("199 of 199 (100.0 %)", text)
            self.assertIn("100 a second", text)
            self.assertIn("12 100 %", text)
            self.assertIn("one age: the pass is locked to the scan", text)
            self.assertIn("its front probe in 200 of 200 (100.0 %)", text)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(ecuframe.main([path, "--probe"]), 0)
            none = os.path.join(d, "111_tel6_z1.txt")
            write_capture(none, capture(100))
            out = io.StringIO()
            self.assertFalse(ecuframe.report_probe(none, out))
            self.assertIn("no 0x6B3", out.getvalue())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(ecuframe.main([none, "--probe"]), 1)


class ByTheIntakeAir(unittest.TestCase):
    """`--knocks`' table by the intake air (refuted.md D21, *The knock by the
    intake air*)."""

    class Drive:
        """Full throttle from 1 s on at 5,200 rpm, a row every 20 ms; the
        last three seconds at 4,000 rpm."""
        def __init__(self):
            self.rows = [(k * 0.02, 5200.0 if k < 500 else 4000.0,
                          255.0 if k >= 50 else 0.0) for k in range(650)]

        def at(self, t):
            k = min(int(round(t / 0.02)), len(self.rows) - 1)
            return self.rows[k][1], 4, (t - 1.0 if k >= 50 else None)

    def test_seconds_and_knocks_fall_in_the_band_of_their_moment(self):
        import knockbus
        drive = self.Drive()
        air = lambda t: 8.0 if t < 4 else 15.0 if t < 7 else 35.0   # noqa: E731
        real = [(2.0, 2, 3.0, "knock"), (5.0, 3, 3.0, "knock"), (8.5, 2, 3.0, "knock"),
                (9.0, 2, 4.5, "knock"), (0.5, 1, 3.0, "knock"),     # the plate closed
                (11.0, 4, 3.0, "knock")]                            # 4,000 rpm
        sec, kn = ecuframe.knocks_by_intake(drive, real, air)
        self.assertEqual(kn, [1, 1, 0, 2])
        hold = knockbus.HOLD_FRAMES * 0.02
        self.assertAlmostEqual(sec[0], 3.0 - hold, places=6)
        self.assertAlmostEqual(sec[1], 3.0, places=6)
        self.assertEqual(sec[2], 0.0)
        self.assertAlmostEqual(sec[3], 3.0, places=6)
        self.assertEqual(ecuframe.INTAKE_BANDS[1:], (12.0, 20.0, 30.0))
        self.assertEqual(ecuframe.INTAKE_RPM, (4800, 5900))


class Caught(unittest.TestCase):
    def test_nothing_lost(self):
        c = ecuframe.caught(*rows_of(capture(400)))
        self.assertEqual((c["frames"], c["lost"], c["repeats"], c["gaps"]),
                         (400, 0, 0, 0))
        self.assertEqual(c["bursts"], 400)
        self.assertEqual(dict(c["pages"]), {0: 100, 1: 100, 2: 100, 3: 100})

    def test_the_counters_steps_count_the_frames_lost(self):
        c = ecuframe.caught(*rows_of(capture(400, lose={10, 50, 51, 52, 300})))
        self.assertEqual((c["frames"], c["lost"], c["repeats"]), (395, 5, 0))
        self.assertEqual(c["bursts"], 400)

    def test_a_frame_sent_twice_is_a_repeat_and_no_loss(self):
        frames = capture(40)
        again = [f for f in frames if f.can_id == m59tel.CAN_ID][7]
        frames.insert(frames.index(again) + 1,
                      Frame(again.ts_ms + 2, again.can_id, again.data))
        c = ecuframe.caught(*rows_of(frames))
        self.assertEqual((c["frames"], c["lost"], c["repeats"]), (41, 0, 1))

    def test_a_silence_is_a_gap_and_not_frames_lost(self):
        frames = capture(100) + capture(100, first=3, start_ms=9000)
        c = ecuframe.caught(*rows_of(frames))
        self.assertEqual((c["lost"], c["gaps"]), (0, 1))
        self.assertAlmostEqual(c["gap_s"], 7.01, places=2)


class Timing(unittest.TestCase):
    def test_the_frames_place_between_two_bursts(self):
        after, before, in_pass = ecuframe.timing(
            *rows_of(capture(200, lambda k: {"pass": 100}, after=6)))
        self.assertEqual(dict(after), {6: 200})
        self.assertEqual(dict(before), {4: 199})     # the last has no next
        self.assertEqual(len(in_pass), 50)
        self.assertAlmostEqual(in_pass[0], 6.4)

    def test_a_frame_with_no_burst_near_is_left_out(self):
        frames = [Frame(1000, 0x280, bytes(8)),
                  Frame(1500, m59tel.CAN_ID, m59tel.encode(0, {}))]
        after, before, _ = ecuframe.timing(*rows_of(frames))
        self.assertEqual((dict(after), dict(before)), ({}, {}))


class Evaluations(unittest.TestCase):
    @staticmethod
    def idle(k, every=15):
        """An evaluation every 150 ms: the count steps, the four change."""
        b = k // every
        return {"batch": b & 7, "rough1": 256 + b, "rough3": 512 + b,
                "rough4": 768 + b, "rough2": 1024 + b}

    def test_one_value_an_evaluation_whatever_the_frames_repeat(self):
        rough, made = ecuframe.evaluations(rows_of(capture(600, self.idle))[0])
        self.assertEqual({c: len(v) for c, v in rough.items()},
                         {1: 40, 2: 40, 3: 40, 4: 40})
        self.assertEqual(made, 39)                   # steps seen after the first
        self.assertAlmostEqual(rough[1][0][1], 1.0)
        self.assertAlmostEqual(rough[3][1][1], 513 / 256)
        self.assertAlmostEqual(rough[4][0][1], 3.0)
        self.assertAlmostEqual(rough[2][39][1], (1024 + 39) / 256)

    def test_the_roughness_is_signed(self):
        rough, _ = ecuframe.evaluations(
            rows_of(capture(8, lambda k: {"rough1": -512, "rough2": -64}))[0])
        self.assertEqual((rough[1][0][1], rough[2][0][1]), (-2.0, -0.25))

    def test_page_1_caught_across_a_step_is_not_taken_twice(self):
        """The count steps between page 0 and page 1: page 1 already shows
        the new four, and shows them again under page 0's new count."""
        def cells(k):
            b = (k + 3) // 16          # steps at bursts 13, 29 ...: before page 1
            return {"batch": b & 7, "rough1": 10 * b, "rough3": 10 * b,
                    "rough4": 10 * b + 1, "rough2": 10 * b + 2}
        rough, _ = ecuframe.evaluations(rows_of(capture(160, cells))[0])
        got = [round(v * 256) for _, v in rough[4]]
        self.assertEqual(got, sorted(set(got)))

    def test_at_speed_the_counts_steps_say_how_many_went_unseen(self):
        """6,000 rpm: an evaluation every 20 ms, a page every 40."""
        def cells(k):
            b = k // 2
            return {"batch": b & 7, "rough1": b, "rough3": b,
                    "rough4": b, "rough2": b}
        rough, made = ecuframe.evaluations(rows_of(capture(400, cells))[0])
        self.assertEqual(len(rough[1]), 100)
        self.assertEqual(made, 198)

    def test_page_1_without_page_0_goes_by_its_own_change(self):
        cells = lambda k: {"rough4": k // 40, "rough2": 5}  # noqa: E731
        lose = {k for k in range(400) if k % 4 == 0}
        rough, made = ecuframe.evaluations(
            rows_of(capture(400, cells, lose=lose))[0])
        self.assertEqual((len(rough[4]), len(rough[1]), made), (10, 0, 0))


class Counts(unittest.TestCase):
    def test_misfires_are_the_counts_rises(self):
        cells = lambda k: {"misf3": k // 100, "misf1": 1 if k >= 250 else 0}  # noqa: E731
        m = ecuframe.misfires(rows_of(capture(400, cells))[0])
        self.assertEqual([n for _, n in m[3]], [1, 1, 1])
        self.assertEqual([n for _, n in m[1]], [1])
        self.assertEqual((m[2], m[4]), ([], []))
        self.assertAlmostEqual(m[3][0][0], 1.035)    # the first page 3 after burst 100

    def test_what_stood_at_the_first_frame_is_no_rise(self):
        m = ecuframe.misfires(rows_of(capture(100, lambda k: {"misf3": 9}))[0])
        self.assertEqual(m[3], [])

    def test_a_count_cleared_is_counted_from_nought(self):
        """1,000 crank revolutions: 5, cleared, then 2 more."""
        def cells(k):
            return {"misf3": min(5, k // 20) if k < 200 else (k - 200) // 80}
        m = ecuframe.misfires(rows_of(capture(400, cells))[0])
        self.assertEqual(sum(n for _, n in m[3]), 7)

    def test_the_retards_largest_and_its_rises(self):
        def cells(k):                  # two knocks on 3, one decaying on 2
            return {"retard3": 0 if k < 100 else 4 if k < 200 else 8,
                    "retard2": max(0, 6 - k // 50)}
        r = ecuframe.retards(rows_of(capture(400, cells))[0])
        self.assertEqual(max(v for _, v in r[3][0]), 6.0)
        self.assertEqual([v for _, v in r[3][1]], [3.0, 3.0])
        self.assertEqual(r[2][1], [])
        self.assertEqual(max(v for _, v in r[2][0]), 4.5)
        self.assertEqual(r[1][1], [])

    def test_the_cylinders_are_the_ecus_slots_in_firing_order(self):
        """Bytes 1 to 4 of pages 2 and 3 are cylinders 1, 3, 4, 2."""
        frames = [burst(1000),
                  Frame(1005, m59tel.CAN_ID, bytes((2, 1, 3, 4, 2, 0, 0x80, 0))),
                  burst(1010),
                  Frame(1015, m59tel.CAN_ID, bytes((3, 1, 3, 4, 2, 0, 0x80, 0)))]
        rows, _ = rows_of(frames)
        self.assertEqual([rows[0].fields[f"retard{c}"] for c in (1, 2, 3, 4)],
                         [1, 2, 3, 4])
        self.assertEqual([rows[1].fields[f"misf{c}"] for c in (1, 2, 3, 4)],
                         [1, 2, 3, 4])

    def test_the_band_is_dated_by_its_first_frame(self):
        self.assertIsNone(ecuframe.band_learnt(rows_of(capture(100))[0]))
        self.assertEqual(ecuframe.band_learnt(
            rows_of(capture(100, lambda k: {"band1": True}))[0]), 0.0)
        self.assertAlmostEqual(ecuframe.band_learnt(
            rows_of(capture(100, lambda k: {"band1": k >= 41}))[0]), 0.445)


class Reports(unittest.TestCase):
    @staticmethod
    def drive(k):
        b = k // 15
        return {"batch": b & 7, "cyl": k & 3, "counting": k >= 400, "band1": True,
                "load": 30, "pass": 96,
                "rough1": 40, "rough3": 900 if b % 9 == 4 else 60,
                "rough4": -30, "rough2": 20,
                "altitude": 124, "adapt_add": 2, "adapt_mul": 125,
                "retard3": 4 if 300 <= k < 500 else 0,
                "lambda": 0x8000 + (200 if k % 100 < 50 else -200),
                "front": 38 + 90, "rear": 38 + 130,
                "misf3": k // 500}

    def text(self, fn, *args):
        out = io.StringIO()
        fn(*args, out=out)
        return out.getvalue()

    #: A label in Ross-Tech's format, made up: the real one is never here.
    LABEL = ("022,3,Cylinder 1 ignition,retard angle,Specification: 0.0...15.0 degCA\n"
             "022,4,Cylinder 2 ignition,retard angle,Specification: 0.0...15.0 degCA\n"
             "033,1,Bank 1,lambda control,Specification: -10.0...+10.0 %\n"
             "003,2,Air mass,,Specification: 2.0...5.0 g/s\n"
             "001,1,Engine speed,,Specification: 740...820 /min\n")

    def test_the_cylinder_a_cell_is_by_the_code(self):
        self.assertEqual(ecuframe.code_cylinder("cylinder 3's retard"), 3)
        self.assertEqual([ecuframe.code_cylinder(f"the knock sensor's level, slot {i}")
                          for i in range(4)], [1, 3, 4, 2])
        self.assertIsNone(ecuframe.code_cylinder("the lambda controller"))

    def test_the_labels_words_and_the_code_over_them(self):
        labels = ecuframe.vcdslabels.parse(self.LABEL)
        self.assertIsNone(ecuframe.label_words(None, "033", 1, "the lambda controller"))
        self.assertIsNone(ecuframe.label_words({}, "033", 1, "the lambda controller"))
        self.assertIsNone(ecuframe.label_words(labels, "202", 1, "cylinder 1's roughness"))
        self.assertEqual(ecuframe.label_words(labels, "033", 1, "the lambda controller"),
                         '"Bank 1 lambda control; -10.0...+10.0 %"')
        self.assertEqual(ecuframe.label_words(labels, "022", 3, "cylinder 1's retard"),
                         '"Cylinder 1 ignition retard angle; 0.0...15.0 degCA"')
        self.assertEqual(
            ecuframe.label_words(labels, "022", 4, "cylinder 3's retard"),
            '"Cylinder 2 ignition retard angle; 0.0...15.0 degCA" -- the label names '
            "cylinder 2; by the ECU's code it is cylinder 3, and the code is trusted")

    def test_the_report_is_the_same_without_a_label_and_lists_it_with_one(self):
        rows, bursts = rows_of(capture(2000, self.drive))
        plain = self.text(ecuframe.report, "x_z1.txt", rows, bursts)
        self.assertNotIn("label", plain)
        labels = ecuframe.vcdslabels.parse(self.LABEL)
        out = io.StringIO()
        ecuframe.report("x_z1.txt", rows, bursts, out=out, labels=labels,
                        where="my.lbl")
        text = out.getvalue()
        self.assertTrue(text.startswith(plain))
        listed = text[len(plain):].splitlines()
        self.assertEqual(listed[0], "x_z1.txt: VCDS's label for what the frame "
                                    "carries -- the reader's own copy, my.lbl")
        self.assertEqual([line.split()[0] for line in listed[1:]],
                         ["022.3", "022.4", "033.1"])       # 003 is the second frame's
        self.assertIn("by the ECU's code it is cylinder 3", listed[2])
        out = io.StringIO()
        ecuframe.report_labels("x", ecuframe.vcdslabels.parse("001,1,Engine speed\n"),
                               "my.lbl", (), out)
        self.assertIn("it holds none of them", out.getvalue())

    def test_the_summary_names_every_figure(self):
        rows, bursts = rows_of(capture(2000, self.drive, lose={7, 8}))
        text = self.text(ecuframe.report, "x_z1.txt", rows, bursts)
        for part in ("1,998 over 20.0 s", "0x280 in the same span 2,000: 99.9 % caught",
                     "2 lost by the frame's own count (0.10 %), 0 sent twice",
                     "ms after 0x280   5: 100.0 %",
                     "median 6.1 ms", "learnt from the first frame",
                     "misfire detection in 80 % of page 0's frames",
                     "mean 0.650 V", "mean 0.450 V"):
            self.assertIn(part, text)
        line = {ln.split("  ")[1].strip(): ln.split()
                for ln in text.splitlines() if ln.startswith("  ")}
        self.assertEqual(line["misfires counted"][-4:], ["0", "0", "3", "0"])
        self.assertEqual(line["retard, largest degCA"][-4:],
                         ["0.00", "0.00", "3.00", "0.00"])
        self.assertEqual(line["roughness, largest"][-4:],
                         ["+0.16", "+0.08", "+3.52", "-0.12"])
        self.assertEqual(line["evaluations seen"][-4:], ["134"] * 4)
        self.assertIn("(133 made by the count's steps: 101 % seen)", text)

    def test_minute_by_minute_has_a_line_a_minute(self):
        rows, bursts = rows_of(capture(13000, self.drive))
        text = self.text(ecuframe.report_minutes, "x_z1.txt", rows, bursts)
        lines = text.splitlines()
        self.assertEqual(len(lines), 3 + 3)
        self.assertEqual([len(ln) for ln in lines[1:]], [len(lines[1])] * 5)
        self.assertEqual([i for i, ch in enumerate(lines[1]) if ch == "|"],
                         [i for i, ch in enumerate(lines[3]) if ch == "|"])
        first = lines[3].split("|")
        self.assertEqual(first[0].split(), ["0", "800", "30", "100.0%", "93%"])
        self.assertEqual(first[2].split(), ["0", "0", "11", "0"])
        self.assertEqual(first[3].split(), ["0.0", "0.0", "3.0", "0.0",
                                            "0", "0", "1", "0"])

    def test_the_dump_scales_each_field(self):
        rows, _ = rows_of(capture(8, self.drive))
        text = self.text(ecuframe.report_dump, rows)
        lines = text.splitlines()
        self.assertEqual(len(lines), 8)
        self.assertIn("page 0  rough1 +0.16  rough3 +0.23  batch 0  cyl 0  "
                      "counting 0  band1 1  load 30 A6  pass 6.14 ms", lines[0])
        self.assertIn("altitude 0.97  adapt_add +1.56 %  adapt_mul -2.34 %",
                      lines[1])
        self.assertIn("lambda +0.61 %", lines[2])
        self.assertIn("rear 0.65 V", lines[3])
        self.assertEqual(len(self.text(ecuframe.report_dump, rows, 2).splitlines()), 2)

    def test_the_dump_ends_quietly_when_its_reader_has_gone(self):
        """`--dump | head`: a closed pipe is a broken pipe on Linux and
        "invalid argument" on Windows (the session of `89`); neither is a
        failure of the tool. Any other error of the output is."""
        class Closed:
            def __init__(self, code):
                self.code, self.lines = code, 0

            def write(self, text):
                self.lines += text.count("\n")
                if self.lines > 3:
                    raise OSError(self.code, "the reader has gone")
                return len(text)

            def flush(self):
                pass

        frames = capture(40, self.drive)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tel_z1.txt")
            with open(path, "w", encoding="ascii") as fh:
                for f in frames:
                    fh.write(f"t{f.can_id:03X}{len(f.data)}{f.data.hex().upper()}"
                             f"{f.ts_ms:04X}\n")
            for code in (errno.EPIPE, errno.EINVAL):
                with contextlib.redirect_stdout(Closed(code)):
                    self.assertEqual(ecuframe.main([path, "--dump"]), 0)
            with contextlib.redirect_stdout(Closed(errno.ENOSPC)):
                with self.assertRaises(OSError):
                    ecuframe.main([path, "--dump"])

    def test_a_capture_without_the_frame_says_so(self):
        rows, bursts = rows_of([burst(1000), burst(1010)])
        text = self.text(ecuframe.report, "x_z1.txt", rows, bursts)
        self.assertIn("no 0x6B0 frame", text)

    def test_from_a_file_as_the_recorder_writes_it(self):
        frames = capture(300, self.drive)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tel_z1.txt")
            with open(path, "w", encoding="ascii") as fh:
                for f in frames:
                    fh.write(f"t{f.can_id:03X}{len(f.data)}{f.data.hex().upper()}"
                             f"{f.ts_ms:04X}\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = ecuframe.main([path])
            self.assertEqual(code, 0)
            self.assertIn("tel_z1.txt: 0x6B0, the ECU's own frame", out.getvalue())
            self.assertIn("frames     300 over 3.0 s", out.getvalue())
            empty = os.path.join(d, "none_z1.txt")
            with open(empty, "w", encoding="ascii") as fh:
                fh.write("t28080000000000000000000A\n")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(ecuframe.main([empty]), 1)


# --- against VCDS ---------------------------------------------------------

def _jump(b, salt, n):
    """A value 0 to n - 1 that jumps about from one b to the next and
    does not come round (a multiplicative hash)."""
    return (((b + salt) * 2654435761) & 0xFFFFFFFF) * n >> 32


def engine(k):
    """The ECU's cells at burst k of a warm idle: an evaluation every 150
    ms with a roughness that jumps about, the controller swinging on a
    slow drift, the probes following it."""
    b = k // 15
    swing = abs((k % 160) - 80) - 40 + (abs((k % 2300) - 1150) - 575) // 20
    return {"batch": b & 7, "cyl": k & 3, "counting": k >= 900, "band1": True,
            "load": 30, "pass": 96,
            "rough1": 256 * (_jump(b, 1, 7) - 3) + 17,
            "rough2": 256 * (_jump(b, 2, 5) - 2) + 200,
            "rough3": 256 * (_jump(b, 3, 9) - 4) + 90,
            "rough4": 256 * (_jump(b, 4, 6) - 3) + 31,
            "altitude": 126, "adapt_add": -7, "adapt_mul": 139,
            "lambda": 0x8000 + 20 * swing,
            "front": 38 + 80 + swing, "rear": 38 + 130 + _jump(k // 70, 5, 4)}


#: group -> what VCDS would print of `engine()`'s cells
SHOWN = {
    "202": lambda c: [f"{1.8229 * (c[f'rough{n}'] >> 8):.1f}" for n in (1, 2, 3, 4)],
    "014": lambda c: ["800", "20.3", "0",
                      "aktivováno" if c["counting"] else "deaktiv."],
    "033": lambda c: [f"{100 * ((c['lambda'] >> 8) - 128) / 128:.1f}",
                      f"{0.005 * (c['front'] - 38):.3f}", " ", " "],
    "036": lambda c: [f"{0.005 * (c['rear'] - 38):.3f}", "R1-S2 OK", " ", " "],
    "032": lambda c: [f"{100 * c['adapt_add'] / 128:.1f}",
                      f"{100 * (c['adapt_mul'] - 128) / 128:.1f}", " ", " "],
    "006": lambda c: ["800", "20.3", "54.0",
                      f"{100 * (c['altitude'] - 128) / 128:.1f}"],
    "020": lambda c: ["0.0", "0.0", "0.0", "0.0"],
    "204": lambda c: ["00010000" if c["band1"] else "00000000",
                      "-0.049", "0.000", "0.000"],
}


def vcds_log(path, groups, starts_at, seconds, clock="01:00:00", shown=SHOWN,
             cells=engine):
    """A log as VCDS writes it: its time 0 is `starts_at` s of the capture,
    a sample of each group every 0.9 s, the groups 0.3 s apart."""
    lines = [f"Pátek,18,Prosinec,2026,{clock}:64014-VCID:0,VCDS verze: test",
             "06A 906 018 EJ,,2.0l R4/2V  MOTR HS V04,", "",
             "," + ",,,,".join(f"Skupina {chr(65 + i)}:,'{g}"
                               for i, g in enumerate(groups)),
             ",,labels", ",ČAS", "Značení,ZNAČKA"]
    t = 0.01
    while t < seconds:
        row = [""]
        for i, g in enumerate(groups):
            tv = t + 0.3 * i
            row += [f"{tv:.2f}"] + shown[g](cells(int((tv + starts_at) * 100)))
        lines.append(",".join(row))
        t += 0.9
    with open(path, "w", encoding="cp1250", newline="") as fh:
        fh.write("\r\n".join(lines) + "\r\n")
    return path


class AgainstVcds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.bursts = rows_of(capture(9000, engine))    # 90 s
        cls.dir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.dir.cleanup)

    def log(self, name, *args, **kw):
        return vcds_log(os.path.join(self.dir.name, name), *args, **kw)

    def fields(self, logs, given=()):
        return ecuframe.against_vcds(self.rows, self.bursts, logs, given)

    def test_a_log_is_set_by_its_own_values_and_every_field_agrees(self):
        path = self.log("a.csv", ("202", "014", "033"), 23.47, 50)
        (_, offset, how, fields), = self.fields([path])
        self.assertAlmostEqual(offset, 23.47, delta=0.06)
        self.assertIn("its own values", how)
        self.assertEqual([(c.group, c.field) for c in fields],
                         [("202", 1), ("202", 2), ("202", 3), ("202", 4),
                          ("033", 1), ("033", 2), ("014", 4)])
        for c in fields:
            self.assertGreaterEqual(c.share, 0.95, c)
            self.assertGreaterEqual(c.n, 50)
            self.assertTrue(c.agrees, c)
        by = {(c.group, c.field): c for c in fields}
        self.assertLess(by[("202", 3)].chance, 0.8)  # elsewhere it does not
        self.assertLess(by[("033", 1)].chance, 0.8)
        self.assertIsNone(by[("202", 3)].median)     # a held cell has none
        self.assertLess(abs(by[("033", 2)].median), 1.0)

    def test_the_label_stands_under_its_field_and_changes_no_verdict(self):
        path = self.log("named.csv", ("202", "014", "033"), 23.47, 50)
        plain, labelled = io.StringIO(), io.StringIO()
        labels = ecuframe.vcdslabels.parse(Reports.LABEL)
        self.assertTrue(ecuframe.report_vcds("x", self.rows, self.bursts, [path],
                                             out=plain))
        self.assertTrue(ecuframe.report_vcds("x", self.rows, self.bursts, [path],
                                             out=labelled, labels=labels))
        self.assertNotIn("label", plain.getvalue())
        added = [line for line in labelled.getvalue().splitlines()
                 if line not in plain.getvalue().splitlines()]
        self.assertEqual(added, ['         the label: "Bank 1 lambda control; '
                                 '-10.0...+10.0 %"'])

    def test_two_cylinders_changed_over_disagree(self):
        swapped = dict(SHOWN)
        swapped["202"] = lambda c: [SHOWN["202"](c)[i] for i in (0, 2, 1, 3)]
        path = self.log("swap.csv", ("202", "014", "033"), 23.47, 50, shown=swapped)
        (_, offset, _, fields), = self.fields([path], given=[23.47])
        by = {(c.group, c.field): c for c in fields}
        self.assertEqual([by[("202", n)].agrees for n in (1, 2, 3, 4)],
                         [True, False, False, True])
        self.assertLess(by[("202", 2)].share, 0.7)

    def test_a_scales_zero_off_is_named(self):
        off = dict(SHOWN)
        off["033"] = lambda c: [SHOWN["033"](c)[0],
                                f"{0.005 * (c['front'] - 38 + 30):.3f}", " ", " "]
        path = self.log("zero.csv", ("202", "014", "033"), 23.47, 50, shown=off)
        (_, _, _, fields), = self.fields([path], given=[23.47])
        front = [c for c in fields if (c.group, c.field) == ("033", 2)][0]
        self.assertLess(front.share, ecuframe.AGREES)
        self.assertFalse(front.agrees)
        self.assertAlmostEqual(front.median, 30, delta=1.5)
        # six counts: every sample still inside what the frame showed
        # about it, and the median says so all the same
        off["033"] = lambda c: [SHOWN["033"](c)[0],
                                f"{0.005 * (c['front'] - 38 + 6):.3f}", " ", " "]
        path = self.log("zero6.csv", ("202", "014", "033"), 23.47, 50, shown=off)
        (_, _, _, fields), = self.fields([path], given=[23.47])
        front = [c for c in fields if (c.group, c.field) == ("033", 2)][0]
        self.assertAlmostEqual(front.median, 6, delta=1.0)
        self.assertFalse(front.agrees)
        # a held cell: the shift that would make it agree is named
        off = dict(SHOWN)
        off["032"] = lambda c: [f"{100 * (c['adapt_add'] + 2) / 128:.1f}",
                                SHOWN["032"](c)[1], " ", " "]
        path = self.log("add2.csv", ("006", "032", "204"), 30.0, 20, shown=off)
        (_, _, _, fields), = self.fields([path], given=[30.0])
        add = [c for c in fields if (c.group, c.field) == ("032", 1)][0]
        self.assertEqual((add.agrees, add.shift), (False, 2))

    def test_a_log_nothing_moves_in_goes_by_its_headers_clock(self):
        a = self.log("a.csv", ("202", "014", "033"), 23.47, 30, clock="01:00:00")
        b = self.log("b.csv", ("006", "032", "204"), 60.47, 20, clock="01:00:37")
        (_, off_a, _, _), (_, off_b, how, fields) = self.fields([a, b])
        self.assertEqual(how, "its header's clock")
        self.assertAlmostEqual(off_b - off_a, 37.0, delta=0.05)
        self.assertEqual([(c.group, c.field) for c in fields],
                         [("032", 1), ("032", 2), ("006", 4), ("204", 1)])
        self.assertTrue(all(c.share == 1.0 and c.agrees for c in fields))

    def test_the_rear_probe_brings_a_clock_set_log_to_its_place(self):
        """The header's clock is whole seconds; 036 moves little, and what
        it moves is used to set the log within them."""
        a = self.log("a.csv", ("202", "014", "033"), 23.47, 30, clock="01:00:00")
        b = self.log("b.csv", ("006", "032", "036"), 60.87, 25, clock="01:00:37")
        _, (_, off_b, how, fields) = self.fields([a, b])
        self.assertAlmostEqual(off_b, 60.87, delta=0.3)
        rear = [c for c in fields if (c.group, c.field) == ("036", 1)][0]
        self.assertTrue(rear.agrees)

    def test_a_log_that_agrees_anywhere_is_not_set_by_its_values(self):
        path = self.log("c.csv", ("014", "003", "020"), 30.0, 30,
                        shown={**SHOWN, "003": lambda c: ["800", "2.8", "5.6", "9.0"]})
        (_, offset, how, fields), = self.fields([path])
        self.assertIsNone(offset)
        self.assertEqual(fields, [])
        (_, offset, how, fields), = self.fields([path], given=[30.0])
        self.assertEqual((offset, how), (30.0, "given"))
        self.assertEqual({(c.group, c.field) for c in fields},
                         {("020", 1), ("020", 2), ("020", 3), ("020", 4), ("014", 4)})
        self.assertTrue(all(c.share == 1.0 for c in fields))

    def test_a_log_that_runs_past_the_captures_end_is_still_set(self):
        """At the car both files are still being written."""
        path = self.log("late.csv", ("202", "014", "033"), 60.0, 40)
        (_, offset, how, fields), = self.fields([path])
        self.assertAlmostEqual(offset, 60.0, delta=0.06)
        self.assertTrue(all(c.agrees for c in fields), fields)

    def test_the_report_and_the_exit_code(self):
        good = self.log("a.csv", ("202", "014", "033"), 23.47, 50)
        out = io.StringIO()
        self.assertTrue(ecuframe.report_vcds("x_z1.txt", self.rows, self.bursts,
                                             [good], out=out))
        text = out.getvalue()
        self.assertRegex(text, r"a\.csv: capture = VCDS \+23\.4[5-9] s, by its own values")
        self.assertIn("202.3  cylinder 3's roughness", text)
        self.assertIn("every field of VCDS's that the frame carries agrees", text)
        self.assertNotIn("DISAGREES", text)
        swapped = dict(SHOWN)
        swapped["202"] = lambda c: [SHOWN["202"](c)[i] for i in (0, 2, 1, 3)]
        bad = self.log("swap.csv", ("202", "014", "033"), 23.47, 50, shown=swapped)
        out = io.StringIO()
        self.assertFalse(ecuframe.report_vcds("x_z1.txt", self.rows, self.bursts,
                                              [bad], [23.47], out=out))
        self.assertIn("DISAGREES", out.getvalue())
        self.assertIn("NOT every field agrees", out.getvalue())
        unset = self.log("c.csv", ("014", "003", "020"), 30.0, 30,
                         shown={**SHOWN, "003": lambda c: ["800", "2.8", "5.6", "9.0"]})
        out = io.StringIO()
        self.assertFalse(ecuframe.report_vcds("x_z1.txt", self.rows, self.bursts,
                                              [unset], out=out))
        self.assertIn("NOT SET on the capture", out.getvalue())

    def test_vcds_counts_reads_its_scales(self):
        cells = ecuframe.VCDS_CELLS
        self.assertEqual([cells[("202", 1)][2](x) for x in ("-3.6", "0.0", "5.5", "12.8")],
                         [-2, 0, 3, 7])
        self.assertEqual(cells[("202", 1)][3](-300), -2)       # the word's high byte
        self.assertEqual([cells[("033", 1)][2](x) for x in ("-2.3", "0.8", "3.1")],
                         [-3, 1, 4])
        self.assertEqual(cells[("033", 1)][3](0x8400), 4)
        self.assertEqual(cells[("033", 2)][2]("0.705"), 141)
        self.assertEqual(cells[("033", 2)][3](179), 141)
        self.assertEqual([cells[("020", 2)][2](x) for x in ("0.8", "2.3", "4.5")],
                         [1, 3, 6])
        self.assertEqual((cells[("032", 1)][2]("-5.5"), cells[("032", 2)][2]("8.6")),
                         (-7, 11))
        # the frame's side: 032.1 a signed byte as decode() gives it, 032.2
        # centred on 128 (`89`: 00 and 80 where VCDS showed 0.0 and 0.0)
        self.assertEqual((cells[("032", 1)][3](-7), cells[("032", 2)][3](139)),
                         (-7, 11))
        self.assertEqual((cells[("032", 1)][3](0), cells[("032", 2)][3](0x80)),
                         (0, 0))
        self.assertEqual(cells[("006", 4)][2]("-1.6"), -2)
        self.assertEqual([cells[("014", 4)][2](x) for x in ("aktivováno", "deaktiv.")],
                         [1, 0])
        self.assertEqual([cells[("204", 1)][2](x) for x in ("00010000", "00000001")],
                         [1, 0])
        self.assertEqual(ecuframe.vcds_counts([(1.0, ["x", "0.8"]), (2.0, ["", "1.6"])],
                                              1, cells[("033", 1)][2]), [])


class TheKnockControlsOwnCounts(unittest.TestCase):
    """0x6B6's page 11 (release 19): counts that turn over, a slot a frame."""

    @staticmethod
    def rows(frames):
        Row = ecuframe.Row
        return [Row(0.44 * i, i & 15, 0, m59bus.decode(m59bus.REST, bytes((0xB0 | i & 15, *b))))
                for i, b in enumerate(frames)]

    def test_no_page_no_counts(self):
        self.assertIsNone(ecuframe.own_counts([ecuframe.Row(0.0, 0, 0, {"intake": 100})]))

    def test_the_counts_are_the_steps_between_two_frames_of_a_slot(self):
        at = lambda slot, deg=119: (deg - 78) << 2 | slot     # noqa: E731
        frames = [(at(0), 250, 0, 9, 0xF0, 0xFF, 177), (at(1), 4, 0, 0, 0x10, 0x00, 177),
                  (at(2), 0, 0, 0, 0x30, 0x00, 177), (at(3), 7, 1, 0, 0x50, 0x00, 177),
                  # slot 0 turns over at 256: 250 -> 3 is 9 knocks; its put back 9 -> 10
                  (at(0), 3, 0, 10, 0x70, 0x00, 177), (at(1), 4, 0, 0, 0x90, 0x00, 177),
                  (at(2), 2, 1, 0, 0xB0, 0x00, 178), (at(3), 7, 1, 2, 0xD0, 0x00, 177)]
        own = ecuframe.own_counts(self.rows(frames))
        self.assertEqual(own["cylinders"], {1: [9, 0, 1], 3: [0, 0, 0], 4: [2, 1, 0], 2: [0, 0, 2]})
        self.assertEqual(own["judged"], (0xD0 - 0xFFF0) & 0xFFFF)      # the word turns over too
        self.assertEqual((own["frames"], dict(own["edge"]), own["learnt"]), (8, {177: 7, 178: 1}, [119]))
        out = io.StringIO()
        ecuframe.report_own_counts(self.rows(frames), out, found=[(1.0, 1, 3.0, "knock"), (2.0, 2, 9.0, "put back")])
        text = out.getvalue()
        # each slot's counts cover the 128 ignitions between its two frames: 4 * 128 / 4 over 12 knocks
        self.assertEqual(own["over"], {1: 128, 3: 128, 4: 128, 2: 128})
        self.assertIn("224 ignitions judged from the page's first frame to its last, a knock decided in one "
                      "of 11 of the ignitions the counts cover", text)
        self.assertRegex(text, r"\n +1 +9 +0 +1 +128 +1 / 0\n")
        self.assertRegex(text, r"\n +2 +0 +0 +2 +128 +0 / 1\n")
        self.assertIn("177 in 7 frames, 178 in 1 frames; the place the ECU has learnt for it 119 degCA", text)

    def test_no_rate_before_every_slot_has_come_twice(self):
        """The audit's A035.3: four pages are four beginnings and no count."""
        at = lambda slot: (119 - 78) << 2 | slot     # noqa: E731
        four = [(at(k), 4 * k, 0, 0, 80 * k, 0, 177) for k in range(4)]
        own = ecuframe.own_counts(self.rows(four))
        self.assertEqual((own["judged"], set(own["over"].values())), (240, {0}))
        out = io.StringIO()
        ecuframe.report_own_counts(self.rows(four), out)
        self.assertIn("no rate: cylinder 1, cylinder 2, cylinder 3, cylinder 4 came once or never", out.getvalue())
        self.assertNotIn("in one of", out.getvalue())
        # eight pages, 80 judged and 4 knocks of one slot a page: 16 knocks over 4 * 320 / 4, one in 20
        eight = [(at(k % 4), 4 * (k // 4), 0, 0, 80 * k & 255, 80 * k >> 8, 177) for k in range(8)]
        out = io.StringIO()
        ecuframe.report_own_counts(self.rows(eight), out)
        self.assertIn("a knock decided in one of 20 of the ignitions", out.getvalue())

    def heard(self, *pages):
        """Page 13's rows, `HEARD_LATE` never reached: a page a half second."""
        return [ecuframe.Row(0.5 * i, i & 15, 0, m59bus.decode(m59bus.REST, bytes((0xD0 | i & 15, *b))))
                for i, b in enumerate(pages)]

    def test_how_loud_each_decided_knock_was(self):
        e = lambda n, slot, loud, limit: ((n & 63) << 2 | slot, loud, limit)     # noqa: E731
        self.assertIsNone(ecuframe.loudness([ecuframe.Row(0.0, 0, 0, {"intake": 100})]))
        before = (*e(254, 0, 90, 80), *e(255, 0, 91, 80), 255)       # decided before the capture's first page
        two = (*e(0, 3, 30, 20), *e(1, 3, 33, 22), 2)                # the count turns over: 256, 257, one waits
        last = (*e(1, 3, 33, 22), *e(2, 1, 24, 25), 2)               # shown again, and the third by the level
        rows = self.heard(before, before, two, last, last)
        # the time is the page's whose count has the knock, not the page's that brings its record
        self.assertEqual(ecuframe.loudness(rows), [(1.0, False, 2, 30, 20), (1.0, False, 2, 33, 22),
                                                   (1.0, False, 3, 24, 25)])
        # the rise of the retard says when; a stored one put back is no knock's
        found = [(0.1, 2, 9.0, "put back"), (0.7, 2, 3.0, "knock"), (0.8, 2, 3.0, "knock"), (1.45, 1, 3.0, "knock")]
        self.assertEqual([k[:3] for k in ecuframe.loudness(rows, found)],
                         [(0.7, True, 2), (0.8, True, 2), (1.0, False, 3)])
        out = io.StringIO()
        ecuframe.report_loudness(rows, found, out)
        text = out.getvalue()
        self.assertIn("went on by 3, 3 records came;", text)
        self.assertRegex(text, r" 0\.7 s   2   1\.50 \(30 / 20\), 1\.50 \(33 / 22\)\n")
        self.assertRegex(text, r" 0\.5-1\.0 s   3   0\.96 \(24 / 25\) by the level outright   \(decided in that stretch by "
                               r"the count, 0 rises of the retard in it; 0 of 1 with one known for its own\)")

    def test_a_lost_page_moves_no_knock_to_an_earlier_rise(self):
        # the audit's A036.5: four of cylinder 1's, 0.52 s a page, the count 0 1 1 3 4 4
        def page(i, n):
            e = lambda j: ((j & 63) << 2, 30 + j, 25) if j > 0 else (0, 0, 0)     # noqa: E731
            return ecuframe.Row(i * 0.52, 0, 0, ecuframe.busframes.fields_of(
                ecuframe.busframes.m59bus.REST, bytes([0xD3 + 4 * (i % 4), *e(n - 1), *e(n), n]))[3])
        rows = [page(i, n) for i, n in enumerate((0, 1, 1, 3, 4, 4))]
        rises = (0.25, 1.2, 1.4, 1.8)
        found = [(t, 1, 3.0, "knock") for t in rises]
        self.assertEqual([k[:2] for k in ecuframe.loudness(rows, found)], [(t, True) for t in rises])
        # begun behind the first knock: its rise is nobody's
        self.assertEqual([(k.loud, k.rise) for k in ecuframe.heard_knocks(rows[1:], found)[0]],
                         [(32, 1.2), (33, 1.4), (34, 1.8)])
        # a page lost: one record never comes, and whose the three rises are is not said
        got, lost, silent = ecuframe.heard_knocks(rows[:3] + rows[4:], found)
        self.assertEqual([(k.loud, k.rise) for k in got], [(31, 0.25), (33, None), (34, None)])
        self.assertEqual([tuple(round(t, 2) for t in s) for s in lost], [(1.04, 2.08)])
        self.assertEqual(silent, [])
        out = io.StringIO()
        ecuframe.report_loudness(rows[:3] + rows[4:], found, out)
        self.assertIn("went on by 4, 3 records came, 1 never did (between 1.0 and 2.1 s)", out.getvalue())
        self.assertIn("3 rises of the retard in it; 0 of 2 with one known", out.getvalue())
        # one rise for the two knocks of a stretch: not said whose (A036.6)
        self.assertEqual([k.rise for k in ecuframe.heard_knocks(rows[2:], [found[1], found[3]])[0]], [None, None, 1.8])

    def test_a_knock_not_known_of_competes_for_a_rise_behind_the_first_page(self):
        # the audit's A036.5, round 1: 0.52 s a page, a rise 10 ms behind a page
        def page(i, n, level=30):
            e = lambda j: ((j & 63) << 2, level + j, 25) if j > 0 else (0, 0, 0)     # noqa: E731
            return ecuframe.Row(i * 0.52, 0, 0, ecuframe.busframes.fields_of(
                ecuframe.busframes.m59bus.REST, bytes([0xD3 + 4 * (i % 4), *e(n - 1), *e(n), n]))[3])
        told = lambda rows, *times: [(k.loud, k.rise) for k in ecuframe.heard_knocks(rows, [(t, 1, 3.0, "knock") for t in times])[0]]     # noqa: E731
        rows = [page(i, i) for i in range(3)]
        self.assertEqual(told(rows, 0.53), [(31, None), (32, None)])
        self.assertEqual(told(rows[1:], 0.53), [(32, None)])                    # less heard is no more known
        self.assertEqual(told(rows[1:], 0.9), [(32, 0.9)])
        self.assertEqual(told(rows[1:], 0.53, 0.9), [(32, None)])               # one of the two is, and which is not known
        self.assertEqual(told([rows[0], page(1, 1)], 0.01), [(31, 0.01)])       # the count at nought: nothing before it
        self.assertEqual(told([rows[0], page(6, 1), page(7, 2)], 3.13), [(32, None)])
        # the same count behind a silence, and other knocks under its numbers; and a count gone back
        for rows, gap in (([page(0, 0), page(1, 2), page(121, 2, 40)], (0.52, 62.92)), ([page(0, 0), page(1, 2), page(2, 1)], (0.52, 1.04))):
            got, lost, silent = ecuframe.heard_knocks(rows)
            self.assertEqual(([k.loud for k in got], lost), ([31, 32], []))
            self.assertEqual([tuple(round(t, 2) for t in s) for s in silent], [gap])

    def test_a_silence_is_bridged_by_a_record_alone(self):
        # the audit's A036.5, resumed: the same count behind a minute of silence, the pages next to it with no number in common
        def page(i, last, level=30):
            e = lambda j: ((j & 63) << 2 | (j - 1) % 4, level + j, 25) if j > 0 else (0, 0, 0)     # noqa: E731
            return ecuframe.Row(round(i * 0.52, 2), 0, 0, ecuframe.busframes.fields_of(
                ecuframe.busframes.m59bus.REST, bytes([0xD3 + 4 * (i % 4), *e(last - 1), *e(last), 6 if last else 0]))[3])
        rises = [(t, c, 3.0, "knock") for t, c in zip((.08, .09, .10, .11, .16, .17), (1, 3, 4, 2, 1, 3))]
        before = [page(0, 0), page(1, 2), page(2, 4)]
        for behind, levels, gap, lost in (
                ([page(3, 6)], range(31, 37), [], 0),                                          # no silence
                ([page(122, 4), page(123, 6)], range(31, 37), [], 0),                          # 3 and 4 again as they were
                ([page(122, 6)], range(31, 35), [(1.04, 63.44)], 2),                           # 5 and 6 alone: nobody's word whose
                ([page(122, 2, 40), page(123, 4, 40), page(124, 6, 40)], range(31, 35), [(1.04, 63.44)], 2),      # his
                ([page(122, 6, 40), page(123, 2, 40)], range(31, 35), [(1.04, 63.44)], 2)):    # contradicted a page later
            got, gone, silent = ecuframe.heard_knocks(before + behind, rises)
            self.assertEqual(([k.loud for k in got], silent, gone), (list(levels), gap, [(0.0, 0.52)] * lost))
            self.assertTrue(all(k.until <= 0.52 for k in got))
        # two silences, the first with pages behind it that agree: the beginning is put in the second
        got, gone, silent = ecuframe.heard_knocks(before + [page(20, 4), page(140, 2, 40)], rises)
        self.assertEqual(([k.loud for k in got], silent), ([31, 32, 33, 34], [(10.4, 72.8)]))

    def test_a_count_turned_over_to_nought_is_a_count(self):
        # the audit's A036.5a: the same from every count the capture may begin at, 250 on to 0 among them
        def page(i, base, last, begun):
            e = lambda j: ((base + j & 63) << 2 | (j - 1) % 4, 30 + j, 25) if j > 0 or begun else (0, 0, 0)     # noqa: E731
            return ecuframe.Row(round(i * 0.52, 2), 0, 0, ecuframe.busframes.fields_of(
                ecuframe.busframes.m59bus.REST,
                bytes([0xD3 + 4 * (i % 4), *e(last - 1), *e(last), base + last & 0xFF]))[3])
        rises = [(t, c, 3.0, "knock") for t, c in zip((.12, .16, .20, .24, .28, .32), (1, 3, 4, 2, 1, 3))]
        for base in range(256):
            for begun in (True, False) if base == 0 else (True,):           # nought turned over, and nought at the start
                before = [page(i, base, last, begun) for i, last in ((0, 0), (1, 2), (2, 6))]
                before[2] = page(2, base, 4, begun)._replace(
                    fields=dict(page(2, base, 4, begun).fields, heard_n=base + 6 & 0xFF))
                got, lost, silent = ecuframe.heard_knocks(before + [page(122, base, 6, begun)], rises)
                self.assertEqual(([k.loud for k in got], lost, silent),
                                 ([31, 32, 33, 34], [(0.52, 1.04)] * 2, [(1.04, 63.44)]), (base, begun))
                self.assertTrue(all(k.rise is None or k.loud < 35 for k in got))
        # nought that has not moved and shows nothing is empty: a silence in it is none
        rows = [page(0, 0, 0, False), page(120, 0, 0, False), page(121, 0, 1, False)]
        got, lost, silent = ecuframe.heard_knocks(rows)
        self.assertEqual(([k.loud for k in got], lost, silent), ([31], [], []))
        # and so is a nought the ECU began anew at (A036.5b), from any count and through more silences than one
        for base in range(1, 128):
            old = page(0, base, 0, True)
            anew = [r._replace(t=r.t + 0.52) for r in (page(0, 0, 0, False), page(120, 0, 0, False), page(240, 0, 0, False), page(241, 0, 1, False))]
            got, lost, silent = ecuframe.heard_knocks([old, *anew], [(125.33, 1, 3.0, "knock")])
            self.assertEqual(([(k.loud, k.rise) for k in got], lost, silent), ([(31, 125.33)], [], [(0.0, 0.52)]), base)
            # and once it counts, a silence in it is one again: gone round to nought too
            got, lost, silent = ecuframe.heard_knocks([old, *anew, page(400, 0, 1, False)._replace(fields=page(400, 0, 3, False).fields)])
            self.assertEqual((len(got), len(silent)), (1, 2), base)
        # nought with a record behind the silence and none before it: it has gone round, and nobody knows when
        self.assertEqual(ecuframe.heard_knocks([rows[0], page(120, 0, 0, True)]), ([], [], [(0.0, 62.4)]))

    def test_what_is_said_is_what_every_pairing_says(self):
        """Every pairing in order of as many rises as can be, with nought to all the rises behind the first page a knock's
        not known of: a rise is a knock's where all of them have it so, and nowhere else."""
        def pairings(windows, rises):
            best = [[]]

            def on(i, k, so_far):
                if i == len(windows):
                    if len(so_far) > len(best[0]):
                        best[:] = [so_far]
                    elif len(so_far) == len(best[0]):
                        best.append(so_far)
                    return
                on(i + 1, k, so_far)
                for j in range(k, len(rises)):
                    if windows[i][0] <= rises[j] <= windows[i][1]:
                        on(i + 1, j + 1, so_far + [(i, j)])
            on(0, 0, [])
            return best
        dice, given, withheld = random.Random(36), 0, 0
        for _ in range(500):
            n = base = dice.randrange(1, 200)
            counts = [n := n + dice.choice((0, 0, 1, 1, 2)) for _ in range(dice.randrange(1, 4))]
            rows = [ecuframe.Row(i * 0.52, 0, 0, dict(heard_n=k, **{f"heard_{x}{j}": v for j in (0, 1) for x, v in
                    (("at", ((k - 1 + j) & 63) << 2), ("loud", 30), ("limit", 25))})) for i, k in enumerate([base, *counts])]
            rises = sorted(round(dice.uniform(-0.1, 0.52 * len(counts) + 0.1), 3) for _ in range(dice.randrange(5)))
            windows = [(0.52 * i - ecuframe.HEARD_EARLY, 0.52 * (i + 1) + ecuframe.HEARD_LATE)
                       for i, (a, b) in enumerate(zip([base, *counts], counts)) for _ in range(b - a)]
            near, sure = sum(t <= ecuframe.HEARD_LATE for t in rises), None
            for g in range(near + 1):
                for one in pairings([(-1.0, ecuframe.HEARD_LATE)] * g + windows, rises):
                    this = {i - g: rises[j] for i, j in one if i >= g}.items()
                    sure = set(this) if sure is None else sure & this
            got = {k.at - 1: k.rise for k in ecuframe.heard_knocks(rows, [(t, 1, 3.0, "knock") for t in rises])[0]}
            said = {(i, t) for i, t in got.items() if t is not None}
            self.assertEqual((len(got), said), (len(windows), sure), (counts, rises))
            given, withheld = given + len(said), withheld + len(got) - len(said)
        self.assertGreater(min(given, withheld), 100)

    def test_a_silence_of_the_page_begins_the_count_anew(self):
        e = lambda n, loud: ((n & 63) << 2 | 1, loud, 20)     # noqa: E731
        rows = self.heard((*e(39, 30), *e(40, 31), 40), (0, 0, 0, 0, 0, 0, 0), (0, 0, 0, *e(1, 25), 1))
        rows[1:] = [r._replace(t=r.t + 60.0) for r in rows[1:]]
        got, lost, silent = ecuframe.heard_knocks(rows)
        self.assertEqual(([(k.cylinder, k.loud) for k in got], lost, len(silent)), ([(3, 25)], [], 1))
        rows[1] = rows[0]._replace(t=rows[1].t)               # the same count behind it: nothing decided
        self.assertEqual(ecuframe.heard_knocks(rows[:2]), ([], [], []))

    def test_the_edge_with_the_engine_stopped_is_kept_apart(self):
        at = lambda slot: (119 - 78) << 2 | slot     # noqa: E731
        frames = [(at(k % 4), 0, 0, 0, 0, 0, 0 if k < 4 else 177) for k in range(8)]
        rows = self.rows(frames)
        bursts = [(0.01 * i, 0 if i < 170 else 820) for i in range(400)]
        own = ecuframe.own_counts(rows, bursts)
        self.assertEqual((dict(own["edge"]), dict(own["edge_still"])), ({177: 4}, {0: 4}))


if __name__ == "__main__":
    unittest.main()


class _Run:
    """What `names_against()` asks of a `cylscan.Run`: stroke times, the
    mark's verdict and a name for each stroke (cylinder 1 at stroke 0)."""

    def __init__(self, t0, strokes, period=0.0375, named=True, first=1):
        self.T = [t0 + i * period for i in range(strokes)]
        self.named = named
        self.first = ecuframe.FIRING.index(first)

    def cyl(self, i):
        return ecuframe.FIRING[(self.first + i) % 4]


def counted(n, run, lag=0, rough=None):
    """Frames whose counter names the stroke under way in `run` `lag`
    firing steps behind; each roughness word as `rough` gives it."""
    rough = rough or {}

    def cells(k):
        t = 0.005 + 0.01 * k
        i = max(0, int((t - run.T[0]) / (run.T[1] - run.T[0])))
        cyl = ecuframe.FIRING[(ecuframe.FIRING.index(run.cyl(i)) - lag) % 4]
        counter = next(c for c, y in ecuframe.COUNTER_CYL.items() if y == cyl)
        out = {"cyl": counter, "batch": (k // 4) % 8}
        out.update({f"rough{c}": v for c, v in rough.items()})
        return out
    return rows_of(capture(n, cells))[0]


# --- the second frame, 0x6B1 ------------------------------------------------

def engine2(k):
    """`engine()`'s cells and the second frame's at burst k: the air, the
    plate and the spark stepping about every half second or so, the rest
    slow; one fault stored."""
    c = dict(engine(k))
    c.update({
        "air": 40 + 4 * _jump(k // 60, 11, 6), "load_raw": 5000 + k % 7, "plate": 4 + 3 * _jump(k // 70, 12, 4),
        "spark": 70 + 4 * _jump(k // 50, 13, 5), "spark_all": 70,
        "cap": 21000, "supply": 190 + 3 * _jump(k // 90, 14, 3), "intake": 2 * (32 + 26) + 1,
        "idle_set": 78, "idle_c5": 0x41 if k >= 3000 else 0x01, "idle_c4": 0x02,
        "idle_reg": 0x8000 - 200 + 60 * _jump(k // 80, 15, 5),
        "idle_learnt": 0x8000 - 2400, "misf_sum": k // 4000, "rear_term": -3 if k >= 2000 else 0,
        "knock_s0": 2 + 3 * _jump(k // 60, 16, 4), "knock_s1": 2, "knock_s2": 3, "knock_s3": 2,
        "loop_front": 0x05 if k >= 1500 else 0x04, "loop_rear": 0x02,
        "evap_duty": 53 + 4 * _jump(k // 100, 17, 4), "evap_lambda": 10, "evap_flow": 300,
        "evap_state": 1, "ready": 0x65, "ready4": 0,
        "heat_front": 21, "heat_front_on": 1, "heat_rear": 17, "heat_rear_on": 1 if k >= 1000 else 0,
        "since": 1234, "run_lo": 1255 & 0xFF, "run_hi": 1255 >> 8,
        "faults": 1, "fault_i": 0, "fault_code": 0x0327, "fault_state": 0x01,
        "fault_obd": 0, "fault_count": 2})
    return c


def _gs2(name, c):
    return f"{m59tel.scaled2(name, c[name]):.2f}"


#: what VCDS would print of `engine2()`'s cells
SHOWN2 = dict(SHOWN, **{
    "003": lambda c: ["800", _gs2("air", c), f"{0.434 * c['plate']:.1f}",
                      f"{0.75 * (96 - c['spark']):.1f}"],
    "004": lambda c: ["800", f"{0.07 * c['supply']:.3f}", "96.0",
                      f"{1.5 * ((c['intake'] >> 1) - 32):.1f}"],
    "055": lambda c: ["790", _gs2("idle_reg", c), _gs2("idle_learnt", c),
                      f"0{c['idle_c5'] >> 6 & 1}{c['idle_c4'] >> 1 & 1}{c['idle_c5'] & 1}"],
    "056": lambda c: ["790", f"{10 * c['idle_set']}", _gs2("idle_reg", c),
                      f"0{c['idle_c5'] >> 6 & 1}{c['idle_c4'] >> 1 & 1}{c['idle_c5'] & 1}"],
    "014": lambda c: ["800", "20.3", f"{c['misf_sum']}",
                      "aktivováno" if c["counting"] else "deaktiv."],
    "026": lambda c: [f"{0.157 * c[f'knock_s{i}']:.3f}" for i in range(4)],
    "037": lambda c: ["21.8", f"{0.005 * (c['rear'] - 38):.3f}",
                      f"{10.0 * c['rear_term']:.1f}", "R1-S2 OK"],
    "030": lambda c: [f"{c['heat_front_on'] & 1}{c['loop_front'] & 1}{c['loop_front'] >> 2 & 1}",
                      f"{c['heat_rear_on'] & 1}{c['loop_front'] >> 1 & 1}{c['loop_rear'] >> 1 & 1}",
                      "", ""],
    "070": lambda c: [f"{100 * c['evap_duty'] / 256:.1f}", f"{100 * c['evap_lambda'] / 128:.1f}",
                      _gs2("evap_flow", c), "TEV OK"],
    "041": lambda c: [f"{0.255 * min(255, c['heat_front'] * 1291 >> 8):.1f}",
                      "kattop1zap" if c["heat_front_on"] & 1 else "kattop1vyp",
                      f"{0.255 * min(255, c['heat_rear'] * 1291 >> 8):.1f}",
                      "kattop2zap" if c["heat_rear_on"] & 1 else "kattop2vyp"],
})


def capture2(n, cells=engine2, lose=(), lose2=(), first=0, start_ms=1000,
             second_after=5):
    """`capture()` with the second frame behind the first of every burst
    (the same millisecond on the adapter's clock, or `second_after` ms
    after the burst); `lose2`: bursts whose 0x6B1 the adapter dropped."""
    out = []
    for k in range(n):
        ms = start_ms + 10 * k
        out.append(burst(ms))
        c = cells(k)
        if k not in lose:
            out.append(Frame(ms + 5, m59tel.CAN_ID, m59tel.encode((first + k) & 15, c)))
        if k not in lose2:
            out.append(Frame(ms + second_after, m59tel.CAN_ID2,
                             m59tel.encode2((first + k) & 15, c)))
    return out


class SecondFrame(unittest.TestCase):
    def test_the_two_frames_have_no_name_in_common(self):
        """`--vcds` and `series()` find a cell by its name alone."""
        first = {f.name for page in m59tel.LAYOUT.values() for f in page}
        second = {f.name for page in m59tel.LAYOUT2.values() for f in page}
        self.assertEqual(first & second, set())
        derived = {"idle_state", "loop1", "loop2", "heat1", "heat2"}
        self.assertEqual(derived & (first | second), set())
        for cell in ecuframe.VCDS_CELLS2:
            self.assertIn(cell[2], second | derived, cell[:3])

    def test_every_page_is_decoded_and_the_first_frame_reads_as_before(self):
        frames = capture2(16)
        rows, bursts, second = ecuframe.read_both("synthetic", frames)
        self.assertEqual((rows, bursts), ecuframe.read("synthetic", frames))
        self.assertEqual(len(rows), 16)
        self.assertEqual([r.page for r in second], list(range(8)) * 2)
        self.assertEqual([r.counter for r in second], list(range(16)))
        self.assertEqual(second[0].t, 0.005)
        self.assertEqual(second[0].fields["air"], engine2(0)["air"])
        self.assertEqual(second[1].fields["supply"], engine2(1)["supply"])
        self.assertEqual(second[2].fields["idle_learnt"], 0x8000 - 2400)
        self.assertEqual(second[3].fields["knock_s2"], 3)
        self.assertEqual(second[5].fields["fault_code"], 0x0327)
        self.assertEqual(second[6].fields["evap_lambda"], 10)
        self.assertEqual(second[7].fields["since"], 1234)

    def test_the_digits_vcds_makes_of_the_state_bytes(self):
        d = ecuframe._derived
        self.assertEqual(d(1, {"idle_c5": 0x41, "idle_c4": 0x02})["idle_state"], 0b111)
        self.assertEqual(d(1, {"idle_c5": 0x40, "idle_c4": 0x00})["idle_state"], 0b100)
        self.assertEqual(d(1, {"idle_c5": 0xBE, "idle_c4": 0xFD})["idle_state"], 0)
        self.assertEqual(d(3, {"loop_front": 0x01, "loop_rear": 0})["loop1"], 0b10)
        self.assertEqual(d(3, {"loop_front": 0x04, "loop_rear": 0})["loop1"], 0b01)
        self.assertEqual(d(3, {"loop_front": 0x02, "loop_rear": 0})["loop2"], 0b10)
        self.assertEqual(d(3, {"loop_front": 0x00, "loop_rear": 2})["loop2"], 0b01)
        self.assertEqual(d(7, {"heat_front_on": 0xFE, "heat_rear_on": 1}),
                         {"heat1": 0, "heat2": 1})
        self.assertEqual(d(0, {}), {})

    def test_the_catch_and_the_place_behind_the_first_frame(self):
        rows, bursts, second = ecuframe.read_both(
            "synthetic", capture2(800, lose2=(40, 41, 300)))
        c = ecuframe.caught(second, [])
        self.assertEqual((c["frames"], c["lost"], c["repeats"]), (797, 3, 0))
        self.assertEqual([c["pages"][p] for p in range(8)],
                         [99, 99, 100, 100, 99, 100, 100, 100])
        self.assertEqual(ecuframe.paired(rows, second), 797)

    def test_a_second_frame_far_from_its_first_is_not_behind_it(self):
        rows, _, second = ecuframe.read_both("synthetic", capture2(80, second_after=11))
        self.assertEqual(ecuframe.paired(rows, second), 0)
        rows, _, second = ecuframe.read_both("synthetic", capture2(80, lose=(8, 9)))
        self.assertEqual(ecuframe.paired(rows, second), 78)

    def test_the_report_has_the_second_frames_part(self):
        rows, bursts, second = ecuframe.read_both("synthetic", capture2(1600))
        out = io.StringIO()
        ecuframe.report("x_z1.txt", rows, bursts, out, second)
        text = out.getvalue()
        self.assertIn("x_z1.txt: 0x6B1, the ECU's second frame", text)
        self.assertIn("1,600, 100.0 % of 0x6B0's; 0 lost by the counter", text)
        self.assertIn("100.0 % straight behind the 0x6B0 of their burst", text)
        self.assertIn("0: 200  1: 200  2: 200  3: 200  4: 200  5: 200  6: 200  7: 200", text)
        self.assertRegex(text, r"the air \(003\.2\) +\d\.\d\d g/s at the first frame")
        self.assertRegex(text, r"the idle speed asked for \(056\.2\) +780 /min")
        self.assertIn("the fault memory at the end: P0327 (VCDS 16711) knock sensor 1 (G61): signal too low -- sporadic, "
                      "pending, filed 2 times (1 record filed or changed", text)
        out = io.StringIO()
        ecuframe.report("x_z1.txt", rows, bursts, out)
        self.assertNotIn("0x6B1", out.getvalue())

    def test_the_dump_of_the_second_frame(self):
        _, _, second = ecuframe.read_both("synthetic", capture2(16))
        out = io.StringIO()
        ecuframe.report_dump_second(second, out=out)
        lines = out.getvalue().splitlines()
        self.assertEqual(len(lines), 16)
        self.assertIn("page 0  air ", lines[0])
        self.assertIn("idle_set 780 /min", lines[1])
        self.assertIn("idle_c5 00000001", lines[1])
        self.assertIn("idle_state 011", lines[1])
        self.assertIn("loop1 01  loop2 01", lines[3])
        self.assertIn("since 1234  run_hi 4  heat1 1  heat2 0  run_time 125.50 h", lines[7])
        self.assertIn("loop_rear 00000010  run_lo 231  loop1", lines[3])
        self.assertNotIn("run_time", lines[15])      # no low byte behind it yet
        self.assertIn("page 5  P0327, sporadic, pending, filed 2 times, record 1 of 1",
                      lines[5])
        out = io.StringIO()
        ecuframe.report_dump_second(second, page=6, t0=0.1, out=out)
        self.assertEqual(len(out.getvalue().splitlines()), 1)

    def test_main_reads_the_second_frame(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tel3_z1.txt")
            with open(path, "w") as fh:
                for f in capture2(400):
                    fh.write(f"t{f.can_id:03X}8{f.data.hex().upper()}"
                             f"{f.ts_ms & 0xFFFF:04X}\n")
            for args, has in ((["--faults", path], "P0327 (VCDS 16711) knock sensor 1 (G61): signal too low -- sporadic"),
                              (["--dump", "--second", "--page", "5", path], "page 5  P0327"),
                              ([path], "the ECU's second frame")):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(ecuframe.main(args), 0, args)
                self.assertIn(has, out.getvalue())
            first = os.path.join(d, "tel2_z1.txt")
            with open(first, "w") as fh:
                for f in capture(40):
                    fh.write(f"t{f.can_id:03X}8{f.data.hex().upper()}"
                             f"{f.ts_ms & 0xFFFF:04X}\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(ecuframe.main(["--faults", first]), 1)
            self.assertIn("no fault page", out.getvalue())
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                ecuframe.main(["--second", path])


def fault_rows(pages, start=0):
    """Rows of the fault page alone, 80 ms apart from the `start`-th: each
    of `pages` either None (the memory empty), (records, index, code,
    state, obd, count) or the page's fields as a dict."""
    frames = []
    for k, p in enumerate(pages, start):
        fields = {} if p is None else p if isinstance(p, dict) else dict(zip(
            ("faults", "fault_i", "fault_code", "fault_state", "fault_obd",
             "fault_count"), p))
        if p is None:
            fields["fault_i"] = 255
        frames.append(Frame(1000 + 80 * k, m59tel.CAN_ID2, m59tel.encode2(5, fields)))
    return ecuframe.read_both("synthetic", [burst(1000)] + frames)[2]


class FaultMemory(unittest.TestCase):
    KNOCK = (0x0327, 0x01, 0, 1)

    def test_an_empty_memory(self):
        second = fault_rows([None] * 5)
        self.assertEqual(ecuframe.fault_log(second),
                         [ecuframe.Change(0.0, 0, None, None, None)])
        self.assertEqual(ecuframe.fault_memory(second), (0, {}))

    def test_a_record_is_taken_on_its_second_showing(self):
        second = fault_rows([None, None, (1, 0) + self.KNOCK])
        self.assertEqual(ecuframe.fault_memory(second), (0, {}))
        second = fault_rows([None, None, (1, 0) + self.KNOCK, (1, 0) + self.KNOCK])
        log = ecuframe.fault_log(second)
        self.assertEqual([(c.records, c.index) for c in log], [(0, None), (1, None), (1, 0)])
        self.assertAlmostEqual(log[1].t, 0.16)
        self.assertAlmostEqual(log[1].since, 0.08)  # the page before still showed none
        self.assertIsNone(log[0].since)             # as the capture found it
        self.assertAlmostEqual(log[2].t, 0.16)      # when it was first shown
        self.assertIsNone(log[2].since)             # new: the count dates it
        self.assertEqual(log[2].record, ecuframe.Record(*self.KNOCK))
        self.assertEqual(ecuframe.fault_memory(second),
                         (1, {0: ecuframe.Record(*self.KNOCK)}))

    def test_a_record_caught_while_it_was_written_is_not_taken(self):
        half = (1, 0, 0x0327, 0x01, 0, 0)
        whole = (1, 0) + self.KNOCK
        log = ecuframe.fault_log(fault_rows([half, whole, whole, whole]))
        self.assertEqual([c.record for c in log if c.index == 0],
                         [ecuframe.Record(*self.KNOCK)])

    def test_two_records_come_round_in_turn_and_a_change_is_logged(self):
        other = (0x0102, 0x44, 4, 3)
        pages = [(2, 0) + self.KNOCK, (2, 1) + other] * 3
        present = (0x0327, 0x41, 1, 2)             # filed again, the test failing now
        pages += [(2, 0) + present, (2, 1) + other] * 2
        second = fault_rows(pages)
        log = ecuframe.fault_log(second)
        self.assertEqual([(c.index, c.record) for c in log if c.index is not None],
                         [(0, ecuframe.Record(*self.KNOCK)), (1, ecuframe.Record(*other)),
                          (0, ecuframe.Record(*present))])
        self.assertAlmostEqual(log[-1].t, 0.48)
        self.assertAlmostEqual(log[-1].since, 0.32)  # its own showing before
        self.assertEqual(ecuframe.fault_memory(second),
                         (2, {0: ecuframe.Record(*present), 1: ecuframe.Record(*other)}))

    def test_clearing_empties_it(self):
        pages = [(1, 0) + self.KNOCK] * 3 + [None] * 3
        second = fault_rows(pages)
        log = ecuframe.fault_log(second)
        self.assertEqual([(c.records, c.index) for c in log], [(1, None), (1, 0), (0, None)])
        self.assertEqual(ecuframe.fault_memory(second), (0, {}))

    def test_a_clearing_over_can_is_the_empty_pages_count_one_more(self):
        empty = lambda n: dict(faults=0, fault_i=255, cleared=n)  # noqa: E731
        # no count on a page with a record; nought throughout prints nothing
        second = fault_rows([(1, 0) + self.KNOCK] * 3 + [None] * 3)
        self.assertEqual(ecuframe.clear_log(second), [ecuframe.Cleared(0.24, 0, None)])
        self.assertEqual(ecuframe.clear_lines(second), [])
        # a record, then the memory empty and the count at 1: taken on the
        # second page that says so, dated between the pages
        pages = [empty(0)] * 2 + [(1, 0) + self.KNOCK] * 2 + [empty(1)] * 2
        second = fault_rows(pages)
        log = ecuframe.clear_log(second)
        self.assertEqual([c.count for c in log], [0, 1])
        self.assertIsNone(log[0].since)
        self.assertAlmostEqual(log[1].t, 0.32)
        self.assertAlmostEqual(log[1].since, 0.24)
        out = io.StringIO()
        self.assertTrue(ecuframe.report_faults("x_z1.txt", second, out))
        text = out.getvalue()
        self.assertIn(f"cleared over CAN -- the count the empty page carries, how "
                      f"often the ECU's own clearing ran on 0x6B8", text)
        self.assertIn("0.00 s  0  -- as the capture found it\n", text)
        self.assertIn("0.32 s  0 -> 1  -- a clearing ran to its end, in the "
                      "0.08 s since 0.24 s\n", text)
        self.assertIn("at the end: empty", text)
        # one page alone that says 1 is not taken
        second = fault_rows([empty(0)] * 2 + [empty(1)] + [empty(0)] * 2)
        self.assertEqual([c.count for c in ecuframe.clear_log(second)], [0])
        # the ignition off and on puts the count back
        second = fault_rows([empty(2)] * 2 + [empty(0)] * 2)
        self.assertIn("2 -> 0  -- the ECU set its CAN up again",
                      "\n".join(ecuframe.clear_lines(second)))

    def test_the_report_words_it_as_vcds_does(self):
        present = (0x1240, 0x41, 1, 7)
        pages = [None] * 2 + [(1, 0) + self.KNOCK] * 2 + [(2, 0) + self.KNOCK,
                                                           (2, 1) + present] * 2
        out = io.StringIO()
        self.assertTrue(ecuframe.report_faults("x_z1.txt", fault_rows(pages), out))
        text = out.getvalue()
        self.assertIn("0.00 s  the memory is empty  -- as the capture found it, "
                      "not dated\n", text)
        self.assertIn("0.16 s  1 record  -- in the 0.08 s since 0.08 s\n", text)
        self.assertIn("2 records  -- in the 0.08 s since 0.24 s\n", text)
        self.assertIn("P0327 (VCDS 16711) knock sensor 1 (G61): signal too low -- sporadic, pending, "
                      "filed 1 times, record 1 of 1",
                      text)
        self.assertIn("2 records", text)
        self.assertIn("P1240 (VCDS 17648) injector of cylinder 4 (N33): open circuit -- present, "
                      "filed 7 times, record 2 of 2", text)
        self.assertIn("at the end: P0327 (VCDS 16711) knock sensor 1 (G61): signal too low -- sporadic, pending, "
                      "filed 1 times; "
                      "P1240 (VCDS 17648) injector of cylinder 4 (N33): open circuit -- present, filed 7 times", text)
        out = io.StringIO()
        self.assertFalse(ecuframe.report_faults("x_z1.txt", [], out))

    INJECTOR = (0x1240, 0x01, 0, 1)

    def readings(self, folder, name, clock="10:00:00", sep="-", **files):
        """A log `name` whose header says `clock`, and beside it a fault
        reading for each of `files` (before=..., after=...): (its clock,
        its lines after the header). The log's path."""
        log = os.path.join(folder, name)
        with open(log, "w", encoding="cp1250", newline="") as f:
            f.write(f"Sobota,19,Prosinec,2026,{clock}:64014-VCID:0,VCDS\r\n")
        for when, (at, lines) in files.items():
            unit = "17" if when.endswith("17") else "01"
            when = when.replace("17", "")
            with open(f"{log[:-4]}{sep}faults-{when}.txt", "w", encoding="utf-8") as f:
                f.write(f"2026-12-19 {at}  unit {unit}, fault memory {when} "
                        f"(read by vcds_log.py)\n" + "\n".join(lines) + "\n")
        return log

    #: the memory empty for 20 s, then injector 4's record to 100 s
    CUT = [None] * 250 + [(1, 0) + INJECTOR] * 1000
    NONE = ["Nenalezena žádná chyba."]
    OPEN = ["1 nalezena chyba:", "17648 - vstrikovaci ventil valec 4 (N34) ",
            "            P1240 - 35-10 - preruseni - Sporadická"]

    def test_the_memories_the_page_showed_in_a_stretch(self):
        second = fault_rows(self.CUT)
        self.assertEqual(ecuframe.memories_between(second, 2.0, 10.0), [(0, ())])
        self.assertEqual(ecuframe.memories_between(second, 15.0, 30.0),
                         [(0, ()), (1, ()), (1, (0x1240,))])
        self.assertEqual(ecuframe.memories_between(second, 50.0, 60.0),
                         [(1, (0x1240,))])
        self.assertIsNone(ecuframe.memories_between(second, 101.0, 140.0))
        self.assertIsNone(ecuframe.memories_between(second, -60.0, -1.0))
        self.assertIsNone(ecuframe.memories_between([], 0.0, 10.0))
        # one page alone is not a memory read twice
        self.assertEqual(ecuframe.memories_between(fault_rows([None]), 0.0, 10.0), [])

    def test_vcds_readings_are_held_to_the_page_at_their_time(self):
        second = fault_rows(self.CUT)
        with tempfile.TemporaryDirectory() as d:
            # the log's time 0 is 5 s of the capture: before at 3 s, after at 65 s
            log = self.readings(d, "vcds-t-003.csv",
                                before=("09:59:58", self.NONE),
                                after=("10:01:00", self.OPEN))
            sets = [(log, {}, 5.0, "given")]
            held = ecuframe.faults_against_vcds(second, sets)
            self.assertEqual([(h.reading.when, round(h.t), h.vcds, h.page, h.agrees)
                              for h in held],
                             [("before", 3, [], (0, ()), True),
                              ("after", 65, [17648], (1, (0x1240,)), True)])
            out = io.StringIO()
            self.assertTrue(ecuframe.report_faults_vcds(second, sets, out))
            text = out.getvalue()
            self.assertIn("vcds-t-003-faults-before.txt  at 3 s: VCDS no code -- "
                          "the page empty -- agrees", text)
            self.assertIn("vcds-t-003-faults-after.txt  at 65 s: VCDS 17648 -- "
                          "the page P1240 (17648) -- agrees", text)
            self.assertIn("every reading held agrees (2)", text)
            # VCDS read while the ECU filed it: either side of the filing agrees
            for at, lines in (("10:00:20", self.NONE), ("10:00:10", self.OPEN)):
                near = self.readings(d, "vcds-n-003.csv", after=(at, lines))
                self.assertEqual([h.agrees for h in ecuframe.faults_against_vcds(
                    second, [(near, {}, 5.0, "given")])], [True], at)
            # another unit's memory is not the engine's
            other = self.readings(d, "vcds-o-003.csv", after17=("10:01:00", self.NONE))
            self.assertEqual(ecuframe.faults_against_vcds(
                second, [(other, {}, 5.0, "given")]), [])
            # as vcds_log.py names them on the laptop
            lap = self.readings(d, "name 3 26-12-19.CSV", sep=" ",
                                after=("10:01:00", self.OPEN))
            self.assertEqual([h.agrees for h in ecuframe.faults_against_vcds(
                second, [(lap, {}, 5.0, "given")])], [True])

    def test_a_reading_the_page_does_not_bear_out(self):
        second = fault_rows(self.CUT)
        two = self.OPEN + ["16684 - zjisteno vynechavani zapalovani ",
                           "            P0300 - 35-00 - "]
        with tempfile.TemporaryDirectory() as d:
            for lines, at, page in ((two, "10:01:00", "the page P1240 (17648)"),
                                    (self.NONE, "10:01:00", "the page P1240 (17648)"),
                                    (self.OPEN, "09:59:58", "the page empty")):
                log = self.readings(d, "vcds-w-003.csv", after=(at, lines))
                out = io.StringIO()
                self.assertFalse(ecuframe.report_faults_vcds(
                    second, [(log, {}, 5.0, "given")], out))
                self.assertIn(f"-- {page} -- DIFFERS", out.getvalue())
                self.assertIn("1 of 1 DIFFER", out.getvalue())
            # nothing to hold: after the capture's end, a log not set, no reading
            late = self.readings(d, "vcds-l-003.csv", after=("10:10:00", self.OPEN))
            for sets, why in (([(late, {}, 5.0, "given")],
                               "not held: the capture holds no fault page then"),
                              ([(late, {}, None, "nothing")],
                               "not held: its log is not set on the capture"),
                              ([(os.path.join(d, "none.csv"), {}, 5.0, "given")],
                               "no fault reading saved beside these logs")):
                out = io.StringIO()
                self.assertFalse(ecuframe.report_faults_vcds(second, sets, out))
                self.assertIn(why, out.getvalue())

    def test_main_holds_the_readings_to_the_page(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tel3_z1.txt")
            with open(path, "w") as fh:
                for f in capture2(3000):         # 30 s, P0327 stored throughout
                    fh.write(f"t{f.can_id:03X}8{f.data.hex().upper()}"
                             f"{f.ts_ms & 0xFFFF:04X}\n")
            knock = ["1 nalezena chyba:", "16711 - snimac klepani 1 (G61) "]
            for lines, code in ((knock, 0), (self.NONE, 1)):
                log = vcds_log(os.path.join(d, "vcds-m-202.csv"), ("202",), 2.0, 20,
                               clock="10:00:00")
                with open(log[:-4] + "-faults-after.txt", "w", encoding="utf-8") as f:
                    f.write("2026-12-19 10:00:21  unit 01, fault memory after\n"
                            + "\n".join(lines) + "\n")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(ecuframe.main(
                        ["--faults", path, "--vcds", log, "--offset", "2"]), code)
                self.assertIn("-- the page P0327 (16711) -- "
                              + ("DIFFERS" if code else "agrees"), out.getvalue())

    def test_a_code_is_worded_as_vcds_did_on_this_car(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, lines in (
                    ("vcds-a-014-faults-after.txt",
                     ["2026-12-16 18:17:14  unit 01, fault memory after",
                      "2 faults found.",
                      "17648 - injector, cylinder 4 (N34) ",
                      "            P1240 - 35-10 - open circuit - Sporadic",
                      "16684 - misfire detected "]),
                    ("vcds-b-014-faults-before.txt",
                     ["17648 - worded another way later"]),
                    ("vcds-b-014.csv", ["16711 - not a fault reading"])):
                with open(os.path.join(folder, name), "w", encoding="utf-8",
                          newline="") as f:
                    f.write("\r\n".join(lines) + "\r\n")
            texts = ecuframe.vcds_texts(folder)
        self.assertEqual(texts, {17648: "injector, cylinder 4 (N34)",
                                 16684: "misfire detected"})
        self.assertEqual(ecuframe.vcds_texts(os.path.join(folder, "gone")), {})
        self.assertEqual(
            ecuframe.fault_words([0x1240, 0x0327, 0x1240, 0x2181], texts),
            ["    P0327  16711  knock sensor 1 (G61): signal too low",
             "    P1240  17648  injector of cylinder 4 (N33): open circuit"
             "  -- VCDS: injector, cylinder 4 (N34)",
             "    P2181  no number of VCDS's"])

    def test_the_report_adds_vcds_wording_from_the_saved_readings(self):
        present = (0x1240, 0x41, 1, 7)
        out = io.StringIO()
        ecuframe.report_faults("x_z1.txt", fault_rows([(1, 0) + present] * 4), out)
        text = out.getvalue()
        self.assertIn("as VCDS worded the code when it read it off this car", text)
        # the corpus holds VCDS's own reading of this one (16/12/2026 among them)
        self.assertRegex(text, r"\n    P1240  17648  injector of cylinder 4 \(N33\): open circuit"
                         r"  -- VCDS: \S.*\(N34\)\n")
        out = io.StringIO()
        ecuframe.report_faults("x_z1.txt", fault_rows([None] * 4), out)
        self.assertNotIn("as VCDS worded", out.getvalue())

    def test_a_lost_page_widens_the_window_and_the_engine_speed_is_said(self):
        pages = [None] * 3 + [(1, 0) + self.KNOCK] * 3
        second = fault_rows(pages)
        del second[2:4]                  # the adapter lost two fault pages
        log = ecuframe.fault_log(second)
        self.assertAlmostEqual(log[1].t, 0.32)
        self.assertAlmostEqual(log[1].since, 0.08)
        out = io.StringIO()
        ecuframe.report_faults("x_z1.txt", second, out,
                               bursts=[(0.01 * k, 3120.0) for k in range(60)])
        self.assertIn("0.32 s  1 record  -- in the 0.24 s since 0.08 s, 3,120 /min\n",
                      out.getvalue())

    # ---- the record's two other parts: what the ECU stored at a filing

    FIRST = dict(fault_part=1, first_a=62, first_b=180, first_time=1234, present=7)
    AGAIN = dict(fault_part=2, last_a=60, last_b=178, last_time=1240, fault_entry=0x6A)
    NEVER = dict(fault_part=2, last_a=0xFE, last_b=0xFE, last_time=0xFEFE, fault_entry=0x6A)

    def rounds(self, n, last=None, records=1, start=0):
        """`n` rounds of the fault page over `records` records, each in
        its three parts."""
        pages = []
        for _ in range(n):
            for i in range(records):
                head = dict(faults=records, fault_i=i)
                pages += [dict(head, fault_part=0, fault_code=0x0327, fault_state=0x01,
                               fault_obd=0, fault_count=1 + i),
                          dict(head, **self.FIRST), dict(head, **(last or self.NEVER))]
        return fault_rows(pages, start=start)

    def test_the_other_parts_do_not_disturb_the_log(self):
        second = self.rounds(3)
        log = ecuframe.fault_log(second)
        self.assertEqual([(c.records, c.index) for c in log], [(1, None), (1, 0)])
        self.assertEqual(log[1].record, ecuframe.Record(0x0327, 0x01, 0, 1))
        # the number of records is every part's: a second one is dated
        # by the very next fault page, whichever part it is
        second = self.rounds(2) + self.rounds(2, records=2, start=6)
        log = ecuframe.fault_log(second)
        self.assertEqual([(c.records, c.index) for c in log],
                         [(1, None), (1, 0), (2, None), (2, 1)])
        self.assertAlmostEqual(log[2].t - log[2].since, 0.08)

    def test_the_history_is_taken_on_its_second_showing(self):
        self.assertEqual(ecuframe.fault_history(self.rounds(1)), {})
        got = ecuframe.fault_history(self.rounds(2))
        self.assertEqual(got, {0: ecuframe.History(
            0x6A, ecuframe.Filing(62, 180, 1234), 7, None)})
        got = ecuframe.fault_history(self.rounds(2, last=self.AGAIN, records=2))
        self.assertEqual(got[1].last, ecuframe.Filing(60, 178, 1240))
        self.assertEqual(sorted(got), [0, 1])
        # a record filed again in the capture: the new filing once two
        # showings agree; and the list emptied forgets it
        second = self.rounds(2) + self.rounds(2, last=self.AGAIN, start=6)
        self.assertEqual(ecuframe.fault_history(second)[0].last,
                         ecuframe.Filing(60, 178, 1240))
        second = self.rounds(2) + fault_rows([None] * 2, start=6)
        self.assertEqual(ecuframe.fault_history(second), {})

    def test_the_report_says_when_by_the_ecus_own_running_time(self):
        second = self.rounds(2, last=self.AGAIN)
        out = io.StringIO()
        ecuframe.report_faults("x_z1.txt", second, out)
        text = out.getvalue()
        self.assertIn("what the ECU stored with each record -- its own running time, "
                      "a count every six minutes, and two cells its entry names "
                      "(raw: --image ORIGINAL names them", text)
        self.assertIn("  record 1, entry 6A: filed first at 123.4 h of the ECU's "
                      "running; cells 62 and 180; present 3.5 s; filed last at "
                      "124.0 h of the ECU's running; cells 60 and 178\n", text)
        # with the running time in the capture, how long before its end;
        # with the image, the cells by their names
        for row in second:
            row.fields["run_time"] = 1255
        image = bytearray(0x8000)
        image[m59tel.FIRST_CELLS + 2 * 0x6A] = 0xA4
        image[m59tel.SECOND_CELLS + 2 * 0x6A] = 0x9B
        out = io.StringIO()
        ecuframe.report_faults("x_z1.txt", second, out, image=bytes(image))
        text = out.getvalue()
        self.assertIn("(125.5 h at the capture's end), and two cells its entry names:",
                      text)
        self.assertIn("filed first at 123.4 h of the ECU's running, 2.1 h before the "
                      "capture's end; the engine speed 2,480 /min, the coolant 87 degC; "
                      "present 3.5 s; filed last at 124.0 h of the ECU's running, 1.5 h "
                      "before the capture's end; the engine speed 2,400 /min, the "
                      "coolant 86 degC", text)
        out = io.StringIO()
        ecuframe.report_faults("x_z1.txt", self.rounds(2), out)
        self.assertIn("present 3.5 s; not filed again", out.getvalue())
        # a part of the page not caught twice is said so, and is neither
        # "not filed again" nor cells at nought (the audit's A022.5)
        whole = ecuframe.fault_history(self.rounds(2))[0]
        for history, said in ((whole._replace(first=None, present=None),
                               "  record 1, entry 6A: the first filing not heard; not filed again"),
                              (whole._replace(entry=None, last=None),
                               "present 3.5 s; whether filed again not heard")):
            with unittest.mock.patch.object(ecuframe, "fault_history", return_value={0: history}):
                self.assertIn(said, "\n".join(ecuframe.history_lines(self.rounds(2))))
        # no other part read: the report as it was
        out = io.StringIO()
        ecuframe.report_faults("x_z1.txt", fault_rows([(1, 0) + self.KNOCK] * 3), out)
        self.assertNotIn("what the ECU stored", out.getvalue())

    # ---- the freeze frames behind the records (release 14)

    SLOT = bytes.fromhex("69 58 01 01 28 00 b0 80 7c 80 80 12 98 0f 00 80")

    def frozen(self, slots, rounds=2, thrown=0, held=None):
        """0x6B6's fault page through `rounds` rounds: one record in its
        three parts, then `slots` in four frames each."""
        import m59bus
        pages = []
        for _ in range(rounds):
            head = dict(faults=1, fault_i=0)
            pages += [dict(head, fault_part=0, fault_code=0x0303, fault_state=0x41,
                           fault_obd=1, fault_count=2),
                      dict(head, **self.FIRST), dict(head, **dict(self.NEVER, fault_entry=0x69))]
            for s, slot in enumerate(slots):
                for c in range(4):
                    pages.append(dict(head, fault_part=3, slot=s, chunk=c,
                                      slot_bytes=slot[5 * c:5 * c + 5] if c < 3 else slot[15:],
                                      slots=len(slots) if held is None else held, thrown=thrown))
        frames = [Frame(1000 + 80 * k, m59bus.REST,
                        bytes((m59bus.FAULT_PAGE << 4 | k & 15,)) + m59tel.encode2(5, p)[1:])
                  for k, p in enumerate(pages)]
        return ecuframe.read_both("synthetic", [burst(1000)] + frames)[2]

    def test_a_freeze_frame_is_read_off_the_page_and_put_in_words(self):
        other = bytes(range(0x30, 0x40))
        slots, held, thrown = ecuframe.freeze_frames(self.frozen([self.SLOT, other], thrown=3))
        self.assertEqual((slots, held, thrown), ({0: self.SLOT, 1: other}, 2, 3))
        # the records' log and their history are as without the slots
        second = self.frozen([self.SLOT])
        self.assertEqual([(c.records, c.index) for c in ecuframe.fault_log(second)],
                         [(1, None), (1, 0)])
        self.assertEqual(ecuframe.fault_history(second)[0].entry, 0x69)
        out = io.StringIO()
        ecuframe.report_faults("x_z1.txt", second, out)
        self.assertIn("the ECU's own freeze frames, 1 of them", out.getvalue())
        self.assertIn("    slot 1 (record 1): entry 69, kind 58, confirmed: 998 /min, the air 40, "
                      "a load of about 24, the coolant 84 C, the lambda controller +0.0 %, the "
                      "adaptation -3.1 %, the road speed 0 raw, the fuel system's state 01 01\n",
                      out.getvalue())
        self.assertNotIn("threw", out.getvalue())

    def test_a_slot_read_once_is_not_taken_and_a_new_count_drops_them(self):
        # one round: every chunk seen once alone
        slots, held, _ = ecuframe.freeze_frames(self.frozen([self.SLOT], rounds=1))
        self.assertEqual((slots, held), ({}, 1))
        self.assertIn("    slot 1: not heard whole",
                      ecuframe.freeze_lines(self.frozen([self.SLOT], rounds=1)))
        # two rounds of two slots, then one round of one: the first two are gone
        second = self.frozen([self.SLOT, self.SLOT]) + self.frozen([bytes(16)], rounds=1)
        self.assertEqual(ecuframe.freeze_frames(second)[:2], ({}, 1))

    def pages(self, *pages):
        """A `Freeze` fed so many pages, 0.36 s apart."""
        reader = ecuframe.Freeze()
        for k, f in enumerate(pages):
            reader.take(f, 0.36 * k)
        return reader

    @staticmethod
    def chunk(slot, c, s=0, n=1, held=1, thrown=0):
        f = dict(faults=n, fault_i=4 * s + c, fault_part=3, slot=s, chunk=c,
                 slot_bytes=tuple(slot[5 * c:5 * c + 5] if c < 3 else slot[15:]))
        return dict(f, slots=held, thrown=thrown) if c == 3 else f

    def test_a_slot_is_never_put_together_from_two(self):
        """The audit's A023.2: at every page of another frame coming in the
        first one's place, what is read is the first, nothing or the second."""
        a, b = self.SLOT, bytes.fromhex("15 58 01 01 30 00 b4 84 80 80 80 12 20 0d 00 00")
        whole = [self.chunk(x, c) for x in (a, a, b, b) for c in range(4)]
        got = [self.pages(*whole[:n]).slots().get(0) for n in range(1, 17)]
        self.assertEqual(got, [None] * 7 + [a] + [None] * 7 + [b])
        # a memory emptied, a silence and a clock running back drop it at once
        for last, t in ((dict(faults=0, fault_i=0xFF, thrown=0), 3.0), (self.chunk(a, 0), 9.0),
                        (self.chunk(a, 0), 1.0)):
            reader = self.pages(*whole[:8])
            self.assertEqual((reader.slots(), reader.state()), ({0: a}, "read"))
            reader.take(last, t)
            self.assertEqual(reader.slots(), {})
        # the page alone missed, the ECU's other frames heard, is no silence
        reader = self.pages(*whole[:8])
        for k in range(3, 20):
            reader.heard(float(k))
        reader.take(self.chunk(a, 0), 19.5)
        self.assertEqual((reader.slots(), reader.state()), ({0: a}, "read"))
        # chunks out of their order, or one lost, make no showing
        broken = [self.chunk(a, c) for c in (0, 1, 2, 3, 0, 2, 1, 3, 0, 1, 3)]
        self.assertEqual(self.pages(*broken).slots(), {})
        self.assertEqual(self.pages(*broken, *whole[:4]).slots(), {0: a})

    def test_what_the_page_did_not_say_is_not_nought(self):
        """The audit's A023.4: the thrown windows' count and the slots with a
        record in the list and no slot behind it."""
        empty = dict(faults=0, fault_i=0xFF, fault_part=0, thrown=0)
        rec = [dict(faults=1, fault_i=0, fault_part=p) for p in range(3)]
        for pages, thrown, state in (((), None, "unheard"), ((empty,), 0, "empty"),
                                     ((empty, *rec), None, "unheard"), (rec * 3, None, "none"),
                                     ((*rec, self.chunk(self.SLOT, 3, thrown=2)), 2, "pending")):
            reader = self.pages(*pages)
            self.assertEqual((reader.thrown, reader.state()), (thrown, state), pages)

    def test_the_trims_thrown_windows_are_said_and_an_older_image_says_nothing(self):
        self.assertIn("  the trim threw 2 windows away since the start: its sums did not fit "
                      "their check", ecuframe.freeze_lines(self.frozen([], thrown=2, rounds=1)
                                                           + self.frozen([self.SLOT], thrown=2)))
        self.assertEqual(ecuframe.freeze_lines(self.rounds(3)), [])
        self.assertEqual(ecuframe.freeze_frames(self.rounds(3)), ({}, None, None))

    def test_the_running_time_is_joined_from_its_two_bytes(self):
        def cells(lo, hi):
            return lambda k: dict(engine2(k), run_lo=lo(k), run_hi=hi(k))
        _, _, second = ecuframe.read_both("synthetic", capture2(
            64, cells(lambda k: 0xE7, lambda k: 0x04)))
        times = [r.fields.get("run_time") for r in second if r.page == 7]
        self.assertEqual(times, [1255] * 7 + [None])
        self.assertEqual(ecuframe.run_time(second), 1255)
        # the counter steps between the low byte and the high one: that
        # high byte is not joined to either low one
        _, _, second = ecuframe.read_both("synthetic", capture2(
            64, cells(lambda k: 0xFF if k < 21 else 0x00,
                      lambda k: 0x04 if k < 21 else 0x05)))
        times = [r.fields.get("run_time") for r in second if r.page == 7]
        self.assertEqual(times, [0x04FF, 0x04FF, None, 0x0500, 0x0500, 0x0500, 0x0500, None])
        # no second frame, no running time
        self.assertIsNone(ecuframe.run_time([]))

    def test_vcdss_number_of_a_code(self):
        self.assertEqual(ecuframe.vag_number(0x0327), 16711)
        self.assertEqual(ecuframe.vag_number(0x0605), 16989)
        self.assertEqual(ecuframe.vag_number(0x1240), 17648)
        self.assertIsNone(ecuframe.vag_number(0x2181))
        self.assertIsNone(ecuframe.vag_number(0x03A7))


class SecondAgainstVcds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.bursts, cls.second = ecuframe.read_both(
            "synthetic", capture2(9000))                         # 90 s
        cls.dir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.dir.cleanup)

    def log(self, name, *args, **kw):
        kw.setdefault("shown", SHOWN2)
        kw.setdefault("cells", engine2)
        return vcds_log(os.path.join(self.dir.name, name), *args, **kw)

    def fields(self, logs, given=(), second=None):
        return ecuframe.against_vcds(self.rows, self.bursts, logs, given,
                                     self.second if second is None else second)

    def test_003_is_set_by_its_own_values_and_agrees(self):
        path = self.log("a.csv", ("003",), 17.33, 60)
        (_, offset, how, fields), = self.fields([path])
        self.assertAlmostEqual(offset, 17.33, delta=0.08)
        self.assertIn("its own values", how)
        self.assertEqual([(c.group, c.field) for c in fields],
                         [("003", 2), ("003", 3), ("003", 4)])
        for c in fields:
            self.assertGreaterEqual(c.n, 60)
            self.assertTrue(c.agrees, c)

    def test_every_group_of_the_second_frame_agrees(self):
        logs = [self.log("b.csv", ("004", "055", "014"), 5.0, 70),
                self.log("c.csv", ("056", "026", "037"), 8.0, 70),
                self.log("d.csv", ("030", "070", "041"), 3.0, 70)]
        got = self.fields(logs, given=(5.0, 8.0, 3.0))
        seen = set()
        for _, _, _, fields in got:
            for c in fields:
                self.assertTrue(c.agrees, c)
                self.assertGreaterEqual(c.n, 60, c)
                seen.add((c.group, c.field))
        self.assertEqual(seen, {
            ("004", 2), ("004", 4), ("055", 2), ("055", 3), ("055", 4),
            ("014", 3), ("014", 4), ("056", 2), ("056", 3), ("056", 4),
            ("026", 1), ("026", 2), ("026", 3), ("026", 4), ("037", 2), ("037", 3),
            ("030", 1), ("030", 2), ("070", 1), ("070", 2), ("070", 3),
            ("041", 1), ("041", 2), ("041", 3), ("041", 4)})
        # 030.1 and 030.2 are two cells each
        self.assertEqual(sum(1 for c in got[2][3] if c.group == "030"), 4)

    def test_a_scale_one_count_off_disagrees(self):
        off = dict(SHOWN2)
        off["003"] = lambda c: ["800", _gs2("air", c), f"{0.434 * (c['plate'] + 1):.1f}",
                                f"{0.75 * (96 - c['spark']):.1f}"]
        path = self.log("e.csv", ("003",), 12.0, 60, shown=off)
        (_, _, _, fields), = self.fields([path], given=(12.0,))
        verdict = {(c.group, c.field): c.agrees for c in fields}
        self.assertEqual(verdict, {("003", 2): True, ("003", 3): False, ("003", 4): True})
        (plate,) = [c for c in fields if c.field == 3]
        self.assertAlmostEqual(plate.median, 1.0, delta=0.3)

    def test_a_state_read_from_the_wrong_bit_disagrees(self):
        off = dict(SHOWN2)
        off["055"] = lambda c: ["790", _gs2("idle_reg", c), _gs2("idle_learnt", c),
                                f"0{c['idle_c5'] & 1}{c['idle_c4'] >> 1 & 1}"
                                f"{c['idle_c5'] >> 6 & 1}"]
        path = self.log("f.csv", ("055",), 2.0, 80, shown=off)
        (_, _, _, fields), = self.fields([path], given=(2.0,))
        verdict = {c.field: c.agrees for c in fields}
        self.assertEqual(verdict, {2: True, 3: True, 4: False})

    def test_without_the_second_frame_its_groups_are_not_held(self):
        path = self.log("g.csv", ("003", "033"), 12.0, 60)
        (_, _, _, fields), = self.fields([path], given=(12.0,), second=[])
        self.assertEqual({c.group for c in fields}, {"033"})
        self.assertNotIn("003", ecuframe.carried(second=False))
        self.assertIn("003", ecuframe.carried())
        self.assertEqual(ecuframe.carried(second=False),
                         {g for g, _ in ecuframe.VCDS_CELLS})

    def test_the_report_holds_both_frames(self):
        path = self.log("h.csv", ("003", "033", "055"), 9.0, 70)
        out = io.StringIO()
        self.assertTrue(ecuframe.report_vcds("x_z1.txt", self.rows, self.bursts,
                                             [path], [9.0], out, self.second))
        text = out.getvalue()
        for cell in ("003.2", "003.3", "003.4", "033.1", "033.2", "055.2", "055.3", "055.4"):
            self.assertIn(f"  {cell}  ", text)
        self.assertIn("every field of VCDS's that the frame carries agrees", text)

    def test_the_texts_vcds_prints(self):
        cells = {(c[0], c[1], c[2]): c for c in ecuframe.VCDS_CELLS2}
        to_v = lambda g, f, name: cells[(g, f, name)][4]             # noqa: E731
        to_f = lambda g, f, name: cells[(g, f, name)][5]             # noqa: E731
        # the logs of the car: 003 on 15/12, 004, 055, 056, 026, 041, 070
        self.assertEqual(to_v("003", 3, "plate")("1.7"), 4)
        self.assertEqual(to_v("003", 3, "plate")("89.8"), 207)
        self.assertEqual(to_v("003", 4, "spark")("9.0"), 84)
        self.assertEqual(to_v("003", 4, "spark")("-1.5"), 98)
        self.assertEqual(to_v("004", 2, "supply")("13.440"), 192)
        self.assertEqual(to_v("004", 4, "intake")("43.5"), 61)
        self.assertEqual(to_f("004", 4, "intake")(123), 61)
        self.assertEqual(to_v("055", 4, "idle_state")("0000"), 0)
        self.assertEqual(to_v("055", 4, "idle_state")("0101"), 5)
        self.assertEqual(to_v("056", 2, "idle_set")("780"), 78)
        self.assertEqual(to_v("026", 1, "knock_s0")("0.314"), 2)
        self.assertEqual(to_v("026", 1, "knock_s0")("5.024"), 32)
        self.assertEqual(to_v("030", 1, "heat1")("111"), 1)
        self.assertEqual(to_v("030", 1, "loop1")("110"), 2)
        self.assertEqual(to_v("041", 1, "heat_front")("26.8"), 105)
        self.assertEqual(to_f("041", 1, "heat_front")(21), 105)
        self.assertEqual(to_v("041", 2, "heat1")("kattop1zap"), 1)
        self.assertEqual(to_v("041", 2, "heat1")("kattop1vyp"), 0)
        self.assertEqual(to_v("070", 1, "evap_duty")("20.7"), 53)
        self.assertEqual(to_v("070", 2, "evap_lambda")("7.8"), 10)
        self.assertEqual(to_v("070", 2, "evap_lambda")("-1.6"), -2)
        self.assertEqual(to_v("100", 1, "ready")("01100101"), 0x65)
        self.assertEqual(to_v("003", 2, "air")("2.78"), 278)
        self.assertEqual(to_f("003", 2, "air")(40), 276)     # 500: 1.421 + 244 / 182
        with self.assertRaises(ValueError):
            to_v("030", 1, "loop1")("")
        with self.assertRaises(ValueError):
            to_v("041", 2, "heat1")(" ")


class TheFirstCapture(unittest.TestCase):
    """`89`, 18/12/2026 night: `...-wot3-tel` written, the ignition on, a
    start, two minutes' idle, the key off and on. The frame as the ECU
    really sends it -- and only while the engine is stopped."""
    FIX = os.path.join(os.path.dirname(__file__), "..", "test", "fixtures")
    CAPTURE = os.path.join(FIX, "89_wot3tel_z1.txt")
    LOGS = [os.path.join(FIX, "vcds", "vcds-wot3tel-014-003-020.csv"),
            os.path.join(FIX, "vcds", "vcds-wot3tel-end-adaptations-032-055.csv")]

    @classmethod
    def setUpClass(cls):
        if not os.path.exists(cls.CAPTURE):
            raise unittest.SkipTest("fixture absent")
        cls.rows, cls.bursts = ecuframe.read(cls.CAPTURE)

    def test_the_frame_is_sent_while_the_engine_is_stopped_and_never_while_it_runs(self):
        running = [t for t, rpm in self.bursts if rpm > 0]
        first, last = running[0], running[-1]
        self.assertAlmostEqual(first, 116.33, delta=0.05)
        self.assertAlmostEqual(last, 245.14, delta=0.05)
        before = [r.t for r in self.rows if r.t < first]
        inside = [r.t for r in self.rows if first + 0.06 < r.t <= last]
        after = [r.t for r in self.rows if r.t > last]
        # the ECU leaves the loop the two changed calls stand in 54 ms
        # after the crank first turns, and comes back to it by a reset
        self.assertEqual(inside, [])
        self.assertAlmostEqual(max(r.t for r in self.rows if r.t <= last) - first,
                               0.054, delta=0.006)
        self.assertGreater(len(before), 0.9 * sum(1 for t, _ in self.bursts if t < first))
        self.assertGreater(len(after), 0.85 * sum(1 for t, _ in self.bursts if t > last))
        self.assertEqual({r.page for r in self.rows}, {0, 1, 2, 3})
        self.assertEqual(ecuframe.caught(self.rows, self.bursts)["repeats"], 0)

    def test_where_the_frame_stands_before_the_start(self):
        f = ecuframe.figures(self.rows, self.bursts)
        after, _, passes = ecuframe.timing(self.rows, self.bursts)
        self.assertGreater(sum(n for ms, n in after.items() if 4 <= ms <= 6)
                           / sum(after.values()), 0.9)
        # page 0's own clock: the request about 9 ms into the pass, so the
        # send routine's call about 3.9 ms into it -- and never past 10
        passes = sorted(passes)
        self.assertAlmostEqual(passes[len(passes) // 2], 8.96, delta=0.07)
        self.assertLess(passes[-1], 10.0)
        self.assertEqual(f["counting"], 0.0)       # 014.4 "deaktiv.", the engine stopped
        self.assertEqual((f["add"][0], f["add"][-1], f["mul"][0]), (0.0, 0.0, 0.0))

    def test_every_field_vcds_logged_agrees_with_the_logs_set_unaided(self):
        got = ecuframe.against_vcds(self.rows, self.bursts, self.LOGS)
        (_, off, how, first), (_, off2, how2, second) = got
        self.assertEqual((how, how2), ("engine speed", "its header's clock"))
        self.assertAlmostEqual(off, 62.5, delta=1.0)
        self.assertAlmostEqual(off2 - off, 362.0, delta=1.0)
        self.assertEqual([(c.group, c.field) for c in first + second],
                         [("020", 1), ("020", 2), ("020", 3), ("020", 4),
                          ("014", 4), ("032", 1), ("032", 2)])
        for c in first + second:
            self.assertTrue(c.agrees, (c.group, c.field))
            self.assertEqual(c.share, 1.0)


class AgainstTheBus(unittest.TestCase):
    DEV = staticmethod(lambda run: {1: 0.5, 2: 1.0, 3: -2.0, 4: 0.5})

    def test_the_counter_names_the_cylinder_of_its_knock_slot(self):
        self.assertEqual(ecuframe.COUNTER_CYL, {2: 1, 3: 3, 0: 4, 1: 2})

    def test_a_counter_one_stroke_behind_the_mark_is_a_step_of_one_everywhere(self):
        run = _Run(0.0, 2000)
        rows = counted(7000, run, lag=1, rough={1: -300, 2: -100, 3: 400, 4: 0})
        (n,) = ecuframe.names_against([run], rows, self.DEV)
        self.assertEqual(n["step"], 1)
        self.assertGreater(n["share"], 0.99)  # a frame on a stroke's edge
        self.assertEqual((n["weakest"], n["roughest"]), (3, 3))

    def test_a_mark_that_slips_is_no_one_step(self):
        run = _Run(0.0, 2000)
        rows = counted(7000, run)
        run.first = 2                    # the mark names another stroke halfway
        late = _Run(0.0, 2000)
        rows2 = [r for r in rows if r.t < 35] + [
            r for r in counted(7000, late, lag=2) if r.t >= 35]
        (n,) = ecuframe.names_against([run], rows2, self.DEV)
        self.assertLess(n["share"], ecuframe.STEP_HOLDS)

    def test_an_unnamed_run_has_no_step_and_no_mark(self):
        run = _Run(0.0, 2000, named=False)
        (n,) = ecuframe.names_against([run], counted(7000, run), self.DEV)
        self.assertEqual((n["step"], n["dev"], n["weakest"]), (None, None, None))

    def test_a_short_idle_is_not_read(self):
        run = _Run(0.0, 1000)            # 37 s
        self.assertEqual(ecuframe.names_against([run], counted(4000, run), self.DEV), [])

    def test_a_pulls_retard_is_named_by_the_frame(self):
        class Pull:
            t0, t1 = 2.0, 4.0
        rows = rows_of(capture(800, lambda k: {"retard4": 6 if 250 <= k < 300 else 0,
                                               "retard1": 1}))[0]
        ((_, top, knocks),) = ecuframe.pulls_against([Pull()], rows)
        self.assertEqual(top, {1: 0.75, 2: 0.0, 3: 0.0, 4: 4.5})
        self.assertEqual(knocks, {1: 0, 2: 0, 3: 0, 4: 1})

    def test_a_capture_without_the_frame_reports_none_and_fails(self):
        path = os.path.join(os.path.dirname(__file__), "..", "test", "fixtures",
                            "88_wot3b_z1.txt")
        if not os.path.exists(path):
            self.skipTest("fixture absent")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(ecuframe.main(["--bus", path]), 1)


class Knocks(unittest.TestCase):
    """`--knocks`: a knock is one step with the control working, and its
    step comes back after about two seconds; a stored retard put back on
    entering a region comes whole, or as the load passes the gate, or is
    given back every few tenths."""

    @staticmethod
    def held(k, start, steps, every):
        """Slot value at burst k: `steps` map steps from burst `start`,
        one given back every `every` bursts."""
        if k < start:
            return 0
        return max(0, steps - (k - start) // every)

    @staticmethod
    def kinds(cells):
        rows = rows_of(capture(1500, lambda k: {"load": 90, **cells(k)}))[0]
        return [(c, rise, kind) for _, c, rise, kind in ecuframe.knocks(rows)]

    def test_a_knock_holds_its_step_two_seconds(self):
        self.assertEqual(self.kinds(lambda k: {"retard2": self.held(k, 300, 4, 210)}),
                         [(2, 3.0, "knock")])

    def test_a_value_given_back_in_tenths_was_put_back(self):
        self.assertEqual(self.kinds(lambda k: {"retard2": self.held(k, 300, 6, 40)}),
                         [(2, 4.5, "put back")])

    def test_a_retard_gone_at_once_with_the_load_is_still_a_knock(self):
        self.assertEqual(self.kinds(lambda k: {"retard3": 4 if 300 <= k < 360 else 0,
                                               "load": 90 if k < 360 else 30}),
                         [(3, 3.0, "knock")])

    def test_a_second_knock_on_a_held_retard_is_its_own_rise(self):
        self.assertEqual(self.kinds(lambda k: {
            "retard2": self.held(k, 300, 4, 210) + (4 if k >= 600 else 0)}),
            [(2, 3.0, "knock"), (2, 3.0, "knock")])

    def test_a_rise_from_nought_that_is_no_step_is_a_value_put_back(self):
        """`103`: a region's 14 steps back at once, and held."""
        self.assertEqual(self.kinds(lambda k: {"retard2": self.held(k, 300, 14, 210)}),
                         [(2, 10.5, "put back")])

    def test_a_step_as_the_load_passes_the_gate_is_a_value_put_back(self):
        """Under `KNOCK_LOAD` the retard reads 0 whatever the slot holds."""
        self.assertEqual(self.kinds(lambda k: {"retard2": self.held(k, 300, 6, 210),
                                               "load": 30 if k < 290 else 60}),
                         [(2, 4.5, "put back")])
        self.assertEqual(self.kinds(lambda k: {"retard2": self.held(k, 300, 6, 210),
                                               "load": 30 if k < 200 else 60}),
                         [(2, 4.5, "knock")])

    def test_a_step_cut_at_the_limit_on_a_held_retard_is_a_knock(self):
        """`103` at 796.4 s: 12 steps held, 3 more."""
        self.assertEqual(self.kinds(lambda k: {
            "retard2": (12 if k >= 300 else 0) + (3 if k >= 340 else 0)}),
            [(2, 9.0, "put back"), (2, 2.25, "knock")])

    def test_two_steps_over_lost_frames_are_knocks(self):
        """`101` at 408.7 s: 6.0 degCA from nought over a gap of 0.34 s."""
        cells = lambda k: {"retard2": 8 if k >= 300 else 0}
        whole = rows_of(capture(1500, lambda k: {"load": 90, **cells(k)}))[0]
        self.assertEqual([k[3] for k in ecuframe.knocks(whole)], ["put back"])
        lost = rows_of(capture(1500, lambda k: {"load": 90, **cells(k)},
                               lose=[k for k in range(280, 300) if k % 4 == 2]))[0]
        self.assertEqual([(k[2], k[3]) for k in ecuframe.knocks(lost)], [(6.0, "knock")])

    def test_rows_without_the_load_are_judged_on_the_size_alone(self):
        rows = [r for r in rows_of(capture(1500, lambda k: {
            "retard2": self.held(k, 300, 4, 210)}))[0] if r.page != 0]
        self.assertEqual([(c, kind) for _, c, _, kind in ecuframe.knocks(rows)],
                         [(2, "knock")])

    def test_the_cylinders_come_in_times_order(self):
        self.assertEqual([c for c, _, _ in self.kinds(lambda k: {
            "retard3": 4 if k >= 500 else 0, "retard1": 4 if k >= 300 else 0})], [1, 3])


class OneStoredValue(unittest.TestCase):
    """`103`, 21/12/2026: three knocks on cylinder 2 at 3,925 rpm in 5th,
    a fourth cut at the limit, and their 10.5 degCA put back at every
    return over the control's load for three minutes (refuted.md D21,
    *`103`'s spell read step by step*). The other three: two steps over
    lost frames at 2,527 rpm in 2nd, one at 5,971 rpm in a pull, one as
    the load left."""
    CAPTURE = os.path.join(TheFirstCapture.FIX, "103_cyl2860tel7b_z1.txt")

    def test_the_spell_is_four_knocks_and_the_rest_one_value(self):
        if not os.path.exists(self.CAPTURE):
            raise unittest.SkipTest("fixture absent")
        found = ecuframe.knocks(ecuframe.read(self.CAPTURE)[0])
        real = [k for k in found if k[3] == "knock"]
        self.assertEqual((len(real), len(found) - len(real)), (7, 42))
        self.assertEqual({k[1] for k in real}, {2})
        spell = [k for k in real if 795 < k[0] < 800]
        self.assertEqual([k[2] for k in spell], [4.5, 4.5, 2.25, 4.5])
        back = [k for k in found if k[3] == "put back" and 800 < k[0] < 1000]
        self.assertGreaterEqual(sum(1 for k in back if k[2] >= 9.0), 20)


class TheRunningEngine(unittest.TestCase):
    """`91`, 19/12/2026 night: `...-wot3-tel2`, the frame with the engine
    running -- the warm stop of 1,463-2,014 s."""
    CAPTURE = os.path.join(TheFirstCapture.FIX, "91_wot3tel2b_z1.txt")

    @classmethod
    def setUpClass(cls):
        if not os.path.exists(cls.CAPTURE):
            raise unittest.SkipTest("fixture absent")
        cls.rows, cls.bursts = ecuframe.read(cls.CAPTURE)

    def test_the_loop_updates_every_pass_on_swing6s_gains(self):
        d = ecuframe.lambda_loop(self.rows, 1463.0, 2014.0)
        self.assertEqual(d["ramp"], 6)              # the ramp map's 6, unscaled
        self.assertAlmostEqual(d["per_update_ms"], 10.0)
        sizes = sorted(abs(j) for _, j in d["jumps"])
        self.assertEqual(sizes[len(sizes) // 2], 320)   # 16 x 20
        self.assertGreater(len(sizes), 700)
        td = sorted(d["td"])
        self.assertAlmostEqual(td[len(td) // 2], 0.55, delta=0.05)
        self.assertAlmostEqual(d["sd"], 0.86, delta=0.03)
        up = sorted(v for v, g in d["lag"] if g > 0 and v is not None)
        down = sorted(v for v, g in d["lag"] if g < 0 and v is not None)
        self.assertGreater(up[len(up) // 2], 0.05)  # the lean side waits
        self.assertLess(down[len(down) // 2], 0.02)

    def test_the_knocks_stand_on_the_row_at_5000_rpm_in_fifth(self):
        """Twelve knocks and one stored value put back (020 has the
        same, `knockscan.py --cells`): cylinder 2 seven, 3 five; nine
        of them at 4,800-5,300 rpm in 5th (refuted.md D21)."""
        import knockbus
        import tipinscan
        found = ecuframe.knocks(self.rows)
        real = [k for k in found if k[3] == "knock"]
        self.assertEqual((len(real), len(found) - len(real)), (12, 1))
        self.assertEqual([sum(1 for k in real if k[1] == c) for c in (1, 2, 3, 4)],
                         [0, 7, 5, 0])
        (back,) = [k for k in found if k[3] == "put back"]
        self.assertEqual((back[1], back[2]), (2, 4.5))
        self.assertAlmostEqual(back[0], 1000.5, delta=0.1)
        drive = knockbus.Drive(tipinscan.read(self.CAPTURE))
        _, counts = knockbus.by_gear(drive, [k[0] for k in real])
        self.assertEqual({key: len(v) for key, v in counts.items()},
                         {(4800, 5): 9, (5300, 5): 1, (4800, 4): 1, (5900, 4): 1})
        seconds = drive.seconds()
        self.assertAlmostEqual(seconds[(4800, 5)], 87.3, delta=0.5)
        self.assertAlmostEqual(seconds[(4800, 4)], 13.2, delta=0.5)

    def test_the_counter_holds_the_mark(self):
        import cylscan
        data = cylscan.read(self.CAPTURE)
        named = ecuframe.names_against(cylscan.idle_runs(data), self.rows,
                                       cylscan.deviation)
        self.assertEqual(len(named), 2)
        for n in named:
            self.assertEqual(n["step"], 0)
            self.assertGreater(n["share"], 0.98)


class TheLoopAtEveryConversion(unittest.TestCase):
    """`--lambda` with the ring (0x6B3): the probe's crossing to the
    controller's jump at 10 ms."""
    Row = collections.namedtuple("Row", "t page fields")

    def loop(self, wait=10, back=(), passes=6000):
        """A controller that jumps down the pass after the probe reads
        rich and up `wait` passes after it reads lean; the probe turns
        50 passes after each jump, and in the half cycles of `back`
        stands rich again from the wait's fifth pass to the jump (the
        next cylinder's gas). (rows, ring)."""
        rows, ring = [], []
        lam, rich, since, pending, half = 0x8000, False, 0, None, 0
        for k in range(passes):
            t = 10.0 + 0.01 * k
            since += 1
            if since == 50:                 # the gas of the last jump arrives
                rich = not rich
                pending = 1 if rich else wait
                half += 1
            shown = rich
            if pending is not None and not rich and half in back \
                    and wait - pending >= 4:
                shown = True
            ring.append((t - 0.003, 150 if shown else 100))
            if pending is not None:
                pending -= 1
                if pending < 0:
                    lam += -320 if rich else 320
                    pending, since = None, 0
            elif rich:
                lam -= 6
            else:
                lam += 6
            if k % 4 in (2, 3):
                fields = {"lambda": lam}
                if k % 4 == 2:
                    fields["front"] = 150 if shown else 100
                else:
                    fields["rear"] = 160
                rows.append(self.Row(t, k % 4, fields))
        return rows, ring

    def test_the_wait_on_the_lean_side_is_read_to_a_pass(self):
        rows, ring = self.loop(wait=10)
        d = ecuframe.lambda_loop(rows, 10.0, 70.0, ring=ring)
        up = sorted(v for v, g in d["lag10"] if g > 0)
        down = sorted(v for v, g in d["lag10"] if g < 0)
        self.assertGreater(len(up), 5)
        self.assertGreater(len(down), 5)
        # the crossing's conversion to the frame that shows the jump
        self.assertAlmostEqual(up[len(up) // 2], 0.103, delta=0.0011)
        self.assertAlmostEqual(down[len(down) // 2], 0.013, delta=0.0011)
        self.assertEqual(d["back"], {+1: 0, -1: 0})
        # page 2 alone reads the same to its 40 ms
        self.assertIsNone(ecuframe.lambda_loop(rows, 10.0, 70.0)["lag10"])
        old = sorted(v for v, g in d["lag"] if g > 0 and v is not None)
        self.assertAlmostEqual(old[len(old) // 2], 0.10, delta=0.045)

    def test_a_probe_back_on_the_old_side_does_not_end_the_wait(self):
        rows, ring = self.loop(wait=10, back=set(range(0, 200, 4)))
        d = ecuframe.lambda_loop(rows, 10.0, 70.0, ring=ring)
        up = [v for v, g in d["lag10"] if g > 0]
        self.assertNotIn(None, up)
        self.assertGreater(d["back"][+1], 0)
        self.assertEqual(d["back"][-1], 0)
        up.sort()
        self.assertAlmostEqual(up[len(up) // 2], 0.103, delta=0.0011)

    def test_103s_stop(self):
        """Release 3's warm stop: the jump down a pass after the probe
        reads rich, the jump up ten passes after it reads lean -- and in
        the stop's second minute, the rear probe at 0.54 V, at once."""
        path = os.path.join(TheFirstCapture.FIX, "103_cyl2860tel7b_z1.txt")
        if not os.path.exists(path):
            raise unittest.SkipTest("fixture absent")
        frames = ecuframe.canlog.parse_file(path)
        rows, _ = ecuframe.read(path, frames)
        ring = ecuframe.probe_samples(ecuframe.read_probe(path, frames))[0]
        med = lambda xs: sorted(xs)[len(xs) // 2]       # noqa: E731
        d = ecuframe.lambda_loop(rows, 1084.0, 1565.0, ring=ring)
        self.assertGreater(len(d["lag10"]), 100)
        self.assertNotIn(None, [v for v, _ in d["lag10"]])
        self.assertAlmostEqual(med([v for v, g in d["lag10"] if g < 0]), 0.011, delta=0.003)
        self.assertAlmostEqual(med([v for v, g in d["lag10"] if g > 0]), 0.10, delta=0.02)
        self.assertGreater(d["back"][+1], 10)
        early = ecuframe.lambda_loop(rows, 1114.0, 1174.0, ring=ring)
        self.assertLess(med([v for v, g in early["lag10"] if g > 0]), 0.035)


# --- the frames as samples, for the tools written on VCDS's groups ----------

def write_capture(path, frames, clock=None):
    with open(path, "w") as fh:
        if clock:
            fh.write(f"# host clock at the first frame: {clock}\n")
        for f in frames:
            fh.write(f"t{f.can_id:03X}8{f.data.hex().upper()}"
                     f"{f.ts_ms & 0xFFFF:04X}\n")


class WhichImage(unittest.TestCase):
    """The image a capture's frames came from by what the recording is --
    its own 0x6B2, its bytes registered in summary.json, the recorder's
    clock line -- never by its name (the audit's A012.3)."""

    def setUp(self):
        import hashlib
        import json
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.d = self.dir.name
        frames = capture2(300, lambda k: dict(engine2(k), spark=40))
        self.p94 = self.path("94_wot4tel3_z1.txt", frames)
        self.p96 = self.path("96_wot4tel4_z1.txt", frames + [burst(5000, 0.0)])
        fixtures = {}
        for p in (self.p94, self.p96):
            with open(p, "rb") as fh:
                data = fh.read()
            fixtures[os.path.basename(p)] = {
                "size": str(len(data)), "sha256": hashlib.sha256(data).hexdigest(),
                "facts": {}}
        self.summary = os.path.join(self.d, "summary.json")
        with open(self.summary, "w") as fh:
            json.dump({"fingerprint": "x", "fixtures": fixtures}, fh)

    def path(self, name, frames, clock=None):
        p = os.path.join(self.d, name)
        write_capture(p, frames, clock)
        return p

    def copy(self, src, name):
        p = os.path.join(self.d, name)
        with open(src, "rb") as a, open(p, "wb") as b:
            b.write(a.read())
        return p

    def spark(self, path):
        with mock_summary(self.summary), contextlib.redirect_stderr(io.StringIO()) as err:
            g = ecuframe.vcds_log(path)["003"]
        return [f[3] for _, f in g], err.getvalue()

    def test_a_renamed_94_is_94_and_gives_no_spark(self):
        for name in ("copy_wot4tel3_z1.txt", "100_wot4tel3_z1.txt", "96_x_z1.txt"):
            p = self.copy(self.p94, name)
            self.assertEqual(ecuframe.capture_id(p, self.summary)[0], "94", name)
            self.assertEqual(ecuframe.telemetry(p, self.summary)[0], "tel3", name)
            sparks, _ = self.spark(p)
            self.assertTrue(sparks and all(v == "" for v in sparks), name)

    def test_a_renamed_96_is_96_and_gives_the_spark(self):
        p = self.copy(self.p96, "94_renamed_z1.txt")
        self.assertEqual(ecuframe.capture_id(p, self.summary)[0], "96")
        self.assertEqual(ecuframe.telemetry(p, self.summary)[0], "tel4")
        sparks, err = self.spark(p)
        self.assertTrue(sparks and all(v != "" for v in sparks))
        self.assertEqual(err, "")

    def test_a_three_figure_id_is_read_whole(self):
        p = self.path("100_new_z1.txt", capture2(50))
        self.assertEqual(ecuframe.capture_id(p, self.summary),
                         ("100", "its name alone (not a registered fixture)"))
        self.assertEqual(ecuframe.capture_id(self.p94, self.summary)[0], "94")

    def test_an_unknown_recording_gives_no_spark_and_says_so(self):
        p = self.path("96_wot4tel4_z1.txt.new", capture2(300))
        self.assertEqual(ecuframe.telemetry(p, self.summary, warn=False)[0], None)
        sparks, err = self.spark(p)
        self.assertTrue(sparks and all(v == "" for v in sparks))
        self.assertIn("003.4", err)
        self.assertIn("not known", err)
        _, again = self.spark(p)                        # once a recording
        self.assertEqual(again, "")

    def test_the_recorders_clock_line_from_tel4s_day(self):
        frames = capture2(50)
        late = self.path("late_z1.txt", frames, "2026-12-20T21:15:00.000+01:00")
        early = self.path("early_z1.txt", frames, "2026-12-19T21:15:00.000+01:00")
        self.assertEqual(ecuframe.telemetry(late, self.summary)[0], "tel4")
        self.assertEqual(ecuframe.telemetry(early, self.summary, warn=False)[0], None)

    def test_tel5s_own_status_says_which_and_what_it_used(self):
        st = m59tel.state3((132, 138, 134, 126), True, 3, 3)
        frames = sorted([Frame(100 + 160 * k, m59tel.CAN_ID3,
                               m59tel.state3((130, 136, 134, 128)) if k < 2 else st)
                         for k in range(4)] + capture2(200),
                        key=lambda f: f.ts_ms)
        p = self.path("98_x_z1.txt", frames)
        self.assertEqual(ecuframe.telemetry(p, self.summary)[0], "tel5")
        self.assertTrue(ecuframe.spark_as_vcds(p, self.summary))
        seen = ecuframe.fuel_status(p)
        self.assertEqual(len(seen), 4)
        chosen = ecuframe.selection(p)
        self.assertEqual(chosen["used"], (132, 138, 134, 126))
        self.assertEqual(chosen["taken"], 3)
        bad = bytearray(st)
        bad[7] ^= 1
        p2 = self.path("99_x_z1.txt", [Frame(ms, m59tel.CAN_ID3, bytes(bad))
                                        for ms in (740, 900)] + capture2(50))
        self.assertIsNone(ecuframe.selection(p2)["used"])   # the sum wrong: the maps' own
        self.assertIsNone(ecuframe.selection(self.p94))
        out = io.StringIO()
        ecuframe.report_selection(p, out=out)
        self.assertIn("4 statuses before the start", out.getvalue())
        self.assertIn("the idle's four bytes from the start 1=132 2=126 3=138 4=134: "
                      "request 3's, accepted", out.getvalue())
        out = io.StringIO()
        ecuframe.report_selection(p2, out=out)
        self.assertIn("NOT USED", out.getvalue())
        out = io.StringIO()
        ecuframe.report_selection(self.p94, out=out)
        self.assertEqual(out.getvalue(), "")

    def test_a_status_only_settles_the_run_before_its_start(self):
        """The audit's A013.1: the engine turning from 1,000 ms."""
        a = m59tel.state3((128, 136, 134, 130), True, 1, 1)
        b = m59tel.state3((128, 138, 134, 128), True, 2, 2)

        def sel(name, statuses, extra=()):
            frames = sorted([Frame(ms, m59tel.CAN_ID3, st) for ms, st in statuses]
                            + capture2(100) + list(extra), key=lambda f: f.ts_ms)
            return ecuframe.selection(self.path(name, frames))

        ok = sel("98_ok_z1.txt", [(840, a), (1000 - 40 + 1, a)])
        self.assertTrue(ok["settled"])
        self.assertEqual((ok["before"], ok["after"]), (2, 0))
        self.assertEqual(ok["used"], (128, 136, 134, 130))
        late = sel("98_late_z1.txt", [(1200, a), (1360, a)])
        self.assertFalse(late["settled"])
        self.assertIsNone(late["used"])
        self.assertEqual((late["before"], late["after"]), (0, 2))
        self.assertIn("no status before the start", late["why"])
        one = sel("98_one_z1.txt", [(960, a), (1200, b)])
        self.assertFalse(one["settled"])
        self.assertEqual((one["before"], one["after"]), (1, 1))
        self.assertIn("one status before the start", one["why"])
        differ = sel("98_differ_z1.txt", [(800, a), (960, b)])
        self.assertFalse(differ["settled"])
        self.assertIn("differ", differ["why"])
        # a stall and a restart: 0x280 at nought for three seconds, then again
        gap = [Frame(2010 + 10 * k, 0x280, bytes(8)) for k in range(300)] \
            + [Frame(5100, 0x280, bytes((0, 0, 0x80, 0x0C, 0, 0, 0, 0)))]
        two = sel("98_two_z1.txt", [(800, a), (960, a)], gap)
        self.assertEqual(two["starts"], 2)
        self.assertFalse(two["settled"])
        self.assertIsNone(two["used"])
        out = io.StringIO()
        ecuframe.report_selection(self.path("98_late2_z1.txt", sorted(
            [Frame(1200, m59tel.CAN_ID3, a)] + capture2(100),
            key=lambda f: f.ts_ms)), out=out)
        self.assertIn("0 statuses before the start, 1 after it", out.getvalue())
        self.assertIn("NOT KNOWN for the run", out.getvalue())

    def test_tel6s_status_before_and_after_the_start(self):
        """`...-tel6` (the audit's tel6 brief): format 6, sent with the
        engine running too, locked; the engine turning from 1,000 ms."""
        A = (128, 136, 134, 130)                   # the brief's A, firing order
        s6 = lambda four, src, locked=False, number=0: m59tel.state6(  # noqa: E731
            four, src, 0x2A, number, locked)

        def path(name, statuses, extra=()):
            frames = sorted([Frame(ms, m59tel.CAN_ID3, st) for ms, st in statuses]
                            + capture2(100) + list(extra), key=lambda f: f.ts_ms)
            return self.path(name, frames)

        saved = s6(A, m59tel.SRC_SAVED)
        run = s6(A, m59tel.SRC_SAVED, True)
        # locked for the first 2 s, unlocked, locked again as the crank turns
        p = path("98_six_z1.txt", [(500, run), (680, saved), (840, saved),
                                   (999, run), (1160, run), (1320, run)])
        self.assertEqual(ecuframe.telemetry(p, self.summary)[0], "tel6")
        self.assertTrue(ecuframe.spark_as_vcds(p, self.summary))
        chosen = ecuframe.selection(p)
        self.assertTrue(chosen["settled"], chosen["why"])
        self.assertEqual(chosen["used"], A)
        self.assertEqual((chosen["before"], chosen["after"]), (4, 2))
        self.assertEqual((chosen["source"], chosen["release"]), ("SAVED", 0x2A))
        out = io.StringIO()
        ecuframe.report_selection(p, out=out)
        self.assertIn("the idle's four bytes from the start 1=128 2=130 3=136 4=134: "
                      "SAVED in the ECU; release 42, no request since the reset",
                      out.getvalue())
        # a reset while running drops a SET: the run is not one selection
        temp = s6(A, m59tel.SRC_TEMP, number=3)
        lost = s6((130, 136, 134, 128), m59tel.SRC_IMAGE, True)
        q = ecuframe.selection(path("98_lost_z1.txt", [(800, temp), (960, temp),
                                                        (1160, s6(A, m59tel.SRC_TEMP, True, 3)),
                                                        (1320, lost)]))
        self.assertFalse(q["settled"])
        self.assertIsNone(q["used"])
        self.assertEqual(q["changed"], 0.52)          # t from the first frame, 800 ms
        # a key cycle within the capture on a SAVE (the owner, 21/12, `101`):
        # every status the saved four, one after the second start -- one run
        cycle = [Frame(2010 + 10 * k, 0x280, bytes(8)) for k in range(300)] \
            + [Frame(5100 + 10 * k, 0x280, bytes((0, 0, 0x80, 0x0C, 0, 0, 0, 0)))
               for k in range(30)]
        two = ecuframe.selection(path("98_two6_z1.txt", [
            (680, saved), (840, saved), (1160, run), (5000, saved), (5300, run)], cycle))
        self.assertEqual(two["starts"], 2)
        self.assertTrue(two["settled"], two["why"])
        self.assertEqual(two["used"], A)
        # ... but not when the one status after the second start has its
        # CRC wrong (the audit's A015.3): no evidence, the start unheard
        crc = bytearray(run)
        crc[7] ^= 1
        bad = ecuframe.selection(path("98_bad6_z1.txt", [
            (680, saved), (840, saved), (1160, run), (5300, bytes(crc))], cycle))
        self.assertFalse(bad["settled"])
        self.assertIsNone(bad["used"])
        self.assertEqual(bad["invalid"], 1)
        self.assertIn("no status after the one at", bad["why"])
        # ... nor when it is whole but from another release: a rewrite
        other = ecuframe.selection(path("98_rel6_z1.txt", [
            (680, saved), (840, saved), (1160, run),
            (5300, m59tel.state6(A, m59tel.SRC_SAVED, 0x2B, 0, True))], cycle))
        self.assertFalse(other["settled"])
        self.assertIsNone(other["used"])
        self.assertIn("another release from 4.62 s", other["why"])
        # ... nor with no status after the second start
        mute = ecuframe.selection(path("98_mute6_z1.txt", [
            (680, saved), (840, saved), (1160, run)], cycle))
        self.assertFalse(mute["settled"])
        self.assertIn("no status after the one at", mute["why"])
        # ... nor where a TEMP comes back as the image's own after the cycle
        img = s6((130, 136, 134, 128), m59tel.SRC_IMAGE, True)
        dropped = ecuframe.selection(path("98_drop6_z1.txt", [
            (680, temp), (840, temp), (1160, s6(A, m59tel.SRC_TEMP, True, 3)),
            (5300, img)], cycle))
        self.assertFalse(dropped["settled"])
        self.assertIn("other four, another source or another release", dropped["why"])
        self.assertIn("other four, another source or another release from 0.52 s", q["why"])
        # only locked statuses after the start: shown, never the run's
        late = ecuframe.selection(path("98_late6_z1.txt", [(1160, run), (1320, run)]))
        self.assertFalse(late["settled"])
        self.assertIn("no status before the start", late["why"])
        # FALLBACK: the image's own, said so
        fb = s6((130, 136, 134, 128), m59tel.SRC_FALLBACK)
        p = path("98_fb_z1.txt", [(800, fb), (960, fb)])
        f = ecuframe.selection(p)
        self.assertTrue(f["settled"])
        self.assertIsNone(f["used"])
        out = io.StringIO()
        ecuframe.report_selection(p, out=out)
        self.assertIn("FALLBACK", out.getvalue())
        # a CRC wrong: not used
        bad = bytearray(saved)
        bad[7] ^= 1
        crc = ecuframe.selection(path("98_crc_z1.txt", [
            (800, bytes(bad)), (960, bytes(bad))]))
        self.assertIsNone(crc["used"])
        self.assertFalse(crc["settled"])
        self.assertEqual((crc["before"], crc["invalid"]), (0, 2))
        self.assertIn("no status with its CRC whole (2 not)", crc["why"])
        out = io.StringIO()
        ecuframe.report_selection(path("98_crc2_z1.txt", [
            (680, saved), (800, bytes(bad)), (840, saved), (1160, run)]), out=out)
        self.assertIn("2 statuses before the start, 1 after it (1 more with the CRC "
                      "wrong, not read)", out.getvalue())
        self.assertEqual(ecuframe.status_of(saved)["bytes"], A)
        self.assertEqual(ecuframe.status_of(m59tel.state3(A))["version"], 5)

    def test_a_trimming_images_four_move_with_the_engine_running(self):
        """`...-tel8` (ecu/README.md, *The idle's bytes trimmed by the
        ECU*): the release says the image trims; its IMAGE four are used,
        a step and a SET with the engine running unsettle nothing, and a
        stretch is read on the four it was held on."""
        with open(ecuframe.RELEASES, encoding="utf-8") as fh:
            names = {int(k): e["recipe"] for k, e in json.load(fh).items()}
        trimming = [k for k, n in names.items() if n.endswith(("-tel8", "-tel9"))]
        self.assertEqual(trimming, [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22])
        REL = 6
        B, B1, B2 = (128, 138, 134, 128), (128, 139, 134, 127), (129, 139, 133, 127)
        s6 = lambda four, src=m59tel.SRC_IMAGE, locked=True, rel=REL: m59tel.state6(  # noqa: E731
            four, src, rel, 0, locked)

        def path(name, statuses, extra=()):
            frames = sorted([Frame(ms, m59tel.CAN_ID3, st) for ms, st in statuses]
                            + capture2(100) + list(extra), key=lambda f: f.ts_ms)
            return self.path(name, frames)

        self.assertTrue(ecuframe.trims(ecuframe.status_of(s6(B))))
        self.assertFalse(ecuframe.trims(ecuframe.status_of(s6(B, rel=3))))
        self.assertFalse(ecuframe.trims(ecuframe.status_of(m59tel.state3(B))))
        self.assertEqual(ecuframe.used_four(ecuframe.status_of(s6(B1))), B1)
        self.assertIsNone(ecuframe.used_four(ecuframe.status_of(s6(B1, rel=3))))
        self.assertIsNone(ecuframe.used_four(ecuframe.status_of(
            s6(B1, m59tel.SRC_FALLBACK))))
        # two steps and a SET after the start (the engine turning from 1,000 ms)
        p = path("104_trim_z1.txt", [
            (680, s6(B, locked=False)), (840, s6(B, locked=False)), (1160, s6(B)),
            (1320, s6(B1)), (1480, s6(B1)), (1640, s6(B2)),
            (1800, s6(B, m59tel.SRC_TEMP)), (1960, s6(B, m59tel.SRC_TEMP))])
        chosen = ecuframe.selection(p)
        self.assertTrue(chosen["settled"], chosen["why"])
        self.assertTrue(chosen["trim"])
        self.assertEqual(chosen["used"], B)
        self.assertEqual(chosen["steps"], [(0.64, "IMAGE", B1), (0.96, "IMAGE", B2),
                                           (1.12, "TEMP", B)])
        out = io.StringIO()
        ecuframe.report_selection(p, out=out)
        text = out.getvalue()
        self.assertIn("1=128 2=128 3=138 4=134: the ECU's own, the trim running", text)
        self.assertIn("0.64 s  1=128 2=127 3=139 4=134  the trim's step", text)
        self.assertIn("1.12 s  1=128 2=128 3=138 4=134  a SET", text)
        # the same statuses under a release that does not trim: not one run
        q = ecuframe.selection(path("104_plain_z1.txt", [
            (680, s6(B, locked=False, rel=3)), (840, s6(B, locked=False, rel=3)),
            (1160, s6(B, rel=3)), (1320, s6(B1, rel=3))]))
        self.assertFalse(q["settled"])
        self.assertFalse(q["trim"])
        self.assertEqual(q["steps"], [])
        # the image's own fallback with the engine running (release 5: its
        # status's CRC found broken): not a run on one set, and said so
        f = ecuframe.selection(path("104_fault_z1.txt", [
            (680, s6(B, locked=False)), (840, s6(B, locked=False)), (1160, s6(B)),
            (1320, s6(B1)), (1480, s6(B, m59tel.SRC_FALLBACK))]))
        self.assertFalse(f["settled"])
        self.assertEqual(f["changed"], 0.8)
        self.assertIn("found its status's CRC broken", f["why"])
        # nothing moved
        still = ecuframe.selection(path("104_still_z1.txt", [
            (680, s6(B1, locked=False)), (840, s6(B1, locked=False)), (1160, s6(B1))]))
        self.assertEqual((still["settled"], still["used"], still["steps"]), (True, B1, []))
        out = io.StringIO()
        ecuframe.report_selection(path("104_still2_z1.txt", [
            (680, s6(B1, locked=False)), (840, s6(B1, locked=False)), (1160, s6(B1))]),
            out=out)
        self.assertIn("the trim: no step in the capture", out.getvalue())
        # SAVED with the engine running, or another release: still unsettled
        for late in (s6(B, m59tel.SRC_SAVED), s6(B, rel=4)):
            bad = ecuframe.selection(path(f"104_bad{late[0]}{late[1]}_z1.txt", [
                (680, s6(B, locked=False)), (840, s6(B, locked=False)), (1160, late)]))
            self.assertFalse(bad["settled"])
            self.assertIn("another release, or a source the running engine", bad["why"])
        # a stretch read on the four it was held on
        seen = [(t, s) for t, s in ecuframe.fuel_status(p)]
        self.assertEqual(ecuframe.four_through(seen, 0.2, 0.6)["four"], B)
        self.assertIsNone(ecuframe.four_through(seen, 0.2, 0.7))
        self.assertEqual(ecuframe.four_through(seen, 0.65, 0.9)["four"], B1)
        self.assertIsNone(ecuframe.four_through(seen, -1.0, -0.5))
        spans = ecuframe.held_spans(seen, 0.2, 1.2)
        self.assertEqual([(a, b, s["source"], s["four"]) for a, b, s in spans],
                         [(0.2, 0.64, "IMAGE", B), (0.64, 0.96, "IMAGE", B1),
                          (0.96, 1.12, "IMAGE", B2), (1.12, 1.2, "TEMP", B)])
        self.assertEqual(ecuframe.held_spans(seen, -1.0, -0.5), [])
        self.assertEqual([(a, b) for a, b, _ in ecuframe.held_spans(seen, -1.0, 0.1)],
                         [(0.0, 0.1)])


class TheStatusHeard(unittest.TestCase):
    """A format 6 status that stops coming (the audit's A017.2): the
    statuses before a silence say nothing of it. The engine turns from
    1,000 ms, a 0x280 every 10 ms; a status every 160 ms where one is
    sent."""
    B, B1 = (128, 138, 134, 128), (128, 139, 133, 128)

    def frames(self, statuses, seconds=300, release=5, source=m59tel.SRC_IMAGE,
               stopped=(), silent=()):
        """`statuses`: the ms a status is heard at, or (ms, four) / (ms,
        four, corrupt); the engine at nought through `stopped` (ms, ms)
        and no 0x280 at all through `silent`."""
        out = []
        for st in statuses:
            ms, four, corrupt = (st, self.B, False) if isinstance(st, int) else \
                (tuple(st) + (False,))[:3]
            data = bytearray(m59tel.state6(four, source, release, 0, ms > 1000))
            data[7] ^= int(corrupt)
            out.append(Frame(ms, m59tel.CAN_ID3, bytes(data)))
        for ms in range(1000, 1000 + seconds * 1000 + 1, 10):
            if any(a <= ms < b for a, b in silent):
                continue
            out.append(burst(ms, 0.0 if any(a <= ms < b for a, b in stopped) else 800.0))
        return sorted(out, key=lambda f: f.ts_ms)

    def every(self, a, b, four=None):
        return [(ms, four or self.B) for ms in range(a, b, 160)]

    def test_the_trims_window_is_longer_than_the_loss(self):
        # 256 engine cycles at the trim's highest speed, 1,200 rpm: a step
        # and its way back cannot hide in a silence that is not called one
        self.assertLess(ecuframe.STATUS_LOST_S, 256 * 120.0 / 1200 / 2)
        self.assertGreater(ecuframe.STATUS_LOST_S, 2 * 1.92)   # `98`'s longest, doubled

    def test_statuses_before_the_start_alone_do_not_settle_a_silent_run(self):
        """The review's two cases: two alike before the start and none
        after; two more just after it and none again -- five minutes of
        the engine running either way."""
        for release in (5, 3):                         # trimming, and not
            for last in (840, 1320):
                with self.subTest(release=release, last=last):
                    fr = self.frames([ms for ms in (680, 840, 1160, 1320) if ms <= last],
                                     release=release)
                    s = ecuframe.selection("synthetic", fr)
                    self.assertFalse(s["settled"])
                    self.assertIsNone(s["used"])
                    self.assertIn("0x6B2 LOST", s["why"])
                    (a, b), = s["lost"]
                    self.assertAlmostEqual(a, (max(last, 1000) - 680) / 1000.0, 2)
                    self.assertAlmostEqual(b, 300.32, 2)
                    self.assertEqual(s["quiet"], [])
                    self.assertEqual(s["invalid"], 0)          # told apart from a CRC
                    self.assertIsNone(s["changed"])            # and from FALLBACK
                    seen = ecuframe.fuel_status("synthetic", fr)
                    self.assertEqual(ecuframe.held_spans(seen, 1, 300), [])
                    self.assertIsNone(ecuframe.four_through(seen, 1, 300))
                    out = io.StringIO()
                    with unittest.mock.patch.object(ecuframe.canlog, "parse_file",
                                                    return_value=fr):
                        ecuframe.report_selection("synthetic", out=out, frames=fr)
                    self.assertIn("NOT KNOWN for the run", out.getvalue())
                    self.assertRegex(out.getvalue(), r"LOST +0\.\d\d-300\.32 s: no status")

    def test_a_trimming_image_needs_a_status_from_the_running_engine(self):
        # one second of the engine running, the statuses before the start
        # alone: a release that does not trim is settled as it always was
        # (its four are locked at the start), a trimming one is not
        for release, settled in ((3, True), (5, False)):
            s = ecuframe.selection("synthetic", self.frames(
                [680, 840], seconds=1, release=release, source=m59tel.SRC_SAVED))
            self.assertEqual((s["settled"], s["after"], s["lost"]), (settled, 0, []))
        self.assertIn("no status with the engine running", s["why"])
        ok = ecuframe.selection("synthetic", self.frames([680, 840, 1160], seconds=1))
        self.assertTrue(ok["settled"], ok["why"])
        self.assertEqual(ok["used"], self.B)

    def test_a_capture_begun_on_the_running_engine_is_read_on_a_trimming_image(self):
        """`107`, `110`-`114`: the SET sent to a running engine, the capture
        after it -- no status before the start is there to be had. The
        first two running statuses alike settle it on a trimming image;
        a start seen with none before it, another release's image, two
        that differ, one alone and a silence do not."""
        def run(statuses, release=5, turning=True):
            fr = self.frames(statuses, seconds=20, release=release)
            if turning:
                fr = sorted(fr + [burst(ms, 800.0) for ms in range(600, 1000, 10)],
                            key=lambda f: f.ts_ms)
            else:
                fr = sorted(fr + [burst(ms, 0.0) for ms in range(600, 1000, 10)],
                            key=lambda f: f.ts_ms)
            return ecuframe.selection("synthetic", fr)

        ok = run(self.every(1160, 21000))
        self.assertTrue(ok["settled"], ok["why"])
        self.assertTrue(ok["joined"])
        self.assertEqual((ok["used"], ok["steps"], ok["before"]), (self.B, [], 0))
        moved = run(self.every(1160, 9000) + self.every(9000, 21000, self.B1))
        self.assertTrue(moved["settled"], moved["why"])
        self.assertEqual((moved["used"], len(moved["steps"])), (self.B, 1))
        for bad, why in ((run(self.every(1160, 21000), release=3), "no status before"),
                         (run(self.every(1160, 21000), turning=False), "no status before"),
                         (run([(1160, self.B1)] + self.every(1320, 21000)),
                          "the first two statuses with the engine running differ"),
                         (run([1160]), "one status with the engine running"),
                         (run(self.every(1160, 9000)), "0x6B2 LOST")):
            self.assertFalse(bad["settled"])
            self.assertIsNone(bad["used"])
            self.assertIn(why, bad["why"])

    def test_a_hole_in_a_run_is_cut_out_of_its_spans(self):
        """Statuses every 160 ms but for one hole: under the limit it is
        the adapter's (`98` holds one of 1.92 s); past it the stretch is
        not known, whatever the statuses on its two sides say."""
        def run(hole, after=None):
            sts = [680, 840] + self.every(1160, 100000) \
                + self.every(99880 + hole, 300000, after)      # the last before: 99,880
            fr = self.frames(sts)
            return ecuframe.selection("synthetic", fr), ecuframe.fuel_status("synthetic", fr)

        s, seen = run(4000)
        self.assertTrue(s["settled"], s["why"])
        self.assertEqual(s["lost"], [])
        self.assertAlmostEqual(s["gap"], 4.0, 1)
        self.assertEqual([(a, b) for a, b, _ in ecuframe.held_spans(seen, 50, 250)],
                         [(50, 250)])
        self.assertEqual(ecuframe.four_through(seen, 50, 250)["four"], self.B)
        s, seen = run(6000)
        self.assertFalse(s["settled"])
        (a, b), = s["lost"]
        self.assertAlmostEqual(a, 99.2, 2)                     # t from the first frame, 680 ms
        self.assertAlmostEqual(b, 105.2, 2)
        spans = ecuframe.held_spans(seen, 50, 250)
        self.assertEqual([(round(a, 1), round(b, 1), st["four"]) for a, b, st in spans],
                         [(50, 99.2, self.B), (105.2, 250, self.B)])
        self.assertIsNone(ecuframe.four_through(seen, 50, 250))
        self.assertEqual(ecuframe.four_through(seen, 110, 250)["four"], self.B)
        # ... and the four heard after it are not carried back over it
        s, seen = run(6000, self.B1)
        spans = ecuframe.held_spans(seen, 50, 250)
        self.assertEqual([(round(a, 1), round(b, 1), st["four"]) for a, b, st in spans],
                         [(50, 99.2, self.B), (105.2, 250, self.B1)])
        # a status long before the stretch says nothing of it
        self.assertEqual(ecuframe.held_spans(seen[:2], 50, 250), [])
        self.assertIsNone(ecuframe.four_through(seen[:2], 50, 250))

    def test_statuses_with_the_crc_wrong_do_not_fill_a_silence(self):
        # heard and not read: counted apart, and the stretch still lost
        sts = [680, 840] + self.every(1160, 100000) \
            + [(ms, self.B, True) for ms in range(100000, 110000, 160)] \
            + self.every(110000, 300000)
        s = ecuframe.selection("synthetic", self.frames(sts))
        self.assertEqual(s["invalid"], 63)
        self.assertEqual(len(s["lost"]), 1)
        self.assertFalse(s["settled"])
        self.assertIn("0x6B2 LOST", s["why"])

    def test_a_key_cycle_is_no_loss(self):
        """The engine stopped, or the bus silent, between two statuses
        (`101`: 41.7 s at a petrol station): expected, counted apart."""
        saved = dict(release=3, source=m59tel.SRC_SAVED)
        sts = [680, 840] + self.every(1160, 100000) + self.every(140100, 300000)
        for kind in ("stopped", "silent"):
            with self.subTest(kind=kind):
                s = ecuframe.selection("synthetic", self.frames(
                    sts, **saved, **{kind: [(100000, 140000)]}))
                self.assertTrue(s["settled"], s["why"])
                self.assertEqual(s["lost"], [])
                (a, b), = s["quiet"]
                self.assertAlmostEqual(b - a, 40.22, 2)        # 99,880 to 140,100 ms
                self.assertLess(s["gap"], 0.3)
                out = io.StringIO()
                fr = self.frames(sts, **saved, **{kind: [(100000, 140000)]})
                ecuframe.report_selection("synthetic", out=out, frames=fr)
                self.assertIn("none lost; 1 longer with the engine stopped or the bus "
                              "silent (a key cycle: none expected), the longest 40.2 s",
                              out.getvalue())
        # the same silence with the engine running through it is a loss
        s = ecuframe.selection("synthetic", self.frames(sts, **saved))
        self.assertFalse(s["settled"])
        self.assertEqual((len(s["lost"]), s["quiet"]), (1, []))

    def test_format_5_says_nothing_once_the_crank_turns(self):
        st = m59tel.state3((132, 138, 134, 126), True, 3, 3)
        fr = sorted([Frame(ms, m59tel.CAN_ID3, st) for ms in (680, 840)]
                    + [burst(ms) for ms in range(1000, 61000, 10)], key=lambda f: f.ts_ms)
        s = ecuframe.selection("synthetic", fr)
        self.assertTrue(s["settled"], s["why"])
        self.assertEqual((s["used"], s["lost"], s["quiet"], s["gap"]),
                         ((132, 138, 134, 126), [], [], None))

    def test_what_the_corpus_holds(self):
        """The six captures with the frame: none lost, the longest
        stretch between two statuses with the engine running as measured
        (the figures `STATUS_LOST_S` was chosen on)."""
        fixtures = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "test", "fixtures")
        for name, gap, quiet in (("102_cyl2860tel7a_z1.txt", 0.64, 1),
                                 ("103_cyl2860tel7b_z1.txt", 0.64, 0)):
            s = ecuframe.selection(os.path.join(fixtures, name))
            self.assertTrue(s["settled"], s["why"])
            self.assertEqual((s["lost"], len(s["quiet"])), ([], quiet))
            self.assertAlmostEqual(s["gap"], gap, 2)


@contextlib.contextmanager
def mock_summary(path):
    from unittest import mock
    with mock.patch.object(ecuframe, "SUMMARY", path):
        yield


class AsVcds(unittest.TestCase):
    """`sampled()` and `vcds_log()`: what knockscan.py, loadaxis.py,
    altfactor.py and weakcontext.py read off a capture in a log's place."""

    def test_every_field_is_held_from_its_last_frame(self):
        s = ecuframe.sampled("synthetic", 0.1, frames=capture2(300))
        t, rpm, f = s[10]
        self.assertEqual(rpm, 800.0)
        self.assertEqual(f["load"], 30)
        self.assertEqual(f["cap"], 21000)
        self.assertIn("plate", f)
        self.assertIn("retard2", f)

    def test_a_field_older_than_a_second_is_not_held(self):
        s = ecuframe.sampled("synthetic", 0.1,
                             frames=capture2(300, lose2=range(50, 300)))
        late = [f for t, _, f in s if t > 1.6]
        self.assertTrue(late)
        self.assertTrue(all("plate" not in f and "load" in f for f in late))

    def test_the_groups_come_in_vcds_units_and_020s_order(self):
        cells = lambda k: dict(engine2(k), retard1=1, retard3=2, retard4=3,
                               retard2=4)
        with tempfile.TemporaryDirectory() as d:
            tel4 = os.path.join(d, "96_tel4_z1.txt")
            tel3 = os.path.join(d, "94_tel3_z1.txt")
            write_capture(tel4, capture2(300, cells), clock="2026-12-21T08:00:00.000+01:00")
            write_capture(tel3, capture2(300, cells))
            with contextlib.redirect_stderr(io.StringIO()):
                log, log3 = ecuframe.vcds_log(tel4), ecuframe.vcds_log(tel3)
        c = cells(250)
        t, f = log["020"][-1]
        self.assertEqual(f, ["0.75", "1.5", "2.25", "3"])
        _, f = log["003"][-1]
        self.assertEqual(float(f[0]), 800.0)
        self.assertAlmostEqual(float(f[2]), 0.434 * c["plate"], places=3)
        self.assertAlmostEqual(float(f[3]), 0.75 * (96 - c["spark"]), places=3)
        self.assertEqual(log3["003"][-1][1][3], "")       # not known: no 003.4
        _, f = log["006"][-1]
        self.assertAlmostEqual(float(f[3]), 100 * (126 - 128) / 128, places=3)
        self.assertAlmostEqual(float(f[2]), 1.5 * ((c["intake"] >> 1) - 32), places=3)
        self.assertTrue(ecuframe.is_capture(tel4))
        self.assertFalse(ecuframe.is_capture("vcds-x-003.CSV"))
