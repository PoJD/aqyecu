"""The idle's twin: the ECU's rules written out, the engine under them, the
figures of an idle, the table. In seconds, without an image: the twin is
held to the real program by `idletwin.py referee IMAGE`, by hand, and to
the car by `idletwin.py score`."""
import argparse
import contextlib
import io
import json
import math
import os
import random
import statistics
import unittest
from unittest import mock

import idletwin as T

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test", "fixtures")


class Rules(unittest.TestCase):
    def test_the_curves_between_their_points(self):
        self.assertEqual([T.curve(T.UNDER)[i] for i in (0, 1, 2, 3, 4, 8, 16)], [128, 125, 122, 120.5, 119, 115, 108])
        self.assertEqual([T.curve(T.OVER)[i] for i in (0, 1, 2, 6, 16)], [128, 130, 133, 139, 143])

    def test_where_the_stabiliser_fires(self):
        """By time: 12,500/78 x 79 units of 6 us from the mark is the map's
        12.75 deg at the target, earlier under it and later over it."""
        r = T.rules()
        self.assertAlmostEqual(T.timed(r, 780), 72 - 160 * 79 * 6e-6 * 780, places=6)
        self.assertAlmostEqual(T.timed(r, 780), 12.75, delta=0.3)
        self.assertGreater(T.timed(r, 750), T.timed(r, 780) + 1)
        self.assertLess(T.timed(r, 810), T.timed(r, 780) - 1)
        self.assertAlmostEqual(T.answer(r), 0.19, delta=0.02)

    def test_curves_at_half_their_slope_answer_less_and_not_by_half(self):
        half = T.rules(under=T.scaled(T.UNDER, 0.5), over=T.scaled(T.OVER, 0.5))
        self.assertEqual(half["under"], (128, 127, 125, 124, 122, 118))
        self.assertLess(T.answer(half), 0.8 * T.answer(T.rules()))
        self.assertGreater(T.answer(half), 0.5 * T.answer(T.rules()))

    def test_the_map_by_steps_of_speed(self):
        f = T.stepped([[800, 3.0], [0, 6.75]])
        self.assertEqual((f(700), f(799.9), f(800)), (6.75, 6.75, 3.0))

    def test_a_rule_nobody_knows_is_refused(self):
        with self.assertRaises(TypeError):
            T.rules(sparks=3)

    def test_the_command_line_as_rules(self):
        class A:
            curves, under, over, spark, target, swing = 0.5, None, None, 3.0, 820, (6, 4)
            fresh, tooth, cap, older_fuel, burn = 0.23, 0.23, 4.6, True, 1.0
        r, words = T.asked(A)
        self.assertEqual((r["spark"], r["target"], r["swing"], r["fresh"], r["tooth"], r["cap"], r["older"]),
                         (15.75, 820, (6, 4), 0.23, 0.23, 4.6, True))
        for w in ("+3 deg", "820 rpm", "6/4", "last tooth", "half turn earlier"):
            self.assertIn(w, words)

    def test_a_unit_that_slipped_is_no_question(self):
        """48 us a rpm of the last tooth are 0.23 degrees: asked as 48 the
        twin would answer, and the answer be nonsense."""
        with contextlib.redirect_stderr(io.StringIO()) as said, self.assertRaises(SystemExit):
            T.main(["ask", "--tooth", "48"])
        self.assertIn("--tooth 48: it is asked from 0 to 1", said.getvalue())
        a = argparse.Namespace(curves=0.5, spark=3.0, target=820, fresh=0.23, tooth=0.23, cap=4.6, burn=1.0)
        self.assertIsNone(T.refused(a))


