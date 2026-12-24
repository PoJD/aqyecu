#!/usr/bin/env python3
"""Tests for loadstep.py -- the radiator fan's cycles on the bus and what they
do to the idle's scatter.

Made-up strokes hold the arithmetic: the forecast, the windows round a cycle,
a load that takes a known part of the noise, the errors. Three short captures
hold the rest: `110` (five cycles, the supply on 0x6B1), `20` (two, from the
days when no image sent a frame of its own), `126` (one, a `-tel9` image) and
`48` (the A/C, once).
"""

from __future__ import annotations

import io
import os
import random
import unittest
from unittest import mock

import loadstep
from idledips import FIXTURES

FAN = os.path.join(FIXTURES, "110_tel8r6c14s2_z1.txt")
OLD = os.path.join(FIXTURES, "20_postfix_final_z1.txt")
TEL9 = os.path.join(FIXTURES, "126_tel9r10kept_z1.txt")
AC = os.path.join(FIXTURES, "48_cattests_z1.txt")


def idle(seconds, scale=lambda t: 1.0, seed=1, sd=2.5):
    """(T, R): an idle at 800 rpm, a stroke every 37.5 ms, each remembering
    half of the one before, with a pattern of the four cylinders' own; the
    noise `sd` times `scale` of the time."""
    rng = random.Random(seed)
    T, R, y = [], [], 0.0
    for k in range(int(seconds / 0.0375)):
        t = k * 0.0375
        y = 0.5 * y + rng.gauss(0.0, sd * scale(t))
        T.append(t)
        R.append(800.0 + (1.5, -2.0, 0.5, 0.0)[k % 4] + y)
    return T, R


class Made(loadstep.Strokes):
    """A `Strokes` of made-up T and R, the cylinders by their count."""

    def __init__(self, T, R):
        self.T, self.R, self.named = T, R, True
        self.cyl = [k % 4 + 1 for k in range(len(R))]
        self.known = [True] * len(R)
        self.surprise = loadstep.forecast(R, self.known)
        self.step = [None] + [max(abs(b - a) - 3.0, 0.0) for a, b in zip(R, R[1:])]


def cycle(strokes, on, off, t1):
    a, b, c = loadstep.sides([(on, off)], 0, 0.0, t1)
    return {"at": on, "off_at": off, "volts": None, "fuel": [None, None],
            "on": loadstep.sums(strokes, a),
            "before": loadstep.sums(strokes, b), "after": loadstep.sums(strokes, c)}


class Forecast(unittest.TestCase):

    def test_what_is_left_is_the_noise_put_in(self):
        T, R = idle(400)
        e = [v for v in loadstep.forecast(R, [True] * len(R)) if v is not None]
        self.assertAlmostEqual((sum(v * v for v in e) / len(e)) ** 0.5, 2.5, delta=0.05)
        # the cylinders' own pattern is in the forecast, not in what is left
        for q in range(4):
            self.assertAlmostEqual(sum(e[q::4]) / len(e[q::4]), 0.0, delta=0.05)

    def test_a_stroke_after_one_not_known_has_no_forecast(self):
        T, R = idle(60)
        known = [True] * len(R)
        known[500] = False
        e = loadstep.forecast(R, known)
        self.assertEqual([i for i in range(490, 515) if e[i] is None], [500, 501, 502, 503, 504])
        self.assertEqual(loadstep.forecast(R[:50], known[:50]), [None] * 50)

    def test_the_equations_are_solved(self):
        x = loadstep.solve([[0.0, 2.0, 1.0], [1.0, 1.0, 0.0], [3.0, 0.0, 1.0]], [7.0, 3.0, 6.0])
        for got, want in zip(x, (1.0, 2.0, 3.0)):
            self.assertAlmostEqual(got, want)


class Windows(unittest.TestCase):

    def test_the_time_read_round_a_cycle(self):
        on, before, after = loadstep.sides([(100.0, 120.0)], 0, 0.0, 300.0)
        self.assertEqual((on, before, after), ([(104.0, 119.0)], [(68.0, 98.0)], [(142.0, 172.0)]))
        # the next cycle ends the time after, the last one starts the time before
        events = [(70.0, 78.0), (100.0, 120.0), (150.0, 170.0)]
        on, before, after = loadstep.sides(events, 1, 0.0, 300.0)
        self.assertIsNone(before)                       # 96 to 98 s is too short
        self.assertIsNone(after)                        # 142 to 148 s as well
        self.assertIsNone(loadstep.sides([(100.0, 110.0)], 0, 0.0, 300.0)[0])

    def test_a_span_less_others(self):
        self.assertEqual(loadstep.less((0.0, 10.0), [(2.0, 3.0), (8.0, 12.0)]),
                         [(0.0, 2.0), (3.0, 8.0)])
        self.assertEqual(loadstep.less((0.0, 10.0), [(-1.0, 11.0)]), [])

    def test_a_switch_on_from_the_start_or_never_off_is_no_switching(self):
        s = [(0.0, True), (1.0, False), (2.0, True), (3.0, True), (4.0, False), (5.0, True)]
        self.assertEqual(loadstep.switchings(s), [(2.0, 4.0)])


