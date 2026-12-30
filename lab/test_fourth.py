"""fourth.py: the next round is blind, its lines are the frozen ones, its rules on figures made up."""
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
    import burn
    import fourth


@unittest.skipIf(np is None, "numpy is not installed")
class Fourth(unittest.TestCase):
    def test_a_capture_there_when_it_was_written_is_refused(self):
        for c in (96, 146, 164):
            with self.assertRaises(SystemExit):
                fourth.said([165, c])
        fourth.said([165, 170])

    def test_the_lines_are_the_frozen_ones(self):
        self.assertEqual(fourth.digest(), fourth.FROZEN)

    def test_k1_and_k3_on_rows_made_up(self):
        n = 400                                         # 200 s of pulls on each of three captures, the spark late in one half and early in the other
        rng, x = np.random.default_rng(2), np.zeros((3 * n * 4, 7))
        x[:, 1] = np.tile(np.repeat([-3.0, 3.0], 2 * n), 3)
        r = {"x": x, "cyl": np.tile(np.arange(4), 3 * n), "capture": np.repeat([165, 166, 167], 4 * n), "s": 0.5}
        import json
        import knock
        with open(fourth.KEPT, encoding="utf-8") as fh:
            line = knock.Line.from_json(json.load(fh)["lines"]["again"]["line"])
        r["k"] = rng.poisson(line.predict(dict(r, k=np.zeros(len(x)))) * r["s"]).astype(float)
        found = fourth.knock([165, 166, 167], rows=r, out=io.StringIO())
        self.assertEqual(found["K1''"][1:], ("holds", 3, 3))
        self.assertTrue(found["K3''"]["the four"]["inside"])
        r["k"] = np.where(r["cyl"] == 3, 1.0, 0.0)
        self.assertFalse(fourth.knock([165, 166, 167], rows=r, out=io.StringIO())["K3''"]["cylinder 4"]["inside"])

    def test_the_burns_two_thirds(self):
        k = len(burn.ANSWERS)
        net, doubt = {"all": [1.0] * k, **{c: [1.0] * k for c in "abcdef"}}, {"all": [0.5] * k, **{c: [0.5] * k for c in "abcdef"}}
        self.assertEqual(set(fourth.burn_rule(dict(net, a=[0.1] * k, b=[0.1] * k), doubt, "abcdef").values()), {"holds"})
        self.assertEqual(set(fourth.burn_rule(dict(net, a=[0.1] * k, b=[0.1] * k, c=[0.1] * k), doubt, "abcdef").values()), {"does not hold"})
        self.assertEqual(set(fourth.burn_rule(net, doubt, "ab").values()), {"too few captures"})


if __name__ == "__main__":
    unittest.main()
