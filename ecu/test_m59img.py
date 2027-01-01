"""Tests for m59img.py on a synthetic image (no VW software in the repository).

The synthetic image carries the two idle-ignition tables at the real
addresses with the real axes, an erased balance block and an ident; the
SHA-256 guard is pointed at it for the duration of each test.
"""

import hashlib
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59img  # noqa: E402
from m96asm import Asm  # noqa: E402


def axis_bytes(t, sums):
    """An axis as the image stores it, from the running sums of its steps
    (the image's own bytes for the two tables, written that way here)."""
    inc = [sums[0]] + [b - a for a, b in zip(sums, sums[1:])]
    return bytes([t, len(sums)] + inc)


def axis_points(t, pts):
    """An axis as the image stores it, from its points: the steps between
    them, and a last byte that fills the sum up to 256 less the first."""
    return bytes([t, len(pts)] + [b - a for a, b in zip(pts, pts[1:])]
                 + [256 - pts[-1]])


# A made-up throttle model, 16 x 16: no figure of the ECU's own but the
# five columns the fit names. Rows rise with the throttle, as the map does.
THR_ROWS = [19, 25, 40, 50, 60, 70, 80, 90, 100, 110, 125, 140, 160, 180, 200, 220]
THR_COLS = [5, 15, 25, 35, 46, 58, 69, 81, 92, 105, 120, 135, 150, 165, 180, 195]
THR_DATA = [[min(250, 20 + i + c * (30 + 2 * i) // 40) for c in THR_COLS]
            for i in range(16)]


#: A stand-in of the routine round the fuel cut's ten bytes
#: (`sparkmap.CUT_START` to `CUT_END`; README, *The overrun's fuel cut*).
CUT_STAND_IN = {
    0x2154C: bytes.fromhex("389811"          # JBS 98,0 -> 21560: the cut is on
                           "3B8A0E"          # JBS 8A,3 -> 21560: the other rule
                           "9B0182D3A4"      # CMPB A4,D382[00]
                           "D162"            # JNH 215BB: too slow, nothing armed
                           "2019"),          # SJMP 21574
    0x21560: bytes.fromhex("211E"),          # SJMP 21680
    0x2157E: bytes.fromhex("910889"          # ORB 89,#08: armed
                           "20FD"),          # SJMP 21680
    0x215BB: bytes.fromhex("71F789"          # ANDB 89,#F7: nothing armed
                           "B30183D3D0"      # LDB D0,D383[00]: the wait whole
                           "20BB"),          # SJMP 21680
}


def cap_stand_in():
    """The load cap's routine in this project's own few instructions, none
    of the ECU's: the map's cell of the row and column at or under the
    engine speed `A4` and the plate `B9` (nothing between two points), a
    load x 100 in register F0 where the ECU's own stores it."""
    a = Asm(0x1E3C3 % 0x4000 + 0xC000)
    a.clr(0xF6)
    for k in range(1, 8):
        a.cmpb_imm(0xA4, m59img.CAP_RPM[k] // m59img.RPM_PER_UNIT)
        a.jnc("row")
        a.add_imm(0xF6, 8)
    a.label("row")
    for p in m59img.CAP_PLATE_POINTS[1:]:
        a.cmpb_imm(0xB9, p)
        a.jnc("column")
        a.incb(0xF6)
    a.label("column")
    a.ldb_idx(0xF0, min(m59img.CAP_MAPS.values()), 0xF6)
    a.mulub_imm(0xF0, 0xF0, 100)
    a.sjmp("end")
    a.code += b"\xfd" * (0x1E446 - 0x1E3C3 - len(a.code))
    a.label("end")
    return a.finish()


CAP_STAND_IN = cap_stand_in()


def synthetic():
    img = bytearray(b"\x5a" * m59img.SIZE)
    img[0:0x200] = b"\xff" * 0x200          # as NefMoto fills them
    img[0x400:0x500] = b"\xff" * 0x100
    lo, hi = m59img.BALANCE
    img[lo:hi] = b"\xff" * (hi - lo)
    # 0x0B850: rows 600..4000 rpm, columns load; data 7 x 4
    t1 = (axis_bytes(164, [4, 9, 17, 30, 60, 85, 241])
          + axis_bytes(166, [8, 14, 22, 234]))
    d1 = [40] * 4 + [39] * 12 + [43, 45, 46, 47, 46, 51, 53, 54,
                                 46, 53, 57, 58]
    img[0x0B850:0x0B850 + len(t1)] = t1
    img[0x0B85F:0x0B85F + 28] = bytes(d1)
    t2 = (axis_bytes(164, [3, 9, 17, 19, 23, 25, 241])
          + axis_bytes(166, [18, 34, 50, 216]))
    d2 = ([40] * 4 + [39] * 12 + [38, 37, 36, 35, 24, 36, 35, 34,
                                  21, 35, 34, 33])
    img[0x0B87B:0x0B87B + len(t2)] = t2
    img[0x0B88A:0x0B88A + 28] = bytes(d2)
    # the four idle-speed curves: coolant axis -30/0/20/85 degC, 1170..780
    curve = bytes([155, 4, 40, 27, 86, 79, 117, 95, 82, 78])
    for o in m59img.IDLE_CURVES:
        img[o:o + 10] = curve
    # the per-cylinder fuel factor: its mask, its map's axes and two
    # lowest rows (the four rows above them made up, odd bytes among
    # them), the branch of code a map for each cylinder replaces, and
    # erased flash where the other three maps go
    img[m59img.CYL_MASK] = 0x05
    head = (axis_points(164, [r // m59img.RPM_PER_UNIT
                              for r in m59img.CYL_FUEL_RPM])
            + axis_points(166, list(m59img.CYL_FUEL_LOAD)))
    assert m59img.FUEL_MAP + len(head) == m59img.FUEL_MAP_DATA
    img[m59img.FUEL_MAP:m59img.FUEL_MAP_DATA] = head
    img[m59img.FUEL_MAP_DATA:m59img.FUEL_MAP_DATA + 48] = bytes(
        [130, 129, 128, 128, 128, 128, 128, 128,
         130, 130, 130, 129, 129, 129, 128, 128]
        + [129 + (3 * i + j) % 5 for i in range(4) for j in range(8)])
    for a, (old, _) in m59img.CYL_FUEL_CODE.items():
        img[a] = old
    lo, hi = m59img.CYL_FUEL_FLASH
    img[lo:hi] = b"\xff" * (hi - lo)
    # the lambda controller's gain maps: the first rows of their data
    img[m59img.LAMBDA_RAMP_DATA:m59img.LAMBDA_RAMP_DATA + 8] = bytes(
        [11, 11, 18, 18, 18, 18, 18, 18])
    img[m59img.LAMBDA_JUMP_DATA:m59img.LAMBDA_JUMP_DATA + 8] = bytes(
        [35, 35, 51, 51, 51, 51, 51, 51])
    # misfire detection's load gate: the two cells of the idle
    img[m59img.MISFIRE_GATE_DATA:m59img.MISFIRE_GATE_DATA + 8] = bytes(
        [30, 32, 31, 31, 32, 38, 47, 58])
    # the main spark map's full-throttle corner: the cells a recipe moves
    for a, (old, _) in m59img.WOT_CELLS.items():
        img[a] = old
    # the throttle model's twins
    for o, data in m59img.THROTTLE_MODELS.items():
        ax = axis_points(164, THR_ROWS) + axis_points(170, THR_COLS)
        img[o:o + len(ax)] = ax
        assert o + len(ax) == data
        img[data:data + 256] = bytes(v for row in THR_DATA for v in row)
    # the altitude factor: the window's lower limit, the overrun's steps
    # and the reset value's high byte
    for a, (old, _) in m59img.ALTITUDE_HOLD.items():
        img[a] = old
    # the frames of the ECU's own figures: the two calls and the jump
    # they turn, and erased flash where their code goes
    for code in (m59img.TELEMETRY3_CODE, m59img.TELEMETRY4_CODE,
                 m59img.TELEMETRY5_CODE, m59img.TELEMETRY6_CODE,
                 m59img.TELEMETRY7_CODE, m59img.TELEMETRY8_CODE,
                 m59img.TELEMETRY8T_CODE):
        for a, (old, _) in code.items():
            img[a] = old
    # the overrun's fuel cut: the factory's ten bytes where a recipe's
    # `cut_load` turns them, in a stand-in of the routine round them --
    # this project's own few instructions, none of the ECU's: no cut
    # armed with the cut on, with register 8A bit 3 set or with the
    # engine at the speed `D382` or under; armed is register 89 bit 3,
    # not armed clears it and loads the wait
    for at, code in CUT_STAND_IN.items():
        img[at:at + len(code)] = code
    a = m59img.CUT_AT
    img[a:a + len(m59img.CUT_OLD)] = m59img.CUT_OLD
    # the load cap's map, twice: its two axes, made-up loads that fall off
    # in the last row, and a stand-in of the routine that reads it
    head = (axis_points(164, [r // m59img.RPM_PER_UNIT for r in m59img.CAP_RPM])
            + axis_points(185, list(m59img.CAP_PLATE_POINTS)))
    for at, data in m59img.CAP_MAPS.items():
        assert at + len(head) == data
        img[at:data] = head
        img[data:data + 64] = bytes(
            (100 if i == 7 else 120 if (i, j) == (6, 0) else 130 + i) + j
            for i in range(8) for j in range(8))
    img[0x1E3C3:0x1E3C3 + len(CAP_STAND_IN)] = CAP_STAND_IN
    lo, hi = m59img.FUELSEL_ROWS            # `...-tel5`'s table of rows
    img[lo:hi] = b"\xff" * (hi - lo)
    a = m59img.TEL6_DATA_AT                 # `...-tel6`'s release
    img[a:a + 3] = b"\xff" * 3
    a = m59img.TEL8_DATA_AT                 # `...-tel8`'s limits
    img[a:a + 3] = b"\xff" * 3
    a = m59img.TEL8_TARGET_AT               # the trim's targets
    img[a:a + 8] = b"\xff" * 8
    # the spark's intake-air map: its two axes at their real address, the
    # neutral 30 in the rows that hold it, a made-up fall with the air
    # in the others
    head = (axis_points(164, [r // m59img.RPM_PER_UNIT for r in m59img.AIR_SPARK_RPM])
            + axis_points(154, [round((c + 48) / 0.75) for c in m59img.AIR_SPARK_POINTS]))
    assert m59img.AIR_SPARK_MAP + len(head) == m59img.AIR_SPARK_DATA
    img[m59img.AIR_SPARK_MAP:m59img.AIR_SPARK_DATA] = head
    for i in range(8):
        for j in range(8):
            img[m59img.AIR_SPARK_DATA + 8 * i + j] = (
                30 if i in (0, 1, 7) else 30 - max(0, j - 2) * (7 - i) // 2)
    ident = (b"06A906018EJ 2.0l R4/2V  MOTR HS V040261206327"
             b"1037352075/M5.92/")
    img[m59img.IDENT[0]:m59img.IDENT[0] + len(ident)] = ident
    s = m59img.m59_sum(img)
    img[0xBF00:0xBF02] = s.to_bytes(2, "big")
    return bytes(img)


class StageZ(unittest.TestCase):
    def setUp(self):
        self.orig = synthetic()
        p = mock.patch.object(m59img, "ORIGINAL_SHA256",
                              hashlib.sha256(self.orig).hexdigest())
        p.start()
        self.addCleanup(p.stop)

    def test_the_fuel_cuts_wait_by_gear(self):
        """Release 21: 2nd to 4th wait as the factory has 5th, the two warm columns alone."""
        got = m59img.cut_wait_cells({"2": [60, 40], "4": [50, 40]})
        self.assertEqual(got, {0xAE01: (60, 40), 0xAE02: (60, 40), 0xAE0B: (50, 40), 0xAE0C: (50, 40)})
        for bad in ({}, {"0": [60, 40]}, {"3": [50, 40]}, {"3": [60, 30]}, {"3": [60, 70]}, {"5": [40, 20]}):
            with self.assertRaises(ValueError):
                m59img.cut_wait_cells(bad)

    def test_keeps_every_sum(self):
        for steps in (1, 4, 8, 10):
            img, changes = m59img.stagez(self.orig, steps)
            self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                             m59img.byte_sum(self.orig) & 0xFFFF)
            self.assertEqual(m59img.m59_sum(img), m59img.stored_sum(img))
            self.assertEqual(m59img.stored_sum(img),
                             m59img.stored_sum(self.orig))
            self.assertEqual(m59img.verify(self.orig, img, steps), [])

    def test_lowers_only_the_idle_rows(self):
        img, changes = m59img.stagez(self.orig, 4)
        # 0x0B87B: rows up to 1520 rpm (6 rows), 0x0B850: up to 1280 (4)
        self.assertEqual(len(changes), 6 * 4 + 4 * 4)
        self.assertTrue(all(old - new == 4 for _, old, new in changes))
        _, _, _, rows = m59img.table(img, 0x0B87B)
        self.assertEqual(rows[3], [35] * 4)        # 1280 rpm: 39 -> 35
        self.assertEqual(rows[6], [21, 35, 34, 33])  # 1600 rpm untouched
        _, _, _, rows = m59img.table(img, 0x0B850)
        self.assertEqual(rows[4], [43, 45, 46, 47])  # 1800 rpm untouched

    def test_keeps_the_shape_above_the_target(self):
        # the spark above the target never exceeds the spark at it
        img, _ = m59img.stagez(self.orig, 8)
        _, _, _, rows = m59img.table(img, 0x0B87B)
        for j in range(4):
            self.assertLessEqual(rows[4][j], rows[3][j])
            self.assertLessEqual(rows[5][j], rows[4][j])

    def test_advance_raises_the_same_cells_and_keeps_every_sum(self):
        img, changes = m59img.stagez(self.orig, -4)
        self.assertEqual(len(changes), 6 * 4 + 4 * 4)
        self.assertTrue(all(new - old == 4 for _, old, new in changes))
        _, _, _, rows = m59img.table(img, 0x0B87B)
        self.assertEqual(rows[3], [43] * 4)        # 1280 rpm: 39 -> 43
        self.assertEqual(rows[6], [21, 35, 34, 33])  # 1600 rpm untouched
        _, _, _, rows = m59img.table(img, 0x0B850)
        self.assertEqual(rows[3], [43] * 4)        # 1280 rpm: 39 -> 43
        self.assertEqual(rows[4], [43, 45, 46, 47])  # 1800 rpm untouched
        lo, hi = m59img.BALANCE
        # the raise is taken out of the 0xFF block exactly, not 65536 less it
        self.assertEqual(sum(0xFF - b for b in img[lo:hi]), 40 * 4)
        self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                         m59img.byte_sum(self.orig) & 0xFFFF)
        self.assertEqual(m59img.verify(self.orig, img, -4), [])
        self.assertTrue(m59img.verify(self.orig, img, 4))

    def test_advance_keeps_less_spark_above_the_target(self):
        # an overshoot still meets less spark than the target row
        img, _ = m59img.stagez(self.orig, -4)
        _, _, _, rows = m59img.table(img, 0x0B87B)
        for j in range(4):
            self.assertLessEqual(rows[4][j], rows[3][j])

    def test_cli_writes_a_verified_advance_file(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "orig.bin")
            out = os.path.join(d, "a.bin")
            with open(src, "wb") as f:
                f.write(self.orig)
            with mock.patch("sys.stdout"):
                self.assertEqual(
                    m59img.main(["stagez", src, out, "--advance"]), 0)
                self.assertEqual(
                    m59img.main(["verify", src, out, "--advance"]), 0)
                self.assertEqual(m59img.main(["verify", src, out]), 1)

    def test_idle_only_keeps_the_rows_under_800_rpm(self):
        for steps in (8, -4, -8):
            img, changes = m59img.stagez(self.orig, steps, idle_only=True)
            # 0x0B87B: 960/1280/1360/1520 (4 rows), 0x0B850: 960/1280 (2)
            self.assertEqual(len(changes), 4 * 4 + 2 * 4)
            for ax in (0x0B87B, 0x0B850):
                _, _, _, o = m59img.table(self.orig, ax)
                _, _, _, n = m59img.table(img, ax)
                self.assertEqual(n[0], o[0])
                self.assertEqual(n[1], o[1])
            self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                             m59img.byte_sum(self.orig) & 0xFFFF)
            self.assertEqual(
                m59img.verify(self.orig, img, steps, idle_only=True), [])
            self.assertTrue(m59img.verify(self.orig, img, steps))

    def test_cli_idle_only(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "orig.bin")
            out = os.path.join(d, "i.bin")
            with open(src, "wb") as f:
                f.write(self.orig)
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(
                    ["stagez", src, out, "--steps", "8", "--idle-only"]), 0)
                self.assertEqual(m59img.main(
                    ["verify", src, out, "--steps", "8", "--idle-only"]), 0)
                self.assertEqual(m59img.main(
                    ["verify", src, out, "--steps", "8"]), 1)

    def test_refuses_anything_but_the_original(self):
        other = bytearray(self.orig)
        other[0x100] ^= 1
        with self.assertRaises(ValueError):
            m59img.stagez(bytes(other), 4)
        with self.assertRaises(ValueError):
            m59img.stagez(self.orig, 0)
        with self.assertRaises(ValueError):
            m59img.stagez(self.orig, -11)

    def test_verify_catches_a_stray_byte_and_a_wrong_step(self):
        img, _ = m59img.stagez(self.orig, 4)
        bad = bytearray(img)
        bad[0x9C10] ^= 0x10
        self.assertTrue(m59img.verify(self.orig, bytes(bad), 4))
        self.assertTrue(m59img.verify(self.orig, img, 5))
        self.assertTrue(m59img.verify(self.orig, self.orig, 4))

    def test_cli_writes_a_verified_file(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "orig.bin")
            out = os.path.join(d, "z.bin")
            with open(src, "wb") as f:
                f.write(self.orig)
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(["stagez", src, out]), 0)
                self.assertEqual(m59img.main(["verify", src, out]), 0)


class Shaped(unittest.TestCase):
    """The shaped images, `m59img.RECIPES`."""

    def setUp(self):
        self.orig = synthetic()
        p = mock.patch.object(m59img, "ORIGINAL_SHA256",
                              hashlib.sha256(self.orig).hexdigest())
        p.start()
        self.addCleanup(p.stop)

    def sums_kept(self, img):
        self.assertEqual(m59img.byte_sum(img) & 0xFFFF,
                         m59img.byte_sum(self.orig) & 0xFFFF)
        self.assertEqual(m59img.m59_sum(img), m59img.stored_sum(self.orig))
        self.assertEqual(m59img.nefmoto_prepare(img), img)

    def rows(self, img):
        return m59img.table(img, 0x0B850)[3]

    def test_steep_tilts_0x0B850_alone(self):
        img, changes = m59img.shaped(self.orig, "steep")
        rows = self.rows(img)
        self.assertEqual([r[0] for r in rows[:4]], [48, 39, 27, 27])
        self.assertEqual(rows[4:], self.rows(self.orig)[4:])
        self.assertEqual(m59img.table(img, 0x0B87B)[3],
                         m59img.table(self.orig, 0x0B87B)[3])
        self.assertEqual(len(changes), 12)
        self.sums_kept(img)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe="steep"),
                         [])

    def test_idle860_moves_the_curve_and_the_tilt(self):
        img, _ = m59img.shaped(self.orig, "idle860-steep")
        self.assertEqual([r[0] for r in self.rows(img)[:4]], [53, 44, 32, 27])
        for o in m59img.IDLE_CURVES:
            self.assertEqual(list(img[o + 6:o + 10]), [117, 95, 86, 86])
        self.sums_kept(img)
        # steep.bin's spark at 780 rpm is idle860-steep's at 860 (+-0.5)
        st, _ = m59img.shaped(self.orig, "steep")
        def at(rows, rpm):
            return rows[1][0] + (rows[2][0] - rows[1][0]) * (rpm - 760) / 200
        self.assertAlmostEqual(at(self.rows(st), 780),
                               at(self.rows(img), 860), delta=0.5)

    def test_idle860_on_stage_z_10(self):
        img, changes = m59img.shaped(self.orig, "idle860-z10")
        z10, _ = m59img.stagez(self.orig, 10)
        for ax, data, nr, nc, top in m59img.IGN_TABLES:
            self.assertEqual(img[data:data + nr * nc],
                             z10[data:data + nr * nc])
        self.assertEqual(len(changes), 48)
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="idle860-z10"), [])

    def test_fuel3_gives_cylinder_3_alone_the_factor(self):
        img, changes = m59img.shaped(self.orig, "fuel3")
        self.assertEqual(len(changes), 17)
        self.assertEqual(img[m59img.CYL_MASK], 0x02)
        d = m59img.FUEL_MAP_DATA
        self.assertEqual(set(img[d:d + 16]), {148})
        self.assertEqual(img[d + 16:d + 48], self.orig[d + 16:d + 48])
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe="fuel3"), [])
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe="steep"))

    def test_fuel13_and_fuel34_move_the_factor_and_keep_its_sum(self):
        # plan.md Part 2 at 27bb6c3, *`fuel13`*, *`fuel34`*, *`fuel134`*: the masks
        # 03 (1 and 3), 06 (3 and 4) and 07 (1, 3 and 4), 138 at 800 and
        # 1,000 rpm; the two-cylinder ones sum to 532 as fuel3 (148 + 3 x
        # 128), fuel134 to 542
        d = m59img.FUEL_MAP_DATA
        for recipe, mask in (("fuel13", 0x03), ("fuel34", 0x06),
                             ("fuel134", 0x07)):
            img, changes = m59img.shaped(self.orig, recipe)
            self.assertEqual(len(changes), 17, recipe)
            self.assertEqual(img[m59img.CYL_MASK], mask)
            self.assertEqual(set(img[d:d + 16]), {138})
            self.assertEqual(img[d + 16:d + 48], self.orig[d + 16:d + 48])
            self.sums_kept(img)
            fed = bin(mask).count("1")
            self.assertEqual(fed * 138 + (4 - fed) * 128,
                             {2: 148 + 3 * 128, 3: 542}[fed])
            self.assertEqual(m59img.verify(self.orig, img, 0, recipe=recipe),
                             [])
            # an even value: the code keeps 2 x floor(m / 2)
            self.assertEqual(138 % 2, 0)
        a, _ = m59img.shaped(self.orig, "fuel13")
        b, _ = m59img.shaped(self.orig, "fuel34")
        diff = [i for i in range(len(a)) if a[i] != b[i]]
        # the mask and the byte the sum is balanced in, nothing else
        self.assertIn(m59img.CYL_MASK, diff)
        self.assertLessEqual(len(diff), 2)
        self.assertTrue(m59img.verify(self.orig, a, 0, recipe="fuel34"))

    def test_fuel134b_is_fuel134_at_134(self):
        # plan.md Part 2 at 27bb6c3, *The choice after `fuel134`*: the same mask 07,
        # the 800 and 1,000 rpm rows at 134 (even, so it runs as written);
        # the sum 3 x 134 + 128 = 530
        d = m59img.FUEL_MAP_DATA
        img, changes = m59img.shaped(self.orig, "fuel134b")
        self.assertEqual(len(changes), 17)
        self.assertEqual(img[m59img.CYL_MASK], 0x07)
        self.assertEqual(set(img[d:d + 16]), {134})
        self.assertEqual(img[d + 16:d + 48], self.orig[d + 16:d + 48])
        self.sums_kept(img)
        self.assertEqual(3 * 134 + 128, 530)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe="fuel134b"),
                         [])
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe="fuel134"))

    def test_fuel134_adv4_is_fuel134_and_advance_4_together(self):
        # plan.md Part 1, *Next*: fuel134's 17 cells and the 40 spark
        # cells `stagez --steps 4 --advance` raises, nothing else
        img, changes = m59img.shaped(self.orig, "fuel134-adv4")
        self.assertEqual(len(changes), 17 + 40)
        fuel, _ = m59img.shaped(self.orig, "fuel134")
        adv, _ = m59img.stagez(self.orig, -4)
        for ax, data, nr, nc, top in m59img.IGN_TABLES:
            self.assertEqual(img[data:data + nr * nc],
                             adv[data:data + nr * nc])
        d = m59img.FUEL_MAP_DATA
        self.assertEqual(img[d:d + 48], fuel[d:d + 48])
        self.assertEqual(img[m59img.CYL_MASK], 0x07)
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv4"), [])
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe="fuel134"))
        self.assertTrue(m59img.verify(self.orig, fuel, 0,
                                      recipe="fuel134-adv4"))

    def test_fuel134_adv8_is_fuel134_and_advance_8_together(self):
        # plan.md Part 1, *Next*: fuel134's 17 cells and the 40 spark
        # cells `stagez --steps 8 --advance` raises (`72`'s), nothing else
        img, changes = m59img.shaped(self.orig, "fuel134-adv8")
        self.assertEqual(len(changes), 17 + 40)
        adv, _ = m59img.stagez(self.orig, -8)
        for ax, data, nr, nc, top in m59img.IGN_TABLES:
            self.assertEqual(img[data:data + nr * nc],
                             adv[data:data + nr * nc])
        fuel, _ = m59img.shaped(self.orig, "fuel134")
        d = m59img.FUEL_MAP_DATA
        self.assertEqual(img[d:d + 48], fuel[d:d + 48])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8"), [])
        self.assertTrue(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv4"))

    def test_the_swing_image_is_adv8_and_four_gain_cells(self):
        # plan.md Part 1, *Next*: fuel134-adv8's 57 cells and the two
        # cells of each gain map the warm idle runs between, nothing else
        img, changes = m59img.shaped(self.orig, "fuel134-adv8-swing")
        self.assertEqual(len(changes), 17 + 40 + 4)
        adv8, _ = m59img.shaped(self.orig, "fuel134-adv8")
        r, j = m59img.LAMBDA_RAMP_DATA, m59img.LAMBDA_JUMP_DATA
        self.assertEqual(list(img[r:r + 8]), [8, 8, 18, 18, 18, 18, 18, 18])
        self.assertEqual(list(img[j:j + 8]), [28, 28, 51, 51, 51, 51, 51, 51])
        differ = [a for a in range(len(img)) if img[a] != adv8[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, [r, r + 1, j, j + 1])
        # what acts is 2 x floor(raw / 2): 8 and 28 where 10 and 34 did
        self.assertEqual([2 * (v // 2) for v in (11, 8, 35, 28)],
                         [10, 8, 34, 28])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8-swing"), [])
        self.assertTrue(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8"))
        self.assertTrue(
            m59img.verify(self.orig, adv8, 0, recipe="fuel134-adv8-swing"))

    def test_the_larger_swing_step_is_the_same_four_cells(self):
        # plan.md Part 2 at 27bb6c3, *A larger step, asked*: 6 / 20 where the first
        # recipe has 8 / 28, the jump over the ramp kept near the hold
        img, changes = m59img.shaped(self.orig, "fuel134-adv8-swing6")
        self.assertEqual(len(changes), 17 + 40 + 4)
        swing, _ = m59img.shaped(self.orig, "fuel134-adv8-swing")
        r, j = m59img.LAMBDA_RAMP_DATA, m59img.LAMBDA_JUMP_DATA
        self.assertEqual(list(img[r:r + 3]), [6, 6, 18])
        self.assertEqual(list(img[j:j + 3]), [20, 20, 51])
        differ = [a for a in range(len(img)) if img[a] != swing[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, [r, r + 1, j, j + 1])
        # updates of ramp that one jump equals: the factory's, each recipe's
        self.assertEqual([16 * p // i for i, p in ((10, 34), (8, 28), (6, 20))],
                         [54, 56, 53])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8-swing6"), [])
        self.assertTrue(
            m59img.verify(self.orig, img, 0, recipe="fuel134-adv8-swing"))

    def test_the_swing_image_refuses_other_gain_cells(self):
        other = bytearray(self.orig)
        other[m59img.LAMBDA_RAMP_DATA] = 12
        with mock.patch.object(m59img, "ORIGINAL_SHA256",
                               hashlib.sha256(bytes(other)).hexdigest()):
            with self.assertRaises(ValueError):
                m59img.shaped(bytes(other), "fuel134-adv8-swing")

    def test_remap_rows_reads_a_column_off_its_own_row(self):
        cols, rows = [0, 10, 20, 40], [[0, 100, 200, 240], [5, 5, 5, 5]]
        out = m59img.remap_rows(cols, rows, {20: 15, 10: 4})
        self.assertEqual(out[0], [0, 40, 150, 240])     # from the old row,
        self.assertEqual(out[1], [5, 5, 5, 5])          # not from each other
        self.assertEqual(m59img.remap_rows(cols, rows, {20: 99})[0][2], 240)
        self.assertEqual(m59img.remap_rows([0, 3], [[0, 10]], {3: 1})[0][1], 3)
        self.assertEqual(m59img.remap_rows([0, 2], [[0, 1]], {2: 1})[0][1], 1)  # half up
        with self.assertRaises(ValueError):
            m59img.remap_rows(cols, rows, {30: 15})
        self.assertEqual(rows[0], [0, 100, 200, 240])   # the input is kept

    def test_the_throttle_fit_moves_five_columns_of_both_twins(self):
        # plan.md Part 2 at 27bb6c3, *The throttle model's fit*: on each image the
        # swing's cells may go with, the model's remapped columns and
        # nothing else; both twins alike
        n = m59img.THROTTLE_SIZE
        js = [THR_COLS.index(c) for c in m59img.THROTTLE_REMAP]
        for kept in ("fuel134-adv8", "fuel134-adv8-swing", "fuel134-adv8-swing6"):
            base, _ = m59img.shaped(self.orig, kept)
            img, _ = m59img.shaped(self.orig, kept + "-throttle")
            differ = {a for a in range(len(img)) if img[a] != base[a]
                      and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]}
            want = m59img.remap_rows(THR_COLS, THR_DATA, m59img.THROTTLE_REMAP)
            for data in m59img.THROTTLE_MODELS.values():
                got = [list(img[data + i * n:data + (i + 1) * n]) for i in range(n)]
                self.assertEqual(got, want)
            self.assertTrue(differ)
            self.assertTrue(differ <= {data + i * n + j for i in range(n) for j in js
                                       for data in m59img.THROTTLE_MODELS.values()})
            # the body lets in less air at each of the five: no cell rises
            self.assertTrue(all(w <= o for wr, orow in zip(want, THR_DATA)
                                for w, o in zip(wr, orow)))
            self.sums_kept(img)
            self.assertEqual(
                m59img.verify(self.orig, img, 0, recipe=kept + "-throttle"), [])
            self.assertTrue(m59img.verify(self.orig, img, 0, recipe=kept))
            self.assertTrue(
                m59img.verify(self.orig, base, 0, recipe=kept + "-throttle"))

    def test_the_gate_is_two_cells_on_the_image_the_car_runs(self):
        # plan.md Part 1, *Next*: 30 and 32 -> 26 at 800
        # and 1,000 rpm, the curve's other six speeds as they were
        base, _ = m59img.shaped(self.orig, "fuel134-adv8-swing6-throttle")
        name = "fuel134-adv8-swing6-throttle-gate"
        img, _ = m59img.shaped(self.orig, name)
        g = m59img.MISFIRE_GATE_DATA
        self.assertEqual(list(img[g:g + 8]), [26, 26, 31, 31, 32, 38, 47, 58])
        differ = [a for a in range(len(img)) if img[a] != base[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, [g, g + 1])
        self.sums_kept(img)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe=name), [])
        self.assertTrue(m59img.verify(self.orig, base, 0, recipe=name))

    def test_fuel34b_moves_the_factor_to_3_and_4_at_134(self):
        # plan.md Part 2 at 27bb6c3, *`fuel34b`*: against the image with the gate,
        # the mask 07 -> 06 and the two idle rows 138 -> 134, nothing
        # else; after the loop 3 and 4 +2.3 %, 1 and 2 -2.3 %
        base, _ = m59img.shaped(self.orig, "fuel134-adv8-swing6-throttle-gate")
        name = "fuel34b-adv8-swing6-throttle-gate"
        img, _ = m59img.shaped(self.orig, name)
        d = m59img.FUEL_MAP_DATA
        self.assertEqual(img[m59img.CYL_MASK], 0x06)
        self.assertEqual(set(img[d:d + 16]), {134})
        self.assertEqual(img[d + 16:d + 48], self.orig[d + 16:d + 48])
        differ = [a for a in range(len(img)) if img[a] != base[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, [m59img.CYL_MASK] + list(range(d, d + 16)))
        # an even value, so it runs as written; the split after the loop
        self.assertEqual(134 % 2, 0)
        mean = (2 * 134 + 2 * 128) / 4
        self.assertAlmostEqual(100 * (134 / mean - 1), 2.29, places=2)
        self.assertAlmostEqual(100 * (128 / mean - 1), -2.29, places=2)
        self.sums_kept(img)
        self.assertEqual(m59img.verify(self.orig, img, 0, recipe=name), [])
        self.assertTrue(m59img.verify(self.orig, base, 0, recipe=name))

    def test_wot_moves_nineteen_cells_of_the_spark_map_and_nothing_else(self):
        # plan.md Part 2 at 27bb6c3, *The spark at the top*: rows 4,600-6,520 rpm,
        # each on the columns its pulls read (120-150 to 5,600 rpm,
        # 110-140 above), at most four steps (3 deg), on either fuel
        d = m59img.SPARK_MAP_DATA
        self.assertEqual(len(m59img.WOT_CELLS), 19)
        for kept in ("fuel34b-adv8-swing6-throttle-gate",
                     "fuel134-adv8-swing6-throttle-gate"):
            base, _ = m59img.shaped(self.orig, kept)
            img, _ = m59img.shaped(self.orig, kept + "-wot")
            differ = [a for a in range(len(img)) if img[a] != base[a]
                      and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
            self.assertEqual(differ, sorted(m59img.WOT_CELLS))
            cols = {}
            for a in differ:
                cols.setdefault((a - d) // 16, []).append((a - d) % 16)
            # rows 11-15 are 4,600-6,520 rpm; columns 9-13 load 110-150
            self.assertEqual(cols, {11: [10, 11, 12], 12: [10, 11, 12, 13],
                                    13: [10, 11, 12, 13], 14: [9, 10, 11, 12],
                                    15: [9, 10, 11, 12]})
            steps = [img[a] - base[a] for a in differ]
            self.assertEqual((min(steps), max(steps)), (1, 4))
            self.sums_kept(img)
            self.assertEqual(
                m59img.verify(self.orig, img, 0, recipe=kept + "-wot"), [])
            self.assertTrue(
                m59img.verify(self.orig, base, 0, recipe=kept + "-wot"))

    def test_wot2_caps_the_two_top_rows_and_keeps_the_rest_of_the_corner(self):
        # plan.md Part 2 at 27bb6c3, *The spark at the top*, *`wot2`*: the rows at
        # 6,200 and 6,520 rpm at 68 (29.0 deg) on load 110-140, under
        # the original; the rows to 5,600 rpm as `-wot` has them
        d = m59img.SPARK_MAP_DATA
        kept = "fuel34b-adv8-swing6-throttle-gate"
        base, _ = m59img.shaped(self.orig, kept)
        wot, _ = m59img.shaped(self.orig, kept + "-wot")
        img, _ = m59img.shaped(self.orig, kept + "-wot2")
        differ = [a for a in range(len(img)) if img[a] != base[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        self.assertEqual(differ, sorted(m59img.WOT2_CELLS))
        cols = {}
        for a in differ:
            cols.setdefault((a - d) // 16, []).append((a - d) % 16)
        self.assertEqual(cols, {11: [10, 11, 12], 12: [10, 11, 12, 13],
                                13: [10, 11, 12, 13], 14: [9, 10, 11],
                                15: [9, 10, 11, 12]})
        for a in differ:
            row = (a - d) // 16
            if row >= 14:
                self.assertEqual(img[a], m59img.WOT_CAP)
                self.assertLess(img[a], self.orig[a])
            else:
                self.assertEqual(img[a], wot[a])
        # the cell `-wot` raised at 6,200 rpm and load 140 is the
        # original's again, which is the cap already
        at = d + 16 * 14 + 12
        self.assertEqual((img[at], self.orig[at]), (68, 68))
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe=kept + "-wot2"), [])
        self.assertTrue(
            m59img.verify(self.orig, wot, 0, recipe=kept + "-wot2"))

    def test_wot2_keeps_each_row_falling_with_load(self):
        beside = {4600: (65, 56), 5000: (66, 55), 5600: (69, 56),
                  6200: (78, 68), 6520: (81, 68)}
        for rpm, (loads, olds, steps) in m59img.WOT2_STEPS.items():
            left, right = beside[rpm]
            new = [left] + [o + s for o, s in zip(olds, steps)] + [right]
            self.assertEqual(new, sorted(new, reverse=True), rpm)

    def test_wot3_takes_two_steps_back_at_5000_rpm_and_keeps_wot2s_top(self):
        # plan.md Part 2 at 27bb6c3, *`wot3`*: wot2, and the row at 5,000 rpm at
        # 0 +2 +2 0 on load 120-150 where `-wot` has +2 +4 +4 +2
        d = m59img.SPARK_MAP_DATA
        kept = "fuel34b-adv8-swing6-throttle-gate"
        wot2, _ = m59img.shaped(self.orig, kept + "-wot2")
        img, _ = m59img.shaped(self.orig, kept + "-wot3")
        differ = [a for a in range(len(img)) if img[a] != wot2[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        row = d + 16 * 12
        self.assertEqual(differ, [row + 10, row + 11, row + 12, row + 13])
        self.assertEqual([img[row + c] - self.orig[row + c]
                          for c in (10, 11, 12, 13)], [0, 2, 2, 0])
        self.assertEqual([wot2[row + c] - img[row + c]
                          for c in (10, 11, 12, 13)], [2, 2, 2, 2])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe=kept + "-wot3"), [])
        self.assertTrue(
            m59img.verify(self.orig, wot2, 0, recipe=kept + "-wot3"))

    def test_wot4_puts_the_row_at_5000_rpm_back_and_keeps_the_rest_of_wot3(self):
        # plan.md at 2518fc7, *`wot4` -- why*: wot3 with the row at 5,000 rpm at the
        # original's cells -- its +2 on load 130 and 140 taken out
        d = m59img.SPARK_MAP_DATA
        kept = "fuel34b-adv8-swing6-throttle-gate"
        wot3, _ = m59img.shaped(self.orig, kept + "-wot3")
        img, _ = m59img.shaped(self.orig, kept + "-wot4")
        differ = [a for a in range(len(img)) if img[a] != wot3[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        row = d + 16 * 12
        self.assertEqual(differ, [row + 11, row + 12])
        self.assertEqual([wot3[row + c] - img[row + c] for c in (11, 12)], [2, 2])
        self.assertEqual(bytes(img[row:row + 16]), bytes(self.orig[row:row + 16]))
        self.assertEqual(len(m59img.WOT4_CELLS), len(m59img.WOT3_CELLS) - 2)
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe=kept + "-wot4"), [])
        self.assertTrue(
            m59img.verify(self.orig, wot3, 0, recipe=kept + "-wot4"))

    def test_wot4_tel2_is_wot3_tel2_but_for_those_two_cells(self):
        d = m59img.SPARK_MAP_DATA
        kept = "fuel34b-adv8-swing6-throttle-gate"
        tel3, _ = m59img.shaped(self.orig, kept + "-wot3-tel2")
        tel4, _ = m59img.shaped(self.orig, kept + "-wot4-tel2")
        differ = [a for a in range(len(tel4)) if tel4[a] != tel3[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        row = d + 16 * 12
        self.assertEqual(differ, [row + 11, row + 12])
        self.assertEqual(
            m59img.verify(self.orig, tel4, 0, recipe=kept + "-wot4-tel2"), [])
        self.assertTrue(
            m59img.verify(self.orig, tel3, 0, recipe=kept + "-wot4-tel2"))

    def test_wot3_keeps_each_row_falling_with_load(self):
        beside = {4600: (65, 56), 5600: (69, 56),
                  6200: (78, 68), 6520: (81, 68)}
        for rpm, (loads, olds, steps) in m59img.WOT3_STEPS.items():
            if rpm == 5000:        # load 110 .. 160, the original's beside
                new = [66, 63] + [o + s for o, s in zip(olds, steps)] + [57, 55]
            else:
                left, right = beside[rpm]
                new = [left] + [o + s for o, s in zip(olds, steps)] + [right]
            self.assertEqual(new, sorted(new, reverse=True), rpm)

    def test_wot_keeps_each_row_falling_with_load(self):
        # more load never asks for more spark: each row's new cells
        # between the original's cells either side of them (read off the
        # original, 17/12: the column before the row's first and the one
        # after its last)
        beside = {4600: (65, 56), 5000: (66, 55), 5600: (69, 56),
                  6200: (78, 65), 6520: (81, 68)}
        for rpm, (loads, olds, steps) in m59img.WOT_STEPS.items():
            left, right = beside[rpm]
            new = [left] + [o + s for o, s in zip(olds, steps)] + [right]
            self.assertEqual(new, sorted(new, reverse=True), rpm)
            at = [m59img.SPARK_MAP_LOAD.index(x) for x in loads]
            self.assertEqual(at, list(range(at[0], at[0] + len(at))), rpm)

    def test_wot_stands_where_the_pulls_read_the_map(self):
        # `85`'s pulls by 003's air (plan.md at 27bb6c3, *The spark at the top*):
        # the load `A6` at the middle of each band, and what the corner
        # adds there in steps -- four (3 deg) at 5,000-5,600 rpm on
        # 130-140, about two at 6,200 rpm on 121
        d = m59img.SPARK_MAP_DATA
        img, _ = m59img.shaped(self.orig,
                               "fuel34b-adv8-swing6-throttle-gate-wot")

        def added(rpm, load):
            r = d + 16 * m59img.SPARK_MAP_RPM.index(rpm)
            i = max(k for k, v in enumerate(m59img.SPARK_MAP_LOAD)
                    if v <= load)
            lo, hi = m59img.SPARK_MAP_LOAD[i], m59img.SPARK_MAP_LOAD[i + 1]
            f = (load - lo) / (hi - lo)
            return ((1 - f) * (img[r + i] - self.orig[r + i])
                    + f * (img[r + i + 1] - self.orig[r + i + 1]))

        self.assertEqual(added(5000, 137), 4.0)
        self.assertEqual(added(5600, 132), 4.0)
        self.assertEqual(added(4600, 140), 2.0)
        self.assertAlmostEqual(added(6200, 121), 2.0, places=6)
        self.assertEqual(added(4600, 150), 0.0)
        self.assertEqual(added(4000, 145), 0.0)

    def test_the_throttle_fit_refuses_a_table_that_is_not_the_model(self):
        other = bytearray(self.orig)
        other[0x08E08 + 1] = 15                 # a 15-point row axis
        with mock.patch.object(m59img, "ORIGINAL_SHA256",
                               hashlib.sha256(bytes(other)).hexdigest()):
            with self.assertRaises(ValueError):
                m59img.shaped(bytes(other), "fuel134-adv8-throttle")

    def test_the_held_altitude_factor_is_nine_cells_on_either_image(self):
        # plan.md Part 2 at 27bb6c3, *The throttle model's fit*: no other cell moves
        for kept in ("fuel134-adv8", "fuel134-adv8-swing"):
            base, _ = m59img.shaped(self.orig, kept)
            img, _ = m59img.shaped(self.orig, kept + "-alt")
            differ = [a for a in range(len(img)) if img[a] != base[a]
                      and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
            self.assertEqual(differ, sorted(m59img.ALTITUDE_HOLD))
            # the lower limit above any throttle: the window never opens
            self.assertEqual(list(img[0x08C9F:0x08CA4]), [255] * 5)
            self.assertEqual(int.from_bytes(img[0x06D7E:0x06D80], "little")
                             & 0xFF00, 0x7B00)
            self.sums_kept(img)
            self.assertEqual(
                m59img.verify(self.orig, img, 0, recipe=kept + "-alt"), [])
            self.assertTrue(m59img.verify(self.orig, img, 0, recipe=kept))

    def test_fuel3_refuses_a_mask_it_does_not_know(self):
        other = bytearray(self.orig)
        other[m59img.CYL_MASK] = 0x07
        with mock.patch.object(m59img, "ORIGINAL_SHA256",
                               hashlib.sha256(bytes(other)).hexdigest()):
            with self.assertRaises(ValueError):
                m59img.shaped(bytes(other), "fuel3")

    def test_the_frame_is_code_on_wot3_and_changes_no_cell(self):
        # ecu/README.md, *The ECU's own figures on the bus*: 404 bytes in
        # bank 5's erased flash and two of the main loop's calls
        kept = "fuel34b-adv8-swing6-throttle-gate-wot3"
        base, _ = m59img.shaped(self.orig, kept)
        img, _ = m59img.shaped(self.orig, kept + "-tel")
        lo, hi = m59img.BALANCE
        differ = [a for a in range(len(img)) if img[a] != base[a]
                  and not lo <= a < hi]
        at, n = m59img.TELEMETRY_AT, len(m59img.TELEMETRY_PATCH)
        self.assertEqual((at, n), (0x17910, 404))
        self.assertEqual(differ, [0x140C4, 0x140C5, 0x14481, 0x14482]
                         + list(range(at, at + n)))
        self.assertEqual(img[at:at + n], m59img.TELEMETRY_PATCH)
        self.assertEqual(img[0x140C3:0x140C6], bytes.fromhex("EF4A38"))
        self.assertEqual(img[0x14480:0x14483], bytes.fromhex("EF1036"))
        self.assertEqual(img[at + n], self.orig[at + n])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe=kept + "-tel"), [])
        # each is refused as the other
        self.assertTrue(m59img.verify(self.orig, base, 0, recipe=kept + "-tel"))
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe=kept))

    def test_tel2_is_tel_and_the_running_engines_pass_beside_it(self):
        # ecu/README.md, *The fix*: `...-tel` byte for byte, the jump into
        # the running engine's pass and 376 bytes in bank 6's erased flash
        kept = "fuel34b-adv8-swing6-throttle-gate-wot3"
        tel, _ = m59img.shaped(self.orig, kept + "-tel")
        img, _ = m59img.shaped(self.orig, kept + "-tel2")
        lo, hi = m59img.BALANCE
        differ = [a for a in range(len(img)) if img[a] != tel[a]
                  and not lo <= a < hi]
        at, n = m59img.TELEMETRY2_AT, len(m59img.TELEMETRY2_PATCH)
        self.assertEqual((at, n), (0x1BA90, 376))
        self.assertEqual(differ, [0x022FC, 0x022FD] + list(range(at, at + n)))
        self.assertEqual(img[at:at + n], m59img.TELEMETRY2_PATCH)
        self.assertEqual(img[0x022FB:0x022FE], bytes.fromhex("E792D7"))
        self.assertEqual(img[at + n], self.orig[at + n])
        self.assertEqual(img[at - 1], self.orig[at - 1])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe=kept + "-tel2"), [])
        # each is refused as the other
        self.assertTrue(m59img.verify(self.orig, tel, 0, recipe=kept + "-tel2"))
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe=kept + "-tel"))
        for a in (at + 7, 0x022FC, at + n, 0x022FA, 0x140C4):
            bad = bytearray(img)
            bad[a] ^= 0x01
            self.assertTrue(m59img.verify(self.orig, bytes(bad), 0,
                                          recipe=kept + "-tel2"), hex(a))
        for a in (0x022FB, at + 100):
            other = bytearray(self.orig)
            other[a] ^= 0x10
            with mock.patch.object(m59img, "ORIGINAL_SHA256",
                                   hashlib.sha256(other).hexdigest()):
                with self.assertRaises(ValueError) as e:
                    m59img.shaped(bytes(other), kept + "-tel2")
            self.assertIn(f"0x{a:05X}", str(e.exception))
        blank = bytearray(b"\xff" * m59img.SIZE)
        for a, (_, new) in m59img.TELEMETRY2_CODE.items():
            blank[a] = new
        self.assertEqual(m59img.hole_end(blank), (0x2020, None, None))

    def test_tel3_is_tel2_and_the_second_frame_behind_each_part(self):
        # ecu/README.md, *A second frame, 0x6B1*: `...-tel2` but for one
        # jump's two bytes in each part, 797 bytes of erased flash
        # behind each, and the clearing's 208 behind bank 5's
        kept = "fuel34b-adv8-swing6-throttle-gate-wot3"
        tel2, _ = m59img.shaped(self.orig, kept + "-tel2")
        img, _ = m59img.shaped(self.orig, kept + "-tel3")
        lo, hi = m59img.BALANCE
        differ = [a for a in range(len(img)) if img[a] != tel2[a]
                  and not lo <= a < hi]
        at, n = m59img.TELEMETRY3_AT, len(m59img.TELEMETRY3_PATCH)
        at6 = m59img.TELEMETRY3_PASS_AT
        self.assertEqual((at, at6, n, len(m59img.TELEMETRY3_PASS_PATCH)),
                         (0x17AB0, 0x1BC10, 797, 797))
        clear = m59img.TELEMETRY3_CLEAR_PATCH
        self.assertEqual((m59img.TELEMETRY3_CLEAR_AT, len(clear)), (at + n, 208))
        self.assertEqual(differ, [0x17A91, 0x17A92] + list(range(at, at + n + 208))
                         + [0x1BC06, 0x1BC07] + list(range(at6, at6 + n)))
        self.assertEqual(img[at + n:at + n + 208], clear)
        self.assertEqual(img[at:at + n], m59img.TELEMETRY3_PATCH)
        self.assertEqual(img[at6:at6 + n], m59img.TELEMETRY3_PASS_PATCH)
        self.assertEqual(img[0x17A90:0x17A93], bytes.fromhex("E71D00"))
        self.assertEqual(img[0x1BC05:0x1BC08], bytes.fromhex("E70800"))
        # the three hooks are `...-tel2`'s
        for a in (0x140C3, 0x14480, 0x022FB):
            self.assertEqual(img[a:a + 3], tel2[a:a + 3])
        for a in (at - 1, at + n + 208, at6 - 1, at6 + n):
            self.assertEqual(img[a], self.orig[a])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe=kept + "-tel3"), [])
        # each is refused as the other
        self.assertTrue(m59img.verify(self.orig, tel2, 0, recipe=kept + "-tel3"))
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe=kept + "-tel2"))
        for a in (at + 7, at6 + 600, 0x17A91, 0x1BC07, at + n, 0x022FC):
            bad = bytearray(img)
            bad[a] ^= 0x01
            self.assertTrue(m59img.verify(self.orig, bytes(bad), 0,
                                          recipe=kept + "-tel3"), hex(a))
        for a in (at + 100, at6 + 648):
            other = bytearray(self.orig)
            other[a] ^= 0x10
            with mock.patch.object(m59img, "ORIGINAL_SHA256",
                                   hashlib.sha256(other).hexdigest()):
                with self.assertRaises(ValueError) as e:
                    m59img.shaped(bytes(other), kept + "-tel3")
            self.assertIn(f"0x{a:05X}", str(e.exception))

    def test_tel4_is_tel3_but_for_the_second_frames_spark(self):
        # ecu/README.md, *The idle's spark on the second frame*: the
        # spark's byte filled as VCDS's handler fills 003.4 -- 11 bytes
        # more in each bank, the clearing's code 11 bytes further on;
        # no hook, no jump into the code and no cell of the maps moved
        kept = "fuel34b-adv8-swing6-throttle-gate-wot4"
        tel3, _ = m59img.shaped(self.orig, kept + "-tel3")
        img, _ = m59img.shaped(self.orig, kept + "-tel4")
        lo, hi = m59img.BALANCE
        at, at6 = m59img.TELEMETRY4_AT, m59img.TELEMETRY4_PASS_AT
        n, clear = len(m59img.TELEMETRY4_PATCH), m59img.TELEMETRY4_CLEAR_PATCH
        self.assertEqual((at, at6, n, len(m59img.TELEMETRY4_PASS_PATCH)),
                         (0x17AB0, 0x1BC10, 808, 808))
        self.assertEqual((m59img.TELEMETRY4_CLEAR_AT, len(clear)), (at + n, 208))
        differ = [a for a in range(len(img)) if img[a] != tel3[a]
                  and not lo <= a < hi]
        self.assertTrue(all(at <= a < at + n + 208 or at6 <= a < at6 + n
                            for a in differ))
        # the first byte that differs is a jump across the spark's store
        self.assertEqual((differ[0], min(a for a in differ if a >= at6)),
                         (at + 0x50, at6 + 0x50))
        self.assertEqual(img[at:at + n], m59img.TELEMETRY4_PATCH)
        self.assertEqual(img[at + n:at + n + 208], clear)
        self.assertEqual(img[at6:at6 + n], m59img.TELEMETRY4_PASS_PATCH)
        for a in (at - 1, at + n + 208, at6 - 1, at6 + n):
            self.assertEqual(img[a], self.orig[a])
        # the hooks, the two jumps into the code and the calibration: tel3's
        for a in (0x140C3, 0x14480, 0x022FB, 0x17A90, 0x1BC05):
            self.assertEqual(img[a:a + 3], tel3[a:a + 3])
        self.assertEqual([a for a in range(m59img.CAL_END) if img[a] != tel3[a]
                          and not lo <= a < hi], [])
        self.sums_kept(img)
        self.assertEqual(
            m59img.verify(self.orig, img, 0, recipe=kept + "-tel4"), [])
        # each is refused as the other
        self.assertTrue(m59img.verify(self.orig, tel3, 0, recipe=kept + "-tel4"))
        self.assertTrue(m59img.verify(self.orig, img, 0, recipe=kept + "-tel3"))
        for a in (at + 119, at + 124, at6 + 122, at + n + 3, at6 + n - 1):
            bad = bytearray(img)
            bad[a] ^= 0x01
            self.assertTrue(m59img.verify(self.orig, bytes(bad), 0,
                                          recipe=kept + "-tel4"), hex(a))
        # erased flash is asked for where the 11 bytes more go
        for a in (at + n + 200, at6 + n - 4):
            other = bytearray(self.orig)
            other[a] ^= 0x10
            with mock.patch.object(m59img, "ORIGINAL_SHA256",
                                   hashlib.sha256(other).hexdigest()):
                with self.assertRaises(ValueError) as e:
                    m59img.shaped(bytes(other), kept + "-tel4")
            self.assertIn(f"0x{a:05X}", str(e.exception))

    def test_wot4_tel3_is_wot3_tel3_but_for_wot4s_two_cells(self):
        d = m59img.SPARK_MAP_DATA
        kept = "fuel34b-adv8-swing6-throttle-gate"
        on3, _ = m59img.shaped(self.orig, kept + "-wot3-tel3")
        on4, _ = m59img.shaped(self.orig, kept + "-wot4-tel3")
        differ = [a for a in range(len(on4)) if on4[a] != on3[a]
                  and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]]
        row = d + 16 * 12
        self.assertEqual(differ, [row + 11, row + 12])
        self.assertEqual(
            m59img.verify(self.orig, on4, 0, recipe=kept + "-wot4-tel3"), [])
        # and `...-wot4-tel2` with the second frame: no cell of the maps moved
        tel2, _ = m59img.shaped(self.orig, kept + "-wot4-tel2")
        self.assertEqual([a for a in range(m59img.CAL_END) if on4[a] != tel2[a]
                          and not m59img.BALANCE[0] <= a < m59img.BALANCE[1]
                          and a not in (0x022FC, 0x022FD)], [])

    def test_code_is_balanced_in_the_calibration_whose_own_sum_moves(self):
        # the patch stands above 0xC000 and is balanced below it: the sum
        # the ECU and NefMoto check is kept (sums_kept), the calibration's
        # alone cannot be -- asked of every image without code, not of this
        kept = "fuel34b-adv8-swing6-throttle-gate-wot3"
        cal = lambda i: m59img.byte_sum(i, 0, m59img.CAL_END) & 0xFFFF  # noqa: E731
        base, _ = m59img.shaped(self.orig, kept)
        img, _ = m59img.shaped(self.orig, kept + "-tel")
        self.assertEqual(cal(base), cal(self.orig))
        self.assertNotEqual(cal(img), cal(self.orig))
        code = sum(new - old for old, new in m59img.TELEMETRY_CODE.values())
        self.assertEqual((cal(img) - cal(self.orig) + code) & 0xFFFF, 0)

    def test_the_frames_code_is_refused_with_a_byte_wrong_or_one_beside_it(self):
        name = "fuel34b-adv8-swing6-throttle-gate-wot3-tel"
        img, _ = m59img.shaped(self.orig, name)
        at, n = m59img.TELEMETRY_AT, len(m59img.TELEMETRY_PATCH)
        for a in (at + 7, 0x140C4, at + n, 0x140C6):
            bad = bytearray(img)
            bad[a] ^= 0x01
            self.assertTrue(m59img.verify(self.orig, bytes(bad), 0,
                                          recipe=name), hex(a))

    def test_the_frames_code_asks_for_the_originals_calls_and_erased_flash(self):
        name = "fuel34b-adv8-swing6-throttle-gate-wot3-tel"
        for a in (0x140C3, 0x14481, m59img.TELEMETRY_AT + 100):
            other = bytearray(self.orig)
            other[a] ^= 0x10
            with mock.patch.object(m59img, "ORIGINAL_SHA256",
                                   hashlib.sha256(other).hexdigest()):
                with self.assertRaises(ValueError) as e:
                    m59img.shaped(bytes(other), name)
            self.assertIn(f"0x{a:05X}", str(e.exception))

    def test_the_frames_code_holds_nothing_nefmoto_takes_for_the_hole(self):
        # hole_end() takes the first `00 1F` followed by `65 .. .. F4`
        # for the ECU's checksum routine; the patch stands before it
        blank = bytearray(b"\xff" * m59img.SIZE)
        for a, (_, new) in m59img.TELEMETRY_CODE.items():
            blank[a] = new
        self.assertEqual(m59img.hole_end(blank), (0x2020, None, None))

    def test_verify_tells_the_recipes_apart(self):
        img, _ = m59img.shaped(self.orig, "steep")
        self.assertTrue(m59img.verify(self.orig, img, 0,
                                      recipe="idle860-steep"))
        self.assertTrue(m59img.verify(self.orig, img, 4))
        bad = bytearray(img)
        bad[m59img.IDLE_CURVES[0] + 9] += 1
        self.assertTrue(m59img.verify(self.orig, bytes(bad), 0,
                                      recipe="steep"))

    def test_refuses_another_source(self):
        other = bytearray(self.orig)
        other[0x100] ^= 1
        with self.assertRaises(ValueError):
            m59img.shaped(bytes(other), "steep")
        with self.assertRaises(ValueError):
            m59img.shaped(self.orig, "nothing")

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "orig.bin")
            out = os.path.join(d, "s.bin")
            with open(src, "wb") as f:
                f.write(self.orig)
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(
                    ["shaped", src, out, "--recipe", "steep"]), 0)
                self.assertEqual(m59img.main(
                    ["verify", src, out, "--recipe", "steep"]), 0)
                self.assertEqual(m59img.main(["verify", src, out]), 1)


