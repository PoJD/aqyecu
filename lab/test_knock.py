"""knock.py: the knock at full throttle as a rate -- the line found again in
counts made up, its limit turned round, the fuel's one step and the retard
read on the crank; the kept file as it was frozen."""
import io
import json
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
    import knock
    import pulls

#: The made-up engine: each cylinder's knocks a second at the centre, and
#: what a 1,000 rpm, a degree of spark and 10 degC of intake air multiply it by.
LEVEL = (0.01, 0.08, 0.04, 0.002)
BY = (0.6, 1.5, 2.0)


def _rows(seconds=40000, captures=10, seed=0):
    rng = np.random.default_rng(seed)
    n = int(seconds / pulls.ROW_S)
    rpm = rng.uniform(3800, 6000, n)
    spark = 22.0 + (rpm - 5000.0) / 400.0 + rng.normal(0, 1.5, n)
    intake = rng.uniform(5, 30, n)
    cap = rng.integers(0, captures, n).astype(np.float64)
    x = (np.stack([rpm, spark, intake, np.full(n, knock.CENTRE[3]), np.full(n, knock.CENTRE[4])], axis=1) - knock.CENTRE) / knock.SCALE
    parts = {"x": [], "cyl": [], "k": [], "capture": [], "pull": []}
    for i in range(4):
        rate = LEVEL[i] * BY[0] ** x[:, 0] * BY[1] ** x[:, 1] * BY[2] ** x[:, 2]
        parts["x"].append(x)
        parts["cyl"].append(np.full(n, i))
        parts["k"].append(rng.poisson(rate * pulls.ROW_S).astype(np.float64))
        parts["capture"].append(cap)
        parts["pull"].append(np.zeros(n))
    return dict({k: np.concatenate(v) for k, v in parts.items()}, s=pulls.ROW_S)


