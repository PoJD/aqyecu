"""tools/tunestep.py: what it reads of one step of the tuning over CAN, and
what it says next (docs/engine-health/refuted.md D21, *Found by driving*, *The spark over CAN*).

The fuel's windows are made up from a known imbalance and the way to the
probe; the captures of a -tel9 image are pieces of older ones sent again in
its frames (`test_busframes.reframed()`)."""
import collections
import io
import math
import os
import random
import tempfile
import unittest

import canlog
import probedrive
import tunestep as ts
from busframes import m59tune
from test_busframes import FIXTURES, piece, reframed, write

EN = ts.TEXT["en"]
NOUGHT = (0,) * m59tune.CELLS
DRIVE = "109_tel8r6c14b1_z1.txt"


def cells(**steps):
    """The 22 cells: cells(fuel_1_part=1, full_5000=2)."""
    out = [0] * m59tune.CELLS
    for k, v in steps.items():
        out[ts.NAMES.index(k.replace("_", " "))] = v
    return tuple(out)


def windows(seconds, level, noise=0.0, t0=0.0, rpm=2300.0, load=55.0, seed=1):
    """`probedrive.Window`s whose cylinders stand `level` steps from it."""
    g, lag, way = ts.LAW
    r, out = random.Random(seed), []
    for i in range(int(round(seconds / probedrive.WINDOW_S))):
        d = 20.0
        z = ts.as_ripple(level + complex(r.gauss(0, noise), r.gauss(0, noise))) * g * \
            probedrive.way(rpm, load, lag, *way)
        out.append(probedrive.Window(t0 + i * probedrive.WINDOW_S, rpm, load, (z * d, d), (0j, d)))
    return out


def made(fuel=(), pull=None, knock=(), stood=NOUGHT, fell=None, name="x_z1.txt", at=(4900, 4800)):
    """A `Round`, `stood` from its start on; the guard fallen at `fell`, the
    engine at `at` (rpm, its stretch)."""
    spans = [(0.0, stood, False)] + ([(fell, stood, True)] if fell is not None else [])
    return ts.Round(name, 10, spans, "TEMP", ts.fuel_of(fuel),
                    collections.Counter(pull or {}), list(knock),
                    None if fell is None else (fell, *at))