class TheVentingValvesTest(unittest.TestCase):
    """A recipe's `vent`: the opening curve of the ECU's own test of the
    tank's venting valve (README, *The venting valve's own test*)."""

    # s after the opening, and the original's eight points of it, of 256
    TIMES = (0, 4, 6, 6.5, 7.5, 11, 14, 17)
    CURVE = (3, 12, 20, 31, 64, 156, 254, 255)

    def ends(self, curve):
        """How fast a curve opens over its last two stretches, a second."""
        return [(b - a) / (t1 - t0) for a, b, t0, t1 in
                list(zip(curve, curve[1:], self.TIMES, self.TIMES[1:]))[-2:]]

    def test_no_recipe_makes_up_its_gentle_start_at_the_end(self):
        """Release 12 as first built stood at 80 at 11 s for 156 and at 254
        at 14 s as before, 58 a second for 33: the answer of a sound valve
        runs behind the valve, and a weak one came after the fault (the desk,
        24/12/2026)."""
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "tune_recipes.json"), encoding="utf-8") as fh:
            vents = {n: e["maps"]["vent"] for n, e in json.load(fh).items()
                     if "vent" in e.get("maps", {})}
        self.assertTrue(vents)
        for name, pairs in vents.items():
            curve = list(self.CURVE)
            for old, new in pairs:
                curve[self.CURVE.index(old)] = new
            self.assertLessEqual(max(self.ends(curve)), max(self.ends(self.CURVE)), name)

    def test_such_a_curve_is_refused(self):
        with self.assertRaisesRegex(ValueError, "opens by 58 of 256 a second after 11 s"):
            m59img.vent_cells([[31, 24], [64, 36], [156, 80], [254, 254]])
        with self.assertRaisesRegex(ValueError, r"\[254, d\]"):   # and one that leaves the end unsaid
            m59img.vent_cells([[31, 24], [64, 36], [156, 80]])

    def test_the_four_bytes(self):
        self.assertEqual(m59img.vent_cells([[31, 24], [64, 36], [156, 80], [254, 178]]),
                         {0x98F5: (31, 24), 0x98F6: (64, 36), 0x98F7: (156, 80),
                          0x98F8: (254, 178)})
        for bad in ([[31, 24], [64, 20], [156, 80], [254, 178]],     # it only opens
                    [[31, 19], [64, 36], [156, 80], [254, 178]],     # not under the point before
                    [[31, 24], [64, 36], [156, 80], [254, 256]],
                    [[31, 24], [64, 36], [156, 80], [254, True]],
                    [[31, 24], [64, 36], [255, 80], [254, 178]]):    # not the original's byte
            with self.assertRaises(ValueError, msg=bad):
                m59img.vent_cells(bad)


