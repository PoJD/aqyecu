"""`target.py`: the trim's target asked of stops already driven. The
arithmetic on evaluations made up here; no capture read but a short one."""
import os
import sys
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import target as t  # noqa: E402

NOUGHT = t.whole({})


def made(n, four=(129, 127, 138, 130), release=14, rough=None):
    """`evaluations()`'s own shape: n of them, one stop, no scatter."""
    return {"t": np.arange(n) * t.PERIOD, "r": np.tile(np.array(rough or (0.0,) * 4), (n, 1)),
            "counted": np.zeros((n, 4)), "b": np.tile(np.array(four, float), (n, 1)),
            "release": np.full(n, float(release)), "intake": np.full(n, 30.0), "load": np.full(n, 24.0)}


class Images(unittest.TestCase):
    def test_the_images_own_trim(self):
        fourteen, fifteen = t.image(14), t.image(15)
        self.assertEqual(fourteen.centre, {1: 129, 2: 127, 3: 138, 4: 130})
        self.assertEqual((fourteen.rule.window, fourteen.rule.reach), (64, 6))
        self.assertEqual(fourteen.target, {1: -0.3, 2: 0.0, 3: -0.3, 4: 0.0})
        self.assertEqual(fifteen.target, {1: -0.4, 2: -0.2, 3: -0.1, 4: 0.0})
        self.assertEqual(fifteen[:2], fourteen[:2])

    def test_an_image_with_no_trim_is_refused(self):
        for release in (2, 99):
            with self.assertRaises(ValueError):
                t.image(release)

    def test_a_target_no_image_could_hold_is_refused(self):
        self.assertEqual(t.parse(["level"]), NOUGHT)
        self.assertEqual(t.parse(["1=-0.4", "2=-0.2"]), {1: -0.4, 2: -0.2, 3: 0.0, 4: 0.0})
        for specs in (["1=-3"], ["5=0.1"], ["1=0.1", "1=0.2"]):
            with self.assertRaises(ValueError):
                t.parse(specs)


class Replay(unittest.TestCase):
    def test_a_richer_cylinder_reads_smoother_and_the_four_keep_their_mean(self):
        m = t.moved(np.array([1.0, 0, 0, -1.0]))
        self.assertLess(m[0], 0)
        self.assertGreater(m[3], 0)
        self.assertAlmostEqual(m.sum(), 0)
        np.testing.assert_allclose(t.moved(np.ones(4)), 0)

    def test_its_own_target_on_a_quiet_level_stop_changes_nothing(self):
        e = made(1000, rough=(-0.15, 0.15, -0.15, 0.15))
        r = t.replay(e, t.image(14).target)
        self.assertEqual(r["steps"], 0)
        np.testing.assert_allclose(r["rough"], e["r"])
        np.testing.assert_allclose(r["four"], e["b"])

    def test_the_trim_brings_the_means_to_the_target(self):
        """A stop far off, the target kept: it steps until inside the dead band."""
        e = made(4000, rough=(0.8, -0.3, -0.3, -0.2))
        r = t.replay(e, NOUGHT)
        self.assertGreater(r["steps"], 0)
        end = r["rough"][-1]
        self.assertLess(end.max() - end.min(), t.image(14).rule.dead + 0.01)
        self.assertGreater(r["four"][-1][0], 129)
        np.testing.assert_allclose(r["four"].sum(1), 524)

    def test_a_count_is_four_units_at_the_idles_load(self):
        e = made(400, rough=(-0.15, 0.15, -0.15, 0.15))
        e["r"][100] = (5.0, 0, 0, 0)
        e["r"][101] = (3.9, 0, 0, 0)
        e["r"][102] = (5.0, 0, 0, 0)
        e["load"][102] = 50.0
        e["load"][100] = np.nan                         # not heard: the idle's
        r = t.replay(e, t.image(14).target)
        np.testing.assert_allclose(r["counts"].sum(0), (1, 0, 0, 0))

    def test_never_past_the_reach_or_the_range(self):
        e = made(6000, rough=(3.0, 3.0, -3.0, -3.0))
        r = t.replay(e, NOUGHT)
        for i, c in enumerate(t.CY):
            self.assertGreaterEqual(r["four"][:, i].min(), max(124, t.image(14).centre[c] - 6))
            self.assertLessEqual(r["four"][:, i].max(), min(140, t.image(14).centre[c] + 6))
        self.assertGreater(r["limit"].sum(), 0)

    def test_a_short_stand_is_left_out(self):
        e = made(500)
        e["t"][100:] += 60                              # 100 evaluations, a drive, 400
        r = t.replay(e, NOUGHT)
        self.assertEqual(r["read"].sum(), 400)
        self.assertFalse(r["read"][:100].any())

    def test_the_range_holds_the_change(self):
        change, lo, hi = t.spread([10, 12, 9, 11, 10], [8, 9, 9, 9, 8])
        self.assertAlmostEqual(change, 43 / 52 - 1)
        self.assertLess(lo, change)
        self.assertGreater(hi, change)


class OnTheCar(unittest.TestCase):
    def test_a_capture_with_the_four_held(self):
        """`110` (release 6, an SET held through the stop): the ECU's counts,
        and roughness of 4 units and over in as many evaluations."""
        e = t.load("110")
        self.assertEqual(set(e["release"]), {6.0})
        self.assertEqual(e["counted"].sum(), 15)
        self.assertEqual((e["r"] >= t.COUNT).sum(), 15)
        self.assertEqual(len({tuple(b) for b in e["b"]}), 1)


if __name__ == "__main__":
    unittest.main()
