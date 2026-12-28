"""`twinbeyond.py`: the dabs found on a capture, the engine left to turn
through one, the fitted engine the same engine at the idle."""
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import twinbeyond as tb  # noqa: E402

FIXTURES = os.path.join(HERE, "..", "test", "fixtures")
FIRST = os.path.join(FIXTURES, "134_tel9r12first_z1.txt")


def drawn(peak_s=2.0, to=20.0):
    """A dab drawn by hand: the idle's air, a second of `to` g/s, the idle's."""
    rows, t = [], 0.0
    while t < 9.0:
        air = to if peak_s <= t < peak_s + 0.4 else 2.76
        rows.append((t, 795.0, air, 9.6, 60 if air > 3 else 5))
        t += 0.01
    return tb.Dab("00", peak_s, peak_s + 0.4, rows)


class TheEngineLeftToTurn(unittest.TestCase):
    def test_it_holds_the_idle_on_the_idles_air(self):
        d = drawn(to=2.76)
        speeds = [v for _, v in tb.turn(d)]
        self.assertLess(max(speeds) - min(speeds), 60)
        self.assertLess(abs(speeds[-1] - 795), 60)

    def test_a_dab_takes_it_up_and_it_comes_back(self):
        twin = tb.turn(drawn())
        peak = max(twin, key=lambda x: x[1])
        self.assertGreater(peak[1], 1300)
        self.assertTrue(2.0 < peak[0] < 3.5)
        self.assertLess(twin[-1][1], 1000)

    def test_less_drag_at_speed_is_a_higher_peak_and_a_slower_fall(self):
        d = drawn()
        as_is = tb.beside(d, tb.turn(d, tb.Beyond, fric_slope=0.012, under=1.0, over=1.0))
        freer = tb.beside(d, tb.turn(d, tb.Beyond, fric_slope=0.004, under=1.0, over=1.0))
        self.assertGreater(freer[1], as_is[1])
        self.assertGreater(freer[4], as_is[4])               # a second behind the peak

    def test_the_fitted_engine_is_the_same_engine_at_the_idle(self):
        a, b = tb.m59loop.Engine(1), tb.Beyond(1, fric_slope=0.02, under=0.3, over=0.7)
        self.assertAlmostEqual(a.best(tb.IDLE_MG), b.best(tb.IDLE_MG))
        self.assertAlmostEqual(a.drags(tb.IDLE_RPM), b.drags(tb.IDLE_RPM))
        self.assertGreater(b.best(80.0), a.best(80.0))           # more work at a small charge
        self.assertLess(b.best(300.0), a.best(300.0))            # less at a large one
        plain = tb.Beyond(1, fric_slope=tb.m59loop.CAR["fric_slope"], under=1.0, over=1.0)
        for m in (70.0, 107.0, 250.0):
            self.assertAlmostEqual(plain.best(m), a.best(m))

    def test_the_error_is_nought_against_itself(self):
        d = drawn()
        twin = tb.turn(d, tb.Beyond, fric_slope=0.012, under=1.0, over=1.0)
        tt = [t for t, _ in twin]
        same = tb.Dab("00", d.t0, d.t1, [(r[0], tb.at(tt, twin, r[0]), *r[2:]) for r in d.rows if r[0] >= tt[0]])
        self.assertLess(tb.error([same], fric_slope=0.012, under=1.0, over=1.0), 10.0)
        self.assertGreater(tb.error([same], fric_slope=0.03, under=1.0, over=1.0), 30.0)


    def test_the_mixtures_law_is_the_idles_at_the_idle_and_a_general_one_at_a_full_charge(self):
        a, b = tb.m59loop.Engine(1), tb.Beyond(1)
        for x in (0.95, 1.0, 1.08):
            self.assertAlmostEqual(a.rich(x), b.rich(x))
        b.now = 250.0
        self.assertAlmostEqual(b.rich(1.0), 1.0)
        self.assertEqual(a.rich(1.6), 0.0)                       # the idle's law: no burn at a dab's enrichment
        self.assertTrue(0.7 < b.rich(1.6) < 0.95)
        self.assertEqual(b.rich(2.3), 0.0)
        self.assertEqual(b.rich(0.5), 0.0)

    def test_the_air_held_by_the_plate_is_the_falls_median_by_speed(self):
        rows = [(k * 0.01, 1050.0 if k > 100 else 1900.0, 3.5 if k > 100 else 20.0, 9.6, 8) for k in range(400)]
        table = tb.held_air([tb.Dab("00", 0.2, 0.7, rows)])
        self.assertEqual(table, [(1000, 3.5)])
        self.assertEqual(tb.on_line([(1000, 3.5), (1200, 3.7)], 1100), 3.6)
        self.assertEqual(tb.on_line([(1000, 3.5), (1200, 3.7)], 3000), 3.7)


class OnACapture(unittest.TestCase):
    def test_the_stand_after_a_write_has_its_dabs(self):
        dabs = tb.read(FIRST)
        self.assertGreater(len(dabs), 0)
        for d in dabs:
            self.assertGreaterEqual(d.t1 - d.t0, 0.1)
            peak = max(r[1] for r in d.rows)
            self.assertTrue(tb.PEAK[0] <= peak <= tb.PEAK[1])
            self.assertTrue(all(not math.isnan(r[2]) for r in d.rows))


if __name__ == "__main__":
    unittest.main()
