"""`crank.py`: the written law, what the network may say, a free run -- and
the kept model held to a capture it never saw; `desk.py`'s engine."""
import io
import json
import math
import os
import sys
import tempfile
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crank  # noqa: E402
import engine  # noqa: E402
import net as netlib  # noqa: E402
from test_engine import _series  # noqa: E402


def _free(n, plate=1.74, **more):
    """A window of `n` passes of a standing idle, as `engine.windows()` has
    them, and its columns."""
    cols = crank.own(engine.columns(_series(n + 2, plate=np.full(n + 2, 1.0) * plate, **more)))
    return engine.windows([cols], n, n), cols


def _lively(seed=3):
    """A network with weights that are not nought, the range it was shown
    the whole of a drive."""
    rng = np.random.default_rng(seed)
    n = netlib.Net(crank.SIZES)
    n.W = [rng.normal(size=W.shape) for W in n.W]
    n.b = [rng.normal(size=b.shape) for b in n.b]
    n.x_mean, n.x_spread = np.array([math.log(1200.0), 70.0]), np.array([0.4, 25.0])
    q = crank.written()
    return crank.Crank(q, crank.Burn(n, q["work"]), crank.airnet.Air.kept(), (500.0, 0.0), (4000.0, 110.0))


class Written(unittest.TestCase):
    def test_the_figures_are_the_twins(self):
        q = crank.written()
        import m59loop
        for key in ("J", "fric", "fric_slope", "work", "m0", "cs", "adv0", "bend", "bend0", "vman", "p_res"):
            self.assertEqual(q[key], m59loop.CAR[key])
        # one burn of the twin's idle: the gas exchange and the friction take what the burn gives
        twin = crank.Crank.twin(q=q)
        self.assertTrue(760.0 < float(twin.settles(2.76, 8.4)[0]) < 800.0)

    def test_the_spark(self):
        q = crank.written()
        self.assertEqual(float(crank.share(q["adv0"], q)), 1.0)
        self.assertEqual(float(crank.share(q["adv0"] + 20.0, q)), 1.0)      # no bend off the idle: past the best it stays
        import m59loop
        for spark in (-4.4, 6.0, 10.2, 13.3, 16.0):                         # and inside the twin's range the twin's whole curve
            self.assertAlmostEqual(float(crank.share(spark, q, 1.0)), m59loop.turned(spark), places=12)
        self.assertLess(float(crank.share(16.0, q, 1.0)), float(crank.share(16.0, q, 0.5)))
        late = crank.share(np.array([-5.0, 0.0, 8.4, 20.0, 30.0]), q)
        self.assertTrue(np.all(np.diff(late) > 0))
        self.assertTrue(0.55 < late[2] < 0.65)

    def test_it_takes_the_twins_wheel_as_it_stands(self):
        """The kept model's figures are the twin's of the day it was taught:
        a figure of `ecu/m59loop.py` changed since is said here."""
        with open(crank.KEPT, encoding="utf-8") as fh:
            kept = json.load(fh)["crank"]["written"]
        now = crank.written()
        self.assertEqual(set(kept), set(now))
        for key in now:
            self.assertAlmostEqual(kept[key], now[key], places=9, msg=key)


