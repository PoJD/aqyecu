"""Tests for cylfuel.py on a synthetic image (no VW software in the
repository).

The image is test_m59img.py's: the fuel factor's map with its real axes
and two lowest rows, four made-up rows above them, the branch of code the
patch replaces and erased flash where the three further maps go. It holds
no lookup routine, so the loop runs here with `cylfuel.table_lookup`
standing in for it; `cylfuel.py code --image ORIG` runs the ECU's own,
against the original, at the desk.
"""

import hashlib
import io
import json
import math
import os
import re
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cylfuel  # noqa: E402
import m59img  # noqa: E402
import test_m59img  # noqa: E402
from m96asm import Cpu  # noqa: E402

BASE = "fuel34b-adv8-swing6-throttle-gate-wot4-tel4"
CYL = cylfuel.CYL
#: a release no recipe of the repository has: real ones count up from 1
FREE = 190


class TheInterpreter(unittest.TestCase):
    """The instructions the ECU's lookup routine needed of `m96asm.Cpu`."""

    def run_code(self, code, regs):
        m = bytearray(0x10000)
        m[0x2000:0x2000 + len(code)] = bytes(code)
        for a, v in regs.items():
            m[a] = v
        cpu = Cpu(m)
        cpu.run(0x2000, {0x2000 + len(code)})
        return cpu

    def word(self, cpu, a):
        return cpu.rw(a)

    def test_mulub_of_two_operands_is_a_word_at_the_destination(self):
        cpu = self.run_code([0x7C, 0x30, 0x32], {0x30: 200, 0x32: 131, 0x33: 9})
        self.assertEqual(self.word(cpu, 0x32), 200 * 131)

    def test_shlb_carries_the_last_bit_out(self):
        cpu = self.run_code([0x19, 0x04, 0x30], {0x30: 0x16})
        self.assertEqual((cpu.rb(0x30), cpu.c), (0x60, True))
        cpu = self.run_code([0x19, 0x04, 0x30], {0x30: 0x06})
        self.assertEqual((cpu.rb(0x30), cpu.c), (0x60, False))

    def test_mulu_and_divu_keep_a_long_at_the_destination(self):
        # MULU 32,30 ; DIVU 32,36: 0x1234 x 0x0300 / 0x0700
        cpu = self.run_code([0x6C, 0x30, 0x32, 0x8C, 0x36, 0x32],
                            {0x30: 0x00, 0x31: 0x03, 0x32: 0x34, 0x33: 0x12,
                             0x36: 0x00, 0x37: 0x07})
        n = 0x1234 * 0x0300
        self.assertEqual(self.word(cpu, 0x32), n // 0x0700)
        self.assertEqual(self.word(cpu, 0x34), n % 0x0700)

    def test_neg_inc_clr_and_decb(self):
        cpu = self.run_code([0x03, 0x30, 0x07, 0x32, 0x01, 0x34, 0x15, 0x36],
                            {0x30: 0x00, 0x31: 0x03, 0x32: 0xFF, 0x33: 0x00,
                             0x34: 7, 0x35: 7, 0x36: 1})
        self.assertEqual(self.word(cpu, 0x30), 0x10000 - 0x0300)
        self.assertEqual(self.word(cpu, 0x32), 0x0100)
        self.assertEqual(self.word(cpu, 0x34), 0)
        self.assertEqual((cpu.rb(0x36), cpu.z), (0, True))

    def test_djnz_counts_a_byte_down(self):
        # INC 32 ; DJNZ 30,-5: three times round
        cpu = self.run_code([0x07, 0x32, 0xE0, 0x30, 0xFB], {0x30: 3})
        self.assertEqual((self.word(cpu, 0x32), cpu.rb(0x30)), (3, 0))

    def test_an_indirect_operand_steps_its_pointer_on(self):
        # LDBZE 34,[30]+ ; LDB 36,[30]
        cpu = self.run_code([0xAE, 0x31, 0x34, 0xB2, 0x30, 0x36],
                            {0x30: 0x00, 0x31: 0x40, 0x4000: 0xA4, 0x4001: 6})
        self.assertEqual(self.word(cpu, 0x34), 0xA4)
        self.assertEqual(self.word(cpu, 0x30), 0x4001)
        self.assertEqual(cpu.rb(0x36), 6)

    def test_sub_and_addb_of_three_operands(self):
        # SUB 34,32,30 ; ADDB 38,36,00
        cpu = self.run_code([0x48, 0x30, 0x32, 0x34, 0x54, 0x00, 0x36, 0x38],
                            {0x30: 5, 0x32: 9, 0x33: 1, 0x36: 0})
        self.assertEqual(self.word(cpu, 0x34), 0x0109 - 5)
        self.assertEqual((cpu.rb(0x38), cpu.z), (0, True))

    def test_ret_goes_back_to_the_call(self):
        # LCALL +1 ; (stop) ... RET at the call's target
        m = bytearray(0x10000)
        m[0x2000:0x2005] = bytes([0xEF, 0x01, 0x00, 0xFD, 0xF0])
        cpu = Cpu(m)
        cpu.run(0x2000, {0x2003})
        self.assertEqual(cpu.pc, 0x2003)


class TheCode(unittest.TestCase):
    def test_the_assembled_loop_is_the_bytes_m59img_writes(self):
        self.assertEqual(cylfuel.patch(), m59img.CYL_FUEL_PATCH)

    def test_it_fills_the_branch_of_the_one_lookup_and_nothing_else(self):
        n = len(m59img.CYL_FUEL_PATCH)
        self.assertEqual(n, len(m59img.CYL_FUEL_OLD))
        # the factory's loop begins a byte past the old branch's last jump
        self.assertLess(m59img.CYL_FUEL_AT + n, 0x1F0B1)
        self.assertEqual(set(m59img.CYL_FUEL_CODE),
                         set(range(m59img.CYL_FUEL_AT, m59img.CYL_FUEL_AT + n)))

    def test_the_disassembler_reads_it_back(self):
        text = [line.split("  ")[-1].strip()
                for line in cylfuel.listing().splitlines()]
        self.assertEqual(text, [
            "LDBZE F8,#03", "LD 1A,F8", "ADD 1A,1A", "ADD 1A,#BE02",
            "LCALL 03CCC", "STB 1D,048A[F8]", "DEC F8", "JC 1F098",
            "SJMP 1F0D0"])

    def test_the_addresses_stand_on_even_bytes_behind_the_balance_block(self):
        self.assertEqual(m59img.CYL_FUEL_PTRS % 2, 0)
        self.assertGreaterEqual(m59img.CYL_FUEL_PTRS, m59img.BALANCE[1])
        lo, hi = m59img.CYL_FUEL_FLASH
        self.assertLessEqual(hi, m59img.SUM_ADDR)
        at = sorted(m59img.CYL_FUEL_MAPS[c] for c in (3, 4, 2))
        self.assertEqual(at[0], m59img.CYL_FUEL_PTRS + 8)
        self.assertEqual([b - a for a, b in zip(at, at[1:])],
                         [m59img.CYL_FUEL_SIZE] * 2)
        self.assertEqual(at[-1] + m59img.CYL_FUEL_SIZE, hi)
        self.assertEqual(m59img.CYL_FUEL_MAPS[1], m59img.FUEL_MAP)

    def test_the_desk_run_gives_each_cylinder_its_own_map(self):
        out = io.StringIO()
        self.assertTrue(cylfuel.check_code(out))
        self.assertIn("each cylinder its own map", out.getvalue())


class TheLookup(unittest.TestCase):
    ROWS = [[128 + (5 * i + 3 * j) % 9 for j in range(8)] for i in range(6)]

    def test_a_cell_is_itself_at_its_own_point(self):
        for i, rpm in enumerate(cylfuel.RPM):
            for j, load in enumerate(cylfuel.LOAD):
                self.assertEqual(cylfuel.at(self.ROWS, rpm, load),
                                 self.ROWS[i][j], (rpm, load))

    def test_outside_the_axes_it_holds_the_edge(self):
        self.assertEqual(cylfuel.at(self.ROWS, 0, 0), self.ROWS[0][0])
        self.assertEqual(cylfuel.at(self.ROWS, 9000, 255), self.ROWS[-1][-1])
        self.assertEqual(cylfuel.at(self.ROWS, 0, 255), self.ROWS[0][-1])

    def test_the_warm_idle_reads_the_first_cell(self):
        for rpm in (720, 760, 780, 800, 820):
            for a6 in (24, 27, 30, 33, 36):
                self.assertEqual(cylfuel.at(self.ROWS, rpm, a6),
                                 self.ROWS[0][0], (rpm, a6))

    def test_between_two_points_it_is_the_line_cut_off(self):
        rows = [[128] * 8 for _ in range(6)]
        rows[0][1] = 131                    # load 43, 800 rpm
        # load 39: three of the seven from 128 to 131 -> 129.28
        self.assertEqual(cylfuel.at(rows, 800, 39), 129)
        # load 46: three of the seven back down to 128 -> 129.71
        self.assertEqual(cylfuel.at(rows, 800, 46), 129)
        # and between the rows: 900 rpm is halfway to the row of 128s
        self.assertEqual(cylfuel.at(rows, 900, 43), 129)

    def test_it_is_within_a_byte_of_the_plain_line_everywhere(self):
        def plain(axis, x):
            if x <= axis[0]:
                return 0, 0.0
            if x >= axis[-1]:
                return len(axis) - 2, 1.0
            i = max(k for k, p in enumerate(axis) if p <= x)
            return i, (x - axis[i]) / (axis[i + 1] - axis[i])
        units = [r // m59img.RPM_PER_UNIT for r in cylfuel.RPM]
        for x in range(0, 256, 7):
            for y in range(0, 256, 5):
                i, u = plain(units, x)
                j, v = plain(list(cylfuel.LOAD), y)
                r = self.ROWS
                want = ((r[i][j] * (1 - v) + r[i][j + 1] * v) * (1 - u)
                        + (r[i + 1][j] * (1 - v) + r[i + 1][j + 1] * v) * u)
                got = cylfuel.at(self.ROWS, x * m59img.RPM_PER_UNIT, y)
                self.assertLess(abs(got - want), 1.0 + 1e-9, (x, y))

    def test_the_factorys_path_gives_even_bytes_alone(self):
        self.assertEqual([cylfuel.even(v) for v in (128, 129, 130, 133)],
                         [128, 128, 130, 132])


class OnTheImage(unittest.TestCase):
    def setUp(self):
        self.orig = test_m59img.synthetic()
        for target, name, value in (
                (m59img, "ORIGINAL_SHA256",
                 hashlib.sha256(self.orig).hexdigest()),):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.dict(m59img.RECIPES)     # a test's recipes leave it
        p.start()
        self.addCleanup(p.stop)
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.store = os.path.join(self.dir.name, "cyl_recipes.json")
        self.csv = os.path.join(self.dir.name, "cylinder-fuel.csv")
        for name, value in (("CYL_RECIPES", self.store),):
            p = mock.patch.object(m59img, name, value)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.object(cylfuel, "MODEL_CSV", self.csv)
        p.start()
        self.addCleanup(p.stop)
        self.path = os.path.join(self.dir.name, "original.bin")
        with open(self.path, "wb") as fh:
            fh.write(self.orig)
        self.base = m59img.shaped(self.orig, BASE)[0]
        self.base_maps = cylfuel.maps_of(self.base)
        self.factory = cylfuel.factory(self.orig)

    def maps(self, idle=None, share=None, cells=None):
        return cylfuel.compose(self.base_maps, self.factory, idle, share, cells)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.stdout", out), mock.patch("sys.stderr", err):
            code = cylfuel.main(list(argv))
        return code, out.getvalue(), err.getvalue()


class TheMaps(OnTheImage):
    def test_the_mask_names_the_cylinders_by_their_place_in_the_firing_order(self):
        maps = cylfuel.by_mask(0x05, self.factory)
        even = tuple(tuple(cylfuel.even(v) for v in r) for r in self.factory)
        ones = tuple((128,) * 8 for _ in range(6))
        self.assertEqual((maps[1], maps[4]), (even, even))
        self.assertEqual((maps[3], maps[2]), (ones, ones))
        maps = cylfuel.by_mask(0x06, self.factory)
        self.assertEqual((maps[3], maps[4], maps[1], maps[2]),
                         (even, even, ones, ones))

    def test_the_idle_of_the_images_that_ran(self):
        for name, want in (
                (None, (130, 128, 130, 128)), ("original", (130, 128, 130, 128)),
                ("fuel3", (128, 148, 128, 128)), ("fuel13", (138, 138, 128, 128)),
                ("fuel34", (128, 138, 138, 128)), ("fuel134", (138, 138, 138, 128)),
                ("fuel134b", (134, 134, 134, 128)), (BASE, (128, 134, 134, 128))):
            self.assertEqual(tuple(cylfuel.idle_of(name)[c] for c in CYL), want,
                             name)
            if name not in (None, "original"):
                img = m59img.shaped(self.orig, name)[0]
                self.assertEqual(
                    cylfuel.idle_bytes(cylfuel.maps_of(img)),
                    cylfuel.idle_of(name), name)
        with self.assertRaisesRegex(ValueError, "no recipe"):
            cylfuel.idle_of("nothing")

    def test_a_file_without_the_patch_is_read_by_its_mask_and_map(self):
        self.assertFalse(cylfuel.patched(self.orig))
        self.assertEqual(cylfuel.maps_of(self.orig),
                         cylfuel.by_mask(0x05, self.factory))

    def test_after_the_loop_the_four_sum_to_nothing(self):
        fuel = cylfuel.after_loop({1: 128, 3: 134, 4: 134, 2: 128})
        self.assertAlmostEqual(sum(fuel.values()), 0.0)
        self.assertAlmostEqual(fuel[3], 100.0 * (134 / 131 - 1))
        for v in cylfuel.pairs(fuel):
            self.assertAlmostEqual(v, 0.0)

    def test_the_idle_alone_leaves_the_rows_above_what_the_base_fed(self):
        maps = self.maps({1: 130, 3: 136})
        for c, v in ((1, 130), (3, 136), (4, 134), (2, 128)):
            self.assertEqual(maps[c][:2], ((v,) * 8,) * 2, c)
            self.assertEqual(maps[c][2:], self.base_maps[c][2:], c)
        for c in (3, 4):        # the base's mask: the factory's rows, made even
            self.assertEqual(maps[c][2:], tuple(
                tuple(cylfuel.even(v) for v in r) for r in self.factory[2:]))
        for c in (1, 2):
            self.assertEqual(set(v for r in maps[c][2:] for v in r), {128})

    def test_share_hands_the_factorys_rows_to_the_cylinders_named(self):
        maps = self.maps(share={1, 4})
        even = tuple(tuple(cylfuel.even(v) for v in r) for r in self.factory[2:])
        self.assertEqual((maps[1][2:], maps[4][2:]), (even, even))
        for c in (3, 2):
            self.assertEqual(set(v for r in maps[c][2:] for v in r), {128})
        self.assertEqual(cylfuel.idle_bytes(maps), cylfuel.idle_of(BASE))
        none = self.maps(share=set())
        self.assertEqual({v for c in CYL for r in none[c][2:] for v in r}, {128})

    def test_a_single_cell_is_set_last(self):
        maps = self.maps({3: 136}, cells={(3, 1000, 60): 131, (2, 3000, 130): 127})
        self.assertEqual(maps[3][1], (136, 136, 136, 131, 136, 136, 136, 136))
        self.assertEqual(maps[2][4][7], 127)

    def test_what_is_typed(self):
        base = {1: 128, 3: 134, 4: 134, 2: 128}
        self.assertEqual(cylfuel.parse_idle(["1=130", "3=+2", "4=-1"], base),
                         {1: 130, 3: 136, 4: 133})
        for bad in (["5=130"], ["1=130", "1=131"], ["1:130"], ["3=+"]):
            with self.assertRaises(ValueError):
                cylfuel.parse_idle(bad, base)
        self.assertEqual(cylfuel.parse_share("1,4"), {1, 4})
        self.assertEqual(cylfuel.parse_share("none"), set())
        self.assertIsNone(cylfuel.parse_share(None))
        self.assertEqual(cylfuel.parse_cells(["3:2000:60=131"]),
                         {(3, 2000, 60): 131})
        for bad in ("1;4", "5", ""):
            with self.assertRaises(ValueError):
                cylfuel.parse_share(bad)
        with self.assertRaisesRegex(ValueError, "rows are"):
            cylfuel.parse_cells(["3:2100:60=131"])


class ARecipe(OnTheImage):
    NAME = "try-tel4"

    def make(self, name=None, base=BASE, **kw):
        return cylfuel.make(self.orig, name or self.NAME, base,
                            self.maps({1: 130, 3: 136}), **kw)

    def test_the_built_image_holds_the_loop_the_four_maps_and_their_addresses(self):
        entry, img = self.make(why="a test")
        maps = self.maps({1: 130, 3: 136})
        self.assertTrue(cylfuel.patched(img))
        self.assertEqual(cylfuel.maps_of(img), maps)
        self.assertEqual(img[m59img.CYL_MASK], self.orig[m59img.CYL_MASK])
        for i, c in enumerate(CYL):
            p = m59img.CYL_FUEL_PTRS + 2 * i
            at = img[p] | img[p + 1] << 8
            self.assertEqual(at, m59img.CYL_FUEL_MAPS[c])
            self.assertEqual(img[at:at + m59img.CYL_FUEL_HEAD],
                             self.orig[m59img.FUEL_MAP:m59img.FUEL_MAP_DATA])
        self.assertEqual(entry["from"], BASE)
        self.assertEqual(entry["why"], "a test")

    def test_the_sums_are_kept_and_nothing_else_of_the_base_moves(self):
        _, img = self.make()
        self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                         m59img.byte_sum(self.orig) & 0xFFFF)
        self.assertEqual(m59img.m59_sum(img), m59img.stored_sum(self.orig))
        self.assertEqual(m59img.nefmoto_prepare(img), img)
        allowed = (set(range(*m59img.BALANCE)) | {m59img.CYL_MASK}
                   | set(range(m59img.FUEL_MAP_DATA, m59img.FUEL_MAP_DATA + 48))
                   | set(range(*m59img.CYL_FUEL_FLASH))
                   | set(m59img.CYL_FUEL_CODE))
        moved = {a for a in range(m59img.SIZE) if img[a] != self.base[a]}
        self.assertLessEqual(moved, allowed)
        # the factory's loop and the call behind it: the original's bytes
        end = m59img.CYL_FUEL_AT + len(m59img.CYL_FUEL_PATCH)
        self.assertEqual(img[end:m59img.CYL_FUEL_END + 3],
                         self.orig[end:m59img.CYL_FUEL_END + 3])
        self.assertEqual(img[0x1F087:m59img.CYL_FUEL_AT],
                         self.orig[0x1F087:m59img.CYL_FUEL_AT])

    def test_the_loop_stores_each_cylinders_byte_in_its_cell(self):
        _, img = self.make()
        maps = self.maps({1: 130, 3: 136})
        self.assertEqual(cylfuel.run_site(img, 20, 30, lookup=cylfuel.table_lookup),
                         (130, 136, 134, 128))
        for x in range(0, 256, 17):
            for y in range(0, 256, 13):
                want = tuple(cylfuel.at(maps[c], x * m59img.RPM_PER_UNIT, y)
                             for c in CYL)
                self.assertEqual(
                    cylfuel.run_site(img, x, y, lookup=cylfuel.table_lookup),
                    want, (x, y))

    def test_a_cell_changed_by_hand_fails_verify(self):
        entry, img = self.make()
        m59img.RECIPES[self.NAME] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe=self.NAME), [])
        bad = bytearray(img)
        a = m59img.CYL_FUEL_MAPS[4] + m59img.CYL_FUEL_HEAD
        bad[a] += 1                     # and the sums kept, by its neighbour
        bad[a + 1] -= 1
        self.assertTrue(m59img.verify(self.orig, bytes(bad), 0, recipe=self.NAME))
        self.assertLessEqual(
            set(range(m59img.CYL_FUEL_PTRS, m59img.CYL_FUEL_PTRS + 8)),
            m59img.shaped_cells(self.NAME))

    def test_what_it_refuses(self):
        for name, kw, why in (
                ("try", {}, "ends in -tel4"),
                ("Try-tel4", {}, "lower-case"),
                (BASE, {}, "a recipe already"),
                (self.NAME, {"base": "nothing"}, "no recipe")):
            with self.assertRaisesRegex(ValueError, why):
                self.make(name, **kw)
        for v in (cylfuel.LOWEST - 1, cylfuel.HIGHEST + 1):
            with self.assertRaisesRegex(ValueError, "needs --beyond"):
                cylfuel.make(self.orig, self.NAME, BASE, self.maps({3: v}))
        entry, img = cylfuel.make(self.orig, self.NAME, BASE,
                                  self.maps({3: cylfuel.HIGHEST + 8}),
                                  beyond=True)
        self.assertEqual(cylfuel.idle_bytes(cylfuel.maps_of(img))[3],
                         cylfuel.HIGHEST + 8)
        self.assertNotIn(self.NAME, m59img.RECIPES)     # made, not kept

    def test_a_recipe_stands_on_a_recipe_with_the_maps(self):
        entry, _ = self.make()
        cylfuel.store(self.NAME, entry)
        with self.assertRaisesRegex(ValueError, "own maps"):
            cylfuel.make(self.orig, "again-tel4", self.NAME,
                         self.maps({1: 130, 3: 136}))
        first = cylfuel.maps_of(m59img.shaped(self.orig, self.NAME)[0])
        maps = cylfuel.compose(first, self.factory, {4: 133})
        _, img = cylfuel.make(self.orig, "again-tel4", self.NAME, maps)
        self.assertEqual(tuple(cylfuel.idle_bytes(cylfuel.maps_of(img))[c]
                               for c in CYL), (130, 136, 133, 128))
        self.assertEqual(cylfuel.idle_of(self.NAME),
                         {1: 130, 3: 136, 4: 134, 2: 128})

    def test_the_twin_of_the_base_is_a_recipe_too(self):
        # the code alone: the base's own bytes, a map for each cylinder
        _, img = cylfuel.make(self.orig, "twin-tel4", BASE, self.base_maps)
        self.assertTrue(cylfuel.patched(img))
        self.assertEqual(cylfuel.maps_of(img), self.base_maps)

    def test_without_its_code_or_its_flash_the_image_is_not_built(self):
        entry, _ = self.make()
        rec = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        m59img.RECIPES["bare-tel4"] = dict(
            rec, code={a: v for a, v in rec["code"].items()
                       if a not in m59img.CYL_FUEL_CODE})
        with self.assertRaisesRegex(ValueError, "without its code"):
            m59img.shaped(self.orig, "bare-tel4")
        used = bytearray(self.orig)
        used[m59img.CYL_FUEL_FLASH[0] + 9] = 0
        with self.assertRaisesRegex(ValueError, "not erased flash"):
            m59img.cylfuel_bytes(bytes(used), rec["cylfuel"])
        other = bytearray(self.orig)
        other[m59img.FUEL_MAP + 2] += 1
        with self.assertRaisesRegex(ValueError, "other axes"):
            m59img.cylfuel_bytes(bytes(other), rec["cylfuel"])


