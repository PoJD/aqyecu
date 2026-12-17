"""knockscan.py: 020's retard counted as rises, not as samples.

Synthetic logs hold what the count must tell apart -- one knock and its
decay, a tip-in, a rise at the lift, a log without 003 -- and the three
logs of `gate` (17/12/2026) pin the figures the documents quote.
"""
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
    [retard 1..4])."""
    out = [HEAD, f",Skupina A:,'{second},,,,Skupina B:,'020\r\n",
           ",,a,b,c,d,,e,f,g,h\r\n", ",CAS,,,,,CAS,,,,\r\n",
           "Znaceni,ZNACKA, /min,,,,ZNACKA,*,*,*,*\r\n"]
    for t, rpm, x, r in rows:
        if second == "003":
            a = f"{rpm},100.0,{x},25.5"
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
    """`86`, 17/12/2026: the corner's first 020 (open.md S4, *By events*)."""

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
        self.assertIn("by 020's field 1 2 3 4 -- cylinders 1 3 4 2",
                      out.getvalue())


if __name__ == "__main__":
    unittest.main()
