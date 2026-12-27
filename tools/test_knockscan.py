"""knockscan.py: 020's retard counted as rises, not as samples.

Synthetic logs hold what the count must tell apart -- one knock and its
decay, a tip-in, a rise at the lift, a log without 003 -- and the three
logs of `gate` (17/12/2026) pin the figures the documents quote.
"""
import contextlib
import io
import os
import tempfile
import unittest

import knockscan

HERE = os.path.dirname(os.path.abspath(__file__))
VCDS = os.path.join(HERE, "..", "test", "fixtures", "vcds")

HEAD = ("Ctvrtek,17,Prosinec,2026,11:30:09:64014-VCID:0,VCDS verze\r\n"
        "06A 906 018 EJ,,2.0l R4/2V  MOTR HS V04,\r\n"
        "\r\n")


def _log(rows, second="003"):
    """A VCDS log of 020 beside 003 (rpm, air, throttle, advance) or 014
    (rpm, load, count, recognition). rows: (t, rpm, throttle or load,
    [retard 1..4]) and, for 003, the air in g/s if not 100."""
    out = [HEAD, f",Skupina A:,'{second},,,,Skupina B:,'020\r\n",
           ",,a,b,c,d,,e,f,g,h\r\n", ",CAS,,,,,CAS,,,,\r\n",
           "Znaceni,ZNACKA, /min,,,,ZNACKA,*,*,*,*\r\n"]
    for t, rpm, x, r, *air in rows:
        if second == "003":
            a = f"{rpm},{air[0] if air else 100.0},{x},25.5"
        else:
            a = f"{rpm},{x},0,aktivovano"
        out.append(f",{t:.2f},{a},{t + 0.2:.2f},"
                   + ",".join(f"{v:.1f}" for v in r) + "\r\n")
    return "".join(out)


class Synthetic(unittest.TestCase):
    def _scan(self, text):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "log.csv")
            with open(p, "w", encoding="cp1250", newline="") as fh:
                fh.write(text)
            samples, how, interval = knockscan.read(p)
        rows, events = knockscan.scan(samples, interval)
        return samples, how, interval, rows, events

    def test_one_knock_and_its_decay_is_one_rise(self):
        # A pull from 5,000 rpm: field 2 steps 3.0 at 6,000 rpm and comes
        # back 0.75 every other sample -- six samples show a retard.
        r2 = [0, 0, 0, 0, 0, 3.0, 3.0, 2.2, 2.2, 1.5, 1.5]
        rows = [(0.6 * i, 5000 + 200 * i, 89.5, [0, r2[i], 0, 0])
                for i in range(11)]
        samples, how, interval, out, events = self._scan(_log(rows))
        self.assertEqual(len(samples), 11)
        self.assertIn("003", how)
        self.assertAlmostEqual(interval, 0.6, places=2)
        self.assertEqual(sum(sum(b["rises"]) for b in out), 1)
        top = out[knockscan.band_of(6100)]
        self.assertEqual(top["rises"], [0, 1, 0, 0])
        self.assertEqual(top["tipin"], [0, 0, 0, 0])
        self.assertAlmostEqual(top["added"][1], 3.0)
        self.assertEqual(top["largest"][1], 3.0)
        self.assertEqual(len(top["pulls"]), 1)
        (t, rpm, fld, d, after, adv, kind, band), = events
        self.assertEqual((fld, kind), (2, "steady"))
        self.assertAlmostEqual(adv, 25.5)

    def test_the_first_sample_of_a_pull_is_a_tip_in(self):
        rows = [(0.0, 5000, 20.0, [0, 0, 0, 0]),
                (0.6, 5040, 89.5, [0, 0, 0, 6.0]),     # the throttle opens
                (1.2, 5100, 89.5, [0, 0, 0, 4.5]),
                (1.8, 5160, 89.5, [0, 0, 0, 3.0])]
        *_, out, events = self._scan(_log(rows))
        row = out[knockscan.band_of(5040)]
        self.assertEqual(row["rises"], [0, 0, 0, 1])
        self.assertEqual(row["tipin"], [0, 0, 0, 1])
        self.assertEqual(events[0][6], "tip-in")

    def test_a_rise_at_the_lift_is_listed_and_not_counted(self):
        rows = [(0.0, 6000, 89.5, [0, 0, 0, 0]),
                (0.6, 6040, 89.5, [0, 0, 0, 0]),
                (1.2, 5900, 5.0, [0, 3.0, 0, 0]),      # the throttle shut
                (1.8, 5000, 5.0, [0, 2.2, 0, 0])]
        *_, out, events = self._scan(_log(rows))
        row = out[knockscan.band_of(6040)]
        self.assertEqual(row["rises"], [0, 0, 0, 0])
        self.assertEqual(row["lift"], [0, 1, 0, 0])
        self.assertEqual([e[6] for e in events], ["lift"])

    def test_an_upshift_starts_a_new_pull(self):
        rows = [(0.0, 6000, 89.5, [0, 0, 0, 0]),
                (0.6, 6200, 89.5, [0, 0, 0, 0]),
                (1.2, 5200, 10.0, [0, 0, 0, 0]),
                (1.8, 5000, 89.5, [0, 0, 0, 0]),
                (2.4, 5100, 89.5, [0, 0, 0, 0])]
        *_, out, _ = self._scan(_log(rows))
        self.assertEqual(len(out[knockscan.band_of(6000)]["pulls"]), 1)
        self.assertEqual(len(out[knockscan.band_of(5000)]["pulls"]), 1)
        self.assertNotEqual(out[knockscan.band_of(6000)]["pulls"],
                            out[knockscan.band_of(5000)]["pulls"])

    def test_without_003_the_load_field_says_full_throttle(self):
        rows = [(0.0, 5400, 99.5, [0, 0, 0, 0]),
                (0.6, 5450, 99.5, [0, 0, 0, 3.0]),
                (1.2, 5500, 99.5, [0, 0, 0, 3.0]),
                (1.8, 5550, 40.0, [0, 0, 0, 2.2]),
                (2.4, 5600, 40.0, [0, 0, 0, 2.2])]
        _, how, _, out, _ = self._scan(_log(rows, second="014"))
        self.assertIn("no 003", how)
        row = out[knockscan.band_of(5500)]
        self.assertEqual(row["rises"], [0, 0, 0, 1])
        self.assertIn(row["n"], (2, 3))

    def test_the_fields_cylinders_are_the_firing_order_from_1(self):
        self.assertEqual(knockscan.FIELD_CYLINDER, (1, 3, 4, 2))


