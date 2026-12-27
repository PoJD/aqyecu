"""closedflag.py: the closed-throttle flag's turns while moving, and the
spark each side of one (refuted.md D19; ecu/README.md, *The closed throttle's
flag, and the spark it switches*)."""
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "ecu")]

import closedflag  # noqa: E402
import ecuframe    # noqa: E402

FIXTURES = os.path.join(HERE, "..", "test", "fixtures")


def drive(states, rpm=2400.0, kmh=50.0, step=0.01, t0=0.0):
    """tipinscan's rows, a frame every `step` s: `states` is [(seconds,
    throttle byte)] one after the other."""
    rows, t = [], t0
    for seconds, thr in states:
        for _ in range(round(seconds / step)):
            rows.append((round(t, 3), rpm, thr, 0, 0, 0, 0, kmh))
            t += step
    return rows


def spark_rows(rows, set_deg, clear_deg, floor=35, every=8):
    """A 0x6B1 row (page 7's spark) for every `every`th frame of `rows`,
    and a 0x6B0 page 0 with the load beside it."""
    tel, second = [], []
    for k, r in enumerate(rows[::every]):
        deg = set_deg if r[2] <= floor + 1 else clear_deg
        second.append(ecuframe.Row(r[0] + 0.005, k & 15, 7,
                                   {"spark_all": round(96 - deg / 0.75)}))
        tel.append(ecuframe.Row(r[0] + 0.004, k & 15, 0, {"load": 33}))
    return tel, second


class Flips(unittest.TestCase):
    def test_a_turn_counts_with_the_car_moving_and_at_one_count_over_the_floor(self):
        rows = drive([(2, 60), (1, 35), (1, 36), (1, 37), (2, 35)])
        moving, turns = closedflag.flips(rows, 35)
        self.assertAlmostEqual(moving, 6.99, places=2)
        self.assertEqual([(t, closing) for t, _, closing in turns],
                         [(2.0, True), (4.0, False), (5.0, True)])
        # standing, or the engine at the idle's speed: no flip, no time
        for rpm, kmh in ((2400.0, 0.0), (800.0, 50.0)):
            self.assertEqual(closedflag.flips(
                drive([(2, 60), (1, 35)], rpm, kmh), 35), (0.0, []))

    def test_a_gap_in_the_capture_counts_for_a_tenth_of_a_second(self):
        rows = drive([(1, 60)]) + drive([(1, 60)], t0=61.0)
        self.assertAlmostEqual(closedflag.flips(rows, 35)[0], 1.98 + 0.1, places=2)

    def test_the_floor_is_the_captures_own_idle(self):
        self.assertEqual(closedflag.flips(drive([(1, 60), (1, 38), (1, 60)]), 38)[1][0][0], 1.0)
        # the byte at the standing idle, whatever it read before the start
        rows = (drive([(1, 0)], rpm=0.0, kmh=0.0) + drive([(3, 38), (0.5, 39)], 800.0, 0.0)
                + drive([(2, 60), (1, 38)]))
        self.assertEqual(closedflag.floor_of(rows), 38)
        # no standing idle in it: the least with the engine running
        self.assertEqual(closedflag.floor_of(drive([(1, 0)], rpm=0.0) + drive([(1, 60), (1, 36)])), 36)
        self.assertEqual(closedflag.floor_of([]), 0)

    def test_chatter_is_three_flips_together_and_an_episode_has_no_long_gap(self):
        times = [0.0, 0.3, 0.6, 5.0, 10.0, 10.2, 10.4, 11.0, 30.0, 30.9]
        chat, count = closedflag.episodes(times)
        self.assertEqual(chat, [0, 1, 2, 4, 5, 6])      # 11.0 has one beside it
        self.assertEqual(count, 2)
        self.assertEqual(closedflag.episodes([]), ([], 0))


