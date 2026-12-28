"""`enginemap.py`: the whole range of a drive from the ECU's frames, held to
`109` (the reading of 22/12 it replaces the scratch scripts of:
`docs/engine-health/refuted.md` D21, *The whole range on the frame*)."""

import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enginemap  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test", "fixtures")


class Parts(unittest.TestCase):

    def test_a_band_and_its_label(self):
        edges = (1200, 1600, 2000)
        self.assertEqual([enginemap.band(v, edges) for v in (1199, 1200, 1999, 2000)],
                         [None, 0, 1, None])
        self.assertEqual([enginemap.label(i, enginemap.LOAD_EDGES) for i in range(5)],
                         ["0-20", "20-40", "40-90", "90-130", "130+"])

    def test_a_held_cell_goes_stale(self):
        h = enginemap.Held([(1.0, 5), (2.0, 7)], stale=1.5)
        self.assertEqual([h.at(t) for t in (0.5, 1.0, 1.9, 2.0, 3.4, 3.6)],
                         [None, 5, 5, 7, 7, None])

    def test_the_gear_by_the_speed_a_thousand_revolutions(self):
        self.assertIsNone(enginemap.gear(800, 0.0))
        self.assertEqual([enginemap.gear(3000, v) for v in (20, 40, 60, 80, 100)],
                         [1, 2, 3, 4, 5])

    def test_the_contrasts_of_a_cell(self):
        cell = {1: [1.0] * 30, 2: [-1.0] * 30, 3: [-0.5] * 30, 4: [2.0] * 30}
        n, m, pair, d14, d32, scat = enginemap.contrasts(cell)
        self.assertEqual((n, pair, d14, d32, scat), (30, 1.125, -1.0, 0.5, 0.0))
        cell[2] = [-1.0] * (enginemap.EVALS_MIN - 1)
        self.assertIsNone(enginemap.contrasts(cell))

    def test_a_count_is_named_by_what_the_pedal_did(self):
        # 0x280 rows: (t, rpm, throttle, b1, b4, b7, traction, km/h); the
        # pedal held, released at 1.0 s, the car in gear
        bus = [(i / 100, 2400.0, 60 if i < 100 else 20, 50, 0, 50, 0, 50.0) for i in range(400)]
        bus = [(i / 100 - 5, 800.0, 20, 50, 0, 50, 0, 0.0) for i in range(500)] + bus
        row = enginemap.ecuframe.Row
        rows = [row(0.0, 0, 0, {"load": 30})]
        rows += [row(t, 0, 3, {"misf1": n, "misf2": 0, "misf3": 0, "misf4": 0})
                 for t, n in ((0.2, 0), (0.5, 1), (1.6, 2), (3.9, 3))]
        d = enginemap.Drive(bus, rows, [], [(-5.0, 90.0)])
        self.assertEqual(d.floor, 20)
        got = enginemap.counts(d)
        self.assertEqual([(c.cyl, c.what, c.gear, c.pedal) for c in got],
                         [(1, "light pedal", 3, 40), (1, "lift", 3, 0), (1, "other", 3, 0)])