class Gate(unittest.TestCase):
    """`86`, 17/12/2026: the corner's first 020 (refuted.md D21, *By events*)."""

    LOGS = ("vcds-gate-014-003-020.csv", "vcds-gate-way-014-003-020.csv",
            "vcds-gate-work-014-003-020.csv")

    @classmethod
    def setUpClass(cls):
        cls.parts, cls.events = [], []
        for name in cls.LOGS:
            samples, _, interval = knockscan.read(os.path.join(VCDS, name))
            rows, events = knockscan.scan(samples, interval)
            cls.parts.append(rows)
            cls.events.append(events)
        cls.pooled = knockscan.pool(cls.parts)

    def test_rises_by_band(self):
        self.assertEqual([r["rises"] for r in self.pooled],
                         [[0, 0, 0, 0], [1, 3, 1, 4], [0, 0, 0, 2],
                          [1, 9, 1, 1]])
        self.assertEqual([len(r["pulls"]) for r in self.pooled],
                         [13, 15, 14, 6])
        self.assertEqual([round(r["s"]) for r in self.pooled],
                         [41, 53, 64, 25])

    def test_field_2_rises_in_five_of_the_six_pulls_to_the_top(self):
        self.assertEqual([len(x) for x in self.pooled[3]["with_rise"]],
                         [1, 5, 1, 1])

    def test_the_first_rise_of_field_2_at_the_top_is_from_5950_rpm(self):
        first = min(e[1] for ev in self.events for e in ev
                    if e[2] == 2 and e[7] == 3)
        self.assertTrue(5950 <= first <= 6050, first)

    def test_the_6_0_at_5040_rpm_is_a_tip_in(self):
        hits = [e for e in self.events[0]
                if e[2] == 2 and abs(e[3] - 6.0) < 0.05]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0][6], "tip-in")
        self.assertTrue(4900 <= hits[0][1] <= 5200, hits[0][1])

    def test_the_report_says_fields_and_the_codes_cylinders(self):
        out = io.StringIO()
        knockscan.report("x", "y", self.pooled, [], out=out)
        self.assertIn("by cylinder 1 2 3 4 -- 020's fields 1 4 2 3",
                      out.getvalue())


def _air(rpm, a6):
    """003's air, g/s, that puts the engine at load a6."""
    return round(a6 * rpm / (knockscan.AIR_A6 * 1000.0), 2)