class Sides(unittest.TestCase):
    def test_the_spark_each_side_of_a_flip_and_the_load_at_it(self):
        rows = drive([(2, 60), (2, 35), (2, 60)])
        _, turns = closedflag.flips(rows, 35)
        tel, second = spark_rows(rows, 12.0, 24.75)
        found = closedflag.sides(rows, 35, turns, tel, second)
        self.assertEqual(found, [(2.0, 2400.0, 33, 12.0, 24.75),
                                 (4.0, 2400.0, 33, 12.0, 24.75)])
        self.assertTrue(closedflag.in_cells(2400.0, 33))
        self.assertTrue(closedflag.in_cells(2400.0, 26))
        self.assertFalse(closedflag.in_cells(2400.0, 25))
        self.assertFalse(closedflag.in_cells(1400.0, 33))
        self.assertFalse(closedflag.in_cells(2400.0, None))

    def test_the_sample_is_the_one_beside_the_flip_and_never_across_another(self):
        # the spark is seen falling with the load a second after a release:
        # the step is the turn's own, from the samples beside it
        rows = drive([(2, 60), (2, 35)])
        _, turns = closedflag.flips(rows, 35)
        second = [ecuframe.Row(1.95, 0, 7, {"spark_all": 63}),     # 24.75 deg
                  ecuframe.Row(2.01, 1, 7, {"spark_all": 63}),     # a firing behind: not it
                  ecuframe.Row(2.09, 2, 7, {"spark_all": 64}),     # 24.0: the turn's step
                  ecuframe.Row(3.00, 3, 7, {"spark_all": 80})]     # 12.0: the load's fall
        self.assertEqual(closedflag.sides(rows, 35, turns, [], second),
                         [(2.0, 2400.0, None, 24.0, 24.75)])
        # three turns in 60 ms: no sample of one side alone
        rows = drive([(2, 60), (0.03, 35), (0.03, 60), (2, 35)])
        _, turns = closedflag.flips(rows, 35)
        _, second = spark_rows(rows, 12.0, 24.75, every=4)
        self.assertEqual([t for t, *_ in closedflag.sides(rows, 35, turns, [], second)], [])
        # and no sample within the window: the flip is left out
        self.assertEqual(closedflag.sides(drive([(2, 60), (2, 35)]), 35, turns[:1], [],
                                          [second[0], second[-1]]), [])

    def test_a_flip_with_one_side_unseen_is_left_out_and_no_frame_is_no_load(self):
        rows = drive([(2, 60), (2, 35)])
        _, turns = closedflag.flips(rows, 35)
        tel, second = spark_rows(rows, 12.0, 24.75)
        clear_only = [r for r in second if r.t < 2.0]
        self.assertEqual(closedflag.sides(rows, 35, turns, tel, clear_only), [])
        self.assertEqual(closedflag.sides(rows, 35, turns, [], second),
                         [(2.0, 2400.0, None, 12.0, 24.75)])

    def test_the_report_reads_the_step_by_speed_load_and_the_cells(self):
        rows = drive([(2, 60), (2, 35), (2, 60)])
        moving, turns = closedflag.flips(rows, 35)
        tel, second = spark_rows(rows, 12.0, 24.75)
        cap = {"name": "x_z1.txt", "floor": 35, "moving_min": moving / 60, "flips": 2,
               "chatter": 0, "episodes": 0, "turns": turns, "in_chatter": set(),
               "sides": closedflag.sides(rows, 35, turns, tel, second), "counts": (3, 2),
               "cuts": [(3.2, 0.8, 1.2, 2400.0, 50.0, 17), (3.3, 0.1, 1.2, 2400.0, 50.0, 27)]}
        out = io.StringIO()
        closedflag.report([cap], out=out)
        text = out.getvalue()
        self.assertIn("2 flips (20.0 a minute), 0 of them in chatter, 0 episodes", text)
        self.assertIn("    2,050-2,700 rpm            2    12.00    24.75   +12.75    100%", text)
        self.assertIn("    A6 30-36                   2    12.00    24.75   +12.75    100%", text)
        self.assertIn("    the cells moved            2    12.00    24.75   +12.75    100%", text)
        self.assertNotIn("1,550-2,050 rpm", text)
        self.assertIn("misfire counts with the car moving: 3, 2 of them within 0.6 s", text)
        self.assertIn("the fuel cut with the car moving: 2 times, 1 of them at a held pedal "
                      "(A6 over 22; 10.02 a minute)", text)
        out = io.StringIO()
        closedflag.report([dict(cap, sides=None)], out=out)
        self.assertIn("no 0x6B1: the spark each side not read", out.getvalue())


class Counts(unittest.TestCase):
    def test_a_count_follows_a_flip_within_its_time_with_the_car_moving(self):
        rows = drive([(2, 60), (2, 35), (2, 60)]) + drive([(2, 35)], 800.0, 0.0, t0=6.0)
        _, turns = closedflag.flips(rows, 35)

        def page3(t, n):
            return ecuframe.Row(t, 0, 3, {f"misf{c}": n if c == 1 else 0 for c in (1, 2, 3, 4)})

        # a count 0.3 s after the flip at 2.0 s, one 1.5 s after it, one standing
        tel = [page3(1.0, 0), page3(2.3, 1), page3(3.5, 2), page3(7.0, 3)]
        self.assertEqual(closedflag.counts(rows, turns, tel), (2, 1))
        self.assertEqual(closedflag.counts(rows, turns, []), (0, 0))


