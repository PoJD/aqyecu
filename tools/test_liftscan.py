#!/usr/bin/env python3
"""liftscan.py: a release is found, its kick read under the gear's speed, a clutch told from a gear held."""
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import liftscan  # noqa: E402
import revmatch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def drive(dip=40.0, back=30.0, gear=4, kmh=60.0, cross=0.3, clutch=None, throttle=60):
    """Two seconds on the pedal, then the flag: the engine `dip` rpm under the gear at 0.5 s and `back` over it
    at 0.7, the net torque through nought `cross` behind the flag -- or the clutch open from `clutch` on."""
    rows, loss = [], []
    for k in range(600):
        t, x = k * 0.01, (k - 200) * 0.01
        off = 0.0
        if 0.3 <= x < 0.5:
            off = -dip * (x - 0.3) / 0.2
        elif 0.5 <= x < 0.7:
            off = -dip + (dip + back) * (x - 0.5) / 0.2
        elif 0.7 <= x < 0.9:
            off = back * (0.9 - x) / 0.2
        if clutch is not None and x >= clutch:
            off -= 900.0 * (x - clutch)
        net = 30 if x < 0 else 30 * (1 - x / cross) if x < 2 * cross else -30
        rows.append((t, kmh * revmatch.RATIOS[gear] + off, throttle if x < 0 else 35,
                     0 if x >= 1.4 else 60 + net, 0, 0, 0, kmh))
        loss.append(60)
    standing = [(-3.0 + k * 0.01, 800.0, 35, 20, 0, 0, 0, 0.0) for k in range(300)]
    return standing + rows, [20] * 300 + loss


class TheReleases(unittest.TestCase):
    def one(self, **kw):
        got = liftscan.releases(*drive(**kw))
        self.assertEqual(len(got), 1)
        return got[0]

    def test_in_gear_the_kick_the_crossing_and_the_cut(self):
        r = self.one()
        self.assertEqual((r["kind"], r["gear"]), ("gear", 4))
        self.assertAlmostEqual(r["kick"], 70, delta=6)           # the fall and the swing back, 50 ms smoothed
        self.assertAlmostEqual(r["crossing"], 0.3, delta=0.03)
        self.assertAlmostEqual(r["cut"], 1.4, delta=0.02)
        self.assertGreater(r["push"], 5)
        self.assertLess(self.one(cross=0.6)["push"], 0.6 * r["push"])        # the air let go at half the pace

    def test_into_the_clutch(self):
        r = self.one(clutch=0.45)
        self.assertEqual(r["kind"], "clutch")
        self.assertAlmostEqual(r["open"], 0.5, delta=0.1)
        self.assertGreater(r["met"], 10)
        self.assertLess(r["hang"], -250)

    def test_what_is_no_release_that_is_read(self):
        rows, loss = drive()
        self.assertEqual(liftscan.releases(*drive(kmh=15.0)), [])
        gone = [k for k, r in enumerate(rows) if not 2.2 < r[0] < 2.5]          # frames missing in it
        self.assertEqual(liftscan.releases([rows[k] for k in gone], [loss[k] for k in gone]), [])
        r = liftscan.releases(rows, loss, brake=[(-3.0, False), (2.3, True), (2.6, False)])[0]
        self.assertEqual((r["brake"], r["kind"]), (True, None))

    def test_by_the_pace(self):
        rows, loss = drive()
        r = liftscan.releases(rows, loss, pace=[(-3.0, 0), (1.0, 2)])[0]
        self.assertEqual(r["pace"], 2)
        new = [dict(r, kick=k, rpm=2200.0) for k in (40, 42, 44)]
        old = [dict(r, kick=k, rpm=2200.0, pace=0) for k in (50, 52, 54)]
        q, e, n = liftscan.ratio(new, old)
        self.assertAlmostEqual(q, 42 / 52, places=2)
        self.assertEqual(n, 6)
        self.assertIsNone(liftscan.ratio(new[:2], old))
        out = io.StringIO()
        liftscan.report(new + old, [(0, 350.0), (2, 600.0)], out)
        self.assertIn("step 2 against the factory's pace: the kick x 0.81", out.getvalue())

    def test_a_capture_reads(self):
        path = os.path.join(HERE, "..", "test", "fixtures", "168_tel9r20tyres_z1.txt")
        got, ups = liftscan.scan(path)
        self.assertEqual((len(got), sum(r["kind"] == "gear" for r in got), sum(r["kind"] == "clutch" for r in got)),
                         COUNT)
        self.assertTrue(all(r["pace"] is None for r in got))          # release 20 has none


COUNT = (29, 11, 15)

if __name__ == "__main__":
    unittest.main()
