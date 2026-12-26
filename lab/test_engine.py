"""`engine.py`: what the model is fed, how a free run goes, how it is
judged -- and the kept model held to a capture it never saw."""
import io
import json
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
import engine  # noqa: E402
import gru  # noqa: E402
import series  # noqa: E402

N = len(engine.ORDERS) + len(engine.GIVEN)


def _series(n=900, rpm=800.0, closed=None, **more):
    """A series of `n` passes of a standing idle; a column not named is
    plain."""
    s = {"t": np.arange(n) * engine.PASS_S, "heard": np.ones(n, bool), "rpm_heard": np.ones(n, bool),
         "air_heard": np.ones(n, bool), "rpm": np.full(n, 1.0) * rpm, "air": np.full(n, 2.8), "plate": np.full(n, 1.74),
         "spark": np.full(n, 6.0), "lam": np.zeros(n), "loop": np.ones(n), "cut": np.zeros(n), "kmh": np.zeros(n),
         "coolant": np.full(n, 90.0), "intake": np.full(n, 20.0), "supply": np.full(n, 13.6), "ac": np.zeros(n),
         "closed": np.zeros(n, bool) if closed is None else np.asarray(closed, bool)}
    s.update({k: np.asarray(v) for k, v in more.items()})
    return s


def _still(width=4):
    """A model whose cell and answers are all noughts: the air is step 2's,
    the speed stays as given."""
    cell = gru.Cell(np.zeros((3 * width, 2 + N)), np.zeros((3 * width, width)), np.zeros(3 * width), np.zeros(3 * width))
    return engine.Engine(cell, np.zeros((2, width)), np.zeros(2), np.zeros(N), np.ones(N), np.full(N, -1e9), np.full(N, 1e9),
                         np.zeros(2), np.ones(2), airnet.Air.kept())


class Columns(unittest.TestCase):
    def test_the_orders_are_this_pass_and_the_rest_the_next(self):
        n = 700
        c = engine.columns(_series(n, spark=np.arange(n, dtype=float), plate=1.0 + np.arange(n) * 0.01))
        self.assertEqual(c["x"].shape, (n - 1, N))
        self.assertEqual(c["y"].shape, (n, 2))
        self.assertEqual(float(c["x"][10, engine.ORDERS.index("spark")]), 10.0)
        self.assertAlmostEqual(float(c["x"][10, len(engine.ORDERS) + engine.GIVEN.index("plate")]), 1.11)
        self.assertAlmostEqual(float(c["steady"][10, 0]), 1.11)
        self.assertAlmostEqual(float(c["y"][10, 1]), np.log(800.0))

    def test_the_speed_is_asked_only_with_the_driveline_open_and_heard(self):
        closed = np.zeros(700, bool)
        closed[100:200] = True
        heard = np.ones(700, bool)
        heard[300] = False
        c = engine.columns(_series(700, closed=closed, rpm_heard=heard))
        self.assertFalse(c["asked"][100:200, 1].any() or c["asked"][300, 1])
        self.assertTrue(c["asked"][:100, 1].all() and c["asked"][:, 0].all())

    def test_the_kinds(self):
        kmh = np.zeros(700)
        kmh[200:] = 30.0
        rpm = np.full(700, 800.0)
        rpm[100:] = 2000.0
        ac = np.zeros(700)
        ac[600:] = 1
        k = engine.columns(_series(700, kmh=kmh, rpm=rpm, ac=ac))["kind"]
        self.assertEqual([list(k[50]), list(k[150]), list(k[250]), list(k[650])],
                         [[True, True, False], [True, False, False], [False, False, False], [False, False, True]])

    def test_windows(self):
        w = engine.windows([engine.columns(_series(1000))], 300, 300)
        self.assertEqual((w["y"].shape, w["x"].shape, w["steady"].shape), ((3, 301, 2), (3, 300, N), (3, 300, 2)))