class Steady(unittest.TestCase):
    """The counts at a steady open pedal and a light load (the audit's
    K03.2: one selection, kept in the tool)."""

    @staticmethod
    def page3(t, n, cyl=4):
        return ecuframe.Row(t, 0, 3, {f"misf{c}": n if c == cyl else 0 for c in (1, 2, 3, 4)})

    def test_a_count_is_taken_a_second_after_the_flag_cleared_at_a_light_load(self):
        # closed to 2 s, open from then on: steady from 3 s
        rows = drive([(2, 35), (4, 60)], rpm=2200.0)
        tel = ([ecuframe.Row(t / 2 + 0.004, 0, 0, {"load": 36}) for t in range(12)]
               + [self.page3(1.0, 0), self.page3(2.5, 1), self.page3(4.0, 2), self.page3(5.0, 3)])
        tel.sort(key=lambda r: r.t)
        seconds, found = closedflag.steady(rows, 35, tel)
        self.assertAlmostEqual(seconds, 3.0, places=1)
        self.assertEqual([(t, c, a6) for t, c, _, a6, _ in found], [(4.0, 4, 36), (5.0, 4, 36)])
        self.assertAlmostEqual(found[0][4], 2.0, places=1)       # the flag clear for two seconds
        self.assertEqual(closedflag.by_cylinder(found), (0, 0, 0, 2))

    def test_the_load_the_speed_and_a_moving_car_bound_it(self):
        counts = [self.page3(1.0, 0), self.page3(4.0, 1)]
        for rpm, kmh, load, n in ((2200.0, 50.0, 36, 1), (2200.0, 50.0, 22, 1),
                                  (2200.0, 50.0, 48, 0), (2200.0, 50.0, 21, 0),
                                  (1700.0, 50.0, 36, 0), (2200.0, 0.0, 36, 0)):
            rows = drive([(6, 60)], rpm=rpm, kmh=kmh)
            tel = sorted([ecuframe.Row(t / 2 + 0.004, 0, 0, {"load": load}) for t in range(12)]
                         + counts, key=lambda r: r.t)
            seconds, found = closedflag.steady(rows, 35, tel)
            self.assertEqual(len(found), n, (rpm, kmh, load))
            self.assertEqual(seconds > 0, bool(n), (rpm, kmh, load))
        # no load heard within a second: nothing is read
        rows = drive([(6, 60)], rpm=2200.0)
        self.assertEqual(closedflag.steady(rows, 35, counts), (0.0, []))

    def test_the_report_says_the_seconds_and_the_counts_by_cylinder(self):
        out = io.StringIO()
        closedflag.steady_line(240.0, [(1.0, 4, 2200.0, 36, 5.0)], out)
        self.assertIn("240 s", out.getvalue())
        self.assertIn("1 / 2 / 3 / 4 0 / 0 / 0 / 1; cylinder 4 0.25 a minute", out.getvalue())


class Cuts(unittest.TestCase):
    @staticmethod
    def with_b1(rows, spans):
        return [(r[0], r[1], r[2], 0 if any(a <= r[0] < b for a, b in spans) else 39, *r[4:])
                for r in rows]

    def test_a_cut_is_b1_at_nought_dated_from_the_flag_and_named_by_the_load(self):
        # the pedal let go at 2 s, cut at 3.2; held at the switch from 6 s, cut at 7.2
        rows = self.with_b1(drive([(2, 60), (2, 35), (2, 60), (2, 36), (1, 60)]),
                            [(3.2, 4.0), (7.2, 7.5)])
        tel = [ecuframe.Row(3.1, 0, 0, {"load": 17}), ecuframe.Row(7.1, 1, 0, {"load": 27})]
        found = closedflag.cuts(rows, 35, tel)
        self.assertEqual([(t, round(long, 2), round(stood, 2), a6)
                          for t, long, stood, _, _, a6 in found],
                         [(3.2, 0.8, 1.2, 17), (7.2, 0.3, 1.2, 27)])
        self.assertEqual([c[0] for c in closedflag.held(found)], [7.2])
        # no load beside it: a cut, and not said to be at a held pedal
        self.assertEqual([c[5] for c in closedflag.cuts(rows, 35, [])], [None, None])
        self.assertEqual(closedflag.held(closedflag.cuts(rows, 35, [])), [])

    def test_a_standing_or_stopped_engine_has_no_cut(self):
        for rpm, kmh in ((0.0, 0.0), (800.0, 50.0), (2400.0, 0.0)):
            rows = self.with_b1(drive([(2, 35)], rpm, kmh), [(0, 9)])
            self.assertEqual(closedflag.cuts(rows, 35, []), [])