class Away(unittest.TestCase):
    def test_the_twin_stands_at_the_warm_idle(self):
        self.assertEqual(list(crank.away(np.array([600.0, 800.0, 900.0]), np.array([90.0, 85.0, 80.0]))), [0.0, 0.0, 0.0])
        self.assertEqual(float(crank.away(np.array([1200.0]), np.array([90.0]))[0]), 1.0)
        self.assertEqual(float(crank.away(np.array([800.0]), np.array([60.0]))[0]), 1.0)
        self.assertEqual(float(crank.away(np.array([1050.0]), np.array([90.0]))[0]), 0.5)
        self.assertEqual(float(crank.away(np.array([1050.0]), np.array([70.0]))[0]), 0.75)

    def test_a_network_of_any_weights_is_the_twin_there(self):
        model, twin = _lively(), crank.Crank.twin()
        a, loss = model.burn(np.array([780.0, 850.0, 900.0]), np.array([90.0, 95.0, 80.0]))
        self.assertTrue(np.allclose(a, model.q["work"]))
        self.assertTrue(np.allclose(loss, 0.0))
        self.assertAlmostEqual(float(model.settles(2.76, 8.4)[0]), float(twin.settles(2.76, 8.4)[0]), places=6)

    def test_what_it_may_say_of_the_work(self):
        model = _lively()
        rpm = np.linspace(500.0, 4000.0, 60)
        for coolant in (10.0, 60.0, 95.0):
            a, _ = model.burn(rpm, np.full(len(rpm), coolant))
            self.assertTrue(np.all(a >= model.q["work"] * math.exp(-crank.WORK_MOST) - 1e-9))
            self.assertTrue(np.all(a <= model.q["work"] * math.exp(crank.WORK_MOST) + 1e-9))

    def test_the_twins_own_burn_is_a_network_at_nought(self):
        twin = crank.Crank.twin()
        a, loss = twin.burn(np.array([800.0, 2500.0]), np.array([90.0, 20.0]))
        self.assertTrue(np.allclose(a, twin.q["work"]))
        self.assertTrue(np.allclose(loss, 0.0))
        self.assertEqual(twin.weights(), 42)


class Law(unittest.TestCase):
    """A cause the right way, whatever the network says."""

    def test_more_air_an_earlier_spark_more_speed(self):
        for model in (crank.Crank.twin(), _lively(), _lively(8)):
            base = float(model.settles(2.76, 8.4)[0])
            self.assertGreater(float(model.settles(3.0, 8.4, rpm=base)[0]), base + 20.0)
            self.assertGreater(float(model.settles(2.76, 11.4, rpm=base)[0]), base + 10.0)
            self.assertLess(float(model.settles(2.76, 5.4, rpm=base)[0]), base - 10.0)

    def test_no_fuel_no_work(self):
        model = _lively()
        rpm, p = np.array([2500.0]), np.array([40.0])
        burning, _ = model.step(rpm, p, np.array([3.0]), np.array([20.0]), np.array([0.0]), np.array([90.0]))
        cut, _ = model.step(rpm, p, np.array([3.0]), np.array([20.0]), np.array([1.0]), np.array([90.0]))
        self.assertLess(float(cut[0]), float(burning[0]))
        self.assertLess(float(cut[0]), 2500.0)

    def test_the_manifold(self):
        twin = crank.Crank.twin()
        p = twin.level(2.76, 780.0)
        self.assertTrue(25.0 < p < 35.0)
        self.assertAlmostEqual(float(twin.charge(np.array([p]))[0]) * 780.0 / 30.0 / 1e3, 2.76, places=6)   # what goes in is drawn
        _, more = twin.step(np.array([780.0]), np.array([p]), np.array([5.0]), np.array([8.4]), np.array([0.0]), np.array([90.0]))
        self.assertGreater(float(more[0]), p)

    def test_a_load(self):
        twin = crank.Crank.twin()
        args = (np.array([780.0]), np.array([twin.level(2.76, 780.0)]), np.array([2.76]), np.array([8.4]), np.array([0.0]),
                np.array([90.0]))
        free, held = twin.step(*args)[0], twin.step(*args, load=10.0)[0]
        self.assertAlmostEqual(twin.joules(float(free[0] - held[0])), 10.0, places=6)


class Own(unittest.TestCase):
    def test_a_pull_away_is_the_roads(self):
        n = 1500
        kmh = np.zeros(n)
        kmh[600:900] = np.linspace(0.0, 9.0, 300)           # 3 km/h a second, the driveline open by its ratio
        kmh[900:] = 9.0
        c = crank.own(engine.columns(_series(n, kmh=kmh)))
        self.assertTrue(c["slips"][620:880].all())
        self.assertTrue(c["slips"][520:600].all())          # the bite before the car moves
        self.assertFalse(c["slips"][:400].any())
        self.assertFalse(c["slips"][1000:].any())
        self.assertFalse(c["asked"][620:880, 1].any())
        self.assertTrue(c["closed"][620:880].all())
        self.assertTrue(c["asked"][100:400, 1].all())

    def test_the_second_before_a_gear_takes_hold(self):
        n = 1200
        closed = np.zeros(n, bool)
        closed[700:] = True
        c = crank.own(engine.columns(_series(n, closed=closed, kmh=np.full(n, 40.0))))
        self.assertTrue(c["slips"][600:700].all())
        self.assertFalse(c["slips"][:600].any())
        self.assertFalse(c["slips"][700:].any())            # a gear is the road's already