class TheFuel(unittest.TestCase):
    def test_a_known_imbalance_comes_back_in_steps(self):
        s, z, e = ts.reading(ts.fuel_of(windows(240, complex(-3.5, -2.6), noise=3.0)))
        self.assertAlmostEqual(s, 240, delta=0.5)
        self.assertAlmostEqual(z.real, -3.5, delta=0.4)
        self.assertAlmostEqual(z.imag, -2.6, delta=0.4)
        self.assertEqual(e, (ts.FUEL_ERR, ts.FUEL_ERR))         # never under a drive's own

    def test_only_where_the_part_cells_act_whole(self):
        for rpm, load in ((1900, 55), (2700, 55), (2300, 39), (2300, 75)):
            self.assertEqual(ts.fuel_of(windows(10, 1.0, rpm=rpm, load=load)), [])

    def test_the_two_contrasts_make_ripples_of_their_own(self):
        """The night of 23-24/12 (`120`-`130`, refuted.md D21): what stood, and the
        ripple's size there, mV at 2,350 rpm and A6 57 -- which no age of the
        probe's sample changes. The maps feed -3 and -3 there, the engine's own
        part is -3.65 and +0.06."""
        z = complex(-3.5, 2.0)
        self.assertAlmostEqual(abs(ts.as_steps(ts.as_ripple(z)) - z), 0.0, places=9)
        g, lag, way = ts.LAW
        mv = abs(g * probedrive.way(2350, 57, lag, *way)) * 1e3
        for four, read, err in (((0, 0, 0, 0), 9.98, 0.60), ((1, 2, -1, -2), 5.83, 1.00),
                                ((0, 0, 0, 0), 9.81, 0.82), ((1, 2, -1, -2), 5.67, 0.44),
                                ((3, 4, -3, -4), 8.04, 0.96), ((3, 1, -1, -4), 2.12, 0.48),
                                ((3, 2, -1, -4), 0.50, 0.44)):
            level = complex(-3 + four[0] - four[3] - 3.65, -3 + four[1] - four[2] + 0.06)
            self.assertLess(abs(mv * abs(ts.as_ripple(level)) - read), 0.5 * err, four)

    def test_the_drive_of_109_reads_far_from_level(self):
        """1 less 4 near six steps and 2 less 3 near two on the maps as they
        were: the night of 23-24/12 has them at 6.7 and 2.9 by the ripple's
        size; on `109` the age of the probe's sample slipped by 3 ms
        (refuted.md D21, *The mixture by cylinder off the idle*)."""
        got = ts.read(os.path.join(FIXTURES, DRIVE))
        self.assertEqual(got.spans, [(0.0, NOUGHT, False)])
        s, z, _ = ts.reading(got.fuel)
        self.assertGreater(s, 120)
        self.assertAlmostEqual(z.real, -5.5, delta=0.8)
        self.assertAlmostEqual(z.imag, -1.9, delta=0.8)

    def judge(self, four, level, seconds=240, noise=0.0, **before):
        """The two verdicts with `four` standing at `level`; `before`:
        states already read, s_0_0_0_0=level."""
        states = {tuple(int(x.replace("m", "-")) for x in k.split("_")[1:]):
                  ts.fuel_of(windows(240, v)) for k, v in before.items()}
        states[four] = ts.fuel_of(windows(seconds, level, noise=noise))
        return [ts.judge_fuel(four, ts.by_contrast(states, k), k, EN) for k in (0, 1)]

    def test_off_by_more_than_a_step_it_names_the_cells(self):
        one, two = self.judge((0, 0, 0, 0), complex(-3.5, -2.6))
        self.assertEqual((one.word, one.asks), ("go", {1: 1, 4: -1}))
        self.assertEqual((two.word, two.asks), ("go", {2: 1, 3: -1}))
        one, two = self.judge((1, 2, -1, -2), complex(1.2, -0.9), s_0_0_0_0=complex(-2.2, -3.4))
        self.assertEqual((one.word, one.asks), ("go", {4: -1}))        # 1 less 4 down by one
        self.assertEqual((two.word, two.asks), ("go", {2: 3}))

    def test_level_within_half_a_step_and_the_error_is_done(self):
        self.assertEqual([v.word for v in self.judge((1, 2, -1, -2), complex(-0.7, 0.6))],
                         ["done", "done"])
        read = {0: (240.0, 0.9, 0.6)}              # as loose as that: never level
        self.assertEqual(ts.judge_fuel((0, 0, 0, 0), read, 0, EN).word, "more")

    def test_a_move_that_is_not_the_one_asked_for_stops_it(self):
        one, two = self.judge((1, 2, -1, -2), complex(-1.8, 0.2), s_0_0_0_0=complex(-3.5, -2.6))
        self.assertEqual((one.word, one.asks, two.word), ("stop", {}, "done"))
        self.assertIn("+1.7 read where +3 was asked", one.why)
        a = made(fuel=windows(240, complex(-3.5, -2.6)))
        b = made(fuel=windows(240, complex(-1.8, 1.3)),
                 stood=cells(fuel_1_part=1, fuel_2_part=2, fuel_3_part=-1, fuel_4_part=-2))
        got, text = said(a, b, spark=False)
        self.assertEqual((got[1, 4].word, got[2, 3].word), ("stop", "go"))
        self.assertNotIn("--cell", text)           # the scale is one: neither pair is moved

    def test_too_little_or_too_loose_is_said(self):
        for v in self.judge((0, 0, 0, 0), complex(-3.5, -2.6), seconds=100):
            self.assertEqual((v.word, v.asks), ("more", {}))
            self.assertIn("80 s more", v.why)
        for v in self.judge((0, 0, 0, 0), 0j, noise=60.0):
            self.assertEqual((v.word, v.why), ("more", "60 s more"))

    def test_further_off_than_before_goes_back(self):
        one, _ = self.judge((2, 2, -1, -2), complex(1.4, 0.0), s_1_2_m1_m2=complex(0.4, 0.0))
        self.assertEqual(one.word, "back")
        self.assertEqual(len(one.asks), 1)

    def test_a_contrast_both_sides_of_level_ends_at_the_nearer(self):
        one, _ = self.judge((2, 2, -1, -2), complex(-0.9, 0.0), s_3_2_m1_m2=complex(1.0, 0.0))
        self.assertEqual((one.word, one.asks), ("done", {}))

    def test_the_four_keep_their_sum_and_their_limits(self):
        for four in ((0, 0, 0, 0), (1, 2, -1, -2), (7, 0, 0, -4), (7, 7, -4, -4)):
            for k in (0, 1):
                for by in (-2, -1, 1, 2):
                    new, got = ts.shifted(four, k, by)
                    after = [new.get(c, four[c - 1]) for c in (1, 2, 3, 4)]
                    a, b = ts.PAIRS[k]
                    self.assertEqual(after[a - 1] - after[b - 1]
                                     - (four[a - 1] - four[b - 1]), got)
                    self.assertTrue(all(m59tune.FUEL_PART[0] <= v <= m59tune.FUEL_PART[1]
                                        for v in after))
                    self.assertTrue(all(abs(x - y) <= 1 for x, y in zip(after, four)))
                    if abs(got) == 2:
                        self.assertEqual(sum(after), sum(four))
        self.assertEqual(ts.shifted((7, 0, 0, -4), 0, 1), ({}, 0))


