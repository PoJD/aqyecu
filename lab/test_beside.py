"""beside.py: the rule on drives made up. No image: the program is the owner's."""
import contextlib
import io
import json
import os
import pickle
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    import numpy as np
except ImportError:                                  # the lab's own dependency
    np = None

if np is not None:
    import beside
    import drive

N = 6000                                             # a minute at full throttle


def ran(seed, spark=(0, 0, 0, 0), load=0.0, lam=0.0, faults=(), resets=0, hole=None, load_at=125.0):
    rng = np.random.default_rng(seed)
    got = {k: v + rng.normal(0, w, N) for k, v, w in
           (("rpm", 5900.0, 100), ("load", load_at + load, 0.2), ("cap", 148.0, 0.1), ("lam", lam, 0.3), ("front", 0.87, 0.005), ("v", 30.0, 0.01))}
    if hole:
        cell, value, seconds = hole
        got[cell][1000:1000 + int(seconds * 100)] = value
    t = np.arange(0, N * drive.PASS_S, 0.005)
    c = np.arange(len(t)) % 4 + 1
    got["burns"] = np.column_stack([t, c, 27 + np.array(spark)[c - 1] + rng.normal(0, 0.3, len(t)), np.ones(len(t))])
    return got, resets, list(faults)


def ruled(new, expect=(), old=None, again=None):
    state = np.full(N, drive.STATES.index("full"))
    told = beside.tell([(state, old or ran(1), new, again or ran(2))])
    return beside.judge(told, [(t, beside.expectation(t)) for t in expect])


@unittest.skipIf(np is None, "numpy is not installed")
class TheRule(unittest.TestCase):
    def test_the_same_program_on_other_burns_passes(self):
        self.assertTrue(beside.passed(ruled(ran(3))))

    def test_a_cylinders_spark_nobody_foretold(self):
        got = ruled(ran(3, spark=(0, 0, -1.5, 0)))
        self.assertIn("cylinder 3 full 5600-6000 rpm -1.5", got["B3"])
        self.assertNotIn("cylinder 2", got["B3"])

    def test_the_same_spark_foretold(self):
        self.assertTrue(beside.passed(ruled(ran(3, spark=(0, 0, -1.5, 0)), ["3 full 5000-7000 = -1.5"])))

    def test_foretold_and_not_found(self):
        self.assertIn("cylinder 3", ruled(ran(3), ["3 full 5000-7000 = -1.5"])["B6"])
        self.assertIn("burns", ruled(ran(3, spark=(0, 0, -1.5, 0)), ["3 full 5000-7000 load 140- = -1.5"])["B6"])
        self.assertIn("lam full: no difference".split(":")[1], ruled(ran(3), ["full lam"])["B6"])

    def test_the_load_and_the_controller(self):
        self.assertIn("load full", ruled(ran(3, load=-1.0))["B2"])
        self.assertIn("lam full", ruled(ran(3, lam=-2.0))["B2"])
        self.assertEqual(ruled(ran(3, lam=-2.0), ["full lam"])["B2"], "holds")

    def test_a_hole_the_mean_does_not_show(self):
        for hole in (("load", 100.0, 0.4), ("lam", -14.0, 0.4)):
            got = ruled(ran(3, hole=hole))
            self.assertNotEqual(got["B5"], "holds", hole)
        self.assertEqual(ruled(ran(3, hole=("lam", -14.0, 0.2)))["B5"], "holds")
        self.assertEqual(ruled(ran(3, hole=("lam", -14.0, 0.4)), old=ran(1, hole=("lam", -14.0, 0.4)))["B5"], "holds")

    def test_faults_and_resets(self):
        self.assertIn("16 in 1", ruled(ran(3, faults=[16]))["B1"])
        self.assertEqual(ruled(ran(3, faults=[28]), old=ran(1, faults=[28]))["B1"], "holds")
        self.assertIn("resets", ruled(ran(3, resets=1))["B1"])

    def test_an_expectation_misspelt_is_refused(self):
        for text in ("cylinder 3 later", "full spark", "5 full 0-1 = 2"):
            with self.assertRaises(SystemExit):
                beside.expectation(text)
        self.assertEqual(beside.expectation("let go lam"), {"state": "let go", "cell": "lam"})
        self.assertEqual(beside.expectation("all let go 1800-2000 = +0.75")["cylinders"], (1, 2, 3, 4))