@unittest.skipIf(np is None, "numpy is not installed")
class Models(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = _rows()
        cls.line = knock.Line().fit(cls.r)

    def test_the_line_finds_what_was_planted(self):
        w = self.line.w
        for i in range(3):
            self.assertAlmostEqual(math.exp(w[i]), LEVEL[i], delta=0.25 * LEVEL[i])
        for j in range(3):
            self.assertAlmostEqual(math.exp(w[4 + j]), BY[j], delta=0.12 * BY[j])
        self.assertEqual(self.line.slope(3), 0.0)            # the fuel is no part of the kept line

    def test_the_line_knows_more_than_a_rate_a_cylinder(self):
        rate, base = knock.left_out(self.r, knock.Line)
        self.assertGreater(float(np.mean(knock.likelihood(self.r, rate) - knock.likelihood(self.r, base))), 0.0)
        self.assertGreater(knock.gain(self.r, self.line, knock.Rate().fit(self.r)), 0.0)

    def test_a_cylinder_that_never_knocked_is_not_foretold_never_to(self):
        r = knock.take(self.r, self.r["cyl"] != 1)
        r["k"] = np.where(r["cyl"] == 3, 0.0, r["k"])
        self.assertGreater(knock.Rate().fit(r).rate[3], 0.0)
        self.assertGreater(knock.Line().fit(r).predict(knock.condition(5000, 22, 15))[3], 0.0)

    def test_the_table_and_the_network_are_rates(self):
        small = knock.take(self.r, np.arange(len(self.r["k"])) % 20 == 0)
        for model in (knock.Table().fit(small), knock.Network(passes=3).fit(small)):
            rate = model.predict(small)
            self.assertTrue((rate > 0).all() and np.isfinite(rate).all())

    def test_a_cylinders_own_slope_is_another_line(self):
        own = knock.Line(own=(0,)).fit(self.r)
        self.assertEqual(len(own.w), 4 + 3 + 4)
        self.assertLess(np.abs(own.w[7:]).max(), 0.5)        # none was planted
        again = knock.Line.from_json(json.loads(json.dumps(own.to_json())))
        self.assertTrue(np.allclose(again.predict(self.r), own.predict(self.r), rtol=1e-4))

    def test_the_doubt_is_fits_on_the_captures_drawn_anew(self):
        w = knock.doubt(self.r, knock.Line, draws=6)
        self.assertEqual(w.shape, (6, 7))
        self.assertGreater(w[:, 5].std(), 0.0)


@unittest.skipIf(np is None, "numpy is not installed")
class Answers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = _rows()
        line = knock.Line().fit(r)
        draws = knock.doubt(r, knock.Line, draws=8)
        cls.kept = knock.Kept({"line": line.to_json(), "draws": [list(map(float, w)) for w in draws],
                               "spans": [list(s) for s in knock.spans(r)],
                               "carried": [list(c) for c in knock.carried(r)]})

    def test_the_limit_is_the_line_turned_round(self):
        k = self.kept
        spark, low, high = k.spark_at(5000.0, 15.0)
        self.assertAlmostEqual(float(k.line.predict(knock.condition(5000.0, spark, 15.0)).sum()) * 10, knock.LIMIT, places=6)
        self.assertLess(low, spark)
        self.assertLess(spark, high)
        want = 22.0 + math.log(knock.LIMIT / 10 / sum(LEVEL)) / math.log(BY[1])
        self.assertAlmostEqual(spark, want, delta=0.6)

    def test_warm_air_takes_the_spark_back_and_a_cylinder_has_a_limit_of_its_own(self):
        k = self.kept
        self.assertLess(k.spark_at(5000.0, 25.0)[0], k.spark_at(5000.0, 15.0)[0] - 1.0)
        own = [k.spark_at(5000.0, 15.0, cylinder=c)[0] for c in knock.CYLINDERS]
        self.assertEqual(int(np.argmin(own)), 1)             # cylinder 2 was made the one that knocks first
        self.assertGreater(min(own), k.spark_at(5000.0, 15.0)[0])
        self.assertAlmostEqual(own[2] - own[1], math.log(LEVEL[1] / LEVEL[2]) / math.log(BY[1]), delta=0.7)

    def test_what_the_rows_do_not_hold_is_named(self):
        k = self.kept
        self.assertEqual(k.outside(5000.0, 22.0, 15.0), [])
        self.assertIn("the engine speed", k.outside(7500.0, 30.0, 15.0))
        self.assertIn("the intake air", k.outside(5000.0, 22.0, 45.0))
        self.assertTrue(any("carried" in what for what in k.outside(5000.0, 35.0, 15.0)))

    def test_a_knocks_cost_by_the_controls_own_steps(self):
        self.assertAlmostEqual(knock.retard_area(5500.0), 0.75 * knock.GIVE_S * 10)      # 3.0 degCA in four steps
        self.assertAlmostEqual(knock.retard_area(4500.0), 0.75 * knock.GIVE_S * 21)      # 4.5 in six


def _pull_rows(seed=0):
    """`pull.rows()`' columns for 2,000 rows at full throttle in two
    stretches of captures, 1 and 2 quieter in the second by 5 %."""
    rng = np.random.default_rng(seed)
    n = 2000
    t = {"capture": np.repeat(np.arange(100, 120), n // 20).astype(np.float64), "rpm": rng.uniform(4000, 5800, n),
         "spark_all": rng.normal(22, 1.5, n), "intake": rng.uniform(5, 25, n)}
    after = t["capture"] > knock.LAST_BEFORE
    for c in knock.CYLINDERS:
        level = 8.0 * np.exp(0.035 * (t["spark_all"] - 22.0) + 0.0002 * (t["rpm"] - 5000) + rng.normal(0, 0.02, n))
        t[f"level{c}"] = level * np.where(after & np.isin(c, knock.STEPPED), 0.95, 1.0)
        t[f"knock{c}"] = np.zeros(n)
        t[f"retard{c}"] = np.zeros(n)
        t[f"seen{c}"] = np.ones(n)
        t[f"rough{c}"] = rng.normal(0, 0.3, n)
    t["knock2"][:40] = 1.0
    t["knock2"][-2:] = 1.0
    return t


@unittest.skipIf(np is None, "numpy is not installed")
class Fuel(unittest.TestCase):
    def test_the_step_is_read_on_the_knocks_and_on_the_sensors_level(self):
        t = _pull_rows()
        out = io.StringIO()
        found = knock.fuel_step(t, out=out)
        self.assertEqual(found["knocks"][2][:2], (40, 2))
        ratio, low, high = found["knocks"][2][2:]
        self.assertTrue(low < ratio < high)
        self.assertLess(high, 1.0)                           # a quarter of the rate: told
        self.assertTrue(found["knocks"][3][3] < 1.0 < found["knocks"][3][4])      # none either side: nothing told
        for c in knock.STEPPED:
            est, err, deg, _ = found["level"][c]
            self.assertAlmostEqual(est, math.log(0.95), delta=3 * err + 0.005)
            self.assertAlmostEqual(deg, math.log(0.95) / 0.035, delta=0.5)        # as a degree and a half later
        self.assertIn("as 1.", out.getvalue())

    def test_the_level_rises_with_the_spark(self):
        by = knock.level_by_spark(_pull_rows())
        for c in knock.CYLINDERS:
            self.assertAlmostEqual(by[c], 0.035, delta=0.004)


@unittest.skipIf(np is None, "numpy is not installed")
class Rough(unittest.TestCase):
    def test_a_retard_planted_on_one_cylinder_is_found_on_it(self):
        t = _pull_rows(seed=1)
        rng = np.random.default_rng(2)
        t["retard2"] = np.where(rng.random(len(t["rpm"])) < 0.3, 3.0, 0.0)
        t["rough2"] = t["rough2"] + 0.2 * t["retard2"]
        t["rough1"] = t["rough1"] - 0.1 * t["retard2"]
        B, err, n, held = knock.rough_by_retard(t, draws=40)
        self.assertEqual(n, len(t["rpm"]))
        self.assertAlmostEqual(B[1, 1], 0.2, delta=0.03)
        self.assertAlmostEqual(B[1, 0], -0.1, delta=0.03)
        self.assertLess(abs(B[1, 2]), 0.03)
        self.assertGreater(held[1], 400)
        self.assertEqual(held[0], 0)
        self.assertLess(err[1, 1], 0.03)


@unittest.skipIf(np is None, "numpy is not installed")
class KeptFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(knock.KEPT) as f:
            cls.d = json.load(f)
        cls.kept = knock.Kept(cls.d)

    def test_it_is_the_teaching_named(self):
        d = self.d
        self.assertEqual((tuple(d["taught"]), tuple(d["held"])), (knock.TAUGHT, knock.HELD))
        self.assertEqual(tuple(d["line"]["use"]), knock.USE)
        self.assertEqual(len(d["line"]["w"]), 7)
        self.assertEqual(len(d["draws"]), knock.DRAWS)
        self.assertEqual(sum(d["knocks"]), 35)

    def test_cylinder_2_knocks_first_then_3_then_1_and_4_last(self):
        own = [self.kept.spark_at(5000.0, 15.0, cylinder=c)[0] for c in knock.CYLINDERS]
        self.assertEqual([knock.CYLINDERS[i] for i in np.argsort(own)], [2, 3, 1, 4])

    def test_a_degree_and_warm_air_bring_knocks_in_nine_of_ten_fits(self):
        w = np.array(self.d["draws"])
        for col in (5, 6):                                   # the spark's slope, the intake air's
            self.assertGreater(float(np.percentile(w[:, col], 5)), 0.0)
        self.assertLess(float(np.percentile(w[:, 4], 5)), 0.0)                   # the engine speed's: its sign is not held
        self.assertGreater(float(np.percentile(w[:, 4], 95)), 0.0)

    def test_the_top_is_said_not_to_be_held(self):
        out = io.StringIO()
        rate, low, high, outside = knock.ask(6200.0, 31.25, 10.0, out=out)
        self.assertTrue(outside)
        self.assertIn("NOT HELD", out.getvalue())
        self.assertTrue((low <= rate).all() and (rate <= high).all())
        out = io.StringIO()
        self.assertEqual(knock.ask(5000.0, 22.0, 15.0, out=out)[3], [])

    def test_the_limits_table(self):
        out = io.StringIO()
        found = knock.limit(out=out)
        self.assertEqual(len(found), len(knock.EDGES))
        mid = next(row for row in found if row["rpm"] == 5000.0)
        self.assertFalse(mid[15.0][3])                       # 5,000 rpm in air of 15 C: held
        self.assertTrue(found[-1][15.0][3])                  # 6,500 rpm: a guess, and marked
        self.assertLess(mid[25.0][0], mid[5.0][0])


if __name__ == "__main__":
    unittest.main()