class TheSpark(unittest.TestCase):
    def judge(self, step, **reads):
        """at_1=(seconds, knocks): the reads of a row's steps."""
        got = {(int(k[3:].replace("m", "-")),):
               [s, collections.Counter({2: n}), 0.0, 0, False] for k, (s, n) in reads.items()}
        v = ts.judge_spark((step,), got, EN)
        return v.word, v.asks

    def test_nought_goes_on_as_it_is(self):
        self.assertEqual(self.judge(0), ("go", (1,)))

    def test_twenty_seconds_clean_or_a_minute_within_the_limit_go_on(self):
        self.assertEqual(self.judge(1, at_1=(19.0, 0))[0], "more")
        self.assertEqual(self.judge(1, at_1=(21.0, 0)), ("go", (2,)))
        self.assertEqual(self.judge(1, at_1=(21.0, 1))[0], "more")
        self.assertEqual(self.judge(1, at_1=(61.0, 1)), ("go", (2,)))

    def test_two_knocks_go_back_whatever_the_time(self):
        self.assertEqual(self.judge(2, at_2=(5.0, 2)), ("back", (1,)))
        self.assertEqual(self.judge(2, at_2=(66.0, 2)), ("back", (1,)))
        self.assertEqual(self.judge(2, at_2=(67.0, 2)), ("go", (3,)))

    def test_the_step_under_one_that_was_over_wants_its_minute(self):
        self.assertEqual(self.judge(1, at_1=(45.0, 0), at_2=(9.0, 2))[0], "more")
        self.assertEqual(self.judge(1, at_1=(60.0, 1), at_2=(9.0, 2)), ("done", None))
        self.assertEqual(self.judge(0, at_1=(9.0, 2)), ("done", None))

    def test_the_last_step_the_ecu_takes(self):
        top = m59tune.SPARK_MOST
        self.assertEqual(self.judge(top, **{f"at_{top}": (25.0, 0)})[0], "more")
        self.assertEqual(self.judge(top, **{f"at_{top}": (65.0, 0)}), ("done", None))

    def test_a_fallen_guard_adds_nothing_and_its_stretch_goes_back(self):
        stood = cells(full_5000=2, full_4600=-1)
        self.assertEqual(ts.rows_at(stood, False, 4800), (2,))
        self.assertEqual(ts.rows_at(stood, True, 4800), (0,))
        self.assertEqual(ts.rows_at(stood, True, 4300), (-1,))
        got, text = said(made(pull={(4800, (2,), False): 6.0, (4800, (0,), False): 30.0},
                              knock=[(50.0, 2, 4800, (2,), False)], stood=stood, fell=50.1))
        self.assertEqual((got[4800].word, got[4800].why), ("back", "the guard fell here"))
        self.assertIn("THE GUARD FELL at 50 s of x_z1.txt, 4,900 rpm", text)
        self.assertNotIn("full 5000=1", text)            # first two pulls and the key
        self.assertIn("a step a request: full 4600 -1; full 5000 +1", text)

    def test_a_guard_fallen_without_a_knock_counted_is_over_for_good(self):
        """The audit of 23/12: nine degrees between two frames, or a stored
        retard put back, is no knock to `ecuframe.knocks()`."""
        stood = cells(full_4000=3, full_4600=3, full_5000=3)
        fell = made(pull={(4300, (3,), False): 2.0}, stood=stood, fell=24.0, at=(4500, 4300))
        after = made(pull={(b, (3,), w): 65.0 for b in (3000, 4300, 4800) for w in (False, True)},
                     stood=stood)
        got, text = said(fell, after, fuel=False)
        self.assertEqual([got[b].word for b in (3000, 4300, 4800)], ["go", "back", "go"])
        self.assertIn("NOT TO BE KEPT YET: 4,300-4,800 rpm is over the limit", text)
        self.assertNotIn("MAY BE KEPT", text)
        self.assertIn("the way back up, a step a request: full 4000 +1, +2, +3;", text)

    def test_a_knock_over_5300_sends_the_row_at_5000_back(self):
        got, text = said(made(pull={(4800, (2,), False): 25.0, (5300, (2,), False): 25.0},
                              knock=[(k, 3, 5300, (2,), False) for k in (10.0, 20.0)],
                              stood=cells(full_5000=2)))
        self.assertEqual((got[4800].word, got[4800].asks), ("back", (1,)))
        self.assertIn('--cell "full 5000=1"', text)
        self.assertNotIn("5600", text)                   # never asked for


KMH = {3: 20.2, 4: 26.4, 5: 32.7}                 # a 1,000 rpm


def pull(gear, rpm=(3000, 5300), seconds=16.0, throttle=250, t0=0.0):
    """A `knockbus.Drive` of one pull at full throttle, a frame every 10 ms."""
    n = int(seconds * 100)
    speeds = [rpm[0] + (rpm[1] - rpm[0]) * i / n for i in range(n)]
    return ts.knockbus.Drive([(t0 + i / 100, r, throttle, 0, 0, 0, 0, KMH[gear] * r / 1000)
                              for i, r in enumerate(speeds)])


