"""drive.py: the car on the learnt engine's crank, the gears off a series, the
rules on figures made up. No image: the program itself is the owner's."""
import math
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
    import crank
    import drive
    import road


class _Fuel:
    fuel = [[], [], [], []]


def left_to_turn(e, seconds):
    t = n = 0
    while t < seconds:
        t += e.step(n, t, _Fuel) * 1e-6
        n = (n + 1) % 240


def fake(n=1500, kmh=60.0, gear=4):
    s = {k: np.zeros(n) for k in ("t", "rpm", "kmh", "throttle", "plate", "closed", "gear", "torque", "lam")}
    s["t"], s["kmh"][:] = np.arange(n) * drive.PASS_S, kmh
    s["closed"], s["gear"][:] = np.ones(n, dtype=bool), gear
    s["throttle"][:] = 100
    s["throttle"][:50] = 38
    s["rpm"][:] = kmh / 3.6 / drive.METRES[gear] * 30 / math.pi
    return s


@unittest.skipIf(np is None, "numpy is not installed")
class OnItsCrank(unittest.TestCase):
    def engine(self, rpm, flow, spark, gear):
        e = drive.make(crank.Crank.kept())(1)
        e.quiet, e.free, e.gain = True, True, None               # every burn at lambda 1
        e.w, e.flow, e.sparked = rpm * math.pi / 30, flow, [spark] * 4
        e.p = e.level(flow, rpm)
        e.trap, e.charge = [e.p] * 4, [e.drawn(e.p)] * 4
        e.gear, e.held, e.v = gear, True, rpm * math.pi / 30 * drive.METRES.get(gear, 0.0)
        return e

    def test_the_ton_and_a_third_gains_what_the_torque_gives_it(self):
        e = self.engine(3000, 47.0, 22.0, 4)
        v, e.torque = e.v, 0.0
        left_to_turn(e, 0.5)
        self.assertGreater(e.torque, 100)
        self.assertLess(e.torque, 190)
        k = drive.METRES[4]
        want = (e.torque / k - e.road_n()) / (road.MASS + road.WHEELS_J / road.RADIUS ** 2 + e.alone / k ** 2) * 0.5
        self.assertAlmostEqual(e.v - v, want, delta=0.12 * want)
        self.assertAlmostEqual(e.v, e.w * k, places=6)

    def test_out_of_gear_the_road_slows_the_car_and_the_engine_is_its_own(self):
        e = self.engine(2500, 3.0, 10.0, 0)
        e.v, e.held = 20.0, False
        left_to_turn(e, 1.0)
        self.assertAlmostEqual(20.0 - e.v, e.road_n() / road.MASS, delta=0.03)
        self.assertLess(e.w * 30 / math.pi, 2300)

    def test_a_clutch_let_in_brings_the_two_together(self):
        e = self.engine(3500, 10.0, 25.0, 4)
        e.held, e.v = False, 2600 * math.pi / 30 * drive.METRES[4]
        left_to_turn(e, 0.6)
        self.assertTrue(e.held)
        self.assertAlmostEqual(e.w * 30 / math.pi, 2600, delta=120)

    def test_the_roads_own_speed_stands_when_it_is_given(self):
        e = self.engine(3000, 47.0, 22.0, 4)
        e.given = 25.0
        left_to_turn(e, 0.5)
        self.assertEqual(e.v, 25.0)
        self.assertAlmostEqual(e.w, 25.0 / drive.METRES[4], places=6)

    def test_the_gas_comes_sooner_with_more_air(self):
        self.assertAlmostEqual(drive._flow_time(drive.IDLE_GS, 0.302, 0.03), 0.302)
        self.assertLess(drive._flow_time(30.0, 0.302, 0.03), 0.04)

    def test_the_probe_reads_higher_in_a_rich_mixture_alone(self):
        self.assertEqual(drive.rich_mv(1.0), 0.0)
        self.assertEqual(drive.rich_mv(0.985), 0.0)         # the idle's swing is left as it was fitted
        self.assertAlmostEqual(730 + drive.rich_mv(0.837), 870, delta=6)


@unittest.skipIf(np is None, "numpy is not installed")
class Read(unittest.TestCase):
    def test_the_states_of_a_pass(self):
        s = fake()
        s["plate"][700:] = 80
        way = drive.Way(s, 0, 1500)
        got = [drive.STATES[k] for k in drive.state_of(way, np.zeros(1500, dtype=bool))]
        self.assertEqual((got[10], got[400], got[1000]), ("let go", "part", "full"))
        self.assertEqual(drive.STATES[drive.state_of(way, np.ones(1500, dtype=bool))[400]], "open")

    def test_a_gear_about_to_take_hold_slips(self):
        s = fake()
        s["closed"][:600], s["gear"][:600] = False, 0
        gear, slips = drive.gears(s)
        self.assertEqual((gear[599], bool(slips[599]), gear[300], bool(slips[300]), bool(slips[600])), (4, True, 0, False, False))

    def test_a_swings_seconds(self):
        t = np.arange(1000) * drive.PASS_S
        self.assertAlmostEqual(drive.swings(3 * np.sign(np.sin(2 * math.pi * t / 1.4 + 0.3))), 1.4, delta=0.03)
        self.assertIsNone(drive.swings(np.zeros(1000)))


@unittest.skipIf(np is None, "numpy is not installed")
class Rules(unittest.TestCase):
    def found(self, **k):
        return {"road_speed": {"10.0": [40, 3.0, 4.0, 9.0]}, "cells": {"part": {"load": [9, 0.1, 2.0], "spark": [9, 0, 1.0]}}, "faults": {},
                "resets": 0, "pieces": 40, "swing_part": [5, 1.0, 1.1], **k}

    def test_all_four_hold_and_each_can_fail(self):
        self.assertEqual(set(drive.judge(self.found()).values()), {"holds"})
        self.assertNotEqual(drive.judge(self.found(road_speed={"10.0": [40, 5.0, 4.0, 9.0]}))["W1"], "holds")
        self.assertIn("spark part", drive.judge(self.found(cells={"part": {"spark": [9, 0, 4.0]}}))["W2"])
        self.assertNotEqual(drive.judge(self.found(faults={"36": 9}))["W3"], "holds")
        self.assertNotEqual(drive.judge(self.found(swing_part=[5, 1.0, 1.4]))["W4"], "holds")

    def test_the_probes_level_is_asked_of_a_drive_with_a_minute_at_full_throttle(self):
        found = self.found()
        found.update(gas="off the idle too")
        found["cells"].setdefault("full", {})["front"] = [90, -0.02, 0.03]
        self.assertEqual(drive.judge(found)["W5"], "holds")
        found["cells"]["full"]["front"] = [90, -0.18, 0.18]
        self.assertEqual(drive.judge(found)["W5"], "does not hold")
        found["cells"]["full"]["front"][0] = 5
        self.assertNotIn("W5", drive.judge(found))

    def test_the_kept_drives_verdicts_are_the_rules_on_their_figures(self):
        import json
        with open(os.path.join(HERE, "drive.json"), encoding="utf-8") as fh:
            kept = json.load(fh)
        self.assertLessEqual({"146 flat", "162 flat", "164 flat", "146 car"}, set(kept))
        for name, found in kept.items():
            self.assertEqual(drive.judge(found), found["rules"], name)


if __name__ == "__main__":
    unittest.main()