class AMomentsChance(unittest.TestCase):
    """A shift's spark hangs on the moment it falls on: whole pieces lie degrees apart on another draw."""

    @staticmethod
    def ruled(moved):
        rng, state = np.random.default_rng(5), np.full(N, drive.STATES.index("open"))
        rows = [(state, *(ran(3 * p + n, spark=(rng.normal(0, 2) + (moved if n == 1 else 0),) * 4) for n in range(3))) for p in range(20)]
        return beside.judge(beside.tell(rows))["B3"]

    def test_no_band_is_named_for_it(self):
        self.assertEqual(self.ruled(0.0), "holds")

    def test_a_change_over_it_still_is(self):
        self.assertIn("cylinder 1 open", self.ruled(-4.0))


def burns(*groups, cylinder=2, state="open", load=60.0, piece=0):
    """`burns_of()`'s rows: (how many, rpm, deg) each."""
    return np.array([(cylinder, deg, drive.STATES.index(state), rpm, load, piece) for n, rpm, deg in groups for _ in range(n)], dtype=float)


@unittest.skipIf(np is None, "numpy is not installed")
class ABandAskedAgain(unittest.TestCase):
    """The audit's A036.8: the repeat makes the figure B3 made, and too little is no yes."""
    BAND = {"cylinder": 2, "state": "open", "rpm": 2400, "pieces": [[0, 30.0]], "weights": [[2400, 50]]}
    TWO = dict(BAND, weights=[[2400, 20], [2640, 20]])
    RULES = {"B2": "holds", "B3": "does not hold: cylinder 2 open 2400-2800 rpm +3.00"}

    def test_the_same_engine_speeds_against_each_other(self):
        """3 deg later at both speeds, more burns at the later one: the band's plain mean is the same 16.5."""
        old, new = burns((20, 2440, 12), (60, 2680, 18)), burns((60, 2440, 15), (20, 2680, 21))
        self.assertAlmostEqual(old[:, 1].mean(), new[:, 1].mean())
        n, d = beside.one_draw(old, new, self.TWO, [])
        self.assertEqual((n, d), (40, {2400: 3.0, 2640: 3.0}))
        self.assertEqual(beside.answer([d] * 8, self.TWO["weights"])[2], beside.STANDS)

    def test_the_weights_are_those_the_band_was_named_by(self):
        """A036.8a: +3 at 2,440 rpm in fifty burns, -3 at 2,680 where the older image's second run had ten: +2 it was
        named by, and the repeat without that run made nought of the same traces."""
        old, new, control = burns((50, 2440, 12), (50, 2680, 12)), burns((50, 2440, 15), (50, 2680, 9)), burns((50, 2440, 12), (10, 2680, 12))
        band, = [b for b in beside.sparks([old, new, control], [])[0] if beside.off_it(b)]
        self.assertAlmostEqual(band.deg, 2.0)
        weights = [[rpm, min(n)] for rpm, n, _ in band.bins]
        self.assertEqual(weights, [[2400, 50], [2640, 10]])
        n, d = beside.one_draw(old, new, dict(self.BAND, weights=weights), [])
        self.assertEqual(beside.answer([d] * 8, weights), (2.0, 0.0, beside.STANDS))

    def test_a_speed_the_band_was_named_by_has_to_come(self):
        weights = [[2400, 50], [2640, 10]]
        self.assertEqual(beside.answer([{2400: 0.0}] * 20, weights), (None, None, beside.UNTOLD))
        self.assertEqual(beside.answer([{2400: 0.0, 2640: 0.0}] * 7 + [{2400: 0.0}] * 13, weights)[2], beside.UNTOLD)
        self.assertEqual(beside.answer([{2400: 0.0, 2640: 0.0}] * 8 + [{2400: 0.0}] * 12, weights)[2], beside.LEVEL)
        # and one it was not named by weighs nothing
        self.assertEqual(beside.one_draw(burns((50, 2440, 12), (50, 2680, 12)), burns((50, 2440, 12), (50, 2680, 40)), self.BAND, []), (50, {2400: 0.0}))

    def test_what_was_foretold_is_left_out(self):
        e = [("2 open 2400-2480 = +3", beside.expectation("2 open 2400-2480 = +3"))]
        n, d = beside.one_draw(burns((20, 2440, 12), (20, 2680, 18)), burns((20, 2440, 15), (20, 2680, 18)), self.TWO, e)
        self.assertEqual((n, d), (20, {2640: 0.0}))

    def test_a_piece_the_band_does_not_come_from_and_too_few_burns(self):
        self.assertEqual(beside.one_draw(burns((50, 2440, 12), piece=1), burns((50, 2440, 12), piece=1), self.BAND, []), (0, None))
        self.assertEqual(beside.one_draw(burns((50, 2440, 12)), burns((9, 2440, 12)), self.BAND, []), (9, None))

    def test_too_little_is_no_level(self):
        w, of = self.BAND["weights"], lambda *x: [None if d is None else {2400: d} for d in x]     # noqa: E731
        for few in ((), (0.0,), (0.0,) * (beside.DRAWS - 1), (None,) * 20, (0.0,) * 8 + (None,) * 8):
            self.assertEqual(beside.answer(of(*few), w)[2], beside.UNTOLD, few)
        self.assertEqual(beside.answer(of(*(0.1, -0.1) * 8), w)[2], beside.LEVEL)
        self.assertEqual(beside.answer(of(*(2.0, -2.0) * 8), w)[2], beside.UNTOLD)      # nought in the mean, and an error over half a degree
        x = np.array([0.3, -0.2, 0.1, 0.4, 0.0, -0.1, 0.2, 0.5])                        # one speed: the error is the mean's
        self.assertAlmostEqual(beside.answer(of(*x), w)[1], x.std(ddof=1) / np.sqrt(8))

    def asked(self, n, **more):
        """`again()` whole with a drive made up: `n` burns a draw of each image, no program and no process."""
        found = {"capture": 166, "piece_s": 30.0, "skip": 0, "every": 1, "expected": [], "named": [self.BAND], "date": "", "pieces": 1, "rules": self.RULES, **more}
        got = {"burns": np.array([[0.0, 2, 15.0]] * n), "rpm": np.array([2440.0]), "load": np.array([80.0])}
        pool = mock.MagicMock()
        with mock.patch.object(drive, "pieces", return_value=([(None, 0, 3000)], {})), mock.patch.object(beside, "ProcessPoolExecutor", return_value=pool), \
                mock.patch.object(drive, "back", side_effect=lambda _, work: [(None, None, got)] * len(work)), \
                mock.patch.object(drive, "state_of", return_value=np.array([drive.STATES.index("open")])):
            found["again"] = beside.again(None, None, found, out=io.StringIO())
        found["passed"] = beside.passed(found["rules"], found["named"], found["again"])
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as said:
            path = os.path.join(d, "beside.json")
            beside.keep_all({"x": found}, path)
            with mock.patch.object(beside, "kept", return_value=beside.kept(path)):
                self.assertEqual(beside.main(["show"]), 0)
        return found["passed"], said.getvalue()

    def test_an_answer_without_a_figure_is_shown(self):
        """The audit's A036.8c: from the draws through the file to `show`."""
        ok, said = self.asked(9)
        self.assertFalse(ok)
        self.assertIn("no figure on 8 draws of 9-9 burns in common, NOT TOLD", said)
        ok, said = self.asked(10)
        self.assertTrue(ok)
        self.assertIn("+0.00 +- 0.00 on 8 draws of 10-10 burns in common, LEVEL", said)

    def test_a_band_named_by_the_older_rule_is_refused(self):
        """A036.8b: three numbers of pieces are not the band's pieces."""
        with self.assertRaisesRegex(SystemExit, "anew"):
            self.asked(10, named=[dict(self.BAND, pieces=[30, 40, 41])])
        with self.assertRaisesRegex(SystemExit, "anew"):
            self.asked(10, named=[{k: v for k, v in self.BAND.items() if k != "weights"}])

    def test_more_draws_go_on_from_those_kept(self):
        """Through the file: its keys are words there."""
        had = json.loads(json.dumps([dict(self.BAND, burns=[10] * 8, by_speed=[{"2400": 6.0}] * 8)]))
        with mock.patch.object(beside, "DRAWS", 10), mock.patch.object(beside.again, "__defaults__", (10, 4, None, None)):
            found = {"capture": 166, "piece_s": 30.0, "skip": 0, "every": 1, "expected": [], "named": [self.BAND], "again": had}
            got = {"burns": np.array([[0.0, 2, 15.0]] * 10), "rpm": np.array([2440.0]), "load": np.array([80.0])}
            with mock.patch.object(drive, "pieces", return_value=([(None, 0, 3000)], {})), mock.patch.object(beside, "ProcessPoolExecutor", return_value=mock.MagicMock()), \
                    mock.patch.object(drive, "back", side_effect=lambda _, work: [(None, None, got)] * len(work)), \
                    mock.patch.object(drive, "state_of", return_value=np.array([drive.STATES.index("open")])):
                said, = beside.again(None, None, found, out=io.StringIO())
        self.assertEqual((said["draws"], round(said["deg"], 3)), (10, 4.8))

    def test_only_level_and_of_the_same_band_passes(self):
        named = [{k: v for k, v in self.BAND.items()}]
        said = lambda **k: [dict(self.BAND, answer=beside.LEVEL, **{})] if not k else [dict(dict(self.BAND, answer=beside.LEVEL), **k)]  # noqa: E731
        self.assertTrue(beside.passed(self.RULES, named, said()))
        self.assertFalse(beside.passed(self.RULES, named, []))
        for other in ({"cylinder": 4}, {"state": "part"}, {"rpm": 2800}, {"answer": beside.UNTOLD}, {"answer": beside.STANDS}, {"answer": None}):
            self.assertFalse(beside.passed(self.RULES, named, said(**other)), other)
        self.assertFalse(beside.passed(dict(self.RULES, B2="does not hold: x"), named, said()))
        self.assertFalse(beside.passed(self.RULES, [], said()))              # a record that does not say which