class OnTheCar(unittest.TestCase):
    """`109`, the last drive on release 6: the factory's released-pedal
    table above the idle's rows -- what release 7 is read against."""

    def test_109_steps_the_spark_twelve_degrees_at_every_turn(self):
        cap = closedflag.read(os.path.join(FIXTURES, "109_tel8r6c14b1_z1.txt"))
        self.assertEqual((cap["floor"], cap["flips"], cap["chatter"], cap["episodes"]),
                         (35, 367, 290, 19))
        cells = [clear - shut for _, rpm, load, shut, clear in cap["sides"]
                 if closedflag.in_cells(rpm, load)]
        self.assertEqual(len(cells), 192)
        self.assertEqual(sorted(cells)[len(cells) // 2], 12.0)
        self.assertEqual(sum(abs(s) >= 6.0 for s in cells), 190)
        self.assertEqual(cap["counts"], (4, 3))
        self.assertEqual((len(cap["cuts"]), len(closedflag.held(cap["cuts"]))), (23, 0))

    def test_115_turns_with_no_step_and_cuts_the_fuel_at_a_held_pedal(self):
        """The first drive on release 7: the step gone over the cells
        moved, the switch turning as before, and eleven of the overrun's
        fuel cuts at a pedal still held."""
        cap = closedflag.read(os.path.join(FIXTURES, "115_tel8r7_z1.txt"))
        self.assertEqual((cap["floor"], cap["flips"], cap["chatter"], cap["episodes"]),
                         (35, 1575, 1328, 40))
        cells = [clear - shut for _, rpm, load, shut, clear in cap["sides"]
                 if closedflag.in_cells(rpm, load)]
        self.assertEqual(len(cells), 1216)
        self.assertEqual(sorted(cells)[len(cells) // 2], 0.0)
        self.assertEqual(sum(abs(s) >= 6.0 for s in cells), 1)
        self.assertEqual(cap["counts"], (21, 19))
        self.assertEqual((round(cap["steady"][0]), closedflag.by_cylinder(cap["steady"][1])),
                         (43, (0, 0, 0, 0)))
        held = closedflag.held(cap["cuts"])
        self.assertEqual((len(cap["cuts"]), len(held)), (31, 11))
        self.assertTrue(all(23 <= c[5] <= 28 for c in held))
        # never before the flag had stood set for the ECU's own delay
        self.assertGreater(min(c[2] for c in cap["cuts"]), 0.75)

    def test_116_cuts_no_fuel_at_a_held_pedal(self):
        """The first drive on release 9: the switch turning as before, no
        step, and the overrun's cut only at a load of 22 or under, after a
        longer wait than release 7's 1.2 s."""
        cap = closedflag.read(os.path.join(FIXTURES, "116_tel8r9_z1.txt"))
        self.assertEqual((cap["floor"], cap["flips"], cap["chatter"], cap["episodes"]),
                         (35, 1286, 1120, 33))
        self.assertEqual(cap["counts"], (16, 12))
        self.assertEqual((round(cap["steady"][0]), closedflag.by_cylinder(cap["steady"][1])),
                         (181, (0, 0, 0, 1)))
        self.assertEqual((len(cap["cuts"]), closedflag.held(cap["cuts"])), (28, []))
        self.assertLessEqual(max(c[5] for c in cap["cuts"]), 22)
        stood = sorted(c[2] for c in cap["cuts"])
        self.assertGreater(stood[len(stood) // 2], 1.5)

    def test_136_counts_sixteen_on_cylinder_4_at_a_light_load(self):
        """Release 12's drive, four steps of fuel off cylinder 4 at a
        light load: sixteen counts on it in 469 s and none on the others
        (refuted.md D21, *Release 12's drive*; the audit's K03.2 -- a second
        script had 15)."""
        cap = closedflag.read(os.path.join(FIXTURES, "136_tel9r12drive_z1.txt"))
        seconds, found = cap["steady"]
        self.assertEqual((round(seconds), closedflag.by_cylinder(found)), (469, (0, 0, 0, 16)))
        self.assertTrue(all(a6 is not None and 22 <= a6 < 48 and stood >= 1.0 and rpm >= 1800
                            for _, _, rpm, a6, stood in found))

    def test_a_capture_without_the_second_frame_has_its_flips_alone(self):
        cap = closedflag.read(os.path.join(FIXTURES, "24_mafswap_drive_z1.txt"))
        self.assertEqual((cap["floor"], cap["flips"], cap["episodes"]), (38, 147, 6))
        self.assertIsNone(cap["sides"])
        self.assertIsNone(cap["steady"])


if __name__ == "__main__":
    unittest.main()