class Run(unittest.TestCase):
    def setUp(self):
        self.model = _still()

    def test_shown_the_measured_speed_first_then_its_own(self):
        rpm = np.full(700, 800.0)
        rpm[300:] = 1200.0                                  # the car's speed steps; a model that never moves cannot follow
        w = engine.windows([engine.columns(_series(700, rpm=rpm))], 600, 600)
        got = np.exp(self.model.run(w, free_from=100))
        self.assertTrue(np.allclose(got[0, :, 1], 800.0))
        self.assertTrue(np.allclose(np.exp(self.model.run(w, free_from=400))[0, 350:, 1], 1200.0))

    def test_the_road_gives_the_speed_while_the_driveline_is_closed(self):
        rpm = np.full(700, 800.0)
        rpm[300:400] = 2000.0
        closed = np.zeros(700, bool)
        closed[300:400] = True
        w = engine.windows([engine.columns(_series(700, rpm=rpm, closed=closed))], 600, 600)
        got = np.exp(self.model.run(w, free_from=100))[0, :, 1]
        self.assertTrue(np.allclose(got[:299], 800.0))
        self.assertTrue(np.allclose(got[300:], 2000.0))     # taken from the road, and kept once it lets go

    def test_the_air_is_step_twos_where_the_memory_adds_nothing(self):
        w = engine.windows([engine.columns(_series(700, plate=np.full(700, 12.0), rpm=2500.0))], 600, 600)
        got = np.exp(self.model.run(w))[0, :, 0]
        self.assertTrue(np.allclose(got, airnet.Air.kept().predict([[12.0, 2500.0, 20.0]])[0, 0]))

    def test_kept_and_read_again(self):
        rng = np.random.default_rng(1)
        cell = gru.Cell(rng.normal(size=(12, 2 + N)), rng.normal(size=(12, 4)), rng.normal(size=12), rng.normal(size=12))
        model = engine.Engine(cell, rng.normal(size=(2, 4)) * 0.01, rng.normal(size=2) * 0.001, rng.normal(size=N),
                              1.0 + rng.random(N), np.full(N, -5.0), np.full(N, 50.0), [1.0, 6.7], [0.8, 0.4], airnet.Air.kept())
        again = engine.Engine.from_json(model.to_json())
        w = engine.windows([engine.columns(_series(700))], 300, 300)
        self.assertLess(float(np.abs(model.run(w) - again.run(w)).max()), 1e-3)
        self.assertEqual(model.weights(), 12 * (2 + N) + 12 * 4 + 24 + 8 + 2)

    def test_an_input_outside_what_was_shown_is_held_to_it(self):
        model = _still()
        model.high = np.full(N, 50.0)
        x = np.full((2, N), 10.0)
        x[1, 3] = 99.0
        self.assertEqual(list(model.inside(x)), [True, False])