@unittest.skipIf(np is None, "numpy is not installed")
class WhatTheRunsShare(unittest.TestCase):
    """The audit's A036.9: a burn of the new image is one burn."""

    def test_one_shared_burn_is_not_enough(self):
        on = {"cylinder": 3, "state": "full", "load": 125.0}
        old, e = burns((50, 6000, 24), **on), [(t, beside.expectation(t)) for t in ["3 full 5880-6600 load 117- = -1.5"]]
        for olds in (old, burns((1, 6000, 24), (49, 6280, 24), **on)):
            new = burns((1, 6000, 22.5), (49, 6120, 24), **on)
            _, told = beside.sparks([olds, new, olds], e)
            self.assertEqual((told[0][3], told[0][4], told[0][5]), (1, None, [50, 50, 50]))
        _, told = beside.sparks([old, burns((50, 6000, 22.5), **on), old], e)
        self.assertEqual(told[0][3:], (50, -1.5, [50, 50, 50], [(6000, [50, 50, 50], -1.5)]))

    def test_the_yardstick_has_to_be_one(self):
        self.assertEqual(ruled(ran(3))["B0"], "holds")
        self.assertIn("the same in 1 pieces of 1", ruled(ran(3), again=ran(1))["B0"])

    def test_no_burn_of_a_drive_has_a_scatter_of_its_own(self):
        """What two draws differ by is their start (the audit's A036.7)."""
        car = drive.make(mixture=False)(1)
        car.quiet = True
        self.assertEqual(({car.scatter(c) for c in range(4) for _ in range(25)}, car.scattered), ({(0.0, 0.0)}, 0))
        car.quiet = False
        for c in range(4):
            car.scatter(c)
        self.assertEqual(car.scattered, 4)


