#!/usr/bin/env python3
"""lab/bus.py and lab/dyno.py: the use, the images beside each other, the shift and the clutch, on tables made up."""
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import numpy as np
    import bus
    import dyno
    import pull
    import pulls
    import road
except ImportError:                                       # pragma: no cover
    np = None


def drive(captures, torque, seconds=40, slope=None, seed=0):
    """Pulls in 4th made up: each capture `seconds` of full throttle from 3,000 to 5,600 rpm on a road whose slope
    adds `slope[capture]` Nm, the engine giving `torque(capture, rpm)`."""
    rng = np.random.default_rng(seed)
    cols = {k: [] for k in bus.COLUMNS}
    for c in captures:
        n = int(seconds / pulls.ROW_S)
        rpm = np.linspace(3000, 5590, n)
        nm = np.array([torque(c, r) for r in rpm]) + (slope or {}).get(c, 0.0) + rng.normal(0, 3, n)
        v = rpm / road.RATIOS[4] / 3.6
        ar = (nm / road.metres(4) - road.MASS * (road.ROAD[0] + road.ROAD[1] * v ** 2)) / road.moved(4)
        for k, x in (("capture", np.full(n, c)), ("t", np.arange(n) * pulls.ROW_S), ("gear", np.full(n, 4)), ("v", v),
                     ("a", ar), ("ar", ar), ("rpm", rpm), ("throttle", np.full(n, 218)), ("wide", np.full(n, 5.0)),
                     ("cut", np.zeros(n)), ("said", np.full(n, 150)), ("coolant", np.full(n, 95.0)),
                     ("oil", np.full(n, 100.0)), ("ratio", np.zeros(n))):
            cols[k].extend(x)
    t = {k: np.array(v, dtype=float) for k, v in cols.items()}
    t["road"] = pull.road_torque(t)
    t["air"] = np.full(len(t["t"]), 5.0)
    return t


@unittest.skipIf(np is None, "numpy not installed")
class TheImages(unittest.TestCase):
    CAPS = list(range(62, 70)) + list(range(92, 100))     # the original's and wot4's

    def test_a_road_that_parts_the_captures_shows_no_difference_of_two_per_cent(self):
        slope = {c: s for c, s in zip(self.CAPS, np.random.default_rng(3).normal(0, 8, len(self.CAPS)))}
        t = drive(self.CAPS, lambda c, r: 140 * (1.02 if c >= 92 else 1.0), slope=slope)
        out = io.StringIO()
        _, _, verdicts = dyno._compare(t, ["the original", "wot4 (to release 10)"], "the original", dyno.BAND, False, out)
        d, e, differs = verdicts["wot4 (to release 10)"]
        self.assertFalse(differs, out.getvalue())
        self.assertGreater(e, 2.0)                        # the error is the road's, some Nm

    def test_ten_per_cent_is_shown(self):
        slope = {c: s for c, s in zip(self.CAPS, np.random.default_rng(3).normal(0, 4, len(self.CAPS)))}
        t = drive(self.CAPS, lambda c, r: 140 * (1.10 if c >= 92 else 1.0), slope=slope)
        _, _, verdicts = dyno._compare(t, ["the original", "wot4 (to release 10)"], "the original", dyno.BAND, False,
                                       io.StringIO())
        d, e, differs = verdicts["wot4 (to release 10)"]
        self.assertTrue(differs)
        self.assertAlmostEqual(d, 14.0, delta=5.0)

    def test_each_capture_has_its_image(self):
        self.assertEqual(dyno.image_of(42), "the 2018 remap")
        self.assertEqual(dyno.image_of(75), "the original")
        self.assertEqual(dyno.image_of(164), "release 15's rows, 2 and 3 later")


@unittest.skipIf(np is None, "numpy not installed")
class TheShift(unittest.TestCase):
    class Flat:
        """An engine of one torque to 5,500 rpm that falls by a third to 6,500."""
        def predict(self, t):
            return np.where(t["rpm"] < 5500, 150.0, 150.0 - 50.0 * (t["rpm"] - 5500) / 1000.0)

    def test_a_flat_engine_never_gains_by_the_higher_gear_under_its_fall(self):
        at, at52, at58 = dyno.crossing(self.Flat(), 3, 4)
        q = road.RATIOS[4] / road.RATIOS[3]
        self.assertAlmostEqual(at52, q - 1, places=3)     # the same torque, the gear's ratio less of pull
        self.assertTrue(5500 < at < 6350)                 # only its fall makes the next gear as good
        self.assertGreater(at58, at52)


