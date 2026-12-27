"""tools/probedrive.py: a drive made up from a known ripple and read back
(refuted.md D21, *The mixture by cylinder off the idle*)."""
import cmath
import io
import math
import unittest

import probedrive as pd

WAY = (14.0, 0.010, 1.0)
LAG = 0.020
STEP = cmath.rect(0.008, math.radians(20.0))      # volts a step of the factor
OWN = complex(-1.0, 0.5)


def speed(t):
    """A drive between 1,600 and 3,400 rpm, slow enough to be steady."""
    return 2500.0 + 900.0 * math.sin(2 * math.pi * t / 90.0)


def load_at(t):
    return 75.0 + 40.0 * math.sin(2 * math.pi * t / 37.0)


def drive(seconds, ripple, slip=0.0):
    """(bursts, seen, samples, loads): the probe every 10 ms, Re(ripple(rpm,
    load) x e^(2 pi i phase)) on the loop's swing; the counter every 40 ms.
    `slip`: 0x280 reads that share too fast, which the counter takes out."""
    bursts, seen, samples, loads = [], [], [], []
    turned = 0.3
    for k in range(int(seconds * 100)):
        t = k * 0.01
        turned += speed(t) / 12000.0
        bursts.append((t, speed(t) * (1.0 + slip)))
        phase = turned + pd.COUNTER_DEG / 360.0
        v = 0.45 + 0.2 * math.sin(2 * math.pi * t / 1.1)
        if ripple is not None:
            v += (ripple(speed(t), load_at(t)) * cmath.exp(2j * math.pi * phase)).real
        samples.append((t, v))
        if k % 4 == 0:
            seen.append((t, int(turned * 4) % 4))
            loads.append((t, load_at(t)))
    return bursts, seen, samples, loads


def read(*args, **kw):
    bursts, seen, samples, loads = drive(*args, **kw)
    return pd.windows(pd.Turning(bursts, seen), samples, bursts, loads)


class Phase(unittest.TestCase):
    def test_a_known_ripple_comes_back_through_a_drive(self):
        z = cmath.rect(0.010, math.radians(-70.0))
        wins = read(60.0, lambda rpm, load: z)
        self.assertGreater(len(wins), 80)
        h, e = pd.pooled([w.sums for w in wins])
        self.assertAlmostEqual(abs(h - z), 0.0, delta=0.0008)
        beside, _ = pd.pooled([w.beside for w in wins])
        self.assertLess(abs(beside), 0.001)
        self.assertLess(e, 0.001)

    def test_the_counter_holds_a_speed_read_wrong(self):
        z = cmath.rect(0.010, math.radians(40.0))
        h, _ = pd.pooled([w.sums for w in read(60.0, lambda rpm, load: z, slip=0.001)])
        self.assertAlmostEqual(abs(h - z), 0.0, delta=0.0008)

    def test_a_probe_that_only_swings_has_none(self):
        h, _ = pd.pooled([w.sums for w in read(60.0, None)])
        self.assertLess(abs(h), 0.0008)

    def test_a_counter_that_turns_at_random_gives_no_window(self):
        bursts, seen, samples, loads = drive(20.0, None)
        seen = [(t, (7 * i * i + i // 3) % 4) for i, (t, _) in enumerate(seen)]
        self.assertEqual(pd.windows(pd.Turning(bursts, seen), samples, bursts, loads), [])

    def test_full_throttle_and_the_overrun_are_left_out(self):
        bursts, seen, samples, loads = drive(20.0, None)
        for v in (0.02, 0.82):
            flat = [(t, v) for t, _ in samples]
            self.assertEqual(
                pd.windows(pd.Turning(bursts, seen), flat, bursts, loads), [])


class Model(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.maps = pd.maps_of(pd.RECIPE)

        def ripple(rpm, load):
            return (pd.way(rpm, load, LAG, *WAY) * STEP
                    * (pd.fed(cls.maps, rpm, load) + OWN))
        cls.wins = read(400.0, ripple)

    def test_the_maps_feed_3_and_4_over_1_and_2(self):
        self.assertEqual(pd.fed(self.maps, 1600, 40), complex(-4, -4))
        self.assertEqual(pd.fed(self.maps, 3000, 120), 0)

    def test_the_way_the_step_and_the_own_part_come_back(self):
        g, own, p, _ = pd.fit(pd.cells_of(self.wins, self.maps), LAG)
        self.assertAlmostEqual(own.real, OWN.real, delta=0.25)
        self.assertAlmostEqual(own.imag, OWN.imag, delta=0.25)
        self.assertAlmostEqual(p[0], WAY[0], delta=0.6)
        self.assertAlmostEqual(abs(g), abs(STEP), delta=0.0008)

    def test_one_contrast_all_through_is_refused(self):
        cells = [(r, l, complex(-4, -4), 1 + 0j, 1.0)
                 for r in (1600, 2400) for l in (40, 60, 80)]
        with self.assertRaises(ValueError):
            pd.fit(cells, LAG)

    def test_the_idles_own_gain_carried_out_and_back_is_no_angle(self):
        f, load = pd.IDLE_AT
        g = pd.probecyl.GAIN / pd.way(f * 120.0, load, LAG, *WAY)
        self.assertAlmostEqual(pd.off_the_idle(g, LAG, WAY), 0.0, places=6)
        self.assertAlmostEqual(abs(pd.off_the_idle(-g, LAG, WAY)), 180.0, places=6)

    def test_the_report_has_the_cells_and_the_own_part(self):
        out = io.StringIO()
        pd.report([("made up", self.wins[:760])], out=out)
        self.assertIn("rpm, A6", out.getvalue())
        self.assertIn("1 less 4 -", out.getvalue())

    def test_the_ecus_own_factors_go_before_the_maps(self):
        """A set over CAN: 1 and 4 a step apart, 2 and 3 alike, whatever the
        recipe's maps say -- and a drive in two halves tells each contrast."""
        def factors(set_at):
            return {c: [(0.04 * k, 130 + (c == 1 if 0.04 * k >= set_at else 3 * (c == 4)))
                        for k in range(int(200 / 0.04))] for c in (1, 2, 3, 4)}

        def ripple_at(x):
            return lambda rpm, load: pd.way(rpm, load, LAG, *WAY) * STEP * (x + OWN)
        wins = []
        for x, at in ((complex(-3, 0), 1e9), (complex(1, 0), 0.0)):
            b, seen, samples, loads = drive(200.0, ripple_at(x))
            got = pd.windows(pd.Turning(b, seen), samples, b, loads, factors(at))
            self.assertEqual({w.fed for w in got}, {x})
            wins += got
        self.assertEqual(pd.fed_in(wins[0], self.maps), complex(-3, 0))
        g, own, _, _ = pd.fit(pd.cells_of(wins, self.maps), LAG)
        self.assertAlmostEqual(own.real, OWN.real, delta=0.25)
        self.assertAlmostEqual(abs(g), abs(STEP), delta=0.0008)
        out = io.StringIO()
        pd.report([("made up", wins)], model=False, out=out)
        self.assertIn("the factors the ECU sends", out.getvalue())

    def test_a_window_without_all_four_factors_is_left_out(self):
        b, seen, samples, loads = drive(20.0, None)
        some = {c: [(0.04 * k, 130) for k in range(500)] for c in (1, 2, 3)}
        self.assertEqual(pd.windows(pd.Turning(b, seen), samples, b, loads, some), [])

    def test_a_recipe_without_four_maps_is_refused(self):
        with self.assertRaises(SystemExit):
            pd.maps_of("fuel34b")


if __name__ == "__main__":
    unittest.main()
