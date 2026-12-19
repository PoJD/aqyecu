"""ecuframe.py: the ECU's own frame, 0x6B0, read from a capture.

The frames here are made by `m59tel.encode()`, which `ecu/test_m59tel.py`
holds against the patch's own bytes on every page. One capture holds the
frame, `89` (18/12/2026 night, the first image written that sends it):
with the ignition on and the engine stopped only, for that image's two
changed calls stand in a loop the ECU leaves when the engine starts
(`TheFirstCapture`, below; ecu/README.md, *The first write*).
"""
import contextlib
import errno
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
                "altitude": 124, "adapt_add": 2, "adapt_mul": 125,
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
    """`--knocks`: a knock's step comes back after about two seconds, a
    stored retard put back on entering a region every few tenths."""

    @staticmethod
    def held(k, start, steps, every):
        """Slot value at burst k: `steps` map steps from burst `start`,
        one given back every `every` bursts."""
        if k < start:
            return 0
        return max(0, steps - (k - start) // every)

    def test_a_knock_holds_its_step_two_seconds(self):
        rows = rows_of(capture(1500, lambda k: {
            "retard2": self.held(k, 300, 4, 210)}))[0]
        self.assertEqual([(c, rise, kind) for _, c, rise, kind in ecuframe.knocks(rows)],
                         [(2, 3.0, "knock")])

    def test_a_value_given_back_in_tenths_was_put_back(self):
        rows = rows_of(capture(1500, lambda k: {
            "retard2": self.held(k, 300, 6, 40)}))[0]
        self.assertEqual([(c, rise, kind) for _, c, rise, kind in ecuframe.knocks(rows)],
                         [(2, 4.5, "put back")])

    def test_a_retard_gone_at_once_with_the_load_is_still_a_knock(self):
        rows = rows_of(capture(1500, lambda k: {
            "retard3": 4 if 300 <= k < 360 else 0}))[0]
        self.assertEqual([(c, kind) for _, c, _, kind in ecuframe.knocks(rows)],
                         [(3, "knock")])

    def test_a_second_knock_on_a_held_retard_is_its_own_rise(self):
        rows = rows_of(capture(1500, lambda k: {
            "retard2": self.held(k, 300, 4, 210) + (4 if k >= 600 else 0)}))[0]
        self.assertEqual([(c, rise, kind) for _, c, rise, kind in ecuframe.knocks(rows)],
                         [(2, 3.0, "knock"), (2, 3.0, "knock")])

    def test_the_cylinders_come_in_times_order(self):
        rows = rows_of(capture(1500, lambda k: {
            "retard3": 4 if k >= 500 else 0, "retard1": 4 if k >= 300 else 0}))[0]
        self.assertEqual([c for _, c, _, _ in ecuframe.knocks(rows)], [1, 3])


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
        of them at 4,800-5,300 rpm in 5th (open.md S4)."""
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
