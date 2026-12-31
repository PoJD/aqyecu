"""beside.py: the rule on drives made up. No image: the program is the owner's."""
import json
import os
import pickle
import sys
import tempfile
import unittest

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


    def test_a_band_asked_again(self):
        rules = {"B2": "holds", "B3": "does not hold: cylinder 2 open 2400-2800 rpm -3.34"}
        self.assertFalse(beside.passed(rules))
        self.assertTrue(beside.passed(rules, [{"stands": False}]))
        self.assertFalse(beside.passed(rules, [{"stands": True}]))
        self.assertFalse(beside.passed(dict(rules, B2="does not hold: x"), [{"stands": False}]))
        two = [8.7, 17.4, 8.7, 8.7, 17.4, 8.7]                                      # one piece, two ways to end
        self.assertFalse(beside.stands(two, two[::-1])[2])
        self.assertTrue(beside.stands([10.0, 10.1, 9.9, 10.0], [8.5, 8.6, 8.4, 8.5])[2])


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
            driven = {f["after"]["sha256"] for f in json.load(fh).values()}
        n = max(releases)
        self.assertIn(releases[n], driven, f"release {n} was not driven beside the one before it: lab/beside.py run")

    @unittest.skipIf(np is None, "numpy is not installed")
    def test_what_is_kept_says_what_its_rules_say(self):
        for k, found in beside.kept().items():
            self.assertEqual(found["passed"], beside.passed(found["rules"], found.get("again", ())), k)
            self.assertEqual(k, beside.key(found))


if __name__ == "__main__":
    unittest.main()