class Cells(unittest.TestCase):
    """--cells: the whole map, a knock told from a retard put back."""

    def _cells(self, rows):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "log.csv")
            with open(p, "w", encoding="cp1250", newline="") as fh:
                fh.write(_log(rows))
            return knockscan.cells(knockscan.read_load(p))

    def _rows(self, retard4, a6, rpm=3000):
        # 0.9 s apart, as a log of three groups is.
        return [(0.9 * i, rpm, 30.0, [0, 0, 0, r], _air(rpm, a))
                for i, (r, a) in enumerate(zip(retard4, a6))]

    def test_a_knock_is_held_by_the_next_sample(self):
        # 4.5 degCA at 3,000 rpm and load 80, given back a step later on.
        seconds, rises, events = self._cells(self._rows(
            [0, 0, 0, 4.5, 4.5, 3.7, 3.7], [80] * 7))
        cell = (3, 2)                       # 2,600-3,200 rpm, A6 70-90
        self.assertEqual(rises["knock"], {cell: [0, 0, 0, 1]})
        self.assertEqual(rises["put back"], {})
        self.assertEqual(rises["re-entry"], {})
        self.assertAlmostEqual(seconds[cell], 5.4, places=1)
        self.assertEqual([e[3] for e in events], [4])

    def test_a_value_gone_by_the_next_sample_was_put_back(self):
        # 8.2 for one sample with the load steady: the region's stored
        # retard, not a knock.
        _, rises, _ = self._cells(self._rows(
            [0, 0, 0, 8.2, 0, 0, 0], [80] * 7))
        self.assertEqual(rises["knock"], {})
        self.assertEqual(rises["put back"], {(3, 2): [0, 0, 0, 1]})

    def test_a_rise_as_the_throttle_opens_is_a_re_entry(self):
        # Under the gate 020 shows 0; the first loaded sample shows what
        # the cylinder still held.
        _, rises, _ = self._cells(self._rows(
            [0, 0, 0, 3.0, 3.0, 2.2, 2.2], [20, 20, 20, 80, 80, 80, 80]))
        self.assertEqual(rises["knock"], {})
        self.assertEqual(rises["re-entry"], {(3, 2): [0, 0, 0, 1]})

    def test_a_knock_just_before_the_lift_is_a_knock(self):
        # The retard reads 0 once the load is gone: that is the lift, not
        # a value put back.
        _, rises, _ = self._cells(self._rows(
            [0, 0, 0, 3.0, 0, 0], [80, 80, 80, 80, 20, 20]))
        self.assertEqual(rises["knock"], {(3, 2): [0, 0, 0, 1]})
        self.assertEqual(rises["put back"], {})

    def test_the_seconds_follow_the_load(self):
        seconds, _, _ = self._cells(self._rows(
            [0] * 6, [20, 20, 20, 120, 120, 120], rpm=5000))
        self.assertAlmostEqual(seconds[(7, 0)], 1.8, places=1)
        self.assertAlmostEqual(seconds[(7, 4)], 2.7, places=1)

    def test_a_log_without_003_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "log.csv")
            with open(p, "w", encoding="cp1250", newline="") as fh:
                fh.write(_log([(0.0, 5000, 99.5, [0, 0, 0, 0])], second="014"))
            with self.assertRaises(SystemExit):
                knockscan.read_load(p)