class AgainstTorch(unittest.TestCase):
    def test_the_model_handed_over_is_the_one_taught(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch is not installed")
        import teach
        torch.manual_seed(4)
        rng = np.random.default_rng(4)
        rpm = 800.0 * np.exp(np.cumsum(rng.normal(size=700)) * 0.002)
        cols = [engine.columns(_series(700, rpm=rpm, plate=1.5 + rng.random(700), spark=6.0 + rng.normal(size=700),
                                       coolant=85.0 + rng.random(700), supply=13.5 + rng.random(700) * 0.1,
                                       lam=rng.normal(size=700), intake=20.0 + rng.random(700),
                                       kmh=rng.random(700), loop=rng.integers(0, 2, 700), cut=rng.integers(0, 2, 700),
                                       closed=rng.integers(0, 2, 700).astype(bool)))]
        scales = engine.scales_of(cols)
        module = teach.Module(N, scales, airnet.Air.kept(), width=6)
        torch.nn.init.normal_(module.head.weight, std=0.3)
        w = engine.windows(cols, 300, 300)
        with torch.no_grad():
            theirs = module.run(*teach.tensors(w, scales)[:4], 50).numpy()
        ours = teach.export(module, scales, airnet.Air.kept()).run(w, 50)
        self.assertLess(float(np.abs(theirs - ours).max()), 1e-4)
        self.assertGreater(float(np.abs(ours[:, :, 1] - w["y"][:, 1:, 1]).max()), 1e-3)     # and it does answer


class Judge(unittest.TestCase):
    def test_a_miss_by_how_long_ago_the_speed_was_given(self):
        n = engine.WARM + 1000
        rpm = np.full(n + 2, 800.0)
        rpm[engine.WARM + 300:] = 800.0 * np.exp(0.05)      # the car's speed 5 % up from 3 s into the free run
        w = engine.windows([engine.columns(_series(n + 2, rpm=rpm))], n, n)
        got = engine.judge(_still(), w)
        self.assertEqual(got[("speed", "calm", 0)][:2], (0.0, 0.0))
        self.assertEqual(got[("speed", "calm", 100)][2], 400)
        self.assertAlmostEqual(got[("speed", "calm", 500)][0], 5.0, places=6)
        self.assertEqual(got[("speed", "lively", 0)][2], 0)

    def test_the_count_starts_again_when_the_road_gives_the_speed(self):
        n = engine.WARM + 1000
        closed = np.zeros(n + 2, bool)
        closed[engine.WARM + 500:engine.WARM + 600] = True
        w = engine.windows([engine.columns(_series(n + 2, closed=closed))], n, n)
        got = engine.judge(_still(), w)
        self.assertEqual(got[("speed", "calm", 500)][2], 0)             # never five seconds free on end
        self.assertEqual(got[("speed", "calm", 100)][2], 400 + 300)

    def test_the_compressors_passes_apart(self):
        n = engine.WARM + 1000
        ac = np.zeros(n + 2)
        ac[engine.WARM + 500:] = 1
        w = engine.windows([engine.columns(_series(n + 2, ac=ac))], n, n)
        got = engine.judge(engine.Nothing(), w)
        self.assertEqual((got[("air", "standing")][2], got[("air", "standing A/C")][2]), (499, 501))

    def test_a_score_kept_and_read_again(self):
        n = engine.WARM + 1000
        w = engine.windows([engine.columns(_series(n + 2))], n, n)
        got = engine.judge(engine.Nothing(), w)
        self.assertEqual(engine.from_rows(engine.as_rows(got)), got)

    def test_the_memory_wiped(self):
        model = _still()
        w = engine.windows([engine.columns(_series(700))], 600, 600)
        self.assertTrue(np.allclose(engine.Forgetful(model).run(w), model.run(w)))     # nothing to forget in a still cell

    def test_nothing_changes(self):
        n = engine.WARM + 300
        air = np.full(n + 2, 2.8)
        air[engine.WARM + 100:] = 5.6
        w = engine.windows([engine.columns(_series(n + 2, air=air))], n, n)
        got = np.exp(engine.Nothing().run(w))
        self.assertTrue(np.allclose(got[0, :, 0], 2.8) and np.allclose(got[0, :, 1], 800.0))


class ALine(unittest.TestCase):
    def test_it_finds_a_line_and_runs_it_free(self):
        n = 3000
        rng = np.random.default_rng(2)
        plate = 2.0 + rng.random(n)
        rpm = np.empty(n)
        rpm[0] = 800.0
        for k in range(1, n):                               # the speed's logarithm climbs with the plate's own
            rpm[k] = rpm[k - 1] * np.exp(1e-4 * (np.log(plate[k]) - 0.9))
        cols = [engine.columns(_series(n, plate=plate, rpm=rpm, air=plate * 2.0))]
        line = engine.Line(cols, engine.scales_of(cols))
        w = engine.windows(cols, 1000, 1000)
        got = line.run(w)
        self.assertLess(float(np.abs(got[:, :, 1] - w["y"][:, 1:, 1]).max()), 1e-6)


class Nudge(unittest.TestCase):
    def test_the_input_is_moved_from_its_pass_on_and_the_plate_in_all_three_places(self):
        model = _still()
        w = engine.windows([engine.columns(_series(engine.WARM + 402))], engine.WARM + 400, 400)
        more = engine.nudge(model, w, "plate", 5.0, at=engine.WARM + 200)
        self.assertTrue(np.allclose(more[0, :engine.WARM + 200], 0.0))
        self.assertGreater(float(more[0, engine.WARM + 250, 0]), 20.0)  # step 2's air follows the plate; the speed has no cell
        self.assertTrue(np.allclose(more[0, :, 1], 0.0))
        self.assertTrue(np.allclose(engine.nudge(model, w, "spark", 3.0), 0.0))

    def test_the_calm_idles(self):
        kmh = np.zeros(2 * 1101)
        kmh[1101:] = 40.0
        w = engine.windows([engine.columns(_series(2 * 1101, kmh=kmh))], 1100, 1100)
        self.assertEqual(list(engine.calm_idle(w)), [0])

    def test_the_twin_says_up(self):
        self.assertTrue(5.0 < engine.twin_says(8.0, 3.0) < 60.0)
        self.assertLess(engine.twin_says(8.0, -3.0), 0.0)


class Kept(unittest.TestCase):
    """lab/engine-net.json, as `teach.py --write` left it, on `129`: the
    smallest of the four captures it never saw."""

    @classmethod
    def setUpClass(cls):
        cls.model = engine.Engine.kept()
        with open(engine.KEPT, encoding="utf-8") as fh:
            cls.kept = json.load(fh)
        with tempfile.TemporaryDirectory() as d:
            cls.cols = engine.of([129], d)
        cls.w = engine.windows(cls.cols, engine.WARM + engine.FREE, engine.FREE)
        cls.score = engine.judge(cls.model, cls.w)

    def test_what_it_is(self):
        self.assertEqual((self.model.cell.width, self.model.weights()), (engine.WIDTH, 4578))
        self.assertEqual(self.kept["weights"], 4578)
        self.assertLess(os.path.getsize(engine.KEPT), 100_000)
        self.assertEqual(self.kept["learnt_from"], engine.learnt_from())
        self.assertFalse(set(self.kept["learnt_from"]) & set(self.kept["tested_on"]))
        self.assertIn(129, self.kept["tested_on"])
        self.assertEqual(set(self.kept["score"]), {"nothing changes", "a line", "step 2's network, the measured speed",
                                                   "the cell, taught running free", "the cell, taught one pass ahead"})

    def test_the_overruns_fuel_cut_is_the_roads(self):
        cut = np.concatenate([c["x"][:, engine.ORDERS.index("cut")] > 0.5 for c in self.cols])
        closed = np.concatenate([c["closed"][:-1] for c in self.cols])
        self.assertTrue(0.01 < cut.mean() < 0.2, cut.mean())
        self.assertGreater(closed[cut].mean(), 0.9)         # the wheels turn the engine while it is cut

    def test_it_holds_through_free_runs_of_thirty_seconds(self):
        still = engine.judge(engine.Nothing(), self.w)
        self.assertGreater(len(self.w["y"]), 15)
        self.assertLess(self.score[("air", "moving")][0], 3.5)
        self.assertLess(self.score[("air", "moving")][0], 0.2 * still[("air", "moving")][0])
        self.assertLess(self.score[("speed", "calm", 500)][0], 1.5)                 # the idle held for 30 s, no drift
        self.assertGreater(self.score[("speed", "lively", 0)][2], 1000)
        self.assertLess(self.score[("speed", "lively", 0)][0], 0.6 * still[("speed", "lively", 0)][0])
        self.assertLess(self.score[("speed", "lively", 100)][0], 0.6 * still[("speed", "lively", 100)][0])

    def test_it_is_the_memory_that_holds_the_idle(self):
        wiped = engine.judge(engine.Forgetful(self.model), self.w)
        self.assertGreater(wiped[("speed", "calm", 500)][0], 10 * self.score[("speed", "calm", 500)][0])

    def test_it_reads_the_regulator_backwards(self):
        """Known, and said in `lab/README.md`, *Step 3*: an earlier spark
        that nothing answers raises an engine's speed, and this model has
        it fall -- it learnt from an engine whose ECU sets the spark by
        the speed. Step 4's model has it rise (`test_crank.Kept`); this
        one is kept as it was taught, and the test holds it to what the
        README says of it."""
        found = engine.nudges(self.model, captures=[129], out=io.StringIO(),
                              cols=self.cols)
        self.assertLess(found["spark"]["rpm_1s"], -10.0)
        self.assertGreater(found["twin_rpm"], 10.0)
        self.assertLess(found["recorded_deg_per_rpm"], -0.05)
        self.assertLess(self.kept["nudge"]["spark"]["rpm_1s"], -10.0)
        self.assertTrue(4.0 < found["plate"]["air_pct"] < 10.0)                     # the air does follow the plate: step 2's


if __name__ == "__main__":
    unittest.main()
