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


class WithTheIntakeAir(unittest.TestCase):
    """The rival with the network's three inputs (the audit's A019.1)."""

    def setUp(self):
        rng = np.random.default_rng(2)
        self.X = np.column_stack([rng.uniform(1, 90, 6000), rng.uniform(800, 5000, 6000), rng.uniform(5, 40, 6000)])
        self.cells = airnet.Map(self.X, np.ones((6000, 1)))._cell(self.X)

    def test_it_finds_the_slope_a_map_cannot_have(self):
        level = (self.cells[0] * 20 + self.cells[1]) / 100.0                    # a level a cell, no slope inside one
        y = np.exp(level - 0.004 * self.X[:, 2]).reshape(-1, 1)
        got = airnet.MapIntake(self.X, y)
        self.assertAlmostEqual(got.slope, -0.004, places=5)
        self.assertEqual(got.numbers, airnet.Map(self.X, y).numbers + 1)
        self.assertLess(airnet.missed(got, self.X, y).max(), 1e-6)
        self.assertGreater(np.median(airnet.missed(airnet.Map(self.X, y), self.X, y)), 1.0)

    def test_with_no_slope_in_the_rows_it_is_the_map(self):
        y = np.exp((self.cells[0] * 20 + self.cells[1]) / 100.0).reshape(-1, 1)
        hot = self.X + np.array([0.0, 0.0, 30.0])
        np.testing.assert_allclose(airnet.MapIntake(self.X, y).predict(hot), airnet.Map(self.X, y).predict(hot), rtol=1e-9)


class BetweenThePoints(unittest.TestCase):
    """The map read as the ECU reads one: the rival named after the new
    captures' score was read (the audit's A019.1)."""

    def setUp(self):
        rng = np.random.default_rng(3)
        self.X = np.column_stack([rng.uniform(1, 90, 8000), rng.uniform(800, 5000, 8000), rng.uniform(5, 40, 8000)])
        # a surface that is straight between the breakpoints along both axes, and a slope by the intake air
        plate, rpm = np.log(1.0 + airnet.MAP_PLATE), airnet.MAP_RPM / 4000.0
        self.points = plate[:, None] + rpm[None, :] + 0.3 * plate[:, None] * rpm[None, :]
        self.y = self.surface(self.X)

    def surface(self, X):
        i, j = airnet.Map._cell(None, X)
        u = (X[:, 0] - airnet.MAP_PLATE[i]) / (airnet.MAP_PLATE[i + 1] - airnet.MAP_PLATE[i])
        v = (X[:, 1] - airnet.MAP_RPM[j]) / (airnet.MAP_RPM[j + 1] - airnet.MAP_RPM[j])
        p = self.points
        level = ((1 - u) * (1 - v) * p[i, j] + u * (1 - v) * p[i + 1, j] + (1 - u) * v * p[i, j + 1] + u * v * p[i + 1, j + 1])
        return np.exp(level - 0.0032 * X[:, 2]).reshape(-1, 1)

    def test_it_finds_a_surface_of_lines_the_cells_cannot(self):
        got = airnet.MapLines(self.X, self.y)
        self.assertAlmostEqual(got.slope, -0.0032, places=4)
        self.assertLess(np.median(airnet.missed(got, self.X, self.y)), 0.05)
        self.assertGreater(np.median(airnet.missed(airnet.MapIntake(self.X, self.y), self.X, self.y)),
                           20 * np.median(airnet.missed(got, self.X, self.y)))

    def test_inside_a_cell_it_answers_the_line_and_the_cells_one_value(self):
        got, cells = airnet.MapLines(self.X, self.y), airnet.MapIntake(self.X, self.y)
        ask = np.array([[2.05, 1000.0, 20.0], [2.45, 1000.0, 20.0]])              # one cell of the idle, 0.4 deg apart
        self.assertAlmostEqual(float(cells.predict(ask)[0, 0]), float(cells.predict(ask)[1, 0]))
        truth = self.surface(ask)
        np.testing.assert_allclose(got.predict(ask), truth, rtol=5e-3)
        self.assertGreater(truth[1, 0] / truth[0, 0], 1.05)

    def test_a_point_no_row_reaches_takes_its_neighbours_and_is_not_counted(self):
        low = self.X[:, 0] < 40.0
        got = airnet.MapLines(self.X[low], self.y[low])
        self.assertLess(got.numbers, airnet.MapLines(self.X, self.y).numbers)
        far = got.predict(np.array([[85.0, 2000.0, 20.0], [45.0, 2000.0, 20.0]]))
        self.assertTrue(np.all(np.isfinite(far)))
        self.assertAlmostEqual(float(far[0, 0] / far[1, 0]), 1.0, delta=0.25)

    def test_it_is_no_part_of_the_rule_written_first(self):
        """`rivals()` is what rule A1 was written on; this one came after."""
        import inspect
        self.assertNotIn("MapLines", inspect.getsource(airnet.rivals))
        self.assertIn("MapLines", inspect.getsource(airnet.later_rivals))


