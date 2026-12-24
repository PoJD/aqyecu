"""minutetable.py: the minute table sent to the owner at the car.

Written at the car on 15/12/2026 with no test; the English labels lacked
four keys the table uses, so `--lang en` failed on its first line (found
by this test). Read here against `79`'s VCDS log and livewatch lines of
the shape `livewatch.py --once` prints.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import minutetable as mt  # noqa: E402

VCDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test",
                    "fixtures", "vcds", "vcds-fuel134-014-033-003.csv")
STANDING = ("12:13:00  oil 100 C, coolant 97 C, 790 rpm, 0 km/h | standing 12.5 "
            "min: IdleHealth 40 (last 60 s idle), EWMA 45, Misfires 3 (stop 30, "
            "MisfAvg 5.2) | cylinders 1:+5.0% 2:+0.5% 3:-12.5% 4:+7.0%, weakest 3, "
            "figure 12 4 s ago")
DRIVING = "11:40:00  oil 92 C, coolant 90 C, 2100 rpm, 48 km/h | -"
#: A stop's first seconds after an engine start: no figure of the idle yet.
NOT_SETTLED = STANDING.replace("standing 12.5", "standing 0.1").replace(
    "IdleHealth 40 (last 60 s idle), EWMA 45", "IdleHealth -- (last 0 s idle), EWMA --")


class Labels(unittest.TestCase):

    def test_both_languages_carry_the_same_keys(self):
        self.assertEqual(set(mt.LABELS["en"]), set(mt.LABELS["cs"]))


class TheFuelOfTheLastMinute(unittest.TestCase):
    """The window is a minute of the clock, however many of the ECU's
    0x480 the adapter caught."""

    @staticmethod
    def drive(steps):
        """Frames of (gap ms, ul, count) runs, the engine at 800 rpm."""
        t, c, out = 0, 1000, []
        for gap, ul, n in steps:
            for _ in range(n):
                t, c = t + gap, (c + ul) % 32768
                out.append(mt.canlog.Frame(t, 0x280, bytes([1, 0, 0x80, 0x0C, 0, 38, 0, 0])))
                out.append(mt.canlog.Frame(t, 0x480, bytes([0, 0, c & 255, c >> 8, 0, 0, 0, 0])))
        return out

    def test_a_minute_is_a_minute_at_any_catch(self):
        # 2 minutes at 1,000 ul/s, then one at 400 ul/s, caught often or seldom
        for gap in (10, 100):
            n = 60000 // gap
            line = mt.fuel_line(self.drive([(gap, gap, 2 * n), (gap, gap * 4 // 10, n)]),
                                {"fuel_v": "{lh}|{now}|{v}", "per100": ""}, "en")
            mean, now, _ = line.split("|")
            self.assertEqual(now, "1.44", gap)
            self.assertAlmostEqual(float(mean), 1.45, delta=0.02, msg=str(gap))

    def test_the_mean_is_over_time_not_over_frames(self):
        # half a minute caught every 10 ms at 1,000 ul/s, half every 100 at 400
        line = mt.fuel_line(self.drive([(10, 10, 3000), (100, 40, 300)]),
                            {"fuel_v": "{lh}|{now}|{v}", "per100": ""}, "en")
        self.assertAlmostEqual(float(line.split("|")[0]), 2.53, delta=0.03)


class TheVcdsLog(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.values, cls.s014 = mt.read_vcds(VCDS)

    def test_the_last_row_by_the_label_files_names(self):
        for key in ("load", "maf", "throttle", "spark", "lambda", "probe",
                    "t014", "d014"):
            self.assertIn(key, self.values)
        self.assertTrue(self.values["d014"].startswith("aktiv"))

    def test_the_air_mass_is_003s_not_006s_intake_air_temperature(self):
        """`alt1` (16/12/2026) logged 014 006 003, and the table's air mass
        row printed 006.3, 60 degC: "vzduchu" stands in both labels and
        006 comes first. The last row holds 006.3 60.0 and 003.2 4.79."""
        values, _ = mt.read_vcds(os.path.join(os.path.dirname(VCDS),
                                              "vcds-alt1-014-006-003.csv"))
        self.assertEqual(values["maf"], "4.79")
        self.assertEqual(values["load"], "39.8")

    def test_a_log_of_one_group_is_read(self):
        """With the ECU's own frame on the bus the session logs only what
        the frame lacks, 003 alone (the owner, 19/12/2026); the table took
        a row only from a log of three groups. `step6q-B` is 003 alone."""
        values, s014 = mt.read_vcds(os.path.join(os.path.dirname(VCDS),
                                                 "vcds-step6q-B-003.csv"))
        for key in ("maf", "throttle", "spark"):
            self.assertIn(key, values)
        self.assertNotIn("t014", values)
        self.assertIsNone(s014)

    def test_a_row_cut_by_vcds_block_write_is_not_the_last_row(self):
        """The spark came out empty on 19/12/2026: the log ended inside a
        row, after the throttle's comma."""
        with open(os.path.join(os.path.dirname(VCDS), "vcds-step6q-B-003.csv"),
                  "rb") as fh:
            lines = fh.read().splitlines(keepends=True)
        want = lines[9].decode("cp1250").split(",")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "log 3.CSV")
            for cut in (b",99.0,800,3.5,3.0,", b",99.0,800,3.5,3.0,1", b""):
                with open(path, "wb") as fh:
                    fh.write(b"".join(lines[:10]) + cut)
                values, _ = mt.read_vcds(path)
                self.assertEqual(values["spark"], want[5].strip())
                self.assertEqual(values["maf"], want[3].strip())

    def test_the_loads_state_bits_are_not_the_load(self):
        """055 and 056 end in "zatizeni Stav", 0000 (19/12/2026)."""
        with open(os.path.join(os.path.dirname(VCDS), "vcds-step6q-B-003.csv"),
                  "rb") as fh:
            lines = fh.read().splitlines(keepends=True)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "log 55.CSV")
            text = b"".join(lines)
            self.assertIn(b"uhel,", text)
            with open(path, "wb") as fh:
                fh.write(text.replace(b"uhel,", b"zatizeni Stav,"))
            self.assertNotIn("load", mt.read_vcds(path)[0])

    def test_014_is_found_wherever_it_stands_in_the_log(self):
        self.assertEqual(mt.groups_of(",Skupina A:,'003,,,,Skupina B:,'014"),
                         ["003", "014"])
        row = ["", "1.0", "800", "3.1", "3.0", "9.0", "1.3", "800", "23.0",
               "24", "aktivováno"]
        self.assertEqual(mt.total014(row, base=6), 24)

    def test_014s_first_non_zero_by_the_headers_clock(self):
        # the owner's commit: 014's total first non-zero at 11:31:17 (15)
        self.assertEqual(self.s014["first"], (15, "11:31:17"))

    def test_the_minute_summary_counts_rows_of_the_last_minute(self):
        s = self.s014
        self.assertGreater(s["n"], 40)
        self.assertLessEqual(s["a"], s["n"])
        self.assertLessEqual(s["z"], s["n"])