class TheCylinders(unittest.TestCase):
    """Each cylinder's own spark (release 16 on; plan.md, *C72*): 4 first, then 1; forty
    seconds without a knock of its own go on, its first knock two steps back and done."""
    FULL = (0,) * ts.FULL_CELLS

    def judge(self, c, step, secs=0.0, knocks=None, full=None):
        full = self.FULL if full is None else full
        v = ts.judge_cyl(c, step, full, {(c, step, full): secs},
                         {(c, k, full): n for k, n in (knocks or {}).items()}, EN)
        return v.word, v.asks

    def test_forty_seconds_clean_go_on(self):
        self.assertEqual(self.judge(4, 0), ("go", 1))                  # nought is known
        self.assertEqual(self.judge(4, 1, 39.0), ("more", None))
        self.assertEqual(self.judge(4, 1, 40.0), ("go", 2))

    def test_the_first_knock_is_two_steps_back_and_done(self):
        self.assertEqual(self.judge(1, 4, 12.0, {4: 1}), ("back", 3))
        self.assertEqual(self.judge(1, 3, 0.0, {4: 1}), ("back", 2))
        self.assertEqual(self.judge(1, 2, 0.0, {4: 1}), ("done", None))
        self.assertEqual(self.judge(1, 1, 0.0, {1: 1}), ("back", 0))   # never under nought
        self.assertEqual(self.judge(1, 0, 0.0, {1: 1}), ("done", None))
        self.assertEqual(self.judge(1, 1, 50.0, {4: 1}), ("go", 2))    # after a key: back up to it
        self.assertEqual(self.judge(1, 0, 0.0, {0: 1}), ("done", None))    # it knocks at nought
        self.assertEqual(self.judge(1, -1, 99.0), ("done", None))      # later than nought: left

    def test_the_last_step_wants_a_hundred_seconds(self):
        top = m59tune.SPARK_MOST
        self.assertEqual(self.judge(4, top, 60.0), ("more", None))
        self.assertEqual(self.judge(4, top, 100.0), ("done", None))

    def test_a_common_step_moved_begins_the_seconds_anew(self):
        other = (0, 1) + (0,) * (ts.FULL_CELLS - 2)
        v = ts.judge_cyl(4, 1, other, {(4, 1, self.FULL): 90.0}, {(4, 2, self.FULL): 1}, EN)
        self.assertEqual((v.word, v.asks), ("more", None))

    def states(self, stood, secs=None, own=None, four=(0.0, 0)):
        st = ts.cyl_state(stood, False)
        return ({(c, st[0][c - 1], st[1]): s for c, s in (secs or {}).items()},
                {(c, k, st[1]): n for (c, k), n in (own or {}).items()}, {st: list(four)})

    def test_four_first_then_one_and_the_others_stay_the_maps(self):
        got = ts.judge_cyls(NOUGHT, False, self.states(NOUGHT), EN)
        self.assertEqual({c: (v.word, v.asks) for c, v in got.items()}, {4: ("go", 1), 1: ("more", None)})
        self.assertIn("cylinder 4 first", got[1].why)
        stood = cells(cyl_4=7)
        got = ts.judge_cyls(stood, False, self.states(stood, {4: 120.0}), EN)
        self.assertEqual({c: (v.word, v.asks) for c, v in got.items()}, {4: ("done", None), 1: ("go", 1)})
        stood = cells(cyl_4=7, cyl_3=1)                               # a cell off nought is read
        self.assertEqual(list(ts.judge_cyls(stood, False, self.states(stood, {4: 120.0}), EN)), [4, 1, 3])

    def test_the_four_over_the_limit_or_a_fallen_guard_stop_it(self):
        stood = cells(cyl_4=3)
        got = ts.judge_cyls(stood, False, self.states(stood, {4: 50.0}, four=(50.0, 2)), EN)
        self.assertEqual({v.word for v in got.values()}, {"stop"})
        self.assertIn("2 in 50 s", got[4].why)
        got = ts.judge_cyls(stood, False, self.states(stood, {4: 50.0}, four=(50.0, 1)), EN)
        self.assertEqual(got[4].word, "go")
        got = ts.judge_cyls(stood, True, self.states(stood, {4: 50.0}), EN)
        self.assertEqual({v.word for v in got.values()}, {"stop"})
        got = ts.judge_cyls(NOUGHT, False, self.states(NOUGHT, four=(50.0, 3)), EN)   # nought: the map's own
        self.assertEqual(got[4].word, "go")

    def test_a_fallen_guard_asks_for_no_cylinder_s_step(self):
        """The audit's A027.4: the common step added, the guard fallen, the
        cylinders' cells at nought -- cylinder 4 was told GO ON."""
        stood = cells(full_4600=1)
        got = ts.judge_cyls(stood, True, self.states(stood, {4: 50.0}), EN)
        self.assertEqual({v.word for v in got.values()}, {"stop"})
        st = ts.cyl_state(stood, False)
        r = made(stood=stood, fell=1.0, pull={(4300, (1,), True): 80.0})
        r = r._replace(release=16, cyl=({(4, 0, st[1]): 40.0}, {}, {st: [40.0, 0]}))
        got, text = said(r, fuel=False)
        self.assertEqual(got["cyl", 4].word, "stop")
        self.assertNotIn('--cell "cyl', text)
        self.assertEqual(text.splitlines()[-1], "NOT TO BE KEPT YET: the guard has fallen")

    def test_one_line_on_keeping_for_the_whole_record(self):
        """The audit's A027.4: a KEEP stores every cell, and the common spark's
        "may be kept" stood under the cylinders' "not yet"."""
        stood = cells(full_4600=1, cyl_4=2)
        st = ts.cyl_state(stood, False)

        def last(secs):
            r = made(stood=stood, pull={(4300, (1,), True): 80.0})
            r = r._replace(release=16, cyl=({(4, 2, st[1]): secs}, {}, {st: [secs, 0]}))
            text = said(r, fuel=False)[1]
            self.assertEqual(text.count("KEPT"), 1, text)
            return text.splitlines()[-1]
        self.assertEqual(last(40.0), "NOT TO BE KEPT YET: cylinder 4's own step is not done")
        only = made(stood=cells(cyl_4=2))._replace(release=16, cyl=(
            {(4, 2, ts.cyl_state(cells(cyl_4=2), False)[1]): 10.0}, {}, {}))
        self.assertEqual(said(only, fuel=False)[1].splitlines()[-1],
                         "NOT TO BE KEPT YET: cylinder 4's own step is not done")
        for lang in ts.TEXT:
            self.assertEqual(sum(w in said(only, fuel=False, lang=lang)[1] for w in ("KEPT", "ULOŽIT", "NEUKLÁDAT")), 1)

    def test_the_report_names_the_request(self):
        stood = cells(cyl_4=2, full_4600=1)
        st = ts.cyl_state(stood, False)
        r = made(stood=stood)._replace(release=16, cyl=({(4, 2, st[1]): 44.0}, {}, {st: [44.0, 0]}))
        got, text = said(r, fuel=False)
        self.assertEqual((got["cyl", 4].word, got["cyl", 1].word), ("go", "more"))
        self.assertIn("Now: full 4600 +1, cyl 4 +2", text)
        self.assertIn("Each cylinder's own spark at full load, 4,300-5,900 rpm", text)
        self.assertIn('--cell "cyl 4=3"', text)
        self.assertEqual(text.count("KEPT"), 1)                         # one line for the whole record
        self.assertIn("NOT TO BE KEPT YET: 4,300-4,800 rpm has 0 s of 60 at its step", text)
        old = made(stood=cells(full_4600=1))                           # release 10: no cylinder's cell
        self.assertNotIn("cylinder", said(old, fuel=False)[1])
        for lang in ts.TEXT:
            self.assertIn("cyl 4=3", said(r, fuel=False, lang=lang)[1])

    OWN17 = cells(cyl_1=3, cyl_2=-2, cyl_3=-1, cyl_4=2)      # release 17's own four

    def found(self, stood, secs=None, own=None, four=(0.0, 0), fell=False):
        got = ts.judge_cyls(stood, fell, self.states(stood, secs, own, four), EN, ts.found_of(17))
        return {c: (v.word, v.asks) for c, v in got.items()}

    def test_release_17_s_own_four_are_the_search_s_end(self):
        """plan.md, *Release 17*: the four found on release 16 are the image's
        default set; a step is read on 100 s, three knocks of a cylinder's own
        in them take it one step back, and no step earlier is ever named."""
        self.assertEqual(ts.found_of(17), (3, -2, -1, 2))
        self.assertEqual(tuple(ts.m59img.own_tune(17)[1]), self.OWN17)
        self.assertIsNone(ts.found_of(16))
        self.assertIsNone(ts.found_of(None))
        every = {c: 100.0 for c in (1, 2, 3, 4)}
        self.assertEqual(self.found(self.OWN17), {c: ("more", None) for c in (1, 2, 3, 4)})
        self.assertEqual(self.found(self.OWN17, {c: 99.0 for c in (1, 2, 3, 4)}, four=(99.0, 0)),
                         {c: ("more", None) for c in (1, 2, 3, 4)})
        self.assertEqual(self.found(self.OWN17, every, four=(100.0, 0)),
                         {c: ("done", None) for c in (1, 2, 3, 4)})
        # nought on release 16 goes on; here cylinder 3, later than the map, is read like the others
        self.assertEqual(self.found(self.OWN17, every, {(1, 3): 2, (3, -1): 1}, four=(100.0, 3)),
                         {c: ("done", None) for c in (1, 2, 3, 4)})

    def test_on_release_17_a_cylinder_that_knocks_again_and_again_goes_a_step_back(self):
        every = {c: 100.0 for c in (1, 2, 3, 4)}
        got = self.found(self.OWN17, every, {(1, 3): 3}, four=(100.0, 3))
        self.assertEqual(got, {1: ("back", 2), 2: ("done", None), 3: ("done", None), 4: ("done", None)})
        got = self.found(self.OWN17, {c: 30.0 for c in (1, 2, 3, 4)}, {(2, -2): 3}, four=(30.0, 3))
        self.assertEqual(got[2], ("back", -3))                         # three at once: not waited for
        self.assertEqual(got[1], ("more", None))
        long = {c: 300.0 for c in (1, 2, 3, 4)}                        # three in 300 s are 0.1 a 10 s
        self.assertEqual(self.found(self.OWN17, long, {(2, -2): 3}, four=(300.0, 3))[2], ("done", None))
        # the four together over 0.3 a 10 s on a hundred seconds: the one with the most of its own
        got = self.found(self.OWN17, every, {(2, -2): 2, (1, 3): 1, (3, -1): 1}, four=(100.0, 4))
        self.assertEqual(got, {1: ("done", None), 2: ("back", -3), 3: ("done", None), 4: ("done", None)})
        got = self.found(self.OWN17, every, {(2, -2): 2, (1, 3): 2}, four=(100.0, 4))
        self.assertEqual((got[1], got[2]), (("back", 2), ("done", None)))   # of two alike the earlier one
        got = self.found(self.OWN17, {c: 50.0 for c in (1, 2, 3, 4)}, {(2, -2): 2, (1, 3): 1}, four=(50.0, 3))
        self.assertEqual({w for w, _ in got.values()}, {"more"})        # three in 50 s: a hundred first
        self.assertEqual({w for w, _ in self.found(self.OWN17, every, fell=True).values()}, {"stop"})
        floor = cells(cyl_1=3, cyl_2=m59tune.SPARK_LEAST, cyl_3=-1, cyl_4=2)
        self.assertEqual(self.found(floor, every, {(2, m59tune.SPARK_LEAST): 4}, four=(100.0, 4))[2],
                         ("stop", None))

    def test_the_report_on_release_17(self):
        def round_(stood, kind, own=None, four=0):
            state = ts.cyl_state(stood, False)
            return made(stood=stood, pull={(4300, (0,), False): 120.0, (4800, (0,), False): 120.0,
                                           (3000, (0,), False): 60.0})._replace(
                release=17, kind=kind, cyl=({(c, state[0][c - 1], state[1]): 120.0 for c in (1, 2, 3, 4)},
                                            {(c, state[0][c - 1], state[1]): n for c, n in (own or {}).items()},
                                            {state: [120.0, four]}))
        got, text = said(round_(self.OWN17, "DEFAULT"), fuel=False)
        self.assertEqual({got["cyl", c].word for c in (1, 2, 3, 4)}, {"done"})
        self.assertEqual({got[b].word for b in ts.ROWS if ts.ROWS[b]}, {"done"})   # nought goes on on release 16
        self.assertIn("the image's own four, cylinders 1 / 2 / 3 / 4: +3 / -2 / -1 / +2", text)
        self.assertNotIn("--cell", text)
        self.assertEqual(text.splitlines()[-1], "The image's own spark stands: nothing to keep.")
        got, text = said(round_(self.OWN17, "DEFAULT", {1: 4}, 4), fuel=False)
        self.assertEqual(got["cyl", 1].word, "back")
        self.assertIn('--cell "cyl 1=2"', text)
        self.assertNotIn('--cell "full', text)
        back = cells(cyl_1=2, cyl_2=-2, cyl_3=-1, cyl_4=2)
        got, text = said(round_(back, "TEMP"), fuel=False)
        self.assertEqual(text.splitlines()[-1],
                         "WHAT STANDS MAY BE KEPT: nothing in it is earlier than the image's own")
        got, text = said(round_(back, "TEMP", {2: 5}, 5), fuel=False)
        self.assertEqual(text.splitlines()[-1], "NOT TO BE KEPT YET: a step back is still to be asked for")
        for lang in ts.TEXT:
            self.assertIn("cyl 2=-3", said(round_(back, "TEMP", {2: 5}, 5), fuel=False, lang=lang)[1])
            self.assertEqual(sum(w in said(round_(back, "TEMP"), fuel=False, lang=lang)[1]
                                 for w in ("KEPT", "ULOŽIT")), 1)

    def test_the_state_under_a_fallen_guard_adds_nothing(self):
        stood = cells(cyl_4=2, cyl_1=-1, full_4600=1, full_5000=-2)
        self.assertEqual(ts.cyl_state(stood, False)[0], (-1, 0, 0, 2))
        self.assertEqual(ts.cyl_state(stood, True)[0], (-1, 0, 0, 0))
        self.assertEqual(sorted(ts.cyl_state(stood, True)[1]), [-2] + [0] * (ts.FULL_CELLS - 1))


