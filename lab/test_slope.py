"""slope.py: the phone's slope, the cabin's fall, the two clocks and the wind, on a drive made up."""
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
    import pulls
    import road
    import slope


def _speed(t):
    """A drive that speeds up and slows down between 20 and 48 m/s."""
    return 34.0 + 14.0 * np.sin(t / 37.0)


def _phone(cabin=7.5, drift=-2.0, rise=0.02, seed=3, clock=1000.0):
    """Ten minutes with a phone: a road that rises `rise` for five minutes
    and falls as much after, the barometer drawn `cabin` m up at 144 km/h
    and drifting `drift` m a 1,000 s, the GPS's height true to a metre."""
    rng = np.random.default_rng(seed)
    t = clock + np.arange(0.0, 600.0, 1.0)
    v = _speed(t - clock)
    s = np.concatenate([[0.0], np.cumsum(0.5 * (v[1:] + v[:-1]))])
    true = rise * np.where(t - clock < 300, s, 2 * s[300] - s)
    baro = true + cabin * (v / slope.CABIN_V) ** 2 + drift * (t - clock) / 1000.0 + 55.0 + rng.normal(0, 0.05, len(t))
    alt = true + rng.normal(0, 1.0, len(t))
    return slope.made(t, v, alt, np.full(len(t), 90.0), t + 0.3, np.interp(t + 0.3, t, baro)), true


def _rows(n, gear=5, v=40.0, a=0.3, east=1.0, north=0.0, capture=1, first=0):
    rows = {k: np.zeros(n) for k in ("t", "ar", "grade", "grade_gps")}
    rows["capture"] = np.full(n, float(capture))
    rows["pull"] = first + np.arange(n) // 20
    rows["gear"] = np.full(n, float(gear))
    rows["v"] = np.full(n, v)
    rows["ar"] += a
    rows["rpm"] = rows["v"] * 3.6 * road.RATIOS[gear]
    rows["east"], rows["north"] = np.full(n, east), np.full(n, north)
    rows["scale"] = np.ones(n)
    return rows


@unittest.skipIf(np is None, "numpy is not installed")
class Phone(unittest.TestCase):
    def test_the_cabins_fall_is_found_beside_the_weathers_drift(self):
        phone, _ = _phone(cabin=7.5, drift=-2.0)
        self.assertAlmostEqual(phone["cabin"], 7.5, delta=0.4)

    def test_the_slope_is_the_roads_with_the_cabins_fall_taken_out(self):
        phone, _ = _phone(rise=0.02)
        at = phone["t"][0] + np.arange(30.0, 270.0, 5.0)
        self.assertAlmostEqual(float(np.mean(slope.grade(phone, at))), 0.02, delta=0.001)
        self.assertLess(float(np.std(slope.grade(phone, at))), 0.002)
        down = phone["t"][0] + np.arange(330.0, 570.0, 5.0)
        self.assertAlmostEqual(float(np.mean(slope.grade(phone, down))), -0.02, delta=0.001)

    def test_left_in_the_cabins_fall_reads_as_a_hill_while_the_car_speeds_up(self):
        phone, _ = _phone(rise=0.0)
        v = phone["v"]
        gaining = np.where((np.gradient(v) > 0.25) & (np.arange(len(v)) > 5) & (np.arange(len(v)) < 590))[0]
        raw = slope.grade(phone, phone["t"][gaining], "baro")
        self.assertGreater(float(np.mean(raw)), 0.003)
        self.assertAlmostEqual(float(np.mean(slope.grade(phone, phone["t"][gaining]))), 0.0, delta=0.001)

    def test_the_clocks_and_the_speeds_scale_are_found_together(self):
        phone, _ = _phone()
        t = phone["t"][0] + np.arange(40.0, 560.0, 0.5)          # the phone's own times...
        v = _speed(t - phone["t"][0]) / 1.013                    # ...the bus reading 1.3 % low
        shift, scale, rms = slope.lag(t - 3.1, v, phone)         # ...and the laptop's clock 3.1 s behind
        self.assertAlmostEqual(shift, 3.1, delta=0.15)
        self.assertAlmostEqual(scale, 1.013, delta=0.001)
        self.assertLess(rms, 0.05)

    def test_no_shared_driving_no_clock(self):
        phone, _ = _phone()
        t = phone["t"][-1] + np.arange(100.0, 400.0, 0.5)
        self.assertIsNone(slope.lag(t, np.full(len(t), 30.0), phone))