class ASelection(OnTheImage):
    """`...-tel5`: the idle's four bytes chosen over CAN before the start
    (README, *The idle's four bytes chosen over CAN*), on the synthetic
    image with `table_word` standing in for the ECU's lookup; `cylfuel.py
    code --image ORIG --recipe ... --against ...` runs the ECU's own."""
    OWN = {1: 130, 3: 136, 4: 134, 2: 128}

    def setUp(self):
        super().setUp()
        self.maps4 = self.maps(self.OWN)
        entry, _ = cylfuel.make(self.orig, "sel-tel4", BASE, self.maps4, "a test")
        m59img.RECIPES["sel-tel4"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)

    def make5(self, name="sel-tel5", base="sel-tel4", maps=None, **kw):
        return cylfuel.make(self.orig, name, base, maps or self.maps4, "a test",
                            select=True, **kw)

    def test_the_image_holds_the_wrapper_and_the_rows_of_1480(self):
        entry, img = self.make5()
        self.assertTrue(entry["select"])
        self.assertTrue(cylfuel.patched(img) and cylfuel.selects(img))
        self.assertFalse(cylfuel.selects(m59img.shaped(self.orig, "sel-tel4")[0]))
        self.assertEqual(cylfuel.maps_of(img), self.maps4)
        lo, hi = m59img.FUELSEL_ROWS
        head = self.orig[m59img.FUEL_MAP:m59img.FUEL_MAP_DATA]
        self.assertEqual(img[lo:hi], cylfuel.m59tel.rows_table(
            head[8:], [self.maps4[c][m59img.FUELSEL_ROWS_X] for c in CYL]))
        a = m59img.FUELSEL_WRAP_AT
        self.assertEqual(img[a:a + len(m59img.FUELSEL_WRAP)], m59img.FUELSEL_WRAP)
        self.assertEqual(entry["from"], "sel-tel4")
        self.assertIn('"select": true', cylfuel.dumps({"sel-tel5": entry}))

    def test_what_a_selection_refuses(self):
        with self.assertRaisesRegex(ValueError, "ends in -tel5"):
            self.make5(name="sel-tel4b")
        m59img.RECIPES["sel-tel3"] = dict(m59img.RECIPES["sel-tel4"])
        with self.assertRaisesRegex(ValueError, "sends ...-tel4's frames"):
            self.make5(base="sel-tel3")
        entry, _ = self.make5()
        m59img.RECIPES["sel-tel5"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        with self.assertRaisesRegex(ValueError, "so must"):
            cylfuel.make(self.orig, "more-tel5", "sel-tel5",
                         self.maps({**self.OWN, 4: 133}), "a test")
        with self.assertRaisesRegex(ValueError, "own maps"):
            self.make5(name="again-tel5", base="sel-tel5")
        # the rows of 800 and 1,000 rpm one byte a cylinder: the selection
        # puts a byte in their place
        uneven = self.maps(self.OWN, cells={(3, 800, 36): 140})
        with self.assertRaisesRegex(ValueError, "800|1,000|flat|one byte"):
            self.make5(name="uneven-tel5", maps=uneven)

    def test_at_the_desk_every_state_is_the_image_a_write_would_make(self):
        entry, _ = self.make5()
        m59img.RECIPES["sel-tel5"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        out = io.StringIO()
        self.assertTrue(cylfuel.check_select(
            self.orig, "sel-tel5", out, every=13, against="sel-tel4",
            lookup=cylfuel.table_word))
        text = out.getvalue()
        self.assertEqual(text.count("  ok     "), 10)
        self.assertIn("four others, active (134 132 140 124): every one as the "
                      "maps with these four, and as sel-tel4 with them written", text)
        wrong = lambda own: (("wrong", (134, 132, 140, 124), True, False, 0, own),)  # noqa: E731
        with mock.patch.object(cylfuel, "_select_states", wrong):
            self.assertFalse(cylfuel.check_select(
                self.orig, "sel-tel5", io.StringIO(), every=13,
                lookup=cylfuel.table_word))
        with self.assertRaisesRegex(ValueError, "not the same maps"):
            cylfuel.check_select(self.orig, "sel-tel5", io.StringIO(), every=13,
                                 against="sel-tel5", lookup=cylfuel.table_word)

    def test_the_bytes_of_a_capture_are_the_ones_its_0x6B2_says(self):
        entry, _ = self.make5()
        m59img.RECIPES["sel-tel5"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        m59tel = cylfuel.m59tel

        def line(ms, can_id, data):
            return f"t{can_id:03X}8{bytes(data).hex().upper()}{ms:04X}"

        def capture(name, status, second=None):
            """0x280 at nought from 1,000 ms, the engine turning at 1,300;
            `status` twice before it (`second` in place of the later one)."""
            lines = [line(1000 + 10 * k, 0x280, (0,) * 8) for k in range(20)]
            if status is not None:
                lines.insert(5, line(1052, m59tel.CAN_ID3, status))
                lines.insert(10, line(1102, m59tel.CAN_ID3, second or status))
            lines.append(line(1300, 0x280, (0, 0, 0x80, 0x0C, 0, 0, 0, 0)))
            return TheTable.capture(self, name, lines)

        fake = TheTable.fake_cylscan(self)
        chosen = m59tel.state3((132, 138, 134, 126), active=True, taken=1, accepted=1)
        with mock.patch.dict(sys.modules, {"cylscan": fake}):
            rows = cylfuel.measure(capture("98_a_z1.txt", chosen), "sel-tel5")
            self.assertEqual(tuple(rows[0][f"f{c}"] for c in CYL), (132, 138, 134, 126))
            own = m59tel.state3((130, 136, 134, 128))
            rows = cylfuel.measure(capture("99_a_z1.txt", own), "sel-tel5")
            self.assertEqual(tuple(rows[0][f"f{c}"] for c in CYL), (130, 136, 134, 128))
            with self.assertRaisesRegex(ValueError, "holds no 0x6B2"):
                cylfuel.measure(capture("100_a_z1.txt", None), "sel-tel5")
            with self.assertRaisesRegex(ValueError, "is no such recipe"):
                cylfuel.measure(capture("101_a_z1.txt", chosen), "sel-tel4")
            # the audit's A013.1: what does not settle the four is refused
            with self.assertRaisesRegex(ValueError, "the last two statuses"):
                cylfuel.measure(capture("102_a_z1.txt", own, second=chosen),
                                "sel-tel5")
            path = TheTable.capture(self, "103_a_z1.txt", [
                line(1000 + 10 * k, 0x280, (0,) * 8) for k in range(20)]
                + [line(1300, 0x280, (0, 0, 0x80, 0x0C, 0, 0, 0, 0)),
                   line(1310, m59tel.CAN_ID3, chosen)])
            with self.assertRaisesRegex(ValueError, "no status before the start"):
                cylfuel.measure(path, "sel-tel5")


class SaveImages(OnTheImage):
    """The recipe the `...-tel6` to `...-tel8` tests start from, and how
    they make one; no test of its own."""
    OWN = ASelection.OWN

    def setUp(self):
        super().setUp()
        self.maps4 = self.maps(self.OWN)
        entry, _ = cylfuel.make(self.orig, "sel-tel4", BASE, self.maps4, "a test")
        m59img.RECIPES["sel-tel4"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)

    def make6(self, name="sel-tel6", base="sel-tel4", maps=None, save=FREE, **kw):
        return cylfuel.make(self.orig, name, base, maps or self.maps4, "a test",
                            save=save, **kw)

    def keep(self, name="sel-tel6", **kw):
        entry, img = self.make6(name, **kw)
        m59img.RECIPES[name] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        return entry, img


class ASave(SaveImages):
    """`...-tel6`: the idle's four bytes chosen over CAN and saved in the
    ECU's kept memory (README, *The idle's four bytes saved*), on the
    synthetic image with `table_word` standing in for the ECU's lookup;
    `cylfuel.py code --image ORIG --recipe ... --against ...` runs the
    ECU's own on every input."""

    def test_the_image_holds_its_wrapper_rows_and_release(self):
        entry, img = self.make6()
        self.assertEqual(entry["save"], FREE)
        self.assertTrue(cylfuel.patched(img) and cylfuel.selects(img) and cylfuel.saves(img))
        self.assertFalse(cylfuel.saves(m59img.shaped(self.orig, "sel-tel4")[0]))
        self.assertEqual(cylfuel.maps_of(img), self.maps4)
        lo, hi = m59img.FUELSEL_ROWS
        head = self.orig[m59img.FUEL_MAP:m59img.FUEL_MAP_DATA]
        rows = cylfuel.m59tel.rows_table(
            head[8:], [self.maps4[c][m59img.FUELSEL_ROWS_X] for c in CYL])
        self.assertEqual(img[lo:hi], rows)
        a = m59img.TEL6_DATA_AT
        compat = cylfuel.m59tel.compat_of(rows, [[v for r in self.maps4[c] for v in r]
                                                 for c in CYL])
        self.assertEqual(img[a:a + 3], compat + bytes((FREE,)))
        for at, code in ((m59img.FUELSEL_WRAP_AT, m59img.FUELSEL6_WRAP),
                         (m59img.TEL6_SEL_AT, m59img.TEL6_SEL),
                         (m59img.TEL6_TRAMP_AT, m59img.TEL6_TRAMP),
                         (m59img.TELEMETRY6_CLEAR_AT, m59img.TELEMETRY6_CLEAR_PATCH)):
            self.assertEqual(img[at:at + len(code)], code)
        (hook, (_, new)), = m59img.TEL6_HOOK.items()
        self.assertEqual(img[hook:hook + 3], new)
        self.assertIn(f'"save": {FREE}', cylfuel.dumps({"sel-tel6": entry}))
        # other maps, another compatibility: no record of these is read there
        other = self.maps({**self.OWN, 4: 132})
        _, img2 = self.make6("other-tel6", maps=other, save=FREE + 1)
        self.assertNotEqual(img2[a:a + 2], img[a:a + 2])

    def test_what_a_save_refuses(self):
        with self.assertRaisesRegex(ValueError, "ends in -tel6"):
            self.make6(name="sel-tel5")
        m59img.RECIPES["sel-tel3"] = dict(m59img.RECIPES["sel-tel4"])
        with self.assertRaisesRegex(ValueError, "-tel4 or -tel6"):
            self.make6(base="sel-tel3")
        with self.assertRaisesRegex(ValueError, "not both"):
            self.make6(select=True)
        with self.assertRaises(ValueError):
            self.make6(save=0)
        self.keep()
        with self.assertRaisesRegex(ValueError, f"release {FREE} is another recipe's"):
            self.make6(name="again-tel6", maps=self.maps({**self.OWN, 4: 132}))
        with self.assertRaisesRegex(ValueError, "so must"):
            cylfuel.make(self.orig, "more-tel6", "sel-tel6",
                         self.maps({**self.OWN, 4: 133}), "a test")
        with self.assertRaisesRegex(ValueError, "own maps"):
            self.make6(name="again-tel6", base="sel-tel6", save=FREE + 2)
        # a new release of other maps stands on a -tel6 recipe
        _, img = self.make6(name="next-tel6", base="sel-tel6", save=FREE + 2,
                            maps=self.maps({**self.OWN, 4: 132}))
        self.assertTrue(cylfuel.saves(img))
        self.assertEqual(img[m59img.TEL6_DATA_AT + 2], FREE + 2)
        uneven = self.maps(self.OWN, cells={(3, 800, 36): 140})
        with self.assertRaisesRegex(ValueError, "one byte"):
            self.make6(name="uneven-tel6", maps=uneven, save=FREE + 3)

    def test_a_probe_makes_it_a_tel7_image(self):
        # `...-tel7`: `...-tel6`'s image and the front probe's frame
        # (README, *The front probe at every conversion*)
        _, six = self.keep()
        entry, img = cylfuel.make(self.orig, "sel-tel7", "sel-tel6", self.maps4,
                                  "a test", save=FREE + 1, probe=True)
        self.assertEqual((entry["save"], entry["probe"]), (FREE + 1, True))
        self.assertIn('"probe": true', cylfuel.dumps({"sel-tel7": entry}))
        self.assertNotIn("probe", cylfuel.dumps({"sel-tel6": self.make6("b-tel6", save=FREE + 3)[0]}))
        (hook, (_, new)), = m59img.TEL7_HOOK.items()
        at, ring = m59img.TEL7_RING_AT, m59img.TEL7_RING
        self.assertEqual(img[hook:hook + 3], new)
        self.assertEqual(img[at:at + len(ring)], ring)
        differ = {i for i in range(len(img)) if img[i] != six[i]}
        lo, hi = m59img.BALANCE               # the sum, balanced anew
        self.assertEqual({i for i in differ if not lo <= i < hi},
                         {hook + 1, hook + 2, m59img.TEL6_DATA_AT + 2}
                         | {at + i for i, b in enumerate(ring) if b != 0xFF})
        self.assertTrue(cylfuel.saves(img))
        self.assertEqual(cylfuel.maps_of(img), self.maps4)
        m59img.RECIPES["sel-tel7"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        self.assertTrue(m59img.RECIPES["sel-tel7"]["probe"])
        self.assertFalse(m59img.RECIPES["sel-tel6"]["probe"])
        self.assertEqual(m59img.shaped(self.orig, "sel-tel7")[0], img)
        # straight from -tel4 too, and other maps on a -tel7 recipe
        _, img4 = cylfuel.make(self.orig, "direct-tel7", "sel-tel4", self.maps4,
                               "a test", save=FREE + 2, probe=True)
        self.assertEqual(img4[at:at + len(ring)], ring)
        _, img7 = cylfuel.make(self.orig, "next-tel7", "sel-tel7",
                               self.maps({**self.OWN, 4: 132}), "a test",
                               save=FREE + 2, probe=True)
        self.assertEqual(img7[at:at + len(ring)], ring)

    def test_what_a_probe_refuses(self):
        with self.assertRaisesRegex(ValueError, "beside --save"):
            cylfuel.make(self.orig, "sel-tel7", "sel-tel4", self.maps4, "a test",
                         probe=True)
        with self.assertRaisesRegex(ValueError, "ends in -tel7"):
            self.make6(probe=True)
        with self.assertRaisesRegex(ValueError, "ends in -tel6"):
            self.make6(name="sel-tel7")
        entry, _ = self.make6(name="sel-tel7", probe=True)
        m59img.RECIPES["sel-tel7"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        with self.assertRaisesRegex(ValueError, "so must"):
            self.make6(name="back-tel6", base="sel-tel7", save=FREE + 1,
                       maps=self.maps({**self.OWN, 4: 132}))
        with self.assertRaisesRegex(ValueError, "own maps"):
            self.make6(name="again-tel7", base="sel-tel7", save=FREE + 1, probe=True)
        # the recipes' reader holds the same
        with self.assertRaisesRegex(ValueError, "beside `save`"):
            m59img.cylfuel_recipe({k: v for k, v in entry.items() if k != "save"},
                                  m59img.RECIPES)
        with self.assertRaisesRegex(ValueError, "`probe` stays"):
            m59img.cylfuel_recipe({**{k: v for k, v in entry.items() if k != "probe"},
                                   "from": "sel-tel7", "save": FREE + 1}, m59img.RECIPES)
        with self.assertRaisesRegex(ValueError, "true or false"):
            m59img.cylfuel_recipe({**entry, "save": FREE + 3, "probe": 1}, m59img.RECIPES)

    def test_at_the_desk_every_state_of_format_6(self):
        self.keep()
        out = io.StringIO()
        self.assertTrue(cylfuel.check_select(
            self.orig, "sel-tel6", out, every=13, against="sel-tel4",
            lookup=cylfuel.table_word))
        text = out.getvalue()
        self.assertEqual(text.count("  ok     "), len(cylfuel._save_states(
            tuple(self.OWN[c] for c in CYL))))
        self.assertIn("chosen over CAN and saved in the ECU", text)
        self.assertIn("SAVED, four others (134 132 140 124): every one as the "
                      "maps with these four, and as sel-tel4 with them written", text)
        self.assertIn("ok     FALLBACK, four others: every one as the maps with "
                      "their own four", text)
        self.assertIn("ok     format 5's status, active, four others: every one as "
                      "the maps with their own four", text)
        # an image whose wrapper is not its recipe's format is refused
        with mock.patch.object(cylfuel, "saves", lambda img: False):
            with self.assertRaisesRegex(ValueError, "wrapper is not its recipe's"):
                cylfuel.check_select(self.orig, "sel-tel6", io.StringIO(), every=13,
                                     lookup=cylfuel.table_word)

    def test_the_bytes_of_a_capture_are_its_format_6_statuses(self):
        self.keep()
        m59tel = cylfuel.m59tel

        def line(ms, can_id, data):
            return f"t{can_id:03X}8{bytes(data).hex().upper()}{ms:04X}"

        def capture(name, status, later=None):
            lines = [line(1000 + 10 * k, 0x280, (0,) * 8) for k in range(20)]
            lines.insert(5, line(1052, m59tel.CAN_ID3, status))
            lines.insert(10, line(1102, m59tel.CAN_ID3, status))
            lines.append(line(1300, 0x280, (0, 0, 0x80, 0x0C, 0, 0, 0, 0)))
            if later is not None:
                lines.append(line(1310, m59tel.CAN_ID3, later))
            return TheTable.capture(self, name, lines)

        fake = TheTable.fake_cylscan(self)
        saved = m59tel.state6((128, 136, 134, 130), m59tel.SRC_SAVED, FREE)
        with mock.patch.dict(sys.modules, {"cylscan": fake}):
            rows = cylfuel.measure(capture("98_a_z1.txt", saved,
                                           m59tel.state6((128, 136, 134, 130),
                                                         m59tel.SRC_SAVED, FREE, locked=True)),
                                   "sel-tel6")
            self.assertEqual(tuple(rows[0][f"f{c}"] for c in CYL), (128, 136, 134, 130))
            image = m59tel.state6((130, 136, 134, 128), m59tel.SRC_IMAGE, FREE)
            rows = cylfuel.measure(capture("99_a_z1.txt", image), "sel-tel6")
            self.assertEqual(tuple(rows[0][f"f{c}"] for c in CYL), (130, 136, 134, 128))
            with self.assertRaisesRegex(ValueError, "format 5 and sel-tel6's is 6"):
                cylfuel.measure(capture("100_a_z1.txt", m59tel.state3((130, 136, 134, 128))),
                                "sel-tel6")
            temp = m59tel.state6((128, 136, 134, 130), m59tel.SRC_TEMP, FREE, 1)
            lost = m59tel.state6((130, 136, 134, 128), m59tel.SRC_IMAGE, FREE, locked=True)
            with self.assertRaisesRegex(ValueError, "other four, another source or another release"):
                cylfuel.measure(capture("101_a_z1.txt", temp, lost), "sel-tel6")


class ATrim(SaveImages):
    """`...-tel8`: the idle's four bytes trimmed by the ECU itself
    (README, *The idle's bytes trimmed by the ECU*), on the synthetic
    image; m59tel.py's own checks run the trim's code."""

    def setUp(self):
        super().setUp()
        entry, self.seven = cylfuel.make(self.orig, "sel-tel7", "sel-tel4", self.maps4,
                                         "a test", save=FREE + 1, probe=True)
        m59img.RECIPES["sel-tel7"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)

    def make8(self, name="sel-tel8", base="sel-tel7", maps=None, save=FREE + 2,
              trim=(0, 1200, None)):
        return cylfuel.make(self.orig, name, base, maps or self.maps4, "a test",
                            save=save, probe=True, trim=trim)

    def test_a_trim_makes_it_a_tel8_image(self):
        entry, img = self.make8()
        self.assertEqual(entry["trim"], {"speed": 0, "rpm": 1200, "coolant": None})
        self.assertIn('"trim": {"speed": 0, "rpm": 1200, "coolant": null}',
                      cylfuel.dumps({"sel-tel8": entry}))
        self.assertNotIn("trim", cylfuel.dumps({"x-tel7": {
            k: v for k, v in entry.items() if k != "trim"}}))
        self.assertTrue(cylfuel.saves(img) and cylfuel.trims(img))
        self.assertTrue(cylfuel.saves(self.seven))
        self.assertFalse(cylfuel.trims(self.seven))
        self.assertEqual(cylfuel.maps_of(img), self.maps4)
        parts = ((m59img.FUELSEL_WRAP_AT, m59img.FUELSEL8_WRAP),
                 (m59img.TEL6_SEL_AT, m59img.TEL8_SEL),
                 (m59img.TEL7_RING_AT, m59img.TEL8_RING),
                 (m59img.TEL8_TRIM_AT, m59img.TEL8_TRIM))
        for at, code in parts:
            self.assertEqual(img[at:at + len(code)], code)
        a, d = m59img.TEL8_DATA_AT, m59img.TEL6_DATA_AT
        self.assertEqual(img[a:a + 3], bytes((0, 30, 0)))
        self.assertEqual(img[d + 2], FREE + 2)
        # the same maps, another meaning of a record: another compatibility
        self.assertNotEqual(img[d:d + 2], self.seven[d:d + 2])
        # from `...-tel7`'s image: the four parts, the limits, the release
        # and the compatibility; bank 5's part and the trampoline as they were
        lo, hi = m59img.BALANCE
        differ = {i for i in range(len(img)) if img[i] != self.seven[i] and not lo <= i < hi}
        self.assertLessEqual(differ, {i for at, code in parts for i in range(at, at + len(code))}
                             | set(range(d, d + 6)))
        m59img.RECIPES["sel-tel8"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        self.assertEqual(m59img.RECIPES["sel-tel8"]["trim"], (0, 1200, None))
        self.assertIsNone(m59img.RECIPES["sel-tel7"].get("trim"))
        self.assertEqual(m59img.shaped(self.orig, "sel-tel8")[0], img)
        self.assertFalse(m59img.verify(self.orig, img, 0, recipe="sel-tel8"))
        # the limits are data: a crawl summed too, the records still read
        _, crawl = self.make8("crawl-tel8", save=FREE + 3, trim=(20, 1000, 60))
        self.assertEqual(crawl[a:a + 3], bytes((15, 25, 144)))
        self.assertEqual(crawl[d:d + 2], img[d:d + 2])
        # straight from -tel4, and other maps on a -tel8 recipe
        _, img4 = self.make8("direct-tel8", base="sel-tel4", save=FREE + 3)
        self.assertEqual(img4[a - 3:a - 1], img[a - 3:a - 1])
        _, nxt = self.make8("next-tel8", base="sel-tel8", save=FREE + 3,
                            maps=self.maps({**self.OWN, 4: 132}))
        self.assertTrue(cylfuel.trims(nxt))
        self.assertNotEqual(nxt[d:d + 2], img[d:d + 2])

    def test_what_a_trim_refuses(self):
        self.keep()
        with self.assertRaisesRegex(ValueError, "beside --save RELEASE --probe"):
            cylfuel.make(self.orig, "sel-tel8", "sel-tel6", self.maps4, "a test",
                         save=FREE + 2, trim=(0, 1200, None))
        with self.assertRaisesRegex(ValueError, "ends in -tel8"):
            self.make8(name="again-tel7")
        with self.assertRaisesRegex(ValueError, "ends in -tel7"):
            cylfuel.make(self.orig, "sel-tel8", "sel-tel4", self.maps4, "a test",
                         save=FREE + 2, probe=True)
        entry, _ = self.make8()
        m59img.RECIPES["sel-tel8"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        with self.assertRaisesRegex(ValueError, "so must"):
            cylfuel.make(self.orig, "back-tel7", "sel-tel8",
                         self.maps({**self.OWN, 4: 132}), "a test", save=FREE + 3, probe=True)
        with self.assertRaisesRegex(ValueError, "own maps"):
            self.make8("again-tel8", base="sel-tel8", save=FREE + 3)
        with self.assertRaises(ValueError):
            self.make8("far-tel8", save=FREE + 3, trim=(0, 1480, None))
        # the recipes' reader holds the same
        bare = {k: v for k, v in entry.items() if k != "probe"} | {"save": FREE + 3}
        with self.assertRaisesRegex(ValueError, "`probe` stays"):
            m59img.cylfuel_recipe(bare, m59img.RECIPES)
        with self.assertRaisesRegex(ValueError, "beside `save` and `probe`"):
            m59img.cylfuel_recipe({**bare, "from": "sel-tel4"}, m59img.RECIPES)
        with self.assertRaisesRegex(ValueError, "`trim` stays"):
            m59img.cylfuel_recipe({**{k: v for k, v in entry.items() if k != "trim"},
                                   "from": "sel-tel8", "save": FREE + 3}, m59img.RECIPES)
        for bad in (True, [0, 1200, None], {"speed": 0, "rpm": 1200},
                    {"speed": "0", "rpm": 1200, "coolant": None},
                    {"speed": 0, "rpm": None, "coolant": None}):
            with self.assertRaisesRegex(ValueError, "`trim` is"):
                m59img.cylfuel_recipe({**entry, "save": FREE + 3, "trim": bad}, m59img.RECIPES)
        with self.assertRaises(ValueError):
            m59img.cylfuel_bytes(self.orig, self.maps4, trim=(0, 1200, None))

    def test_a_target_of_each_cylinders_own(self):
        entry, plain = self.make8()
        m59img.RECIPES["sel-tel8"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        target, img = cylfuel.make(self.orig, "goal-tel8", "sel-tel8", self.maps4,
                                   "a test", save=FREE + 3, probe=True, trim=(0, 1200, None),
                                   target={3: -0.3, 1: -0.3})
        self.assertEqual(target["target"], {"1": -0.3, "3": -0.3})
        self.assertIn('"target": {"1": -0.3, "3": -0.3}', cylfuel.dumps({"goal-tel8": target}))
        self.assertNotIn("target", cylfuel.dumps({"sel-tel8": entry}))
        a, d = m59img.TEL8_TARGET_AT, m59img.TEL6_DATA_AT
        self.assertEqual(img[a:a + 8], bytes.fromhex("CD04CD0400000000"))
        self.assertEqual(plain[a:a + 8], bytes([0xFF] * 8))
        g = m59img.TEL8_GOAL_AT
        self.assertEqual(img[g:g + len(m59img.TEL8_GOAL)], m59img.TEL8_GOAL)
        self.assertEqual(plain[g:g + len(m59img.TEL8_GOAL)], bytes([0xFF] * 99))
        at, was, now = m59img.TEL8_GOAL_CALL
        self.assertEqual((plain[at], img[at]), (was, now))
        # the maps, the limits and the records' compatibility as without it
        self.assertEqual(cylfuel.maps_of(img), self.maps4)
        self.assertEqual(img[d:d + 2], plain[d:d + 2])
        self.assertEqual((plain[d + 2], img[d + 2]), (FREE + 2, FREE + 3))
        self.assertEqual(img[d + 3:d + 6], plain[d + 3:d + 6])
        other = [i for i in range(len(img)) if img[i] != plain[i]
                 and not m59img.BALANCE[0] <= i < m59img.BALANCE[1]]
        # (the four FF FF in `t_goal` and its last jump's high byte are erased flash's)
        self.assertEqual(len(other), 8 + 1 + 1 + 99 - 9)
        # what it refuses (`make` held the image to `m59img.verify()`)
        m59img.RECIPES["goal-tel8"] = m59img.cylfuel_recipe(target, m59img.RECIPES)
        try:
            with self.assertRaisesRegex(ValueError, "so must"):
                cylfuel.make(self.orig, "next-tel8", "goal-tel8", self.maps4, "a test",
                             save=FREE + 4, probe=True, trim=(0, 1200, None))
            with self.assertRaisesRegex(ValueError, "own maps"):
                cylfuel.make(self.orig, "next-tel8", "goal-tel8", self.maps4, "a test",
                             save=FREE + 4, probe=True, trim=(0, 1200, None),
                             target={1: -0.3, 3: -0.3})
            # other targets on the same maps are a recipe
            cylfuel.make(self.orig, "next-tel8", "goal-tel8", self.maps4, "a test",
                         save=FREE + 4, probe=True, trim=(0, 1200, None), target={3: -0.2})
            with self.assertRaisesRegex(ValueError, "`target` stays"):
                m59img.cylfuel_recipe({**entry, "from": "goal-tel8", "save": FREE + 5},
                                      m59img.RECIPES)
        finally:
            del m59img.RECIPES["goal-tel8"]
        with self.assertRaisesRegex(ValueError, "beside --trim"):
            cylfuel.make(self.orig, "goal-tel7", "sel-tel7", self.maps4, "a test",
                         save=FREE + 3, probe=True, target={1: -0.3})
        with self.assertRaisesRegex(ValueError, "apart"):
            cylfuel.make(self.orig, "goal-tel8", "sel-tel8", self.maps4, "a test",
                         save=FREE + 3, probe=True, trim=(0, 1200, None), target={1: -2.0})
        for bad in ({}, {"5": 0.1}, {"1": "0.3"}, [0.3], {"1": True}):
            with self.assertRaisesRegex(ValueError, "`target` is"):
                m59img.cylfuel_recipe({**entry, "save": FREE + 3, "target": bad}, m59img.RECIPES)
        with self.assertRaisesRegex(ValueError, "beside `trim`"):
            m59img.cylfuel_recipe({**{k: v for k, v in entry.items() if k != "trim"},
                                   "from": "sel-tel7", "save": FREE + 3,
                                   "target": {"1": -0.3}}, m59img.RECIPES)
        self.assertEqual(cylfuel.parse_target(["1=-0.3", "3=-0.25"]), {1: -0.3, 3: -0.25})
        for bad in (["1"], ["5=0.1"], ["1=x"], ["1=-0.3", "1=-0.2"]):
            with self.assertRaises(ValueError):
                cylfuel.parse_target(bad)

    def test_at_the_desk_the_ecus_own_source_carries_the_trims_four(self):
        entry, _ = self.make8()
        m59img.RECIPES["sel-tel8"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        out = io.StringIO()
        self.assertTrue(cylfuel.check_select(
            self.orig, "sel-tel8", out, every=13, against="sel-tel4",
            lookup=cylfuel.table_word))
        text = out.getvalue()
        own = tuple(self.OWN[c] for c in CYL)
        self.assertEqual(text.count("  ok     "), len(cylfuel._save_states(own, True)))
        self.assertEqual(len(cylfuel._save_states(own, True)),
                         len(cylfuel._save_states(own)) + 4)
        self.assertIn("or trimmed by it", text)
        self.assertIn("IMAGE, four others (134 132 140 124): the trim's: every one as "
                      "the maps with these four, and as sel-tel4 with them written", text)
        self.assertIn("ok     IMAGE, a byte at 141: every one as the maps with "
                      "their own four", text)
        self.assertIn("ok     FALLBACK, four others: every one as the maps with "
                      "their own four", text)
        # `...-tel7`'s wrapper reads the same state as the maps' own
        self.assertIn("IMAGE, four others (134 132 140 124): every one as the maps "
                      "with their own four", self.desk("sel-tel7"))
        with mock.patch.object(cylfuel, "trims", lambda img: False):
            with self.assertRaisesRegex(ValueError, "wrapper is not its recipe's"):
                cylfuel.check_select(self.orig, "sel-tel8", io.StringIO(), every=13,
                                     lookup=cylfuel.table_word)

    def desk(self, recipe):
        out = io.StringIO()
        self.assertTrue(cylfuel.check_select(self.orig, recipe, out, every=13,
                                             lookup=cylfuel.table_word))
        return out.getvalue()

    def test_an_object_lost_with_a_changed_status_feeds_by_the_maps(self):
        # the audit's A017.1: bank 8's recovery and bank 7's consumer
        # together, on the image itself -- the ECU's set-up after a bus-off
        # (55 to control 0 of objects 9-15, the data left) and one bit of
        # the live status, from the ECU's own four, a TEMP and a SAVED
        import copy
        m59tel = cylfuel.m59tel
        entry, img = self.make8()
        img = bytes(img)
        own = tuple(self.OWN[c] for c in CYL)
        other = (own[0] + 2, own[1] - 2, own[2] + 2, own[3] - 2)

        def fed(ecu, rpm=20):
            return cylfuel.run_site(img, rpm, 30, state=ecu.status(),
                                    lookup=cylfuel.table_word)

        def lost(ecu):
            for j in range(9, 16):
                ecu.can[0xE800 + 0x10 * j] = 0x55

        for op in (None, m59tel.OP_SET, m59tel.OP_SAVE):
            base = m59tel.Ecu6(img)
            base.burst()
            if op is not None:
                base.request(m59tel.request6(op, other, 1))
            base.crank = True
            base.burst()
            base.run(burst=1)
            four = own if op is None else other
            st0 = m59tel.status6(base.status())
            self.assertTrue(st0["whole"] and st0["locked"])
            self.assertEqual((st0["four"], fed(base)), (four, four))
            kept = bytes(base.kam)
            # the object alone: back as it stood, the four fed as before
            ecu = copy.deepcopy(base)
            lost(ecu)
            ecu.run(burst=3)
            self.assertEqual((ecu.status(), ecu.can[m59tel.CTL0_4], fed(ecu)),
                             (base.status(), 0x95, four))
            for bit in range(64):
                with self.subTest(op=op, bit=bit):
                    ecu = copy.deepcopy(base)
                    ecu.can[m59tel.DATA4 + bit // 8] ^= 1 << bit % 8
                    lost(ecu)
                    ecu.run(burst=3)                    # that pass, no status due
                    st = m59tel.status6(ecu.status())
                    self.assertEqual((st["source"], st["whole"], st["locked"], st["four"],
                                      st["number"], st["release"]),
                                     ("FALLBACK", True, True, own, 0, FREE + 2))
                    self.assertEqual(ecu.can[m59tel.CTL0_4], 0x95)
                    self.assertEqual(fed(ecu), own)     # the maps, at once
                    self.assertEqual(fed(ecu, 37), fed(base, 37))
                    self.assertEqual(bytes(ecu.kam), kept)
                    self.assertFalse(ecu.sent())
                    ecu.run(burst=m59tel.RUN_STEP)      # and said on its burst
                    self.assertTrue(ecu.sent())
                    self.assertEqual(m59tel.status6(ecu.status())["source"], "FALLBACK")
                    ecu.boot()
                    ecu.burst()
                    nxt = m59tel.status6(ecu.status())
                    self.assertEqual((nxt["source"], nxt["four"], nxt["whole"]),
                                     ("SAVED", other, True) if op == m59tel.OP_SAVE
                                     else ("IMAGE", own, True))

    def test_a_stop_is_read_on_the_four_it_was_held_on(self):
        entry, _ = self.make8()
        m59img.RECIPES["sel-tel8"] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
        m59tel = cylfuel.m59tel
        release = 4                              # tel_releases.json's trimming release

        def line(ms, can_id, data):
            return f"t{can_id:03X}8{bytes(data).hex().upper()}{ms % 60000:04X}"

        def capture(name, statuses, release=release):
            """The engine turning from 1.3 s; `statuses`: (second, source,
            four) after two alike before the start, each sent again once a
            second until the next, the engine turning throughout."""
            first = m59tel.state6(statuses[0][2], statuses[0][1], release)
            lines = [line(1000 + 10 * k, 0x280, (0,) * 8) for k in range(20)]
            lines.insert(6, line(1052, m59tel.CAN_ID3, first))
            lines.insert(12, line(1102, m59tel.CAN_ID3, first))
            now = statuses[0]
            for t in range(1300, 1650300, 500):
                lines.append(line(t, 0x280, (0, 0, 0x80, 0x0C, 0, 0, 0, 0)))
                due = [s for s in statuses if s[0] * 1000 <= t - 800]   # from the first frame
                now = due[-1] if due else now
                if t % 1000 == 800:                  # on the second, 0x6B2
                    lines.append(line(t + 200, m59tel.CAN_ID3, m59tel.state6(
                        now[2], now[1], release, locked=True)))
            return TheTable.capture(self, name, lines)

        run = types.SimpleNamespace(T=[0.0, 100.0, 1600.0], named=True,
                                    span=lambda a, b: (int(a), int(b)))
        fake = types.SimpleNamespace(
            WARM_OIL_C=85.0, read=lambda path: {"oil": 97.0},
            idle_runs=lambda data: [run], oil_at=lambda oil, t: oil,
            deviation=lambda r, i0=1, i1=None: {1: float(i0), 3: -2.0, 4: 2.0, 2: 1.0},
            weak=lambda r, i0=1, i1=None: ({1: 4, 3: 5, 4: 1, 2: 0},
                                           {c: (i1 or 9000) - i0 for c in CYL}))
        own, im, tmp = (130, 136, 134, 128), m59tel.SRC_IMAGE, m59tel.SRC_TEMP
        with mock.patch.dict(sys.modules, {"cylscan": fake}):
            # nothing moved: the whole stop, on the four the status carries
            moved = (130, 137, 134, 127)
            rows = cylfuel.measure(capture("104_a_z1.txt", [(50, im, moved)]), "sel-tel8")
            self.assertEqual([(r["t0"], round(r["min"])) for r in rows], [(100, 25)])
            self.assertEqual(tuple(rows[0][f"f{c}"] for c in CYL), moved)
            # two steps inside the stop: three pieces, the short one left out
            left = []
            rows = cylfuel.measure(capture("105_a_z1.txt", [
                (50, im, own), (500, im, (130, 137, 134, 127)),
                (600, im, (130, 138, 134, 126)), (1500, tmp, (128, 138, 134, 128))]),
                "sel-tel8", left)
            self.assertEqual([(r["t0"], round(r["min"], 1)) for r in rows],
                             [(100, 6.7), (600, 15.0)])
            self.assertEqual([tuple(r[f"f{c}"] for c in CYL) for r in rows],
                             [own, (130, 138, 134, 126)])
            self.assertEqual(rows[1]["d1"], 600.0)             # the piece's own strokes
            self.assertEqual([(a, round(b)) for a, b in left], [(500, 100), (1500, 100)])
            # a release that does not trim on a recipe that does, and the other way
            with self.assertRaisesRegex(ValueError, "does not trim"):
                cylfuel.measure(capture("106_a_z1.txt", [(50, im, own)], release=3),
                                "sel-tel8")
            with self.assertRaisesRegex(ValueError, "which trims"):
                cylfuel.measure(capture("107_a_z1.txt", [(50, im, own)]), "sel-tel7")


class TheStore(OnTheImage):
    def entry(self, base=BASE, idle=None):
        maps = self.maps(idle or {1: 130, 3: 136})
        return {"from": base,
                "maps": {str(c): [list(r) for r in maps[c]] for c in CYL}}

    def write(self, path, data):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh)

    def test_a_stored_recipe_is_read_back_as_it_was_made(self):
        entry, img = cylfuel.make(self.orig, "try-tel4", BASE,
                                  self.maps({1: 130, 3: 136}), why="a test")
        cylfuel.store("try-tel4", entry)
        self.assertEqual(m59img.shaped(self.orig, "try-tel4")[0], img)
        with open(self.store, encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(json.loads(text), {"try-tel4": entry})
        self.assertIn("\n        [130, 130, 130, 130, 130, 130, 130, 130],\n",
                      text)                     # a row of a map on one line
        fresh = {k: v for k, v in m59img.RECIPES.items() if k != "try-tel4"}
        self.assertEqual(m59img.load_stored_recipes(
            fresh, ((self.store, m59img.cylfuel_recipe),)), ["try-tel4"])
        self.assertEqual(fresh["try-tel4"], m59img.RECIPES["try-tel4"])
        with self.assertRaisesRegex(ValueError, "a recipe already"):
            cylfuel.store("try-tel4", entry)

    def test_the_two_stores_are_read_in_the_order_the_recipes_stand(self):
        spark = os.path.join(self.dir.name, "spark_recipes.json")
        # the spark file first: its `c` stands on the other file's `b`,
        # which stands on the spark file's `a`
        self.write(spark, {"c-tel4": {"from": "b-tel4", "spark": {}},
                           "a-tel4": {"from": BASE, "spark": {}}})
        self.write(self.store, {"b-tel4": self.entry("a-tel4")})
        fresh = dict(m59img.RECIPES)
        stores = ((spark, m59img.spark_recipe),
                  (self.store, m59img.cylfuel_recipe))
        self.assertEqual(m59img.load_stored_recipes(fresh, stores),
                         ["a-tel4", "b-tel4", "c-tel4"])
        self.assertEqual(fresh["c-tel4"]["cylfuel"], fresh["b-tel4"]["cylfuel"])
        self.assertLessEqual(set(m59img.CYL_FUEL_CODE), set(fresh["c-tel4"]["code"]))

    def test_what_the_loader_refuses(self):
        for data, why in (
                ({"x-tel4": self.entry("nothing")}, "is no recipe"),
                ({"x-tel4": self.entry("y-tel4"), "y-tel4": self.entry("x-tel4")},
                 "stands on itself"),
                ({BASE: self.entry()}, "the name is taken"),
                ({"x-tel4": {"from": BASE, "maps": {"1": []}}}, "a map for each"),
                ({"x-tel4": dict(self.entry(), maps=dict(
                    self.entry()["maps"], **{"3": [[128] * 8] * 5}))},
                 "cylinder 3: not 6 rows")):
            self.write(self.store, data)
            with self.assertRaisesRegex(ValueError, "cyl_recipes.json: .*" + why):
                m59img.load_stored_recipes(
                    dict(m59img.RECIPES), ((self.store, m59img.cylfuel_recipe),))

    def test_the_repositorys_own_recipes_build_on_the_image(self):
        path = os.path.join(os.path.dirname(os.path.abspath(cylfuel.__file__)),
                            "cyl_recipes.json")
        if not os.path.exists(path):
            self.skipTest("no recipe stored")
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(cylfuel.dumps(data), open(path, encoding="utf-8").read())
        for name, entry in data.items():
            self.assertTrue(entry.get("why", "").strip(), name)
            img = m59img.shaped(self.orig, name)[0]
            self.assertEqual(m59img.verify(self.orig, img, 0, recipe=name), [],
                             name)
            maps = cylfuel.maps_of(img)
            self.assertEqual(
                cylfuel.run_site(img, 20, 30, lookup=cylfuel.table_lookup),
                tuple(maps[c][0][0] for c in CYL), name)
            for c in CYL:
                for row in maps[c]:
                    for v in row:
                        self.assertTrue(cylfuel.LOWEST <= v <= cylfuel.HIGHEST)


def made_up_stops(n=100000):
    """Stops that lie on a line of their own: a level of 2.5 a per cent
    of fuel (3.5 on cylinder 2), weak strokes falling by 30 % a per cent."""
    own = {1: 3.0, 3: -9.0, 4: -3.0, 2: 9.0}
    slope = {1: 2.5, 3: 2.5, 4: 2.5, 2: 3.5}
    rate0 = {1: 3.0, 3: 12.0, 4: 3.0, 2: 0.5}
    sets = [(130, 128, 130, 128), (128, 148, 128, 128), (138, 138, 128, 128),
            (128, 138, 138, 128), (138, 138, 138, 128), (134, 134, 134, 128),
            (128, 134, 134, 128), (128, 134, 134, 128), (128, 134, 134, 128),
            (130, 128, 130, 128)]
    out = []
    for k, bytes_ in enumerate(sets):
        idle = dict(zip(CYL, bytes_))
        fuel = cylfuel.after_loop(idle)
        work = {c: own[c] + slope[c] * fuel[c] for c in CYL}
        mean = sum(work.values()) / 4
        row = {"cap": str(50 + k), "image": f"image{k}", "t0": 1000,
               "min": 25.0, "oil": 98.0, "n": n}
        for c in CYL:
            row[f"f{c}"] = idle[c]
            row[f"d{c}"] = work[c] - mean
            row[f"w{c}"] = round(n / 1000 * rate0[c]
                                 * math.exp(math.log(0.7) * fuel[c]))
        out.append(row)
    return out, own, slope


class TheFit(unittest.TestCase):
    def setUp(self):
        self.stops, self.own, self.slope = made_up_stops()
        self.model = cylfuel.fit(self.stops)
        self.base = {1: 128, 3: 134, 4: 134, 2: 128}

    def test_it_finds_the_line_the_stops_lie_on(self):
        for c in CYL:
            self.assertAlmostEqual(self.model["slope"][c], self.slope[c], 6)
            self.assertAlmostEqual(self.model["own"][c], self.own[c], 6)
            self.assertAlmostEqual(self.model["level_sd"][c], 0.0, 6)
            self.assertLess(self.model["slope_se"][c], 1e-5)
            self.assertAlmostEqual(math.exp(-self.model["fall"][c]), 0.7, 2)
        self.assertEqual(self.model["stops"], len(self.stops))
        lo, hi = self.model["span"][3]
        self.assertAlmostEqual(hi, cylfuel.after_loop(
            {1: 128, 3: 148, 4: 128, 2: 128})[3])

    def test_too_few_stops_are_no_fit(self):
        with self.assertRaisesRegex(ValueError, "too few"):
            cylfuel.fit(self.stops[:7])
        same = [dict(self.stops[0], cap=str(k)) for k in range(9)]
        with self.assertRaisesRegex(ValueError, "do not tell"):
            cylfuel.fit(same)

    def test_a_short_stop_weighs_its_share(self):
        self.assertEqual(cylfuel.weight({"min": 40.0}), 1.0)
        self.assertEqual(cylfuel.weight({"min": 5.0}), 5.0 / cylfuel.FULL_MIN)

    def test_a_prediction_starts_from_the_images_own_stops(self):
        # the three stops on the base's bytes, pushed off the line together
        for s in self.stops:
            if all(s[f"f{c}"] == self.base[c] for c in CYL):
                s["d1"] += 2.0
                s["d2"] -= 2.0
        new = {1: 130, 3: 136, 4: 134, 2: 128}
        p = cylfuel.predict(self.model, self.stops, self.base, new)
        self.assertEqual((p["from"], p["n"]), ("stops", 3))
        line0 = cylfuel.level_line(self.model, cylfuel.after_loop(self.base))
        line1 = cylfuel.level_line(self.model, cylfuel.after_loop(new))
        for c, push in zip(CYL, (2.0, 0.0, 0.0, -2.0)):
            self.assertAlmostEqual(p["base_level"][c], line0[c] + push, 6)
            self.assertAlmostEqual(p["level"][c], line1[c] + push, 6)
        self.assertAlmostEqual(sum(p["level"].values()), 0.0, 6)
        fb, fn = cylfuel.after_loop(self.base), cylfuel.after_loop(new)
        for c in CYL:
            self.assertAlmostEqual(
                p["rate"][c] / p["base_rate"][c],
                math.exp(-self.model["fall"][c] * (fn[c] - fb[c])), 6)

    def test_with_no_stops_of_its_own_it_reads_the_line(self):
        base = {1: 129, 3: 135, 4: 134, 2: 128}
        p = cylfuel.predict(self.model, self.stops, base, base)
        self.assertEqual((p["from"], p["n"]), ("line", 0))
        line = cylfuel.level_line(self.model, cylfuel.after_loop(base))
        for c in CYL:
            self.assertAlmostEqual(p["level"][c], line[c], 6)

    def test_the_fuel_that_levels_the_four_does(self):
        want = cylfuel.level_wish(self.model)
        self.assertAlmostEqual(sum(want.values()), 0.0, 6)
        for v in cylfuel.level_line(self.model, want).values():
            self.assertAlmostEqual(v, 0.0, 6)

    def test_the_sets_offered_keep_the_lowest_byte_and_the_span(self):
        got = cylfuel.candidates(self.model, self.stops, self.base, 2, 3.0)
        self.assertIn(self.base, [t[2] for t in got])
        self.assertEqual([t[0] for t in got], sorted(t[0] for t in got))
        for rate, worst, new, p in got:
            self.assertEqual(min(new.values()), 128)
            fuel = cylfuel.after_loop(new)
            for c in CYL:
                lo, hi = self.model["span"][c]
                self.assertTrue(lo - 0.05 <= fuel[c] <= hi + 0.05)
                self.assertLessEqual(abs(new[c] - self.base[c]), 2)
            if new != self.base:
                self.assertLessEqual(worst, 3.0)

    def test_what_is_odd_is_said(self):
        say = cylfuel.odd(self.model, self.base, {1: 128, 3: 134, 4: 134, 2: 128})
        self.assertEqual(say, [])
        say = " ".join(cylfuel.odd(self.model, self.base,
                                   {1: 134, 3: 134, 4: 134, 2: 120}))
        self.assertIn("pairs are not fed alike", say)
        self.assertIn("cylinder 2", say)
        self.assertIn("outside what the stops hold", say)
        say = " ".join(cylfuel.odd(self.model, self.base,
                                   {1: 130, 3: 136, 4: 136, 2: 130}))
        self.assertIn("the four's mean moves +1.5 %", say)
        self.assertNotIn("pairs", say)


class TheTable(OnTheImage):
    def test_it_is_written_and_read_back(self):
        stops, _, _ = made_up_stops()
        cylfuel.save_stops(list(reversed(stops)))
        back = cylfuel.load_stops()
        self.assertEqual([r["cap"] for r in back], [s["cap"] for s in stops])
        for a, b in zip(back, stops):
            for c in CYL:
                self.assertEqual(a[f"f{c}"], b[f"f{c}"])
                self.assertEqual(a[f"w{c}"], b[f"w{c}"])
                self.assertAlmostEqual(a[f"d{c}"], b[f"d{c}"], 2)
        with open(self.csv, encoding="utf-8") as fh:
            self.assertEqual(fh.readline().strip(), ",".join(cylfuel.FIELDS))

    def fake_cylscan(self, oil=97.0, named=True, seconds=1500.0):
        run = types.SimpleNamespace(T=[0.0, 100.0, 100.0 + seconds], named=named)
        return types.SimpleNamespace(
            WARM_OIL_C=85.0,
            read=lambda path: {"oil": oil},
            idle_runs=lambda data: [run],
            oil_at=lambda oil, t: oil,
            deviation=lambda r: {1: -1.0, 3: -2.0, 4: 2.0, 2: 1.0},
            weak=lambda r: ({1: 40, 3: 50, 4: 10, 2: 8},
                            {1: 9000, 3: 9001, 4: 9002, 2: 9003}))

    def capture(self, name="97_some_z1.txt", lines=()):
        """A file named as a capture (`ecuframe.capture_id` reads its
        bytes and its name), empty or holding these slcan lines."""
        path = os.path.join(self.dir.name, name)
        with open(path, "w", encoding="ascii") as fh:
            fh.write("".join(line + "\n" for line in lines))
        return path

    def test_a_captures_warm_stop_becomes_a_row(self):
        with mock.patch.dict(sys.modules, {"cylscan": self.fake_cylscan()}):
            rows = cylfuel.measure(self.capture(), BASE)
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertEqual((r["cap"], r["image"], r["t0"], r["n"]),
                         ("97", BASE, 100, 9000))
        self.assertAlmostEqual(r["min"], 25.0)
        self.assertEqual(tuple(r[f"f{c}"] for c in CYL), (128, 134, 134, 128))
        self.assertEqual(tuple(r[f"w{c}"] for c in CYL), (40, 50, 10, 8))
        self.assertEqual(r["d3"], -2.0)

    def test_a_cold_short_or_unnamed_stop_is_left_out(self):
        for kw in ({"oil": 70.0}, {"named": False}, {"seconds": 200.0}):
            with mock.patch.dict(sys.modules,
                                 {"cylscan": self.fake_cylscan(**kw)}):
                self.assertEqual(cylfuel.measure(self.capture(), None), [],
                                 kw)
        with mock.patch.dict(sys.modules, {"cylscan": self.fake_cylscan()}):
            with self.assertRaisesRegex(ValueError, "starts with its number"):
                cylfuel.measure(self.capture("some.txt"), None)

    def test_the_stops_command_replaces_a_captures_rows(self):
        path = self.capture()
        with mock.patch.dict(sys.modules, {"cylscan": self.fake_cylscan()}):
            code, out, _ = self.run_cli("stops", path,
                                        "--recipe", "original")
            self.assertEqual(code, 0)
            self.assertIn("not written", out)
            self.assertFalse(os.path.exists(self.csv))
            for _ in range(2):
                code, out, _ = self.run_cli(
                    "stops", path, "--recipe", "original",
                    "--label", "advance8", "--write")
                self.assertEqual(code, 0)
                self.assertIn("the idle's bytes it ran on: 1=130 2=128 3=128 4=130", out)
        rows = cylfuel.load_stops()
        self.assertEqual([(r["cap"], r["image"], r["f1"]) for r in rows],
                         [("97", "advance8", 130)])
        code, _, err = self.run_cli("stops", path,
                                    "--recipe", "nothing")
        self.assertEqual(code, 1)
        self.assertIn("no recipe", err)


class TheTrimReplayed(OnTheImage):
    """The trim of the idle's four by the ECU's own roughness, as designed
    (README, *The idle's bytes trimmed by the ECU*): the rule, and its
    replay on made-up evaluations with the fit's line for the engine."""
    BASE4 = {1: 128, 3: 138, 4: 134, 2: 128}
    SLOPE = {c: 2.0 for c in CYL}

    @staticmethod
    def evals(rough, windows, n):
        """`windows` windows of `n` evaluations of each cylinder, each at
        its `rough`, in the firing order, 20 ms apart."""
        return [(0.02 * (4 * k + i), c, rough[c])
                for k in range(windows * n) for i, c in enumerate(CYL)]

    def test_no_step_inside_the_dead_band(self):
        none = {c: 0 for c in CYL}
        calm = {1: 0.10, 3: 0.14, 4: -0.10, 2: -0.14}
        self.assertIsNone(cylfuel.trim_step(calm, none, self.BASE4, dead=0.3))
        rough = {1: 0.0, 3: 0.2, 4: 0.0, 2: -0.2}
        self.assertEqual(cylfuel.trim_step(rough, none, self.BASE4, dead=0.3),
                         (3, 2))            # the roughest gains, the smoothest gives

    def test_a_byte_at_its_reach_or_at_the_ranges_end_takes_no_step(self):
        rough = {1: 0.0, 3: 0.5, 4: 0.0, 2: -0.5}
        at = {1: 0, 3: 4, 4: 0, 2: -4}
        room = {1: 130, 3: 130, 4: 130, 2: 132}
        self.assertIsNone(cylfuel.trim_step(rough, at, room, reach=4))
        self.assertEqual(cylfuel.trim_step(rough, at, room, reach=5), (3, 2))
        self.assertIsNone(cylfuel.trim_step(rough, {1: 0, 3: 4, 4: 0, 2: 0},
                                            room, reach=4))    # the gainer's alone
        self.assertIsNone(cylfuel.trim_step(rough, {1: 0, 3: 0, 4: 0, 2: -4},
                                            room, reach=4))    # the giver's alone
        self.assertIsNone(cylfuel.trim_step(rough, {c: 0 for c in CYL},
                                            {1: 128, 3: 140, 4: 134, 2: 128}))
        self.assertIsNone(cylfuel.trim_step(rough, {c: 0 for c in CYL},
                                            {1: 128, 3: 138, 4: 134, 2: 124}))
        self.assertIsNone(cylfuel.trim_step(rough, {1: 0, 3: 2, 4: 0, 2: 0},
                                            {1: 128, 3: 138, 4: 134, 2: 128},
                                            reach=6))      # 138 + 2 is the top

    def test_two_steps_at_once_where_they_stand_far_apart(self):
        none, base = {c: 0 for c in CYL}, {1: 131, 3: 132, 4: 134, 2: 131}
        far = {1: 0.0, 3: 0.5, 4: 0.0, 2: -0.4}
        self.assertEqual(cylfuel.trim_far(far, none, base, (3, 2), 0.9), 2)
        self.assertEqual(cylfuel.trim_far(far, none, base, (3, 2), 0.91), 1)
        self.assertEqual(cylfuel.trim_far(far, none, base, (3, 2), None), 1)
        # a target is read into the distance; no room for two is one
        self.assertEqual(cylfuel.trim_far(far, none, base, (3, 2), 0.9, target={3: 0.1}), 1)
        self.assertEqual(cylfuel.trim_far(far, {**none, 3: 3}, base, (3, 2), 0.9), 1)
        self.assertEqual(cylfuel.trim_far(far, none, {**base, 2: 125}, (3, 2), 0.9), 1)
        track = cylfuel.trim_replay(self.evals({**far, 3: 0.6}, 1, 8), base, self.SLOPE, n=8,
                                    double=0.9)
        self.assertEqual(track[1][1], {1: 0, 3: 2, 4: 0, 2: -2})

    def test_three_steps_at_once_by_release_13s_rule(self):
        """A step more for each figure passed, the most both have to go;
        the rule of an image by its release."""
        self.assertEqual(cylfuel.trim_rule(13), (64, 0.5, (0.9, 1.3), 6))
        self.assertEqual(cylfuel.trim_rule(12), (256, 0.3, (0.9,), 4))
        self.assertEqual(cylfuel.trim_rule(10), (256, 0.3, None, 4))
        none, base = {c: 0 for c in CYL}, {1: 128, 3: 133, 4: 132, 2: 131}
        for apart, n in ((0.6, 1), (0.9, 2), (1.29, 2), (1.3, 3), (4.0, 3)):
            far = {1: 0.0, 3: apart - 0.4, 4: 0.0, 2: -0.4}
            self.assertEqual(cylfuel.trim_far(far, none, base, (3, 2), (0.9, 1.3), reach=6), n, apart)
            self.assertEqual(cylfuel.trim_far(far, none, base, (3, 2), [1.3, 0.9], reach=6), n, apart)
        far = {1: 0.0, 3: 1.0, 4: 0.0, 2: -0.4}
        # the most that both have to go: by the reach, and by 124 to 140
        for steps, cells, n in (({**none, 3: 3}, base, 3), ({**none, 3: 4}, base, 2),
                                ({**none, 3: 5}, base, 1), ({**none, 2: -4}, base, 2),
                                (none, {**base, 3: 138}, 2), (none, {**base, 2: 125}, 1)):
            self.assertEqual(cylfuel.trim_far(far, steps, cells, (3, 2), (0.9, 1.3), reach=6), n,
                             (steps, cells))
        track = cylfuel.trim_replay(self.evals(far, 1, 8), base, self.SLOPE, n=8, dead=0.5,
                                    reach=6, double=(0.9, 1.3))
        self.assertEqual(track[1][1], {1: 0, 3: 3, 4: 0, 2: -3})

    def test_the_replay_walks_the_roughest_level_and_stops(self):
        rough = {1: -0.2, 3: 0.9, 4: -0.2, 2: -0.5}
        base = {1: 130, 3: 128, 4: 130, 2: 128}
        track = cylfuel.trim_replay(self.evals(rough, 30, 8), base, self.SLOPE,
                                    n=8, dead=0.3, reach=6)
        a_step = self.SLOPE[3] * cylfuel.STEP_PCT / cylfuel.ROUGH_POINTS
        self.assertEqual(track[0], (0.0, {c: 0 for c in CYL}))
        last = track[-1][1]
        self.assertEqual(sum(last.values()), 0)         # the sum never moves
        left = {c: rough[c] - a_step * last[c] for c in CYL}
        self.assertLess(max(left.values()) - min(left.values()), 0.3)
        self.assertEqual(last, {1: -1, 3: 5, 4: -1, 2: -3})   # each giver in its turn
        for (_, a), (_, b) in zip(track, track[1:]):    # one step a window,
            self.assertEqual(sum(abs(b[c] - a[c]) for c in CYL), 2)
            self.assertGreaterEqual(b[3], a[3])         # and none taken back
        times = [t for t, _ in track[1:]]
        self.assertTrue(all(t2 - t1 >= 8 * 4 * 0.02 - 1e-9
                            for t1, t2 in zip(times, times[1:])))

    def test_the_replay_holds_at_the_reach(self):
        rough = {1: 0.0, 3: 2.0, 4: 0.0, 2: -2.0}
        track = cylfuel.trim_replay(self.evals(rough, 30, 8), self.BASE4,
                                    self.SLOPE, n=8, dead=0.3, reach=2)
        self.assertEqual(track[-1][1], {1: 0, 3: 2, 4: 0, 2: -2})
        self.assertEqual(len(track), 3)
        level = cylfuel.trim_replay(self.evals({c: 0.0 for c in CYL}, 5, 8),
                                    self.BASE4, self.SLOPE, n=8)
        self.assertEqual(len(level), 1)                 # nothing to level

    def test_a_target_of_a_cylinders_own(self):
        none = {c: 0 for c in CYL}
        level = {c: 0.0 for c in CYL}
        goal = {1: -0.3, 3: -0.3}
        # four level cylinders: one with a target is fed by one without
        self.assertIsNone(cylfuel.trim_step(level, none, self.BASE4, dead=0.3))
        hi, lo = cylfuel.trim_step(level, none, self.BASE4, dead=0.3, target=goal)
        self.assertIn(hi, (1, 3))
        self.assertIn(lo, (2, 4))
        # at their targets nothing moves, and past them they give
        at = {1: -0.3, 3: -0.3, 4: 0.0, 2: 0.0}
        self.assertIsNone(cylfuel.trim_step(at, none, self.BASE4, dead=0.3, target=goal))
        past = {1: -0.3, 3: -0.7, 4: 0.0, 2: 0.0}
        self.assertEqual(cylfuel.trim_step(past, none, self.BASE4, dead=0.3, target=goal)[1], 3)
        # the replay: each of the two gains a step, and there it rests
        track = cylfuel.trim_replay(self.evals(level, 30, 8), self.BASE4,
                                    self.SLOPE, n=8, dead=0.3, target=goal)
        self.assertEqual(track[-1][1], {1: 1, 3: 1, 4: -1, 2: -1})
        self.assertEqual(len(track), 3)
        self.assertEqual(len(cylfuel.trim_replay(self.evals(level, 30, 8), self.BASE4,
                                                 self.SLOPE, n=8, dead=0.3)), 1)

    def test_one_freak_evaluation_is_not_a_windows_mean(self):
        calm = self.evals({c: 0.0 for c in CYL}, 2, 64)
        freak = [(t, c, 128.0 if (c, i) == (3, 21) else v)
                 for i, (t, c, v) in enumerate(calm)]
        self.assertEqual(freak[21][1:], (3, 128.0))
        self.assertEqual(len(cylfuel.trim_replay(freak, self.BASE4, self.SLOPE,
                                                 n=64)), 1)     # 8 / 64 = 0.125
        wide = cylfuel.trim_replay(freak, self.BASE4, self.SLOPE, n=64,
                                   clip=200.0)
        self.assertEqual([st for _, st in wide],      # unclipped: a step on the
                         [{1: 0, 3: 0, 4: 0, 2: 0},   # freak, and the next
                          {1: -1, 3: 1, 4: 0, 2: 0},  # window takes it back
                          {1: 0, 3: 0, 4: 0, 2: 0}])

    def test_a_stop_begins_where_it_is_told_and_reaches_from_the_centre(self):
        rough = {1: 0.0, 3: 2.0, 4: 0.0, 2: -2.0}     # as driven, on `base`
        base = {1: 130, 3: 128, 4: 130, 2: 132}
        centre = {1: 130, 3: 132, 4: 130, 2: 128}
        track = cylfuel.trim_replay(self.evals(rough, 30, 8), base, self.SLOPE,
                                    n=8, reach=2, centre=centre)
        self.assertEqual(track[0][1], {1: 0, 3: 4, 4: 0, 2: -4})  # on the centre
        self.assertEqual(track[-1][1], {1: 0, 3: 6, 4: 0, 2: -6})  # its reach
        kept = {1: 130, 3: 131, 4: 130, 2: 129}
        track = cylfuel.trim_replay(self.evals(rough, 30, 8), base, self.SLOPE,
                                    n=8, reach=2, centre=centre, start=kept)
        self.assertEqual(track[0][1], {1: 0, 3: 3, 4: 0, 2: -3})
        self.assertEqual(track[-1][1], {1: 0, 3: 6, 4: 0, 2: -6})
        self.assertEqual(len(track), 4)

    def test_the_mean_of_the_steps_over_a_piece(self):
        none = {c: 0 for c in CYL}
        track = [(0.0, none), (60.0, {1: 0, 3: 1, 4: 0, 2: -1}),
                 (120.0, {1: 0, 3: 2, 4: 0, 2: -2})]
        self.assertEqual(cylfuel.trim_mean(track, 0.0, 120.0),
                         {1: 0.0, 3: 0.5, 4: 0.0, 2: -0.5})
        self.assertEqual(cylfuel.trim_mean(track, 60.0, 180.0),
                         {1: 0.0, 3: 1.5, 4: 0.0, 2: -1.5})
        self.assertEqual(cylfuel.trim_mean(track[:1], 0.0, 300.0), none)

    def test_a_piece_moved_by_the_fits_line(self):
        model = cylfuel.fit(made_up_stops()[0])
        level = {1: 1.0, 3: -8.0, 4: 3.0, 2: 4.0}
        weak = {1: 10, 3: 50, 4: 5, 2: 2}
        new, fewer = cylfuel.trim_moved(level, weak, {1: 0, 3: 2, 4: 0, 2: -2},
                                        model)
        self.assertAlmostEqual(sum(new.values()), 0.0, 9)
        up = 2.5 * 2 * cylfuel.STEP_PCT            # cylinder 3's slope, two steps
        down = 3.5 * 2 * cylfuel.STEP_PCT          # cylinder 2's
        off = (up - down) / 4.0
        self.assertAlmostEqual(new[3], -8.0 + up - off, 6)
        self.assertAlmostEqual(new[2], 4.0 - down - off, 6)
        self.assertAlmostEqual(fewer[3], 50 * 0.7 ** (2 * cylfuel.STEP_PCT), 1)
        self.assertGreater(fewer[2], 2)
        self.assertEqual(fewer[1], 10)
        same, _ = cylfuel.trim_moved(level, weak, {c: 1 for c in CYL}, model)
        for c in CYL:                               # a step on all four is none
            self.assertAlmostEqual(same[c], level[c], 9)

    def test_the_roughness_as_a_level(self):
        own = {1: 0.5, 3: -1.0, 4: 2.0, 2: -1.5}
        pts = [(c, x, -10.0 * x + own[c]) for c in CYL for x in (-0.4, 0.0, 0.6)]
        k, got, sd = cylfuel.trim_signal(pts)
        self.assertAlmostEqual(k, -10.0, 9)
        for c in CYL:
            self.assertAlmostEqual(got[c], own[c], 9)
        self.assertAlmostEqual(sd, 0.0, 9)
        with self.assertRaisesRegex(ValueError, "too few"):
            cylfuel.trim_signal(pts[:10])
        with self.assertRaisesRegex(ValueError, "does not move"):
            cylfuel.trim_signal([(c, 0.0, 1.0) for c in CYL for _ in range(2)])

    def test_where_the_bytes_of_a_capture_are_from(self):
        path = TheTable.capture(self, "98_a_z1.txt")
        table = [{"cap": "98", **{f"f{c}": v for c, v in self.BASE4.items()}}]
        used = {"settled": True, "used": (130, 128, 130, 128)}
        self.assertEqual(cylfuel.trim_bytes(path, used, table),
                         ({1: 130, 3: 128, 4: 130, 2: 128}, "as its 0x6B2 says"))
        for chosen in (None, {"settled": True, "used": None},
                       {"settled": False, "used": (130, 128, 130, 128)}):
            self.assertEqual(cylfuel.trim_bytes(path, chosen, table),
                             (self.BASE4, "the fit's table"))
        given = {1: 129, 3: 129, 4: 129, 2: 129}
        self.assertEqual(cylfuel.trim_bytes(path, used, table, given),
                         (given, "as given"))
        with self.assertRaisesRegex(ValueError, "are not known"):
            cylfuel.trim_bytes(path, None, [])
        two = table + [{"cap": "98", "f1": 128, "f3": 136, "f4": 134, "f2": 130}]
        with self.assertRaisesRegex(ValueError, "are not known"):
            cylfuel.trim_bytes(path, None, two)

    def a_stop(self):
        rough = {1: -0.2, 3: 0.9, 4: -0.2, 2: -0.5}
        evals = [(100.0 + t, c, v) for t, c, v in self.evals(rough, 12, 256)]
        level = {c: -cylfuel.ROUGH_POINTS * rough[c] for c in CYL}
        weak = {1: 10, 3: 60, 4: 8, 2: 2}
        strokes = {c: 3200 for c in CYL}
        return [{"t0": 100.0, "t1": 100.0 + 0.08 * 12 * 256,
                 "base": {1: 130, 3: 128, 4: 130, 2: 128}, "whose": "as given",
                 "evals": evals,
                 "pieces": [(0, 5, level, weak, strokes, rough),
                            (5, 10, level, weak, strokes, rough)]}]

    def test_the_command_replays_the_stops_and_sums_them(self):
        cylfuel.save_stops(made_up_stops()[0])
        path = TheTable.capture(self, "100_f_z1.txt")
        with mock.patch.object(cylfuel, "trim_stops",
                               lambda path, given, table: self.a_stop()):
            code, out, _ = self.run_cli("trim", path)
            self.assertEqual(code, 0)
            self.assertRegex(out, r"100: the stop at 100 s, 4.1 min, on "
                                  r"130 / 128 / 128 / 130 \(as given\) -- from "
                                  r"130 / 128 / 128 / 130 \d+ steps, ends at "
                                  r"\d+ / 12[4-7] / 13[0-2] / \d+")
            self.assertNotIn("| held", out)
            self.assertIn("2 pieces of 5 minutes: the four's spread", out)
            spread = re.search(r"lowest\) ([\d.]+) points as driven, ([\d.]+) "
                               r"trimmed; weak strokes a thousand ([\d.]+), "
                               r"([\d.]+)", out)
            self.assertLess(float(spread.group(2)), float(spread.group(1)))
            self.assertLess(float(spread.group(4)), float(spread.group(3)))
            self.assertIn("a replay on the fit's line", out)
            code, out, _ = self.run_cli("trim", "--reach", "1", path)
            self.assertIn("1 steps, ends at 130 / 127 / 129 / 130", out)
            # every stop as if on another four: held there, trimmed about them
            code, out, _ = self.run_cli("trim", path, "--centre", "1=128",
                                        "3=134", "4=130", "2=128")
            self.assertEqual(code, 0)
            self.assertIn("-- from 128 / 128 / 134 / 130 ", out)
            self.assertIn("| held ", out)
            self.assertRegex(out, r"points as driven, [\d.]+ held on 128 / 128 "
                                  r"/ 134 / 130, [\d.]+ trimmed")
            self.assertIn("within 4 steps of the centre's bytes", out)
            code, out, _ = self.run_cli("trim", "--signal", path)
            self.assertEqual(code, 1)       # one stop's two pieces alike: no line
        two = self.a_stop()
        calm = {1: 0.1, 3: 0.2, 4: -0.1, 2: -0.2}
        two[0]["pieces"][1] = (5, 10, {c: -10.0 * calm[c] for c in CYL},
                               {c: 1 for c in CYL}, {c: 3200 for c in CYL}, calm)
        with mock.patch.object(cylfuel, "trim_stops",
                               lambda path, given, table: two):
            code, out, _ = self.run_cli("trim", "--signal", path)
            self.assertEqual(code, 0)
            self.assertIn("the ECU's roughness as a level, 2 pieces of 5 "
                          "minutes: level by the mark = -", out)
            self.assertNotIn("steps, ends at", out)

    def test_what_the_command_refuses(self):
        cylfuel.save_stops(made_up_stops()[0])
        for argv, why in (
                (("--dead", "0", "x.txt"), "are positive"),
                (("--reach", "0", "x.txt"), "are positive"),
                (("--bytes", "1=+2", "3=128", "4=128", "2=128", "x.txt"),
                 "takes bytes"),
                (("--bytes", "1=128", "1=128", "4=128", "2=128", "x.txt"),
                 "given twice"),
                (("--carry", "x.txt"), "--carry needs --centre"),
                (("--centre", "1=128", "3=141", "4=128", "2=128", "x.txt"),
                 "each byte 124 to 140"),
                (("--centre", "1=128", "3=+1", "4=128", "2=128", "x.txt"),
                 "--centre takes bytes")):
            code, _, err = self.run_cli("trim", *argv)
            self.assertEqual((code, why in err), (1, True), argv)


class TheRepositorysTable(unittest.TestCase):
    """docs/engine-health/cylinder-fuel.csv as it stands."""

    def setUp(self):
        self.stops = cylfuel.load_stops()
        if not self.stops:
            self.skipTest("no table")

    def test_every_rows_bytes_are_its_images(self):
        """A row's four are its recipe's -- but on a recipe that chooses
        them over CAN (`...-tel5`, `...-tel6`) they are the ones its
        capture's 0x6B2 said (`cylfuel.measure`; `98`-`100`, 21/12: the
        image's own, set A, set F), so there only within a request's
        limits."""
        import m59tel
        for s in self.stops:
            name = s["image"]
            four = {c: s[f"f{c}"] for c in CYL}
            if name in m59img.RECIPES and m59img.RECIPES[name].get("fuelsel"):
                for c in CYL:
                    self.assertTrue(m59tel.FUEL_LOW <= four[c] <= m59tel.FUEL_HIGH,
                                    (s["cap"], name, c, four[c]))
            elif name in m59img.RECIPES or name == "original":
                self.assertEqual(four, cylfuel.idle_of(name), (s["cap"], name))
            self.assertGreaterEqual(s["min"], cylfuel.MIN_STOP_S / 60.0 - 0.05)
            self.assertGreaterEqual(s["oil"], 85.0)
            self.assertAlmostEqual(sum(s[f"d{c}"] for c in CYL), 0.0, delta=0.03)
            for c in CYL:
                self.assertLess(s[f"w{c}"], s["n"])

    def test_it_is_as_the_tool_writes_it(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.csv")
            cylfuel.save_stops(self.stops, path)
            with open(path, encoding="utf-8") as a, \
                    open(cylfuel.MODEL_CSV, encoding="utf-8") as b:
                self.assertEqual(a.read(), b.read())

    def test_more_fuel_lifts_a_cylinder_and_spares_it_weak_strokes(self):
        model = cylfuel.fit(self.stops)
        for c in CYL:
            self.assertGreater(model["slope"][c], 2 * model["slope_se"][c], c)
            self.assertGreater(model["fall"][c], 2 * model["fall_se"][c], c)


class TheCommand(OnTheImage):
    NAME = "try-tel4"

    def setUp(self):
        super().setUp()
        cylfuel.save_stops(made_up_stops()[0])

    def test_show_reads_a_file_and_a_recipe(self):
        code, out, _ = self.run_cli("show", self.path)
        self.assertEqual(code, 0)
        self.assertIn("mask 05 and one map", out)
        self.assertRegex(out, r"byte \(128 = 1.0\)\s+130\s+128\s+128\s+130")
        code, out, _ = self.run_cli("show", self.path, "--recipe", BASE, "--maps")
        self.assertIn("mask 06 and one map", out)
        self.assertRegex(out, r"after the lambda loop\s+-2.3 %\s+-2.3 %\s+\+2.3 %")
        self.assertIn("1/4 +0.0 %, 2/3 +0.0 %", out)
        self.assertIn("cylinder 2:", out)
        code, _, err = self.run_cli("show", self.path, "--recipe", "nothing")
        self.assertEqual((code, "no recipe" in err), (1, True))

    def test_recipe_prints_and_keeps_nothing_until_told(self):
        argv = ("recipe", self.NAME, self.path, "--from", BASE,
                "--idle", "1=130", "3=+2")
        code, out, _ = self.run_cli(*argv)
        self.assertEqual(code, 0)
        self.assertIn("32 cells apart", out)
        self.assertRegex(out, r"byte\s+128>130\s+128>128\s+134>136\s+134>134")
        self.assertIn("(verify: OK)", out)
        self.assertIn("not stored", out)
        self.assertFalse(os.path.exists(self.store))
        code, _, err = self.run_cli(*argv, "--write")
        self.assertEqual((code, "--write needs --why" in err), (1, True))
        code, out, _ = self.run_cli(*argv, "--write", "--why", "a test")
        self.assertEqual(code, 0)
        self.assertIn("stored in cyl_recipes.json", out)
        self.assertIn(self.NAME, m59img.RECIPES)
        code, out, _ = self.run_cli("show", self.path, "--recipe", self.NAME)
        self.assertIn("a map for each cylinder", out)
        self.assertRegex(out, r"byte \(128 = 1.0\)\s+130\s+128\s+136\s+134")
        code, out, _ = self.run_cli("predict", "--from", BASE,
                                    "--recipe", self.NAME)
        self.assertEqual(code, 0)
        self.assertRegex(out, r"byte\s+128>130\s+128>128\s+134>136")

    def test_recipe_refuses_what_changes_nothing_or_is_out_of_bounds(self):
        for extra, why in ((), "nothing given"), (("--idle", "3=150"), "--beyond"):
            code, _, err = self.run_cli("recipe", self.NAME, self.path,
                                        "--from", BASE, *extra)
            self.assertEqual(code, 1, extra)
            self.assertIn(why, err)
        code, out, _ = self.run_cli("recipe", self.NAME, self.path, "--from",
                                    BASE, "--idle", "3=150", "--beyond")
        self.assertEqual(code, 0)
        self.assertIn("outside what the stops hold", out)

    def test_code_prints_the_loop_and_runs_it(self):
        code, out, _ = self.run_cli("code")
        self.assertEqual(code, 0)
        self.assertIn("LCALL 03CCC", out)
        code, _, err = self.run_cli("code", "--recipe", BASE)
        self.assertEqual((code, "--recipe needs --image" in err), (1, True))
        code, _, err = self.run_cli("code", "--image", self.path)
        self.assertEqual(code, 1)       # the synthetic image holds no routine
        self.assertIn("did not run at the desk", err)

    def test_model_predict_and_suggest_read_the_table(self):
        code, out, _ = self.run_cli("model")
        self.assertEqual(code, 0)
        self.assertIn("the fit on 10 warm stops", out)
        code, out, _ = self.run_cli("predict", "--from", BASE,
                                    "--idle", "1=+2", "3=136")
        self.assertEqual(code, 0)
        self.assertIn("read from the 3 stops", out)
        self.assertRegex(out, r"fuel after the loop, %\s+-2.3>-1.5\s+-2.3>-3.0\s+\+2.3>\+3.0")
        code, out, _ = self.run_cli("predict", "--idle", "1=+2")
        self.assertEqual(code, 0)           # from the newest stop's bytes
        self.assertIn("read from the 2 stops on image9's four bytes", out)
        self.assertRegex(out, r"byte\s+130>132\s+128>128")
        code, _, err = self.run_cli("predict", "--from", BASE)
        self.assertEqual((code, "give --recipe NAME or --idle" in err), (1, True))
        code, out, _ = self.run_cli("suggest", "--from", BASE, "--steps", "1",
                                    "--level", "9")
        self.assertEqual(code, 0)
        self.assertIn("128/128/134/134", out)
        self.assertIn("< " + BASE, out)


if __name__ == "__main__":
    unittest.main()