class TheLambdaLoopsJump(unittest.TestCase):
    """A recipe's `jump`: the lambda controller's jump in the two cells the
    warm idle runs between (README, *The lambda controller*)."""

    def test_the_two_cells(self):
        self.assertEqual(m59img.jump_cells([35, 8]), {0xA5E7: (35, 8), 0xA5E8: (35, 8)})
        self.assertEqual(m59img.jump_cells([35, 35]), {0xA5E7: (35, 35), 0xA5E8: (35, 35)})
        for bad in ([20, 8], [35, 7], [35, 2], [35, 36], [35, True], [35], 8, [35, 8, 8]):
            with self.assertRaises(ValueError, msg=bad):
                m59img.jump_cells(bad)

    def test_it_stands_on_what_its_from_has(self):
        """`swing6` left the two at 20 for the original's 35: a `jump` on it
        names the original's byte, moves the jump alone and leaves the ramp."""
        base = "fuel134-adv8-swing6"
        was = m59img.RECIPES[base]["cells"]
        self.assertEqual([was[0xA5E7 + i] for i in (0, 1)], [(35, 20)] * 2)
        new = m59img.spark_recipe({"from": base, "jump": [35, 8]}, m59img.RECIPES)["cells"]
        self.assertEqual([new[0xA5E7 + i] for i in (0, 1)], [(35, 8)] * 2)
        self.assertEqual({a: v for a, v in new.items() if a not in (0xA5E7, 0xA5E8)},
                         {a: v for a, v in was.items() if a not in (0xA5E7, 0xA5E8)})
        self.assertEqual([new[m59img.LAMBDA_RAMP_DATA + i] for i in (0, 1)], [(11, 6)] * 2)
        back = m59img.spark_recipe({"from": base, "jump": [35, 35]}, m59img.RECIPES)["cells"]
        self.assertNotIn(0xA5E7, back)