@unittest.skipIf(np is None, "numpy is not installed")
class Torque(unittest.TestCase):
    def test_a_per_cent_of_slope_is_the_cars_weight_on_it(self):
        level, hill = _rows(4), _rows(4)
        hill["grade"] += 0.01
        more = slope.torque(hill) - slope.torque(level)
        self.assertAlmostEqual(float(more[0]), road.MASS * slope.G * 0.01 * road.metres(5), places=6)
        self.assertAlmostEqual(float(more[0]), 11.5, delta=0.3)          # 5th: some twelve Nm a per cent

    def test_level_and_unscaled_it_is_road_py(self):
        r = _rows(6, gear=4, v=35.0, a=0.8)
        want = (road.moved(4) * 0.8 + road.MASS * (road.ROAD[0] + road.ROAD[1] * 35.0 ** 2)) * road.metres(4)
        np.testing.assert_allclose(slope.torque(r, slope=None, scaled=False), want)

    def test_a_wind_against_the_car_adds_to_what_the_engine_gave(self):
        east = _rows(4, east=1.0)
        self.assertGreater(slope.torque(east, wind=(-3.0, 0.0))[0], slope.torque(east)[0])     # blowing west, met head on
        self.assertLess(slope.torque(east, wind=(3.0, 0.0))[0], slope.torque(east)[0])

    def test_a_steady_wind_is_found_from_pulls_both_ways(self):
        there, back = _rows(120, east=1.0, first=0), _rows(120, east=-1.0, first=10)
        t = {k: np.concatenate([there[k], back[k]]) for k in there}
        # one engine, 150 Nm: the acceleration each way is what a wind of 3 m/s blowing east leaves of it
        k, eff = road.metres(5), road.moved(5)
        for way in (1.0, -1.0):
            m = t["east"] == way
            met = t["v"][m] - 3.0 * way
            t["ar"][m] = (150.0 / k - road.MASS * (road.ROAD[0] + road.ROAD[1] * met ** 2)) / eff
        self.assertGreater(slope.apart(t, slope.torque(t)), 5.0)
        blown = slope.wind(t)
        self.assertAlmostEqual(blown[0], 3.0, delta=0.05)
        self.assertAlmostEqual(blown[1], 0.0, delta=0.05)                # nothing across the road is made up
        self.assertLess(slope.apart(t, slope.torque(t, blown)), 0.1)


@unittest.skipIf(np is None, "numpy is not installed")
class Beside(unittest.TestCase):
    def test_a_pulls_rows_get_the_slope_under_them(self):
        phone, _ = _phone(rise=0.02)
        clock = phone["t"][0] - 3.0                                # the laptop 3 s behind the phone
        drive = np.arange(40.0, 560.0, 0.5)
        table = {"t": drive, "v": _speed(drive) / 1.013}
        rows = _rows(40)
        rows["t"] = 100.0 + 0.5 * np.arange(40)                    # on the rise
        kept, pulls.table_of = pulls.table_of, lambda c: table
        try:
            got = slope.beside(rows, [phone], {1: clock - 0.0})
        finally:
            pulls.table_of = kept
        self.assertTrue(got["seen"].all())
        self.assertAlmostEqual(float(got["grade"].mean()), 0.02, delta=0.002)
        self.assertAlmostEqual(float(got["east"].mean()), 1.0, places=6)
        self.assertAlmostEqual(float(got["scale"][0]), 1.013, delta=0.001)
        self.assertAlmostEqual(got["lags"][(1, 0)][0], 3.0, delta=0.15)

    def test_a_capture_no_phone_was_beside_is_not_seen(self):
        phone, _ = _phone()
        rows = _rows(8, capture=2)
        self.assertFalse(slope.beside(rows, [phone], {}).get("seen").any())


if __name__ == "__main__":
    unittest.main()