class Held(unittest.TestCase):
    """Capture by capture: who has a voice, and what is counted."""

    class Says:
        def __init__(self, name, factor):
            self.name, self.factor = name, factor

        def predict(self, X):
            return self.factor * X[:, :1]

    def test_every_capture_one_voice_and_a_sparse_one_none(self):
        air = airnet.Air(airnet.Air.kept().net, [0, 0, 0], [100, 9000, 30])
        air.predict = lambda X: 1.02 * X[:, :1]                                # 2 % over everywhere
        rival = self.Says("a rival", 1.05)
        rows = {7: 5000, 8: 200, 9: 40}

        def rows_of(captures, where=None):
            n = rows[captures[0]]
            X = np.column_stack([np.full(n, 2.0), np.full(n, 800.0), np.r_[np.full(n // 2, 20.0), np.full(n - n // 2, 50.0)]])
            return X, X[:, :1].copy(), np.full(n, captures[0])

        was, airnet.rows_of = airnet.rows_of, rows_of
        try:
            with open(os.devnull, "w") as quiet:
                got = airnet.held([7, 8, 9], out=quiet, models=[rival, air])
        finally:
            airnet.rows_of = was
        self.assertEqual(got["by_capture"][7]["idle"]["inside"][air.name][0], 2500)       # the hot half is outside
        self.assertEqual(got["by_capture"][7]["idle"]["outside"][air.name][0], 2500)
        self.assertEqual(got["lower_on"]["idle"]["a rival"], [2, 2])                     # 9 has 40 rows: no voice
        self.assertAlmostEqual(got["equal"]["idle"][air.name], 2.0, places=6)
        self.assertEqual(got["pooled"]["all"][air.name][0], 5240)
        self.assertEqual(got["lower_on"]["open"]["a rival"], [0, 0])


class Counted(unittest.TestCase):
    def test_the_rows_kept_are_the_rows_balanced(self):
        rng = np.random.default_rng(3)
        X = np.column_stack([rng.uniform(1, 90, 3000), rng.uniform(800, 5000, 3000), np.full(3000, 20.0)])
        keep = airnet.drawn(X, most=5)
        Xb, _ = airnet.balanced(X, np.ones((3000, 1)), most=5)
        np.testing.assert_array_equal(X[keep], Xb)

    def test_the_kept_file_says_who_gave_a_row(self):
        """Fifteen captures could have been learnt from and eleven were: on
        four the engine never ran (the audit's A019.1)."""
        import json
        with open(airnet.KEPT, encoding="utf-8") as fh:
            d = json.load(fh)
        self.assertEqual(sorted(d["learnt_from"] + d["no_rows"]), airnet.candidates())
        self.assertEqual(d["no_rows"], [117, 118, 131, 133])
        by = d["rows"]["by_capture"]
        self.assertTrue(all(by[str(n)]["balanced"] == 0 for n in d["no_rows"]))
        self.assertTrue(all(by[str(n)]["balanced"] > 0 for n in d["learnt_from"]))
        self.assertEqual(sum(g["balanced"] for g in by.values()), d["rows"]["learnt"])
        self.assertEqual(sum(g["every"] for g in by.values()), d["rows"]["steady"])
        self.assertEqual(sum(g["every"] for g in d["rows"]["tested_by_capture"].values()), d["rows"]["tested"])
        self.assertFalse(set(d["learnt_from"]) & set(d["tested_on"]))
        self.assertIn("a map with the intake air", d["score"])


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