class GoingOn(unittest.TestCase):
    def test_a_comparison_broken_off_goes_on_from_its_file(self):
        s = {"t": np.arange(500) * drive.PASS_S, "rpm": np.full(500, 2000.0), "throttle": np.full(500, 9.0), "kmh": np.full(500, 60.0), "gear": np.full(500, 4), "closed": np.ones(500, dtype=bool)}
        with tempfile.TemporaryDirectory() as d:
            image, keep = os.path.join(d, "a.bin"), os.path.join(d, "keep.pkl")
            with open(image, "wb") as fh:
                fh.write(b"one")
            work = [(image, 166, s, a, a + 100, True, 1, False, None) for a in (0, 100, 200)]
            self.assertEqual(beside.began(None, work), [])
            self.assertEqual(beside.began(keep, work), [])
            with open(keep, "ab") as fh:
                for n in (7, 8):
                    pickle.dump((None, {"n": n}, 0, []), fh)
                fh.write(pickle.dumps((None, {"n": 9}, 0, []))[:-5])      # the break in the middle of a record
            for _ in range(2):
                ran = beside.began(keep, work)
                self.assertEqual([(r[0].a, r[0].n, r[2]["n"]) for r in ran], [(0, 100, 7), (100, 100, 8)])
            with self.assertRaises(SystemExit):
                beside.began(keep, work[:2])


class TheKept(unittest.TestCase):
    def test_the_newest_release_has_driven_beside_the_one_before(self):
        """The owner, 30/12/2026: every new image, before its write. No numpy: the two files alone."""
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "ecu", "tel_releases.json"), encoding="utf-8") as fh:
            releases = {int(n): r["sha256"] for n, r in json.load(fh).items() if n.isdigit()}
        with open(os.path.join(HERE, "beside.json"), encoding="utf-8") as fh:
            driven = {(f["before"]["sha256"], f["after"]["sha256"]) for f in json.load(fh).values()}
        n = max(releases)
        self.assertIn((releases[n - 1], releases[n]), driven, f"release {n} was not driven beside the one before it: lab/beside.py run")

    @unittest.skipIf(np is None, "numpy is not installed")
    def test_what_is_kept_says_what_its_rules_say(self):
        for k, found in beside.kept().items():
            self.assertEqual(found["passed"], beside.passed(found["rules"], found["named"], found.get("again", ())), k)
            self.assertEqual(k, beside.key(found))


if __name__ == "__main__":
    unittest.main()