class Run(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.today = T.run(T.rules(), 120, seed=4)

    def test_it_idles_as_the_car_does(self):
        v = [r[2] for r in self.today]
        self.assertAlmostEqual(statistics.mean(v), 797, delta=6)
        self.assertAlmostEqual(len(v), 120 * 795 / 30, delta=60)
        self.assertAlmostEqual(statistics.mean(r[3] for r in self.today), 10.2, delta=1.2)
        self.assertEqual([r[1] for r in self.today[:8]], [(1, 3, 4, 2)[([1, 3, 4, 2].index(self.today[0][1]) + i) % 4]
                                                          for i in range(8)])

    def test_the_same_seed_the_same_idle(self):
        self.assertEqual(T.run(T.rules(), 20, seed=4)[-1], T.run(T.rules(), 20, seed=4)[-1])
        self.assertNotEqual(T.run(T.rules(), 20, seed=4)[-1], T.run(T.rules(), 20, seed=5)[-1])

    def test_the_lambda_loop_swings_about_one(self):
        ctl = [r[6] for r in self.today]
        mid = statistics.median(ctl)
        ups = [r[0] for a, b, r in zip(ctl, ctl[1:], self.today[1:]) if a < mid <= b]
        turns = [b - a for a, b in zip(ups, ups[1:]) if b - a > 0.4]
        self.assertAlmostEqual(statistics.median(turns), 1.4, delta=0.35)
        self.assertAlmostEqual(statistics.mean(r[5] for r in self.today), 1.0, delta=0.01)

    def test_the_burns_luck_by_its_conditions(self):
        """`luck` at one and one is no luck given; fewer falls are fewer
        weak strokes on the same draws; and it is asked of each cylinder
        with the controller's value."""
        rule = T.rules()
        plain = T.run(rule, 60, seed=4)
        self.assertEqual(T.run(rule, 60, seed=4, luck=lambda c, x: (1.0, 1.0)), plain)
        asked = []
        calm = T.run(rule, 60, seed=4, luck=lambda c, x: asked.append((c, x)) or (1.0, 0.3))
        self.assertEqual({c for c, _ in asked}, {1, 2, 3, 4})
        self.assertLess(min(x for _, x in asked), -0.5)
        self.assertGreater(max(x for _, x in asked), 0.5)
        weak = lambda rows: T.figures([[(r[2], r[1]) for r in rows]])["weak"]          # noqa: E731
        self.assertLess(weak(calm), 0.6 * weak(plain))

    def test_a_higher_threshold_of_the_probe_is_a_richer_idle(self):
        """The controller takes the probe for rich later and for lean
        sooner: the mixture's mean moves rich, by tenths of a per cent."""
        rich = lambda rule: statistics.fmean(1 / r[5] for r in T.run(rule, 120, seed=2))   # noqa: E731
        base = rich(T.rules())
        self.assertEqual(T.rules()["threshold"], 435)
        more = rich(T.rules(threshold=600))
        self.assertGreater(more - base, 0.0005)
        self.assertLess(more - base, 0.01)

    def test_no_burn_scatter_no_unrest(self):
        still = dict(scatter=0.0, slow=0.0, mid=0.0, mixs=0.0, mixn=0.0, loose=0.0)
        f = T.figures([[(r[2], r[1]) for r in T.run(T.rules(), 60, engine=still)]])
        self.assertLess(f["step"], 1.0)
        self.assertEqual(f["falls"], 0)

    def test_a_cylinders_next_burn_answers_the_one_before(self):
        quiet = dict(slow=0.0, mid=0.0, mixs=0.0, mixn=0.0, loose=0.0)
        burns = [(0.0, 0.0)] * 200
        once = burns[:120] + [(0.0, -0.2)] + burns[121:]
        work = lambda x, prior: [r[4] for r in T.run(T.rules(), 6, engine=dict(quiet, prior=prior), burns=x, settle=0,       # noqa: E731
                                                     lambda_on=False)]
        with_it, without = ([a / b for a, b in zip(work(once, k), work(burns, k))][120:129] for k in (-0.25, 0.0))
        self.assertAlmostEqual(with_it[0], 0.8, places=6)
        self.assertEqual(with_it[:4], without[:4])          # the other three do not know of it
        self.assertAlmostEqual(with_it[4] / without[4], 1 + 0.25 * 0.2, delta=0.004)
        self.assertAlmostEqual(with_it[8] / without[8], 1 - 0.25 ** 2 * 0.2, delta=0.006)

    def missed(self, **rule):
        """What one burn in a quiet idle that falls short by 0.3 does to the
        strokes round it, the speed and the spark: [(rpm, deg)] from its
        own on. A burn that failed long before has brought the stabiliser
        on: it comes on once the speed has been under the target."""
        burns = [(0.0, 0.0)] * 400
        burns[100] = (0.0, -1.0)
        quiet = dict(slow=0.0, mid=0.0, mixs=0.0, mixn=0.0, loose=0.0)
        once = burns[:300] + [(0.0, -0.3)] + burns[301:]
        a, b = (T.run(T.rules(**rule), 15, engine=quiet, burns=x, settle=0, lambda_on=False) for x in (once, burns))
        self.assertTrue(all(x[2:4] == y[2:4] for x, y in zip(a[:300], b)))
        return [(x[2] - y[2], x[3] - y[3]) for x, y in zip(a[300:], b[300:])]

    def test_a_burn_that_falls_short_is_felt_and_answered(self):
        d = self.missed()
        self.assertLess(d[0][0], -1)
        self.assertLess(d[1][0], 2 * d[0][0])               # its own half turn has the smaller part of it
        self.assertAlmostEqual(d[1][1], 1.0, delta=0.4)     # fired by time, so by the slower crank alone it is earlier
        self.assertGreater(max(x for _, x in d[2:6]), d[1][1] + 0.5)
        self.assertAlmostEqual(d[-1][0], 0, delta=0.5)

    def test_the_last_tooth_heard_answers_it_a_stroke_sooner(self):
        d, now = self.missed(fresh=0.23, tooth=0.23, cap=4.6), self.missed()
        self.assertGreater(d[1][1], now[1][1] + 1)
        self.assertGreater(min(x for x, _ in d), min(x for x, _ in now))

    def test_the_last_tooth_reads_rougher_to_the_ecu_though_the_crank_is_calmer(self):
        """The car, `135`: the steps 15 % smaller and the ECU's roughness
        a fifth more scattered; the twin has two thirds of the second."""
        now, law = (T.middle(T.twin(T.rules(**k), 400, (1, 2))) for k in ({}, dict(fresh=0.23, tooth=0.23, cap=4.6)))
        self.assertLess(law["step"], 0.92 * now["step"])
        self.assertGreater(law["rough"], 1.07 * now["rough"])
        self.assertLess(law["rough"], 1.25 * now["rough"])
        self.assertAlmostEqual(now["rough"], 0.69, delta=0.06)         # the car on those rules: 0.83 of a unit
        self.assertGreater(law["counted"], 0.9 * now["counted"])       # and no fewer are counted


class Roughness(unittest.TestCase):
    """The ECU's own reading of the twin's crank, by the listing's formula."""
    STEP = 30e6 / 795 / T.NODES                             # us a step of 12 deg at the idle

    def crank(self, strokes=12, slow=()):
        """The steps' times of a steady crank, s; `slow`: (stroke, us) --
        that much more on a step in the middle of that stroke's segment."""
        took = [self.STEP] * (T.NODES * strokes)
        for s, us in slow:
            took[T.NODES * s + 11] += us
        out, t = [], 0.0
        for x in took:
            t += x * 1e-6
            out.append(t)
        return out

    def test_a_steady_crank_is_no_roughness(self):
        got = T.roughness(self.crank(), [None] * 8)
        self.assertEqual(len(got), 8)
        self.assertEqual(got[-3:], [None] * 3)                         # the two segments after it are not there yet
        self.assertTrue(all(abs(x) < 1e-6 for x in got[:-3]))

    def test_the_segment_ends_where_the_ecu_ends_it(self):
        """114 deg after the mark: a step that ends at 108 is the stroke
        before's, one that begins at 120 the stroke's own."""
        self.assertEqual(T.SEGMENT, 114)
        for step, whose in ((8, 4), (10, 5)):
            took = [self.STEP] * (T.NODES * 12)
            took[T.NODES * 5 + step] += 100
            t, steps = 0.0, []
            for x in took:
                t += x * 1e-6
                steps.append(t)
            got = T.roughness(steps, [None] * 12)
            self.assertEqual(max(range(2, 9), key=lambda i: got[i]), whose)

    def test_a_fall_made_good_reads_whole_and_one_that_stays_three_quarters(self):
        unit = T.ROUGH * 200 / (T.NODES * self.STEP) ** 3
        self.assertAlmostEqual(unit, 1.0, delta=0.05)                  # 200 us on a segment of the idle is one unit
        once = T.roughness(self.crank(slow=[(5, 200)]), [None] * 12)
        self.assertAlmostEqual(once[5], unit, delta=0.01)
        self.assertAlmostEqual(once[6], -unit, delta=0.02)             # the stroke after it reads that much smoother
        stays = T.roughness(self.crank(slow=[(s, 200) for s in range(5, 12)]), [None] * 12)
        self.assertAlmostEqual(stays[5], 0.75 * unit, delta=0.01)
        self.assertAlmostEqual(stays[6], -0.25 * unit, delta=0.01)

    def test_read_is_about_each_cylinders_own_mean(self):
        r = random.Random(4)
        rows = [(r.gauss({1: 0.5, 2: -0.5, 3: 0.2, 4: -0.2}[c], 1.0), c) for _ in range(5000) for c in (1, 3, 4, 2)]
        got = T.read([rows + [(None, 1)]])
        self.assertAlmostEqual(got["rough"], 1.0, delta=0.03)
        self.assertAlmostEqual(got["counted"], 1000 * 3.2e-5, delta=0.15)   # four sd over: three in 100,000


class Figures(unittest.TestCase):
    def test_the_transform_against_the_sum(self):
        r = random.Random(1)
        x = [r.random() for _ in range(16)]
        got = T.fft(x)
        for k in range(16):
            want = sum(v * complex(math.cos(2 * math.pi * k * n / 16), -math.sin(2 * math.pi * k * n / 16))
                       for n, v in enumerate(x))
            self.assertAlmostEqual(abs(got[k] - want), 0, places=9)

    def test_a_swing_of_two_rpm_is_found_in_its_band(self):
        dt = 30 / 795
        x = [800 + 2 * math.sqrt(2) * math.sin(2 * math.pi * 0.8 * i * dt) for i in range(4096)]
        got = T.swings([x], dt)
        self.assertAlmostEqual(got["swing"], 2.0, delta=0.05)
        self.assertLess(got["wander"] + got["middle"] + got["quick"], 0.05)

    def test_the_forecast_finds_the_weights_that_made_the_row(self):
        r = random.Random(2)
        x = [0.0, 0.0]
        for _ in range(30000):
            x.append(1.2 * x[-1] - 0.5 * x[-2] + r.gauss(0, 2))
        a, off = T.foretold([x], 4)
        self.assertAlmostEqual(a[0], 1.2, delta=0.03)
        self.assertAlmostEqual(a[1], -0.5, delta=0.03)
        self.assertAlmostEqual(statistics.pstdev(off), 2.0, delta=0.05)

    def test_the_cylinders_own_means_are_no_unrest(self):
        cyl = [(1, 3, 4, 2)[i % 4] for i in range(1200)]
        v = [800 + {1: -9, 2: 4, 3: 6, 4: -1}[c] for c in cyl]
        self.assertTrue(all(abs(x) < 1e-9 for x in T.levelled(v, cyl)))

    def test_the_grade_is_idlehealths_rule(self):
        r = random.Random(3)
        x = [800 + r.gauss(0, 3) for _ in range(T.WINDOW + 1)]
        want = 50 * sum(max(0.0, abs(b - a) - 3) for a, b in zip(x, x[1:])) / T.WINDOW
        self.assertAlmostEqual(T.grades([x])[0], want, places=9)

    def test_a_line_with_a_level_for_each_way_of_fuelling(self):
        level = dict(plain=1.2, even=0.9)
        pts = {f"{g} {s}": (s, level[g] * math.exp(-0.02 * (s - 10)), g) for g in level for s in (-3, 4, 12)}
        pts["alone"] = 5.0, 1.5, "alone"                # one of a kind: a level, no word on the slope
        levels, slope, off = T.line(pts)
        self.assertAlmostEqual(slope, -0.02)
        self.assertAlmostEqual(off, 0)
        self.assertAlmostEqual(levels["plain"], 1.2)
        self.assertAlmostEqual(levels["even"], 0.9)
        self.assertAlmostEqual(levels["alone"], 1.5 * math.exp(-0.02 * 5))


class Table(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = T.kept()

    def test_every_capture_stands_under_an_image_and_has_its_figures(self):
        for cap, f in self.table["captures"].items():
            self.assertIn(f["image"], self.table["images"], cap)
            for k, _ in T.FIGURES:
                self.assertIsNotNone(f[k], (cap, k))
            self.assertGreater(f["strokes"], 2000, cap)
        self.assertIn(T.TODAY, T.driven(self.table))

    def test_todays_rules_stand_inside(self):
        word, why = T.stands(T.rules(), self.table)
        self.assertEqual(word, "INSIDE", why)

    def test_what_was_never_run_is_said_so(self):
        self.assertEqual(T.stands(T.rules(older=True), self.table)[0], "NEVER RUN")
        # the last tooth has been driven since release 12's stop, `136`
        self.assertEqual(T.stands(T.rules(tooth=0.2), self.table)[0], "INSIDE")
        for k in (dict(target=900), dict(swing=(3, 10)), dict(under=(128,) * 6, over=(128,) * 6)):
            word, why = T.stands(T.rules(**k), self.table)
            self.assertEqual((word, len(why) > 0), ("OUTSIDE", True), k)

    def test_a_law_an_image_has_driven_is_new_no_more(self):
        t = json.loads(json.dumps(self.table))
        t["images"]["release 11"].update(tooth=0.23, fresh=0.23, cap=4.6)
        self.assertEqual(T.driven(t)["release 11"][0]["tooth"], 0.23)
        self.assertEqual(T.stands(T.rules(tooth=0.23, fresh=0.23, cap=4.6), t)[0], "INSIDE")

    def test_the_answers_come_with_their_errors(self):
        for k in T.JUDGED:
            for x in ("own", "blind", "own_change", "blind_change"):
                self.assertGreater(self.table["misses"][k][x], 0)
        said = []
        got = T.ask(T.rules(swing=(6, 10)), self.table, seconds=60, seeds=(1,), out=said.append)
        self.assertLess(got["change"]["swing"], 0.2)
        text = "\n".join(said)
        self.assertIn("+-", text)
        self.assertIn("IdleHealth", text)

    def test_the_score_asks_each_image_and_each_single_change(self):
        few = ("original", "8 earlier", "8 later", "release 9", T.TODAY)
        t = json.loads(json.dumps(self.table))
        for at in (t["images"], t["burn"]["images"]):
            for k in set(at) - set(few):
                del at[k]
        t["captures"] = {k: v for k, v in t["captures"].items() if v["image"] in few}
        was, said = t.pop("misses"), []
        T.score(t, seconds=100, seeds=(1,), out=said.append)
        self.assertEqual(set(t["misses"]), set(was))
        self.assertEqual(set(t["score"]), set(few))
        text = "\n".join(said)
        for w in few[:3] + ("the spark 6 deg earlier", "6 deg later"):
            self.assertIn(w, text)
        self.assertNotIn("the target 780 -> 860", text)
        car, twin, blind = (float(x) for x in next(x for x in said if x.startswith("6 deg later"))[86:].split("|"))
        self.assertLess(max(car, twin, blind), 0)           # a later spark swings less, on the car and here


@unittest.skipUnless(os.path.exists(os.environ.get("M59_IMAGE", "")), "no image: M59_IMAGE names the owner's file")
class Image(unittest.TestCase):
    def test_the_rules_are_the_programs(self):
        """About two minutes: the program goes at the car's pace."""
        with mock.patch.dict(os.environ):                   # the side file beside the image, for this test alone
            got = T.referee(T.m59loop.owned(os.environ["M59_IMAGE"]), seconds=15, out=lambda *_: None)
        self.assertGreater(got["together"], 0.97)
        self.assertLess(got["rpm_off"], 0.25 * got["rpm_sd"])
        self.assertAlmostEqual(got["mean_off"], 0, delta=2)


if __name__ == "__main__":
    unittest.main()
