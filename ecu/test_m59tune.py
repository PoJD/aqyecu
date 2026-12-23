#!/usr/bin/env python3
"""The spark and the fuel tuned over CAN (m59tune.py; docs/proposals.md
C32): the desk's checks as tests, the rules in Python. No ECU image."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59tune as u   # noqa: E402


class TheCode(unittest.TestCase):
    def test_every_check(self):
        for what, ok in u.checks():
            self.assertTrue(ok, what)


class TheRules(unittest.TestCase):
    def test_cells(self):
        n = [u.cell_of("full", r) for r in u.SPARK_FULL_RPM]
        n += [u.cell_of("part", r) for r in u.SPARK_PART_RPM]
        n += [u.cell_of("fuel", c, k) for c in (1, 2, 3, 4) for k in ("part", "low", "high")]
        self.assertEqual(n, list(range(u.CELLS)))
        steps = [(i % 16) - 8 for i in range(u.CELLS)]
        self.assertEqual(u.unpack(u.pack(steps)), steps)

    def test_a_row_moves_itself_and_the_way_to_its_neighbours(self):
        cells = [0] * u.CELLS
        cells[u.cell_of("full", 4000)] = -4
        at = lambda rpm, load=130: u.spark_step(cells, rpm // u.RPM, load)  # noqa: E731
        self.assertEqual([at(r) for r in (3000, 3480, 4000, 4320, 4600, 5000)],
                         [0, -2, -4, -2, 0, 0])
        self.assertEqual(at(4000, u.LOAD_PART), 0)      # part throttle has its own
        self.assertEqual(at(4000, u.LOAD_PART + 16), -2)
        cells[u.cell_of("full", 6200)] = -2
        self.assertEqual((at(6200), at(6800)), (-2, -2))

    def test_the_guard_takes_what_was_added_alone(self):
        cells = [3] * 10 + [0] * 12
        self.assertEqual(u.spark_step(cells, 125, 130), 3)
        self.assertEqual(u.spark_step(cells, 125, 130, fell=True), 0)
        self.assertEqual(u.spark_step([-3] * 10 + [0] * 12, 125, 130, fell=True), -3)

    def test_the_fuel(self):
        cells = [0] * u.CELLS
        cells[u.cell_of("fuel", 2, "part")] = 2
        cells[u.cell_of("fuel", 2, "high")] = 4
        w = 128 << 8
        f = lambda c, rpm, load: u.fuel_word(w, cells, c, rpm // u.RPM, load) / 256  # noqa: E731
        self.assertEqual([f(c, 2400, 60) for c in (1, 2, 3, 4)], [128, 130, 128, 128])
        self.assertEqual((f(2, 1480, 60), f(2, 2000, 60)), (128, 130))
        self.assertEqual((f(2, 3000, 130), f(2, 4000, 130)), (128, 132))
        self.assertEqual(u.fuel_word(139 << 8, cells, 2, 125, 130), 140 << 8)

    def test_the_sets(self):
        d = u.data_bytes(((0,) * u.CELLS, u.unpack(u.pack({3: -1}))), 1)
        self.assertEqual(len(d), 12 + 2 + 22)
        self.assertLessEqual(u.DATA + 14 + u.MOST_SETS * u.CELL_BYTES, u.DATA_END)
        for bad in (dict(sets=(u.unpack(u.pack({3: -1})),)), dict(default=1),
                    dict(sets=((0,) * 22, u.unpack(u.pack({11: -1})))), dict(sets=())):
            with self.assertRaises(ValueError):
                u.data_bytes(**bad)


if __name__ == "__main__":
    unittest.main()
