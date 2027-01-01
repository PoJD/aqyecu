#!/usr/bin/env python3
"""The gate before a write (preflash.py; README.md, *The gate before a
write*): the verdicts kept and what refuses one. No ECU image: the checks
themselves need the owner's, and are run on the very image to be written."""

import ast
import contextlib
import hashlib
import io
import json
import math
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cylfuel         # noqa: E402
import m59ecu          # noqa: E402
import m59img          # noqa: E402
import preflash as p   # noqa: E402
import sparkmap        # noqa: E402
from preflash import t   # noqa: E402

SHA = "ab" * 32
engine = p.engine                   # as it is, where a test puts another in its place


def standing():
    """An image that stands on a jump to itself, its air meter's curve a
    straight line: 10 units a reading from no flow at the 51st."""
    img = bytearray(b"\xFF" * 0x40000)
    img[0x2080:0x2082] = b"\x27\xFE"
    for i in range(256):
        img[p.METER + 2 * i:p.METER + 2 * i + 2] = (p.NO_FLOW + 10 * (i - 51)).to_bytes(2, "little")
    return bytes(img)


def verdict(**more):
    return {"format": p.FORMAT, "passed": True,
            "checks": [{"check": n, "passed": True, "run": True, "words": ""} for n, _, _ in p.CHECKS], **more}


class TheUpshift(unittest.TestCase):
    """`upshift()` on made-up moments: what it lets through of the throttle
    model's load and of an old cap."""

    def said(self, bad=0, kept=1.2, stuck=False, cut=0.0, before_cut=None, end=148):
        import m59shift
        asked = []

        def shifts(img, moments, factor):
            asked.append((img, len(moments), factor))
            c = before_cut if img == b"before" else cut
            return ([m59shift.Moment(m, c, 122 if i < bad and img != b"before" else end, 0,
                                     0.9 if i < bad else 0.0, kept if i < bad else 0.0, stuck and i < bad, "")
                     for i, m in enumerate(moments)], 16.5, 0)
        image = mock.Mock(img=b"image")
        with mock.patch.object(m59shift, "shifts", shifts):
            ok, words = p.upshift(image, (b"before", ()) if before_cut is not None else None, "learnt")
        return ok, words, asked

    def test_a_hundred_moments_at_the_factor_asked_for(self):
        ok, words, asked = self.said()
        self.assertTrue(ok, words)
        self.assertEqual(asked, [(b"image", 100, 124)])

    def test_the_models_load_at_as_many_as_chance_has_it(self):
        self.assertTrue(self.said(bad=2)[0])
        self.assertTrue(self.said(bad=p.MODEL_MOST)[0])
        self.assertFalse(self.said(bad=p.MODEL_MOST + 1)[0])

    def test_the_models_load_for_longer_than_the_diagnosis_fails_at_one(self):
        self.assertFalse(self.said(bad=1, kept=2.0)[0])
        ok, words, _ = self.said(bad=1, kept=3.0, stuck=True)
        self.assertFalse(ok)
        self.assertIn("for good", words)

    def test_an_old_cap_fails_where_the_image_before_was_not_cut(self):
        self.assertFalse(self.said(cut=0.4, before_cut=0.0)[0])
        self.assertTrue(self.said(cut=0.4, before_cut=0.4)[0])
        self.assertTrue(self.said(cut=0.4)[0])                       # nothing beside it: said, not judged
        self.assertFalse(self.said(end=120)[0])

    def test_every_moment_on_the_models_load_for_good_fails(self):
        # the audit's A027.2: a hundred moments ending at 132 with the guard still on behind 3 s more
        import m59shift
        cases = [m59shift.Moment(i / 100, 0, 132, 132, 0.9, 3.0, True, "low") for i in range(100)]
        with mock.patch.object(m59shift, "shifts", return_value=(cases, 0, 0)):
            ok, words = p.upshift(mock.Mock(img=b""), None, "reset")
        self.assertFalse(ok)
        self.assertIn("at the end of 100", words)
        self.assertIn("for good", words)
        self.assertIn("on the meter's at none", words)

    def test_a_moment_is_named_by_the_guard_not_by_its_load(self):
        import m59shift
        M = m59shift.Moment
        # one moment for good on a load as high as the others': format 11 saw nothing
        cases = [M(0.0, 0, 148, 148, 0.9, 3.0, True, "")] + [M(i / 100, 0, 148, 148, 0, 0, False, "") for i in range(1, 100)]
        with mock.patch.object(m59shift, "shifts", return_value=(cases, 0, 0)):
            self.assertFalse(p.upshift(mock.Mock(img=b""), None, "learnt")[0])
        # the guard clear and the load under the others', or the meter's load short of the full one
        cases = [M(0.0, 0, 140, 140, 0, 0, False, "")] + [M(i / 100, 0, 148, 148, 0, 0, False, "") for i in range(1, 100)]
        with mock.patch.object(m59shift, "shifts", return_value=(cases, 0, 0)):
            ok, words = p.upshift(mock.Mock(img=b""), None, "learnt")
        self.assertFalse(ok)
        self.assertIn("THE GUARD CLEAR AND THE LOAD UNDER THE OTHERS' at 1 (0.00)", words)
        cases = [M(0.0, 0, 148, 148, 0, 0, False, "")] + [M(i / 100, 0, 129, 129, 0, 0, False, "") for i in range(1, 100)]
        with mock.patch.object(m59shift, "shifts", return_value=(cases, 0, 0)):
            self.assertFalse(p.upshift(mock.Mock(img=b""), None, "learnt")[0])

    def test_both_factors_are_checks_of_the_gate(self):
        self.assertEqual([a for _, f, a in p.CHECKS if f is p.upshift], ["reset", "learnt"])


class TheVerdict(unittest.TestCase):
    def why(self, v):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({SHA: v} if v else {}, f)
        self.addCleanup(os.unlink, f.name)
        return p.refusal(SHA, f.name)

    def test_a_whole_passed_one_lets_the_image_be_written(self):
        self.assertIsNone(self.why(verdict()))

    def test_none_and_no_file_refuse(self):
        self.assertIn("no verdict", self.why(None))
        self.assertIn("no verdict", p.refusal(SHA, os.path.join(tempfile.gettempdir(), "no such.json")))

    def test_one_of_older_checks_refuses(self):
        self.assertIn("run them again", self.why(verdict(format=p.FORMAT - 1)))

    def test_a_failed_check_refuses_whatever_the_sum_says(self):
        v = verdict()
        v["checks"][3]["passed"] = False
        self.assertIn("did not pass", self.why(v))
        self.assertIn("did not pass", self.why(verdict(passed=False)))

    def test_a_check_left_out_refuses(self):
        v = verdict()
        v["checks"].pop()
        self.assertIn("leaves checks out", self.why(v))

    def test_one_that_does_not_say_what_was_run_refuses(self):
        v = verdict()
        del v["checks"][5]["run"]
        self.assertIn("which checks were run", self.why(v))


