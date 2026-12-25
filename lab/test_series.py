"""`series.py`: a table cut into series with a row for every pass, the lost
ones filled and marked, and the driveline's state beside them."""
import os
import sys
import tempfile
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import series  # noqa: E402
import tables  # noqa: E402

IDLE = "127"            # `tel9r10spark1`: 97 s of a warm standing idle on release 10


def _table(lost, **columns):
    """A table of `len(lost)` rows; a column not named is 1 throughout."""
    n = len(lost)
    table = {name: np.ones(n, dtype=np.float32) for name in tables.COLUMNS}
    table["lost"] = np.asarray(lost, dtype=np.float32)
    table["lost"][0] = tables.LONG
    table["t"] = np.cumsum(np.r_[0.0, table["lost"][1:].astype(np.float64) + 1]) * tables.PASS_S
    table["rpm"][:] = 800.0
    for name, v in columns.items():
        table[name] = np.asarray(v, dtype=np.float32)
    return table


class Whole(unittest.TestCase):
    def test_a_row_for_every_pass_and_the_lost_ones_marked(self):
        lost = np.zeros(700)
        lost[[100, 300]] = 1, 3
        got = series.series(_table(lost))
        self.assertEqual(len(got), 1)
        s = got[0]
        self.assertEqual(len(s["t"]), 700 + 4)
        self.assertEqual(int((~s["heard"]).sum()), 4)
        self.assertEqual(list(np.flatnonzero(~s["heard"])), [100, 301, 302, 303])       # row 300 is pass 304
        self.assertTrue(np.allclose(np.diff(s["t"]), tables.PASS_S))

    def test_a_lost_row_stands_on_the_line_between_its_neighbours(self):
        lost = np.zeros(700)
        lost[100] = 3                                   # rows 99 and 100 are four passes apart
        air = np.full(700, 5.0)
        air[100:] = 9.0
        loop = np.zeros(700)
        loop[100:] = 1
        s = series.series(_table(lost, air=air, loop=loop))[0]
        self.assertEqual([round(float(v), 6) for v in s["air"][99:104]], [5.0, 6.0, 7.0, 8.0, 9.0])
        self.assertEqual(list(s["loop"][99:104]), [0, 0, 0, 0, 1])          # a state stays as last heard
        self.assertEqual(list(s["air_heard"][99:104]), [True, False, False, False, True])

    def test_a_speed_that_was_not_heard_is_filled_and_marked(self):
        rpm = np.full(700, 800.0)
        rpm[200] = np.nan
        rpm[201:] = 900.0
        s = series.series(_table(np.zeros(700), rpm=rpm))[0]
        self.assertFalse(s["rpm_heard"][200])
        self.assertEqual(float(s["rpm"][200]), 850.0)
        self.assertTrue(s["heard"][200] and s["air_heard"][200])

    def test_a_long_silence_and_a_stopped_engine_end_a_series(self):
        lost = np.zeros(2000)
        lost[700] = series.MOST + 1
        rpm = np.full(2000, 800.0)
        rpm[1400:1450] = 0.0
        got = series.series(_table(lost, rpm=rpm))
        self.assertEqual([len(s["t"]) for s in got], [700, 700])           # the last 550 rows are too few
        self.assertTrue(all((s["rpm"] >= series.RUNNING).all() for s in got))

    def test_an_empty_table(self):
        self.assertEqual(series.series({name: np.zeros(0) for name in tables.COLUMNS}), [])


class Driveline(unittest.TestCase):
    def test_closed_in_a_gear_and_open_out_of_one(self):
        n = 400
        rpm = np.full(n, 2000.0)
        kmh = np.full(n, 2.0 * series.GEARS[2])                             # 3rd gear's own ratio
        kmh[100:200] *= 1.2                                                 # the clutch down: the ratio is nobody's
        kmh[300:300 + series.HELD - 5] *= 1.2                               # and again, shorter
        closed, gear = series.driveline(rpm, kmh)
        self.assertTrue(closed[:100].all() and not closed[100:200].any() and closed[200:300].all())
        self.assertEqual(set(gear[closed]), {3.0})
        self.assertFalse(closed[300:300 + series.HELD - 5].any())

    def test_a_ratio_crossed_in_passing_is_not_a_gear(self):
        n = 200
        rpm = np.linspace(3000.0, 1000.0, n)                                # the speed falls through every ratio
        closed, _ = series.driveline(rpm, np.full(n, 40.0))
        self.assertFalse(closed.any())

    def test_standing_is_open(self):
        closed, gear = series.driveline(np.full(100, 800.0), np.zeros(100))
        self.assertFalse(closed.any() or gear.any())


class Capture(unittest.TestCase):
    def test_a_standing_idle_is_one_series(self):
        with tempfile.TemporaryDirectory() as kept:
            table = tables.table_of(IDLE, kept)
            got = series.series(table)
        self.assertEqual(len(got), 1)
        s = got[0]
        self.assertEqual(int(s["heard"].sum()), len(table["t"]))
        self.assertEqual(len(s["t"]), len(table["t"]) + int(table["lost"][1:].sum()))
        self.assertLess(1.0 - s["heard"].mean(), 0.08)
        self.assertFalse(s["closed"].any())
        self.assertFalse(any(np.isnan(s[name]).any() for name in ("rpm", "air", "plate", "spark", "intake", "coolant")))
        heard = s["air"][s["air_heard"]]
        self.assertTrue(np.array_equal(heard.astype(np.float32), table["air"]))


if __name__ == "__main__":
    unittest.main()