class TheEcusRows(unittest.TestCase):

    def test_the_load_in_vcds_per_cent_where_the_cap_is_known(self):
        """The owner, 19/12/2026, VCDS showing 20 % where the table said 29:
        the warm stop's A6 and the second frame's cap."""
        self.assertEqual(mt.ecu_load(29, 14894), "20 % (A6 29)")
        self.assertEqual(mt.ecu_load(160, 14894), "100 % (A6 160)")
        for cap in (None, 0):
            self.assertEqual(mt.ecu_load(29, cap), "A6 29")
        self.assertEqual(mt.ecu_load(None, 14894), "?")

    def test_the_retard_since_the_start_keeps_a_knock_the_minute_lost(self):
        """The owner, 19/12/2026: 0.0 in the row at the warm stop, after a
        drive that had knocked. `91` knocks on cylinder 2 first."""
        import ecuframe
        path = os.path.join(os.path.dirname(VCDS), "..", "91_wot3tel2b_z1.txt")
        frames = mt.canlog.parse_file(path)
        knocks = [c for _, c, _, kind in ecuframe.knocks(ecuframe.read(None, frames)[0])
                  if kind == "knock"]              # not a stored value put back
        rows = dict(mt.ecu_rows(frames, mt.LABELS["en"], "en"))
        last = rows[mt.LABELS["en"]["e_ret"]]
        drive = rows[mt.LABELS["en"]["e_drive"]]
        self.assertEqual(last, "0.0 (0) / 0.0 (0) / 0.0 (0) / 0.0 (0) °KW")
        self.assertEqual([int(x.split("(")[1].split(")")[0]) for x in drive.split(" / ")],
                         [knocks.count(c) for c in (1, 2, 3, 4)])
        self.assertIn("4.5", drive.split(" / ")[1])

    def test_the_air_plate_and_spark_from_the_second_frame(self):
        """plan.md, *The tools off VCDS's logs*: 003 off 0x6B1, no VCDS
        log. `96`'s idle (`-tel4`): VCDS 003 over it 3.04 g/s, 2.9 deg,
        10.1 deg; none on `91`, which has no second frame."""
        fixtures = os.path.join(os.path.dirname(VCDS), "..")
        for lang in ("en", "cs"):
            L = mt.LABELS[lang]
            frames = mt.canlog.parse_file(os.path.join(fixtures, "96_wot4tel4_z1.txt"))
            row = dict(mt.ecu_rows(frames, L, lang))[L["e_air"]]
            air, plate, spark = (float(x.split()[0].rstrip("°").replace(",", "."))
                                 for x in row.split(" / "))
            self.assertTrue(2.5 < air < 3.5, row)
            self.assertTrue(2.0 < plate < 4.0, row)
            self.assertTrue(6.0 < spark < 14.0, row)
        frames = mt.canlog.parse_file(os.path.join(fixtures, "91_wot3tel2b_z1.txt"))
        self.assertNotIn(mt.LABELS["en"]["e_air"], dict(mt.ecu_rows(frames, mt.LABELS["en"], "en")))

    def test_the_intake_air_and_its_goal_between_two_sets(self):
        """plan.md Part 1, *Next* (the owner, 20/12/2026, on the audit's
        A014.3): between two sets of `...-tel5` the drive brings the
        intake back to the start of the stop before. `97`: its stop began
        at 10.5 degC and ended at 49.5; 20 minutes in, driving, 10.5."""
        frames = mt.canlog.parse_file(os.path.join(os.path.dirname(VCDS), "..",
                                                   "97_cyl2860_z1.txt"))
        L = mt.LABELS["cs"]
        row = dict(mt.ecu_rows(frames, L, "cs", stood_s=1785.0, goal=10.5))[L["e_intake"]]
        self.assertEqual(row, "49,5 °C (na začátku stání 10,5 °C; "
                              "cíl 10,5 °C (+3,0): ještě 36,0 °C)")
        t0 = frames[0].ts_ms
        early = [f for f in frames if f.ts_ms - t0 < 20 * 60_000]
        L = mt.LABELS["en"]
        row = dict(mt.ecu_rows(early, L, "en", goal=10.5))[L["e_intake"]]
        self.assertEqual(row, "10.5 °C (goal 10.5 °C (+3.0): reached)")
        self.assertEqual(dict(mt.ecu_rows(early, L, "en"))[L["e_intake"]], "10.5 °C")
        # no second frame, no row
        frames = mt.canlog.parse_file(os.path.join(os.path.dirname(VCDS), "..",
                                                   "91_wot3tel2b_z1.txt"))
        self.assertNotIn(L["e_intake"], dict(mt.ecu_rows(frames, L, "en", goal=10.5)))

    def test_the_roughness_says_whether_band_1_is_learnt(self):
        """The owner, at the car, 19/12/2026. The ends of `91`: 204.1 was
        learnt 383 s into it; the frame has it on page 0."""
        path = os.path.join(os.path.dirname(VCDS), "..", "91_wot3tel2b_z1.txt")
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
            for at, learnt in ((0, False), (size // 2, True)):
                fh.seek(at)
                lines = fh.read(100_000).decode("ascii").split("\n")[1:-1]
                frames = [f for f in (mt.canlog.parse_line(x.strip()) for x in lines)
                          if f is not None]
                for lang in ("en", "cs"):
                    L = mt.LABELS[lang]
                    rows = dict(mt.ecu_rows(frames, L, lang))
                    self.assertTrue(rows[L["e_rough"]].endswith("(%s)" % L["band1"][learnt]),
                                    rows[L["e_rough"]])
                    # the engine stopped at `91`'s start
                    self.assertEqual(rows[L["e_load"]] != "A6 0", learnt)
                    share = float(rows[L["e_caught"]].split()[0])
                    self.assertTrue(0 < share <= 100, share)


class TheTable(unittest.TestCase):

    def setUp(self):
        self.values, self.s014 = mt.read_vcds(VCDS)

    def rows(self, lw, lang):
        t = mt.table(lw, "1.07 l/h", self.values, self.s014,
                     mt.LABELS[lang], lang, 25.0)
        return [r.split(" | ")[0].strip("| *") for r in t.splitlines()[2:]], t

    def test_standing_the_stop_comes_first_with_its_countdown(self):
        for lang in ("en", "cs"):
            names, t = self.rows(STANDING, lang)
            self.assertEqual(names[0], mt.LABELS[lang]["stop"].strip("*"))
            self.assertIn("12.5" if lang == "en" else "12,5", t.splitlines()[2])

    def test_a_stop_not_settled_yet_keeps_its_rows(self):
        for lang in ("en", "cs"):
            names, t = self.rows(NOT_SETTLED, lang)
            L = mt.LABELS[lang]
            self.assertEqual(names[:2], [L["stop"].strip("*"), L["ih"]])
            self.assertIn(L["ih_v"].format(v="--", e="--", s="0"), t)

    def test_driving_leaves_the_idle_rows_out(self):
        for lang in ("en", "cs"):
            names, t = self.rows(DRIVING, lang)
            L = mt.LABELS[lang]
            for key in ("stop", "ih"):
                self.assertNotIn(L[key].strip("*"), names)
            self.assertIn(L["driving"], t)

    def test_the_ecus_roughness_and_misfires_stand_with_the_idle(self):
        """The owner, 19/12/2026: no row of what the converter dropped with
        its 3.0, the misfires from the dips and the cylinders' shares; at a standstill the ECU's two rows in its place, the rest of
        the ECU's rows at the end, and while driving all of them there."""
        for lang in ("en", "cs"):
            L = mt.LABELS[lang]
            keys = ("e_rough", "e_misf", "e_ret", "e_lam")
            ecu = [(L[k], k) for k in keys]
            for lw in (STANDING, DRIVING):
                t = mt.table(lw, "-", None, None, L, lang, 25.0, ecu=ecu)
                names = [r.split(" | ")[0].strip("| *") for r in t.splitlines()[2:]]
                for gone in ("MisfAvg", "12.5 %", "12,5 %", "slot"):
                    self.assertNotIn(gone, t)
                for k in keys:
                    self.assertEqual(names.count(L[k]), 1)
                if lw is STANDING:
                    at = names.index(L["ih"])
                    self.assertEqual(names[at + 1:at + 3], [L["e_rough"], L["e_misf"]])
                    self.assertEqual(names[-2:], [L["e_ret"], L["e_lam"]])
                else:
                    self.assertEqual(names[-4:], [L[k] for k in keys])

    def test_czech_decimal_commas_and_true_minus_signs(self):
        t = mt.table(STANDING, "-", {"maf": "3.40", "spark": "-12.5"}, None,
                     mt.LABELS["cs"], "cs", 25.0)
        self.assertIn("−12,5°", t)
        self.assertIn("3,40 g/s", t)
        self.assertNotIn("-12", t)

    def test_no_vcds_row_yet_says_so(self):
        t = mt.table(STANDING, "-", None, None, mt.LABELS["en"], "en", 25.0)
        self.assertIn(mt.LABELS["en"]["norow"], t)

    def test_a_session_with_no_vcds_log_has_no_row_for_one(self):
        t = mt.table(STANDING, "-", None, None, mt.LABELS["en"], "en", 25.0,
                     logged=False)
        self.assertNotIn(mt.LABELS["en"]["norow"], t)
        self.assertNotIn(mt.LABELS["en"]["vcds"], t)
        t = mt.table(DRIVING, "-", {"maf": "4.79", "spark": "30.0"}, None,
                     mt.LABELS["en"], "en", 25.0)
        self.assertIn("4.79 g/s", t)
        self.assertNotIn(mt.LABELS["en"]["s014"], t)


if __name__ == "__main__":
    unittest.main()
