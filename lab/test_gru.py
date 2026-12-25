"""`gru.py`: the cell's arithmetic, by hand and against PyTorch's own."""
import os
import sys
import unittest

try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest("numpy is not installed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gru  # noqa: E402


class ByHand(unittest.TestCase):
    def test_it_keeps_a_number_until_told_to_write(self):
        cell = gru.by_hand()
        h = cell.start()
        h = cell.step(np.array([[0.5, 1.0]]), h)
        self.assertAlmostEqual(float(h[0, 0]), np.tanh(0.5), places=6)
        for value in (-0.9, 0.3, 0.8):
            h = cell.step(np.array([[value, 0.0]]), h)
        self.assertAlmostEqual(float(h[0, 0]), np.tanh(0.5), places=6)
        h = cell.step(np.array([[-0.4, 1.0]]), h)
        self.assertAlmostEqual(float(h[0, 0]), np.tanh(-0.4), places=6)

    def test_one_call_written_out(self):
        cell = gru.Cell(Wx=[[0.5], [-1.0], [2.0]], Wh=[[1.0], [0.5], [-1.5]], bx=[0.1, 0.2, 0.3], bh=[0.0, -0.2, 0.4])
        x, h = 0.7, -0.3
        r = gru.s(0.5 * x + 0.1 + 1.0 * h + 0.0)
        z = gru.s(-1.0 * x + 0.2 + 0.5 * h - 0.2)
        n = np.tanh(2.0 * x + 0.3 + r * (-1.5 * h + 0.4))
        self.assertAlmostEqual(float(cell.step(np.array([[x]]), np.array([[h]]))[0, 0]), z * h + (1 - z) * n, places=12)

    def test_kept_and_read_again(self):
        rng = np.random.default_rng(3)
        cell = gru.Cell(rng.normal(size=(12, 5)), rng.normal(size=(12, 4)), rng.normal(size=12), rng.normal(size=12))
        again = gru.Cell.from_json(cell.to_json(digits=9))
        x, h = rng.normal(size=(7, 5)), rng.normal(size=(7, 4))
        self.assertTrue(np.allclose(cell.step(x, h), again.step(x, h), atol=1e-7))
        self.assertEqual(cell.weights(), 12 * 5 + 12 * 4 + 24)


class AgainstTorch(unittest.TestCase):
    def test_the_same_state_as_pytorchs_cell(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch is not installed")
        torch.manual_seed(5)
        theirs = torch.nn.GRUCell(6, 9).double()
        ours = gru.Cell(*(p.detach().numpy() for p in (theirs.weight_ih, theirs.weight_hh, theirs.bias_ih, theirs.bias_hh)))
        x, h = torch.randn(4, 6).double(), torch.zeros(4, 9).double()
        mine = ours.start(4)
        for _ in range(50):
            h = theirs(x, h)
            mine = ours.step(x.numpy(), mine)
            x = torch.randn(4, 6).double()
        self.assertLess(float(np.abs(h.detach().numpy() - mine).max()), 1e-12)


if __name__ == "__main__":
    unittest.main()
