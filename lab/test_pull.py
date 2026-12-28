"""pull.py: the torque at full throttle learnt on the road -- the scale, its
rivals and a pull let go, on a car made up; the kept file as it was frozen."""
import json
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
    import pull
    import pulls
    import road


def _torque(rpm, intake=15.0):
    """A made-up engine: Nm at full throttle."""
    return 160.0 - 30.0 * ((rpm - 4000.0) / 2000.0) ** 2 - 0.4 * (intake - 15.0)


def _pulls(count=12, gear=3, seed=0, slope=0.0, intake=15.0):
    """`count` pulls of the made-up engine in `gear` from 2,800 rpm, as
    `pulls.gather()` gives them: rows of half a second at full throttle."""
    rng = np.random.default_rng(seed)
    out = {k: [] for k in pulls.COLUMNS}
    k, eff = road.metres(gear), road.moved(gear)
    for p in range(count):
        v, t = 2800.0 / road.RATIOS[gear] / 3.6, 100.0 * p
        air = intake + rng.normal(0, 4)
        while v * 3.6 * road.RATIOS[gear] < 6200.0:
            rpm = v * 3.6 * road.RATIOS[gear]
            a = (_torque(rpm, air) / k - road.MASS * (road.ROAD[0] + road.ROAD[1] * v * v)) / eff - 9.81 * slope
            for name, value in (("capture", 100 + p % 4), ("t", t), ("gear", gear), ("v", v), ("a", a), ("ar", a), ("rpm", rpm),
                                ("throttle", 218), ("wide", 2.0), ("cut", 0.0), ("intake", air), ("said", 0.0)):
                out[name].append(value)
            v += a * pulls.ROW_S
            t += pulls.ROW_S
    n = len(out["t"])
    return {key: np.array(v, dtype=np.float64) if v else np.zeros(n) for key, v in out.items()}


@unittest.skipIf(np is None, "numpy is not installed")
class Road(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real = pulls.gather
        cls.made = _pulls()
        pulls.gather = lambda captures, kept=None: cls.made
        cls.rows = pull.rows([0])

    @classmethod
    def tearDownClass(cls):
        pulls.gather = cls.real

    def test_the_road_weighs_the_engine_it_was_made_with(self):
        t = self.rows
        self.assertLess(np.abs(t["road"] - _torque(t["rpm"], t["intake"])).max(), 1e-6)

    def test_a_pull_is_rows_on_end_in_one_gear(self):
        t = self.rows
        self.assertEqual(len(np.unique(t["pull"])), 12)
        for p in np.unique(t["pull"]):
            self.assertLess(np.diff(t["t"][t["pull"] == p]).max(), pull.NEXT_S)

    def test_a_slope_of_the_road_is_in_every_row_of_its_pull(self):
        made = _pulls(count=2, slope=0.02)
        t = dict(made, road=pull.road_torque(made))
        off = t["road"] - _torque(t["rpm"], t["intake"])
        self.assertTrue((off < -10).all())                   # 2 % uphill reads as an engine some 20 Nm weaker in 3rd

    def test_the_curve_finds_the_engine_and_the_airs_slope(self):
        t = self.rows
        c = pull.Curve().fit(t, t["road"])
        self.assertLess(np.sqrt(np.mean((c.predict(t) - t["road"]) ** 2)), 1.5)
        self.assertAlmostEqual(float(c.w[-1]), -0.4, delta=0.1)

    def test_the_network_learns_it_and_holds_at_the_edge_of_what_it_saw(self):
        t = self.rows
        net = pull.Torque.learn(t, t["road"], seed=0)
        self.assertLess(np.sqrt(np.mean((net.predict(t) - t["road"]) ** 2)), 4.0)
        far = {"rpm": np.array([9000.0, 5000.0]), "intake": np.array([15.0, 15.0])}
        self.assertEqual(net.inside(far).tolist(), [False, True])
        self.assertAlmostEqual(float(net.predict(far)[0]), float(net.predict({"rpm": np.array([t["rpm"].max()]), "intake": np.array([15.0])})[0]), places=6)
        again = pull.Torque.from_json(json.loads(json.dumps(net.to_json())))
        self.assertTrue(np.allclose(again.predict(t), net.predict(t)))

    def test_one_capture_left_out_in_turn(self):
        t = self.rows
        miss = pull.left_out(t, lambda r, y: pull.Curve().fit(r, y))
        self.assertFalse(np.isnan(miss).any())
        self.assertLess(np.abs(miss).mean(), 2.0)

    def test_the_fall_at_the_top_inside_a_pull(self):
        t = self.rows
        falls = pull.top(t, _torque(t["rpm"], t["intake"]))
        self.assertEqual(len(falls), 12)
        for _, _, the_roads, the_models in falls:
            self.assertAlmostEqual(the_roads, the_models, places=6)
            self.assertLess(the_roads, -10.0)

    def test_a_pull_let_go_gains_the_cars_own_speed(self):
        class Engine:
            def predict(self, t):
                return _torque(t["rpm"], t["intake"])
        got = pull.gained(self.rows, Engine(), after=(2.0, 4.0))
        self.assertEqual(len(got), 24)
        for _, _, _, car, model in got:
            self.assertAlmostEqual(model / car, 1.0, delta=0.03)

    def test_a_capture_is_one_voice(self):
        t = self.rows
        f = pull.figures(t, pull.Curve().fit(t, t["road"]))
        self.assertEqual(sorted(f["captures"]), ["100", "101", "102", "103"])
        self.assertEqual(f["pulls"], 12)


@unittest.skipIf(np is None, "numpy is not installed")
class Kept(unittest.TestCase):
    def test_taught_and_held_share_no_capture(self):
        self.assertFalse(set(pull.TAUGHT) & set(pull.HELD))
        self.assertLess(max(pull.TAUGHT), min(pull.HELD))

    def test_the_kept_file_is_the_teaching_named(self):
        with open(pull.KEPT) as f:
            d = json.load(f)
        self.assertEqual((tuple(d["taught"]), tuple(d["held"])), (pull.TAUGHT, pull.HELD))
        self.assertEqual(tuple(d["net"]["sizes"]), pull.SIZES)
        self.assertEqual(sum(np.size(w) for w in d["net"]["W"]) + sum(np.size(b) for b in d["net"]["b"]), 25)

    def test_the_kept_engine_is_an_engine(self):
        net, curve = pull.Torque.kept(), pull.kept_curve()
        t = {"rpm": np.array([3000.0, 4500.0, 6000.0]), "intake": np.array([15.0, 15.0, 15.0])}
        for model in (net, curve):
            nm = model.predict(t)
            self.assertTrue((nm > 90).all() and (nm < 180).all(), nm)
            self.assertLess(nm[2], nm[1] - 20)               # it runs out of breath at the top
        warm = dict(t, intake=np.array([30.0, 30.0, 30.0]))
        self.assertTrue((net.predict(warm) < net.predict(t)).all())


if __name__ == "__main__":
    unittest.main()