class TheWarmIdlesSpark(unittest.TestCase):
    """A recipe's `warm`: the released pedal's spark by the intake air,
    its second and third point (README, *The released pedal's spark by the
    intake air*)."""

    def test_the_two_cells(self):
        self.assertEqual(m59img.warm_cells([[26, 30], [22, 26]]), {0xBB3C: (26, 30), 0xBB3D: (22, 26)})
        self.assertEqual(m59img.warm_cells([[26, 28], [22, 22]]), {0xBB3C: (26, 28)})
        self.assertEqual(m59img.warm_cells([[26, 26], [22, 22]]), {})
        for bad in ([[26, 31], [22, 26]],       # earlier than at the first point
                    [[26, 25], [22, 22]],       # later than the original
                    [[26, 28], [22, 29]],       # earlier in hotter air
                    [[26, 28], [22, 21]], [[27, 28], [22, 22]], [[26, 28]], [[26, True], [22, 22]], 28):
            with self.assertRaises(ValueError, msg=bad):
                m59img.warm_cells(bad)

    def test_a_recipe_takes_it_and_gives_it_back(self):
        base = "fuel134-adv8-swing6"
        was = m59img.RECIPES[base]["cells"]
        new = m59img.spark_recipe({"from": base, "warm": [[26, 30], [22, 26]]}, m59img.RECIPES)["cells"]
        self.assertEqual({a: v for a, v in new.items() if a not in was}, {0xBB3C: (26, 30), 0xBB3D: (22, 26)})
        self.assertIn("warm", m59img.MAP_FIELDS)

    def test_the_curve_by_the_ecus_lookup(self):
        img = bytearray(m59img.SIZE)
        img[m59img.WARM_SPARK:m59img.WARM_SPARK + 8] = bytes.fromhex("9a 03 1b 1b 55 1e 1a 16")
        self.assertEqual(m59img.warm_curve(img), (30, 26, 22))
        at = lambda c: m59img.warm_at(img, round((c + 48) / 0.75))  # noqa: E731
        self.assertEqual([at(c) for c in (20, 39.75, 45, 60, 70, 80.25, 90)], [30, 30, 28, 26, 24, 22, 22])
        img[m59img.WARM_SPARK + 2] = 0x1C
        with self.assertRaises(ValueError):
            m59img.warm_curve(img)


