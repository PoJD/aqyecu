#!/usr/bin/env python3
"""Tests for changecheck.py -- every capture against every capture before it.

What is held:

- the table of figures is whole: every key once, the data file's columns
  in the same order, every figure printable in both languages
- the verdict: below, above or inside the range of the earlier captures,
  better or worse by the figure's own sense; the shift against the
  captures before the last change, in the drive-to-drive noise of captures
  with no change between (the pair across a change left out); a
  prediction -- KEY+, KEY-, KEY=, with its hypothesis -- read on the
  shift, kept, and scored by hypothesis
- the longest stop's phases, minutes 2-10 and 10-25
- the slow swing is read in its band and nowhere else
- the air mass meter's state: b7 at full throttle in 3rd and 4th brought
  to 4,500 rpm, too few seconds no state, the edges in the gaps; `49`
  reads low (H23's list), and `check` says the state
- each capture finds its own VCDS logs and no other session's
- on a real capture (`49`) the row carries what the other tools give:
  0x606's figures, 3's floor in its known range, the two 032 readings of
  test/fixtures/README.md, and nothing read past `--until`
- the second frame 0x6B1 in VCDS's place (plan.md, *The tools off VCDS's
  logs*): on `94` and `96` its figures against the same figures from
  their VCDS logs over the same seconds, the differences as written in
  `second_part`'s docstring; 003.4 and the spark's gain from `-tel4`
  alone; a capture with no VCDS log runs through, dated by `--date`,
  `misf014` left empty, every figure the frames gave in VCDS's place
  named in `src`, and `check` says where a series changes its source
- `regrade`'s figures are the row's own, and a capture read to a second
  keeps that second in its row
- the figure draws, in both languages, with no script
"""

from __future__ import annotations

import fixturecache  # noqa: F401 -- before any canlog import; see its docstring
import io
import math
import os
import re
import statistics
import tempfile
import unittest
from unittest import mock

import changecheck as cc
import idledips
from idledips import FIXTURES


class TableTest(unittest.TestCase):

    def test_keys(self):
        self.assertEqual(len(cc.KEYS), len(set(cc.KEYS)))
        self.assertEqual(cc.FIELDS[2:-5], cc.KEYS + cc.RISES)
        self.assertEqual(cc.FIELDS[-5:], ("wot_pulls", "src", "until",
                                          "event_en", "event_cs"))
        self.assertLessEqual(set(cc.GRADES), set(cc.KEYS))
        for m in cc.METRICS:
            if m[0] == "--":
                self.assertEqual(len(m), 3)
            else:
                self.assertEqual(len(m), 6)
                self.assertIn(m[4], (-1, 0, 1))
        for key in cc.FIGURE:
            self.assertIn(key, cc.SPEC)


def _rows(values, key="grade", event_at=None):
    rows = [{"cap": str(19 + i), key: "" if v is None else str(v)}
            for i, v in enumerate(values)]
    if event_at is not None:
        rows[event_at - 19]["event_en"] = "a change"
    return rows


#: 19-27 before a change at 28, 28-29 after it.
BEFORE = [60, 62, 58, 61, 59, 60, 63, 57, 60]