class Asked(unittest.TestCase):

    def test_a_switching_asked_for_is_not_cut_out_as_the_fan(self):
        # the finder takes the A/C's own time for a fan the coolant denies, from where the
        # speed has come back down (`53`); another load's, away from it, is cut out
        data = {"e": [(0.0,), (400.0,)], "supply": [], "fuel_ul": [],
                "ac": [(0.0, False), (150.0, True), (200.0, False)]}
        seen = []
        real = loadstep.sides
        with (mock.patch.object(loadstep, "stretches", lambda *a, **k: [(0, 2)]),
              mock.patch.object(loadstep, "fan_cycles",
                                lambda *a: [(157.0, 199.5, False), (235.0, 240.0, False)]),
              mock.patch.object(loadstep, "Strokes", lambda *a: Made(*idle(400))),
              mock.patch.object(loadstep, "sides",
                                lambda *a: seen.append(real(*a)) or seen[-1])):
            rows = loadstep.cycles(data, ac=True)
        self.assertEqual(len(rows), 1)
        on, before, after = seen[0]
        self.assertEqual(on, [(175.0, 199.0)])      # settled, to a second before its end
        self.assertEqual(before, [(118.0, 148.0)])
        self.assertEqual(after, [(222.0, 234.0)])

    def test_a_load_held_by_hand_for_ten_seconds_is_read(self):
        # five seconds of it: the steering near its stop (docs/proposals.md A8)
        data = {"e": [(0.0,), (400.0,)], "supply": [], "fuel_ul": [], "ac": []}
        holds = [(60.0 + 60.0 * k, 70.0 + 60.0 * k) for k in range(5)]
        with (mock.patch.object(loadstep, "stretches", lambda *a, **k: [(0, 2)]),
              mock.patch.object(loadstep, "fan_cycles", lambda *a: [(110.0, 128.0, True)]),
              mock.patch.object(loadstep, "Strokes", lambda *a: Made(*idle(400)))):
            rows = loadstep.cycles(data, holds)
        # the one that fell into the fan's run is left out, though the fan stopped as it ended
        self.assertEqual([r["at"] for r in rows], [60.0, 180.0, 240.0, 300.0])

    def test_which_step_is_the_load_asked_for(self):
        same = loadstep.itself
        self.assertTrue(same((60.5, 82.0, False), (60.0, 70.0)))       # its end found late
        self.assertTrue(same((60.5, 71.0, True), (60.0, 70.0)))
        self.assertFalse(same((60.5, 82.0, True), (60.0, 70.0)))       # the fan came on with it
        self.assertFalse(same((40.0, 71.0, False), (60.0, 70.0)))      # `53`: the fan before it
        self.assertTrue(same((157.0, 199.5, False), (150.0, 200.0), ac=True))
        self.assertFalse(same((235.0, 240.0, False), (150.0, 200.0), ac=True))


