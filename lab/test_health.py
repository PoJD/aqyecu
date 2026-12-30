"""health.py: the air's trend on captures made up; the kept yardstick is the kept network's."""
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

try:
    import numpy as np
except ImportError:                                  # the lab's own dependency
    np = None

if np is not None:
    import health


def rows(*figures):
    return [dict(zip(("idle", "light", "open"), ("" if x is None else str(x) for x in f))) for f in figures]


@unittest.skipIf(np is None, "numpy is not installed")
class TheTrend(unittest.TestCase):
    def test_a_cell_wants_its_rows_and_is_cut_where_it_stands(self):
        X = np.array([[2.0, 800, 20]] * 30 + [[12.0, 2100, 20]] * 25 + [[80.0, 3000, 20]] * 5)
        got = health.cut(X, np.arange(60.0))
        self.assertEqual(sorted(got), [(0, 2), (3, 5)])
        self.assertEqual(got[0, 2], (30, 14.5))

    def test_the_networks_own_shape_is_taken_off(self):
        by = {n: {(6, 9): (200, 12.0 + n % 3), (0, 2): (400, 1.0)} for n in range(6)}
        base = health.yardstick(by)
        self.assertEqual(base[6, 9], 13.0)
        got = health.figures({(6, 9): (200, 13.0), (0, 2): (400, -3.0), (7, 9): (900, 40.0)}, base)
        self.assertEqual(got["open"], (200, 0.0))           # and a cell without a base says nothing
        self.assertEqual(got["idle"][1], -4.0)
        self.assertEqual(got["light"], (0, None))

    def test_a_ten_moved_held_or_said_nothing(self):
        got = health.judge(rows((0.5, -3, None), (0.1, -2.5, 1), (None, -2.2, 1)))
        self.assertEqual([got[k][0] for k in ("idle", "light", "open")], ["NOT ENOUGH", "MOVED", "NOT ENOUGH"])
        self.assertEqual(health.judge(rows((1.9, 0, 0), (-1, 0, 0), (1.8, 0, 0)))["idle"][0], "HOLDS")

    def test_what_a_move_could_be(self):
        say = lambda *f: health.meaning(health.judge(rows(*[f] * 3)))  # noqa: E731
        self.assertEqual(say(0, 0, 0), "")
        self.assertIn("meter", say(-3, -3, -3))
        self.assertIn("throttle body", say(-3, 0, 0))
        self.assertIn("filter", say(0, 0, -3))
        self.assertIn("no one cause", say(-3, 3, 0))

    def test_only_whole_tens_not_read_yet_are_due(self):
        self.assertEqual(health.tens(159, {}), [])
        self.assertEqual(health.tens(166, {}), [160])
        self.assertEqual(health.tens(166, dict.fromkeys(range(151, 161))), [])

    def test_the_kept_yardstick_is_the_kept_networks(self):
        base, d = health.base_kept()
        self.assertGreater(len(base), 15)
        for name in health.REGIONS:                  # a ten of the base itself never moves
            self.assertLess(max(map(abs, d["spread"][name]["tens"])), health.MOVED / 2)

    def test_the_kept_rows_print(self):
        have = health.kept()
        for e in {(n + 9) // 10 * 10 for n in have}:
            health.told(e, [have[n] for n in range(e - 9, e + 1) if n in have], io.StringIO())


if __name__ == "__main__":
    unittest.main()