class Sums(unittest.TestCase):
    def test_hole_end_matters(self):
        img = bytearray(m59img.SIZE)
        img[0x2010] = 7                    # inside 0x1F00..0x201F only
        self.assertEqual(m59img.m59_sum(img), 0)
        self.assertEqual(m59img.m59_sum(img, hole_end=0x2000), 7)

    def test_skipped_ranges(self):
        img = bytearray(m59img.SIZE)
        for a in (0x100, 0x450, 0x1B80, 0xBF00, 0x3C000):
            img[a] = 9
        self.assertEqual(m59img.m59_sum(img), 0)
        img[0xC000] = 5
        img[0x300] = 1
        self.assertEqual(m59img.m59_sum(img), 6)


class NefMoto(unittest.TestCase):
    def test_hole_end_scan(self):
        img = bytearray(b"\x5a" * 0x100)
        self.assertEqual(m59img.hole_end(img)[0], 0x2020)      # fallback
        img[0x10:0x12] = b"\x00\x1f"                          # CMP #0x1F00
        img[0x14:0x18] = b"\x65\x00\x01\xf4"                  # ADD #0x100
        self.assertEqual(m59img.hole_end(img), (0x2000, 0x10, 0x14))
        img[0x14:0x18] = b"\x65\x20\x01\xf4"                  # ADD #0x120
        self.assertEqual(m59img.hole_end(img)[0], 0x2020)
        img[0x14:0x18] = b"\x65\x30\x01\xf4"                  # other imm
        self.assertEqual(m59img.hole_end(img), (0x2020, None, None))
        img[0x14:0x18] = b"\x5a\x5a\x5a\x5a"
        img[0x1C:0x20] = b"\x65\x00\x01\xf4"                  # 12 bytes on
        self.assertEqual(m59img.hole_end(img)[1], None)

    def test_prepare_leaves_a_good_image_alone(self):
        img = synthetic()
        self.assertEqual(m59img.nefmoto_prepare(img), img)

    def test_prepare_rewrites_a_wrong_word_and_fills(self):
        img = bytearray(synthetic())
        img[0xBF00] ^= 0x55
        p = m59img.nefmoto_prepare(bytes(img))
        self.assertEqual(m59img.stored_sum(p), m59img.m59_sum(p))
        img[0xBF00] ^= 0x55
        img[0x10] = 0x00
        self.assertNotEqual(m59img.nefmoto_prepare(bytes(img)), bytes(img))

    def test_verify_refuses_what_nefmoto_would_change(self):
        orig = synthetic()
        with mock.patch.object(m59img, "ORIGINAL_SHA256",
                               hashlib.sha256(orig).hexdigest()):
            img, _ = m59img.stagez(orig, 4)
            bad = bytearray(img)
            bad[0x7400:0x7402] = b"\x00t"                      # a marker
            self.assertTrue(any("marker" in b for b in
                                m59img.verify(orig, bytes(bad), 4)))