class Run(unittest.TestCase):
    def test_shown_the_measured_speed_first_then_its_own(self):
        twin = crank.Crank.twin()
        w, _ = _free(600, rpm=np.r_[np.full(300, 800.0), np.full(302, 1500.0)])
        got = np.exp(twin.run(w, free_from=400, find_load=False))[0, :, 1]
        self.assertTrue(abs(got[350] - 1500.0) < 40.0)      # one pass on from the speed it is shown
        self.assertLess(got[-1], 1300.0)                    # let go, with the idle's air: it falls back

    def test_the_road_gives_the_speed_while_the_driveline_is_closed(self):
        twin = crank.Crank.twin()
        rpm = np.full(902, 800.0)
        rpm[300:500] = 2000.0
        closed = np.zeros(902, bool)
        closed[300:500] = True
        cols = engine.columns(_series(902, rpm=rpm, closed=closed))     # not through `own()`: the gear as given
        w = engine.windows([cols], 900, 900)
        got = np.exp(twin.run(w, free_from=100, find_load=False))[0, :, 1]
        self.assertTrue(np.allclose(got[300:499], 2000.0, rtol=0.05))   # one pass of its own from the road's speed
        self.assertLess(got[560], 1900.0)                               # and its own again once the gear lets go

    def test_it_finds_the_load_nobody_told_it_of(self):
        """The truth is the law with 12 J a burn taken by something: shown
        its first second, the model finds them and follows."""
        twin = crank.Crank.twin()
        n = 700
        flow = float(twin.air.predict([[1.74, 800.0, 20.0]])[0, 0])
        rpm, p, speeds = np.array([800.0]), np.array([twin.level(flow, 800.0)]), []
        for _ in range(n + 2):
            speeds.append(float(rpm[0]))
            f = twin.air.predict(np.column_stack([[1.74], rpm, [20.0]]))[:, 0]
            rpm, p = twin.step(rpm, p, f, np.array([6.0]), np.array([0.0]), np.array([90.0]), load=12.0)
        w, _ = _free(n, rpm=np.array(speeds), air=np.full(n + 2, flow))
        blind = np.exp(twin.run(w, find_load=False))[0, :, 1]
        found = np.exp(twin.run(w))[0, :, 1]
        car = np.exp(w["y"][0, 1:, 1])
        self.assertGreater(abs(blind[-1] - car[-1]), 25.0)
        self.assertLess(abs(found[-1] - car[-1]), 0.25 * abs(blind[-1] - car[-1]))

    def test_kept_and_read_again(self):
        model = _lively()
        again = crank.Crank.from_json(json.loads(json.dumps(model.to_json())))
        w, _ = _free(400, rpm=np.linspace(800.0, 1600.0, 402), coolant=np.linspace(40.0, 90.0, 402))
        self.assertLess(float(np.abs(model.run(w) - again.run(w)).max()), 1e-5)     # the weights are kept to six places