class CheckTest(unittest.TestCase):

    def test_compare_against_everything(self):
        rows = _rows([60, 55, 65, 50, 70, 40])
        c = cc.compare(rows, "24", "grade")
        self.assertEqual((c["new"], c["lo"], c["hi"], c["n"], c["rank"], c["verdict"]),
                         (40.0, 50.0, 70.0, 5, 1, "below"))
        self.assertEqual(c["median"], 60.0)
        self.assertEqual(cc.compare(_rows([60, 55, 65, 50, 70, 62]), "24",
                                    "grade")["verdict"], "inside")
        self.assertIsNone(cc.compare(_rows([60, 55, None, 62]), "22",
                                     "grade")["verdict"])   # two earlier

    def test_later_captures_are_not_the_reference(self):
        rows = _rows([60, 55, 65, 40, 10, 100])
        self.assertEqual(cc.compare(rows, "22", "grade")["n"], 3)

    def test_recent_and_noise(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        self.assertEqual([r["cap"] for r in cc.recent(rows, "28")],
                         [str(c) for c in range(19, 28)])
        self.assertEqual([r["cap"] for r in cc.recent(rows, "29")],
                         [str(c) for c in range(19, 28)])
        # the pair across the change (60 -> 40) is not noise
        diffs = [abs(b - a) for a, b in zip(BEFORE, BEFORE[1:])] + [2.0]
        sd = 1.4826 * statistics.median(diffs) / math.sqrt(2.0)
        self.assertAlmostEqual(cc.noise(rows, "grade"), sd)
        c = cc.compare(rows, "28", "grade")
        self.assertAlmostEqual(c["before"], sum(BEFORE) / len(BEFORE))
        self.assertLess(c["z"], -cc.Z_MOVED)

    def test_outcome(self):
        self.assertEqual(cc.outcome(-1, -3.0), "hit")
        self.assertEqual(cc.outcome(1, -3.0), "miss")
        self.assertEqual(cc.outcome(1, 0.5), "not shown")
        self.assertEqual(cc.outcome(0, 0.5), "hit")
        self.assertEqual(cc.outcome(0, 2.5), "miss")
        self.assertEqual(cc.outcome(1, None), "not read")

    def test_words(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        out = io.StringIO()
        got, oc = cc.check(rows, "28", ["grade-@H1", "grade_e="], out=out)
        text = out.getvalue()
        self.assertEqual(got["grade"]["verdict"], "below")
        self.assertIn("as predicted", text)
        self.assertEqual(oc[0], ("grade", -1, "H1", "hit"))
        self.assertEqual(oc[1][3], "not read")       # no grade_e in these rows
        out = io.StringIO()
        cc.check(rows, "28", ["grade+"], out=out)
        self.assertIn("AGAINST the prediction", out.getvalue())
        out = io.StringIO()
        cc.check(rows, "28", ["grade="], lang="cs", out=out)
        self.assertIn("PROTI předpovědi", out.getvalue())
        with self.assertRaises(SystemExit):
            cc.check(rows, "28", ["nonsense+"], out=io.StringIO())

    def test_a_predicted_move_says_what_it_needs(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        c = cc.compare(rows, "28", "grade")
        sd = cc.noise(rows, "grade")
        want = c["before"] - cc.Z_MOVED * sd * math.sqrt(1 + 1 / len(BEFORE))
        self.assertAlmostEqual(cc.needs(rows, c, "grade", -1), want)
        self.assertAlmostEqual(cc.needs(rows, c, "grade", 1),
                               2 * c["before"] - want)
        self.assertIsNone(cc.needs(rows, c, "grade", 0))
        # the shift at that value is exactly the move's edge
        edge = _rows(BEFORE + [want], event_at=28)
        self.assertAlmostEqual(cc.compare(edge, "28", "grade")["z"], -cc.Z_MOVED)
        out = io.StringIO()
        cc.check(rows, "28", ["grade-"], out=out)
        self.assertIn("a move needs <= ", out.getvalue())
        self.assertNotIn("OUT OF REACH", out.getvalue())

    def test_a_fall_no_drive_could_show_is_out_of_reach(self):
        # the audit's A008.2: one reference capture, a rate near zero and
        # a wide noise -- not even no weak strokes at all would be a move
        before = [8.0, 2.0, 9.0, 1.0, 7.0, 3.0, 8.0, 2.0, 7.5]
        rows = _rows(before + [0.0], key="weak23", event_at=28)
        out = io.StringIO()
        got, oc = cc.check(rows, "28", ["weak23-"], out=out, base=["27"])
        self.assertLess(cc.needs(rows, got["weak23"], "weak23", -1), 0.0)
        self.assertEqual(oc[0][3], "not shown")
        self.assertIn("OUT OF REACH", out.getvalue())
        out = io.StringIO()
        cc.check(rows, "28", ["weak23-"], lang="cs", out=out, base=["27"])
        self.assertIn("MIMO DOSAH", out.getvalue())

    def test_unpredicted_is_watched(self):
        rows = _rows(BEFORE + [90], event_at=28)
        out = io.StringIO()
        cc.check(rows, "28", [], out=out)
        self.assertIn("moved -- to watch, worse", out.getvalue())

    def test_record_and_score(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        got, oc = cc.check(rows, "28", ["grade-@H1", "grade+@H2"],
                           out=io.StringIO())
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "p.csv")
            cc.record("a change", rows, "28", got, oc, path)
            cc.record("a change", rows, "28", got, oc, path)   # replaced, not doubled
            kept = cc.load_predictions(path)
            self.assertEqual(len(kept), 2)
            tab = cc.score(path, out=io.StringIO())
        self.assertEqual(tab, {"H1": {"hit": 1}, "H2": {"miss": 1}})
        # the captures `before` came from and the figure's window are kept
        # with each prediction (the audit's A012.2)
        self.assertEqual({r["window"] for r in kept}, {cc.IDLE_WINDOW})
        self.assertTrue(all(r["base"] and "28" not in r["base"].split() for r in kept))

    def test_the_base_is_the_captures_given(self):
        rows = _rows(BEFORE + [40, 42], event_at=28)
        got, oc = cc.check(rows, "28", ["grade-"], out=io.StringIO(), base={"25", "26"})
        self.assertEqual(got["grade"]["base"], ["25", "26"])


class ShareTest(unittest.TestCase):

    def test_last_month_pooled(self):
        rows = [{"cap": "40", "date": "2026-10-01", "rises014_3": "100",
                 "rises014_4": "0", "rises014_1": "0", "rises014_2": "0"},
                {"cap": "50", "date": "2026-11-10", "rises014_3": "80",
                 "rises014_4": "20", "rises014_1": "", "rises014_2": ""},
                {"cap": "55", "date": "2026-11-26", "rises014_3": "90",
                 "rises014_4": "0", "rises014_1": "10", "rises014_2": "0"}]
        pct, total, caps, d0, d1 = cc.share014(rows)
        self.assertEqual((total, caps, d0, d1), (200.0, ["50", "55"],
                                                 "2026-11-10", "2026-11-26"))
        self.assertAlmostEqual(pct[3], 85.0)
        self.assertIsNone(cc.share014([{"cap": "1"}]))

    def test_share014_ends_on_the_factory_fuel_mask(self):
        # the owner, 18/12: from `76` the fuel factor masks 3's fault
        rows = [{"cap": "75", "date": "2026-12-14", "rises014_3": "90",
                 "rises014_4": "10", "rises014_1": "0", "rises014_2": "0"},
                {"cap": "76", "date": "2026-12-15", "rises014_3": "0",
                 "rises014_4": "100", "rises014_1": "0", "rises014_2": "0"}]
        pct, total, caps, d0, d1 = cc.share014(rows)
        self.assertEqual((total, caps, d1), (100.0, ["75"], "2026-12-14"))
        self.assertAlmostEqual(pct[3], 90.0)
        pct, total, caps, _, _ = cc.share014(rows, last_cap=None)
        self.assertEqual(caps, ["75", "76"])


class PhasesTest(unittest.TestCase):

    def test_phases(self):
        read = []
        for k in range(50):                       # 25 minutes of windows
            read.append({"into": 30.0 * k, "grade": 50.0, "common": 3.0,
                         "d3": -8.0 if k < 20 else -20.0, "n": 400,
                         "w1": 0, "w2": 0, "w3": 2, "w4": 0})
        got = cc.phases(read)
        self.assertAlmostEqual(got["d3_e"], -8.0)
        self.assertAlmostEqual(got["weak3_e"], 20.0)   # 2 of 100 strokes
        self.assertAlmostEqual(got["swell_l"], 100.0)
        self.assertNotIn("grade_l", cc.phases(read[:24]))   # too little late


class BandTest(unittest.TestCase):

    def test_band(self):
        dt, n = cc.HUNT_STEP_S, int(cc.HUNT_WINDOW_S / cc.HUNT_STEP_S)
        inside = [2.0 * math.sin(2 * math.pi * 0.8 * j * dt) for j in range(n)]
        outside = [2.0 * math.sin(2 * math.pi * 3.0 * j * dt) for j in range(n)]
        self.assertAlmostEqual(cc._band_rms(inside, dt, cc.HUNT_BAND),
                               2.0 / math.sqrt(2.0), places=3)
        self.assertLess(cc._band_rms(outside, dt, cc.HUNT_BAND), 0.01)


class SwingTest(unittest.TestCase):
    """The slow swing read clear of the engine's way down behind a touch of
    the accelerator (docs/proposals.md F30, 29/12/2026)."""

    class Stand:
        """A standing run and the capture round it: `rpm(t)` over `S` seconds."""

        def __init__(self, rpm, S=200.0):
            self.T, self.R, t = [], [], 0.0
            while t < S:
                self.T.append(t)
                self.R.append(rpm(t))
                t += 30.0 / self.R[-1]
            self.cut, self.all_runs, self.rpm = [False] * len(self.T), [self], rpm
            self.oil = type("Oil", (), {"at": staticmethod(lambda t: 95.0)})
            self.ch = {"inj": type("Inj", (), {"at": staticmethod(lambda t: 30.0)})}

        def span(self, a, b):
            return (sum(t < a for t in self.T), sum(t < b for t in self.T))

        def ac_between(self, a, b):
            return False

        def speed(self, t):
            return self.rpm(t) if t <= self.T[-1] else None

    @staticmethod
    def swing(t):
        return 2.0 * math.sin(2 * math.pi * 0.8 * t)

    def test_a_stand_behind_a_touch_reads_as_one_without(self):
        calm = self.Stand(lambda t: 800.0 + self.swing(t))
        touched = self.Stand(lambda t: 800.0 + 330.0 * math.exp(-t / 1.5) + self.swing(t))
        self.assertLess(cc.settled_from(calm), 0.1)            # as before: from the run's second stroke
        self.assertAlmostEqual(cc.settled_from(touched), 1.8 + cc.HUNT_SETTLED_S, delta=0.3)
        want = 2.0 / math.sqrt(2.0)
        self.assertAlmostEqual(cc.hunt(calm)[0], want, delta=0.05)
        self.assertAlmostEqual(cc.hunt(touched)[0], want, delta=0.1)

    def test_a_dip_on_the_way_down_begins_it_anew(self):
        def rpm(t):
            return 1000.0 if t < 2.0 or 3.0 < t < 5.0 else 800.0
        self.assertAlmostEqual(cc.settled_from(self.Stand(rpm)), 5.0 + cc.HUNT_SETTLED_S, delta=0.1)

    def test_a_run_never_at_its_idle_gives_nothing(self):
        stand = self.Stand(lambda t: 800.0 if t % 2.0 < 1.2 else 1000.0)
        self.assertIsNone(cc.settled_from(stand))
        self.assertEqual(cc.hunt(stand), (None, None))


class LogsTest(unittest.TestCase):

    def test_a_capture_is_dated_by_its_host_clock_line(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            new = os.path.join(d, "98_x_z1.txt")
            old = os.path.join(d, "97_x_z1.txt")
            with open(new, "w") as fh:
                fh.write("# host clock at the first frame: 2026-12-21T07:41:12.345+01:00\n"
                         "t1A0800400100000000003A2F\n")
            with open(old, "w") as fh:
                fh.write("t1A0800400100000000003A2F\n")
            self.assertEqual(cc.capture_date(new), "2026-12-21")
            self.assertIsNone(cc.capture_date(old))

    def test_session_date(self):
        self.assertEqual(cc.session_date(cc.logs_of("55")), "2026-11-26")
        self.assertEqual(cc.session_date(cc.logs_of("19")), "2026-09-24")
        self.assertIsNone(cc.session_date([]))
        # 65's session runs over midnight: the date is the start's
        self.assertEqual(cc.session_date(cc.logs_of("65")), "2026-12-08")

    def test_a_session_over_midnight_keeps_its_order(self):
        """65: 032 cold at 23:02 on 8/12 and on the way home at 00:01 on
        9/12 -- the clock alone put the second first."""
        names = {os.path.basename(p): p for p in cc.logs_of("65")}
        start = cc.header_seconds(names["vcds-first1-start-adaptations-032-055.csv"])
        end = cc.header_seconds(names["vcds-first1-end-adaptations-032-055.csv"])
        self.assertAlmostEqual(end - start, 3529.0)

    def test_logs_of(self):
        names = [os.path.basename(p) for p in cc.logs_of("51")]
        self.assertTrue(names)
        self.assertTrue(all(n.startswith("vcds-step8a-") for n in names))
        names = [os.path.basename(p) for p in cc.logs_of("55")]
        self.assertIn("vcds-step8ad-home-stop-014-001-003.csv", names)
        self.assertEqual(cc.logs_of("99"), [])


class RealCaptureTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.path = os.path.join(FIXTURES, "49_warm_drive_z1.txt")
        cls.row = cc.measure(cls.path)
        cls.grades = cc.grades(cls.path)

    def test_row(self):
        r = self.row
        self.assertEqual(r["cap"], "49")
        frames = idledips.canlog.parse_file(self.path)
        s = idledips.drive_summary(frames)
        self.assertEqual(r["health606"], s[1])
        self.assertAlmostEqual(r["misf606"], s[2] / 10.0)
        self.assertTrue(-12.0 < r["floor_d3"] < -5.0)
        self.assertTrue(40.0 < r["grade"] < 80.0)
        self.assertTrue(2.0 < r["common"] < 4.0)
        self.assertGreater(r["stop_min"], 10.0)
        # test/fixtures/README.md, 49's row: 032 -14.8 before, -7.0 after
        self.assertEqual(r["a032_idle_before"], -14.8)
        self.assertEqual(r["a032_idle_after"], -7.0)
        self.assertGreaterEqual(r["pulls"], 3)
        self.assertEqual(r["date"], "2026-11-12")
        self.assertEqual(r["adapt_fresh"], 0.0)
        self.assertTrue(90.0 < r["oil_idle"] < 110.0)
        self.assertTrue(0.0 < r["tank"] < 60.0)
        self.assertIsNotNone(r["grade_e"])
        self.assertIsNone(r.get("spark_gain"))      # no 003 in 49's logs
        # refuted.md C46, *Not one night*: 49 among the low drives
        self.assertEqual(cc.maf_state(r["wot_b7"]), "low")
        # A005.1: 014's rate is over the time recognition was on, and
        # cover014 says how much of the warm idle that was -- all of it on
        # 49 (captures.csv)
        self.assertGreater(r["cover014"], 99.0)
        self.assertIn("cover014", cc.CIRCUMSTANCES)

    def test_until(self):
        short = cc.measure(self.path, logs=[], until=600.0, date="2026-11-12")
        self.assertIsNone(short.get("idle_min"))     # the stop comes later
        self.assertIsNone(short.get("a032_idle_before"))
        # no VCDS log to take the day from: the one given
        self.assertEqual(short["date"], "2026-11-12")

    def test_no_frame_no_figure_of_it(self):
        self.assertIsNone(self.row.get("misf_ecu"))

    def test_the_grades_alone_are_the_rows_own(self):
        """What `regrade` writes into a row is what `add` would."""
        got = self.grades
        self.assertEqual(set(got), {*cc.GRADES, "idle_min"})
        self.assertEqual(got, {k: self.row.get(k) for k in got})
        self.assertIsNotNone(got["grade_e"])

    def test_a_row_is_regraded_only_on_its_own_reading(self):
        row = {k: cc._fmt(k, self.row.get(k)) for k in cc.FIELDS}
        row["event_en"], new = "a change", dict(self.grades, grade=12.0)
        kept = dict(row)
        self.assertEqual(cc.regraded(row, new), f"grade {kept['grade']} -> 12.0")
        self.assertEqual(row, dict(kept, grade="12.0"))
        self.assertEqual(cc.regraded(row, new), "as it was")
        row = dict(kept)
        self.assertIn("NOT THE ROW'S READING",
                      cc.regraded(row, dict(new, idle_min=1.0)))
        self.assertEqual(row, kept)


class ConverterTest(unittest.TestCase):
    """The converter's figures as a series (`cat_part`, `catscan.series()`;
    F23, 28/12/2026, P0422 behind `146`)."""

    def test_the_figures_are_catscans_under_their_keys(self):
        self.assertEqual(cc.CATS, ("cat_load_v", "cat_load_of", "cat_idle10", "cat_out_min",
                                   "cat_back_s", "cat_test_min", "cat_test_s", "cat_test_v",
                                   "cat_test_follow"))
        self.assertLessEqual(set(cc.CATS), set(cc.KEYS))
        with mock.patch.object(cc.catscan, "series",
                               return_value={"load_v": 0.04, "test_s": 190.0}) as series:
            self.assertEqual(cc.cat_part(["rows"], ["bursts"], ["second"]),
                             {"cat_load_v": 0.04, "cat_test_s": 190.0})
            series.assert_called_once_with(["rows"], ["bursts"], ["second"])
            self.assertEqual(cc.cat_part([], [], []), {})          # no frame of the ECU's
        self.assertEqual({"cat_" + k for k in ("load_v", "load_of", "idle10", "out_min", "back_s",
                                               "test_min", "test_s", "test_v", "test_follow")},
                         set(cc.CATS))

    def test_a_rows_converter_figures_alone_are_replaced(self):
        row = {"cap": "9", "grade": "30.0", "cat_load_v": "0.0400", "cat_out_min": "8.30"}
        new = dict.fromkeys(cc.CATS)
        new.update(cat_load_v=0.05, cat_test_s=190.0)
        self.assertEqual(cc.with_cats(row, new), "cat_load_v 0.0400 -> 0.0500, "
                                                 "cat_out_min 8.30 -> -, cat_test_s - -> 190.0")
        self.assertEqual((row["grade"], row["cat_load_v"], row["cat_out_min"], row["cat_test_s"]),
                         ("30.0", "0.0500", "", "190.0"))
        self.assertEqual(cc.with_cats(row, new), "as it was")

    def test_the_file_has_them_from_the_first_capture_with_both_probes(self):
        """In the trips in which the ECU's test reported it had had 130 to
        230 s in its window (`catscan.py`'s docstring, `evidence.md`,
        *Other*); `146`, P0422 behind it, has no report and the rear probe
        following from 6.4 minutes into its stop."""
        rows = {r["cap"]: r for r in cc.load()}
        had = [float(r["cat_test_s"]) for r in rows.values() if r.get("cat_test_s")]
        self.assertGreaterEqual(len(had), 12)
        self.assertTrue(all(130 <= s <= 230 for s in had), had)
        self.assertFalse(any(r.get(k) for r in rows.values() if int(r["cap"]) < 89 for k in cc.CATS))
        last = rows["146"]
        self.assertEqual((last["cat_test_s"], last["cat_test_min"]), ("", ""))
        self.assertAlmostEqual(float(last["cat_out_min"]), 6.4, delta=0.05)
        self.assertAlmostEqual(float(rows["140"]["cat_test_s"]), 191, delta=1)


class RangeTest(unittest.TestCase):
    """The whole range's five figures as a series (`map_part`,
    `enginemap.series()`; F9, 28/12/2026)."""

    def test_the_figures_are_enginemaps_under_their_keys(self):
        self.assertEqual(cc.MAPS, ("map_d14", "map_d32", "map_lift_h", "map_need_idle", "map_need_part"))
        self.assertLessEqual(set(cc.MAPS), set(cc.KEYS))
        with mock.patch.object(cc.enginemap, "drive", return_value="a drive") as drive, \
                mock.patch.object(cc.enginemap, "series", return_value={"d14": -1.0}) as series:
            self.assertEqual(cc.map_part("p", ["frames"], ["rows"], ["second"]),
                             {"map_d14": -1.0})
            drive.assert_called_once_with("p", ["frames"], ["rows"], ["second"])
            series.assert_called_once_with("a drive")
        with mock.patch.object(cc.enginemap, "drive", return_value=None):
            self.assertEqual(cc.map_part("p", ["frames"]), {})    # no frame of the ECU's

    def test_a_rows_range_figures_alone_are_replaced(self):
        row = {"cap": "9", "grade": "30.0", "cat_load_v": "0.0400", "map_d14": "-1.000"}
        new = dict.fromkeys(cc.MAPS)
        new.update(map_d32=0.5)
        self.assertEqual(cc.with_cats(row, new, cc.MAPS), "map_d14 -1.000 -> -, map_d32 - -> 0.500")
        self.assertEqual((row["grade"], row["cat_load_v"], row["map_d14"]), ("30.0", "0.0400", ""))

    def test_the_file_has_them_and_they_step_with_the_fuel_found_by_driving(self):
        """4 rougher than 1 and 3 than 2 under a part load on every capture
        with the frame (`refuted.md` D21, *The whole range on the frame*);
        more so from the night of 23-24/12, the fuel by cylinder found by
        driving (`121`, `123` on), than before it."""
        rows = {r["cap"]: r for r in cc.load()}
        have = {c: (float(r["map_d14"]), float(r["map_d32"])) for c, r in rows.items()
                if r.get("map_d14")}
        self.assertGreaterEqual(len(have), 30)
        self.assertFalse(any(int(c) < 89 for c in have))
        self.assertTrue(all(a < -0.7 and b > 0.3 for a, b in have.values()), have)
        before = [v for c, v in have.items() if int(c) <= 120 or c == "122"]
        after = [v for c, v in have.items() if c == "121" or int(c) >= 123]
        self.assertGreater(min(a for a, _ in before), max(a for a, _ in after))
        self.assertLess(max(b for _, b in before), min(b for _, b in after))
        self.assertAlmostEqual(have["109"][0], -0.99, delta=0.01)


class TheCutKeptTest(unittest.TestCase):
    """A capture read only to a second (`--until`) says so in its row, and
    is read to it again by whatever reads it again."""

    def test_the_row_keeps_it_and_gives_it_back(self):
        rows = _rows([60, 62])
        rows[0]["until"] = "1690"
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "captures.csv")
            cc.save(rows, path)
            back = cc.load(path)
        self.assertEqual(back[0]["until"], "1690")
        self.assertEqual(cc.kept_until(back, back[0]["cap"]), 1690.0)
        self.assertIsNone(cc.kept_until(back, back[1]["cap"]))
        self.assertIsNone(cc.kept_until(back, "none such"))

    def test_the_captures_cut_short_are_all_in_the_file(self):
        """Each `--until` test/fixtures/README.md names is its row's."""
        with open(os.path.join(FIXTURES, "README.md"), encoding="utf-8") as fh:
            said = {m.group(1): float(u) for line in fh
                    for m in [re.match(r"\| `(\d+)_", line)] if m
                    for u in re.findall(r"--until (\d+)", line)[-1:]}
        rows = cc.load()
        self.assertGreaterEqual(len(said), 4)
        self.assertEqual({c: cc.kept_until(rows, c) for c in said}, said)

    def test_a_captures_file_by_its_number(self):
        self.assertEqual(os.path.basename(cc.fixture_of("49")),
                         "49_warm_drive_z1.txt")
        self.assertIsNone(cc.fixture_of("4"))


class FrameTest(unittest.TestCase):
    """The ECU's own frame 0x6B0 in place of VCDS's logs (`91`: 014 003
    020 through the drive, 032 055 at its end)."""

    @classmethod
    def setUpClass(cls):
        cls.path = os.path.join(FIXTURES, "91_wot3tel2b_z1.txt")
        frames = idledips.canlog.parse_file(cls.path)
        cls.wcap = cc.weakcontext.Capture(cls.path, frames)
        cls.got = cc.frame_part(cls.wcap, cls.path, frames)

    def test_032_is_the_captures_first_and_last_frame(self):
        g = self.got
        # the end is VCDS's own reading of the session (-4.7 / 5.5, 032 055
        # at the end); the start no log of `91` has
        self.assertEqual((g["a032_idle_after"], g["a032_part_after"]), (-4.7, 5.5))
        self.assertEqual((g["a032_idle_before"], g["a032_part_before"]), (-3.9, 5.5))

    def test_the_warm_idles_figures(self):
        g = self.got
        self.assertTrue(-1.0 < g["lambda"] < 1.0)
        self.assertTrue(0.5 < g["lambda_sd"] < 2.5)
        self.assertTrue(0.2 < g["front_v"] < 0.6)
        self.assertTrue(0.4 < g["rear_v"] < 0.8)
        # 014.4 by VCDS on the same idle: 100 %
        self.assertGreater(g["cover014"], 99.0)

    def test_the_ecus_own_misfires(self):
        g = self.got
        # nine counted through the idle of nine and a half minutes, four
        # of them on 3 (ecuframe.py --minutes)
        self.assertTrue(0.7 < g["misf_ecu"] < 1.1)
        self.assertTrue(40.0 < g["misf_ecu_3"] < 50.0)
        self.assertIn("misf_ecu", cc.KEYS)

    def test_vcds_first_where_the_series_is_vcdss(self):
        row = cc.with_frame({"cover014": 100.0, "lambda": None,
                             "a032_idle_after": 0.0},
                            {"cover014": 99.8, "lambda": -0.1,
                             "a032_idle_after": -3.9, "misf_ecu": 0.9})
        # the lambda the frame's where the series was VCDS's: named in src
        self.assertEqual(row, {"cover014": 100.0, "lambda": -0.1,
                               "a032_idle_after": -3.9, "misf_ecu": 0.9,
                               "src": "lambda"})


class SecondFrameTest(unittest.TestCase):
    """0x6B1 against VCDS over the same seconds: `94` (`-tel3`, 003 through
    the drive, 055 004 056 at the standing) and `96` (`-tel4`, 003 through
    five minutes of a cold idle; its log set by its own values, 41.49 s --
    test/fixtures/README.md -- for no driving log is beside it)."""

    @classmethod
    def setUpClass(cls):
        def read(name):
            path = os.path.join(FIXTURES, name)
            frames = idledips.canlog.parse_file(path)
            wcap = cc.weakcontext.Capture(path, frames)
            _, bursts, second = cc.ecuframe.read_both(path, frames)
            return path, wcap, bursts, second
        path, wcap, bursts, second = read("94_wot4tel3_z1.txt")
        cls.held94 = cc.held_to_vcds(wcap, cc.logs_of("94"), second, bursts,
                                     tel4=False)
        cls.part94 = cc.second_part(wcap, second, bursts, tel4=False)
        path, wcap, bursts, second = read("96_wot4tel4_z1.txt")
        log = [p for p in cc.logs_of("96") if p.endswith("-003.csv")]
        standing = lambda t: any(r.T[0] <= t <= r.T[-1] for r in wcap.all_runs)
        with mock.patch.object(cc.cylscan, "WARM_OIL_C", -100.0):
            cls.held96 = cc.held_to_vcds(wcap, log, second, bursts, True,
                                         {log[0]: 41.49}, standing)
            cls.part96 = cc.second_part(wcap, second, bursts, True, standing)

    def _within(self, held, key, n, limit):
        got, vcds, frame = held[key]
        self.assertGreaterEqual(got, n, key)
        self.assertLess(abs(frame - vcds), limit, (key, vcds, frame))

    def test_94_the_standing_and_the_drive(self):
        h = self.held94
        self._within(h, "idle_reg", 250, 0.01)      # +0.002 g/s
        self._within(h, "learnt_air", 250, 0.01)    # +0.004
        self._within(h, "supply", 250, 0.01)        # +0.001 V
        self._within(h, "air", 50, 0.03)            # -0.012 g/s
        self._within(h, "throttle", 50, 0.03)       # +0.008 deg
        got, vcds, frame = h["wot_mg"]              # 517.8 against 515.6 mg
        self.assertGreater(got, 100)
        self.assertLess(abs(frame / vcds - 1.0), 0.01)

    def test_tel3_gives_no_spark(self):
        # `-tel3`'s b6 at a standing idle is another cell: 1.4 deg over
        for got in (self.held94, self.part94):
            self.assertNotIn("advance", got)
            self.assertNotIn("spark_gain", got)
        self.assertIn("94", cc.TEL3)
        self.assertNotIn("96", cc.TEL3)

    def test_96_the_spark_on_tel4(self):
        h = self.held96
        self._within(h, "advance", 900, 0.25)       # +0.12 deg
        self._within(h, "air", 900, 0.03)
        self._within(h, "throttle", 900, 0.03)
        # the spark's gain at a cold idle, VCDS's -0.195 deg/rpm
        got, vcds, frame = h["spark_gain"]
        self.assertGreater(got, 900)
        self.assertLess(vcds, -0.1)
        self.assertLess(abs(frame - vcds), 0.01)
        self.assertLess(abs(self.part96["spark_gain"] - vcds), 0.02)

    def test_the_frames_where_vcds_was_named(self):
        row = cc.with_frame({"air": None, "advance": 10.0},
                            {"air": 2.8, "advance": 12.0}, cc.SECOND_FILLS)
        self.assertEqual(row, {"air": 2.8, "advance": 10.0, "src": "air"})
        row = cc.with_frame(row, {"lambda": 0.1, "misf_ecu": 1.0})
        self.assertEqual(row["src"], "air lambda")
        self.assertEqual(row["misf_ecu"], 1.0)

    def test_check_says_the_source_changed(self):
        rows = [{"cap": "90", "air": "2.80", "src": ""},
                {"cap": "91", "air": "", "src": ""},
                {"cap": "97", "air": "2.90", "src": "air"},
                {"cap": "98", "air": "2.85", "src": "air"}]
        say = lambda cap: cc.source_changed(
            "air", cc.sources(rows[cap]),
            [r for r in rows if int(r["cap"]) < int(rows[cap]["cap"])], rows[cap])
        self.assertEqual(say(2), "src_new")
        self.assertIsNone(say(3))
        self.assertIsNone(say(0))
        for lang in cc.WORDS:
            self.assertIn("src_new", cc.WORDS[lang])
            self.assertIn("src_old", cc.WORDS[lang])


class NoVcdsLogTest(unittest.TestCase):
    """A capture with no VCDS log (`cyl2860`'s drive): `94` read as if its
    session had logged nothing."""

    @classmethod
    def setUpClass(cls):
        cls.row = cc.measure(os.path.join(FIXTURES, "94_wot4tel3_z1.txt"),
                             logs=[], date="2026-12-19")

    def test_runs_through_dated_by_date(self):
        r = self.row
        self.assertEqual(r["date"], "2026-12-19")
        for k in ("air", "throttle", "idle_reg", "learnt_air", "supply",
                  "wot_mg", "lambda", "cover014", "misf_ecu"):
            self.assertIsNotNone(r.get(k), k)
        src = r["src"].split()
        for k in ("air", "throttle", "idle_reg", "learnt_air", "supply",
                  "wot_mg", "lambda", "cover014"):
            self.assertIn(k, src)
        self.assertNotIn("misf_ecu", src)           # the frame's own, always

    def test_misf014_never_from_the_frame(self):
        self.assertIsNone(self.row.get("misf014"))
        self.assertIsNone(self.row.get("advance"))  # `-tel3`

    def test_add_wants_a_date(self):
        with mock.patch.object(cc, "measure", return_value={"cap": "94", "date": None}), \
                mock.patch.object(cc, "save") as save:
            with self.assertRaises(SystemExit):
                cc.main(["add", "94"])
            save.assert_not_called()


class MeterStateTest(unittest.TestCase):

    @staticmethod
    def _second(rpm, b7, gear=3):
        # km/h per 1,000 rpm in the middle of the gear's band
        edges = (0.0,) + cc.drivescan.GEAR_EDGES + (40.0,)
        kph = (edges[gear - 1] + edges[gear]) / 2.0
        return (1, rpm, kph, 0.0, 0.0, b7)

    def test_brought_to_one_speed(self):
        at = self._second(cc.WOT_B7_AT, 170.0)
        above = self._second(cc.WOT_B7_AT + 500.0, 170.0 + cc.WOT_B7_SLOPE / 2)
        self.assertAlmostEqual(cc.wot_b7([at] * 3 + [above] * 3), 170.0)

    def test_only_3rd_and_4th_in_the_band(self):
        good = [self._second(4000.0, 190.0, gear) for gear in (3, 4)] * 3
        bad = [self._second(4000.0, 150.0, 2), self._second(4000.0, 150.0, 5),
               self._second(3000.0, 150.0), self._second(5500.0, 150.0)] * 3
        self.assertGreater(cc.wot_b7(good + bad), 185.0)

    def test_too_few_seconds(self):
        rows = [self._second(4500.0, 190.0)] * (cc.WOT_B7_MIN_S - 1)
        self.assertIsNone(cc.wot_b7(rows))
        self.assertIsNone(cc.wot_b7([]))

    def test_states(self):
        self.assertEqual(cc.maf_state(160.0), "low")
        self.assertEqual(cc.maf_state("172.4"), "low")
        self.assertEqual(cc.maf_state(177.0), "between")
        self.assertEqual(cc.maf_state(183.0), "high")
        self.assertIsNone(cc.maf_state(None))
        self.assertIsNone(cc.maf_state(""))

    def test_pull_by_pull(self):
        def pull(n, b7, seconds=3):
            return [(n,) + self._second(4500.0, b7)[1:]] * seconds
        rows = (pull(1, 155.0) + pull(2, 158.0) + pull(3, 177.0)
                + pull(4, 184.0) + pull(5, 186.0, cc.WOT_B7_PULL_S - 1))
        # pull 5 too short to be read; the long low ones outvote the rest
        self.assertEqual(cc.wot_pulls(rows), "LLbH")
        self.assertTrue(cc.maf_switched("LLbH"))
        self.assertFalse(cc.maf_switched("LLbb"))
        self.assertFalse(cc.maf_switched(""))
        self.assertEqual(cc.wot_pulls([]), "")

    def test_check_says_a_switch(self):
        rows = _rows([60, 62, 58, 61])
        rows[-1]["wot_b7"] = "157.0"
        rows[-1]["wot_pulls"] = "LLLLLLLLLHHHHHHH"
        for lang, word in (("en", "BOTH STATES"), ("cs", "OBA STAVY")):
            out = io.StringIO()
            cc.check(rows, "22", lang=lang, out=out)
            self.assertIn(word, out.getvalue())
        rows[-1]["wot_pulls"] = "LLL"
        out = io.StringIO()
        cc.check(rows, "22", out=out)
        self.assertIn("pull by pull: LLL", out.getvalue())
        self.assertNotIn("BOTH STATES", out.getvalue())

    def test_check_says_it(self):
        rows = _rows([60, 62, 58, 61])
        rows[-1]["wot_b7"] = "158.0"
        for lang, word in (("en", "LOW"), ("cs", "NÍZKÝ")):
            out = io.StringIO()
            cc.check(rows, "22", lang=lang, out=out)
            self.assertIn(word, out.getvalue())
        out = io.StringIO()
        cc.check(rows, "21", out=out)
        self.assertIn("not known", out.getvalue())


class FigureTest(unittest.TestCase):

    def test_render(self):
        rows = _rows([60, 55, 65, 50, 70, 40])
        rows[2]["event_en"], rows[2]["event_cs"] = "the plugs", "svíčky"
        for lang in ("en", "cs"):
            svg = cc.render(rows, lang)
            self.assertTrue(svg.startswith("<svg"))
            self.assertNotIn("<script", svg)
            self.assertIn(cc.SPEC["grade"][1 if lang == "en" else 2], svg)
        self.assertIn("svíčky", cc.render(rows, "cs"))


if __name__ == "__main__":
    unittest.main()