class Unpack(unittest.TestCase):
    def test_checks_the_sha(self):
        import base64
        img = synthetic()
        with tempfile.TemporaryDirectory() as d:
            b = os.path.join(d, "x.b64.txt")
            out = os.path.join(d, "x.bin")
            open(b, "wb").write(base64.encodebytes(img))
            sha = hashlib.sha256(img).hexdigest()
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(["unpack", b, out, "--sha",
                                              "0" * 64]), 1)
                self.assertFalse(os.path.exists(out))
                self.assertEqual(m59img.main(["unpack", b, out, "--sha",
                                              sha]), 0)
            self.assertEqual(open(out, "rb").read(), img)


class CalCheck(unittest.TestCase):
    def test_ignores_what_the_flasher_fills(self):
        full = synthetic()
        cal = bytearray(full[:m59img.CAL_END])
        cal[0x10] = 0xFF
        cal[0x420] ^= 0xFF
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "cal.bin"), os.path.join(d, "full.bin")
            open(a, "wb").write(cal)
            open(b, "wb").write(full)
            with mock.patch("sys.stdout"):
                self.assertEqual(m59img.main(["calcheck", a, b]), 0)
                cal[0xB88A] ^= 1
                open(a, "wb").write(cal)
                self.assertEqual(m59img.main(["calcheck", a, b]), 1)


