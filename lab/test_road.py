"""road.py: the rows in gear and the torque they weigh, on a drive made up."""
import math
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
    import road
    import tables


def _drive(gear=4, a=1.0, seconds=20.0, v0=50.0, kept=1.0, seed=1):
    """A pull in `gear` at `a` m/s2 from `v0` km/h, a row a hundredth of a
    second, `kept` of the rows caught."""
    t = np.arange(0.0, seconds, 0.01)
    if kept < 1.0:
        t = t[np.random.default_rng(seed).random(len(t)) < kept]
    kmh = v0 + 3.6 * a * t
    table = {name: np.zeros(len(t), dtype=np.float32) for name in tables.COLUMNS}
    table["t"] = t
    table["kmh"] = np.round(kmh / 0.005) * 0.005                         # the bus's own step
    table["rpm"] = kmh * road.RATIOS[gear]
    table["coolant"][:] = 90.0
    table["plate"][:] = 80.0
    table["torque"][:] = 150.0
    return table


@unittest.skipIf(np is None, "numpy is not installed")
class Rows(unittest.TestCase):
    def test_a_pull_weighs_what_the_car_and_the_road_take(self):
        r = road.rows(_drive(a=1.0), 7)
        self.assertGreater(len(r["t"]), 30)
        self.assertTrue(np.all(r["gear"] == 4) and np.all(r["capture"] == 7))
        self.assertTrue(np.allclose(r["a"], 1.0, atol=0.01))
        want = (road.moved(4) * 1.0 + road.MASS * (road.ROAD[0] + road.ROAD[1] * r["v"] ** 2)) * road.metres(4)
        self.assertTrue(np.allclose(road.torque(r), want, rtol=0.01))
        self.assertTrue(100 < want[0] < 140)                              # a pull of this car's in 4th

    def test_by_the_adapters_clock_not_by_the_rows(self):
        whole, holed = road.rows(_drive()), road.rows(_drive(kept=0.7))
        self.assertTrue(np.allclose(holed["a"], 1.0, atol=0.03))
        self.assertEqual(len(whole["t"]), len(holed["t"]))

    def test_no_row_with_the_clutch_open_or_the_brake_on(self):
        table = _drive()
        n = len(table["t"])
        table["rpm"][n // 4:n // 2] *= 1.2                                # the clutch slips or is open
        table["brake"][3 * n // 4:] = 1.0
        r = road.rows(table)
        t0, t1, t2 = table["t"][n // 4], table["t"][n // 2], table["t"][3 * n // 4]
        self.assertGreater(len(r["t"]), 10)
        self.assertFalse(np.any((r["t"] > t0 - 0.5) & (r["t"] < t1)))
        self.assertFalse(np.any(r["t"] > t2 - 0.5))

    def test_no_row_between_the_gears_or_crawling(self):
        table = _drive()
        table["rpm"] = table["kmh"] * 43.0                                # between 3rd and 4th
        self.assertEqual(len(road.rows(table)["t"]), 0)
        self.assertEqual(len(road.rows(_drive(a=0.0, v0=15.0))["t"]), 0)


@unittest.skipIf(np is None, "numpy is not installed")
class Scale(unittest.TestCase):
    def test_a_radian_of_the_crank_in_metres_of_road(self):
        # 1,000 rpm in 5th is 32.6 km/h
        self.assertAlmostEqual(road.metres(5) * 1000 * 2 * math.pi / 60 * 3.6, 1000 / road.RATIOS[5], places=6)
        self.assertGreater(road.moved(3), road.moved(5))                  # the engine weighs more in a lower gear
        self.assertLess(road.moved(3), 1.08 * road.MASS)

    def test_the_ecus_own_torque_is_its_byte_less_its_drag(self):
        r = {"said": np.array([185.0]), "rpm": np.array([2400.0])}
        self.assertAlmostEqual(float(road.said(r)[0]), 170.0, delta=1.0)  # the rated 170 Nm at 2,400 rpm

    def test_on_the_cut_the_road_and_the_engine_are_what_slows_the_car(self):
        table = _drive(gear=5, a=-0.5, v0=110.0)
        table["plate"][:] = 0.0
        table["cut"][:] = 1.0
        r = road.rows(table)
        motored = -road.torque(r)
        want = (road.moved(5) * 0.5 - road.MASS * (road.ROAD[0] + road.ROAD[1] * r["v"] ** 2)) * road.metres(5)
        self.assertTrue(np.allclose(motored, want, atol=0.5))
        self.assertTrue(np.all(motored > 0) and np.all(motored < 40))


if __name__ == "__main__":
    unittest.main()