class TheChecksNotRun(unittest.TestCase):
    """A check that has nothing to run on says so in a field of the verdict
    (format 15, docs/proposals.md F31): to format 14 only its words told it,
    and the audit's A030.5 found two of five missed."""

    def test_every_early_return_of_a_check_says_so(self):
        """A check that measured passes on what it found, never on a bare True
        behind an `if`: such a return goes through `nothing_for`."""
        with open(p.__file__, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        checks = {f.__name__ for _, f, _ in p.CHECKS}
        bare, through = [], 0
        for f in (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in checks):
            for n in (n for n in ast.walk(f) if isinstance(n, ast.Return)):
                v = n.value
                if isinstance(v, ast.Tuple) and isinstance(v.elts[0], ast.Constant) and v.elts[0].value is True \
                        and f.name != "places":                 # its last line, every byte held
                    bare.append((f.name, n.lineno))
                through += isinstance(v, ast.Call) and getattr(v.func, "id", "") == "nothing_for"
        self.assertEqual(bare, [])
        self.assertGreater(through, 15)

    def test_the_verdict_keeps_it(self):
        self.assertEqual(p.nothing_for("none"), (True, "none", {"not_run": True}))
        image = mock.Mock(sends=False)
        self.assertEqual(p.in_time_held(image, None, (6150, 0))[2], {"not_run": True})
        self.assertEqual(p.summary({"a check": {"not_run": True}})["passes"], [])


class TheHeldPass(unittest.TestCase):
    """The original, the image on its own tuning and on set 0 weighed alike
    (format 15, docs/proposals.md F31)."""

    def weighed(self, goes=True, rpm=6150, slot=2):
        own, ran = {11: 2}, []

        class Desk:
            def __init__(self, img):
                self.img, self.time, self.held, self.log = img, 0.0, {}, []
                self.cells, self.analog = dict(own) if img == b"image" else {}, {}
                ran.append(self)

            def run(self, s):
                self.time += s
                self.log.append(s)

            def drive(self, speed):
                pass

            def crank(self, rpm):
                self.rpm = rpm

            def hold(self, a, v):
                self.held[a] = v

        def ask(e, data):
            if goes:
                e.cells = {}
        image = mock.Mock(img=b"image", orig=b"original", sends=True, release=p.tune.EDGE_FIRST)
        cells = lambda e: [e.cells.get(i, 0) for i in range(p.tune.CELLS)]      # noqa: E731
        with mock.patch.multiple(p, engine=lambda img, rpm: Desk(img), ask=ask, tunes=lambda i: True,
                                 cyls=lambda i: True, own_cells=lambda i: own, number=lambda e: 1,
                                 record=lambda e, i: {"whole": True, "fell": False, "cells": cells(e), "set": 1,
                                                      "kind": "DEFAULT", "number": 0, "refused": False, "release": 18},
                                 passes=lambda e, since: 11.2 if e.img == b"original" else 11.9,
                                 own_reset=lambda e: []):
            return p.in_time_held(image, None, (rpm, slot)), ran

    def test_the_three_wait_alike_and_the_slot_is_the_one_asked(self):
        (ok, words, figures), ran = self.weighed()
        self.assertTrue(ok, words)
        n = len(p.PASS_PHASES)
        self.assertEqual(len(ran), 2 * 3 * n)                   # two retards: the original, its own, set 0
        for k in range(3):                                      # ... each begun at the same moments
            self.assertEqual([e.log for e in ran[k * n:(k + 1) * n]], [e.log for e in ran[:n]])
        self.assertEqual(len({tuple(e.log) for e in ran}), n)
        self.assertEqual({tuple(e.held) for e in ran}, {(p.RETARDS[2],)})
        self.assertEqual([e.cells for e in ran[:3 * n:n]], [{}, {11: 2}, {}])
        self.assertEqual(len(figures["passes"]), 4)
        self.assertIn("on cylinder 4, its own tuning", figures["passes"][0]["load"])

    def test_the_means_decide_and_the_spread_is_kept(self):
        """The audit's A035.7: one run over the limit is the moment it began at, the mean over it is the image."""
        was = [11.20, 11.25, 11.22, 11.25]
        fits, words, row = p.by_phase(6150, "x", [12.06, 11.95, 11.98, 12.00], was)
        self.assertTrue(fits, words)
        self.assertEqual((row["runs"], row["from"], row["to"], row["now"], row["may"]), (4, 11.95, 12.06, 12.0, 12.03))
        self.assertFalse(p.by_phase(6150, "x", [12.06, 12.05, 12.02, 12.04], was)[0])

    def test_a_set_not_taken_is_not_weighed(self):
        with self.assertRaisesRegex(p.OffThePoint, "the tuning before the retard"):
            self.weighed(goes=False)

    def test_every_cylinder_where_a_pass_is_nearest_its_limit(self):
        self.assertEqual({k for r, k in p.HELD_ON if r == 6150}, {0, 1, 2, 3})


class TheStored(unittest.TestCase):
    def test_every_verdict_kept_is_of_a_released_image(self):
        with open(os.path.join(p.HERE, "tel_releases.json"), encoding="utf-8") as f:
            text = f.read()
        for sha, v in p.verdicts().items():
            self.assertIn(sha, text)
            self.assertEqual(v["passed"], all(c["passed"] for c in v["checks"]))


class WithoutTheSideFile(unittest.TestCase):
    """No verdict without the owner's side file: the desk then leaves
    injections and sparks out."""

    def run_main(self, side, recipe=("--recipe", "a recipe")):
        """(what `main` says, the checks run, the verdicts stored) with the
        file beside the original, where the environment says, or nowhere."""
        ran = []
        with tempfile.TemporaryDirectory() as of, tempfile.TemporaryDirectory() as other, \
                mock.patch.dict(os.environ):
            os.environ.pop(m59ecu.WHERE, None)
            orig, stored = os.path.join(of, "original.bin"), os.path.join(other, "stored.json")
            with open(orig, "wb") as f:
                f.write(standing())
            path = os.path.join({"beside": of}.get(side, other), m59ecu.EXTRAS)
            if side:
                with open(path, "w", encoding="utf-8") as f:
                    f.write('{"leave": [["C700"]]}')
            if side == "said":
                os.environ[m59ecu.WHERE] = path
            with mock.patch.multiple(p, ORIGINAL_SHA256=hashlib.sha256(standing()).hexdigest(), VERDICTS=stored,
                                     verdicts=lambda: {}, judge=lambda *a, **k: ran.append(a) or [("a", True, "w")]), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try:
                    said = p.main([orig, orig, "--write", *recipe])
                except SystemExit as x:
                    said = str(x)
            return said, len(ran), os.path.exists(stored)

    def test_nothing_is_run_and_nothing_stored(self):
        said, ran, stored = self.run_main(None)
        self.assertRegex(said, "^no desk_extras.json beside ORIG, nor where M59_DESK_EXTRAS says")
        self.assertEqual((ran, stored), (0, False))

    def test_with_it_the_checks_run(self):
        for side in ("beside", "said"):
            self.assertEqual(self.run_main(side), (0, 1, True))

    def test_no_verdict_without_the_recipe_the_image_is_held_to(self):
        self.assertEqual(self.run_main("beside", recipe=()), ("2", 0, False))


class TheEngineGiven(unittest.TestCase):
    """What every check starts from: the car's own pace, the car's own air."""

    def test_every_check_runs_at_the_cars_pace(self):
        """*The maintainer*, 24/12/2026: the slowed ECU has to manage it too."""
        self.assertEqual(p.engine(standing(), wait=0.001).cpu.wait, m59ecu.CAR_WAIT)
        with open(p.__file__, encoding="utf-8") as f:
            self.assertNotRegex(f.read(), r"\.pace\((?!2\))[^)]|\.waits\(|Ecu\([^)]*wait=")     # 2: slower than the car

    def test_the_air_is_read_wherever_the_multiplexer_stands(self):
        """The program reads the meter every millisecond, 466 of a thousand
        times with the multiplexer at another place than 0."""
        e = p.engine(standing(), wait=0.001)
        e.rpm = 800
        want = 51 + p.AIR_OF_LOAD * p.IDLE * 800 / 10
        for place in range(8):
            e.m[0xE03D] = place
            self.assertEqual(e.volts(0) >> 2, round(want))
        e.rpm = 0
        self.assertEqual(e.volts(0) >> 2, 51)                # a still engine draws none

    def test_the_engine_does_not_knock(self):
        """An empty channel reads 512, to the knock control a knock at every
        stroke: its last step, 15 degCA, on all four cylinders."""
        e = p.engine(standing(), wait=0.001)
        for place in range(8):
            e.m[0xE03D] = place
            self.assertEqual(e.volts(7), p.QUIET)

    def test_the_meter_is_the_cars_whatever_the_images_curve(self):
        bent = bytearray(standing())
        bent[p.METER + 200:p.METER + 512] = b"\x00\x30" * 156
        with mock.patch.object(p, "_original", standing()):
            self.assertEqual(p.meter(bytes(bent))(130, 5000), p.meter(standing())(130, 5000))

    def test_full_throttle_between_its_speeds(self):
        self.assertEqual([p.full(r) for r in (500, 3000, 3375, 6000, 7000)],
                         [p.FULL[1000], p.FULL[3000], (p.FULL[3000] + p.FULL[3750]) / 2, p.FULL[6000], p.FULL[6000]])


class TheSpeeds(unittest.TestCase):
    """`sweep`: how long a pass may take is the original's to say."""

    class Sender:
        """An ECU that sends the factory's four frames every `ms` of a table by engine speed."""
        def __init__(self, ms):
            self.ms, self.time, self.sent, self.resets, self.analog = ms, 0.0, [], [], {}

        def crank(self, rpm):
            self.rpm = rpm

        def run(self, seconds):
            end = self.time + seconds
            while self.rpm and self.time < end:
                said = b"\0\0" + (4 * self.rpm).to_bytes(2, "little") + bytes(4)
                self.sent += [(self.time, i, said) for i in p.FACTORY]
                self.time += self.ms.get(self.rpm, 10.0) / 1000
            self.time = end

    def swept(self, factory, ours):
        ecus = {b"orig": self.Sender(factory), b"img": self.Sender(ours)}
        with mock.patch.object(p, "engine", lambda img, rpm: ecus[img]):
            return p.sweep(mock.Mock(img=b"img", orig=b"orig", sends=False), None, (40, p.HALF))

    def test_the_factorys_own_pass_is_the_measure_where_it_is_over_its_10_ms(self):
        """At 4,500 rpm and a light load the original takes 10.3 to 10.5 ms
        itself; 47 bursts in half a second, 10.6 ms, was asked of every image."""
        ok, words, figures = self.swept({4500: 10.27, 5500: 11.23, 6200: 12.12},
                                        {4500: 10.97, 5500: 11.81, 6200: 12.79})
        self.assertTrue(ok, words)
        self.assertIn("11.0 at 4,500 (the original's 10.3)", words)
        load = figures["passes"][0]["load"]
        self.assertIn(load, ("a light load", "full throttle"))
        self.assertEqual(figures, {"passes": [                         # every pass over 10 ms, with what it may be
            {"rpm": 4500, "load": load, "now": 10.97, "was": 10.27, "may": 11.07},
            {"rpm": 5500, "load": load, "now": 11.81, "was": 11.23, "may": 13.89},
            {"rpm": 6200, "load": load, "now": 12.79, "was": 12.12, "may": 13.89}]})
        ok, words, *_ = self.swept({4500: 10.27}, {4500: 11.2})
        self.assertFalse(ok)
        self.assertIn("at 4500 rpm a pass 11.20 ms, the original's 10.27", words)

    def test_where_the_original_keeps_its_10_ms_an_image_has_to(self):
        self.assertTrue(self.swept({}, {3500: 10.6, 4500: 10.6})[0])
        for rpm in (800, 3500, 4500):
            self.assertIn(f"at {rpm} rpm a pass 10.70 ms", self.swept({}, {rpm: 10.7})[1])

    def test_no_pass_at_speed_longer_than_it_was_let_be(self):
        self.assertTrue(self.swept({6200: 12.1}, {6200: 13.8})[0])          # `in_time` is closer there
        self.assertFalse(self.swept({6200: 13.5}, {6200: 14.0})[0])


class TheProcessorStopped(unittest.TestCase):
    def test_an_image_that_does_not_start_fails_every_check(self):
        got = p.judge(b"\xFF" * 0x40000, b"\xFF" * 0x40000)
        self.assertEqual({n for n, ok, _ in got if not ok}, {n for n, _, _ in p.CHECKS})


class TheComparison(unittest.TestCase):
    A = ((80.0,) * 4, (8000.0,) * 4, 90)

    def test_apart(self):
        b = ((80.0, 80.0, 81.5, 80.0), (8000.0, 8160.0, 8000.0, 8000.0), 90)
        self.assertEqual(p.apart(self.A, b), (1.5, 0.020000000000000018))
        self.assertEqual(p.apart(self.A, ((80.0,) * 3, (1.0,) * 4, 0)), (999.0, None))
        self.assertIsNone(p.apart(self.A, ((80.0,) * 4, (0.0,) * 4, 90))[1])
        self.assertEqual(p.apart(((80.0,) * 4, (0.0,) * 4, 9), ((80.0,) * 4, (0.0,) * 4, 9)), (0.0, 0.0))

    def test_a_scattered_point_has_to_meet_once(self):
        far = ((82.0,) * 4, (8000.0,) * 4, 90)
        self.assertIsNone(p.nearest([self.A, far], [far]))
        self.assertEqual(p.nearest([self.A], [far])[0], 2.0)


class TheTimedSparks(unittest.TestCase):
    """The marks' times against the coils': a charge of 4 ms before each spark."""

    @staticmethod
    def found(times):
        """The sparks `sparks_of` finds in the log of two coils that let go in turn at `times`."""
        log = [(0.0, 3, 0)]
        for k, at in enumerate(times):
            log += [(at - 4e-3, 3 & ~(1 << k % 2), 30), (at, 3, 58)]
        return p.sparks_of(mock.Mock(coils=log), 0)

    def said(self, due, times, now=1.0, teeth=9.0):
        """The marks' times `teeth` teeth of 1.25 ms behind them."""
        return p.unfired([{"due": d, "set": teeth * 1250, "newest": 1250} for d in due],
                         [at for at, _ in self.found(times)], now)

    def test_a_spark_is_the_coil_let_go(self):
        self.assertEqual(self.found([.1, .14]), [(.1, 58), (.14, 58)])

    def test_one_to_each_mark(self):
        due = [.1, .1376, .1752, .2128]
        self.assertIsNone(self.said(due, [d + 5e-6 for d in due]))
        self.assertIsNone(self.said(due + [.9995], due), "one still to come")

    def test_one_lost_one_late_one_twice_one_of_no_mark(self):
        due = [.1, .1376, .1752, .2128]
        for times in (due[:2] + due[3:], [.1, .1376, .1756, .2128], [.1, .1376, .13765, .1752, .2128],
                      [.1, .1376, .16, .1752, .2128], [.096, .1336, .1712, .2088]):
            self.assertIsNotNone(self.said(due, times), times)
        self.assertIsNotNone(self.said([], due))

    def test_at_the_eighth_tooth_the_ecu_has_it_later_or_at_once(self):
        """No more than that: one lost there is still one lost."""
        due = [.1, .1376, .1752, .2128]
        for off, fine in ((4.7e-4, True), (-1.5e-4, True), (7e-4, False), (-3e-4, False)):
            times = [.1, .1376, .1752 + off, .2128]
            self.assertEqual(self.said(due, times, teeth=8.0) is None, fine, off)
            self.assertIsNotNone(self.said(due, times), off)
        self.assertIsNotNone(self.said(due, due[:2] + due[3:], teeth=8.0))

    def test_a_mark_is_met_once(self):
        """Another interrupt before that place's own instruction, and the
        program comes to it a second time: one mark, one spark asked for."""
        class Comes:
            bank, time = 3, 0.0

            def __init__(self, edges):
                self.m, self.edges, self.cpu = bytearray(0x10000), list(edges), self
                self.m[0xD346], self.pc = 1, 0

            def run(self, seconds, stop=()):
                self.pc, self.time = (stop[0], self.time + 0.01) if self.edges else (0, self.time + seconds)
                if self.edges:
                    self.m[p.y.EDGE:p.y.EDGE + 2] = self.edges.pop(0).to_bytes(2, "little")

            def step(self):
                pass

            def reg(self, r):
                return r

            def timer(self, _):
                return p.word(self, p.y.EDGE)
        self.assertEqual(len(p.at_marks(Comes([1000, 1000, 38600, 10664, 10664]), 0.2)), 3)

    def test_the_supply_as_the_converter_reads_it(self):
        channel, usual = m59ecu.SUPPLY
        self.assertEqual(p.supply(13.6), {channel: usual})
        self.assertAlmostEqual((p.supply(7.0)[channel] - 2) / (usual - 2), 7 / 13.6, delta=0.001)


class ByTheMaps(unittest.TestCase):
    """`--changes maps`: the reading of the image before moved by what the
    two images' maps say, each cylinder by its own."""
    OLD = {"fuel": {1: 128, 2: 128, 3: 138, 4: 134}, m59img.SPARK_MAP: 20, m59img.AIR_SPARK_MAP: 0,
           m59img.IDLE_TABLE: 50, p.START_TABLE: 40}
    NEW = {"fuel": {1: 131, 2: 127, 3: 136, 4: 134}, m59img.SPARK_MAP: 22, m59img.AIR_SPARK_MAP: -1,
           m59img.IDLE_TABLE: 50, p.START_TABLE: 40}
    HELD, RELEASED = (m59img.SPARK_MAP, m59img.AIR_SPARK_MAP), (m59img.IDLE_TABLE,)

    def moved(self, summed, theirs=None, pulse=8000.0, new=None):
        """A reading of the old image as the new one's maps would make it, the ECU's sum holding `summed`."""
        x, y = (((80.0,) * 4, (pulse,) * 4, 90, 91, [(75, 90, 91, s)]) for s in (summed, theirs or summed))
        with mock.patch.object(p, "looked_up", lambda i, at, *_: i[at]), \
                mock.patch.multiple(cylfuel, maps_of=lambda i: i["fuel"], at=lambda rows, rpm, a6: rows):
            return x, p.as_maps(self.OLD, new or self.NEW, x, y)

    def test_each_cylinder_by_its_own_map(self):
        """The latches' order is 1, 2, 3, 4 and not the ECU's firing order."""
        _, got = self.moved(self.HELD)
        self.assertEqual([round(8 * v) for v in got[1]],
                         [round(64000 * f) for f in (131 / 128, 127 / 128, 136 / 138, 1.0)])

    def test_a_held_pedals_spark_is_the_main_maps_and_the_intake_airs(self):
        x, got = self.moved(self.HELD)
        self.assertEqual(got[0], (80.0 - sparkmap.STEP_DEG,) * 4)       # two steps earlier, one off by the air
        self.assertEqual(p.as_maps(self.OLD, self.NEW, (x[0][:3], *x[1:]), x)[0], x[0][:3])

    def test_a_released_pedals_is_its_own_tables_alone(self):
        """Release 11 beside 10 at a load of 30 and 3,750, 5,000 and 6,000 rpm:
        the intake air's map moved, the spark did not -- and the gate asked for it."""
        self.assertEqual(self.moved(self.RELEASED)[1][0], (80.0,) * 4)
        other = {**self.NEW, m59img.IDLE_TABLE: 61}                     # the original beside release 11, 1,500 rpm
        for pulse in (8000.0, 0.0):                                     # under the fuel cut as well
            self.assertEqual(self.moved(self.RELEASED, pulse=pulse, new=other)[1][0],
                             (80.0 - 11 * sparkmap.STEP_DEG,) * 4)

    def test_one_released_and_one_held_is_no_maps_doing(self):
        self.assertEqual(self.moved(self.RELEASED, self.HELD)[1][0], (80.0,) * 4)

    def test_what_the_ecu_has_in_its_sum_by_its_own_flags(self):
        m = bytearray(0x10000)
        m[0xD409] = 1
        self.assertEqual(p.tables(m), self.HELD)
        m[0xD409] = 0                                                   # under a load of 10
        self.assertEqual(p.tables(m), (m59img.SPARK_MAP,))
        m[0x8B] = 0x80
        self.assertEqual(p.tables(m), (p.START_TABLE,))                 # the pedal not held since the start
        m[0xD409] = 4 | 1
        self.assertEqual(p.tables(m), self.RELEASED)


class Walker:
    """An ECU as `stand_on` leads one: a clock, a load that follows the meter,
    whose reading goes in steps of `step`, and is cut to a cap."""
    step = 0.0001

    def __init__(self, cap=16789):
        self.m, self.flash, self.cap = bytearray(0x10000), bytes(0x40000), cap
        self.time, self.rpm, self.load, self.resets = 1.7, 1000, 30, []
        self.analog = {p.AIR: lambda e: int(4 * math.log(e.load) / e.step) + 2}
        self.coils, self.fuel, self.known = [], [[], [], [], []], {}
        self.run(0)

    def put(self, a, v):
        self.m[a:a + 2] = int(v).to_bytes(2, "little")

    def metered(self):
        return 106 * math.exp(self.step * (self.analog[p.AIR](self) >> 2))

    def run(self, seconds):
        self.time += seconds
        self.put(p.METERED, self.metered())
        self.put(p.CAP, self.cap)
        self.put(p.LOAD, min(self.metered(), self.cap))
        self.m[0xA4], self.m[0xA6] = int(self.rpm / 40), p.word(self, p.LOAD) // 100

    def crank(self, rpm):
        self.rpm = rpm

    def drive(self, speed):
        pass

    def save(self):
        return self.time, self.rpm

    def back(self, was):
        self.time, self.rpm = was

    def pulses(self):
        return [8000.0] * 4


class OnTheMaps(unittest.TestCase):
    """What a reading of the maps is, and when there is none."""

    @staticmethod
    def quick(img, rpm=0, **sensors):
        return engine(img, wait=0.001)

    def test_the_lambda_controller_stands_at_one(self):
        """Under a probe that says one thing it ran to its end, 1.25, in each
        image at a moment of its own: 18 to 20 % of injection beside the maps."""
        got = []
        with mock.patch.multiple(p, engine=self.quick, outputs=lambda e, *_: got.append(e)):
            p.fired(standing(), [(4000, 60, p.HALF)])
            p.scatter(standing(), (4000, 60, p.HALF), 1)
        with mock.patch.multiple(p, engine=self.quick, still=lambda *_: None, reading=lambda e, _: got.append(e)):
            p.stand_on((standing(),), [[(1000, 60)]], "spark", lambda *_: True)
        self.assertEqual(len(got), 3)
        for e in got:
            e.ww(p.LAMBDA, 0xA000)                                      # what the program would write
            self.assertEqual(p.word(e, p.LAMBDA), 0x8000)

    def file(self, e, n, kind=1):
        at = p.word(e, p.t.FAULTS_END) or p.t.FAULTS
        e.m[at], e.m[at + 1] = n, 0x40 | kind
        e.put(p.t.FAULTS_END, at + 16)

    def refused(self, happens):
        """What `reading` says of an ECU to which something happens half way through."""
        e = Walker()
        row = p.t.CODES + 5 * 0x6A
        e.flash = bytes(row) + b"\x03\x27\x27\x27\x27" + bytes(0x40000 - row - 5)
        plain, since = e.run, e.time

        def run(seconds):
            plain(seconds)
            if e.time > since + 0.1:
                happens(e)
        e.run = run
        try:
            p.reading(e, 0.2)
        except p.OffThePoint as x:
            return str(x)

    def test_a_reading_across_a_filed_fault_is_none(self):
        """The knock sensors judged dead after 95 s at 5,000 rpm and full load:
        16 steps later on all four, read as release 11's +4.51 deg."""
        self.assertIsNone(self.refused(lambda e: None))
        said = self.refused(lambda e: e.m[p.t.FAULTS] or self.file(e, 0x6A))
        self.assertRegex(said, r"^1000 rpm at a load of 31: the ECU has filed P0327, knock sensor 1")

    def test_nor_is_one_with_a_retard_in_it(self):
        def retard(e):
            e.m[p.RETARD[2]] = 16
        self.assertRegex(self.refused(retard), "holds the spark back, up to 16 steps")

    def test_nor_one_with_injections_left_out(self):
        def out(e):
            e.fuel = [[1, 2, 3], [1, 2, 3], [], [1, 2]]
        self.assertRegex(self.refused(out), "3 / 3 / 0 / 2 of cylinders 1 / 2 / 3 / 4")

    def test_what_the_ecu_files_for_want_of_an_engine_is_let_be(self):
        for n in p.DESKS:
            self.assertIsNone(self.refused(lambda e: e.m[p.t.FAULTS] or self.file(e, n)))

    def test_the_check_fails_and_says_why(self):
        why = "5000 rpm at a load of 149: the ECU has filed P0327"

        def f(image, before, arg):
            raise p.OffThePoint(why)
        with mock.patch.object(p, "CHECKS", [("cells", f, None)]):
            _, ok, words, _, figures = p.one(("cells", standing(), standing(), None, None, None))
        self.assertFalse(ok)
        self.assertEqual(words, "the gate did not stand on the point: " + why)
        self.assertIsNone(figures)

    def test_a_check_that_measures_hands_its_figures_on(self):
        with mock.patch.object(p, "CHECKS", [("a", lambda *a: (True, "w", {"stack": 0x4E0}), None),
                                             ("b", lambda *a: (True, "w"), None)]):
            self.assertEqual(p.one(("a", standing(), standing(), None, None, None))[1::3], (True, {"stack": 0x4E0}))
            self.assertEqual(p.one(("b", standing(), standing(), None, None, None))[1::3], (True, None))

    def walked(self, places, which="spark", caps=(16789, 16789)):
        """(the ECU's clock, its load, the crank's speed) at every reading."""
        ecus, got = [Walker(c) for c in caps], []
        with mock.patch.multiple(p, on_maps=lambda i, **_: ecus[i], slow_maps=lambda flash: lambda n, load, air: load,
                                 reading=lambda e, seconds: got.append((e.time + seconds, e.m[0xA6], e.rpm))):
            p.stand_on((0, 1), p.walks_of(places, which == "air"), which, lambda *_: True)
        self.assertEqual(len(got), 2 * len(places))
        return got

    def test_no_walk_lasts_until_the_ecu_misses_the_engine(self):
        """Every cell of each map moved: the first diagnosis to touch a map
        comes after 95 s; the walks were one, some minutes long."""
        for which, rows, columns in (("spark", sparkmap.RPM, sparkmap.LOAD), ("fuel", cylfuel.RPM, cylfuel.LOAD),
                                     ("air", sparkmap.AIR_RPM, sparkmap.AIR_C)):
            got = self.walked([(r, c) for r in rows for c in columns], which)
            self.assertLess(max(at for at, *_ in got), 40)

    def test_nor_does_a_point_read_again(self):
        """Release 9 beside 7 at 3,000 rpm, the pedal released: the knock
        sensors were filed after 16 s, and the difference went unsaid."""
        e, got = Walker(), []
        with mock.patch.multiple(p, on_maps=lambda img: e, reading=lambda e, seconds: got.append(e.time + seconds)):
            p.scatter(None, (3000, 30, p.SHUT))
        self.assertEqual(len(got), 4)
        self.assertLess(max(got), 8)

    def test_the_load_stays_under_the_caps_of_both(self):
        """Release 9 lets 135 through at the top row, release 10 167: read at
        140, the one was fed 10.3 % less than the other."""
        for at, load, _ in self.walked([(6520, 120), (6520, 140)], caps=(13595, 16789))[2:]:
            self.assertIn(load, (133, 134))
        self.assertEqual({load for _, load, _ in self.walked([(6520, 140)])}, {140})

    def test_the_crank_stays_where_the_limiter_leaves_the_fuel(self):
        self.assertEqual({rpm for *_, rpm in self.walked([(6520, 110)])}, {6420})
        self.assertEqual([p.centred(r) for r in (1000, 6200, 6520)], [1020, 6268.0, 6420])

    class Lagging(Walker):
        """One whose load comes behind the meter's, a tenth of the way every 0.02 s, and swings by `sway`."""
        behind, sway = 3000.0, 0.0

        def run(self, seconds):
            self.behind += 0.1 * (self.metered() - self.behind)
            super().run(seconds)
            self.sway = -self.sway
            self.put(p.LOAD, self.behind + self.sway)
            self.m[0xA6] = p.word(self, p.LOAD) // 100
            self.was = getattr(self, "was", []) + [(self.time, p.word(self, p.LOAD))]

    def stand(self, es, load, rpm=1000, maps=lambda n, load, air: load):
        """`still`, the slow loop's maps as `maps` has them; the loads seen in the last turn."""
        with mock.patch.object(p, "slow_maps", lambda flash: maps):
            p.still(es, load / 1.06, rpm)
        return [[v / 100 for at, v in e.was if at > e.time - p.turn(rpm)] for e in es]

    def test_a_cell_is_read_once_its_load_has_stood_for_a_turn_of_the_slow_loop(self):
        """The fuel's maps are looked up in it: at 4,000 rpm and 90 the ECU
        still fed what they say at 89, at 1,000 the load was on its way."""
        for rpm in (1000, 4000):
            e = self.Lagging()
            e.rpm = rpm
            stood, = self.stand((e,), 90.5, rpm)
            self.assertLess(max(stood) - min(stood), 0.31)
            self.assertEqual({int(v) for v in stood}, {90})
            self.assertGreater(e.time - 1.7, p.turn(rpm) + 0.5)

    def test_at_an_edge_of_the_maps_it_is_given_the_meters_next_step_down(self):
        """Release 11 at 4,600 rpm and 160: a step of the meter's is 1.8 %
        there, and 1.5 % more in five parts moved nothing."""
        e = self.Lagging()
        e.sway, e.step = 10.0, math.log(160 / 1.06) / 278                      # 1.8 %, one reading's load just 160
        stood, = self.stand((e,), 160)
        self.assertEqual({int(v) for v in stood}, {157})

    def test_but_an_edge_where_the_maps_say_one_thing_is_none(self):
        """Release 11 at 2,000 rpm: under the fuel maps' first column, 36,
        five steps down all stood at one."""
        e = self.Lagging()
        e.sway, e.step = 10.0, math.log(35 / 1.06) / 120
        stood, = self.stand((e,), 35, maps=lambda n, load, air: max(load, 36))
        self.assertEqual({int(v) for v in stood}, {34, 35})

    def test_nor_does_it_stand_at_a_cap(self):
        """Fed by the cap the one image gets less than the other."""
        e, f = self.Lagging(cap=16700), self.Lagging(cap=15950)
        e.step = f.step = math.log(160.5 / 1.06) / 278
        for stood in self.stand((e, f), 160.5):
            self.assertEqual({int(v) for v in stood}, {157})

    def test_a_load_that_never_stands_still_is_no_place(self):
        e = self.Lagging()
        e.sway = 60.0
        with self.assertRaisesRegex(p.OffThePoint, "1000 rpm: a load of .* does not come to stand still"):
            self.stand((e,), 90.5)

    def read(self, *readings):
        """A place read by both images, cylinder 3's pulses in each reading as
        given for the second one, 4162 in all others: (the pulses of the pair
        that counts, how often it was read again)."""
        ecus, left = [Walker(), Walker()], list(readings)

        def reading(e, seconds):
            e.fuel = [[4162] * 6 for _ in range(4)]
            if e is ecus[1]:
                e.fuel[2] = left.pop(0)
            return [sum(f) / len(f) for f in e.fuel]
        with mock.patch.multiple(p, on_maps=lambda i, **_: ecus[i], reading=reading, still=lambda *_: None):
            (_, y, again), = p.stand_on((0, 1), [[(2000, 36)]], "fuel",
                                        lambda x, y: abs(y[2] / x[2] - 1) < p.FUEL_LIMIT)
        return y[2], again

    def test_a_pulse_out_of_line_has_the_place_read_again(self):
        """Release 12 beside 11 at 2,000 rpm and 36, -0.7 % where the maps say
        one thing: a load's byte had gone a unit down."""
        out = [3961, 4146, 4163, 4162, 4162, 4162]
        self.assertEqual(self.read(out, [4162] * 6), (4162, 1))
        self.assertEqual(self.read(out, out, [4162] * 6), (4162, 2))

    def test_a_wrong_factor_is_in_every_pulse(self):
        """A step of a fuel map, 0.78 %: never read away."""
        wrong = [4129] * 6
        self.assertEqual(self.read(wrong), (4129, 0))
        self.assertEqual(self.read([3930] + wrong[1:], wrong), (4129, 1))

    def test_nor_do_uneven_pulses_make_a_wrong_one_right(self):
        """Once read again only an even pair counts, or the last."""
        wrong, chance = [3930] + [4129] * 5, [4327] + [4129] * 5
        self.assertAlmostEqual(self.read(wrong, chance, [4129] * 6)[0], 4129)
        self.assertEqual(self.read(wrong, chance, wrong, wrong)[1], 3)

    def test_a_cells_share_in_a_lookup(self):
        for (q, v), own in {(140, 140): 1.0, (140, 134): 0.4, (140, 145): 0.5, (140, 130): 0.0, (20, 5): 1.0,
                            (180, 200): 1.0}.items():
            self.assertEqual(p.share(sparkmap.LOAD, q, v), own)


class ASettingOfItsOwn(unittest.TestCase):
    """An image that runs the idle at a setting by itself, `m59try.OWN`."""

    def test_erased_flash_is_none(self):
        self.assertEqual([p.by_itself(b"\xFF" * p.y.OWN + bytes((b,)))
                          for b in (0, 1, 25, 49, 63, 64, 117, 127, 128, 0xFF)],
                         [0, 1, 25, 49, 63, 64, 117, 127, 0, 0])

    def read(self, points, own=1, takes=True):
        """(the setting each of `points` was read at, the one in force at the end)"""
        e, at = Walker(), []
        e.flash = bytes(p.y.OWN) + bytes((own,))
        e.can = type("Can", (), {"r": bytearray(256)})()
        e.can.r[p.y.NOW & 0xFF] = own
        e.save = lambda: bytes(e.can.r)
        e.back = lambda was: e.can.r.__setitem__(slice(None), was)

        def ask(e, data):
            self.assertEqual(data, p.tune.request(p.y.OP_STAND, 255, 0))
            if takes:
                e.can.r[p.y.NOW & 0xFF] = 0
        with mock.patch.multiple(p, on_maps=lambda img: e, ask=ask, outputs=lambda e, *q: at.append(p.in_force(e))):
            p.fired(None, points)
        return at, p.in_force(e)

    def test_it_is_asked_away_where_it_has_a_part_and_nowhere_else(self):
        """The spark is fired by time with the pedal released, and under 1,024 rpm alone the setting is in it."""
        points = [(1000, 15, p.SHUT), (1000, 45, p.HALF), (1000, 108, p.OPEN), (1500, 15, p.SHUT), (3000, 126, p.OPEN)]
        self.assertEqual(self.read(points), ([0, 1, 1, 1, 1], 1))
        self.assertEqual(self.read(points, own=0), ([0] * 5, 0))

    def test_one_that_does_not_go_is_said(self):
        with self.assertRaisesRegex(p.OffThePoint, "did not go to 0"):
            self.read([(1000, 15, p.SHUT)], takes=False)


class TheMovedCells(unittest.TestCase):
    """`cells`: every cell an image moves is stood on, and one that is not is named."""

    def run_with(self, load=None, spark=80.0 - 2 * sparkmap.STEP_DEG, changes=("maps",), again=0):
        """An image with the main map's cell (4,000 rpm, 140) two steps up; the
        four parts of the check's words, the first that is not without a cell."""
        rows = [[20] * 16 for _ in range(16)]
        up = [list(r) for r in rows]
        up[sparkmap.RPM.index(4000)][sparkmap.LOAD.index(140)] = 22
        same = {c: [[128] * 8] * 6 for c in cylfuel.SHOWN}
        air = [[30] * 8] * 8
        old, new = {"spark": rows, "air": air, "fuel": same}, {"spark": up, "air": air, "fuel": same}

        def stood(images, walks, which, met):
            out = [tuple(((80.0 if img is old else spark,) * 4, (8000.0,) * 4, load or c, 78,
                          [(rpm // 40, load or c, 78, (m59img.SPARK_MAP,))]) for img in images)
                   for walk in walks for rpm, c in walk]
            self.assertEqual([met(*pair) for pair in out], [spark < 80 or load is not None] * len(out))
            return [(*pair, again) for pair in out]

        def at(img, table, x, y):
            c = min(sparkmap.LOAD, key=lambda q: abs(q - y))
            return img["spark"][sparkmap.RPM.index(40 * x)][sparkmap.LOAD.index(c)]
        image = mock.Mock(img=new, orig=old)
        with mock.patch.multiple(sparkmap, grid=lambda i: i["spark"], air_grid=lambda i: i["air"]), \
                mock.patch.multiple(cylfuel, maps_of=lambda i: i["fuel"], at=lambda rows, rpm, a6: 128), \
                mock.patch.multiple(p, stand_on=stood, looked_up=at):
            got = [p.cells(image, (old, changes), ("spark", i)) for i in range(p.CELL_PARTS["spark"])]
        said = [g for g in got if "falls to this part" not in g[1]]
        self.assertEqual(len(said), len(got) if changes == () else 1)
        return said[0]

    def test_a_cell_that_acts_as_the_map_says_passes(self):
        ok, words = self.run_with()
        self.assertTrue(ok, words)
        self.assertIn("1 of 1 moved cells stood on", words)
        self.assertIn("(up to 1.50 deg, 0.0 %)", words)
        self.assertTrue(words.endswith(": none"), words)

    def test_one_that_does_not_act_fails(self):
        ok, words = self.run_with(spark=80.0)
        self.assertFalse(ok)
        self.assertIn("4000 rpm at 140", words)

    def test_one_read_again_is_named(self):
        ok, words = self.run_with(again=1)
        self.assertTrue(ok, words)
        self.assertTrue(words.endswith("read again, a pulse out of its cylinder's line: 4000 rpm at 140"), words)

    def test_one_moved_and_not_said_fails(self):
        ok, words = self.run_with(changes=())
        self.assertFalse(ok)
        self.assertIn("--changes does not say so: 4000 rpm at 140", words)
        self.assertTrue(self.run_with(changes=((3900, 4100),))[0])

    def test_one_the_ecu_does_not_go_to_is_named(self):
        ok, words = self.run_with(load=113, spark=80.0)
        self.assertTrue(ok, words)
        self.assertIn("0 of 1 moved cells stood on", words)
        self.assertTrue(words.endswith(": 4000 rpm at 140 (0.00)"), words)

    def test_every_cell_falls_to_a_part(self):
        places = [(r, c) for r in sparkmap.RPM for c in sparkmap.LOAD]
        walks = p.walks_of(places, False)
        n = p.CELL_PARTS["spark"]
        self.assertEqual(sorted(c for i in range(n) for w in walks[i::n] for c in w), places)
        self.assertEqual({len({r for r, _ in w}) for w in walks}, {1})
        self.assertLessEqual(max(map(len, walks)), p.WALK)


class TheRecordOnTheBus(unittest.TestCase):
    """Format 20 (the audit's A036.2): our fault's record read off 0x6B6's page 6, against the memory's."""
    REC = bytes((t.BELT_ENTRY, 0x51, 0x51, 0, 6, 0x44, 0x28, 1, 20, 30, 0x34, 0x12, 0xFE, 0xFE, 0xFE, 0xFE))

    class Fake:
        """What `on_page()` asks of an `Ecu`: the memory with one record, whose present time goes on by a half
        second, and the frames `sent` [(second, bytes)]."""
        def __init__(self, sent, rec, grows=False):
            self.time, self.all, self.rec, self.grows = 0.0, sent, rec, grows
            self.can = types.SimpleNamespace(r=bytearray(256))
            self.m = bytearray(65536)
            self.m[t.FAULTS:t.FAULTS + 16] = rec
            self.m[t.FAULTS_END:t.FAULTS_END + 2] = (t.FAULTS + 16).to_bytes(2, "little")

        def run(self, s):
            self.time += s
            self.m[t.FAULTS + 4] = self.rec[4] + (int(self.time * 2) if self.grows else 0)

        @property
        def sent(self):
            return [(at, p.m59bus.REST, d) for at, d in self.all if at <= self.time]

    def pages(self, r=REC, count=1, at=(0.2, 0.72, 1.24), edge_at=0.5, edge=41):
        head = lambda page: page << 4 | 3     # noqa: E731
        parts = (bytes((head(6), count, 0x00, 0x00, 0x16, r[1], r[2], r[7])), bytes((head(6), count, 0x40, *r[8:12], r[4])),
                 bytes((head(6), count, 0x80, *r[12:16], r[0])))
        return sorted([*zip(at, parts), (edge_at, p.m59bus.encode(p.m59bus.REST, 3, {"page": p.m59bus.KNOCK_PAGE, "cam_edge": edge}))])

    def wrong(self, sent, rec=REC, present=True, **k):
        return p.unlike(p.on_page(self.Fake(sent, rec, **k), t.BELT_ENTRY), t.BELT_ENTRY, t.BELT_LATE, present, (20.5, 30))

    def test_the_record_as_it_is(self):
        told = p.on_page(self.Fake(self.pages(), self.REC), t.BELT_ENTRY)
        self.assertEqual((p.unlike(told, t.BELT_ENTRY, t.BELT_LATE, True, (20.5, 30)), told["edges"], told["bytes"]), ([], [123], self.REC))
        self.assertAlmostEqual(told["span"], 1.04)
        self.assertTrue(p.unlike(told, t.BELT_ENTRY, t.BELT_LATE, False))           # present, and not
        self.assertTrue(p.unlike(told, t.BELT_ENTRY, t.BELT_EARLY, True))
        self.assertTrue(p.unlike(told, t.BELT_ENTRY, t.BELT_LATE, True, (68, 30)))  # the filing's engine speed

    def test_every_bit_of_every_part_is_held(self):
        """The count of the records and the time it has been present with them: his eight and his nought."""
        whole = self.pages()
        for k, (at, d) in enumerate(whole):
            if d[0] >> 4 != 6:
                continue
            for bit in (*range(8, 16), *range(24, 64)):
                e = bytearray(d)
                e[bit // 8] ^= 1 << bit % 8
                self.assertTrue(self.wrong(whole[:k] + [(at, bytes(e))] + whole[k + 1:]), (k, bit))

    def test_the_time_it_has_been_present_is_the_memorys_as_it_was_sent(self):
        sent = lambda n: self.pages(self.REC[:4] + bytes((n,)) + self.REC[5:])     # noqa: E731
        self.assertEqual(self.wrong(sent(7), grows=True), [])           # 0.72 s: one half second on, 1.24 s two
        self.assertTrue(self.wrong(sent(6), grows=True))
        self.assertTrue(self.wrong(sent(8), grows=True))

    def test_a_record_before_it_taken_out_moves_it(self):
        """The number it had is another's then: what was heard under it is dropped, and the page set to it anew."""
        class Moves(self.Fake):
            def run(fake, s):
                super().run(s)
                two = fake.time < 0.4
                table = (b"\x02" + self.REC[1:] if two else b"") + self.REC
                fake.m[t.FAULTS:t.FAULTS + 32] = table.ljust(32, b"\0")
                fake.m[t.FAULTS_END:t.FAULTS_END + 2] = (t.FAULTS + len(table)).to_bytes(2, "little")
        old = [(at, d[:2] + bytes((d[2] | 1,)) + d[3:]) for at, d in self.pages(count=2, at=(0.2, 0.3, 0.5)) if d[0] >> 4 == 6]
        new = self.pages(at=(0.72, 1.24, 1.76), edge_at=1.0)
        fake = Moves(sorted(old + new), self.REC)
        fake.run(0.0)
        told = p.on_page(fake, t.BELT_ENTRY)
        self.assertEqual((p.unlike(told, t.BELT_ENTRY, t.BELT_LATE, True, (20.5, 30)), told["fault_i"], told["faults"]), ([], 0, 1))
        self.assertAlmostEqual(told["span"], 1.04)
        self.assertEqual(fake.can.r[t.SHOWN & 0xFF], 0xFF)          # the first record's next
        self.assertIsNone(p.on_page(Moves(old, self.REC), t.BELT_ENTRY))

    def test_a_fault_of_one_pass_is_in_the_count_of_that_pass_alone(self):
        class Flickers(self.Fake):
            def run(fake, s):
                super().run(s)
                n = 2 if 0.71 <= fake.time < 0.72 else 1
                fake.m[t.FAULTS + 16:t.FAULTS + 32] = b"\x02" + self.REC[1:]
                fake.m[t.FAULTS_END:t.FAULTS_END + 2] = (t.FAULTS + 16 * n).to_bytes(2, "little")
        held = lambda sent: p.unlike(p.on_page(Flickers(sent, self.REC), t.BELT_ENTRY), t.BELT_ENTRY, t.BELT_LATE, True, (20.5, 30))     # noqa: E731
        two = lambda k: [(at, d[:1] + b"\x02" + d[2:]) if at == k else (at, d) for at, d in self.pages()]     # noqa: E731
        self.assertEqual(held(two(0.72)), [])
        self.assertEqual(held(two(1.24)), ["faults 02 for 01"])
        self.assertEqual(held(self.pages()), [])                    # the count a pass before it

    def test_an_edge_of_another_moment_is_none(self):
        for at in (0.1, 2.3):
            self.assertEqual(self.wrong(self.pages(edge_at=at)), ["no whole record on page 6"])
        for k in range(4):
            self.assertTrue(self.wrong(self.pages()[:k] + self.pages()[k + 1:]))    # a part, or page 11, that never came

    def test_what_stays_from_stage_to_stage(self):
        at = lambda r, seen=True: ("home", p.on_page(self.Fake(self.pages(r), r), t.BELT_ENTRY))     # noqa: E731
        healed = self.REC[:1] + b"\x11" + self.REC[2:]
        self.assertEqual(p.the_same([at(self.REC), at(healed)]), [])
        for byte in (7, 8, 9, 10, 11, 12, 14):
            r = bytearray(healed)
            r[byte] ^= 1
            self.assertEqual(len(p.the_same([at(self.REC), at(bytes(r))])), 1, byte)


class TheImage(unittest.TestCase):
    def test_what_is_ours(self):
        orig = b"\xff" * 0x40000
        img = bytearray(orig)
        img[0x23000:0x23004] = b"\x01\xff\x02\x03"   # an erased byte inside a code is the code's
        i = p.Image(img, orig)
        self.assertEqual([k for k in range(0x40000) if i.own[k]], [0x23000, 0x23001, 0x23002, 0x23003])
        self.assertFalse(i.sends)
        self.assertEqual(p.requests(i, 1), [])

    def placed(self, *runs, recipe=None, orig=None):
        """`places` on an image with `runs` ((from, to), ..) of its own on
        the original, here erased flash from bank 3 on."""
        orig = orig or standing()
        img = bytearray(orig)
        for lo, hi in runs:
            img[lo:hi] = b"\x27" * (hi - lo)
        image = p.Image(img, orig)
        image.recipe = recipe
        return p.places(image, None, None)

    def test_its_bytes_stay_under_each_banks_bound(self):
        import m59bus
        import m59tune
        self.assertEqual((m59bus.bound(8), m59bus.bound(7), m59bus.bound(15)),
                         (m59tune.END, 0x20000 - m59bus.AHEAD, 0x40000 - m59bus.AHEAD))
        ok, words, *_ = self.placed((m59tune.CODE, m59tune.END), (0x1FE5C, 0x1FFF1))
        self.assertTrue(ok, words)
        self.assertRegex(words, "no recipe named.*7: 7, 8: 0$")
        ok, words, *_ = self.placed((0x06C90, 0x06D00))            # the common area: no bank's end
        self.assertTrue(ok, words)
        self.assertIn("nothing of the image's in a bank's erased end", words)

    def test_release_13s_second_build_is_refused(self):
        """Five bytes over bank 8's bound, inside the bank, and run without
        a fault: what the gate passed on 26/12/2026."""
        import m59tune
        ok, words, *_ = self.placed((m59tune.CODE, m59tune.END + 5))
        self.assertFalse(ok)
        self.assertEqual(words, "bank 8: 5 of the image's bytes at or past its bound 0x23FF0, the last at 0x23FF4")
        ok, words, *_ = self.placed((0x1FE5C, 0x1FFF9))            # into the bytes the processor fetches ahead
        self.assertFalse(ok)
        self.assertIn("bank 7: 1 of the image's bytes at or past its bound 0x1FFF8", words)

    def test_an_original_that_leaves_no_room_there_is_said(self):
        orig = bytearray(standing())
        orig[0x23FF4] = 0
        ok, words, *_ = self.placed(orig=bytes(orig))
        self.assertFalse(ok)
        self.assertIn("bank 8: the original's own bytes reach its bound", words)

    def test_the_image_is_held_to_its_recipe(self):
        ok, words, *_ = self.placed(recipe="no such recipe")
        self.assertEqual((ok, words), (False, "no recipe 'no such recipe'"))
        name = next(iter(m59img.RECIPES))
        with mock.patch.object(m59img, "verify", lambda orig, img, steps, recipe=None: []) as _:
            ok, words, *_ = self.placed((0x23000, 0x23010), recipe=name)
        self.assertTrue(ok, words)
        self.assertRegex(words, "^the recipe's 16 bytes and no other; ")
        with mock.patch.object(m59img, "verify", lambda orig, img, steps, recipe=None: [f"3 bytes differ from {recipe}"]):
            ok, words, *_ = self.placed((0x23000, 0x23010), recipe=name)
        self.assertEqual((ok, words), (False, f"3 bytes differ from {name}"))

    def test_the_check_is_one_of_the_verdicts(self):
        self.assertEqual(p.CHECKS[0][:2], ("the image's own bytes in their places", p.places))
        self.assertIn(("the bus and the processor under their ceilings", p.budget, None), p.CHECKS)
        self.assertEqual(len(p.CHECKS), 83)
        # format 19 (release 20; was docs/proposals.md C85): a camshaft out of its place filed, cylinder 3's spark
        # at the top, the camshaft's pin where the car has it
        for name, f in (("a camshaft out of its place filed", p.moved), ("cylinder 3's spark at the top", p.top)):
            self.assertIn((name, f, None), p.CHECKS)
        y, t = p.y, p.t
        home = p.m59ecu.Ecu.CAM + 117                       # `D3EB` with the pin there: half teeth of 3 degCA
        self.assertEqual((home, home % 60 * 3), (155, 105))
        for move, _, kind in p.BELT_RUNS:                   # every run's answer is the rule's own
            if _ < t.BELT_RPM[1] * 40:
                self.assertEqual(y.belt((home + move) % 60 * 3), kind)
        self.assertEqual({k for _, _, k in p.BELT_RUNS}, {None, t.BELT_LATE, t.BELT_EARLY})
        # format 18 (the audit's A035): the counts at three moments, the cut again, a pass by the mean of four
        self.assertEqual(p.KNOCK_LATE[0], 0.0)
        self.assertEqual((len(p.KNOCK_LATE), len(p.PASS_PHASES)), (3, 4))
        self.assertTrue({225, 256, 481, 512} <= set(p.TEETH_GAPS))
        # format 17 (release 19 built anew; was docs/proposals.md C82): the crank's teeth on the fuel cut
        self.assertIn(("the crank's teeth on the fuel cut", p.teeth, None), p.CHECKS)
        import m59loop
        self.assertEqual(tuple(p.TEETH_DEAD[c] for c in (1, 2, 3, 4)), m59loop.FIRES)
        self.assertEqual(p.OURS_TEETH, ((0xD600, 0xD649),))   # from release 20 the belt's count and how loud each knock was
        # format 16 (release 19; was docs/proposals.md C79, C83, C84): the cylinders' bytes behind a fall of the
        # engine speed, measured from the write of its byte; the knock control's counts; the camshaft's edge
        for name, f in (("each cylinder's own spark behind a fall of the engine speed", p.slowed),
                        ("the knock control's decisions counted", p.counted),
                        ("the camshaft's edge on its page", p.cam)):
            self.assertIn((name, f, None), p.CHECKS)
        self.assertEqual(p.SLOW_BOUND, (p.tune.CYL_EVERY + 1) * p.PASS_S)
        self.assertEqual((p.KNOCK_BACK, p.PUT_AT), (0xF829, 0xD94E))
        self.assertIn(5, p.CAM_MOVES)                       # a tooth of the belt, some 15 degCA
        # format 14 (release 18; the audit's A028): the cylinders' bytes behind a fall of the load, a retard
        # about it, a pass with a retard held, and the learnt idle air as a start without kept memory leaves it
        for name, f, arg in (("each cylinder's own spark behind a fall of the load, 4,600 rpm", p.fallen, 4600),
                             ("each cylinder's own spark behind a fall of the load, 5,600 rpm", p.fallen, 5600),
                             ("each cylinder's own spark, a retard about the fall", p.pulsed, None),
                             ("a pass in time at 5,250 rpm, cylinder 3's retard held", p.in_time_held, (5250, 1)),
                             *((f"a pass in time at 6,150 rpm, cylinder {c}'s retard held", p.in_time_held, (6150, k))
                               for k, c in enumerate((1, 3, 4, 2))),
                             ("the learnt idle air at its reset", p.air_rest, None)):
            self.assertIn((name, f, arg), p.CHECKS)
        for f in (p.fallen, p.pulsed, p.in_time_held):
            self.assertIn(f, p.SLOW)
        self.assertEqual(p.FORMAT, 22)
        # the fall's moments reach through the four passes version 7 made the bytes in
        self.assertGreater(p.FALL_MOMENTS * p.FALL_S, 4 * p.PASS_S)
        self.assertIn(("each cylinder's own spark at the coils", p.each, None), p.CHECKS)
        self.assertIn(("the lambda controller at full load", p.fullload, None), p.CHECKS)
        self.assertIn(("the released pedal's spark by the intake air", p.warm, None), p.CHECKS)
        self.assertIn(p.warm, p.SLOW)

    def test_a_slot_reads_its_own_byte(self):
        """The audit's A037.3d: cylinder 3's two in cylinder 1's slot is no evidence of 3's."""
        want = bytes((0, 2, 0, 0))
        self.assertTrue(p.read_as({0: {0}, 1: {2}, 2: {0}, 3: {0}}, want))
        self.assertFalse(p.read_as({0: {2}, 1: {0}, 2: {0}, 3: {0}}, want))
        self.assertFalse(p.read_as({0: {0}, 1: {0, 2}, 2: {0}, 3: {0}}, want))
        self.assertFalse(p.read_as({0: {0}, 1: {2}, 2: {0}}, want))

    def test_a_check_of_the_knock_wants_every_slot(self):
        """A037.1b: the sound heard of two slots alone, or one stroke's answered by the same slot every
        time, was enough."""
        image = mock.Mock(img=bytearray(0x40000), release=21)
        image.img[p.m59img.RETARD_AT:p.m59img.RETARD_AT + 10] = bytes((6, 7, 8, 6, 6, 14, 13, 8, 6, 6))
        image.orig = bytes(image.img)
        board = mock.Mock(resets=[], time=0.0, analog={}, m=bytearray(65536))
        places = (1, 2, 3, 0)               # the slot of each stroke, as the original has it here

        def run(slot, knocks):              # the image answers a stroke with slot(place), so many times
            def one(img, rpm, place, age, hooked=True):
                k = places[place] if not hooked else slot(place)
                row = {"most": [7 * (j == k) for j in range(4)], "resets": []}
                return row if not hooked else dict(row, knocks=[knocks * (j == k) for j in range(4)], A4=[55, 55],
                                                   plate=[187, 187], flag=[1])
            with mock.patch.object(p, "alone", side_effect=one):
                return p.room(image, None, (2200, 3))
        ok, words, more = run(lambda x: places[x], 20)
        self.assertTrue(ok, words)
        self.assertEqual(more["evidence"][0]["knocks"], [20] * 4)
        self.assertEqual(more["evidence"][0]["stroke"], [3, 2, 0, 1])           # cylinders 1, 2, 3, 4
        for slot, knocks in ((lambda x: 0, 20), (lambda x: (2, 1, 3, 0)[x], 20), (lambda x: places[x], 1),
                             (lambda x: places[x], p.KNOCKS_SEEN - 1)):
            self.assertFalse(run(slot, knocks)[0])

        def two(e):                         # slots 3 and 0 alone, every one decided as the rule has it
            b9 = 187 if board.analog[p.PLATE] == p.OPEN else 62
            a4 = board.drive.call_args[0][0]
            return [(k, v, 32, 0, int(a4), b9, 0, 179, v > (p.y.hum_limit(k, int(a4), b9, 32) if v > 32 else 32),
                     (0, 0, 0, 0)) for k in (3, 0) for v in (20, 33, 36, 40, 50)]
        with mock.patch.object(p, "engine", return_value=board), mock.patch.object(p, "sounded", side_effect=lambda e, s: two(e)), \
                mock.patch.object(p, "hums", return_value=True):
            ok, words, _ = p.hum(image, None, None)
        self.assertFalse(ok)
        self.assertIn("by slot", words)

    def test_the_flash_it_leaves_erased_is_counted(self):
        self.assertEqual(p.erased(b"\x00" + b"\xff" * 16 + b"\x00" + b"\xff" * 15 + b"\x00" + b"\xff" * 40), 56)
        import m59tune
        n = m59tune.END - m59tune.CODE
        ok, words, figures = self.placed((m59tune.CODE, m59tune.END), (0x06C90, 0x06CA0))
        whole = p.erased(standing())
        self.assertEqual(figures, {"flash": {"size": 0x40000, "changed": n + 16, "erased": whole - n - 16,
                                             "erased_original": whole, "left": {"8": 0}},
                                   "cells": list(range(*p.t.TUNE_ROOM))})      # bytes at the tuning's place


class TheBudget(unittest.TestCase):
    """What an image takes of the bus and of the processor, and the
    figures kept with its verdict (*the owner*, 26/12/2026)."""

    @staticmethod
    def on_the_wire(ident, data):
        """A frame's bits another way: the CRC by long division, the
        stuffing on a string."""
        s = "0" + format(ident, "011b") + "000" + format(len(data), "04b") + "".join(format(x, "08b") for x in data)
        rest = [int(c) for c in s] + [0] * 15
        poly = [int(c) for c in "1100010110011001"]
        for i in range(len(s)):
            if rest[i]:
                for k, c in enumerate(poly):
                    rest[i + k] ^= c
        s += "".join(map(str, rest[-15:]))
        out = ""
        for c in s:
            out += c
            if out.endswith(c * 5) and len(out) >= 5 and len(set(out[-5:])) == 1:
                out += "1" if c == "0" else "0"
        return len(out) + 1 + 2 + 7 + 3

    def test_a_frames_bits_with_the_stuffed_ones(self):
        self.assertEqual(p.frame_bits(0x555, b""), 47 + p.frame_bits(0x555, b"") - 47)
        rnd = __import__("random").Random(7)
        for _ in range(300):
            ident, data = rnd.randrange(0x800), bytes(rnd.randrange(256) for _ in range(rnd.randrange(9)))
            got = p.frame_bits(ident, data)
            self.assertEqual(got, self.on_the_wire(ident, data), (hex(ident), data.hex()))
            self.assertTrue(47 + 8 * len(data) <= got <= 47 + 8 * len(data) + (34 + 8 * len(data) - 1) // 4)
        self.assertEqual(p.frame_bits(0x280, bytes(8)), 126)         # nought all through: a bit in every four stuffed

    def test_a_frames_rate_is_its_own_period(self):
        sent = [(k * 0.010, 0x6B4, bytes(8)) for k in range(21)] + [(0.05 + k * 0.160, 0x6B2, bytes(8)) for k in range(3)]
        got = p.rates(sent + [(0.3, 0x123, b"")])                    # one frame alone has no rate
        self.assertEqual(sorted(got), [0x6B2, 0x6B4])
        self.assertAlmostEqual(got[0x6B4][0], 100.0)
        self.assertAlmostEqual(got[0x6B2][0], 6.25)
        self.assertAlmostEqual(got[0x6B4][1], 100.0 * p.frame_bits(0x6B4, bytes(8)))

    def weighed(self, own, cpu, resets=()):
        """`budget` with `taken` giving our frames `own` bits a second at
        the idle and the processor's share `cpu` (idle, full throttle)."""
        factory = {i: (100.0, 12000.0) for i in p.FACTORY}

        def taken(image, img, rpm):
            mine = img is image.img
            return (cpu[rpm > 1000] if mine else 0.0, (51.2 if mine else 51.4) if rpm > 1000 else 82.0,
                    0x4E2 if mine else 0x4E4,
                    {**factory, **({0x6B4: (100.0, own)} if mine else {})}, [0xC700, 0xC701] if mine else [],
                    list(resets) if mine and rpm > 1000 else [])
        image = p.Image(standing(), standing())
        with mock.patch.object(p, "taken", taken):
            return p.budget(image, None, None)

    def test_under_both_ceilings_it_passes_and_says_its_figures(self):
        ok, words, figures = self.weighed(30000.0, (2.8, 2.3))
        self.assertTrue(ok, words)
        self.assertRegex(words, r"^the bus at the idle: 500 frames a second for the original's 400, our own 6\.0 % "
                                r"of its bits, 8 at the most, beside the factory's four at 9\.6; the processor: "
                                r"2\.8 % of its time in our own code at the idle and 2\.3 at 6,150 rpm")
        self.assertIn("where the interrupts leave the main loop 82 % and 51 % of it (the original's 82 and 51)",
                      words)
        self.assertEqual(figures, {"bus": {"frames": [500.0, 400.0], "own": 6.0, "factory": 9.6,
                                           "ours": {"6B4": 100.0}},
                                   "cpu": [2.8, 2.3], "loop": [82.0, 51.2], "loop_original": [82.0, 51.4],
                                   "stack": 0x4E2, "stack_original": 0x4E4, "kept": [0xC700, 0xC701]})

    def test_over_the_bus_ceiling_it_fails(self):
        ok, words, *_ = self.weighed(p.BUS_BITS * (p.BUS_CEILING + 0.1) / 100, (1.0, 1.0))
        self.assertFalse(ok)
        self.assertEqual(words, "our own frames take 8.10 % of the bus's bits, over the 8 they may")
        self.assertTrue(self.weighed(p.BUS_BITS * p.BUS_CEILING / 100, (1.0, 1.0))[0])

    def test_over_the_processors_ceiling_it_fails_at_either_point(self):
        for cpu in ((4.1, 1.0), (1.0, 4.1)):
            ok, words, *_ = self.weighed(1000.0, cpu)
            self.assertFalse(ok)
            self.assertEqual(words, "the processor 4.10 % of its time in our own code, over the 4 it may")

    def test_a_reset_fails_it(self):
        ok, words, *_ = self.weighed(1000.0, (1.0, 1.0), resets=[(1.0, "watchdog", 0)])
        self.assertFalse(ok)
        self.assertIn("resets", words)

    def test_the_verdicts_budget_is_put_together_from_the_checks(self):
        got = p.summary({
            "places": {"flash": {"size": 4, "changed": 1, "erased": 2, "erased_original": 3, "left": {"8": 0}},
                       "cells": [0xC700, 0xC710, 0xC720, 0xC721, 0xC722, 0xC730]},
            "a trace": {"stack": 0x4E4, "kept": [0xC700, 0xC710]},
            "another": {"stack": 0x4D8, "kept": [0xC710, 0xC720]},
            "the trim": {"kept": [0xC730]},
            "a pass": {"passes": [p.weighed(6150, "full throttle at the car's own load", 11.84, 11.23, 12.03)]},
            "a sweep": {"passes": [p.weighed(4500, "a light load", 11.191, 10.479, 11.279),
                                   p.weighed(5500, "a light load", 12.0, 11.3, p.FAST)]},
            "another sweep": {"passes": []},
            "the budget": {"bus": {"frames": [656.0, 400.0], "own": 6.1, "factory": 9.6}, "cpu": [2.8, 2.3],
                           "loop": [82.0, 51.2], "loop_original": [82.0, 51.4],
                           "stack": 0x4E2, "stack_original": 0x4E2, "kept": [0xC700]}})
        self.assertEqual(got, {
            "flash": {"size": 4, "changed": 1, "erased": 2, "erased_original": 3, "left": {"8": 0}},
            "passes": [{"rpm": 4500, "load": "a light load", "now": 11.19, "was": 10.48, "may": 11.28},
                       {"rpm": 5500, "load": "a light load", "now": 12.0, "was": 11.3, "may": 13.89},
                       {"rpm": 6150, "load": "full throttle at the car's own load", "now": 11.84, "was": 11.23,
                        "may": 12.03}],
            "bus": {"frames": [656.0, 400.0], "own": 6.1, "factory": 9.6}, "cpu": [2.8, 2.3],
            "loop": [82.0, 51.2], "loop_original": [82.0, 51.4],
            "stack_original": 0x4E2, "ram": {"cells": 6, "given": 4, "outside": 0, "of": 128}, "stack": 0x4D8,
            "limits": {"bus": p.BUS_CEILING, "cpu": p.CPU_CEILING, "pass": p.PASS_LIMIT,
                       "stack": p.stack_floor(), "stack_top": 0x500}})

    @staticmethod
    def an_image(release=13, recipe=None, at=()):
        """What `kept_cells` asks an image: its release, its recipe, and
        which bytes are its own."""
        own = bytearray(0x40000)
        for a in at:
            own[a] = own[a + 1] = 1
        return mock.Mock(release=release, recipe=recipe, own=own)

    def test_the_kept_windows_cells_by_the_modules_layout(self):
        t = p.t
        records = {a + k for a in t.SLOTS for k in range(t.RECORD)} | {t.MARK}
        self.assertEqual(len(records), 21)
        self.assertEqual(p.kept_cells(self.an_image(release=0)), set())
        self.assertEqual(p.kept_cells(self.an_image(release=3)), records)                          # a `-tel6`
        trim = set(range(*t.WORK))
        self.assertEqual(p.kept_cells(self.an_image(9, "a-tel8", at=[t.TRIM])), records | trim)    # 32 bytes
        room = set(range(*t.TUNE_ROOM))
        for image in (self.an_image(10, "a-tel9", at=[t.TRIM9]),            # an earlier version's code elsewhere
                      self.an_image(13, "a-tel9", at=[t.TRIM13, p.tune.CODE]),
                      self.an_image(13, None, at=[t.TRIM13, p.tune.CODE])):
            self.assertEqual(p.kept_cells(image), records | trim | room)
            self.assertEqual(len(p.kept_cells(image)), 71)
        self.assertTrue(all(t.KAM[0] <= a < t.KAM[1] for a in records | trim | room))

    def traced_with(self, kept):
        """`traced` at the idle with its trace standing in: `kept` the
        bytes of the window our instructions gave a value."""
        trace = mock.Mock(strays={}, clash={}, deep=0x4E2, seen={1, 2}, pushed={1}, kept=set(kept))
        image = self.an_image(13, "a-tel9", at=[p.t.TRIM13, p.tune.CODE])
        with mock.patch.object(p, "Trace", return_value=trace), \
                mock.patch.object(p, "engine", return_value=mock.Mock(resets=[])), \
                mock.patch.object(p, "rough"), mock.patch.object(p, "hold"), mock.patch.object(p, "ask"), \
                mock.patch.object(p, "requests", return_value=[]):
            return p.traced(image, None, "idle")

    def test_a_value_outside_the_cells_fails_the_trace(self):
        ok, words, figures = self.traced_with({0xC700, 0xC720, 0xC756, 0xC77A})
        self.assertTrue(ok, words)
        self.assertEqual(figures, {"stack": 0x4E2, "kept": [0xC700, 0xC720, 0xC756, 0xC77A]})
        ok, words, _ = self.traced_with({0xC700, 0xC757, 0xC76F, 0xC77B})
        self.assertFalse(ok)
        self.assertEqual(words, "a byte of the kept window given a value where the layout has no cell of ours: "
                                "C757, C76F, C77B")

    def test_the_longest_a_pass_may_be_in_the_sweep(self):
        self.assertEqual(p.may(5500, 11.3), p.FAST)                 # from 5,000 rpm: 36 bursts in half a second
        self.assertEqual(p.may(4500, 10.0), p.KEEPS)                # where the original keeps its 10 ms: 47
        self.assertAlmostEqual(p.may(4500, 10.5), 11.3)             # where it does not: its own and 0.8 ms
        for rpm, now, was in ((5500, 13.8, 11.3), (5500, 14.0, 11.3), (4500, 10.6, 10.0), (4500, 10.7, 10.0),
                              (4500, 11.2, 10.5), (4500, 11.4, 10.5)):
            self.assertEqual(p.late(rpm, now, was), now > p.may(rpm, was))

    def test_the_ceilings_as_they_were_set(self):
        self.assertEqual((p.BUS_BITS, p.BUS_CEILING, p.CPU_CEILING, p.PASS_LIMIT), (500_000, 8.0, 4.0, 0.8))

    def test_the_original_is_never_held_up_by_it(self):
        import flash_m59
        with open(flash_m59.__file__, encoding="utf-8") as f:
            self.assertIn("if sha != m59img.ORIGINAL_SHA256:", f.read())


class TheRestoresPlace(unittest.TestCase):
    """The interrupts' check finds the RESTORE in the image itself: each
    version of the code lays bank 9's part out anew."""

    def image(self, shift=0):
        y, code = p.y, p.y.build_order()[0]
        img = bytearray(b"\xff" * 0x40000)
        img[y.ORDER + shift:y.ORDER + shift + len(code.code)] = code.code
        return img, y.ORDER + shift + code.labels["restore"] - p.m96dis.logical(y.ORDER)

    def test_it_is_where_the_present_code_has_it(self):
        img, at = self.image()
        self.assertEqual(p.restore_at(img), at)

    def test_another_layout_is_found_too(self):
        """Release 13's part of bank 9 has it 39 bytes earlier."""
        img, at = self.image(shift=39)
        self.assertEqual(p.restore_at(img), at)

    def test_none_or_two_is_no_place(self):
        self.assertIsNone(p.restore_at(bytearray(b"\xff" * 0x40000)))
        img, at = self.image()
        img[at + 300:at + 300 + len(p.RESTORE_BEGINS)] = p.RESTORE_BEGINS
        self.assertIsNone(p.restore_at(img))


if __name__ == "__main__":
    unittest.main()
