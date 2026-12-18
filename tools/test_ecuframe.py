"""ecuframe.py: the ECU's own frame, 0x6B0, read from a capture.

No capture holds the frame yet (the image that sends it is built and not
written, 18/12/2026): the frames here are made by `m59tel.encode()`, which
`ecu/test_m59tel.py` holds against the patch's own bytes on every page.
"""
import contextlib
import io
import os
import tempfile
import unittest

import ecuframe
import m59tel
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
        frames.insert(3, Frame(1012, 0x6B1, bytes(8)))
        frames.insert(3, Frame(1012, m59tel.CAN_ID, bytes(4)))
        rows, _ = rows_of(frames)
        self.assertEqual(len(rows), 4)

    def test_a_capture_without_the_adapters_clock_is_refused(self):
        with self.assertRaises(SystemExit):
            ecuframe.read("x", [Frame(None, 0x280, bytes(8))])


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
                "altitude": 124, "adapt_add": 130, "adapt_mul": 125,
                "retard3": 4 if 300 <= k < 500 else 0,
                "lambda": 0x8000 + (200 if k % 100 < 50 else -200),
                "front": 38 + 90, "rear": 38 + 130,
                "misf3": k // 500}

    def text(self, fn, *args):
        out = io.StringIO()
        fn(*args, out=out)
        return out.getvalue()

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


if __name__ == "__main__":
    unittest.main()