class AgainstTorch(unittest.TestCase):
    def test_the_model_handed_over_is_the_one_taught(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch is not installed")
        import teach
        rng = np.random.default_rng(5)
        n = 500
        rpm = 1100.0 * np.exp(np.cumsum(rng.normal(size=n + 2)) * 0.004)
        cols = crank.own(engine.columns(_series(n + 2, rpm=rpm, plate=2.0 + 3.0 * rng.random(n + 2), spark=8.0 + rng.normal(size=n + 2),
                                                coolant=np.linspace(50.0, 95.0, n + 2), cut=rng.random(n + 2) < 0.1)))
        w = engine.windows([cols], n, n)
        module = teach.CrankModule(crank.written(), crank.airnet.Air.kept(), [math.log(1100.0), 70.0], [0.3, 20.0], seed=5)
        torch.nn.init.normal_(module.out.weight, std=0.5)
        module.low, module.high = (600.0, 40.0), (3000.0, 100.0)
        with torch.no_grad():
            theirs = module.run(*teach.crank_tensors(w)[:4], 50).numpy()
        ours = module.export(crank.airnet.Air.kept()).run(w, 50)
        self.assertLess(float(np.abs(theirs - ours).max()), 2e-3)
        self.assertGreater(float(np.abs(ours[:, :, 1] - w["y"][:, 1:, 1]).max()), 1e-2)     # and it does answer

    def test_the_windows_it_is_taught_on(self):
        try:
            import teach
        except ImportError:
            self.skipTest("PyTorch is not installed")
        warm, _ = _free(400)
        fast, _ = _free(400, rpm=np.full(402, 1500.0))
        start, _ = _free(400, rpm=np.r_[np.full(50, 300.0), np.full(352, 1500.0)])
        both = {k: np.concatenate([warm[k], fast[k], start[k]]) for k in warm}
        self.assertEqual(len(teach.teaches(both)["y"]), 1)


class Touch(unittest.TestCase):
    def _columns(self, **more):
        n = 2000
        plate = np.full(n, 2.2)
        plate[700:780] = 25.0
        rpm = np.full(n, 800.0)
        rpm[700:900] = np.r_[np.linspace(800.0, 2400.0, 80), np.linspace(2400.0, 800.0, 120)]
        return crank.own(engine.columns(_series(n, plate=plate, rpm=rpm, **more)))

    def test_a_standing_touch_is_found(self):
        self.assertEqual(crank.touches(self._columns()), [699])            # the plate of pass 700 is given with pass 699's orders
        self.assertEqual(crank.touches(self._columns(kmh=np.full(2000, 30.0))), [])
        self.assertEqual(crank.touches(self._columns(coolant=np.full(2000, 50.0))), [])

    def test_what_it_came_to(self):
        c = self._columns()
        w = crank.touch_window(c, 699)
        got = crank.touched(np.exp(w["y"][0, 1:, 1]))
        self.assertAlmostEqual(got["peak"], 2400.0, delta=1.0)
        self.assertTrue(0.7 < got["peak_s"] < 0.9)
        self.assertTrue(1.7 < got["back_s"] < 2.0)
        found = crank.touch([crank.Crank.twin()], out=io.StringIO(), cols=[c])
        self.assertEqual(len(found["the car"]), 1)
        self.assertGreater(found[crank.Crank.twin().name][0]["peak"], 1500.0)     # the law does rev with the plate


class Desk(unittest.TestCase):
    """`desk.py`'s engine and its foot; the program itself needs the owner's
    image and is run by hand."""

    def test_the_twins_burn_through_the_hook_is_the_twins_engine(self):
        import desk
        import m59loop
        theirs, ours = m59loop.Engine(), desk.learnt(crank.Crank.twin())()
        for e in (theirs, ours):
            e.w = 800 * math.pi / 30
        self.assertAlmostEqual(ours.best(110.0), theirs.best(110.0), places=9)
        self.assertAlmostEqual(ours.drags(800.0), theirs.drags(800.0), places=9)
        for spark in (8.4, 13.0):
            self.assertAlmostEqual(ours.turn(spark), theirs.turn(spark), places=9)
        self.assertAlmostEqual(theirs.turn(8.4), m59loop.turned(8.4), places=12)
        self.assertAlmostEqual(theirs.best(110.0), m59loop.CAR["work"] * (110.0 - m59loop.CAR["m0"]), places=9)

    def test_a_network_reaches_the_engine_only_off_the_idle(self):
        import desk
        import m59loop
        theirs, ours = m59loop.Engine(), desk.learnt(_lively())()
        ours.w = 800 * math.pi / 30
        self.assertAlmostEqual(ours.best(110.0), theirs.best(110.0), places=9)
        self.assertAlmostEqual(ours.drags(800.0), theirs.drags(800.0), places=9)
        self.assertNotAlmostEqual(ours.drags(2000.0), theirs.drags(2000.0), places=3)

    def test_the_pot_follows_the_foot(self):
        import desk
        import preflash
        self.assertEqual(desk.pot(2.2, 2.2), preflash.SHUT)
        self.assertEqual(desk.pot(2.3, 2.2), preflash.SHUT)
        self.assertEqual(desk.pot(2.2 + 22 * desk.DEG, 2.2), desk.POT_AT - 4 * (desk.POT_FLOOR + 22))
        self.assertEqual(desk.pot(200.0, 2.2), preflash.OPEN)
        self.assertGreater(desk.pot(10.0, 2.2), desk.pot(20.0, 2.2))            # a wider plate, a lower voltage


class Kept(unittest.TestCase):
    """lab/crank-net.json, as `teach.py --crank --write` left it, on `129`
    and on `134`'s touches of the accelerator: captures it never saw."""

    @classmethod
    def setUpClass(cls):
        cls.model = crank.Crank.kept()
        with open(crank.KEPT, encoding="utf-8") as fh:
            cls.kept = json.load(fh)
        with tempfile.TemporaryDirectory() as d:
            cls.cols = crank.of([129], d)
        cls.w = engine.windows(cls.cols, engine.WARM + engine.FREE, engine.FREE)

    def test_what_it_is(self):
        self.assertEqual(self.model.weights(), 42)
        self.assertEqual(self.kept["weights"], 42)
        self.assertLess(os.path.getsize(crank.KEPT), 60_000)
        self.assertEqual(self.kept["learnt_from"], engine.learnt_from())
        self.assertFalse(set(self.kept["learnt_from"]) & set(self.kept["tested_on"]))
        self.assertIn(self.model.name, self.kept["score"])
        self.assertIn("the crank's law, the twin's own burn", self.kept["score"])

    def test_it_answers_a_cause_the_right_way(self):
        """What step 3's cell could not (`test_engine.Kept`): an earlier
        spark that nothing answers and the speed rises, by about what the
        twin's figures say."""
        found = crank.nudges(self.model, captures=[129], out=io.StringIO(), cols=self.cols)
        self.assertGreater(found["spark"]["rpm_1s"], 10.0)
        self.assertGreater(found["spark"]["rpm_6s"], 10.0)
        self.assertEqual(found["spark"]["up_share"], 1.0)
        self.assertGreater(found["plate"]["rpm_6s"], 10.0)
        self.assertTrue(0.3 * found["twin_rpm"] < found["settles_spark"] < 1.5 * found["twin_rpm"])
        self.assertGreater(self.kept["nudge"]["spark"]["rpm_1s"], 10.0)

    def test_the_idle_holds(self):
        score = engine.judge(self.model, self.w)
        self.assertLess(score[("speed", "calm", 500)][0], 4.0)
        self.assertLess(score[("air", "moving")][0], 3.5)

    def test_what_was_learnt(self):
        """The twin's friction is fitted at 750 to 900 rpm: at speed the
        engine loses less than its line has, cold it loses more; and off the
        idle a mg of charge gives less than at it."""
        work, fast = self.model.burn(np.array([2000.0]), np.array([90.0]))
        _, cold = self.model.burn(np.array([800.0]), np.array([20.0]))
        idle, none = self.model.burn(np.array([800.0]), np.array([90.0]))
        self.assertLess(float(fast[0]), -30.0)
        self.assertGreater(float(cold[0]), 5.0)
        self.assertLess(float(work[0]), 0.8 * self.model.q["work"])
        self.assertEqual((float(idle[0]), float(none[0])), (self.model.q["work"], 0.0))

    def test_what_the_law_lacks_at_a_held_idle_is_nothing(self):
        """`lacks()`, read straight off the recording: at the warm idle the
        regulator sees to it that the crank gains nothing, and the twin's
        figures, fitted there, have it gain nothing either -- to within a
        load nobody told the law of (5 J a burn on `129`)."""
        found = crank.lacks(out=io.StringIO(), cols=self.cols)
        passes, joules = found["a calm idle, warm"]
        self.assertGreater(passes, 10_000)
        self.assertLess(abs(joules), 10.0)

    def test_the_touches_of_the_accelerator(self):
        """`134`'s five, a thing no capture learnt from holds: the speed's
        peak within a tenth where step 3's cell is a third short."""
        self.assertEqual(len(self.kept["touch"]["the car"]), 5)
        peak = lambda name: float(np.median([abs(g["peak"] / c["peak"] - 1) for g, c in zip(   # noqa: E731
            self.kept["touch"][name], self.kept["touch"]["the car"])]))
        self.assertLess(peak(self.model.name), 0.10)
        self.assertGreater(peak("the cell, taught running free"), 0.25)


if __name__ == "__main__":
    unittest.main()
