"""coast.py: a car let roll both ways over a road made up, and the drag, the wind, the slope and the clocks given back."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    import numpy as np
except ImportError:                                  # the lab's own dependency
    np = None

if np is not None:
    import coast
    import road

ROLL, SQUARE, WIND, CABIN, SCALE, SHIFT = 0.13, 3.6e-4, 0.8, 8.0, 1.008, 0.6


def _height(x):
    return 1.2 * np.sin(x / 260.0) + 0.0015 * x


def _drive(ways=(1, -1, 1, -1), seed=5):
    """(the bus's t, m/s and rpm; the phone; the runs): coasts from 25 m/s,
    the road speed `SCALE` too low, the phone's clock `SHIFT` ahead."""
    rng = np.random.default_rng(seed)
    k = 1 + road.WHEELS_J / road.RADIUS ** 2 / road.MASS
    dt, t0, bus, fixes, runs = 0.02, 10.0, [], [], []
    for way in ways:
        n = int(80 / dt)
        v, x = np.zeros(n), np.zeros(n)
        v[0], x[0] = 25.5, -500.0 * way
        for i in range(1, n):
            rise = (_height(x[i - 1] + 0.5) - _height(x[i - 1] - 0.5)) * way
            v[i] = v[i - 1] - dt / k * (ROLL + SQUARE * (v[i - 1] - way * WIND) ** 2 + coast.G * rise)
            x[i] = x[i - 1] + way * v[i] * dt
        t = t0 + np.arange(n) * dt
        bus.append(np.stack([t, v / SCALE + rng.normal(0, 0.003, n)]))
        s = np.arange(5, n - 5, int(1 / dt))
        fixes.append(np.stack([t[s] + SHIFT, x[s] + rng.normal(0, 0.4, len(s)),
                               300 + _height(x[s]) + CABIN * (v[s] / 40.0) ** 2 + rng.normal(0, 0.05, len(s))]))
        end = np.argmax(v < 38 / 3.6) if (v < 38 / 3.6).any() else n - 300
        runs.append((t0 + 5.0, min(t0 + end * dt, t0 + 74.0)))
        t0 += 90.0
    t, v = np.concatenate(bus, axis=1)
    ft, fx, fb = np.concatenate(fixes, axis=1)
    return t, v, {"t": ft, "x": fx, "baro": fb}, runs


@unittest.skipIf(np is None, "numpy is not installed")
class Coast(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t, cls.v, cls.phone, cls.runs = _drive()
        cls.clock = coast.clocks(cls.phone, cls.t, cls.v, cls.runs)
        cls.found = coast.fit(cls.phone, cls.t, cls.v, cls.runs, cls.clock)

    def test_the_clocks_and_the_scale_come_from_the_place(self):
        self.assertAlmostEqual(self.clock[0], SHIFT, delta=0.06)
        self.assertAlmostEqual(self.clock[1], SCALE, delta=0.001)
        self.assertEqual(self.clock[3], [1.0, -1.0, 1.0, -1.0])

    def test_the_drag_is_given_back(self):
        for kmh in (50, 90, 130):
            want = road.MASS * (ROLL + SQUARE * (kmh / 3.6) ** 2)
            self.assertAlmostEqual(coast.newtons(self.found, kmh)[0], want, delta=0.03 * want)

    def test_the_wind_the_cabin_and_the_road_are_told_from_it(self):
        self.assertAlmostEqual(self.found["w"], WIND, delta=0.4)
        self.assertAlmostEqual(self.found["cabin"], CABIN, delta=1.0)
        inside = np.abs(self.found["knots"]) < 400
        off = self.found["height"][inside] - _height(self.found["knots"][inside])
        self.assertLess(np.std(off), 0.15)

    def test_the_cabins_fall_left_in_would_pass_for_drag_one_way(self):
        """The reason the stretch is driven both ways."""
        one = coast.fit(self.phone, self.t, self.v, self.runs[:1],
                        self.clock[:3] + (self.clock[3][:1], self.clock[4][:1]))
        self.assertGreater(coast.newtons(one, 130)[1], 1.5 * coast.newtons(self.found, 130)[1])

    def test_a_coast_is_out_of_gear_whole_and_without_the_brake(self):
        n = 6000
        t = np.arange(n) * 0.01
        kmh = np.linspace(92.0, 37.0, n)
        table = {"t": t, "kmh": kmh, "rpm": np.full(n, 800.0), "brake": np.zeros(n)}
        self.assertEqual(len(coast.coasts(table)), 1)
        braked = dict(table, brake=(t > 20) * 1.0)
        self.assertEqual(coast.coasts(braked), [])
        in_gear = dict(table, rpm=kmh * road.RATIOS[5])
        self.assertEqual(coast.coasts(in_gear), [])


if __name__ == "__main__":
    unittest.main()