class TheNeedOfFuel(unittest.TestCase):
    """`needs()`, `steps()`: a drive made up -- a warm standing idle, then a
    steady 2,400 rpm -- with the two cells and the controller planted."""

    @staticmethod
    def drive(lam=2.0, mul=134, add=-6, duty=0, oil_from=20.0, step_at=None, gs=12.0):
        tel, row = enginemap.m59tel, enginemap.ecuframe.Row
        air = {g: next(v for v in range(5000) if tel.scaled2("air", v) >= g) for g in (2.8, gs)}
        word = min(range(0, 65536, 8), key=lambda v: abs(tel.scaled("lambda", v) - lam))
        bus, rows, second = [], [], []
        for k in range(4000):                                   # 400 s, the second half driving
            t, moving = k / 10, k >= 2000
            bus.append((t, 2400.0 if moving else 800.0, 60 if moving else 20, 50, 0, 50, 0, 70.0 if moving else 0.0))
            a = add - (1 if step_at is not None and t >= step_at else 0)
            rows.append(row(t, 0, 2, {"lambda": word, "load": 45 if moving else 30, "adapt_add": a, "adapt_mul": mul, "loop": 1}))
            second.append(row(t, 0, 0, {"air": air[gs if moving else 2.8], "evap_duty": duty}))
        oil = [(float(s), oil_from + s) for s in range(400)]    # 90 C after 70 s
        return enginemap.Drive(bus, rows, second, [(s * 10.0, 90.0) for s in range(40)], oil)

    def test_the_controller_times_one_cell_plus_the_others_share(self):
        d = self.drive()
        got = enginemap.needs(d)
        lam, mul, add = got[0].lam, got[0].mul, got[0].add
        self.assertAlmostEqual(lam, 2.0, delta=0.05)
        both = 100 * ((1 + lam / 100) * (1 + mul / 100) - 1)
        idle, seconds = enginemap.mean_need(got, True)
        self.assertAlmostEqual(idle, both + add, places=6)
        self.assertAlmostEqual(seconds, 185, delta=3)           # from 15 s of the flag on
        part, _ = enginemap.mean_need(got, False)
        self.assertAlmostEqual(part, both + add * 2.8 / 12.0, delta=0.05)

    def test_the_valve_and_the_hot_minutes_apart(self):
        got = enginemap.needs(self.drive(duty=40))
        self.assertEqual(enginemap.mean_need(got, True, 0), (None, 0.0))
        self.assertGreater(enginemap.mean_need(got, True, 1)[1], 180)
        got = enginemap.needs(self.drive())
        hot = enginemap.mean_need(got, True, 0, (0, 30))[1]
        self.assertAlmostEqual(hot, 130, delta=3)               # the oil at 90 C from 70 s on
        self.assertTrue(all(n.hot is None for n in enginemap.needs(self.drive(oil_from=80.0))))   # began warm: not known

    def test_the_figures_of_the_series(self):
        got = enginemap.series(self.drive())
        self.assertIn("need_idle", got)
        self.assertGreater(got["need_part"], got["need_idle"])
        self.assertNotIn("need_part", enginemap.series(self.drive(gs=22.0)))
        self.assertNotIn("need_idle", enginemap.series(self.drive(oil_from=80.0)))

    def test_a_stops_end_is_its_last_minute(self):
        d = self.drive()
        (a, b, end), = enginemap.stop_ends(d, enginemap.needs(d))
        self.assertAlmostEqual(b, 200, delta=1)
        self.assertGreaterEqual(end[0].t, b - 60.0)

    def test_a_step_outside_the_codes_range_is_said(self):
        inside, = enginemap.steps(self.drive(step_at=100.0))    # the idle's cell at the idle
        self.assertTrue(inside.inside and inside.cell == "adapt_add" and inside.by < 0)
        d = self.drive(step_at=300.0)                           # the idle's cell at 2,400 rpm
        self.assertFalse(enginemap.steps(d)[0].inside)
        out = io.StringIO()
        enginemap.report_needs(d, out=out)
        self.assertIn("OUTSIDE", out.getvalue())
        self.assertFalse(enginemap.steps(self.drive(step_at=100.0, duty=40))[0].inside)          # nor with the valve open