class Axis(unittest.TestCase):
    def test_the_last_step_fills_the_sum_and_is_no_point(self):
        # ecu/README.md, *How an axis is stored*: the first point is 256
        # less the sum of the steps, the last step names nothing
        img = synthetic()
        r, c, _, _ = m59img.table(img, 0x0B850)
        self.assertEqual([p * m59img.RPM_PER_UNIT for p in r[2]],
                         [600, 760, 960, 1280, 1800, 3000, 4000])
        self.assertEqual(c[2], [22, 30, 36, 44])
        r, c, _, _ = m59img.table(img, 0x0B87B)
        self.assertEqual([p * m59img.RPM_PER_UNIT for p in r[2]],
                         [600, 720, 960, 1280, 1360, 1520, 1600])
        self.assertEqual(c[2], [40, 58, 74, 90])

    def test_an_axis_summing_past_255_is_none(self):
        img = bytearray(64)
        img[0:6] = bytes([164, 4, 100, 100, 50, 10])
        self.assertIsNone(m59img.axis(img, 0))
        img[5] = 5
        self.assertEqual(m59img.axis(img, 0)[2], [1, 101, 201, 251])


class Walk(unittest.TestCase):
    def test_finds_a_table_that_ends_on_another(self):
        # the walk keeps a table only when its data end on the next axis:
        # 0x0B850 does (0x0B87B follows), 0x0B87B here does not
        found = {t[1] for t in m59img.walk(synthetic()) if t[0] == "2d"}
        # and the first of the load cap's twins, which ends on the second
        self.assertEqual(found, {0x0B850, 0x08D26})
        r, c, start, rows = m59img.table(synthetic(), 0x0B87B)
        self.assertEqual((start, len(rows), len(rows[0])), (0x0B88A, 7, 4))


if __name__ == "__main__":
    unittest.main()