class WhatIsCounted(unittest.TestCase):
    HEARD = [[i / 25 for i in range(500)]] * 4        # each cylinder's, to the twentieth second

    def counted(self, stood, drive, load=142, heard=HEARD, fell=None):
        spans = [(0.0, stood, False)] + ([(fell, stood, True)] if fell is not None else [])
        out, left = ts.pulls_of(drive, spans, lambda t: 10.0, lambda t: load, heard)
        return {k[:2]: round(v, 1) for k, v in out.items()}, round(left, 1)

    def test_the_seconds_of_4th_and_5th_alone(self):
        four, left = self.counted(NOUGHT, pull(4))
        self.assertEqual((sum(four.values()), left), (15.0, 0.0))     # the first second is never read
        self.assertEqual(self.counted(NOUGHT, pull(5))[0], four)
        self.assertEqual(self.counted(NOUGHT, pull(3)), ({}, 15.0))

    def test_only_where_the_step_acts(self):
        """Between 3,000 and 4,000 rpm the step runs up from nought (the audit
        of 23/12: 20 s of the stretch were 2 to 7 at the step judged)."""
        four, left = self.counted(cells(full_4000=6, full_4600=6, full_5000=6), pull(4))
        self.assertAlmostEqual(four[3000, (6,)], (4300 - 3750) / 2300 * 16, delta=0.4)
        self.assertAlmostEqual(four[4300, (6,)], 500 / 2300 * 16, delta=0.2)
        self.assertGreater(left, 3.0)
        # at a load where the maps stand at the best already nothing is added, nothing read
        self.assertEqual(self.counted(cells(full_4600=4), pull(4, (4400, 4700)), load=110)[0], {})

    def test_without_the_retards_nothing_is_known(self):
        self.assertEqual(self.counted(NOUGHT, pull(4), heard=[]), ({}, 15.0))
        self.assertEqual(self.counted(NOUGHT, pull(4), heard=[[]] * 4), ({}, 15.0))
        half = self.counted(NOUGHT, pull(4), heard=[[i / 25 for i in range(200)]] * 4)      # to 8 s
        self.assertAlmostEqual(half[1], 16.0 - 8.0 - ts.HEARD_S, delta=0.1)

    def test_one_cylinder_not_heard_is_nothing_known_of_the_four(self):
        """The audit's A027.3: the four's times were pooled, and three cylinders
        heard gave the fourth its seconds without a knock."""
        three = self.HEARD[:3] + [[]]
        self.assertEqual(self.counted(NOUGHT, pull(4), heard=three), ({}, 15.0))
        late = self.HEARD[:3] + [[i / 25 for i in range(200)]]                             # 4's to 8 s
        self.assertAlmostEqual(self.counted(NOUGHT, pull(4), heard=late)[1], 16.0 - 8.0 - ts.HEARD_S, delta=0.1)
        self.assertTrue(ts.fresh(self.HEARD, 5.0))
        self.assertFalse(ts.fresh(three, 5.0))
        self.assertFalse(ts.fresh(self.HEARD[:3], 5.0))

    def test_a_knock_is_laid_to_the_step_that_acted(self):
        stood = cells(full_4600=4)
        self.assertEqual(ts.placed(stood, False, 4250, 142), 4300)    # the row at 4,000 has none
        self.assertEqual(ts.placed(stood, False, 4900, 142), 4300)
        self.assertEqual(ts.placed(stood, True, 4250, 142), 3000)     # fallen: nothing acted
        self.assertEqual(ts.placed(stood, False, 4250, 90), 3000)
        self.assertEqual(ts.placed(cells(full_5000=3), False, 5450, 142), 5300)
        self.assertIsNone(ts.placed(NOUGHT, False, 2500, 142))

    def test_the_guard_s_fall_is_where_the_retard_came_to_six_degrees(self):
        stood, drive = cells(full_4000=3, full_4600=3, full_5000=3), pull(4)
        spans = [(0.0, stood, False), (9.4, stood, True)]
        at = lambda t: 3000 + 2300 * t / 16  # noqa: E731
        up = [(9.0, 0.0), (9.04, 9.0), (9.3, 9.0)]
        t, rpm, b = ts.fall_of(spans, [up, [(9.0, 0.0)]], drive, lambda t: 142)
        self.assertEqual((t, b), (9.04, 4300) if at(9.04) >= 4300 else (9.04, 3000))
        self.assertAlmostEqual(rpm, at(9.04), delta=3)
        self.assertEqual(ts.fall_of(spans, [[]], drive, lambda t: 142)[0], 9.4)    # never seen to rise
        self.assertIsNone(ts.fall_of(spans[:1], [up], drive, lambda t: 142))