class Capture109(unittest.TestCase):
    """`109`, 22/12/2026: one of the eleven drives the tables were made of."""

    @classmethod
    def setUpClass(cls):
        cls.out = io.StringIO()
        cls.d = enginemap.report(os.path.join(FIXTURES, "109_tel8r6c14b1_z1.txt"),
                                 show_counts=True, out=cls.out)
        cls.text = cls.out.getvalue()

    def test_the_fuel_cut_reads_the_wheels_pair_and_nothing_inside_it(self):
        cut, _ = enginemap.roughness(self.d)
        for i in range(1, 6):                         # 1,600 to 4,000 rpm
            n, m, pair, d14, d32, _ = enginemap.contrasts(cut[i])
            self.assertGreater(n, 100)
            self.assertTrue(m[1] > 0 and m[4] > 0 and m[2] < 0 and m[3] < 0, m)
            self.assertLess(abs(d14), 0.25)
            self.assertLess(abs(d32), 0.25)
        pairs = [enginemap.contrasts(cut[i])[2] for i in range(1, 6)]
        self.assertEqual(pairs, sorted(pairs))        # growing with the engine speed
        self.assertAlmostEqual(pairs[0], 0.59, delta=0.05)
        self.assertAlmostEqual(pairs[4], 1.55, delta=0.05)

    def test_under_load_4_is_rougher_than_1_and_3_than_2_more_with_more_load(self):
        _, on = enginemap.roughness(self.d)
        for i in (1, 2, 3):                           # 1,600 to 3,000 rpm
            light, heavy = enginemap.contrasts(on[i, 2]), enginemap.contrasts(on[i, 3])
            self.assertTrue(-1.2 < light[3] < -0.6 and 0.4 < light[4] < 0.8, light)
            self.assertTrue(heavy[3] < light[3] - 0.5 and heavy[4] > light[4] + 0.5, heavy)
        top = enginemap.contrasts(on[7, 4])           # 4,500-5,000 rpm at full load
        self.assertAlmostEqual(top[3], -4.5, delta=0.2)
        self.assertAlmostEqual(top[4], 3.3, delta=0.2)

    def test_the_counts_with_the_car_moving(self):
        got = enginemap.counts(self.d)
        self.assertEqual([(c.cyl, c.what) for c in got],
                         [(4, "light pedal"), (1, "lift"), (4, "lift"), (4, "lift")])
        self.assertTrue(all(c.load < 48 and c.fuel == "on" for c in got))
        self.assertIn("counts with the car moving: 4 (1 1, 2 0, 3 0, 4 3): 3 within", self.text)
        self.assertIn("cyl 4   2513 rpm  A6  39  gear 4", self.text)

    def test_the_figures_changecheck_keeps(self):
        got = enginemap.series(self.d)
        self.assertEqual(sorted(got), ["d14", "d32", "lift_h"])
        self.assertAlmostEqual(got["d14"], -0.98, delta=0.05)
        self.assertAlmostEqual(got["d32"], 0.56, delta=0.05)
        self.assertAlmostEqual(got["lift_h"], 16.3, delta=0.5)

    def test_the_rest_of_the_report(self):
        self.assertIn("warm 24.5 min with the engine running, 11.5 of them", self.text)
        self.assertIn("032 as the capture began: -3.1 % additive, +4.7 % multiplicative",
                      self.text)
        line = next(x for x in self.text.splitlines() if "front probe at full throttle" in x)
        self.assertIn("4500-5000 0.87", line)
        # the loop is open at full throttle and on the overrun, closed at a part load
        lam = next(x for x in self.text.splitlines() if x.strip().startswith("2000-2500")
                   and "(" in x)
        self.assertIn("(93)", lam)
        self.assertIn("the knock sensor's level, V:", self.text)
        self.assertIn("the stop 756-1504 s, its last minute: +2.5 %", self.text)
        self.assertIn("the part-load's 4 up and 1 down", self.text)
        self.assertNotIn("OUTSIDE", self.text)
        self.assertIn("the spark by the pedal", self.text)

    def test_a_capture_without_the_frame_is_said(self):
        out = io.StringIO()
        self.assertIsNone(enginemap.report(os.path.join(FIXTURES, "88_wot3b_z1.txt"), out=out))
        self.assertIn("no frame of the ECU's", out.getvalue())


if __name__ == "__main__":
    unittest.main()