@unittest.skipIf(np is None, "numpy not installed")
class TheClutch(unittest.TestCase):
    def table(self):
        t = drive([150, 151, 152], lambda c, r: 140.0)
        light = {k: v.copy() for k, v in t.items()}       # the same gear at a light pedal
        light["throttle"][:] = 60
        light["wide"][:] = 0
        light["said"][:] = 40
        light["a"][:] = 0.05
        return {k: np.concatenate([t[k], light[k]]) for k in t}

    def test_a_sound_clutch_reads_nought_and_a_planted_slip_is_found_in_its_capture_alone(self):
        t = self.table()
        rows, _ = dyno.slip_rows(t)
        self.assertTrue(rows and all(abs(r[4]) < 0.3 for r in rows))
        rows, _ = dyno.slip_rows(dyno.planted(t, 151, 4, share=0.03))
        for c, g, lo, s, excess, err in rows:
            if c == 151:
                self.assertAlmostEqual(excess, 3.0, delta=0.5)
            else:
                self.assertLess(abs(excess), 0.3)


@unittest.skipIf(np is None, "numpy not installed")
class TheUse(unittest.TestCase):
    def test_seconds_are_counted_inside_a_stretch_and_a_start_is_found(self):
        bt = np.concatenate([np.arange(0, 100, 0.01), np.arange(160, 400, 0.01)])     # a silence of a minute
        rpm = np.where(bt < 20, 0.0, 800.0)
        burst = np.stack([bt, rpm, np.full(len(bt), 30.0), np.full(len(bt), 30.0), np.zeros(len(bt))], axis=1)
        roadv = np.stack([bt[::2], np.zeros(len(bt[::2])), np.zeros(len(bt[::2]))], axis=1)
        cool = np.stack([bt[::100], np.clip(10 + 0.5 * bt[::100], None, 95)], axis=1)
        oil = np.stack([bt[::100], np.clip(8 + 0.3 * bt[::100], None, 100)], axis=1)
        u = bus.use(burst, roadv, cool, oil)
        self.assertAlmostEqual(u["heard"], 340.0, delta=1.0)             # the minute's silence is not heard
        self.assertAlmostEqual(u["running"], 320.0, delta=1.0)
        self.assertAlmostEqual(sum(u["bins"]["rpm"]), u["running"], delta=0.5)
        self.assertEqual(len(u["starts"]), 1)
        s = u["starts"][0]
        self.assertAlmostEqual(s["at"], 20.0, delta=0.1)
        self.assertAlmostEqual(s["coolant"], 20.0, delta=1.0)
        self.assertIsNotNone(s["coolant_80"])

    def test_an_engine_running_as_the_capture_begins_is_in_the_cold_seconds(self):
        """The audit's A035.10: ten minutes at 3,200 rpm on oil at 30 degC, no start heard."""
        bt = np.arange(0, 600, 0.01)
        burst = np.stack([bt, np.full(len(bt), 3200.0), np.full(len(bt), 60.0), np.full(len(bt), 60.0),
                          np.zeros(len(bt))], axis=1)
        roadv = np.stack([bt[::2], np.zeros(len(bt[::2])), np.zeros(len(bt[::2]))], axis=1)
        temp = np.stack([bt[::100], np.full(len(bt[::100]), 30.0)], axis=1)
        u = bus.use(burst, roadv, temp, temp)
        self.assertEqual(u["starts"], [])
        self.assertAlmostEqual(u["cold"], 600.0, delta=1.5)
        self.assertAlmostEqual(u["loaded_cold"], 600.0, delta=1.5)


@unittest.skipIf(np is None, "numpy not installed")
class WhatIsSaid(unittest.TestCase):
    def test_the_shifts_line_is_the_fits_own(self):
        """The audit's A035.11: the line under the shifts' table goes by the band, shift by shift."""
        import inspect
        src = inspect.getsource(dyno.shift)
        self.assertIn("NOT at", src)
        self.assertNotIn('"  is read: to 5,800 rpm the lower gear pulls harder at every shift."', src)


if __name__ == "__main__":
    unittest.main()
