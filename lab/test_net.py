"""`net.py`: the slopes hold to differences, a bend is learnt, a kept
network answers as it did."""
import os
import sys
import tempfile
import unittest

try:
    import numpy as np
except ImportError:                                     # the lab's own dependency, not the tools'
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net as netlib  # noqa: E402


class Slopes(unittest.TestCase):
    def test_the_chain_rule_agrees_with_differences(self):
        rng = np.random.default_rng(3)
        for sizes in ((1, 1), (3, 4, 1), (2, 5, 4, 2)):
            net = netlib.Net(sizes, seed=5)
            for b in net.b:                             # a bias of nought hides a wrong slope by it
                b += rng.normal(size=b.shape)
            z, want = rng.normal(size=(9, sizes[0])), rng.normal(size=(9, sizes[-1]))
            error, dW, db = net.slopes(z, want)
            slow_W, slow_b = netlib.slopes_by_differences(net, z, want)
            self.assertAlmostEqual(error, net.error(z, want))
            for fast, slow in zip(dW + db, slow_W + slow_b):
                np.testing.assert_allclose(fast, slow, atol=1e-7)

    def test_a_step_against_the_slope_lowers_the_error(self):
        rng = np.random.default_rng(0)
        net = netlib.Net((2, 6, 1), seed=0)
        z, want = rng.normal(size=(50, 2)), rng.normal(size=(50, 1))
        before, dW, db = net.slopes(z, want)
        for a, g in zip(net.W + net.b, dW + db):
            a -= 0.01 * g
        self.assertLess(net.error(z, want), before)

    def test_the_count_of_weights(self):
        self.assertEqual(netlib.Net((3, 8, 1)).weights(), 3 * 8 + 8 + 8 + 1)


class Learning(unittest.TestCase):
    def setUp(self):
        self.x = np.linspace(-2, 2, 200).reshape(-1, 1)
        self.y = self.x ** 2

    def test_a_bend_is_learnt_and_a_line_cannot(self):
        bend = netlib.Net((1, 4, 1), seed=0)
        bend.fit_scales(self.x, self.y)
        history = netlib.train(bend, self.x, self.y, passes=300, batch=32, rate=0.02)
        self.assertLess(history[-1], 0.01)
        self.assertLess(history[-1], history[0] / 50)
        line = netlib.Net((1, 1), seed=0)               # no layer between: a weighted sum, a regression
        line.fit_scales(self.x, self.y)
        self.assertGreater(netlib.train(line, self.x, self.y, passes=300, batch=32, rate=0.02)[-1], 0.9)

    def test_the_plain_rule_learns_too(self):
        net = netlib.Net((1, 4, 1), seed=0)
        net.fit_scales(self.x, self.y)
        history = netlib.train(net, self.x, self.y, passes=300, batch=32, rate=0.05, rule="plain")
        self.assertLess(history[-1], history[0] / 5)

    def test_the_answer_is_in_the_answers_unit(self):
        x = np.linspace(1000, 5000, 100).reshape(-1, 1)
        y = 0.002 * x + 40
        net = netlib.Net((1, 1), seed=0)
        net.fit_scales(x, y)
        netlib.train(net, x, y, passes=200, batch=16, rate=0.02)
        np.testing.assert_allclose(net.predict(np.array([[3000.0]])), [[46.0]], atol=0.05)

    def test_a_kept_network_answers_as_it_did(self):
        net = netlib.Net((1, 4, 1), seed=0)
        net.fit_scales(self.x, self.y)
        netlib.train(net, self.x, self.y, passes=20, batch=32, rate=0.02)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "net.json")
            net.save(path, what="a test")
            again = netlib.Net.load(path)
        np.testing.assert_allclose(again.predict(self.x), net.predict(self.x), atol=1e-4)


if __name__ == "__main__":
    unittest.main()
