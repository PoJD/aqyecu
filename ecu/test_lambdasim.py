"""Tests for lambdasim.py: the direction of the bias, the size of one
step and the cycle it costs - the figures `ecu/README.md`, *The rear
loop and the bias*, quotes."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lambdasim as s  # noqa: E402

N = 120000


class Bias(unittest.TestCase):
    def test_no_wait_sits_on_the_switching_level(self):
        mean, _ = s.run(0, 10, 34, updates=N)
        self.assertLess(abs(mean), 0.01)

    def test_above_128_is_richer_and_below_leaner(self):
        self.assertGreater(s.run(5, 10, 34, updates=N)[0], 0.05)
        self.assertLess(s.run(-5, 10, 34, updates=N)[0], -0.05)

    def test_one_step_is_about_half_a_ramp(self):
        # ramp / 2 a step: 10 counts -> 0.015 %, 6 counts -> 0.009 %
        for ramp, jump in ((10, 34), (6, 20)):
            step = (s.run(10, ramp, jump, updates=N)[0]
                    - s.run(0, ramp, jump, updates=N)[0]) / 10
            half = 100 * ramp / 2 / s.UNITY
            self.assertLess(abs(step - half), 0.3 * half)

    def test_every_step_adds_an_update_to_the_cycle(self):
        base = s.run(0, 6, 20, updates=N)[1]
        self.assertLess(abs(s.run(40, 6, 20, updates=N)[1] - base - 40), 3)

    def test_the_whole_byte_stays_under_one_per_cent(self):
        self.assertLess(s.run(127, 6, 20, updates=N)[0], 0.6)
        self.assertLess(s.run(127, 10, 34, updates=N)[0], 1.0)


if __name__ == "__main__":
    unittest.main()
