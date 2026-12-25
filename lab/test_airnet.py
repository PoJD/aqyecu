"""`airnet.py`: the rows it learns from, its rivals, and the kept network
held to a capture it never saw."""
import os
import sys
import tempfile
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import airnet  # noqa: E402
import tables  # noqa: E402


def _table(plate, rpm):
    n = len(plate)
    table = {name: np.zeros(n, dtype=np.float32) for name in tables.COLUMNS}
    table["t"] = np.arange(n) * tables.PASS_S
    table["lost"][0] = tables.LONG
    table["plate"], table["rpm"] = np.asarray(plate, np.float32), np.asarray(rpm, np.float32)
    table["intake"][:] = 20.0
    return table


class Steady(unittest.TestCase):
    def test_still_for_the_whole_window(self):
        plate = np.r_[np.full(100, 5.0), np.full(100, 9.0)]          # a step of the plate at row 100
        rows = airnet.steady(_table(plate, np.full(200, 2000.0)))
        self.assertEqual(rows[0], airnet.WINDOW - 1)
        self.assertFalse(set(range(100, 100 + airnet.WINDOW - 1)) & set(rows))
        self.assertIn(100 + airnet.WINDOW - 1, rows)

    def test_a_speed_that_runs_is_not_steady(self):
        rows = airnet.steady(_table(np.full(200, 5.0), np.linspace(2000, 4000, 200)))
        self.assertEqual(len(rows), 0)

    def test_a_stopped_engine_and_an_unknown_speed_are_left_out(self):
        self.assertEqual(len(airnet.steady(_table(np.full(100, 2.0), np.full(100, 0.0)))), 0)
        rpm = np.full(100, 800.0)
        rpm[60] = np.nan                                             # its 0x280 lost: stillness is still judged
        rows = airnet.steady(_table(np.full(100, 2.0), rpm))
        self.assertNotIn(60, rows)
        self.assertIn(61, rows)

    def test_a_long_silence_starts_the_window_anew(self):
        table = _table(np.full(100, 2.0), np.full(100, 800.0))
        table["lost"][50] = airnet.MOST_LOST + 1
        rows = airnet.steady(table)
        self.assertFalse(set(range(50, 50 + airnet.WINDOW - 1)) & set(rows))


class Rows(unittest.TestCase):
    def test_no_cell_has_more_than_its_share(self):
        rng = np.random.default_rng(0)
        X = np.column_stack([np.r_[np.full(900, 2.2), rng.uniform(5, 80, 100)],
                             np.r_[np.full(900, 800.0), rng.uniform(1500, 4000, 100)], np.full(1000, 20.0)])
        Xb, yb = airnet.balanced(X, np.ones((1000, 1)), most=50)
        self.assertEqual(int((Xb[:, 0] < 4).sum()), 50)
        self.assertEqual(int((Xb[:, 0] >= 4).sum()), 100)
        self.assertEqual(len(yb), len(Xb))


class Rivals(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(1)
        self.X = np.column_stack([rng.uniform(1, 90, 4000), rng.uniform(800, 5000, 4000),
                                  rng.uniform(5, 40, 4000)])

    def test_a_quadratic_finds_a_quadratic(self):
        p, r = self.X[:, 0] / 50, self.X[:, 1] / 3000
        y = np.exp(0.3 + 1.2 * p - 0.4 * p * p + 0.5 * p * r).reshape(-1, 1)
        got = airnet.Quadratic(self.X, y)
        np.testing.assert_allclose(got.predict(self.X), y, rtol=1e-6)
        self.assertEqual(got.numbers, 10)
        self.assertGreater(airnet.score(airnet.Line(self.X, y), self.X, y)["all"][2], 1.0)

    def test_a_map_says_its_cells_mean(self):
        y = np.where(self.X[:, 0] < 40, 5.0, 50.0).reshape(-1, 1)
        got = airnet.Map(self.X, y)
        np.testing.assert_allclose(got.predict(np.array([[10.0, 2000, 20], [70.0, 2000, 20]])),
                                   [[5.0], [50.0]])
        self.assertLessEqual(got.numbers, (len(airnet.MAP_PLATE) - 1) * (len(airnet.MAP_RPM) - 1))

    def test_the_score_is_by_the_plate(self):
        y = np.full((len(self.X), 1), 10.0)
        s = airnet.score(airnet.Line(self.X, y), self.X, y)
        self.assertEqual(s["all"][0], len(self.X))
        self.assertEqual(s["idle"][0] + s["part throttle"][0] + s["open"][0], len(self.X))
        self.assertLess(s["all"][2], 1e-6)


class Kept(unittest.TestCase):
    """lab/air-net.json, as `airnet.py fit --write` left it."""

    @classmethod
    def setUpClass(cls):
        cls.air = airnet.Air.kept()

    def test_what_it_is(self):
        self.assertEqual(self.air.net.sizes, airnet.SIZES)
        self.assertEqual(self.air.numbers, 41)

    def test_the_idle_and_the_rise_with_the_plate(self):
        idle = self.air.predict(np.array([[1.74, 800.0, 20.0]]))[0, 0]
        self.assertTrue(2.4 < idle < 3.1, idle)
        by_plate = [self.air.predict(np.array([[p, 2500.0, 20.0]]))[0, 0] for p in (2, 5, 10, 20, 40)]
        self.assertEqual(by_plate, sorted(by_plate))
        self.assertTrue(30 < by_plate[-1] < 45, by_plate)             # 2 l at 2,500 rpm draws some 40 g/s

    def test_outside_what_it_was_shown_it_is_asked_at_the_edge(self):
        hot = np.array([[2.0, 800.0, 80.0]])
        self.assertFalse(self.air.inside(hot)[0])
        at_edge = np.array([[2.0, 800.0, self.air.high[2]]])
        self.assertTrue(self.air.inside(at_edge)[0])
        self.assertEqual(self.air.predict(hot)[0, 0], self.air.predict(at_edge)[0, 0])

    def test_it_holds_on_a_capture_it_never_saw(self):
        """`129`, the smallest of the test's four, with its full-throttle
        pulls; how the rivals do there is `fit`'s to show."""
        self.assertIn(129, airnet.TEST)
        with tempfile.TemporaryDirectory() as d:
            X, y, _ = airnet.rows_of([129], d)
        s = airnet.score(self.air, X, y)
        self.assertGreater(s["all"][0], 3000)
        self.assertLess(s["all"][2], 3.5)
        self.assertLess(s["open"][2], 4.0)


if __name__ == "__main__":
    unittest.main()
