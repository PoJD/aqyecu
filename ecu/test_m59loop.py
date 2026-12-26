"""The engine of m59loop.py by itself, and the board turned by it on a
program that does nothing. The real program needs the owner's image: the
last class runs it where `M59_IMAGE` names the file, the desk's side file
beside it, and skips itself elsewhere."""
import json
import math
import os
import statistics
import tempfile
import unittest
from unittest import mock

import m59ecu
import m59loop
from m59loop import CAR, COILS, FIRES, ORDER, STEP

HERE = bytes((0x27, 0xFE))                      # SJMP to itself


class Feed:
    """What the engine asks of the ECU: every injection's counts, here the
    air of the last half turn at lambda 1."""

    def __init__(self, engine):
        self.fuel, self.engine, self.turn = [[], [], [], []], engine, 30 / 795
        engine.gain = 0.01

    def feed(self, c):
        e = self.engine
        self.fuel[c].append(e.dead + e.flow * 1e3 * self.turn / m59loop.STOICH / e.gain)


def turning(seconds, engine=None, spark=None, cut=None, **k):
    """An engine that runs with no ECU: every cylinder fed once a cycle and
    its spark where it is told. (the engine, [(rpm of each half turn from
    mark to mark, the cylinder that fires in it)])"""
    e = engine or m59loop.Engine(k.pop("seed", 1), **k)
    f = Feed(e)
    e.free, e.quiet = True, False
    now, n, since, fires, out = 0.0, 0, None, None, []
    while now < seconds:
        at = n * STEP
        for c in range(4):
            if at == (FIRES[c] - 300) % 720 and c != cut:
                f.feed(c)
            if at == (FIRES[c] - 60) % 720 and spark is not None:
                e.sparked[c] = spark(now) if callable(spark) else spark
        if at % 180 == 9:                       # a mark: 72 deg before the next dead centre
            if since is not None:
                f.turn = now - since
                out.append((30 / f.turn, fires))
            since = now
            fires = next(c for c in range(4) if (FIRES[c] - at) % 720 == 72)
        now += e.step(n, now, f) * 1e-6
        n = (n + 1) % 240
    return e, out


QUIET = dict(sigma=0.0, fall=0.0, loose=0.0, slow=0.0, mid=0.0, mixs=0.0, mixn=0.0)