class Ratio(unittest.TestCase):

    def test_a_load_that_takes_a_fifth_of_the_noise(self):
        ons = [(60.0 + 110.0 * k, 80.0 + 110.0 * k) for k in range(20)]
        scale = lambda t: 0.8 if any(a <= t < b for a, b in ons) else 1.0  # noqa: E731
        strokes = Made(*idle(2300, scale))
        rows = []
        for k in range(len(ons)):
            a, b, c = loadstep.sides(ons, k, 0.0, 2300.0)
            rows.append({"at": ons[k][0], "off_at": ons[k][1], "volts": None,
                         "fuel": [None, None], "on": loadstep.sums(strokes, a),
                         "before": loadstep.sums(strokes, b),
                         "after": loadstep.sums(strokes, c)})
        ratio, err = loadstep.ratios(rows), loadstep.errors([[r] for r in rows])
        self.assertAlmostEqual(ratio[0], 0.8, delta=0.03)
        self.assertLess(err[0], 0.02)
        for q in range(4):
            self.assertAlmostEqual(ratio[4 + q], 0.8, delta=0.06)
        control = loadstep.ratios(rows, ("after",), ("before",))[0]
        self.assertAlmostEqual(control, 1.0, delta=0.03)
        out = io.StringIO()
        loadstep.verdict(ratio[0], err[0], out=out)
        self.assertTrue(out.getvalue().startswith("the load calms the idle"))

    def test_one_cycle_still_has_an_error_and_no_load_reads_as_none(self):
        strokes = Made(*idle(300))
        r = cycle(strokes, 100.0, 130.0, 300.0)
        ratio, err = loadstep.ratios([r]), loadstep.errors([[r]])
        self.assertGreater(err[0], 0.02)
        self.assertLess(abs(ratio[0] - 1.0), 3.0 * err[0])
        out = io.StringIO()
        loadstep.verdict(1.01, 0.02, out=out)
        self.assertTrue(out.getvalue().startswith("no effect of the load seen"))

    def test_a_ratio_of_one_is_read_with_the_scatter_beside_it(self):
        def said(ratio, off, **kw):
            out = io.StringIO()
            loadstep.verdict(ratio, 0.02, off, out, **kw)
            return out.getvalue()
        self.assertIn("the roughness is gone, or another load was on", said(1.0, 2.2))
        self.assertIn("the calm under load is gone, not the roughness", said(1.0, 2.7))
        self.assertNotIn("roughness", said(0.84, 2.7))            # as before: no more to say
        self.assertNotIn("roughness", said(1.0, 2.2, fan=False))  # the figures are the fan's


class Captures(unittest.TestCase):

    def test_five_cycles_of_the_fan_and_none_where_it_did_not_run(self):
        data = loadstep.read(FAN)
        rows = loadstep.cycles(data)
        for r, (on, off) in zip(rows, ((118.8, 136.8), (238.3, 255.6), (352.6, 369.6),
                                       (469.8, 486.7), (582.6, 599.8))):
            self.assertAlmostEqual(r["at"], on, delta=1.0)
            self.assertAlmostEqual(r["off_at"], off, delta=1.0)
            self.assertAlmostEqual(r["volts"], -0.15, delta=0.05)
            self.assertAlmostEqual(r["fuel"][1] / r["fuel"][0], 1.035, delta=0.02)
        self.assertEqual(len(rows), 5)
        ratio, err = loadstep.ratios(rows), loadstep.errors([[r] for r in rows])
        self.assertAlmostEqual(ratio[0], 0.82, delta=0.03)      # numpy, on its own: 0.82
        self.assertLess(ratio[0] + 3.0 * err[0], 1.0)
        self.assertAlmostEqual(ratio[3], 0.63, delta=0.05)
        # the end of the capture left off
        self.assertEqual([round(r["at"]) for r in loadstep.cycles(data, until=400.0)],
                         [round(r["at"]) for r in rows[:3]])
        # a load said to be on while the fan rests: nothing
        sham = loadstep.cycles(data, [(a + 60.0, a + 80.0) for a in (118.8, 238.3, 352.6, 469.8)])
        self.assertEqual(len(sham), 4)
        r, e = loadstep.ratios(sham)[0], loadstep.errors([[x] for x in sham])[0]
        self.assertLess(abs(r - 1.0), 3.0 * e)

    def test_a_capture_with_no_frame_of_the_ecus_and_one_of_a_tel9_image(self):
        out = io.StringIO()
        got = []
        for path in (OLD, TEL9):
            rows = loadstep.cycles(loadstep.read(path))
            loadstep.report(os.path.basename(path), [rows], out)
            got.append(rows)
        self.assertEqual([len(x) for x in got], [2, 1])
        self.assertAlmostEqual(got[0][0]["at"], 54.6, delta=1.0)
        self.assertIsNone(got[0][0]["volts"])
        self.assertLess(got[1][0]["volts"], -0.05)
        self.assertIn("20_postfix_final_z1.txt: 2 of the fan, on for", out.getvalue())
        self.assertIn("scatter of a stroke, rpm", out.getvalue())

    def test_the_air_conditioning_is_read_once_the_speed_has_settled(self):
        rows = loadstep.cycles(loadstep.read(AC), ac=True)
        self.assertEqual([(round(r["at"]), round(r["off_at"])) for r in rows], [(487, 601)])
        self.assertLess(loadstep.ratios(rows)[0], 0.85)
        # far more of a load than the fan's 3 to 4 %: 13 % here
        self.assertGreater(rows[0]["fuel"][1] / rows[0]["fuel"][0], 1.08)


if __name__ == "__main__":
    unittest.main()