def said(*rounds, **kw):
    out = io.StringIO()
    got = ts.report(rounds, out=out, **kw)
    return got, out.getvalue()


class TheReport(unittest.TestCase):
    def test_two_rounds_of_the_fuel(self):
        a = made(fuel=windows(240, complex(-3.5, -2.6)))
        b = made(fuel=windows(240, complex(-0.6, 0.3)),
                 stood=cells(fuel_1_part=1, fuel_2_part=2, fuel_3_part=-1, fuel_4_part=-2))
        got, text = said(a, b, spark=False)
        self.assertEqual({k: v.word for k, v in got.items()}, {(1, 4): "done", (2, 3): "done"})
        self.assertIn("Now: fuel 1 part +1, fuel 2 part +2, fuel 3 part -1, fuel 4 part -2 "
                      "(until the ignition goes off)", text)
        self.assertIn("+1/+2/-1/-2", text)
        self.assertIn("the last change of 1 less 4: +2.9 read, +3 asked", text)
        self.assertIn("Nothing to ask for: everything read is done", text)

    def test_the_last_line_says_whether_it_may_be_kept(self):
        last = lambda *r: said(*r, fuel=False)[1].splitlines()[-1]  # noqa: E731
        r = made(pull={(4800, (1,), False): 30.0, (4800, (1,), True): 4.0,
                       (4300, (2,), False): 61.0, (4300, (2,), True): 8.0},
                 stood=cells(full_5000=1, full_4600=2))
        self.assertEqual(last(r), "NOT TO BE KEPT YET: 4,800-5,300 rpm has 34 s of 60 at its step")
        r.pull[4800, (1,), False] = 65.0
        self.assertIn("4 s of 5 in air of 20 C and over at 4,800-5,300 rpm", last(r))
        r.pull[4800, (1,), True] = 9.0           # each row its five, the two not twenty
        self.assertIn("NOT TO BE KEPT YET: 17 s of 20 in air of 20 C and over, pulls", last(r))
        r.pull[4800, (2,), True] = 30.0          # another step's warm air is not this one's
        self.assertIn("17 s of 20", last(r))
        r.pull[4800, (1,), True] = 13.0
        self.assertEqual(last(r), "THE SPARK AS IT STANDS MAY BE KEPT: 21 s of it in air of 20 C "
                                  "and over, no knock")
        r.knock.append((9.0, 2, 4800, (1,), True))
        self.assertIn("it knocked in air of 20 C and over at 4,800-5,300 rpm", last(r))
        self.assertNotIn("KEPT", said(made(pull=r.pull), fuel=False)[1])      # nought: nothing added

    def test_both_languages_say_the_same(self):
        self.assertEqual(*(sorted(ts.TEXT[k]) for k in ("en", "cs")))
        for lang in ts.TEXT:
            self.assertEqual(tuple(ts.TEXT[lang]["kind"]), m59tune.KINDS)
        r = made(fuel=windows(240, complex(-3.5, -2.6)), pull={(3000, (1,), True): 25.0},
                 knock=[(9.0, 1, None, None, False)], stood=cells(full_4000=1), fell=99.0)
        for lang in ts.TEXT:
            got, text = said(r, lang=lang)
            self.assertEqual(got[3000].asks, (2,))
            self.assertIn('--cell "fuel 1 part=1"', text)