class Strokes(unittest.TestCase):
    def test_the_burn_is_shared_out_whole_and_before_the_exhaust_opens(self):
        s = m59loop.strokes()
        self.assertEqual(len(s), 240)
        self.assertAlmostEqual(sum(x[3] for x in s), 1.0, places=12)
        self.assertTrue(all(x[3] == 0 for x in s[(360 + m59loop.OPENS) // STEP + 1:]))
        self.assertTrue(all(x[3] == 0 for x in s[:(360 - 9) // STEP]))

    def test_the_moving_masses_give_back_what_they_take(self):
        self.assertAlmostEqual(sum(x[4] for x in m59loop.strokes()), 0.0, places=9)

    def test_compression_takes_and_expansion_gives(self):
        s = m59loop.strokes()
        up = sum(x[1] * x[2] for x in s[(360 + m59loop.SHUTS) // STEP:120])
        down = sum(x[1] * x[2] for x in s[120:(360 + m59loop.OPENS) // STEP])
        self.assertLess(up, 0)
        self.assertGreater(down, 0)
        self.assertAlmostEqual(up + down, 0, delta=0.1 * down)

    def test_every_cylinder_shuts_and_fires_once_in_two_turns_in_the_firing_order(self):
        e = m59loop.Engine()
        fires = [c for x in e.at for what, c in x[5] if what == e.fire]
        self.assertEqual(sorted(fires), [0, 1, 2, 3])
        i = fires.index(0)
        self.assertEqual(tuple(fires[i:] + fires[:i]), ORDER)
        self.assertEqual(sorted(c for x in e.at for what, c in x[5] if what == e.shut), [0, 1, 2, 3])


class Work(unittest.TestCase):
    def test_a_degree_is_worth_less_and_less_from_ten_on(self):
        gain = {s: m59loop.turned(s + 1) - m59loop.turned(s) for s in range(-6, 16)}
        self.assertTrue(all(x > 0 for x in gain.values()))
        self.assertTrue(all(gain[s] > gain[s + 1] for s in range(10, 15)))
        self.assertLess(gain[14], 0.5 * gain[9])
        self.assertAlmostEqual(gain[9], 0.020, delta=0.002)     # of the best work

    def test_the_idle_holds_itself_where_the_work_meets_the_friction(self):
        _, v = turning(12, spark=10.0, **QUIET)
        late = [x for x, _ in v[-40:]]
        self.assertLess(statistics.pstdev(late), 0.1)
        self.assertAlmostEqual(late[-1], 795, delta=3)          # at the car's own 2.76 g/s

    def test_an_earlier_spark_and_more_air_are_quicker(self):
        end = lambda **k: statistics.mean(x for x, _ in turning(6, **k)[1][-20:])        # noqa: E731
        base = end(spark=9.0, **QUIET)
        self.assertGreater(end(spark=12.0, **QUIET), base + 5)
        e = m59loop.Engine(**QUIET)
        e.flow += 0.05
        self.assertGreater(end(engine=e, spark=9.0), base + 3)

    def test_the_spark_of_a_burn_shows_in_its_half_turn_and_whole_in_the_next(self):
        """0.46 of what a change of the spark comes to stands in the half
        turn the burn is in, as the captures have it."""
        def one(extra):
            burst = lambda now: 9.6 + (extra if 4.0 <= now < 4.0375 else 0.0)            # noqa: E731
            return [x for x, _ in turning(5.0, spark=burst, **QUIET)[1]]
        a, b = one(0.0), one(1.0)
        d = [y - x for x, y in zip(a, b)]
        k = next(i for i, x in enumerate(d) if abs(x) > 0.05)
        self.assertAlmostEqual(d[k] / d[k + 1], 0.46, delta=0.06)

    def test_a_cylinders_next_burn_answers_the_one_before(self):
        def work(prior, short, prior_m=1e9):
            e = m59loop.Engine(**dict(QUIET, prior=prior, prior_m=prior_m))
            e.burns = [(0.0, 0.0)] * 40 + [(0.0, short)] + [(0.0, 0.0)] * 200
            e, _ = turning(3.0, engine=e, spark=10.0)
            return [r[m59loop.HEAD.index("work J")] for r in e.rows][36:49]
        told, not_told = ([x / y for x, y in zip(work(p, -0.2), work(p, 0.0))] for p in (-0.25, 0.0))
        self.assertAlmostEqual(told[4], 0.8, places=6)
        self.assertEqual(told[:8], not_told[:8])            # the other three do not know of it
        self.assertAlmostEqual(told[8] / not_told[8], 1 + 0.25 * 0.2, delta=0.004)
        full = work(-0.25, -0.2, 0.01)[8] / work(-0.25, 0.0, 0.01)[8]
        self.assertAlmostEqual(full, not_told[8], places=6)         # a full cylinder forgets

    def test_a_cylinder_left_out_costs_what_the_injector_cuts_showed(self):
        _, v = turning(14, spark=10.0, cut=0, **QUIET)
        v = v[-40:]
        by = [statistics.mean(x for x, c in v if c == k) for k in range(4)]
        step = {ORDER[(ORDER.index(k)) % 4]: by[k] - by[ORDER[ORDER.index(k) - 1]] for k in range(4)}
        self.assertLess(step[ORDER[1]], -20)                    # the half turn after the one with no burn: the fall
        self.assertEqual(min(step, key=step.get), ORDER[1])

    def test_the_same_luck_whatever_the_ecu_does(self):
        a = turning(3, spark=10.0, seed=5)[0].rows
        b = turning(3, spark=8.0, seed=5)[0].rows
        c = turning(3, spark=10.0, seed=6)[0].rows
        n = min(len(a), len(b))
        self.assertEqual([r[8:10] for r in a[:n]], [r[8:10] for r in b[:n]])
        self.assertNotEqual([r[8:10] for r in a[:20]], [r[8:10] for r in c[:20]])

    def test_burns_can_be_given_one_by_one(self):
        burns = [(0.0, 0.0)] * 40 + [(0.0, -0.3)] + [(0.0, 0.0)] * 200
        e = m59loop.Engine(burns=burns, **QUIET)
        e, v = turning(5, engine=e, spark=10.0)
        self.assertAlmostEqual(e.rows[40][4] / e.rows[36][4], 0.7, delta=0.02)
        v = [x for x, _ in v]
        d = [b - a for a, b in zip(v, v[4:])]                   # against the same cylinder a cycle before
        self.assertLess(min(d), -4)

    def test_another_engine_says_its_own_work_friction_and_spark(self):
        """`best()`, `drags()`, `turn()` and `rich()` are the figures' as
        they stand, and an engine that says otherwise is run by them
        (`lab/desk.py`)."""
        e = m59loop.Engine()
        self.assertEqual(e.best(110.0), CAR["work"] * (110.0 - CAR["m0"]))
        self.assertEqual(e.drags(880.0), CAR["fric"] + CAR["fric_slope"] * 100.0)
        self.assertEqual(e.turn(6.0), m59loop.turned(6.0))
        self.assertEqual(e.rich(1.0), 1.0)
        self.assertAlmostEqual(e.rich(1.02), 1 + CAR["lam_slope"] * 0.02 - CAR["lam_quad"] * 0.0004)
        self.assertEqual((e.rich(1.36), e.rich(0.74)), (0.0, 0.0))      # the idle's law: no burn outside it

        class Stiff(m59loop.Engine):
            def drags(self, rpm):
                return super().drags(rpm) + 3.0

        class Strong(m59loop.Engine):
            def best(self, m):
                return 1.2 * super().best(m)

        class Dull(m59loop.Engine):
            def turn(self, spark):
                return 0.8 * super().turn(spark)
        at = lambda kind: statistics.mean(r for r, _ in turning(4.0, engine=kind(1, **QUIET), spark=6.0)[1][-40:])   # noqa: E731
        plain = at(m59loop.Engine)
        self.assertLess(at(Stiff), plain - 20)
        self.assertGreater(at(Strong), plain + 20)
        self.assertLess(at(Dull), plain - 20)

    def test_an_unknown_figure_is_refused(self):
        with self.assertRaises(TypeError):
            m59loop.Engine(friction=1)


class ProbeTest(unittest.TestCase):
    def test_the_gas_comes_late_and_turns_the_probe_over(self):
        e = m59loop.Engine()
        p = m59loop.Probe(e)
        e.exhaust = [(0.0, 1.02), (1.0, 0.98)]
        seen = [(i * 0.01, p.see(i * 0.01)) for i in range(200)]
        self.assertLess(seen[95][1], 200)
        self.assertLess(seen[101][1], 435)
        over = next(t for t, mv in seen if t >= 1.0 and mv > 435)
        self.assertGreater(over, 1.02)
        self.assertLess(over, 1.25)
        self.assertGreater(seen[-1][1], 650)


class Board(unittest.TestCase):
    def loop(self, free=False, **k):
        img = bytearray(b"\xFF" * 0x40000)
        img[0x2080:0x2080 + len(HERE)] = HERE
        e = m59loop.Engine(1, **{**QUIET, **k})
        x = m59loop.Loop(img, e, company=False)
        x.probe = m59loop.Probe(e)
        x.power()
        e.w = 795 * math.pi / 30
        x.crank(795)
        e.free = free
        return x

    def test_the_crank_turns_as_the_engine_says(self):
        x = self.loop()
        x.run(0.5)
        self.assertGreater(len(x.marks), 10)
        for _, rpm in x.marks[2:]:
            self.assertAlmostEqual(rpm, 795, delta=1)

    def test_a_coil_let_go_is_the_spark_of_the_cylinder_near_its_dead_centre(self):
        x = self.loop()
        x.run(0.2)
        for c, lit in ((0, True), (3, False)):
            coil = 1 if FIRES[c] in (FIRES[0], FIRES[3]) else 2
            x.wb(COILS, 3)
            while not 0 < (FIRES[c] - x.angle()) % 720 < 40:
                x.run(0.0005)
            x.wb(COILS, 3 & ~coil)
            t = x.time
            while x.time - t < (0.003 if lit else 0.0003):
                x.run(0.0001)
            x.wb(COILS, 3)
            _, charge, before = x.sparks[-1]
            self.assertAlmostEqual(charge, 3000 if lit else 300, delta=150)
            self.assertAlmostEqual(before, (FIRES[c] - x.angle()) % 720, delta=1)
            self.assertEqual(x.engine.lit[c], lit)

    def test_the_wheel_errs_by_nothing_over_a_half_turn(self):
        w = m59loop.WHEEL
        self.assertAlmostEqual(sum(w.get(i, 0) for i in range(1, 5)), 0)
        self.assertAlmostEqual(sum(w.get(i, 0) for i in range(61, 65)), 0)


class SideFile(unittest.TestCase):
    """`owned()`: no idle of an image without the owner's side file, here made up."""

    def setUp(self):
        self.of = tempfile.TemporaryDirectory()
        self.addCleanup(self.of.cleanup)
        clean = mock.patch.dict(os.environ)
        clean.start()
        self.addCleanup(clean.stop)
        os.environ.pop(m59ecu.WHERE, None)
        self.image = os.path.join(self.of.name, "image.bin")
        with open(self.image, "wb") as f:
            f.write(HERE)

    def test_without_it_an_image_is_refused_by_name(self):
        """The desk leaves injections and sparks out then: the idle would not be the image's."""
        for ask in (lambda: m59loop.owned(self.image), lambda: m59loop.idle(HERE)):
            with self.assertRaisesRegex(SystemExit, "^no desk_extras.json beside the image, nor where M59_DESK_EXTRAS"):
                ask()

    def test_beside_the_image_it_is_taken(self):
        with open(os.path.join(self.of.name, m59ecu.EXTRAS), "w", encoding="utf-8") as f:
            json.dump({"hold": [["C700", "55"]]}, f)
        self.assertEqual(m59loop.owned(self.image), HERE)
        self.assertEqual(m59loop.owned(), None)             # and every idle after it has it


@unittest.skipUnless(os.path.exists(os.environ.get("M59_IMAGE", "")), "no image: M59_IMAGE names the owner's file")
class Image(unittest.TestCase):
    def test_the_stabiliser_comes_on_and_fires_by_time(self):
        with mock.patch.dict(os.environ):
            x = m59loop.idle(m59loop.owned(os.environ["M59_IMAGE"]), seed=2)
        x.run(14)
        rs = m59loop.rows(x)
        self.assertEqual((x.resets, x.engine.unfed), ([], 0))
        self.assertEqual(rs[-1][m59loop.HEAD.index("stabiliser")] & 7, 7)
        s = m59loop.figures(rs, 120)
        self.assertAlmostEqual(s["rpm"], 795, delta=12)
        self.assertAlmostEqual(s["step"], 2.9, delta=0.8)


if __name__ == "__main__":
    unittest.main()