class GateCells(unittest.TestCase):
    """`gate`'s three logs by cell: what refuted.md D21 and plan.md quote."""

    @classmethod
    def setUpClass(cls):
        cls.parts = [knockscan.cells(knockscan.read_load(
            os.path.join(VCDS, f"vcds-{n}-014-003-020.csv")))
            for n in ("gate-way", "gate-work", "gate")]
        cls.seconds, cls.rises = knockscan.pool_cells(cls.parts)

    def _total(self, kind):
        return [sum(n[c] for n in self.rises[kind].values()) for c in range(4)]

    def test_the_rises_by_kind(self):
        self.assertEqual(self._total("knock"), [2, 10, 1, 7])
        self.assertEqual(self._total("put back"), [0, 0, 0, 1])
        self.assertEqual(self._total("re-entry"), [0, 2, 2, 3])

    def test_the_knocks_stand_at_full_throttle_from_4800_rpm(self):
        k = self.rises["knock"]
        self.assertEqual(k[(7, 5)], [1, 1, 0, 3])     # 4,800-5,300, A6 130+
        self.assertEqual(k[(9, 4)], [1, 9, 1, 1])     # 5,900+, A6 110-130
        self.assertEqual(sorted(c for c in k if c[0] == 8),   # 5,300-5,900
                         [(8, 4), (8, 5)])
        low = {c: n for c, n in k.items() if c[0] <= 6}
        self.assertEqual(low, {(1, 1): [0, 0, 0, 1]})  # 1,880 rpm, A6 57

    def test_under_4800_rpm_the_control_listened_for_13_minutes(self):
        s = sum(v for (i, j), v in self.seconds.items() if i <= 6 and j >= 1)
        self.assertAlmostEqual(s / 60, 13.1, delta=0.2)
        # full throttle on the row at 5,000 rpm's stretch, and at the top
        self.assertAlmostEqual(self.seconds[(7, 5)], 50, delta=2)
        self.assertAlmostEqual(self.seconds[(9, 4)], 27, delta=2)
        self.assertAlmostEqual(sum(self.seconds.values()) / 60, 110.0, delta=0.5)

    def test_the_report_names_the_kinds(self):
        out = io.StringIO()
        knockscan.report_cells("gate", self.seconds, self.rises, out=out)
        text = out.getvalue()
        self.assertIn("5,900 and over", text)
        self.assertIn("1/1/9/1", text)
        for kind in knockscan.KINDS:
            self.assertIn(kind, text)


if __name__ == "__main__":
    unittest.main()


class FromTheFrames(unittest.TestCase):
    """A capture in a log's place: 0x6B0's retards, 0x6B1's plate, the
    ECU's own A6 (plan.md, *The tools off VCDS's logs*)."""

    @staticmethod
    def write(path, cells, n=1500, rpm=5000.0, clock=None):
        """`clock`: the recorder's line with the laptop's time, which says
        `...-tel4` on from 20/12/2026 (`ecuframe.telemetry`): the image is
        known by what the recording is, never by its name (A012.3)."""
        import ecuframe
        m59tel = ecuframe.m59tel
        with open(path, "w") as fh:
            if clock:
                fh.write(f"# host clock at the first frame: {clock}\n")
            for k in range(n):
                ms = 1000 + 10 * k
                q = int(rpm * 4)
                c = cells(k)
                for cid, data in ((0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0))),
                                  (m59tel.CAN_ID, m59tel.encode(k & 15, c)),
                                  (m59tel.CAN_ID2, m59tel.encode2(k & 15, c))):
                    fh.write(f"t{cid:03X}8{bytes(data).hex().upper()}{ms % 60000:04X}\n")

    @staticmethod
    def pull(k):
        """Full throttle at 140 A6; cylinder 2 knocks at burst 600 and gives
        the step back 0.75 degCA every 2.1 s."""
        r2 = 0 if k < 600 else max(0, 4 - (k - 600) // 210)
        return {"plate": 205, "load": 140, "spark": 80, "intake": 2 * (32 + 10),
                "retard2": r2}

    def test_a_knock_on_cylinder_2_is_020s_field_4(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "pull_z1.txt")
            self.write(path, self.pull, clock="2026-12-21T08:00:00.000+01:00")
            samples, how, interval = knockscan.read(path)
            cells = knockscan.cells(knockscan.read_load(path))
        self.assertIn("0x6B1's plate", how)
        self.assertEqual(interval, knockscan.CAPTURE_STEP_S)
        self.assertTrue(all(s[2] for s in samples))           # full throttle
        self.assertAlmostEqual(samples[0][3], 12.0)           # 003.4
        rows, events = knockscan.scan(samples, interval)
        self.assertEqual([(e[2], e[3]) for e in events][:1], [(4, 3.0)])
        _, rises, ev = cells
        self.assertEqual([(e[3], e[7]) for e in ev], [(4, "knock")])
        self.assertEqual(ev[0][2], 140)                       # the ECU's own A6

    def test_an_unknown_image_gives_no_spark(self):
        # no clock line, not registered: `...-tel3`'s b6 cannot be ruled
        # out, so 003.4 is left out -- whatever the file is called
        for name in ("94_pull_z1.txt", "96_pull_z1.txt"):
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, name)
                self.write(path, self.pull, n=300)
                with contextlib.redirect_stderr(io.StringIO()):
                    samples, _, _ = knockscan.read(path)
            self.assertTrue(all(s[3] is None for s in samples), name)
