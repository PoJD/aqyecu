"""Tests for sparkmap.py on a synthetic image (no VW software in the
repository).

The image is test_m59img.py's with the main spark map's two axes at their
real address, a made-up map under them -- only the cells the recipes move
hold the original's values, as there -- and the curve on engine speed the
code adds.
"""

import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59img  # noqa: E402
import sparkmap  # noqa: E402
import test_m59img  # noqa: E402

WOT3 = "fuel34b-adv8-swing6-throttle-gate-wot3-tel2"
WOT4 = "fuel34b-adv8-swing6-throttle-gate-wot4-tel2"


def synthetic():
    """test_m59img's image with the spark map's axes, a made-up map that
    rises with engine speed and falls with load, and the curve."""
    img = bytearray(test_m59img.synthetic())
    head = (test_m59img.axis_points(
                164, [r // m59img.RPM_PER_UNIT for r in m59img.SPARK_MAP_RPM])
            + test_m59img.axis_points(166, list(m59img.SPARK_MAP_LOAD)))
    assert m59img.SPARK_MAP + len(head) == m59img.SPARK_MAP_DATA
    img[m59img.SPARK_MAP:m59img.SPARK_MAP_DATA] = head
    moved = {a: old for a, (old, _) in m59img.WOT_CELLS.items()}
    for i in range(16):
        for j in range(16):
            a = m59img.SPARK_MAP_DATA + 16 * i + j
            img[a] = moved.get(a, 40 + 2 * i - j)
    curve = test_m59img.axis_points(164, [16, 50, 100, 150]) + bytes(
        [30, 31, 32, 33])
    img[sparkmap.CURVE:sparkmap.CURVE + len(curve)] = curve
    img[0xBF00:0xBF02] = m59img.m59_sum(img).to_bytes(2, "big")
    return bytes(img)


class OnTheImage(unittest.TestCase):
    def setUp(self):
        self.orig = synthetic()
        p = mock.patch.object(m59img, "ORIGINAL_SHA256",
                              hashlib.sha256(self.orig).hexdigest())
        p.start()
        self.addCleanup(p.stop)
        p = mock.patch.dict(m59img.RECIPES)     # a test's recipes leave it
        p.start()
        self.addCleanup(p.stop)
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.store = os.path.join(self.dir.name, "spark_recipes.json")
        p = mock.patch.object(m59img, "SPARK_RECIPES", self.store)
        p.start()
        self.addCleanup(p.stop)
        self.path = os.path.join(self.dir.name, "original.bin")
        with open(self.path, "wb") as fh:
            fh.write(self.orig)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.stdout", out), mock.patch("sys.stderr", err):
            code = sparkmap.main(list(argv))
        return code, out.getvalue(), err.getvalue()


class Reading(OnTheImage):
    def test_the_grid_is_the_maps_sixteen_rows_under_its_own_axes(self):
        rows = sparkmap.grid(self.orig)
        self.assertEqual((len(rows), {len(r) for r in rows}), (16, {16}))
        a = m59img.spark_cell(5000, 130)
        self.assertEqual(rows[12][11], self.orig[a])
        self.assertEqual(rows[12][11], m59img.WOT_CELLS[a][0])

    def test_an_image_with_other_axes_there_is_refused(self):
        with self.assertRaisesRegex(ValueError, "spark map"):
            sparkmap.grid(test_m59img.synthetic())
        img = bytearray(self.orig)
        img[m59img.SPARK_MAP + 3] += 1          # a row a step further on
        img[m59img.SPARK_MAP + 4] -= 1
        with self.assertRaisesRegex(ValueError, "other axes"):
            sparkmap.grid(bytes(img))

    def test_the_curve_is_read_from_the_image(self):
        self.assertEqual(sparkmap.curve(self.orig),
                         ([640, 2000, 4000, 6000], [30, 31, 32, 33]))

    def test_a_lookup_stands_on_a_cell_at_a_node_and_weighs_four_between(self):
        rows = sparkmap.grid(self.orig)
        i, j = 3, 2                             # 1,800 rpm, load 40
        self.assertEqual(sparkmap.lookup(rows, 1800, 40), rows[i][j])
        want = (rows[i][j] + rows[i + 1][j] + rows[i][j + 1]
                + rows[i + 1][j + 1]) / 4
        self.assertAlmostEqual(sparkmap.lookup(rows, 1900, 45), want)

    def test_a_lookup_is_held_past_the_maps_ends(self):
        rows = sparkmap.grid(self.orig)
        self.assertEqual(sparkmap.lookup(rows, 500, 10), rows[0][0])
        self.assertEqual(sparkmap.lookup(rows, 7000, 250), rows[15][15])

    def test_the_angle_is_the_codes_sum_each_lookup_floored(self):
        cv = sparkmap.curve(self.orig)
        rows = [[68] * 16 for _ in range(16)]
        # 68 + 33 - 60 at 6,200 rpm: 30.75 deg, as 003.4 reads on the cap
        self.assertEqual(sparkmap.angle(rows, cv, 6200, 130), 30.75)
        # the curve stands at 32.5 at 5,000 rpm and counts as 32
        self.assertEqual(sparkmap.angle(rows, cv, 5000, 130), 30.0)
        rows[12][11], rows[12][12] = 60, 58     # 5,000 rpm, load 130 / 140
        self.assertEqual(sparkmap.angle(rows, cv, 5000, 140), 22.5)
        # between two columns the map's value is floored to a whole step
        self.assertEqual(sparkmap.angle(rows, cv, 5000, 139), 22.5)
        self.assertEqual(sparkmap.angle(rows, cv, 5000, 135), 23.25)

    def test_a_recipes_cells_are_named_by_row_and_column(self):
        cells = sparkmap.cells_of(WOT3)
        self.assertEqual(cells[(5000, 130)], (60, 62))
        self.assertEqual(cells[(5000, 140)], (58, 60))
        self.assertNotIn((5000, 130), sparkmap.cells_of(WOT4))
        self.assertEqual({k: v for k, v in cells.items() if k[0] != 5000},
                         sparkmap.cells_of(WOT4))
        # only the spark map's: the fuel mask and the rest are not listed
        self.assertTrue(all(rpm in sparkmap.RPM and load in sparkmap.LOAD
                            for rpm, load in cells))


class Edits(OnTheImage):
    def setUp(self):
        super().setUp()
        self.rows = sparkmap.grid(self.orig)
        self.base = sparkmap.grid(m59img.shaped(self.orig, WOT3)[0])

    def test_a_step_counts_from_the_base_and_a_list_names_several_cells(self):
        self.assertEqual(
            sparkmap.edits([], ["5000:130,140=-2"], self.base, self.rows),
            {(5000, 130): 60, (5000, 140): 58})

    def test_a_run_takes_every_row_and_column_between(self):
        got = sparkmap.edits(["4600-5600:120-140=orig"], [], self.base, self.rows)
        self.assertEqual(sorted(got), [(r, c) for r in (4600, 5000, 5600)
                                       for c in (120, 130, 140)])
        self.assertEqual(got[(5600, 130)], self.rows[13][11])

    def test_a_value_is_set_as_given(self):
        self.assertEqual(sparkmap.edits(["5000:130=61"], [], self.base, self.rows),
                         {(5000, 130): 61})

    def test_what_is_not_the_maps_is_refused(self):
        for sets, steps, why in (
                (["5100:130=60"], [], "no row"),
                (["5000:135=60"], [], "no column"),
                (["5000:130"], [], "RPM:LOAD=VALUE"),
                (["5000:130=sixty"], [], "byte or `orig`"),
                (["5000:130=300"], [], "no byte"),
                ([], ["5000:130=1.5"], "whole number"),
                (["5600-4600:130=60"], [], "not a run"),
                (["5000:130=60"], ["5000:130=+1"], "given twice")):
            with self.assertRaisesRegex(ValueError, why):
                sparkmap.edits(sets, steps, self.base, self.rows)

    def test_only_what_the_change_made_is_called_odd(self):
        rows = [list(r) for r in self.base]
        self.assertEqual(sparkmap.odd(rows, {(5000, 130): rows[12][11]}), [])
        rows[12][11] = rows[12][10] + 1         # over the cell at load 120
        said = sparkmap.odd(rows, {(5000, 130): rows[12][11]})
        self.assertEqual(len(said), 1)
        self.assertIn("5,000 rpm rises with load at 130", said[0])
        rows = [list(r) for r in self.base]
        rows[12][11] = rows[11][11] - 1         # under the row at 4,600
        said = sparkmap.odd(rows, {(5000, 130): rows[12][11]})
        self.assertIn("under the row at 4,600 on load 130", " ".join(said))


class Making(OnTheImage):
    def test_wot3_less_two_steps_on_the_row_at_5000_rpm_is_wot4_to_the_byte(self):
        """The oracle: the recipe written out by hand in m59img.py."""
        entry, img, rows = sparkmap.make(
            self.orig, "try", WOT3, {(5000, 130): 60, (5000, 140): 58})
        self.assertEqual(img, m59img.shaped(self.orig, WOT4)[0])
        self.assertEqual(entry, {"from": WOT3, "spark": {
            "5000": {"130": [60, 60], "140": [58, 58]}}})
        self.assertEqual(rows[12][11:13], [60, 58])
        self.assertNotIn("try", m59img.RECIPES)     # made, not kept

    def test_a_cell_far_from_the_originals_needs_beyond(self):
        with self.assertRaisesRegex(ValueError, r"\+5 steps.*--beyond"):
            sparkmap.make(self.orig, "try", WOT3, {(5000, 130): 65})
        with self.assertRaisesRegex(ValueError, "-13 steps"):
            sparkmap.make(self.orig, "try", WOT3, {(5000, 130): 47})
        _, img, rows = sparkmap.make(self.orig, "try", WOT3,
                                     {(5000, 130): 65}, beyond=True)
        self.assertEqual(rows[12][11], 65)
        self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                         m59img.byte_sum(self.orig) & 0xFFFF)

    def test_a_cell_no_recipe_moved_before_is_taken_from_the_image(self):
        old = sparkmap.grid(self.orig)[5][4]        # 2,600 rpm, load 60
        entry, img, rows = sparkmap.make(self.orig, "try", WOT3,
                                         {(2600, 60): old - 1})
        self.assertEqual(entry["spark"], {"2600": {"60": [old, old - 1]}})
        self.assertEqual(rows[5][4], old - 1)
        # the image is its own recipe's, and no longer the base's
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe=WOT3))
        base = m59img.shaped(self.orig, WOT3)[0]
        lo, hi = m59img.BALANCE
        self.assertEqual([a for a in range(len(img)) if img[a] != base[a]
                          and not lo <= a < hi],
                         [m59img.spark_cell(2600, 60)])

    def test_what_cannot_be_a_recipe_is_refused(self):
        cell = {(5000, 130): 61}
        for name, base, changed, why in (
                ("Try", WOT3, cell, "lower-case"),
                ("try_2", WOT3, cell, "lower-case"),
                (WOT4, WOT3, cell, "a recipe already"),
                ("try", "no-such", cell, "no recipe"),
                ("try", WOT3, {}, "no cell given"),
                ("try", WOT3, {(5000, 130): 62}, "already")):
            with self.assertRaisesRegex(ValueError, why):
                sparkmap.make(self.orig, name, base, changed)
        self.assertNotIn("try", m59img.RECIPES)

    def test_a_stored_recipe_is_read_back_as_the_same_image(self):
        entry, img, _ = sparkmap.make(self.orig, "try", WOT3,
                                      {(5000, 130): 61, (5000, 140): 59},
                                      why="a step out")
        sparkmap.store("try", entry, self.store)
        self.assertEqual(m59img.shaped(self.orig, "try")[0], img)
        with open(self.store, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(json.loads(text), {"try": {
            "from": WOT3, "why": "a step out",
            "spark": {"5000": {"130": [60, 61], "140": [58, 59]}}}})
        # a row of the map on one line, for the eye and for a diff
        self.assertIn('      "5000": {"130": [60, 61], "140": [58, 59]}\n', text)
        fresh = {k: v for k, v in m59img.RECIPES.items() if k != "try"}
        self.assertEqual(m59img.load_spark_recipes(self.store, fresh), ["try"])
        self.assertEqual(fresh["try"], m59img.RECIPES["try"])
        with self.assertRaisesRegex(ValueError, "a recipe already"):
            sparkmap.store("try", entry, self.store)

    def test_a_recipe_stands_on_one_stored_before_it(self):
        first, _, _ = sparkmap.make(self.orig, "one", WOT3, {(5000, 130): 61})
        sparkmap.store("one", first, self.store)
        second, img, rows = sparkmap.make(self.orig, "two", "one",
                                          {(5000, 140): 59})
        sparkmap.store("two", second, self.store)
        self.assertEqual(rows[12][11:13], [61, 59])
        fresh = {k: v for k, v in m59img.RECIPES.items()
                 if k not in ("one", "two")}
        self.assertEqual(m59img.load_spark_recipes(self.store, fresh),
                         ["one", "two"])
        self.assertEqual(fresh["two"]["cells"][m59img.spark_cell(5000, 130)],
                         (60, 61))
        self.assertEqual(fresh["two"]["cells"][m59img.spark_cell(5000, 140)],
                         (58, 59))

    def test_a_cell_set_back_to_the_originals_leaves_the_recipe(self):
        entry, img, _ = sparkmap.make(self.orig, "try", WOT3,
                                      {(5000, 130): 60, (5000, 140): 58})
        sparkmap.store("try", entry, self.store)
        self.assertNotIn(m59img.spark_cell(5000, 130),
                         m59img.RECIPES["try"]["cells"])
        self.assertEqual(m59img.RECIPES["try"]["cells"],
                         m59img.RECIPES[WOT4]["cells"])


class TheIntakeAir(OnTheImage):
    """The spark's intake-air map (README, *The spark by the intake air*):
    read, moved by a recipe, never over the original's."""
    ROW = {(5000, 20): 26, (5000, 40): 23, (5000, 50): 22}

    def test_the_map_is_read_under_its_own_axes(self):
        rows = sparkmap.air_grid(self.orig)
        self.assertEqual((len(rows), len(rows[0])), (8, 8))
        self.assertEqual(rows[7], [30] * 8)
        self.assertEqual(rows[6], [30, 30, 30, 30, 29, 29, 28, 28])
        other = bytearray(self.orig)
        other[m59img.AIR_SPARK_MAP + 2] += 1
        with self.assertRaisesRegex(ValueError, "intake-air map"):
            sparkmap.air_grid(bytes(other))

    def test_what_it_takes_off_is_weighed_and_floored(self):
        rows = [list(r) for r in sparkmap.air_grid(self.orig)]
        rows[7] = [30, 30, 26, 23, 22, 21, 20, 19]
        at = lambda rpm, c: sparkmap.air_steps(rows, rpm, c)   # noqa: E731
        self.assertEqual([at(5000, c) for c in (5, 9.75, 12, 16, 20.25, 25, 35, 39.75, 50.25)],
                         [0, 0, -1, -3, -4, -5, -7, -7, -8])
        self.assertEqual(at(6500, 25), at(5000, 25))         # held past the last row
        self.assertEqual(at(5000, 120), -11)                 # and the last column
        # between the rows at 4,000 and 5,000 rpm: both weighed, then floored
        self.assertEqual(at(4500, 20.25), -2)
        self.assertEqual(at(4000, 20.25), 0)
        self.assertEqual(sparkmap.air_steps(sparkmap.air_grid(self.orig), 5600, 45), 0)

    def test_a_recipe_moves_its_cells_and_nothing_else(self):
        entry, img, rows = sparkmap.make(self.orig, "air", WOT4, {}, "warm air",
                                         air=self.ROW)
        self.assertEqual(entry, {"from": WOT4, "why": "warm air", "air": {
            "5000": {"20": [30, 26], "40": [30, 23], "50": [30, 22]}}})
        self.assertEqual(rows, sparkmap.grid(m59img.shaped(self.orig, WOT4)[0]))
        self.assertEqual(sparkmap.air_grid(img)[7], [30, 30, 26, 23, 22, 30, 30, 30])
        base = m59img.shaped(self.orig, WOT4)[0]
        lo, hi = m59img.BALANCE
        self.assertEqual({a for a in range(len(img)) if img[a] != base[a]
                          and not lo <= a < hi},
                         {m59img.air_cell(5000, c) for c in (20, 40, 50)})
        sparkmap.store("air", entry, self.store)
        self.assertEqual(m59img.shaped(self.orig, "air")[0], img)
        self.assertEqual(sparkmap.air_cells_of("air"),
                         {(5000, 20): (30, 26), (5000, 40): (30, 23), (5000, 50): (30, 22)})
        self.assertEqual(sparkmap.cells_of("air"), sparkmap.cells_of(WOT4))
        with open(self.store, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn('      "5000": {"20": [30, 26], "40": [30, 23], "50": [30, 22]}\n', text)
        self.assertNotIn('"spark"', text)
        # with cells of the main map beside them, and one on top of it
        both, img2, _ = sparkmap.make(self.orig, "both", "air", {(5000, 130): 59},
                                      air={(5000, 60): 21, (5000, 20): 30})
        self.assertEqual(sorted(both), ["air", "from", "spark"])
        self.assertEqual(sparkmap.air_grid(img2)[7], [30, 30, 30, 23, 22, 21, 30, 30])

    def test_what_it_refuses(self):
        for air, why, kw in (
                ({(5000, 20): 31}, "only takes spark off", {}),
                ({(5000, 20): 17}, "needs --beyond", {}),
                ({(5000, 20): 30}, "already", {}),
                ({}, "no cell given", {})):
            with self.assertRaisesRegex(ValueError, why):
                sparkmap.make(self.orig, "air", WOT4, {}, air=air, **kw)
        sparkmap.make(self.orig, "air", WOT4, {}, air={(5000, 20): 17}, beyond=True)
        rows = sparkmap.air_grid(self.orig)
        self.assertEqual(sparkmap.air_edits(["5000:20-50=24", "4000:90=orig"], rows),
                         {(5000, 20): 24, (5000, 40): 24, (5000, 50): 24,
                          (4000, 90): rows[6][7]})
        for spec, why in (("5000:25=24", "no column"), ("5100:20=24", "no row"),
                          ("5000:20=-1", "a byte or"), ("5000=24", "RPM:C=VALUE")):
            with self.assertRaisesRegex(ValueError, why):
                sparkmap.air_edits([spec], rows)
        with self.assertRaisesRegex(ValueError, "given twice"):
            sparkmap.air_edits(["5000:20=24", "5000:20=25"], rows)
        for entry, why in (
                ({"from": WOT4, "air": {"5000": {"25": [30, 26]}}}, "no column at 25"),
                ({"from": WOT4, "air": {"4500": {"20": [30, 26]}}}, "no row at 4500"),
                ({"from": WOT4, "air": {"5000": {"20": [30, True]}}}, "not \\[the")):
            with self.assertRaisesRegex(ValueError, why):
                m59img.spark_recipe(entry, m59img.RECIPES)

    def test_the_command_line(self):
        code, out, _ = self.run_cli("air", self.path)
        self.assertEqual(code, 0)
        self.assertIn("0x0BAAA", out)
        self.assertIn("   5000      30     30     30     30     30     30     30     30", out)
        code, out, _ = self.run_cli(
            "recipe", "air", self.path, "--from", WOT4, "--air", "5000:20=26",
            "5000:40=23", "--why", "warm air", "--write")
        self.assertEqual(code, 0, out)
        self.assertIn("with 0 cells of the spark map moved", out)
        self.assertIn("and 2 cells of the intake-air map", out)
        self.assertIn("5000 rpm, intake air 20 degC:  30 ->  26  (-4 steps, -3.00 deg)", out)
        self.assertIn("stored in spark_recipes.json", out)
        code, out, _ = self.run_cli("air", self.path, "--recipe", "air")
        self.assertEqual(code, 0)
        self.assertIn("    26*    23*", out)
        self.assertIn("     5000  B        0   -1   -3   -4", out)


class TheWarmIdle(unittest.TestCase):
    """`sparkmap.py warm`: the released pedal's spark by the intake air
    (README, *The released pedal's spark by the intake air*)."""

    def test_the_curve_is_shown_by_whole_temperatures(self):
        orig, new = bytearray(m59img.SIZE), bytearray(m59img.SIZE)
        orig[m59img.WARM_SPARK:m59img.WARM_SPARK + 8] = bytes.fromhex("9a 03 1b 1b 55 1e 1a 16")
        new[m59img.WARM_SPARK:m59img.WARM_SPARK + 8] = bytes.fromhex("9a 03 1b 1b 55 1e 1e 1a")
        out = io.StringIO()
        sparkmap.report_warm([("the original", orig), ("warm", new)], out)
        lines = out.getvalue().splitlines()
        self.assertIn("points at 39.75 / 60 / 80.25 degC", lines[0])
        self.assertEqual(lines[2].split()[-11:],
                         ["0", "0", "0", "-1.5", "-2.2", "-2.2", "-3.0", "-4.5", "-4.5", "-6.0", "-6.0"])
        self.assertEqual(lines[3].split()[-11:],
                         ["0", "0", "0", "0", "0", "0", "0", "-1.5", "-1.5", "-3.0", "-3.0"])
        self.assertIn("(30 30 26)", lines[3])


class TheBest(unittest.TestCase):
    """The ECU's own best spark and what a step after it costs."""
    COST = ([0, 4, 8, 12, 16], [255, 254, 251, 246, 240])

    def test_the_steps_after_it_are_the_codes_difference(self):
        rows = [[58] * 16 for _ in range(16)]
        best = [[61] * 9 for _ in range(12)]
        air = [[30] * 8 for _ in range(8)]
        self.assertEqual(sparkmap.after_best(rows, air, best, 5000, 141, 5), 7)
        air[7] = [30, 30, 26, 23, 22, 21, 20, 19]          # 5,000 rpm, 5 steps off at 25 degC
        self.assertEqual(sparkmap.after_best(rows, air, best, 5000, 141, 5), 7)
        self.assertEqual(sparkmap.after_best(rows, air, best, 5000, 141, 25), 12)
        rows = [[68] * 16 for _ in range(16)]
        self.assertEqual(sparkmap.after_best(rows, air, best, 5000, 141, 5), -3)

    def test_a_step_brings_less_the_nearer_it_stands_and_nothing_before_it(self):
        self.assertAlmostEqual(sparkmap.brings(self.COST, 12, 4), 100 * (251 / 246 - 1))
        self.assertAlmostEqual(sparkmap.brings(self.COST, 4, 4), 100 * (255 / 254 - 1))
        self.assertEqual(sparkmap.brings(self.COST, 2, 9), sparkmap.brings(self.COST, 2, 2))
        self.assertEqual(sparkmap.brings(self.COST, -3, 4), 0.0)

    def test_the_table_by_the_load(self):
        """The steps after the best at each load, in the coldest air."""
        out = io.StringIO()
        flat = ([[58] * 16 for _ in range(16)], [[30] * 8 for _ in range(8)],
                [[61] * 4 + [68] * 5 for _ in range(12)])
        with mock.patch.multiple(sparkmap, grid=lambda i: flat[0], air_grid=lambda i: flat[1],
                                 best_grid=lambda i: flat[2]):
            sparkmap.report_best_load(b"", out)
        lines = out.getvalue().splitlines()
        self.assertEqual([int(x) for x in lines[1].split()[2:]], list(sparkmap.BEST_AT_LOAD))
        self.assertEqual(len(lines), 2 + len(sparkmap.BEST_AT_RPM))
        self.assertEqual(lines[3].split()[0], "4000")
        for x, a6 in zip(lines[3].split()[1:], sparkmap.BEST_AT_LOAD):
            self.assertEqual(int(x), sparkmap.after_best(*flat, 4000, a6, 5))

    def test_the_curve_is_read_and_other_axes_are_refused(self):
        img = bytearray(synthetic())
        with self.assertRaisesRegex(ValueError, "best spark"):
            sparkmap.best_grid(img)
        with self.assertRaisesRegex(ValueError, "no curve"):
            sparkmap.best_cost(img)
        img[sparkmap.BEST_COST:sparkmap.BEST_COST + 24] = bytes(
            [240, 11] + 8 * [4] + [8, 16, 200] + [255, 254, 251, 246, 240, 231, 220, 207, 190, 153, 79])
        self.assertEqual(sparkmap.best_cost(img), (
            [0, 4, 8, 12, 16, 20, 24, 28, 32, 40, 56],
            [255, 254, 251, 246, 240, 231, 220, 207, 190, 153, 79]))


class TheReleasedPedal(OnTheImage):
    """The spark with the closed-throttle flag set (README, *The closed
    throttle's flag, and the spark it switches*): the table read, its
    rows above the idle's moved by a recipe, never far over the main
    map's spark."""
    CELLS = {(4000, 30): 61, (4000, 36): 61}

    def test_the_table_is_read_under_its_own_axes(self):
        rows = sparkmap.closed_grid(self.orig)
        self.assertEqual((len(rows), len(rows[0])), (7, 4))
        self.assertEqual(rows[4:], [[43, 45, 46, 47], [46, 51, 53, 54],
                                    [46, 53, 57, 58]])
        other = bytearray(self.orig)
        other[m59img.IDLE_TABLE + 2] += 1
        with self.assertRaisesRegex(ValueError, "released-pedal table"):
            sparkmap.closed_grid(bytes(other))

    def test_a_cell_reads_over_the_fitted_scale_as_the_frame_has_it(self):
        self.assertEqual(sparkmap.closed_angle(51), 15.5)

    def test_the_step_is_the_main_maps_spark_less_the_tables(self):
        rows, cv = sparkmap.grid(self.orig), sparkmap.curve(self.orig)
        crows = sparkmap.closed_grid(self.orig)
        self.assertEqual(sparkmap.closed_step(rows, crows, cv, 4000, 30),
                         sparkmap.angle(rows, cv, 4000, 30) - 17.0)
        # between two rows and two columns both are weighed, then floored
        self.assertEqual(sparkmap.closed_step(rows, crows, cv, 3500, 33),
                         sparkmap.angle(rows, cv, 3500, 33)
                         - sparkmap.closed_angle(53))
        # held past the last row and the first column
        self.assertEqual(sparkmap.closed_step(rows, crows, cv, 5000, 10),
                         sparkmap.angle(rows, cv, 5000, 10)
                         - sparkmap.closed_angle(46))

    def test_a_recipe_moves_its_cells_and_nothing_else(self):
        entry, img, rows = sparkmap.make(self.orig, "shut", WOT4, {}, "the flag",
                                         closed=self.CELLS)
        self.assertEqual(entry, {"from": WOT4, "why": "the flag", "closed": {
            "4000": {"30": [53, 61], "36": [57, 61]}}})
        base = m59img.shaped(self.orig, WOT4)[0]
        self.assertEqual(rows, sparkmap.grid(base))
        self.assertEqual(sparkmap.closed_grid(img)[6], [46, 61, 61, 58])
        self.assertEqual(sparkmap.closed_grid(img)[:6], sparkmap.closed_grid(base)[:6])
        lo, hi = m59img.BALANCE
        self.assertEqual({a for a in range(len(img)) if img[a] != base[a]
                          and not lo <= a < hi},
                         {m59img.closed_cell(4000, 30), m59img.closed_cell(4000, 36)})
        self.assertEqual(m59img.closed_cell(4000, 30), 0x0B878)
        sparkmap.store("shut", entry, self.store)
        self.assertEqual(m59img.shaped(self.orig, "shut")[0], img)
        self.assertEqual(sparkmap.closed_cells_of("shut"),
                         {(4000, 30): (53, 61), (4000, 36): (57, 61)})
        self.assertEqual(sparkmap.cells_of("shut"), sparkmap.cells_of(WOT4))
        with open(self.store, encoding="utf-8") as fh:
            self.assertIn('      "4000": {"30": [53, 61], "36": [57, 61]}\n', fh.read())

    def test_what_it_refuses(self):
        for closed, why in (
                ({(4000, 36): 63}, "over the main"),         # 24.5 for 22.5
                ({(4000, 30): 40}, "needs --beyond"),        # 13 under
                ({(4000, 30): 53}, "already"),
                ({}, "no cell given")):
            with self.assertRaisesRegex(ValueError, why):
                sparkmap.make(self.orig, "shut", WOT4, {}, closed=closed)
        sparkmap.make(self.orig, "shut", WOT4, {}, closed={(4000, 36): 63},
                      beyond=True)
        rows = sparkmap.closed_grid(self.orig)
        self.assertEqual(sparkmap.closed_edits(["3000-4000:30,36=60", "1800:44=orig"], rows),
                         {(3000, 30): 60, (3000, 36): 60, (4000, 30): 60,
                          (4000, 36): 60, (1800, 44): 47})
        for spec, why in (("1280:30=50", "no row"),          # the idle's rows
                          ("4000:40=50", "no column"),
                          ("4000:30=300", "a byte or"), ("4000=50", "RPM:LOAD=VALUE")):
            with self.assertRaisesRegex(ValueError, why):
                sparkmap.closed_edits([spec], rows)
        with self.assertRaisesRegex(ValueError, "given twice"):
            sparkmap.closed_edits(["4000:30=60", "4000:30=61"], rows)
        for entry, why in (
                ({"from": WOT4, "closed": {"1280": {"30": [39, 45]}}}, "the idle's"),
                ({"from": WOT4, "closed": {"4000": {"40": [57, 61]}}}, "no column"),
                ({"from": WOT4, "closed": {"4000": {"30": [52, 61]}}}, "53")):
            with self.assertRaisesRegex(ValueError, why):
                r = m59img.spark_recipe(entry, m59img.RECIPES)
                with mock.patch.dict(m59img.RECIPES, {"bad": r}):
                    m59img.shaped(self.orig, "bad")

    def test_a_recipe_moves_the_tables_inner_columns(self):
        # the column at load 30 moved to 26: two steps of the axis, the
        # cells named by the new columns, their addresses as they were
        self.assertEqual(sparkmap.closed_load(self.orig), (22, 30, 36, 44))
        entry, img, _ = sparkmap.make(
            self.orig, "shut", WOT4, {}, "the flag", closed={(4000, 26): 61},
            closed_axis=(22, 26, 36, 44))
        self.assertEqual(entry, {"from": WOT4, "why": "the flag",
                                 "closed_load": [22, 26, 36, 44],
                                 "closed": {"4000": {"26": [53, 61]}}})
        self.assertEqual(sparkmap.closed_load(img), (22, 26, 36, 44))
        self.assertEqual(sparkmap.closed_grid(img)[6], [46, 61, 57, 58])
        base = m59img.shaped(self.orig, WOT4)[0]
        lo, hi = m59img.BALANCE
        at = m59img.CLOSED_SPARK_LOAD_AT
        self.assertEqual({a: (base[a], img[a]) for a in range(len(img))
                          if img[a] != base[a] and not lo <= a < hi},
                         {at: (8, 4), at + 1: (6, 10), 0x0B878: (53, 61)})
        sparkmap.store("shut", entry, self.store)
        self.assertEqual(m59img.shaped(self.orig, "shut")[0], img)
        self.assertEqual(sparkmap.closed_cells_of("shut"), {(4000, 26): (53, 61)})
        with open(self.store, encoding="utf-8") as fh:
            self.assertIn('    "closed_load": [22, 26, 36, 44],\n', fh.read())
        # the step is read on the image's own axis: half-way from 22 to 26
        rows, cv = sparkmap.grid(img), sparkmap.curve(self.orig)
        self.assertEqual(
            sparkmap.closed_step(rows, sparkmap.closed_grid(img), cv, 4000, 24,
                                 (22, 26, 36, 44)),
            sparkmap.angle(rows, cv, 4000, 24) - sparkmap.closed_angle(53))
        # a recipe on it keeps the axis and names its cells by it
        again, img2, _ = sparkmap.make(self.orig, "more", "shut", {},
                                       closed={(3000, 26): 52})
        self.assertNotIn("closed_load", again)
        self.assertEqual(sparkmap.closed_load(img2), (22, 26, 36, 44))
        self.assertEqual(sparkmap.closed_grid(img2)[5][1], 52)
        with self.assertRaisesRegex(ValueError, "no column"):
            sparkmap.make(self.orig, "more", "shut", {}, closed={(3000, 30): 55})
        # the axis alone is a change; a moved column is held to the main map
        entry, img3, _ = sparkmap.make(self.orig, "axis", WOT4, {},
                                       closed_axis=(22, 24, 30, 44))
        self.assertEqual(entry, {"from": WOT4, "closed_load": [22, 24, 30, 44]})
        self.assertEqual(sparkmap.closed_grid(img3), sparkmap.closed_grid(base))
        with self.assertRaisesRegex(ValueError, "already"):
            sparkmap.make(self.orig, "same", "shut", {},
                          closed_axis=(22, 26, 36, 44))
        high, _, _ = sparkmap.make(self.orig, "high", WOT4, {},
                                   closed={(4000, 36): 63}, beyond=True)
        sparkmap.store("high", high, self.store)
        with self.assertRaisesRegex(ValueError, "load 30 .* over the main"):
            sparkmap.make(self.orig, "low", "high", {},
                          closed_axis=(22, 26, 30, 44))
        for axis in ([22, 26, 36], [22, 36, 26, 44], [20, 26, 36, 44],
                     [22, 26, 36, 48], [22, 26, 26, 44], [22, 26.0, 36, 44]):
            with self.assertRaisesRegex(ValueError, "four rising loads"):
                m59img.closed_load_cells(axis)
            with self.assertRaisesRegex(ValueError, "four rising loads"):
                m59img.spark_recipe({"from": WOT4, "closed_load": axis},
                                    m59img.RECIPES)
        self.assertEqual(m59img.closed_load_cells([22, 30, 36, 44]), {})

    def test_an_image_with_a_release_takes_its_own(self):
        # a recipe that carries a release, as a ...-tel6 image does: the
        # spark recipe on it is another image, and 0x6B2 says which
        with mock.patch.dict(m59img.RECIPES, {
                "kept": dict(m59img.RECIPES[WOT4], fuelsave=6),
                "other": dict(m59img.RECIPES[WOT4], fuelsave=7)}):
            entry = {"from": "kept", "closed": {"4000": {"30": [53, 61]}}}
            for release, why in ((None, "names this image's own"),
                                 (True, "names this image's own"),
                                 (0, "names this image's own"),
                                 (6, "release 6 is another recipe's"),
                                 (7, "release 7 is another recipe's")):
                with self.assertRaisesRegex(ValueError, why):
                    m59img.spark_recipe(dict(entry, release=release), m59img.RECIPES)
            rec = m59img.spark_recipe(dict(entry, release=200), m59img.RECIPES)
            self.assertEqual(rec["fuelsave"], 200)
            self.assertEqual(m59img.RECIPES["kept"]["fuelsave"], 6)
            with self.assertRaisesRegex(ValueError, "--release N"):
                sparkmap.make(self.orig, "shut", "kept", {}, closed=self.CELLS)
        with self.assertRaisesRegex(ValueError, "`release` is for a `from`"):
            m59img.spark_recipe({"from": WOT4, "release": 8,
                                 "closed": {"4000": {"30": [53, 61]}}},
                                m59img.RECIPES)
        self.assertIn('    "release": 8\n', sparkmap.dumps(
            {"shut": {"from": "kept", "why": "w", "release": 8,
                      "closed": {"4000": {"30": [53, 61]}}}}))

    def test_the_command_line(self):
        code, out, _ = self.run_cli("closed", self.path)
        self.assertEqual(code, 0)
        self.assertIn("0x0B850", out)
        self.assertIn("   1280      39     39     39     39   the idle's", out)
        self.assertIn("   4000      46     53     57     58\n", out)
        code, out, _ = self.run_cli(
            "recipe", "shut", self.path, "--from", WOT4, "--closed",
            "4000:30,36=61", "--why", "the flag", "--write")
        self.assertEqual(code, 0, out)
        self.assertIn("and 2 cells of the released-pedal table", out)
        self.assertIn("4000 rpm, load  30:  53 ->  61  (+8 steps, +6.00 deg)", out)
        self.assertIn("stored in spark_recipes.json", out)
        code, out, _ = self.run_cli("closed", self.path, "--recipe", "shut")
        self.assertEqual(code, 0)
        self.assertIn("    61*    61*", out)
        self.assertIn("     4000   30     6.25    0.25   <", out)
        self.assertRegex(out, r"B: the least step from 1,800 rpm and load 30 on ")
        code, out, _ = self.run_cli(
            "recipe", "moved", self.path, "--from", WOT4, "--closed-load",
            "22,26,36,44", "--closed", "4000:26=61", "--why", "the flag", "--write")
        self.assertEqual(code, 0, out)
        self.assertIn("and the released-pedal table's load axis 22, 26, 36, 44 "
                      "for its 22, 30, 36, 44", out)
        self.assertIn("4000 rpm, load  26:  53 ->  61  (+8 steps, +6.00 deg)", out)
        code, out, _ = self.run_cli("closed", self.path, "--recipe", "moved")
        self.assertEqual(code, 0)
        self.assertIn("     22     26     36     44  load A6   (the original's "
                      "columns: 22, 30, 36, 44)", out)
        self.assertIn("   4000      46    61*     57     58\n", out)
        code, _, err = self.run_cli("recipe", "bad", self.path, "--from", WOT4,
                                    "--closed-load", "22,26,36")
        self.assertNotEqual(code, 0)

    def test_a_built_image_given_alone_is_read_on_its_own_axis(self):
        """To 24/12/2026 the step of a file given without --recipe was reckoned
        on the original's columns whatever the file held."""
        entry, img, _ = sparkmap.make(self.orig, "moved", WOT4, {}, "the flag",
                                      closed={(4000, 26): 61},
                                      closed_axis=(22, 26, 36, 44))
        sparkmap.store("moved", entry, self.store)
        built = os.path.join(self.dir.name, "built.bin")
        with open(built, "wb") as fh:
            fh.write(img)

        def steps(out, column):
            """{(rpm, load): the step} of one of the images shown"""
            rows = (line.split() for line in out.split("  rpm   A6 ")[1].splitlines()[1:])
            return {(int(r[0]), int(r[1])): float(r[column]) for r in rows
                    if len(r) > 2 and r[0].isdigit()}
        code, out, _ = self.run_cli("closed", built)
        self.assertEqual(code, 0)
        self.assertIn("built.bin, not the original", out)
        alone = steps(out, 2)
        code, out, _ = self.run_cli("closed", self.path, "--recipe", "moved")
        self.assertEqual(code, 0)
        self.assertGreater(len(alone), 40)
        self.assertEqual(alone, steps(out, 3))
        self.assertEqual(alone[4000, 26], sparkmap.closed_step(
            sparkmap.grid(img), sparkmap.closed_grid(img), sparkmap.curve(img), 4000, 26,
            (22, 26, 36, 44)))


class TheFuelCut(OnTheImage):
    """A recipe's `cut_load`: the overrun's fuel cut armed only with the
    closed-throttle flag set and the load at that figure or under."""

    def test_the_ten_bytes_read_as_the_three_instructions_and_two_nops(self):
        import m96dis
        img = bytearray(self.orig)
        a = m59img.CUT_AT
        self.assertEqual([i.text for i in m96dis.disasm(img, a, a + 10)],
                         ["JBS 88,1,2157E", "CMPB A6,D384[00]", "JH 215BB"])
        img[a:a + 10] = m59img.cut_bytes(22)
        self.assertEqual([i.text for i in m96dis.disasm(img, a, a + 10)],
                         ["JBC 88,1,215BB", "CMPB A6,#16", "JH 215BB",
                          "NOP", "NOP"])
        self.assertEqual(m59img.cut_load_of(img), 22)
        self.assertIsNone(m59img.cut_load_of(self.orig))
        img[a + 9] = 0x00
        with self.assertRaisesRegex(ValueError, "neither the factory's"):
            m59img.cut_load_of(img)
        for load in (17, 27, True, 22.0, "22"):
            with self.assertRaisesRegex(ValueError, "18 to 26"):
                m59img.cut_bytes(load)

    def test_a_recipe_turns_the_ten_bytes_and_nothing_else(self):
        entry, img, _ = sparkmap.make(self.orig, "cut", WOT4, {}, cut_load=22)
        self.assertEqual(entry, {"from": WOT4, "cut_load": 22})
        base, _ = m59img.shaped(self.orig, WOT4)
        lo, hi = m59img.BALANCE
        apart = [a for a in range(m59img.SIZE)
                 if img[a] != base[a] and not lo <= a < hi]
        a = m59img.CUT_AT
        self.assertEqual(apart, [a, a + 2, a + 3, a + 4, a + 5, a + 6,
                                 a + 7, a + 8, a + 9])
        self.assertEqual(bytes(img[a:a + 10]), m59img.cut_bytes(22))
        # the recipe's own cells and code stay its `from`'s
        rec = m59img.spark_recipe(entry, m59img.RECIPES)
        self.assertEqual(rec["cells"], m59img.RECIPES[WOT4].get("cells", {}))
        self.assertEqual({k: v for k, v in rec["code"].items()
                          if not a <= k < a + 10},
                         m59img.RECIPES[WOT4].get("code", {}))
        self.assertNotIn(a, m59img.RECIPES[WOT4].get("code", {}))

    def test_the_desk_run_holds_the_two_routines_together(self):
        _, img, _ = sparkmap.make(self.orig, "cut", WOT4, {}, cut_load=22)
        passes, apart = sparkmap.cut_check(self.orig, img, 22)
        self.assertEqual(passes, 2 * 256 * 4 * 2 * 2 * 3 * 2 * 2)
        # the stand-in arms on the flag and the load alone: the passes
        # apart are the flag set over 22 and the flag clear at the limit
        # or under, the cut off, the engine fast, the other rule off
        limit = sparkmap.CUT_CELLS[0xD384]
        self.assertEqual(apart, ((255 - 22) + (limit + 1)) * 2 * 2 * 3 * 2)
        self.assertEqual(sparkmap.cut_runs(self.orig, [[(1, 30, 60)] * 3,
                                                       [(0, 30, 60)] * 3]),
                         [None, None])      # the stand-in sets no cut

    def test_the_desk_run_refuses_a_routine_that_arms_elsewhere(self):
        _, img, _ = sparkmap.make(self.orig, "cut", WOT4, {}, cut_load=22)
        with self.assertRaisesRegex(ValueError, "nothing turned"):
            sparkmap.cut_check(self.orig, self.orig, 22)
        # armed, and apart from the original's, where the load given says
        # nothing is: the two NOPs made a step of the wait, on the way
        # the flag set takes at every load
        other = bytearray(img)
        other[m59img.CUT_AT + 7] = 0x00                     # JH to the next
        other[m59img.CUT_AT + 8:m59img.CUT_AT + 10] = bytes.fromhex("17D0")
        with self.assertRaisesRegex(ValueError, "armed where `cut_load`"):
            sparkmap.cut_check(self.orig, other, -1)
        # a routine apart where the factory's arms nothing
        other = bytearray(img)
        other[0x215BB:0x215BE] = bytes.fromhex("910889")    # ORB 89,#08
        with self.assertRaisesRegex(ValueError, "where it may not"):
            sparkmap.cut_check(self.orig, other, 22)

    def test_what_it_refuses(self):
        with self.assertRaisesRegex(ValueError, "18 to 26"):
            sparkmap.make(self.orig, "cut", WOT4, {}, cut_load=40)
        with self.assertRaisesRegex(ValueError, "no cell given"):
            sparkmap.make(self.orig, "cut", WOT4, {})
        entry, _, _ = sparkmap.make(self.orig, "cut", WOT4, {}, cut_load=22)
        sparkmap.store("cut", entry)
        with self.assertRaisesRegex(ValueError, "turned already"):
            sparkmap.make(self.orig, "again", "cut", {}, cut_load=20)
        with self.assertRaisesRegex(ValueError, "turned already"):
            m59img.spark_recipe({"from": "cut", "cut_load": 20}, m59img.RECIPES)

    def test_the_command_line_and_the_file(self):
        code, out, err = self.run_cli("cut", self.path)
        self.assertEqual((code, err), (0, ""))
        self.assertIn("the factory's", out)
        self.assertIn("JBS 88,1,2157E", out)
        self.assertNotIn("at the desk", out)
        code, out, err = self.run_cli("recipe", "cut", self.path, "--from", WOT4,
                                      "--cut-load", "22", "--why", "w", "--write")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("only with the flag set and the load A6 at 22 or under", out)
        self.assertIn("CMPB A6,#16", out)
        self.assertIn("at the desk: 98,304 passes", out)
        with open(self.store, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn('    "cut_load": 22\n', text)
        self.assertEqual(json.loads(text)["cut"], {"from": WOT4, "why": "w",
                                                   "cut_load": 22})
        code, out, err = self.run_cli("cut", self.path, "--recipe", "cut")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("at the desk", out)


class TheLoadsCap(OnTheImage):
    """A recipe's `cap`: cells of the map the cap on the load comes from,
    always in both of its twins."""

    TOP = {(6240, p): v for p, v in zip(m59img.CAP_PLATE, range(135, 143))}

    def test_the_map_is_read_and_its_twins_held_together(self):
        rows = sparkmap.cap_grid(self.orig)
        self.assertEqual(rows[7], list(range(100, 108)))
        img = bytearray(self.orig)
        img[0x8D8E] += 1
        with self.assertRaisesRegex(ValueError, "not alike"):
            sparkmap.cap_grid(img)
        img = bytearray(self.orig)
        img[0x8D26 + 3] += 1                    # an axis step further on
        img[0x8D26 + 4] -= 1
        with self.assertRaisesRegex(ValueError, "other axes"):
            sparkmap.cap_grid(img)

    def test_a_recipe_moves_both_twins_and_nothing_else(self):
        entry, img, _ = sparkmap.make(self.orig, "cap", WOT4, {}, cap=self.TOP)
        self.assertEqual(entry["cap"]["6240"]["40"], [100, 135])
        base, _ = m59img.shaped(self.orig, WOT4)
        lo, hi = m59img.BALANCE
        self.assertEqual([a for a in range(m59img.SIZE)
                          if img[a] != base[a] and not lo <= a < hi],
                         [*range(0x8D72, 0x8D7A), *range(0x8DC6, 0x8DCE)])
        self.assertEqual(sparkmap.cap_grid(img)[7], list(range(135, 143)))

    def test_the_specs_take_a_byte_the_original_or_another_row(self):
        rows = sparkmap.cap_grid(self.orig)
        self.assertEqual(sparkmap.cap_edits(["6240:50-60=row5040", "6240:40=130",
                                             "5040:40=orig"], rows),
                         {(6240, 50): 137, (6240, 55): 138, (6240, 60): 139,
                          (6240, 40): 130, (5040, 40): 120})
        for spec in ("6240:40", "6240:41=130", "6000:40=130", "6240:40=row6000"):
            with self.assertRaises(ValueError):
                sparkmap.cap_edits([spec], rows)
        with self.assertRaisesRegex(ValueError, "given twice"):
            sparkmap.cap_edits(["6240:40=130", "6240:40-50=131"], rows)

    def test_the_desk_run_holds_the_cap_over_the_originals(self):
        _, img, _ = sparkmap.make(self.orig, "cap", WOT4, {}, cap=self.TOP)
        passes, apart, most = sparkmap.cap_check(self.orig, img)
        self.assertEqual(passes, 73 * 14 * 3)
        # the stand-in weighs nothing between two rows: apart at 6,240 rpm
        # and over it alone, at every plate
        self.assertEqual(apart, len(range(6240, 6601, 80)) * 14 * 3)
        self.assertEqual(most, 35)
        with self.assertRaisesRegex(ValueError, "nothing moved"):
            sparkmap.cap_check(self.orig, self.orig)
        low = bytearray(img)
        for data in m59img.CAP_MAPS.values():
            low[data] -= 1
        with self.assertRaisesRegex(ValueError, "lower than"):
            sparkmap.cap_check(self.orig, low)
        # a routine that reads another cell of the map than the one moved
        off = bytearray(img)
        off[off.index(bytes([0x99, 156, 0xA4]), 0x1E3C3) + 1] = 100
        with self.assertRaisesRegex(ValueError, "outside the rows"):
            sparkmap.cap_check(self.orig, off)

    def test_what_it_refuses(self):
        for value in (99, 136):
            with self.assertRaisesRegex(ValueError, "is outside 100"):
                sparkmap.make(self.orig, "cap", WOT4, {}, beyond=True,
                              cap={(6240, 40): value})
        with self.assertRaisesRegex(ValueError, "already"):
            sparkmap.make(self.orig, "cap", WOT4, {}, cap={(6240, 40): 100})

    def test_the_command_line_and_the_file(self):
        code, out, err = self.run_cli("cap", self.path)
        self.assertEqual((code, err), (0, ""))
        self.assertNotIn("at the desk", out)
        code, out, err = self.run_cli("recipe", "cap", self.path, "--from", WOT4,
                                      "--cap", "6240:40-80=row4000",
                                      "--why", "w", "--write")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("135*", out)
        self.assertIn("at the desk: 3,066 passes", out)
        with open(self.store, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn('      "6240": {"40": [100, 135],', text)
        # read back by m59img.py, on an image that has the cap already
        rec = m59img.spark_recipe(json.loads(text)["cap"], m59img.RECIPES)
        self.assertEqual(rec["cells"][0x8D72], (100, 135))
        self.assertEqual(rec["cells"][0x8DC6], (100, 135))
        code, out, err = self.run_cli("cap", self.path, "--recipe", "cap")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("at the desk", out)
        # the image it makes, given alone: not called the original
        rows = [line for line in out.splitlines() if "this one, " in line]
        built = os.path.join(self.dir.name, "built.bin")
        with open(built, "wb") as fh:
            fh.write(m59img.shaped(self.orig, "cap")[0])
        code, out, err = self.run_cli("cap", built)
        self.assertEqual((code, err), (0, ""))
        self.assertNotIn("the original,", out)
        self.assertEqual([line for line in out.splitlines() if "this one, " in line], rows)


class TheFile(OnTheImage):
    """spark_recipes.json as m59img.py reads it."""

    def load(self, data):
        with open(self.store, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
        return m59img.load_spark_recipes(self.store, dict(m59img.RECIPES))

    def test_no_file_is_no_recipe(self):
        self.assertEqual(m59img.load_spark_recipes(self.store, {}), [])

    def test_a_bad_entry_is_refused_by_its_name(self):
        good = {"from": WOT3, "spark": {"5000": {"130": [60, 61]}}}
        self.assertEqual(self.load({"try": good}), ["try"])
        for entry, why in (
                (dict(good, **{"from": "no-such"}), "is no recipe"),
                ({"from": WOT3, "spark": {"5100": {"130": [60, 61]}}}, "no row"),
                ({"from": WOT3, "spark": {"5000": {"135": [60, 61]}}}, "no column"),
                ({"from": WOT3, "spark": {"5000": {"130": [61]}}}, "not \\[the"),
                ({"from": WOT3, "spark": {"5000": {"130": [60, 256]}}}, "not \\[the"),
                ({"from": WOT3, "spark": {"5000": {"130": [59, 61]}}},
                 "the original's cell is 60")):
            with self.assertRaisesRegex(ValueError, "spark_recipes.json: 'try': .*" + why):
                self.load({"try": entry})
        with self.assertRaisesRegex(ValueError, "the name is taken"):
            self.load({WOT4: good})

    def test_the_repositorys_own_file_holds_recipes_that_name_real_ones(self):
        """Whatever is stored beside m59img.py was read at import; here its
        shape is held: a `from`, cells on the map's rows and columns."""
        path = os.path.join(os.path.dirname(os.path.abspath(m59img.__file__)),
                            "spark_recipes.json")
        if not os.path.exists(path):
            self.skipTest("no recipe stored yet")
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        for name, entry in data.items():
            self.assertRegex(name, sparkmap.NAME)
            self.assertIn(name, m59img.RECIPES)
            self.assertTrue(entry.get("spark") or entry.get("air")
                            or entry.get("closed") or entry.get("cut_load")
                            or entry.get("cap"))
            self.assertTrue(entry.get("why"), f"{name}: no `why`")


class CommandLine(OnTheImage):
    def test_show_prints_the_map_and_stars_a_recipes_cells(self):
        code, out, _ = self.run_cli("show", self.path, "--recipe", WOT3,
                                    "--against", WOT4)
        self.assertEqual(code, 0)
        self.assertIn("5000 rpm, load 130:  60 ->  62  (+2 steps, +1.50 deg)", out)
        row = next(l for l in out.splitlines() if l.startswith("   5000 "))
        self.assertEqual(row.split()[12:14], ["62*", "60*"])
        self.assertIn(f"the cells apart from {WOT4}", out)
        self.assertEqual(out.count("(+2 steps, +1.50 deg)") >= 4, True)

    def test_show_in_degrees_is_the_codes_sum_on_the_rows(self):
        code, out, _ = self.run_cli("show", self.path, "--deg")
        self.assertEqual(code, 0)
        row = next(l for l in out.splitlines() if l.startswith("   5000 "))
        # load 130 and 140: 60 + 32 - 60 and 58 + 32 - 60 steps
        self.assertEqual(row.split()[12:14], ["24.00", "22.50"])

    def test_diff_lists_another_images_cells(self):
        other = os.path.join(self.dir.name, "other.bin")
        with open(other, "wb") as fh:
            fh.write(m59img.shaped(self.orig, WOT3)[0])
        code, out, _ = self.run_cli("diff", self.path, other)
        self.assertEqual(code, 0)
        self.assertEqual(out.count(" steps, "), len(sparkmap.cells_of(WOT3)))
        code, _, err = self.run_cli("diff", other, self.path)
        self.assertEqual(code, 1)
        self.assertIn("not the original", err)

    def test_cells_needs_no_image(self):
        code, out, _ = self.run_cli("cells", WOT4)
        self.assertEqual(code, 0)
        self.assertIn("4600 rpm, load 130:  59 ->  61", out)
        self.assertNotIn("5000 rpm", out)

    def test_line_marks_the_points_a_recipe_moves(self):
        code, out, _ = self.run_cli("line", self.path, "--recipe", WOT3, WOT4,
                                    "--at", "5000:140", "3000:100")
        self.assertEqual(code, 0)
        at = {l.split()[0]: l.split() for l in out.splitlines()
              if l.strip()[:1].isdigit()}
        self.assertEqual(at["5000"][2:], ["22.50", "24.00", "22.50", "<"])
        self.assertEqual(len(at["3000"]), 5)            # the three agree

    def test_recipe_prints_and_keeps_nothing_without_write(self):
        code, out, _ = self.run_cli("recipe", "try", self.path, "--from", WOT3,
                                    "--step", "5000:130,140=-2")
        self.assertEqual(code, 0)
        want = hashlib.sha256(m59img.shaped(self.orig, WOT4)[0]).hexdigest()
        self.assertIn(f"sha256 {want}", out)
        self.assertIn("stands under the row at 4,600 on load 130, 140", out)
        self.assertIn("not stored", out)
        self.assertFalse(os.path.exists(self.store))
        self.assertNotIn("try", m59img.RECIPES)

    def test_recipe_with_write_stores_it_for_m59img(self):
        code, out, _ = self.run_cli(
            "recipe", "try", self.path, "--from", WOT3,
            "--step", "5000:130,140=-1", "--why", "a step out", "--write")
        self.assertEqual(code, 0)
        self.assertIn("stored in spark_recipes.json", out)
        self.assertEqual(sparkmap.grid(m59img.shaped(self.orig, "try")[0])[12][11:13],
                         [61, 59])
        code, _, err = self.run_cli("recipe", "try", self.path, "--from", WOT3,
                                    "--step", "5000:130=-2")
        self.assertEqual(code, 1)
        self.assertIn("a recipe already", err)

    def test_write_needs_its_why(self):
        code, _, err = self.run_cli("recipe", "try", self.path, "--from", WOT3,
                                    "--step", "5000:130=-1", "--write")
        self.assertEqual(code, 1)
        self.assertIn("--why", err)
        self.assertFalse(os.path.exists(self.store))

    def test_a_refusal_is_said_and_exits_1(self):
        for argv, why in (
                (["recipe", "try", self.path, "--from", WOT3,
                  "--set", "5000:130=70"], "--beyond"),
                (["recipe", "try", self.path, "--from", "no-such",
                  "--set", "5000:130=61"], "no recipe"),
                (["show", self.path, "--recipe", "no-such"], "no recipe"),
                (["cells", "no-such"], "no recipe"),
                (["line", self.path, "--at", "5000"], "RPM:A6"),
                (["show", os.path.join(self.dir.name, "none.bin")], "none.bin")):
            code, _, err = self.run_cli(*argv)
            self.assertEqual(code, 1, argv)
            self.assertIn("REFUSED", err)
            self.assertIn(why, err)
        self.assertFalse(os.path.exists(self.store))


if __name__ == "__main__":
    unittest.main()
