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


def drive(dip=40.0, back=30.0, gear=4, kmh=60.0, cross=0.3, clutch=None, throttle=60, ring=0.0):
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
        elif x >= 0.9:
            off = ring * (-1) ** int((x - 0.9) / 0.15)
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

    def test_a_hard_kick_still_ringing_is_in_gear(self):
        """`169`, 3,023 and 3,135 s: 4 % under the gear's speed and 1.6 % either side of it 1.3 s on,
        the clutch left alone -- called the clutch's until 2/1/2027, and only the hardest were."""
        r = self.one(dip=100.0, back=70.0, ring=38.0)            # of some 2,260 rpm
        self.assertEqual(r["kind"], "gear")
        self.assertGreater(r["kick"], 140)
        self.assertEqual(self.one(clutch=1.25)["kind"], "clutch")       # and one that opens late is the clutch's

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
        r = liftscan.releases(rows, loss, brake=[(k * 0.02, 115 <= k < 130) for k in range(-150, 300)])[0]
        self.assertEqual((r["brake"], r["kind"]), (True, None))

    def test_by_the_pace(self):
        rows, loss = drive()
        r = liftscan.releases(rows, loss, pace=[(-3.0, 0), (1.0, 2), (3.0, 2)])[0]
        self.assertEqual(r["pace"], 2)
        new = [dict(r, kick=k, rpm=2200.0) for k in (40, 42, 44)]
        old = [dict(r, kick=k, rpm=2200.0, pace=0) for k in (50, 52, 54)]
        q, e, n = liftscan.ratio(new, old)
        self.assertAlmostEqual(q, 42 / 52, places=2)
        self.assertEqual(n, 6)
        self.assertIsNone(liftscan.ratio(new[:2], old))
        out = io.StringIO()
        liftscan.report(new + old + [dict(x, gear=3) for x in new + old], [(0, 350.0), (2, 600.0)], out)
        self.assertIn("what the pace is judged on: the kick x 0.81", out.getvalue())

    def test_the_plans_releases_alone_judge_the_pace(self):
        """A037.2a: three releases in 5th, a gear the plan does not ask for, turned the answer over."""
        r = liftscan.releases(*drive())[0]
        made = lambda gear, rpm, kicks, pace: [dict(r, gear=gear, rpm=rpm, kick=k, pace=pace, held=3.0)  # noqa: E731
                                               for k in kicks]
        got = (made(5, 2400.0, (24, 25, 26), 2) + made(5, 2400.0, (99, 100, 101), 0)
               + [x for g in (3, 4) for x in made(g, 2200.0, (94, 95, 96), 2) + made(g, 2200.0, (99, 100, 101), 0)])
        out = io.StringIO()
        liftscan.report(got, [(0, 350.0), (2, 600.0)], out)
        judged, broad = [line for line in out.getvalue().splitlines() if "kick x" in line]
        self.assertIn("3 / 3 at 2, 3 / 3 at 0", judged)
        self.assertIn("the kick x 0.95", judged)
        self.assertNotIn("the kick x 0.95", broad)
        self.assertEqual(len(liftscan.planned(got)), 12)
        self.assertEqual(liftscan.planned([dict(got[-1], held=1.0)]), [])

    def test_a_bound_does_not_hang_on_where_in_the_capture_it_lies(self):
        """A037.2e: 6.53 to 8.03 was 1.4999999999999991 s, and the release the plan asks for was dropped."""
        rows, loss = drive()
        reads = lambda shift, hold, pace=(): liftscan.releases(  # noqa: E731
            [(round(r[0] + shift, 3), r[1], 60 if r[0] >= round(2.0 + hold, 3) else r[2], *r[3:]) for r in rows], loss,
            pace=pace)[0]
        r = reads(0.0, 1.5)
        self.assertEqual((r["kind"], r["held"]), ("gear", 1.5))
        for shift in (3.0, 3.05, 4.0, 4.53, 3.27, 17.77, 1003.1):
            at = round(2.0 + shift, 3)
            for hold, seen in ((1.5, True), (1.49, False)):
                x = dict(reads(shift, hold), kind="gear", gear=4, rpm=2200.0)
                self.assertEqual((x["t"], x["held"]), (at, hold))
                self.assertEqual(bool(liftscan.planned([x])), seen, (shift, hold))
            for hold, short in ((2.19, True), (2.2, False), (2.21, False)):
                self.assertEqual("let go under" in liftscan._cuts([dict(reads(shift, hold), cut=None)]), short, (shift, hold))
            for before, behind, step in ((4.0, 4.0, 1), (4.001, 4.0, None), (4.0, 4.001, None), (3.999, 3.999, 1)):
                near = [(round(at - before, 3), 1), (round(at + behind, 3), 1)]
                self.assertEqual(liftscan.pace_at(near, at), step, (shift, before, behind))
                self.assertEqual(reads(shift, 2.2, near)["pace"], step)
        for ms in range(1000, 9000, 7):             # the neighbours a millisecond off, at every origin
            at = ms / 1000
            self.assertEqual([liftscan.span(at, (ms + h) / 1000) >= 1.5 for h in (1499, 1500, 1501)], [False, True, True])
            self.assertEqual([liftscan.span(at, (ms + h) / 1000) < 2.2 for h in (2199, 2200, 2201)], [True, False, False])

    def test_both_of_the_plans_gears_have_to_answer(self):
        """A037.2a, round 1: two lifts in 3rd and three in 4th gave 4th's ratio for the answer."""
        r = liftscan.releases(*drive())[0]
        made = lambda gear, kicks, pace: [dict(r, gear=gear, rpm=2200.0, kick=k, pace=pace, held=3.0)  # noqa: E731
                                          for k in kicks]
        old = made(3, (99, 100, 101), 0) + made(4, (99, 100, 101), 0)
        new = made(3, (99, 100), 1) + made(4, (74, 75, 76), 1)
        out = io.StringIO()
        liftscan.report(new + old, [], out)
        judged = next(line for line in out.getvalue().splitlines() if "judged on" in line)
        self.assertIn("2 / 3 at 1, 3 / 3 at 0", judged)
        self.assertIn("not enough yet (three releases in each of the two gears", judged)
        out = io.StringIO()
        liftscan.report(new + made(3, (101,), 1) + old, [], out)
        self.assertIn("judged on: the kick x", out.getvalue())

    def test_a_release_too_short_for_the_cut_is_counted_apart(self):
        r = liftscan.releases(*drive())[0]
        said = liftscan._cuts([dict(r, cut=1.3, held=3.0), dict(r, cut=1.7, held=3.0), dict(r, cut=None, held=1.6),
                               dict(r, cut=None, held=3.0)])
        self.assertIn("cut at 1.50 s (2, the latest 1.70; 1 let go under 2.2 s without one, which says nothing; 1 longer", said)

    def test_a_pace_is_known_between_two_records_that_say_it(self):
        """A037.2c: a step heard once stood for the rest of the capture, and a step of 5 was a pace."""
        self.assertEqual(liftscan.pace_at([(0.0, 1), (0.5, 1)], 0.2), 1)
        self.assertIsNone(liftscan.pace_at([(0.0, 1), (0.5, 2)], 0.2))           # asked between the two
        self.assertIsNone(liftscan.pace_at([(0.0, 1)], 0.2))
        self.assertIsNone(liftscan.pace_at([(0.0, 1), (60.0, 1)], 30.0))         # a minute unheard
        self.assertIsNone(liftscan.pace_at([(0.0, 5), (0.5, 5)], 0.2))           # no step of the image's
        self.assertIsNone(liftscan.pace_at([], 0.2))
        # a stretch without a whole record is bridged up to FRESH_S a side, and no further
        self.assertEqual(liftscan.pace_at([(1.28, 1), (8.56, 1)], 5.0), 1)
        self.assertIsNone(liftscan.pace_at([(0.9, 1), (8.56, 1)], 5.0))
        self.assertIsNone(liftscan.pace_at([(1.28, 1), (9.1, 1)], 5.0))

    def test_no_speed_frame_no_release(self):
        """A037.2b: with 0x1A0 gone the last speed and brake heard were read for the release's."""
        rows, loss = drive()
        heard = [(k * 0.02, False) for k in range(-150, 300)]
        self.assertEqual(len(liftscan.releases(rows, loss, heard)), 1)
        self.assertEqual(liftscan.releases(rows, loss, [b for b in heard if not 2.1 < b[0] < 2.6]), [])
        self.assertEqual(liftscan.releases(rows, loss, [b for b in heard if b[0] < 3.3]), [])

    def test_nothing_is_divided_by_nought(self):
        """A037.2d."""
        r = liftscan.releases(*drive())[0]
        flat = [dict(r, kick=0.0) for _ in range(3)]
        some = [dict(r, kick=k) for k in (50, 52, 54)]
        self.assertIsNone(liftscan.ratio(some, flat))
        self.assertIsNone(liftscan.ratio(flat, some))
        self.assertIsNone(liftscan.ratio([dict(r, kick=50.0)] * 3, [dict(r, kick=40.0)] * 3))

    def test_a_capture_reads(self):
        path = os.path.join(HERE, "..", "test", "fixtures", "168_tel9r20tyres_z1.txt")
        got, ups = liftscan.scan(path)
        self.assertEqual((len(got), sum(r["kind"] == "gear" for r in got), sum(r["kind"] == "clutch" for r in got)),
                         COUNT)
        self.assertTrue(all(r["pace"] is None for r in got))          # release 20 has none


COUNT = (29, 12, 15)

if __name__ == "__main__":
    unittest.main()