class ACapture(unittest.TestCase):
    """A piece of a drive with a pull in it, as it was and in the new frames."""
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.dir.cleanup)
        path = os.path.join(FIXTURES, DRIVE)
        drive = ts.knockbus.Drive(ts.tipinscan.read(path, canlog.parse_file(path)))
        k = next(r[0] - s for r, s in zip(drive.rows, drive.since)     # the first that lasts in 4th
                 if s is not None and s > 6.0 and ts.knockbus.gear_of(r[1], r[7]) == 4)
        cls.old = piece(DRIVE, k - 20, k + 15)
        cls.stood = cells(full_5000=2, full_4600=2, full_4000=1, full_3000=1, fuel_1_part=1)

    def read(self, frames, name="p_z1.txt", release=None):
        path = os.path.join(self.dir.name, name)
        write(frames, path)
        return ts.read(path, release)

    def test_the_seconds_and_the_knocks_are_the_older_frames(self):
        a = self.read(self.old)
        rec = m59tune.record(self.stood, kind=m59tune.KINDS.index("TEMP"), release=6, number=3)
        b = self.read(reframed(self.old, tune=rec))
        self.assertEqual(a.release, 6)
        self.assertEqual([s[1:] for s in b.spans], [(self.stood, False)])
        self.assertGreater(sum(a.pull.values()), 3.0)

        def by_stretch(r):
            out = collections.Counter()
            for (stretch, _, warm), s in r.pull.items():
                out[stretch, warm] += round(s, 3)
            return {k: round(v, 1) for k, v in out.items()}
        self.assertEqual(by_stretch(a), by_stretch(b))
        self.assertEqual(len(a.knock), len(b.knock))
        self.assertEqual((a.fall, b.fall), (None, None))
        self.assertTrue(all(set(k[1]) <= {0} for k in a.pull))
        self.assertTrue(all(k[1] == ts.rows_at(self.stood, False, k[0]) for k in b.pull))
        self.assertIn("full 5000 +2", said(b)[1])

    def test_a_record_that_is_not_whole_is_not_taken_for_nought(self):
        rec = m59tune.record(self.stood, release=10, number=3)        # the capture says 6
        r = self.read(reframed(self.old, tune=rec))
        self.assertEqual(r.spans, [])
        got, text = said(r)
        self.assertIsNone(got)
        self.assertIn("nothing is read", text)
        self.assertNotIn("Fuel", text)
        self.assertEqual(self.read(reframed(self.old, tune=rec), release=10).spans[0][1],
                         self.stood)


class TheLimits(unittest.TestCase):
    def test_the_rows_and_the_law_are_the_tools_they_come_from(self):
        self.assertEqual(tuple(ts.ROWS), ts.knockbus.GEAR_BANDS)
        for rows in ts.ROWS.values():
            for r in rows:
                self.assertIn(f"full {r}", ts.NAMES)
        g, lag, way = ts.LAW
        self.assertAlmostEqual(abs(g) * 1e3, 4.36, delta=0.05)
        self.assertAlmostEqual(abs(g * probedrive.way(2350, 57, lag, *way)) * 1e3, 1.55, delta=0.02)
        self.assertEqual((lag, len(way)), (ts.LAW_LAG, 3))
        self.assertFalse(ts.over(1, 40.0))
        self.assertTrue(ts.over(2, 0.0))
        self.assertTrue(math.isinf(ts.reading(ts.fuel_of(windows(50, 1.0)))[2][0]))


if __name__ == "__main__":
    unittest.main()
