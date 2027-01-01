#!/usr/bin/env python3
"""The engine ECU's flash image: read it, check it, and build Stage Z and
the shaped images (`RECIPES`) from the original.

Not the canfuel firmware: this is the car's own engine ECU (Bosch Motronic
M5.9.2, VW 06A 906 018 EJ, software 1037352075, AM29F200, 256 KB). See
ecu/README.md for what everything means and why.

    python m59img.py info FILE            ident, sizes, SHA-256, checksums
    python m59img.py tables FILE          every table and curve the walk finds
    python m59img.py table FILE ADDR      one 2-D table with its axes
    python m59img.py compare A B          the bytes that differ
    python m59img.py calcheck CAL FULL    a calibration read (0x0000-0xBFFF)
                                          against a whole image
    python m59img.py stagez ORIG OUT [--steps N] [--advance] [--idle-only]
    python m59img.py verify ORIG FILE [--steps N] [--advance] [--idle-only]
    python m59img.py shaped ORIG OUT --recipe NAME   a shaped image (RECIPES)
    python m59img.py verify ORIG FILE --recipe NAME
    python m59img.py unpack B64 OUT --sha SHA256   an artifact's base64 file
                                          to an image, its SHA-256 checked

The main spark map has a tool of its own, sparkmap.py: it shows the map,
gives the spark along the full-throttle line and makes a recipe from cells
named by engine speed and load; the recipes it makes are data
(spark_recipes.json) and are RECIPES like the ones written out here.

Images never go into the repository (VW/Bosch software, the repository is
public): keep them in the scratchpad or outside the checkout.

Standard library only.
"""

import argparse
import hashlib
import json
import os
import sys

SIZE = 0x40000                     # AM29F200, 256 KB
CAL_END = 0xC000                   # what `ecuflash kwp read cal` returns
# Where the held read does not return flash (calcheck, measured 11/12)
HELD_READ_WINDOWS = ((0x1B00, 0x1BE0, "code, read as 0xFF"),
                     (0x1F60, 0x2000, "erased, read as other data"))
SUM_ADDR = 0xBF00                  # the 16-bit byte sum, big-endian
IDENT = (0xBF06, 0xBF7A)
EXPECTED_SW = b"1037352075"
EXPECTED_PART = b"06A906018EJ"

# The original image (the tuner's file of 3/11/2026): every image here is
# built from it, and it is the one image that may be written unchanged.
ORIGINAL_SHA256 = (
    "4b7b4682e54b42b218525de32c5785ceea13eb08f4ed27d0e72572b7d330ca8f")

# The idle's ignition (ecu/README.md, *The tables*): data address, row
# count, column count, and the highest row in rpm that Stage Z lowers.
# The rows' rpm are the axes as axis() reads them since 14/12/2026 (README,
# *How an axis is stored*): 0x0B850 600/760/960/1280/1800/3000/4000 and
# 0x0B87B 600/720/960/1280/1360/1520/1600.
RPM_PER_UNIT = 40                  # axis type 164, fitted to VCDS 003
DEG_PER_STEP = 0.75                # ignition, fitted to VCDS 003
DEG_OFFSET = -25.0
IGN_TABLES = (
    # (axis start, data start, rows, cols, highest rpm lowered)
    (0x0B87B, 0x0B88A, 7, 4, 1520),
    (0x0B850, 0x0B85F, 7, 4, 1280),
)
#: `--idle-only` keeps the rows below this as the original's: 600 and 720
#: in 0x0B87B, 600 and 760 in 0x0B850. A decision of 12/12 (`67` cranked
#: 1,120 ms against 672 on `66`) took them for cranking rows, on the axes
#: as they were read then (120/160 and 360, the limit 400). **They are the
#: warm idle's own rows**: `stagez-8-idle.bin` left 003's advance at the
#: warm stop at the original's (`70`; ecu/README.md, *Which rows the idle
#: runs on*). So `--idle-only` changes the spark above the idle, not at it.
IDLE_ONLY_BELOW_RPM = 800
IDLE_TARGET = 0x0A283              # the first of four idle-speed curves
#: The four idle-speed curves (ecu/README.md, *The tables*): axis type 155
#: (the coolant, -30 / 0 / 20 / 85 degC), data 10 rpm a unit.
IDLE_CURVES = (0x0A283, 0x0A28D, 0x0A297, 0x0A2A1)
IDLE_CURVE_ORIG = (117, 95, 82, 78)

# Where the sum is rebalanced: the block the 2018 remap used for the same
# purpose (0xFF erased flash after the calibration, inside every summed
# range). 257 bytes, 0x0BD00 to 0x0BE00 inclusive.
BALANCE = (0x0BD00, 0x0BE01)


# --------------------------------------------------------------- the sums

def byte_sum(img, lo=0, hi=None):
    return sum(img[lo:len(img) if hi is None else hi])


def m59_sum(img, hole_end=0x2020):
    """The checksum stored at 0xBF00, as NefMoto's ECUFlasher computes it.

    FirstWakeFlash.cs, M38M59ByteSum: bytes 0x200..0xBEFF less 0x400-0x4FF,
    0x1B00-0x1BFF and 0x1F00..hole_end-1, plus 0xC000..0x3BFFF on a 256 KB
    image, low 16 bits. hole_end 0x2020 reproduces this ECU's stored word
    (checked on the original, 11/12/2026); 0x2000 does not.
    """
    s = (byte_sum(img, 0x200, SUM_ADDR) - byte_sum(img, 0x400, 0x500)
         - byte_sum(img, 0x1B00, 0x1C00) - byte_sum(img, 0x1F00, hole_end))
    s += byte_sum(img, 0xC000, 0x3C000 if len(img) == SIZE else 0x20000)
    return s & 0xFFFF


def stored_sum(img):
    return int.from_bytes(img[SUM_ADDR:SUM_ADDR + 2], "big")


def hole_end(img):
    """Where NefMoto ends the hole after 0x1F00 (FirstWakeFlash.cs,
    M38M59HoleEnd): the first `00 1F` (a compare with #0x1F00) followed
    within 2..11 bytes by `65 lo hi F4` (ADD RWF4,#imm16) with imm 0x100 or
    0x120 gives 0x1F00 + imm; nothing found gives 0x2020.

    Returns (end, address of the compare, address of the ADD) — the last
    two None on the fallback. In this ECU's original the scan finds the
    ECU's own code at 0x2F261 / 0x2F269 with 0x120 (11/12/2026).
    """
    n = len(img)
    for i in range(0, n - 8):
        if img[i] != 0x00 or img[i + 1] != 0x1F:
            continue
        for j in range(i + 2, min(i + 12, n - 3)):
            if img[j] != 0x65 or img[j + 3] != 0xF4:
                continue
            imm = img[j + 1] | (img[j + 2] << 8)
            if imm in (0x100, 0x120):
                return 0x1F00 + imm, i, j
    return 0x2020, None, None


def marked(img):
    """NefMoto's calibration marker (HasCalibrationMarker)."""
    return ((img[0x6900] == 0x00 and img[0x6901] == ord("i"))
            or (img[0x7400] == 0x00 and img[0x7401] == ord("t"))
            or (img[0x6C00] == 0x00 and img[0x6C01] == ord("l")))


def nefmoto_prepare(img):
    """The image as NefMoto's full write sends it (PrepareImage): 0x000-0x1FF
    and 0x400-0x4FF filled with 0xFF, then — for an unmarked image whose
    ident names M3.8 or M5.9 — the 0xBF00 word rewritten from the sum with
    the hole hole_end() finds. Equal to the file means the ECU receives
    exactly the file.
    """
    out = bytearray(img)
    out[0:0x200] = b"\xff" * 0x200
    out[0x400:0x500] = b"\xff" * 0x100
    idt = bytes(out[IDENT[0]:IDENT[1]])
    if not marked(out) and len(out) in (0x20000, 0x40000) and (
            b"M3.8" in idt or b"M5.9" in idt):
        v = m59_sum(out, hole_end(out)[0])
        out[SUM_ADDR:SUM_ADDR + 2] = v.to_bytes(2, "big")
    return bytes(out)


# --------------------------------------------------------------- structure

def axis(img, o):
    """An axis at o: (type, count, points, end) or None.

    The bytes after the count are steps, and **the last one only fills the
    sum up towards 256**: the first point is 256 less the sum of them all,
    each next point one step on, and the last step is used for nothing
    else (ecu/README.md, *How an axis is stored*: measured on `70`, on the
    idle speed against the coolant, and seen in the round figures every
    axis then gives).
    """
    if o + 2 > len(img):
        return None
    t, n = img[o], img[o + 1]
    if t < 128 or not 2 <= n <= 16 or o + 2 + n > len(img):
        return None
    inc = img[o + 2:o + 2 + n]
    if any(x == 0 for x in inc[1:]):
        return None
    total = sum(inc)
    if total > 255:
        return None
    pts, c = [], 256 - total
    for x in inc:
        pts.append(c)
        c += x
    return t, n, pts, o + 2 + n


def table(img, o):
    """A 2-D table at o: (row axis, column axis, data start, rows of data)."""
    r = axis(img, o)
    if not r:
        raise ValueError(f"no axis at 0x{o:05X}")
    c = axis(img, r[3])
    if not c:
        raise ValueError(f"no second axis at 0x{r[3]:05X}")
    start = c[3]
    rows = [list(img[start + i * c[1]:start + (i + 1) * c[1]])
            for i in range(r[1])]
    return r, c, start, rows


def walk(img, lo=0x8000, hi=0x10000):
    """Every 2-D table and curve whose end lands on another axis."""
    cands = {o: a for o in range(lo, hi) for a in [axis(img, o)] if a}
    seconds = {a[3] for a in cands.values() if a[3] in cands}
    found = []
    for o, (t, n, pts, e) in sorted(cands.items()):
        if o in seconds:
            continue
        if e in cands:
            t2, n2, pts2, e2 = cands[e]
            end = e2 + n * n2
            if end in cands:
                found.append(("2d", o, t, pts, t2, pts2, e2))
        elif e + n in cands:
            found.append(("1d", o, t, pts, list(img[e:e + n])))
    return found


# --------------------------------------------------------------- Stage Z

def stagez(orig, steps, idle_only=False):
    """The idle's ignition lowered by `steps`, the byte sum kept.

    `idle_only` leaves the rows below `IDLE_ONLY_BELOW_RPM` as they are.
    A negative `steps` raises it instead (the advance image, ecu/README.md,
    *The opposite direction*). Returns (image, list of (addr, old, new)).
    Refuses anything but the original image.
    """
    if hashlib.sha256(orig).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("not the original image (SHA-256 differs)")
    if not 1 <= abs(steps) <= 10:
        raise ValueError("steps must be 1..10 either way (0.75 degrees each)")
    img = bytearray(orig)
    changes = []
    for ax, data, nr, nc, top in IGN_TABLES:
        r, c, start, rows = table(img, ax)
        if start != data or r[1] != nr or c[1] != nc:
            raise ValueError(f"table at 0x{ax:05X} is not where expected")
        for i, rpm_units in enumerate(r[2]):
            if rpm_units * RPM_PER_UNIT > top:
                continue
            if idle_only and rpm_units * RPM_PER_UNIT < IDLE_ONLY_BELOW_RPM:
                continue
            for j in range(nc):
                a = start + i * nc + j
                new = min(0xFF, max(0, img[a] - steps))
                if new != img[a]:
                    changes.append((a, img[a], new))
                    img[a] = new
    removed = sum(old - new for _, old, new in changes)
    # Keep the 16-bit sum by writing the 0xFF block lower, as the 2018
    # remap did (it took 65536 + its own change out of it): lowered cells
    # take 65536 - removed out of it, raised cells exactly what they added.
    take = (-removed) & 0xFFFF
    lo, hi = BALANCE
    if any(b != 0xFF for b in img[lo:hi]):
        raise ValueError("the balance block is not erased flash")
    for a in range(lo, hi):
        t = min(0xFF, take)
        img[a] = 0xFF - t
        take -= t
        if take == 0:
            break
    if take:
        raise ValueError("the balance block cannot hold the difference")
    return bytes(img), changes


# --------------------------------------------------------------- shaped

#: The shaped images (docs/engine-health/plan.md Part 2, each under its
#: own name: why each cell). A recipe is a base -- None for the original,
#: or Stage Z's `steps` -- then rows of 0x0B850 set to absolute values
#: (rpm -> value, all four load columns alike) and, optionally, the four
#: idle-speed curves set to absolute values. The builder refuses a cell
#: whose original value is not the one listed in `ORIG_ROWS`.
ORIG_ROWS = {600: 40, 760: 39, 960: 39, 1280: 39}
#: The per-cylinder fuel factor (README, *The per-cylinder fuel factor*):
#: the mask of the cylinders that take it, bit i the i-th in firing order
#: (1, 3, 4, 2), and the data of its map 0x092CC, 6 rpm rows (800, 1000,
#: 1480, 2000, 3000, 4000) x 8 load columns, 128 = 1.0. A recipe's
#: `cells` sets single bytes, each checked against the original first.
CYL_MASK = 0x06D8C
FUEL_MAP_DATA = 0x092DE
#: The lambda controller's gain maps (README, *The lambda controller*):
#: the ramp, map 0x0A57F (first row 800 rpm), and the jump, map 0x0A5D3
#: (first row 840 rpm), load columns `A6` 30 / 35 / 46 ...; their data.
LAMBDA_RAMP_DATA = 0x0A593
LAMBDA_JUMP_DATA = 0x0A5E7
#: Misfire detection's load gate (README, *Misfire detection*): the curve
#: of slot 0x0098 at 0x09376, eight engine speeds (800, 1,000, 1,520 ...
#: 6,000 rpm), `A6` below which no misfire is counted; its data, and the
#: two cells the warm idle runs between, 30 and 32 -> 26 (plan.md Part 2,
#: *Misfire detection's load gate*: the idle's `A6` with the spark 8
#: steps earlier sits on 30, so detection drops out for a quarter of it).
MISFIRE_GATE_DATA = 0x09380
MISFIRE_GATE = {MISFIRE_GATE_DATA: (30, 26), MISFIRE_GATE_DATA + 1: (32, 26)}
#: The altitude factor held still (README, *The altitude factor, the
#: throttle model and the cap*): the learning window's lower throttle limit
#: above any throttle, so nothing is learnt; the overrun's upward steps at
#: zero; the reset value 0x7300 (0.898) -> 0x7B00 (0.961).
ALTITUDE_HOLD = {
    **{0x08C9F + a: (o, 255) for a, o in enumerate((185, 58, 58, 58, 58))},
    **{0x08C7D + a: (o, 0) for a, o in enumerate((16, 32, 47))},
    0x06D7F: (0x73, 0x7B),
}
#: The throttle model's twin maps (README, *The throttle model*; rows the
#: engine speed, columns the throttle `B9`, 16 x 16) and where their data
#: start; and **the fit to the throttle body of 2/10** (plan.md Part 2,
#: *The throttle model's fit*; `tools/altfactor.py --fit`, 16/12): the
#: `B9` a column stands at -> the `B9` at which the original model holds
#: the air this body lets in there. One curve for every engine speed: the
#: logs' air against the model reads as an angle misread, the same at
#: every speed they cover. A cell of a remapped column becomes its own
#: row of the image read at that `B9` -- no byte of the image is kept
#: here. Columns not listed stay (3 and 5 degrees: the idle air's and
#: the overrun's; 10 degrees and from 45: the fit moves them by under a
#: count of `B9` or has no samples).
THROTTLE_MODELS = {0x08E08: 0x08E2C, 0x09050: 0x09074}
THROTTLE_SIZE = 16
THROTTLE_REMAP = {35: 33, 46: 39, 69: 48, 81: 63, 92: 88}


def remap_rows(cols, rows, remap):
    """`rows` with each column listed in `remap` read off its own row at
    the remapped axis value: linear between the row's cells, the ends
    held, rounded half up -- in whole numbers, as on any machine."""
    out = [list(r) for r in rows]
    for col, at in remap.items():
        if col not in cols:
            raise ValueError(f"the axis has no column at {col}")
        j = cols.index(col)
        k = max(i for i, c in enumerate(cols) if c <= at) if at >= cols[0] else 0
        k = min(k, len(cols) - 2)
        num, den = min(max(at, cols[0]), cols[-1]) - cols[k], cols[k + 1] - cols[k]
        for row, new in zip(rows, out):
            new[j] = (2 * (row[k] * den + (row[k + 1] - row[k]) * num) + den) // (2 * den)
    return out


RECIPES = {
    # ecu7: the idle's spark tilted about 760-780 rpm, its level kept.
    "steep": dict(base=None,
                  rows={600: 48, 760: 39, 960: 27, 1280: 27}, idle=None),
    # ecu8 if steep.bin stays: the same tilt moved 80 rpm up with the
    # idle (every row of it +5 steps but 1,280's, which steep.bin already
    # holds at 27), so 860 rpm gets steep.bin's spark at 780.
    "idle860-steep": dict(base=None,
                          rows={600: 53, 760: 44, 960: 32, 1280: 27},
                          idle=(117, 95, 86, 86)),
    # ecu8 if stagez-10.bin stays: its spark, flat through 860 rpm.
    "idle860-z10": dict(base=10, rows={}, idle=(117, 95, 86, 86)),
    # fuel3: on the original, cylinder 3 alone takes the per-cylinder fuel
    # factor, raised to 148 (+15.6 %) at 800 and 1,000 rpm (README, *The
    # per-cylinder fuel factor*; plan.md Part 2 at 27bb6c3, *`fuel3`*).
    "fuel3": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x02))]
        + [(FUEL_MAP_DATA + a, (o, 148)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel13: on the original, cylinders 1 and 3 take the factor (mask
    # 03: bit 0 is 1, bit 1 is 3), 138 (+7.8 %) at 800 and 1,000 rpm:
    # the four factors sum to 532 as on `76` (fuel3: 148 + 3 x 128), so
    # the loop takes the same back and 2 and 4 run as on `76`; even, as
    # the code keeps 2 x floor(m / 2) (MULUB, then ADDB F1,F1 at 0x1F0A6,
    # the coolant curve 128). `76` mended 3 and took 1 down once 1 lost
    # the factory's share and the loop's (plan.md Part 2 at 27bb6c3, *`fuel13`*).
    "fuel13": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x03))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel34: on the original, cylinders 3 and 4 take the factor (mask
    # 06: bit 1 is 3, bit 2 is 4), 138 at 800 and 1,000 rpm, the sum 532
    # as on `76` and `77`. `77` (fuel13) gave the real 1 its share and the
    # weak half of pair 1/4 stayed weak (pairscan 9.6 per 1000 against
    # 11.8 on `76`): the weak one of the pair is 4, which no recipe had
    # fed yet (plan.md Part 2 at 27bb6c3, *`fuel34`*).
    "fuel34": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x06))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134 (chosen 15/12, the value 138 decided): cylinders 1, 3 and 4 take the
    # factor (mask 07), 138 at 800 and 1,000 rpm -- 3 kept fed and both
    # of pair 1/4 given their share back, 2 alone without; the sum 542
    # (plan.md Part 2 at 27bb6c3, *`fuel134`*).
    "fuel134": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134b (one of the owner's options after `79`):
    # the mask of fuel134, the rows at 134 -- 2 about -3.4 % after the
    # loop, what it held on `77` and `78`, and 1, 3, 4 +1.1 %; the sum 530
    # (plan.md Part 2 at 27bb6c3, *The choice after `fuel134`*).
    "fuel134b": dict(base=None, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 134)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134-adv4 (the owner, 15/12 night: the repeat of fuel134 left
    # out, the spark on top at once; plan.md Part 2 at 27bb6c3, *The spark on top*):
    # fuel134's factor and, on the same image, both idle spark tables 4
    # steps earlier (3 degrees in the tables) on every row `stagez
    # --steps 4 --advance` raises -- the series' `advance-4` cells.
    "fuel134-adv4": dict(base=-4, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134-adv8 (the owner, 15/12 night: 8 at once in place of 4, the
    # spark for finer steps, dropped if the seat dislikes it): fuel134's
    # factor and the series' `advance-8` cells (6 degrees in the tables),
    # as `72` ran them on the original (plan.md Part 2 at 27bb6c3, *`fuel134-adv8`*).
    "fuel134-adv8": dict(base=-8, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))])),
    # fuel134-adv8-swing (the owner, 16/12: the smaller swing at once;
    # plan.md Part 2 at 27bb6c3, *The lambda loop in the code*): fuel134-adv8 and,
    # on the same image, the lambda controller's two gain maps lower in
    # the two cells the warm idle runs between (`A6` 30 and 35 on each
    # map's first row; README, *The lambda controller*) -- the ramp
    # 11 -> 8, the jump 35 -> 28, so 8 / 28 act where 10 / 34 did (the
    # code keeps 2 x floor(raw / 2)).
    "fuel134-adv8-swing": dict(base=-8, rows={}, idle=None, cells=dict(
        [(CYL_MASK, (0x05, 0x07))]
        + [(FUEL_MAP_DATA + a, (o, 138)) for a, o in enumerate(
            (130, 129, 128, 128, 128, 128, 128, 128,
             130, 130, 130, 129, 129, 129, 128, 128))]
        + [(LAMBDA_RAMP_DATA + a, (11, 8)) for a in range(2)]
        + [(LAMBDA_JUMP_DATA + a, (35, 28)) for a in range(2)])),
}
# fuel134-adv8-swing6 (the owner's question, 16/12 night: a larger step;
# plan.md Part 2 at 27bb6c3, *A larger step, asked*): the same four cells, the ramp
# 11 -> 6 and the jump 35 -> 20 -- 6 / 20 act where 10 / 34 did, their
# ratio kept (34 x 16 / 10 = 54 updates, 20 x 16 / 6 = 53), since the
# ramp sets the swing's height and the ratio its period (README, *The
# lambda controller*, *The cycle at the idle*). In every image the car
# has run since `85`.
RECIPES["fuel134-adv8-swing6"] = dict(
    RECIPES["fuel134-adv8-swing"],
    cells={**RECIPES["fuel134-adv8-swing"]["cells"],
           **{LAMBDA_RAMP_DATA + a: (11, 6) for a in range(2)},
           **{LAMBDA_JUMP_DATA + a: (35, 20) for a in range(2)}})
# The altitude factor held (16/12, at the desk; plan.md Part 2 at 27bb6c3, *The
# throttle model's fit*): the same nine cells on either image the swing's
# drive may keep. Never written: the model's fit took its place.
for _kept in ("fuel134-adv8", "fuel134-adv8-swing"):
    RECIPES[_kept + "-alt"] = dict(
        RECIPES[_kept], cells={**RECIPES[_kept]["cells"], **ALTITUDE_HOLD})
# The throttle model fitted to the body of 2/10 (the owner, 16/12: the
# map brought to the body, the adaptation left working), alone and on
# each image the swing's cells may go with: `remap` is applied to both
# twins. `fuel134-adv8-swing6-throttle` was written 17/12 (`85`).
for _kept in ("fuel134-adv8", "fuel134-adv8-swing", "fuel134-adv8-swing6"):
    RECIPES[_kept + "-throttle"] = dict(RECIPES[_kept], remap=THROTTLE_REMAP)
# That image with misfire detection's load gate at the idle (17/12; plan.md
# Part 2, *Misfire detection's load gate*): never written alone; every
# image since `86` carries it.
RECIPES["fuel134-adv8-swing6-throttle-gate"] = dict(
    RECIPES["fuel134-adv8-swing6-throttle"],
    cells={**RECIPES["fuel134-adv8-swing6-throttle"]["cells"],
           **MISFIRE_GATE})
# fuel34b-adv8-swing6-throttle-gate (proposed 17/12 after `85`; plan.md
# Part 2, *`fuel34b` -- the four cylinders by pair*): the same spark,
# swing, throttle model and gate, the factor on 3 and 4 alone (mask 06)
# at 134 -- after the loop 3 and 4 +2.3 %, 1 and 2 -2.3 %, where the
# image before has 1, 3, 4 +1.8 % and 2 -5.5 %. 134 and not 133: the
# code keeps 2 x floor(m / 2). The fuel of every image since `86`.
RECIPES["fuel34b-adv8-swing6-throttle-gate"] = dict(
    RECIPES["fuel134-adv8-swing6-throttle-gate"],
    cells={**RECIPES["fuel134-adv8-swing6-throttle-gate"]["cells"],
           CYL_MASK: (0x05, 0x06),
           **{FUEL_MAP_DATA + a: (o, 134) for a, o in enumerate(
               (130, 129, 128, 128, 128, 128, 128, 128,
                130, 130, 130, 129, 129, 129, 128, 128))}})
IDLE_TABLE = 0x0B850


def _balance(img, delta):
    """Write the 0xFF block lower so the 16-bit byte sum is kept; `delta`
    is what the changed cells added (negative: removed)."""
    take = delta & 0xFFFF
    lo, hi = BALANCE
    if any(b != 0xFF for b in img[lo:hi]):
        raise ValueError("the balance block is not erased flash")
    for a in range(lo, hi):
        if take == 0:
            break
        t = min(0xFF, take)
        img[a] = 0xFF - t
        take -= t
    if take:
        raise ValueError("the balance block cannot hold the difference")


# The main spark map's full-throttle corner (the owner, 17/12 evening;
# plan.md Part 2 at 27bb6c3, *The spark at the top*). 0x0B72C: 16 rows of engine
# speed (720..6,520 rpm) by 16 columns of load (20..180), 0.75 deg a
# step. With the throttle model fitted the pulls read it at the load
# the engine has, where until 16/12 the capped load read
# it two columns to the left: 003's advance at full throttle
# fell 2.2 / 3.4 / 5.2 / 1.5 deg at 4,500-5,000 / -5,500 / -6,000 rpm
# and over (`81` against `85`). The corner gives back 2.2 / 3.0 / 3.0 /
# 1.5 of that: the capped days' spark to 5,500 rpm and 2 deg under it
# above, where 020's fields 4 and 2 (cylinders 2 and 3 by the code) were
# retarding in half of their samples (refuted.md D21).
#
# Each row's steps stand on the columns its own pulls read (the owner,
# 17/12 night, before the write: "move the corner to 130-150"). `85`'s
# pulls stand at A6 138-143 at 4,500-5,000 rpm, 135-139 at 5,000-5,500,
# 127-135 at 5,500-6,000 and 117-125 above 6,000 (the tenth to the
# ninetieth of each band's samples; the audit's A011.2). So the rows at
# 4,600, 5,000 and 5,600 rpm carry their steps on 120-150 and the rows
# at 6,200 and 6,520 on 110-140, as all five did when first built for a
# load of 120-128 the pulls do not have (that corner gave 1.1 / 2.0 /
# 2.4 / 1.6 deg; never written to the car). By `85`'s samples this one
# gives 2.25 / 3.00 / 2.88 / 1.51 deg in the four bands. The cell at
# 4,600 rpm and load 150 is left: nothing above 4,700 rpm needs it, and
# under 4,700 it would add spark where 4 retards on every drive; as it
# is the pulls gain 0.25 deg at 4,000-4,500 rpm (0.75 at most), which
# the row at 4,000, untouched, fades to nothing. Columns to 110 below
# 6,000 rpm and from 160 are left. Read on 020 on `86` (*`gate` read*);
# its top was then capped (`wot2`, `wot3` below).
SPARK_MAP = 0x0B72C
SPARK_MAP_DATA = 0x0B750
SPARK_MAP_RPM = (720, 1000, 1400, 1800, 2000, 2600, 3000, 3200, 3600,
                 3800, 4000, 4600, 5000, 5600, 6200, 6520)
SPARK_MAP_LOAD = (20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130,
                  140, 150, 160, 180)
#: rpm row: (its columns of load, the original's cells there, the steps
#: added to each)
WOT_STEPS = {
    4600: ((120, 130, 140), (62, 59, 57), (1, 2, 2)),
    5000: ((120, 130, 140, 150), (63, 60, 58, 57), (2, 4, 4, 2)),
    5600: ((120, 130, 140, 150), (66, 62, 59, 58), (2, 4, 4, 2)),
    6200: ((110, 120, 130, 140), (75, 73, 71, 68), (1, 2, 2, 1)),
    6520: ((110, 120, 130, 140), (79, 76, 74, 71), (1, 2, 2, 1)),
}
WOT_CELLS = {
    SPARK_MAP_DATA + 16 * SPARK_MAP_RPM.index(rpm) + SPARK_MAP_LOAD.index(load):
        (old, old + step)
    for rpm, (loads, olds, steps) in WOT_STEPS.items()
    for load, old, step in zip(loads, olds, steps)}
# The owner, 17/12 evening: the factor on 3 and 4 at 134, the gate and the
# spark's corner -- `fuel34b-...-gate-wot`, written 17/12 at 11:01 and read
# on `86`; and the same on fuel134's fuel, the fall-back never needed.
for _kept in ("fuel34b-adv8-swing6-throttle-gate",
              "fuel134-adv8-swing6-throttle-gate"):
    RECIPES[_kept + "-wot"] = dict(
        RECIPES[_kept], cells={**RECIPES[_kept]["cells"], **WOT_CELLS})


# The corner's top, capped (the owner, 17/12 night, after `gate`'s 020
# was read by events: "this car is the yardstick, not the original map
# -- if the original knocked above 6,000 rpm, take it out there too";
# plan.md Part 2 at 27bb6c3, *The spark at the top*, *`wot2`*). From about 5,950
# rpm 020's field 2 knocked in five of `gate`'s six pulls to the top,
# and on the original map on most days, with 003.4 at 30 deg or more
# at the sample that shows it; the knock control then holds that
# cylinder 3-5 deg back. So the rows at 6,200 and 6,520 rpm are capped
# at 68 (29.0 deg by the fit; 30.75 as the ECU computes it, with the
# curve on engine speed it adds: ecu/README.md, *What 003.4 is, by the
# code*) on the columns the pulls read there (load 110-140;
# the original's 6,200 rpm row already stands at 68 on 140): 5.25 to
# 2.25 deg under the original at 6,200 rpm, 8.25 to 2.25 under it at
# 6,520, so the full-throttle line climbs from 27.8 deg at 5,600 rpm
# to 29 at 6,200 and stays there. The rows to 5,600 rpm are `gate`'s.
# Built, never written: `wot3` went in its place the same night.
WOT_CAP = 68
WOT2_STEPS = {
    4600: WOT_STEPS[4600],
    5000: WOT_STEPS[5000],
    5600: WOT_STEPS[5600],
    6200: ((110, 120, 130), (75, 73, 71), (-7, -5, -3)),
    6520: ((110, 120, 130, 140), (79, 76, 74, 71), (-11, -8, -6, -3)),
}
WOT2_CELLS = {
    SPARK_MAP_DATA + 16 * SPARK_MAP_RPM.index(rpm) + SPARK_MAP_LOAD.index(load):
        (old, old + step)
    for rpm, (loads, olds, steps) in WOT2_STEPS.items()
    for load, old, step in zip(loads, olds, steps)}
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot2"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate"],
    cells={**RECIPES["fuel34b-adv8-swing6-throttle-gate"]["cells"],
           **WOT2_CELLS})


# The whole range by cell (the owner, 17/12 night, third word: "no
# knock anywhere", and the image written before the drive home;
# plan.md Part 2 at 27bb6c3, *`wot3`*). `gate`'s 020 by cell
# (tools/knockscan.py --cells): at full throttle 1.0 knock a 10 s on
# the row at 5,000 rpm's stretch (4,800-5,300 rpm, five in 50 s on
# three fields), 0.3 on the row at 5,600's, none on 4,600's, 4.4 from
# 5,900 rpm; one knock in 13 minutes under load below 4,800 rpm. So
# wot2's cap at the top, and the row at 5,000 rpm two steps back by
# the rule for the rows (over 0.6 a 10 s): +2 +4 +4 +2 on load
# 120-150 becomes 0 +2 +2 0. The rows at 4,600 and 5,600 rpm stay.
# Written 17/12 about 16:30 and in the ECU since (`87`, *`wot3` read*).
WOT3_STEPS = dict(WOT2_STEPS)
WOT3_STEPS[5000] = ((130, 140), (60, 58), (2, 2))
WOT3_CELLS = {
    SPARK_MAP_DATA + 16 * SPARK_MAP_RPM.index(rpm) + SPARK_MAP_LOAD.index(load):
        (old, old + step)
    for rpm, (loads, olds, steps) in WOT3_STEPS.items()
    for load, old, step in zip(loads, olds, steps)}
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot3"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate"],
    cells={**RECIPES["fuel34b-adv8-swing6-throttle-gate"]["cells"],
           **WOT3_CELLS})


# The ECU's own figures on the bus (the owner, 18/12 night: "build it as
# a recipe in m59img.py"; ecu/README.md, *The ECU's own figures on the
# bus*; plan.md Part 2 of that name). **Code, not cells**: 404 bytes of
# this project's own in the erased flash that ends bank 5, and two of the
# main loop's calls turned to them -- the wait's (0x140C3) and the send
# routine's (0x14480). They make the ECU send a frame of its own, 0x6B0,
# after each of its bursts: each cylinder's roughness, knock retard and
# misfire count, the lambda controller, both probes, both adaptations.
# No map is changed. **The bytes are fixed here**, so that nothing
# reaches an image out of an assembler unseen: m59tel.py holds their
# source and the frame's layout, test_m59tel.py holds the two together
# and both against the README's listing. A recipe carries them as
# `code`: applied and balanced like cells, but outside the calibration,
# so the sum of 0x0000-0xBFFF alone is not kept (verify()).
# Built 18/12/2026 and written that night (`89`): the frame comes with
# the ignition on and stops when the engine starts -- the "main loop" is
# the loop before the start (`...-tel2`, below).
TELEMETRY_AT = 0x17910
TELEMETRY_PATCH = bytes.fromhex(
    "B301DED0F69B0197E8F6D703E7C26FA3019A1FF07B01A7E8F19914F1D3EEB301"
    "90E8F73FF72FB1D6F7C70192E8F7C70193E800C70194E800C70195E800B188F7"
    "C70196E8F7B155F7C70191E8F7B195F7C70190E8F7A3019A1FF06836F00806F0"
    "B1FBF7C70191E8F7C70197E8F631F602208E38F64DA301F0CBF6C70198E8F6C7"
    "0199E8F7A301F2CBF6C7019AE8F6C7019BE8F7B301ADCBF6903EF6B301F8CBF7"
    "7180F790F7F6B30112C0F730F7039140F6C7019CE8F6C7019DE8A6C7019EE8F0"
    "20B6A301F4CBF6C70198E8F6C70199E8F7A301F6CBF6C7019AE8F6C7019BE8F7"
    "B3010DC0F6C7019CE8F6B30129C8F6C7019DE8F6B30125C8F6C7019EE8F62078"
    "38F634B301F7CDF6C70198E8F6B301F9CDF6C70199E8F6B301FBCDF6C7019AE8"
    "F6B301FDCDF6C7019BE8F6B30116C8F6C7019EE8F62032B30106CCF6C70198E8"
    "F6B30108CCF6C70199E8F6B3010ACCF6C7019AE8F6B3010CCCF6C7019BE8F6B3"
    "0117C8F6C7019EE8F6A30102C8F6C7019CE8F6C7019DE8F7B1E6F6C70191E8F6"
    "E74E6EC8F0A3019A1FF0C701A7E8F1CCF0E78EDE")
#: file offset: (the original's call, the call to the patch)
TELEMETRY_HOOKS = {
    0x140C3: (bytes.fromhex("EF1BA8"), bytes.fromhex("EF4A38")),
    0x14480: (bytes.fromhex("EFAF14"), bytes.fromhex("EF1036")),
}
TELEMETRY_CODE = {
    **{TELEMETRY_AT + i: (0xFF, b) for i, b in enumerate(TELEMETRY_PATCH)},
    **{a + i: (old[i], new[i])
       for a, (old, new) in TELEMETRY_HOOKS.items() for i in range(3)}}
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot3-tel"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate-wot3"], code=TELEMETRY_CODE)

# `...-tel2` (the owner, 18/12/2026 night, on `89`: "the frames come with
# the ignition on only, not with the engine running. Find out why and
# propose a fix", then that a frame the USBtin loses is no loss -- the
# converter loses none; ecu/README.md, *The first write*, *The fix*).
# `...-tel`'s two calls stand in the loop the ECU runs from its reset
# until the crank turns; with the engine running it runs another program,
# whose every 10 ms pass is entered by one jump of the dispatcher in the
# common area (0x022FB, into bank 6). **`...-tel` as it is, byte for
# byte, and beside it**: that jump turned to 376 bytes in the erased flash
# that ends bank 6 -- the same frame, sent at the start of the pass for
# the burst the last pass sent -- which then go on to the pass's first
# instruction. Built 18/12/2026 night; not written.
TELEMETRY2_AT = 0x1BA90
TELEMETRY2_PATCH = bytes.fromhex(
    "C8F6B301DED0F69B0197E8F6D705CCF6E75DC5B30190E8F73FF72FB1D6F7C701"
    "92E8F7C70193E800C70194E800C70195E800B188F7C70196E8F7B155F7C70191"
    "E8F7B195F7C70190E8F7A3019A1FF06836F00806F0B1FBF7C70191E8F7C70197"
    "E8F631F602208E38F64DA301F0CBF6C70198E8F6C70199E8F7A301F2CBF6C701"
    "9AE8F6C7019BE8F7B301ADCBF6903EF6B301F8CBF77180F790F7F6B30112C0F7"
    "30F7039140F6C7019CE8F6C7019DE8A6C7019EE8F020B6A301F4CBF6C70198E8"
    "F6C70199E8F7A301F6CBF6C7019AE8F6C7019BE8F7B3010DC0F6C7019CE8F6B3"
    "0129C8F6C7019DE8F6B30125C8F6C7019EE8F6207838F634B301F7CDF6C70198"
    "E8F6B301F9CDF6C70199E8F6B301FBCDF6C7019AE8F6B301FDCDF6C7019BE8F6"
    "B30116C8F6C7019EE8F62032B30106CCF6C70198E8F6B30108CCF6C70199E8F6"
    "B3010ACCF6C7019AE8F6B3010CCCF6C7019BE8F6B30117C8F6C7019EE8F6A301"
    "02C8F6C7019CE8F6C7019DE8F7B1E6F6C70191E8F6E796FE")
#: file offset: (the original's jump into the pass, the jump to the patch)
TELEMETRY2_HOOKS = {
    0x022FB: (bytes.fromhex("E7029D"), bytes.fromhex("E792D7")),
}
TELEMETRY2_CODE = {
    **TELEMETRY_CODE,
    **{TELEMETRY2_AT + i: (0xFF, b) for i, b in enumerate(TELEMETRY2_PATCH)},
    **{a + i: (old[i], new[i])
       for a, (old, new) in TELEMETRY2_HOOKS.items() for i in range(3)}}
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot3-tel2"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate-wot3"], code=TELEMETRY2_CODE)


# `wot4`: the row at 5,000 rpm at the original's cells again (proposed
# 19/12/2026 at the owner's question after `91` -- cylinder 2's retard
# about 5,000 rpm, in 4th and 5th above all, "not to nought, a little"
# -- and taken into the plan by him the same day; plan.md at 2518fc7, *`wot4` --
# why*; read on `94`, 19/12 evening; refuted.md D21, *The row at 5,000 rpm by gear*).
# `91` by the ECU's own frame (tools/ecuframe.py --knocks): eleven of the
# drive's twelve knocks at 4,851-5,380 rpm, A6 138-143 -- nine of them in
# 87 s of full throttle held in 5th at 4,800-5,300 rpm, 1.0 a 10 s. By
# the bus over the drives on the fitted model (tools/knockbus.py --gears),
# in 5th on that stretch: 0.32 a 10 s on the original's row (`85`, 94 s),
# 1.15 on wot3's +2 (`87`, `88`, `91`, 113 s), three in 8.5 s on `gate`'s
# +4 -- about twice the knocks a step. So wot3's last two steps on load
# 130 and 140 go: 63 / 62 / 60 / 57 on load 120-150 becomes the
# original's 63 / 60 / 58 / 57, 1.5 deg out at 5,000 rpm, fading to
# nothing at 4,600 and 5,600 rpm, whose rows stay (none in 56 s on
# 4,300-4,800 rpm, 0.15 a 10 s on 5,300-5,900 over wot3's three drives).
# The row at 5,000 then stands a step under the row at 4,600 on those
# two columns -- the corner's +2 stays there. Built 19/12/2026; its
# write is plan.md's next step.
WOT4_STEPS = {rpm: cells for rpm, cells in WOT3_STEPS.items() if rpm != 5000}
WOT4_CELLS = {
    SPARK_MAP_DATA + 16 * SPARK_MAP_RPM.index(rpm) + SPARK_MAP_LOAD.index(load):
        (old, old + step)
    for rpm, (loads, olds, steps) in WOT4_STEPS.items()
    for load, old, step in zip(loads, olds, steps)}
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot4"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate"],
    cells={**RECIPES["fuel34b-adv8-swing6-throttle-gate"]["cells"],
           **WOT4_CELLS})
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot4-tel2"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate-wot4"], code=TELEMETRY2_CODE)


# `...-tel3` (the owner, 19/12/2026: "can a recording do without VCDS
# altogether", then that the proposal goes into the plan with the desk
# step first; plan.md at 2518fc7, *`tel3` -- why*; ecu/README.md, *A second frame,
# 0x6B1*). `...-tel2` as it is but for one jump in each of its two
# parts: once 0x6B0 is asked for, the part goes on to 797 bytes in the
# erased flash behind it, which fill and send a second frame, 0x6B1,
# from message object 11 -- eight pages by the burst counter's low three
# bits: 003's air, plate and spark (and the meter's load before the
# cap), 004's supply and intake air, 055 / 056, 014.3's sum, 037.3,
# 026, 030, 070, 041, 100, the ECU's own running time, and the fault
# memory, a record in three frames running: the record with its code
# looked up in the table VCDS's own reader uses, then what the ECU
# stored at its first filing and at its last (two cells and the running
# time -- the owner, 19/12: the time a fault was filed, which VCDS does
# not show). **And the fault memory cleared over CAN** (the owner,
# 19/12: built into this image before its write; README, *The fault
# memory cleared over CAN*): 208 bytes behind bank 5's part -- the loop
# before the start alone, the ignition on and the engine not turning --
# set message object 12 up to receive 0x6B8 as the ECU sets up its own
# receive objects, and on a frame of the eight bytes "CLRFAULT" run the
# generic OBD reader's own clearing, its six instructions; a count of
# the clearings run goes out on the fault page while the memory is
# empty. The bytes are m59tel.py's (`build2()`, `build_pass2()`,
# `build_clear()`, `second_jumps()`); test_m59tel.py holds them
# together. Built 19/12/2026 at the desk and run in the simulator; not
# written.
TELEMETRY3_AT = 0x17AB0
TELEMETRY3_PATCH = bytes.fromhex(
    "B301B0E8F73FF732B1D6F7C701B2E8F7B120F7C701B3E8F7C701B4E800C701B5"
    "E800B188F7C701B6E8F7B155F7C701B1E8F7B195F7C701B0E8F7B1FBF7C701B1"
    "E8F7B30197E8F6C701B7E8F632F60220EC31F602205738F62AC701B8E84EC701"
    "B9E84FA30170CDF0C701BAE8F0C701BBE8F1C701BCE8B9C701BDE87FC701BEE8"
    "7E228FA30192CAF0C701B8E8F0C701B9E8F1C701BAE89CC701BBE89AC701BCE8"
    "5DC701BDE8C5C701BEE8C4226538F639A301A8CEF0C701B8E8F0C701B9E8F1A3"
    "01CEC4F0C701BAE8F0C701BBE8F1A30118CCF0C701BCE8F0C701BDE8F1B3016D"
    "C8F0C701BEE8F02229A301B4CDF00803F0C701B8E8F0A301B6CDF00803F0C701"
    "B9E8F0A301B8CDF00803F0C701BAE8F0A301BACDF00803F0C701BBE8F0B30104"
    "C8F0C701BCE8F0B30173C8F0C701BDE8F0B3012CC1F0C701BEE8F021D539F607"
    "30F602208B271238F643B301A5D3F0C701B8E8F0B30124D2F0C701B9E8F0A301"
    "24CDF0C701BAE8F0C701BBE8F1B30126C1F0C701BCE8F0B3011DC5F0C701BDE8"
    "F0B30128C1F0C701BEE8F02185B30158D1F0C701B8E8F0B30180D2F0C701B9E8"
    "F0B30159D1F0C701BAE8F0B30188D2F0C701BBE8F0A3012ACDF0C701BCE8F0C7"
    "01BDE8F1B3012DC1F0C701BEE8F02142A3010EC3F6692EC1F6D30B89E001F6D9"
    "050804F6D72AC701B8E800C701B9E802B301A9E8F0C701BAE8F0C701BBE800C7"
    "01BCE800C701BDE800C701BEE8002102C701B8E8F6B301A8E8F0654000F099C0"
    "F0D305713FF017F011F190F0F1713FF198F6F1D30211F0C701A8E8F0C701B9E8"
    "F0ACF0F60904F67103F73EF03737F068B3F73AC1F0C701BAE8F0B3F73BC1F0C7"
    "01BBE8F0B3F73CC1F0C701BCE8F0B3F73DC1F0C701BDE8F0B3F72EC1F0C701BE"
    "E8F0208EB3F736C1F0C701BAE8F0B3F737C1F0C701BBE8F0B3F738C1F0C701BC"
    "E8F0B3F739C1F0C701BDE8F0B3F732C1F0C701BEE8F0205AB3F730C1F0C701BD"
    "E8F0B3F735C1F0C701BEE8F0B3F72FC1F1C701BCE8F1B3F72EC1F0C701BAE800"
    "C701BBE800996DF0DB28710FF1DF235D05F0F6B3F7EE79F0C701BAE8F0650500"
    "F605F61801F1D3F9B3F7EE79F0C701BBE8F0B1E6F6C701B1E8F6E70000")
TELEMETRY3_PASS_AT = 0x1BC10
TELEMETRY3_PASS_PATCH = bytes.fromhex(
    "B301B0E8F73FF732B1D6F7C701B2E8F7B120F7C701B3E8F7C701B4E800C701B5"
    "E800B188F7C701B6E8F7B155F7C701B1E8F7B195F7C701B0E8F7B1FBF7C701B1"
    "E8F7B30197E8F6C701B7E8F632F60220EC31F602205738F62AC701B8E84EC701"
    "B9E84FA30170CDF0C701BAE8F0C701BBE8F1C701BCE8B9C701BDE87FC701BEE8"
    "7E228FA30192CAF0C701B8E8F0C701B9E8F1C701BAE89CC701BBE89AC701BCE8"
    "5DC701BDE8C5C701BEE8C4226538F639A301A8CEF0C701B8E8F0C701B9E8F1A3"
    "01CEC4F0C701BAE8F0C701BBE8F1A30118CCF0C701BCE8F0C701BDE8F1B3016D"
    "C8F0C701BEE8F02229A301B4CDF00803F0C701B8E8F0A301B6CDF00803F0C701"
    "B9E8F0A301B8CDF00803F0C701BAE8F0A301BACDF00803F0C701BBE8F0B30104"
    "C8F0C701BCE8F0B30173C8F0C701BDE8F0B3012CC1F0C701BEE8F021D539F607"
    "30F602208B271238F643B301A5D3F0C701B8E8F0B30124D2F0C701B9E8F0A301"
    "24CDF0C701BAE8F0C701BBE8F1B30126C1F0C701BCE8F0B3011DC5F0C701BDE8"
    "F0B30128C1F0C701BEE8F02185B30158D1F0C701B8E8F0B30180D2F0C701B9E8"
    "F0B30159D1F0C701BAE8F0B30188D2F0C701BBE8F0A3012ACDF0C701BCE8F0C7"
    "01BDE8F1B3012DC1F0C701BEE8F02142A3010EC3F6692EC1F6D30B89E001F6D9"
    "050804F6D72AC701B8E800C701B9E802B301A9E8F0C701BAE8F0C701BBE800C7"
    "01BCE800C701BDE800C701BEE8002102C701B8E8F6B301A8E8F0654000F099C0"
    "F0D305713FF017F011F190F0F1713FF198F6F1D30211F0C701A8E8F0C701B9E8"
    "F0ACF0F60904F67103F73EF03737F068B3F73AC1F0C701BAE8F0B3F73BC1F0C7"
    "01BBE8F0B3F73CC1F0C701BCE8F0B3F73DC1F0C701BDE8F0B3F72EC1F0C701BE"
    "E8F0208EB3F736C1F0C701BAE8F0B3F737C1F0C701BBE8F0B3F738C1F0C701BC"
    "E8F0B3F739C1F0C701BDE8F0B3F732C1F0C701BEE8F0205AB3F730C1F0C701BD"
    "E8F0B3F735C1F0C701BEE8F0B3F72FC1F1C701BCE8F1B3F72EC1F0C701BAE800"
    "C701BBE800996DF0DB28710FF1DF235D05F0F6B3F7EE79F0C701BAE8F0650500"
    "F605F61801F1D3F9B3F7EE79F0C701BBE8F0B1E6F6C701B1E8F6E771FB")
TELEMETRY3_CLEAR_AT = 0x17DCD
TELEMETRY3_CLEAR_PATCH = bytes.fromhex(
    "B301C0E8F73FF737B1D7F7C701C2E8F7C701C3E800C701C4E800C701C5E800B1"
    "80F7C701C6E8F7C701A9E800B155F7C701C1E8F7B195F7C701C0E8F7E7D56AB3"
    "01C1E8F731F7F5B155F7C701C1E8F7B301C7E8F79943F7D7E3B301C8E8F7994C"
    "F7D7D9B301C9E8F79952F7D7CFB301CAE8F79946F7D7C5B301CBE8F79941F7D7"
    "BBB301CCE8F79955F7D7B1B301CDE8F7994CF7D7A7B301CEE8F79954F7D79DB3"
    "01C1E8F739F795C701C7E800A12EC1F0C3010EC3F0EF6A34EF6C31EFF539EF7D"
    "6CB301A9E8F017F0C701A9E8F0E7446A")
#: file offset: (`...-tel2`'s jump once 0x6B0 is asked for, the jump on
#: to the second frame's code)
TELEMETRY3_JUMPS = {
    0x17A90: (bytes.fromhex("E74E6E"), bytes.fromhex("E71D00")),
    0x1BC05: (bytes.fromhex("E796FE"), bytes.fromhex("E70800")),
}
TELEMETRY3_CODE = {
    **TELEMETRY2_CODE,
    **{a + i: (0xFF, new[i])
       for a, (old, new) in TELEMETRY3_JUMPS.items() for i in range(3)},
    **{TELEMETRY3_AT + i: (0xFF, b) for i, b in enumerate(TELEMETRY3_PATCH)},
    **{TELEMETRY3_CLEAR_AT + i: (0xFF, b)
       for i, b in enumerate(TELEMETRY3_CLEAR_PATCH)},
    **{TELEMETRY3_PASS_AT + i: (0xFF, b)
       for i, b in enumerate(TELEMETRY3_PASS_PATCH)}}
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot3-tel3"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate-wot3"], code=TELEMETRY3_CODE)
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot4-tel3"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate-wot4"], code=TELEMETRY3_CODE)


# `...-tel4` (the owner, 19/12/2026 night: "yes" to building it, the
# write to follow; ecu/README.md, *The idle's spark is fired by time* and
# *The idle's spark on the second frame*; docs/engine-health/plan.md,
# *`tel4` -- why*). `...-tel3` as it is but for the spark's byte of the
# second frame, b6 of pages 0 and 4: at a standing idle the ECU fires
# the spark at a time, not at an angle, and VCDS's 003.4 then shows
# D348, the angle that time comes to, where `...-tel3` sends the
# ignition byte 7F (`94`: 825 of 1,252 idle samples differ). The byte is
# filled as VCDS's own handler fills 003.4 (0x2D973): 7F, or D348 while
# bit 7 of 8D stands -- four instructions for one, 11 bytes more in each
# bank, so every relative jump across them and the clearing's code
# behind bank 5's part stand 11 bytes further on. No hook, no jump into
# the code, no cell of the layout and no map is touched. The bytes are
# m59tel.py's inside `tel4()`; test_m59tel.py holds them together.
# Built 19/12/2026 night at the desk and run in the simulator.
TELEMETRY4_AT = TELEMETRY3_AT
TELEMETRY4_PATCH = bytes.fromhex(
    "B301B0E8F73FF732B1D6F7C701B2E8F7B120F7C701B3E8F7C701B4E800C701B5"
    "E800B188F7C701B6E8F7B155F7C701B1E8F7B195F7C701B0E8F7B1FBF7C701B1"
    "E8F7B30197E8F6C701B7E8F632F60220F731F602206238F635C701B8E84EC701"
    "B9E84FA30170CDF0C701BAE8F0C701BBE8F1C701BCE8B9AC7FF0378D05B30148"
    "D3F0C701BDE8F0C701BEE87E228FA30192CAF0C701B8E8F0C701B9E8F1C701BA"
    "E89CC701BBE89AC701BCE85DC701BDE8C5C701BEE8C4226538F639A301A8CEF0"
    "C701B8E8F0C701B9E8F1A301CEC4F0C701BAE8F0C701BBE8F1A30118CCF0C701"
    "BCE8F0C701BDE8F1B3016DC8F0C701BEE8F02229A301B4CDF00803F0C701B8E8"
    "F0A301B6CDF00803F0C701B9E8F0A301B8CDF00803F0C701BAE8F0A301BACDF0"
    "0803F0C701BBE8F0B30104C8F0C701BCE8F0B30173C8F0C701BDE8F0B3012CC1"
    "F0C701BEE8F021D539F60730F602208B270738F643B301A5D3F0C701B8E8F0B3"
    "0124D2F0C701B9E8F0A30124CDF0C701BAE8F0C701BBE8F1B30126C1F0C701BC"
    "E8F0B3011DC5F0C701BDE8F0B30128C1F0C701BEE8F02185B30158D1F0C701B8"
    "E8F0B30180D2F0C701B9E8F0B30159D1F0C701BAE8F0B30188D2F0C701BBE8F0"
    "A3012ACDF0C701BCE8F0C701BDE8F1B3012DC1F0C701BEE8F02142A3010EC3F6"
    "692EC1F6D30B89E001F6D9050804F6D72AC701B8E800C701B9E802B301A9E8F0"
    "C701BAE8F0C701BBE800C701BCE800C701BDE800C701BEE8002102C701B8E8F6"
    "B301A8E8F0654000F099C0F0D305713FF017F011F190F0F1713FF198F6F1D302"
    "11F0C701A8E8F0C701B9E8F0ACF0F60904F67103F73EF03737F068B3F73AC1F0"
    "C701BAE8F0B3F73BC1F0C701BBE8F0B3F73CC1F0C701BCE8F0B3F73DC1F0C701"
    "BDE8F0B3F72EC1F0C701BEE8F0208EB3F736C1F0C701BAE8F0B3F737C1F0C701"
    "BBE8F0B3F738C1F0C701BCE8F0B3F739C1F0C701BDE8F0B3F732C1F0C701BEE8"
    "F0205AB3F730C1F0C701BDE8F0B3F735C1F0C701BEE8F0B3F72FC1F1C701BCE8"
    "F1B3F72EC1F0C701BAE800C701BBE800996DF0DB28710FF1DF235D05F0F6B3F7"
    "EE79F0C701BAE8F0650500F605F61801F1D3F9B3F7EE79F0C701BBE8F0B1E6F6"
    "C701B1E8F6E70000")
TELEMETRY4_PASS_AT = TELEMETRY3_PASS_AT
TELEMETRY4_PASS_PATCH = bytes.fromhex(
    "B301B0E8F73FF732B1D6F7C701B2E8F7B120F7C701B3E8F7C701B4E800C701B5"
    "E800B188F7C701B6E8F7B155F7C701B1E8F7B195F7C701B0E8F7B1FBF7C701B1"
    "E8F7B30197E8F6C701B7E8F632F60220F731F602206238F635C701B8E84EC701"
    "B9E84FA30170CDF0C701BAE8F0C701BBE8F1C701BCE8B9AC7FF0378D05B30148"
    "D3F0C701BDE8F0C701BEE87E228FA30192CAF0C701B8E8F0C701B9E8F1C701BA"
    "E89CC701BBE89AC701BCE85DC701BDE8C5C701BEE8C4226538F639A301A8CEF0"
    "C701B8E8F0C701B9E8F1A301CEC4F0C701BAE8F0C701BBE8F1A30118CCF0C701"
    "BCE8F0C701BDE8F1B3016DC8F0C701BEE8F02229A301B4CDF00803F0C701B8E8"
    "F0A301B6CDF00803F0C701B9E8F0A301B8CDF00803F0C701BAE8F0A301BACDF0"
    "0803F0C701BBE8F0B30104C8F0C701BCE8F0B30173C8F0C701BDE8F0B3012CC1"
    "F0C701BEE8F021D539F60730F602208B270738F643B301A5D3F0C701B8E8F0B3"
    "0124D2F0C701B9E8F0A30124CDF0C701BAE8F0C701BBE8F1B30126C1F0C701BC"
    "E8F0B3011DC5F0C701BDE8F0B30128C1F0C701BEE8F02185B30158D1F0C701B8"
    "E8F0B30180D2F0C701B9E8F0B30159D1F0C701BAE8F0B30188D2F0C701BBE8F0"
    "A3012ACDF0C701BCE8F0C701BDE8F1B3012DC1F0C701BEE8F02142A3010EC3F6"
    "692EC1F6D30B89E001F6D9050804F6D72AC701B8E800C701B9E802B301A9E8F0"
    "C701BAE8F0C701BBE800C701BCE800C701BDE800C701BEE8002102C701B8E8F6"
    "B301A8E8F0654000F099C0F0D305713FF017F011F190F0F1713FF198F6F1D302"
    "11F0C701A8E8F0C701B9E8F0ACF0F60904F67103F73EF03737F068B3F73AC1F0"
    "C701BAE8F0B3F73BC1F0C701BBE8F0B3F73CC1F0C701BCE8F0B3F73DC1F0C701"
    "BDE8F0B3F72EC1F0C701BEE8F0208EB3F736C1F0C701BAE8F0B3F737C1F0C701"
    "BBE8F0B3F738C1F0C701BCE8F0B3F739C1F0C701BDE8F0B3F732C1F0C701BEE8"
    "F0205AB3F730C1F0C701BDE8F0B3F735C1F0C701BEE8F0B3F72FC1F1C701BCE8"
    "F1B3F72EC1F0C701BAE800C701BBE800996DF0DB28710FF1DF235D05F0F6B3F7"
    "EE79F0C701BAE8F0650500F605F61801F1D3F9B3F7EE79F0C701BBE8F0B1E6F6"
    "C701B1E8F6E766FB")
TELEMETRY4_CLEAR_AT = 0x17DD8
TELEMETRY4_CLEAR_PATCH = bytes.fromhex(
    "B301C0E8F73FF737B1D7F7C701C2E8F7C701C3E800C701C4E800C701C5E800B1"
    "80F7C701C6E8F7C701A9E800B155F7C701C1E8F7B195F7C701C0E8F7E7CA6AB3"
    "01C1E8F731F7F5B155F7C701C1E8F7B301C7E8F79943F7D7E3B301C8E8F7994C"
    "F7D7D9B301C9E8F79952F7D7CFB301CAE8F79946F7D7C5B301CBE8F79941F7D7"
    "BBB301CCE8F79955F7D7B1B301CDE8F7994CF7D7A7B301CEE8F79954F7D79DB3"
    "01C1E8F739F795C701C7E800A12EC1F0C3010EC3F0EF5F34EF6131EFEA39EF72"
    "6CB301A9E8F017F0C701A9E8F0E7396A")
TELEMETRY4_CODE = {
    **TELEMETRY2_CODE,
    **{a + i: (0xFF, new[i])
       for a, (old, new) in TELEMETRY3_JUMPS.items() for i in range(3)},
    **{TELEMETRY4_AT + i: (0xFF, b) for i, b in enumerate(TELEMETRY4_PATCH)},
    **{TELEMETRY4_CLEAR_AT + i: (0xFF, b)
       for i, b in enumerate(TELEMETRY4_CLEAR_PATCH)},
    **{TELEMETRY4_PASS_AT + i: (0xFF, b)
       for i, b in enumerate(TELEMETRY4_PASS_PATCH)}}
RECIPES["fuel34b-adv8-swing6-throttle-gate-wot4-tel4"] = dict(
    RECIPES["fuel34b-adv8-swing6-throttle-gate-wot4"], code=TELEMETRY4_CODE)


# A fuel factor for each cylinder (the owner, 20/12/2026: the mask and the
# one map dropped for a correction of each cylinder's own; README, *A
# factor for each cylinder*; ecu/cylfuel.py builds, reads and predicts
# it). The factory's code looks one map up and gives its value to the
# cylinders of the mask at 0x06D8C and 1.0 to the rest. `CYL_FUEL_PATCH`
# stands in the branch that did that lookup (27 bytes at 0x1F095, the
# branch taken while the factor runs; the branch that sets all four to
# 1.0, and the loop it ends in, stay the original's): it calls the ECU's
# own map lookup four times, past its slot arithmetic (0x03CCC), each
# time on the map whose address stands in `CYL_FUEL_PTRS` for that
# cylinder, and stores the byte in the cylinder's cell, 0x048A + i (i
# the place in the firing order, as the mask's bits were).
#
# The four maps are the factory map's form -- its two axes copied from the
# original, six engine speeds by eight loads, 128 = 1.0 -- so that a
# cylinder may keep any of what the factory map gave it. Cylinder 1's
# stands in the factory map's own place, 0x092CC; 3's, 4's and 2's and
# the four addresses in the erased flash behind the balance block
# (0x0BE02-0x0BECF; the addresses on an even byte, as every word the
# ECU's code reads). The mask is read by nothing while the factor runs
# and goes back to the original's 05; the coolant's curve (0x092C0, all
# 128) is no longer looked up.
#
# **A byte of a map is the factor itself**: the factory's path doubled
# half the product of the map and the coolant's curve, so it could give
# even bytes alone (steps of 1.56 %); a cell here is given as it stands
# (0.78 %).
CYL_ORDER = (1, 3, 4, 2)               # the firing order: the ECU's index 0-3
FUEL_MAP = 0x092CC
CYL_FUEL_RPM = (800, 1000, 1480, 2000, 3000, 4000)
CYL_FUEL_LOAD = (36, 43, 50, 60, 70, 90, 110, 130)
CYL_FUEL_HEAD = FUEL_MAP_DATA - FUEL_MAP    # the two axes: 18 bytes
CYL_FUEL_SIZE = CYL_FUEL_HEAD + 48
CYL_FUEL_PTRS = 0x0BE02
CYL_FUEL_MAPS = {1: FUEL_MAP, 3: 0x0BE0A, 4: 0x0BE4C, 2: 0x0BE8E}
CYL_FUEL_FLASH = (CYL_FUEL_PTRS, 0x0BE8E + CYL_FUEL_SIZE)   # erased in the original
CYL_FUEL_CELLS = 0x048A                # RAM: the four factors, firing order
CYL_FUEL_LOOKUP = 0x3CCC               # the map lookup, past `ADD 1A,2A`
CYL_FUEL_AT = 0x1F095
CYL_FUEL_END = 0x1F0D0                 # where the factory's loop ends
#: what the patch replaces: the lookup of the coolant's curve and of the
#: map, their product doubled and held at 255 (the guard `shaped` reads)
CYL_FUEL_OLD = bytes.fromhex(
    "A18A001AEFAB4BB01DF0A18C001AEF234C7C1DF074F1F1D303B1FF")
CYL_FUEL_PATCH = bytes.fromhex(
    "AD03F8A0F81A641A1A6502BE1AEF274CC7F98A041D05F8DBEA2020")
CYL_FUEL_CODE = {CYL_FUEL_AT + i: (old, new) for i, (old, new)
                 in enumerate(zip(CYL_FUEL_OLD, CYL_FUEL_PATCH))}
# `...-tel5` (the owner, 20/12/2026, on the audit's A012.5: the four idle
# bytes changed without another write; README, *The idle's four bytes
# chosen over CAN*; m59tel.py `tel5()`, `_fuel`, `build_wrap`, which
# assemble the same bytes): the clearing's code in bank 5 again, three
# bytes longer, with the selection's code behind it; the wrapper round
# the map lookup in bank 7's erased flash; the per-cylinder loop's call
# turned to it. Only in a recipe of cyl_recipes.json marked `select`
# (`cylfuel_recipe`), which writes the table of the rows of 1,480 rpm at
# `FUELSEL_ROWS` from its maps as well.
TELEMETRY5_CLEAR_AT = TELEMETRY4_CLEAR_AT
TELEMETRY5_CLEAR_PATCH = bytes.fromhex(
    "B301C0E8F73FF73AB1D7F7C701C2E8F7C701C3E800C701C4E800C701C5E800B1"
    "80F7C701C6E8F7C701A9E800B155F7C701C1E8F7B195F7C701C0E8F7E79400E7"
    "ED00B301C1E8F731F7F2B155F7C701C1E8F7B301C7E8F79943F7D7E3B301C8E8"
    "F7994CF7D7D6B301C9E8F79952F7D7CCB301CAE8F79946F7D7C2B301CBE8F799"
    "41F7D7B8B301CCE8F79955F7D7AEB301CDE8F7994CF7D7A4B301CEE8F79954F7"
    "D79AB301C1E8F739F792C701C7E800A12EC1F0C3010EC3F0EF5C34EF5E31EFE7"
    "39EF6F6CB301A9E8F017F0C701A9E8F0E7366AB301D0E8F73FF73FB1D6F7C701"
    "D2E8F7B140F7C701D3E8F7C701D4E800C701D5E800B188F7C701D6E8F7B155F7"
    "C701D1E8F7EFC600C701D8E800C701DDE800B195F7C701D0E8F7B301DED0F771"
    "0FF7D708B1E6F7C701D1E8F7E7DA69B301C7E8F79946F7D7E1B301C8E8F6AD05"
    "F0B3F1C8E8F7C7F1A9E8F7E0F0F3B301C1E8F739F7C4B1FBF7C701D1E8F7B301"
    "AEE8F7C701D8E8F79800F7DF529B01DDE8F7DFB09902F6DF379901F6D741AD04"
    "F0B3F1A9E8F7997CF7D334998DF7DB2FE0F0EEAD04F0B3F1A9E8F7C7F1D8E8F7"
    "E0F0F3B151F7C701D7E8F7EF42002003EF1B00B301AEE8F7C701DDE8F72765B3"
    "01D7E8F79108F7C701D7E8F72756AD04F0ACF0F664F6F6A3F700BEF6B3F61AF7"
    "C7F1D8E8F7E0F0E9B150F7C701D7E8F7B1FFF77B01D9E8F77B01DAE8F77B01DB"
    "E8F77B01DCE8F7C701DEE8F7F0")
FUELSEL_WRAP_AT = 0x1FE5C
FUELSEL_WRAP = bytes.fromhex(
    "B301D7E8F171F7F19951F1D73EB301DEE8F17701D9E8F17701DAE8F17701DBE8"
    "F17701DCE8F199FFF1D720B3F9D9E8F1997CF1D316998DF1DB11B0A4F09925F0"
    "DB09991AF0DB07B0F11DF0E7223EA1D0BEE0A1E0001AEF173EB0F1E311E2ACF0"
    "E4691900E4A10C00E668E21CD30A6CE41C8CE61C64E21CF0031C6CE41C8CE61C"
    "481CE21CF0")
FUELSEL_CALL_AT = 0x1F0A2              # the loop's LCALL 03CCC, in CYL_FUEL_PATCH
FUELSEL_CALL = bytes.fromhex("EFB70D")
#: the per-cylinder loop as a `...-tel5` image holds it
CYL_FUEL_PATCH5 = (CYL_FUEL_PATCH[:FUELSEL_CALL_AT - CYL_FUEL_AT] + FUELSEL_CALL
                   + CYL_FUEL_PATCH[FUELSEL_CALL_AT - CYL_FUEL_AT + len(FUELSEL_CALL):])
FUELSEL_ROWS = (0x0BED0, 0x0BF00)      # erased in the original, before the 0xBF00 word
FUELSEL_ROWS_X = 2                     # the maps' row of 1,480 rpm
TELEMETRY5_CODE = {
    **{TELEMETRY5_CLEAR_AT + i: (0xFF, b) for i, b in enumerate(TELEMETRY5_CLEAR_PATCH)},
    **{FUELSEL_WRAP_AT + i: (0xFF, b) for i, b in enumerate(FUELSEL_WRAP)},
    **{FUELSEL_CALL_AT + i: (CYL_FUEL_OLD[FUELSEL_CALL_AT - CYL_FUEL_AT + i], b)
       for i, b in enumerate(FUELSEL_CALL)}}

# `...-tel6` (the owner, 20/12/2026: the audit's tel6 brief taken up, its
# ECU part alone; README, *The idle's four bytes saved*; m59tel.py
# `tel6()`, `build_sel`, `build_tramp`, which assemble the same bytes):
# `...-tel4`'s frames as they are; the clearing's code in bank 5 again,
# handing every frame on 0x6B8 that is not the clearing's, and every
# burst before the start, to bank 8 through a trampoline in the common
# area; patch A's way out (two bytes) to the status's own window; the
# dispatcher's jump into bank 8 (`TEL6_HOOK`) to the status of the
# running engine; the wrapper reading the format 6 status. The records'
# compatibility and the release at `TEL6_DATA_AT` are the recipe's
# (`cylfuel_bytes`, `save`): only in a recipe of cyl_recipes.json marked
# `save` with its `release`.
TELEMETRY6_CLEAR_AT = TELEMETRY4_CLEAR_AT
TELEMETRY6_OUT_AT = 0x1791D            # patch A's way out: LJMP to the status's window
TELEMETRY6_OUT = bytes.fromhex("D205")
TELEMETRY6_CLEAR_PATCH = bytes.fromhex(
    "B301C0E8F73FF73AB1D7F7C701C2E8F7C701C3E800C701C4E800C701C5E800B1"
    "80F7C701C6E8F7C701A9E800B155F7C701C1E8F7B195F7C701C0E8F7E79900E7"
    "9100B301C1E8F731F7F2B155F7C701C1E8F7B301C7E8F79943F7D7E3B301C8E8"
    "F7994CF7D7D6B301C9E8F79952F7D7CCB301CAE8F79946F7D7C2B301CBE8F799"
    "41F7D7B8B301CCE8F79955F7D7AEB301CDE8F7994CF7D7A4B301CEE8F79954F7"
    "D79AB301C1E8F739F792C701C7E800A12EC1F0C3010EC3F0EF5C34EF5E31EFE7"
    "39EF6F6CB301A9E8F017F0C701A9E8F0E7366AB101F7200211F7C701AEE8F7B3"
    "01D0E8F737F72CB301ADE8F79900F7DF0DC701ADE800B1E6F7C701D1E8F7B301"
    "DED0F7710FF7990FF7D708B101F7C701ADE8F7EFE26DE7F069B301D0E8F73FF7"
    "08C701AEE800EFCF6DB301ADE8F79900F7DF21A3019A1FF07B01A7E8F1990AF1"
    "D3129914F1DB0DC701ADE800B1E6F7C701D1E8F7E7B269")
FUELSEL6_WRAP = bytes.fromhex(
    "B301D7E8F171F3F19961F1DF059962F1D720B3F9D9E8F1997CF1D316998DF1DB"
    "11B0A4F09925F0DB09991AF0DB07B0F11DF0E73B3EA1D0BEE0A1E0001AEF303E"
    "B0F1E311E2ACF0E4691900E4A10C00E668E21CD30A6CE41C8CE61C64E21CF003"
    "1C6CE41C8CE61C481CE21CF0")
TEL6_TRAMP_AT = 0x06CD0                # common area: the call into bank 8
TEL6_TRAMP = bytes.fromhex(
    "B30141E0F6C8F671F0F69108F6C70140E0F6EF1B7CCCF6C70140E0F6F0")
TEL6_SEL_AT = 0x22900                  # bank 8: erased flash in the original
TEL6_SEL = bytes.fromhex(
    "C8F2C8F4B301D0E8F737F703E7BA00B1D6F7C701D2E8F7B140F7C701D3E8F7C7"
    "01D4E800C701D5E800B188F7C701D6E8F7B155F7C701D1E8F7EFC702C701AAE8"
    "00B301F2E8F73FF708B15AF7C701AAE8F7EF4A05B301CA6CF7C701D8E8F7C701"
    "DDE800C701ABE800B301AAE8F7995AF7D734B30195C5F79900F7D72AA301E6C4"
    "F2898AC5F2D31F8994C5F2DB19B3F200F79951F7DF10B1FFF7C701ABE8F7B1A5"
    "F7C70120C7F7EFD804B301D7E8F790F6F7C701D7E8F7EF3505B101F7C701ADE8"
    "F7B195F7C701D0E8F7B301AAE8F7995AF7D741338C19B1A5F7C70120C7F7B301"
    "ABE8F799FFF7DF2CC701ABE8002025B30120C7F799A5F7D71BB301ABE8F799FF"
    "F7DF1117F7C701ABE8F799C8F7D305C70120C700EF6A04B301D7E8F771FBF790"
    "F6F79B01D7E8F7DF20B1FBF6C701D1E8F6C701D7E8F7EFB504EFD204200BB101"
    "F7C701ADE8F7E70501B301AEE8F79900F7DFF3B301C7E8F79946F7D7E9AD08F0"
    "B3F1C6E8F7C7F1F6E8F7E0F0F3B301C1E8F739F7D1A1F7E8F2B107F4EFAC049B"
    "01FEE8F5D7C0B301FDE8F79900F7DFB69B01DDE8F7DFA7B1FBF6C701D1E8F6C7"
    "01DDE8F7EFDA039900F6D77CB301F8E8F79961F7DF4C9962F7DF2B9963F7D768"
    "B301F9E8F79301FAE8F79301FBE8F79301FCE8F7D752EFC1029900F5D74AB100"
    "F6EFBA03204FA1F9E8F2EF83029900F5D736EFA5029900F5D72EB102F6EF9E03"
    "2033A1F9E8F2EF67029900F5D71AAD04F0B3F1F8E8F7C7F1D8E8F7E0F0F3B161"
    "F7C701D7E8F7200DB301D7E8F79108F7C701D7E8F7EF4903B301D7E8F771FBF7"
    "90F6F7C701D7E8F7EFA303EFC003CCF4CCF2F0C8F6B301D0E8F73FF74FB301D7"
    "E8F771F0F79960F7D70DC8F2C8F4EF8D03CCF4CCF2DF03E78400B1D6F7C701D2"
    "E8F7B140F7C701D3E8F7C701D4E800C701D5E800B188F7C701D6E8F7B155F7C7"
    "01D1E8F7B195F7C701D0E8F7B301D7E8F73AF723C8F2C8F4B1FBF6C701D1E8F6"
    "9104F7C701D7E8F7EF2303B1F7F6C701D1E8F6CCF4CCF2B301AAE8F7995AF7D7"
    "08B1A5F7C70120C7F7B301DED0F7710FF79908F7D708B1E6F7C701D1E8F7CCF6"
    "E7FDD3C701F2E800A10AC7F2B106F4EF0D039900F5D72DA11AC7F2B106F4EFFE"
    "029900F5D71EA121C7F2B15FF4EFEF029900F5D70FB30120C7F69900F6DF0899"
    "A5F6DF03E7AB00B30100C7F69900F6DF23996AF6D7EEA100C7F2EFA300B301F2"
    "E8F69900F5D7059101F620039104F6C701F2E8F6B30110C7F69900F6DF23996A"
    "F6D7C1A110C7F2EF7600B301F2E8F69900F5D7059102F620039108F6C701F2E8"
    "F6B301F2E8F6710CF6D74FB301F2E8F69901F6DF239902F6DF249903F6DF0601"
    "F0B100F6F0B30113C7F67B0103C7F6DF299980F6DF24D306A100C7F02004A110"
    "C7F0B3F004F69901F6B102F6DF03B100F6F0B180F6C701F2E8F601F0B103F6F0"
    "B101F5B3F200F6996AF6D763B3F201F69B01C86CF6D758B3F202F69B01C96CF6"
    "D74DB3F203F69900F6DF44C8F2B109F4EFF801CCF2B3F209F698F5F6B101F5D7"
    "2EB3F204F69902F6DF119901F6D720C8F2650500F2EF1800CCF2F0B3F205F693"
    "F206F693F207F693F208F6D70211F5F0B101F501F0B104F4AEF3F6997CF6D319"
    "998DF6DB1464F6F0E0F4ED69F001F0D308893000F0D90211F5F0EF66FEB301F2"
    "E8F737F703E7D5009903F6D70CC70100C700C70110C70020188800F0DF13B3F0"
    "03F717F7D70217F7A1108EF268F0F22007A100C7F2B101F7C7F20000B301C86C"
    "F6C7F201F6B301C96CF6C7F202F6C7F203F7B301F8E8F67961F6C7F204F6B301"
    "F9E8F6C7F205F6B301FAE8F6C7F206F6B301FBE8F6C7F207F6B301FCE8F6C7F2"
    "08F6C8F2650100F2B108F4B111F5EFFC00CCF2C7F209F5B16AF6C7F200F6C8F2"
    "EFC0FDCCF288F2F0D72FB3F005F69B01F9E8F6D724B3F006F69B01FAE8F6D719"
    "B3F007F69B01FBE8F6D70EB3F008F69B01FCE8F6D70311F5F0C7F20000B101F5"
    "F0B104F6B301AAE8F7995AF7D70F3B8C0CB30120C7F799A5F7DF0211F6F0B0F6"
    "F79160F7C701D7E8F79902F6D725B3F005F7C701D9E8F7B3F006F7C701DAE8F7"
    "B3F007F7C701DBE8F7B3F008F7C701DCE8F7F0AD04F0ACF0F664F6F6A3F700BE"
    "F6B3F61AF7C7F1D8E8F7E0F0E9F0A1D7E8F2B107F4EF3300C701DEE8F5F0A1D7"
    "E8F2B107F4EF23009B01DEE8F5F0B1F7F6C701D1E8F6B101F6C701ADE8F6F011"
    "F5B2F3F690F6F5E0F4F7F011F5B2F3F694F6F5B108F61901F5D3039507F5E0F6"
    "F5E0F4E9F0")
TEL6_HOOK = {0x0230E: (bytes.fromhex("E7EF9C"), bytes.fromhex("E742C8"))}
TEL6_DATA_AT = 0x06CC8                 # the records' compatibility (2 bytes), the release
TELEMETRY6_CODE = {
    **{TELEMETRY6_OUT_AT + i: (0xFF, b) for i, b in enumerate(TELEMETRY6_OUT)},
    **{TELEMETRY6_CLEAR_AT + i: (0xFF, b) for i, b in enumerate(TELEMETRY6_CLEAR_PATCH)},
    **{FUELSEL_WRAP_AT + i: (0xFF, b) for i, b in enumerate(FUELSEL6_WRAP)},
    **{FUELSEL_CALL_AT + i: (CYL_FUEL_OLD[FUELSEL_CALL_AT - CYL_FUEL_AT + i], b)
       for i, b in enumerate(FUELSEL_CALL)},
    **{TEL6_TRAMP_AT + i: (0xFF, b) for i, b in enumerate(TEL6_TRAMP)},
    **{TEL6_SEL_AT + i: (0xFF, b) for i, b in enumerate(TEL6_SEL)},
    **{a + i: (old[i], new[i]) for a, (old, new) in TEL6_HOOK.items() for i in range(3)}}

# `...-tel7` (the owner, 21/12/2026: "start on C15" -- proposals.md's C15
# until then, the front probe by cylinder; README, *The front probe at
# every conversion*): `...-tel6`'s code byte for byte, the dispatcher's
# jump into bank 8 turned to 199 bytes behind bank 8's part, which keep
# the front probe of each pass of the running engine in message object
# 14 -- the probe is converted once in 10 ms, a pass comes every 10 ms --
# and send the last six as 0x6B3 once in 40 ms, then go on to
# `...-tel6`'s own `run`. m59tel.py assembles it (`build_ring`); the
# bytes are kept here fixed, test_m59tel.py holds the two together.
TEL7_RING_AT = 0x23000                 # bank 8: erased flash behind TEL6_SEL
TEL7_RING = bytes.fromhex(
    "C8F6B301E0E8F73FF732B1D6F7C701E2E8F7B160F7C701E3E8F7C701E4E800C7"
    "01E5E800B188F7C701E6E8F7B155F7C701E1E8F7B195F7C701E0E8F7B1FBF7C7"
    "01E1E8F7B301E9E8F7C701E8E8F7B301EAE8F7C701E9E8F7B301EBE8F7C701EA"
    "E8F7B301ECE8F7C701EBE8F7B301EDE8F7C701ECE8F7B30116C8F7C701EDE8F7"
    "B301DED0F79B01E7E8F7DF2E7103F79902F7D726B301DED0F7C701E7E8F7B02C"
    "F779A2F771FCF7903EF7C701EEE8F7B1E6F7C701E1E8F7E70800B1F7F7C701E1"
    "E8F7CCF6E78CFA")
TEL7_HOOK = {0x0230E: (bytes.fromhex("E7EF9C"), bytes.fromhex("E7EFCC"))}
TELEMETRY7_CODE = {
    **TELEMETRY6_CODE,
    **{TEL7_RING_AT + i: (0xFF, b) for i, b in enumerate(TEL7_RING)},
    **{a + i: (old[i], new[i]) for a, (old, new) in TEL7_HOOK.items() for i in range(3)}}

# `...-tel8` (the owner, 21/12/2026: proposals.md's C18 taken up -- "always
# learning, the learnt four kept, the requests kept and switching it off,
# 0x6B2 as today" -- and C16's SET with the engine running beside it;
# README, *The idle's bytes trimmed by the ECU*): `...-tel7`'s frames,
# clearing and ring, and **the idle's four bytes trimmed by the ECU
# itself** from each cylinder's own roughness. The wrapper takes object
# 13's four for the ECU's own source too (`FUELSEL8_WRAP`, the length of
# `...-tel6`'s); bank 8's part keeps the trim's four in a record of their
# own, takes the request that fixes the image's four, and goes on from
# `run` to the trim's part behind the ring (`TEL8_TRIM`: 1,182 bytes), which
# judges a SET with the engine running, sums the roughness of a window
# and steps; the ring's last jump follows `run`, which moved. **From
# release 5** (the audit's A016, 21/12/2026; release 4 was never written):
# the sums are words at even addresses of the kept window, a status is
# held to its CRC before a step and before every seal and every send, a
# record of the ECU's own four to the trim's limits, a request to eight
# received bytes, a SET with the engine running to a standing idle. **From
# release 6** (the audit's A017.1; release 5 was never written): the
# running engine takes object 13 back after the ECU's own set-up has
# cleared it whatever its data -- a status that is not whole as the
# fault's state, where release 5 left it alone and fed by it. The trim's
# three limits at `TEL8_DATA_AT` -- the highest road speed, the highest
# engine speed, the least coolant an evaluation is summed at -- are the
# recipe's (`cylfuel_bytes`, `trim`), beside the compatibility and the
# release. m59tel.py assembles every part (`tel8()`, `build_wrap`,
# `build_sel`, `build_ring`, `build_trim`); test_m59tel.py holds the two
# together.
FUELSEL8_WRAP = bytes.fromhex(
    "B301D7E8F171F3F19963F1DB259960F1D320B3F9D9E8F1997CF1D316998DF1DB"
    "11B0A4F09925F0DB09991AF0DB07B0F11DF0E73B3EA1D0BEE0A1E0001AEF303E"
    "B0F1E311E2ACF0E4691900E4A10C00E668E21CD30A6CE41C8CE61C64E21CF003"
    "1C6CE41C8CE61C481CE21CF0")
TEL8_SEL = bytes.fromhex(
    "C8F2C8F4B301D0E8F737F703E7BA00B1D6F7C701D2E8F7B140F7C701D3E8F7C7"
    "01D4E800C701D5E800B188F7C701D6E8F7B155F7C701D1E8F7EF4C03C701AAE8"
    "00B301F2E8F73FF708B15AF7C701AAE8F7EFD605B301CA6CF7C701D8E8F7C701"
    "DDE800C701ABE800B301AAE8F7995AF7D734B30195C5F79900F7D72AA301E6C4"
    "F2898AC5F2D31F8994C5F2DB19B3F200F79951F7DF10B1FFF7C701ABE8F7B1A5"
    "F7C70120C7F7EF6405B301D7E8F790F6F7C701D7E8F7EFDC05B101F7C701ADE8"
    "F7B195F7C701D0E8F7B301AAE8F7995AF7D757B30178C7F793017AC7F7DF0AC7"
    "0178C700C7017AC700338C19B1A5F7C70120C7F7B301ABE8F799FFF7DF2CC701"
    "ABE8002025B30120C7F799A5F7D71BB301ABE8F799FFF7DF1117F7C701ABE8F7"
    "99C8F7D305C70120C700EFE004B301D7E8F771FBF790F6F79B01D7E8F7DF31B1"
    "FBF6C701D1E8F6EF260BEFC004B301D7E8F771FBF790F6F7C701D7E8F7EF3505"
    "EF5205200BB101F7C701ADE8F7E74601B301AEE8F79900F7DFF3B301C7E8F799"
    "46F7D7E9B301C6E8F771F0F79980F7D7DCAD08F0B3F1C6E8F7C7F1F6E8F7E0F0"
    "F3B301C1E8F739F7C4A1F7E8F2B107F4EF1F059B01FEE8F5D7B3B301FDE8F799"
    "00F7DFA99B01DDE8F7DF9AB1FBF6C701D1E8F6EF9A0AB301FDE8F7C701DDE8F7"
    "EF2A049900F6D742B301F8E8F79961F7DF789962F7DF579964F7DF319963F7D7"
    "29B301F9E8F79301FAE8F79301FBE8F79301FCE8F7D713EF6004EF09039900F5"
    "D708B100F6EF02042073E76300B301F9E8F79301FAE8F79301FBE8F79301FCE8"
    "F7D7E7EF3404B162F7C701F8E8F7A1F9E8F2EFA7029900F5D736EFC9029900F5"
    "D72EB102F6EFC2032033A1F9E8F2EF8B029900F5D71AAD04F0B3F1F8E8F7C7F1"
    "D8E8F7E0F0F3B161F7C701D7E8F7200DB301D7E8F79108F7C701D7E8F7EF6D03"
    "B301D7E8F771FBF790F6F7C701D7E8F7EFE203EFFF03CCF4CCF2F0C8F6B301D0"
    "E8F73FF753C8F0C8F2C8F4B301D7E8F771F0F79960F7DF05EF9A092003EF9009"
    "CCF4CCF2CCF0B1D6F7C701D2E8F7B140F7C701D3E8F7C701D4E800C701D5E800"
    "B188F7C701D6E8F7B155F7C701D1E8F7B195F7C701D0E8F7B301D7E8F73AF72F"
    "C8F2C8F4B1FBF6C701D1E8F6C8F0EF3F09CCF0B301D7E8F79104F7C701D7E8F7"
    "EF5203B1F7F6C701D1E8F6CCF4CCF2B301AAE8F7995AF7D708B1A5F7C70120C7"
    "F7B301DED0F7710FF79908F7D717C8F0C8F2C8F4EFF908CCF4CCF2CCF0B1E6F7"
    "C701D1E8F7E77804C701F2E800A10AC7F2B106F4EF2F039900F5D73CA11AC7F2"
    "B106F4EF20039900F5D72DA121C7F2B14FF4EF11039900F5D71EA17BC7F2B105"
    "F4EF02039900F5D70FB30120C7F69900F6DF0899A5F6DF03E7AB00B30100C7F6"
    "9900F6DF23996AF6D7EEA100C7F2EFA300B301F2E8F69900F5D7059101F62003"
    "9104F6C701F2E8F6B30110C7F69900F6DF23996AF6D7C1A110C7F2EF7600B301"
    "F2E8F69900F5D7059102F620039108F6C701F2E8F6B301F2E8F6710CF6D74FB3"
    "01F2E8F69901F6DF239902F6DF249903F6DF0601F0B100F6F0B30113C7F67B01"
    "03C7F6DF299980F6DF24D306A100C7F02004A110C7F0B3F004F69901F6B102F6"
    "DF03B100F6F0B180F6C701F2E8F601F0B103F6F0B101F5B3F200F6996AF6D75B"
    "B3F201F69B01C86CF6D750B3F202F69B01C96CF6D745B3F203F69900F6DF3CC8"
    "F2B109F4EF0B02CCF2B3F209F698F5F6B101F5D726B3F204F69902F6DF119901"
    "F6D718C8F2650500F2EF1000CCF2F0C8F2650500F2EFC606CCF2F0F0B101F501"
    "F0B104F4AEF3F6997CF6D319998DF6DB1464F6F0E0F4ED69F001F0D308893000"
    "F0D90211F5F0EF5FFEB301F2E8F737F703E7D5009903F6D70CC70100C700C701"
    "10C70020188800F0DF13B3F003F717F7D70217F7A1108EF268F0F22007A100C7"
    "F2B101F7C7F20000B301C86CF6C7F201F6B301C96CF6C7F202F6C7F203F7B301"
    "F8E8F67961F6C7F204F6B301F9E8F6C7F205F6B301FAE8F6C7F206F6B301FBE8"
    "F6C7F207F6B301FCE8F6C7F208F6C8F2650100F2B108F4B111F5EF1701CCF2C7"
    "F209F5B16AF6C7F200F6C8F2EFB9FDCCF288F2F0D72FB3F005F69B01F9E8F6D7"
    "24B3F006F69B01FAE8F6D719B3F007F69B01FBE8F6D70EB3F008F69B01FCE8F6"
    "D70311F5F0C7F20000B101F5F0B104F6B301AAE8F7995AF7D70F3B8C0CB30120"
    "C7F799A5F7DF0211F6F0B0F6F79160F7C701D7E8F78800F0DF25B3F005F7C701"
    "D9E8F7B3F006F7C701DAE8F7B3F007F7C701DBE8F7B3F008F7C701DCE8F7F0AD"
    "04F0ACF0F664F6F6A3F700BEF6B3F61AF7C7F1D8E8F7E0F0E9F0AD04F0ACF0F6"
    "64F6F6A3F700BEF6B3F61AF7C7F1F8E8F7E0F0E9F0A1D7E8F2B107F4EF3300C7"
    "01DEE8F5F0A1D7E8F2B107F4EF23009B01DEE8F5F0B1F7F6C701D1E8F6B101F6"
    "C701ADE8F6F011F5B2F3F690F6F5E0F4F7F011F5B2F3F694F6F5B108F61901F5"
    "D3039507F5E0F6F5E0F4E9F0")
TEL8_RING = TEL7_RING[:-3] + bytes.fromhex("E7F4FA")
TEL8_TRIM_AT = 0x23100                 # bank 8: erased flash behind the ring
TEL8_TRIM = bytes.fromhex(
    "C8F0C8F2C8F4B301C0E8F73FF732B1D7F7C701C2E8F7C701C3E800C701C4E800"
    "C701C5E800B180F7C701C6E8F7B155F7C701C1E8F7B195F7C701C0E8F7E7E600"
    "B301C1E8F731F7F5B155F7C701C1E8F7B301C7E8F79946F7D7E3B301C6E8F771"
    "F0F79980F7D7D6AD08F0B3F1C6E8F7C7F1F6E8F7E0F0F3B301C1E8F739F7BEA1"
    "F7E8F2B107F4EF49FE9B01FEE8F5D7ADB301FDE8F79900F7DFA3B301D0E8F637"
    "F69B9B01DDE8F7DF94B1FBF6C701D1E8F6EFBC03B301FDE8F7C701DDE8F7B301"
    "F8E8F79961F7D746B301AAE8F7995AF7D73CB30133D2F79B01CB6CF7D930B0A4"
    "F79B01CC6CF7D926A1F9E8F2EF0DFC9900F5D71AAD04F0B3F1F8E8F7C7F1D8E8"
    "F7E0F0F3B165F7C701D7E8F7200DB301D7E8F79108F7C701D7E8F7EF77FDB1F7"
    "F6C701D1E8F6B301D0E8F737F774B301D7E8F771F7F79964F7D767B301AAE8F7"
    "995AF7D75DB301ADCBF77138F79B0179C7F7DF4EC70179C7F7B30104C8F732F7"
    "44B30112C0F730F73CB301F8CBF73FF734B0A4F79B01CC6CF7D92AB30133D2F7"
    "9B01CB6CF7D91EB09BF79B01CD6CF7D314B3017AC7F79920F7DB1117F7C7017A"
    "C7F7E70E02C7017AC70027F6B30178C7F79900F7D714C30170C700C30172C700"
    "C30174C700C30176C700A301F0CBF6650080F6891078F6DB04A11078F689F187"
    "F6D304A1F087F6690078F60804F6A30170C7F264F6F2C30170C7F2A301F2CBF6"
    "650080F6891078F6DB04A11078F689F187F6D304A1F087F6690078F60804F6A3"
    "0172C7F264F6F2C30172C7F2A301F4CBF6650080F6891078F6DB04A11078F689"
    "F187F6D304A1F087F6690078F60804F6A30174C7F264F6F2C30174C7F2A301F6"
    "CBF6650080F6891078F6DB04A11078F689F187F6D304A1F087F6690078F60804"
    "F6A30176C7F264F6F2C30176C7F2B30178C7F717F7C70178C7F79900F7DF03E7"
    "1101EFCB019900F5DF0BB1F7F6C701D1E8F6E7FE00A30170C7F2A0F2F401F0A3"
    "0172C7F688F6F2DB06A0F6F2B101F088F4F6DB06A0F6F4B101F1A30174C7F688"
    "F6F2DB06A0F6F2B102F088F4F6DB06A0F6F4B102F1A30176C7F688F6F2DB06A0"
    "F6F2B103F088F4F6DB06A0F6F4B103F168F4F289CD04F2D399ACF1F2ACF0F0B3"
    "01D9E8F7C701F9E8F7B301DAE8F7C701FAE8F7B301DBE8F7C701FBE8F7B301DC"
    "E8F7C701FCE8F7B3F1F9E8F717F7C7F1F9E8F7B3F3F9E8F77901F7C7F3F9E8F7"
    "A1F9E8F2EF57009900F5D747B163F7C701F8E8F7EFAFF99900F5D737B1FBF6C7"
    "01D1E8F6B3F005F7C701D9E8F7B3F006F7C701DAE8F7B3F007F7C701DBE8F7B3"
    "F008F7C701DCE8F7EFEAFAB1F7F6C701D1E8F6CCF4CCF2CCF0CCF6E742CB01F4"
    "AEF3F6997CF6D34C998DF6DB47A30102BEF0B3F01AF0ACF0F068F0F664F6F465"
    "0400F6890800F6D92BAEF3F6997CF6D323998DF6DB1EA30104BEF0B3F01AF0AC"
    "F0F068F0F664F6F4650400F6890800F6D9022004B101F5F0AEF3F6997CF6D3F4"
    "998DF6DBEFA30106BEF0B3F01AF0ACF0F068F0F664F6F4650400F6890800F6D9"
    "D3AEF3F6997CF6D3CB998DF6DBC6A30108BEF0B3F01AF0ACF0F068F0F664F6F4"
    "650400F6890800F6D9AA8800F4D7A5F0EF32FADF26B1FBF6C701D1E8F601F0B1"
    "07F6EFA5F9B301CA6CF7C701D8E8F7C701DDE800EFFEF9B101F5F011F5F0")
TEL8_DATA_AT = TEL6_DATA_AT + 3        # the trim's limits: speed, engine speed, coolant
TELEMETRY8_CODE = {
    **TELEMETRY7_CODE,
    **{FUELSEL_WRAP_AT + i: (0xFF, b) for i, b in enumerate(FUELSEL8_WRAP)},
    **{TEL6_SEL_AT + i: (0xFF, b) for i, b in enumerate(TEL8_SEL)},
    **{TEL7_RING_AT + i: (0xFF, b) for i, b in enumerate(TEL8_RING)},
    **{TEL8_TRIM_AT + i: (0xFF, b) for i, b in enumerate(TEL8_TRIM)}}
# -- the trim with **a target of each cylinder's own** (the owner,
# 22/12/2026; README, *The trim's target*): the rule levels each
# cylinder's mean roughness to its target and not to nought. `...-tel8`'s
# code with one call turned -- at a window's end, to `t_goal` -- and
# `t_goal` behind the trim: 99 bytes that add four words of the recipe
# to the window's four sums, each held at 0xFFFF, and go on into the
# routine the call was for. The four words at `TEL8_TARGET_AT`, under
# the release's bytes, are the recipe's (`cylfuel_bytes`, `target`;
# `m59tel.target_data`). m59tel.py assembles it inside `target()`.
TEL8_GOAL_CALL = (TEL8_TRIM_AT + 0x2A3, 0xCB, 0xF9)   # the call's low byte: `sound`, `t_goal`
TEL8_GOAL_AT = TEL8_TRIM_AT + len(TEL8_TRIM)
TEL8_GOAL = bytes.fromhex(
    "A30170C7F2A301C06CF664F6F2D304A1FFFFF2C30170C7F2A30172C7F2A301C2"
    "6CF664F6F2D304A1FFFFF2C30172C7F2A30174C7F2A301C46CF664F6F2D304A1"
    "FFFFF2C30174C7F2A30176C7F2A301C66CF664F6F2D304A1FFFFF2C30176C7F2"
    "E76FFF")
TEL8_TARGET_AT = TEL6_DATA_AT - 8      # the targets: four words, the firing order
assert TEL8_TRIM[TEL8_GOAL_CALL[0] - TEL8_TRIM_AT] == TEL8_GOAL_CALL[1]
TELEMETRY8T_CODE = {
    **TELEMETRY8_CODE,
    TEL8_GOAL_CALL[0]: (0xFF, TEL8_GOAL_CALL[2]),
    **{TEL8_GOAL_AT + i: (0xFF, b) for i, b in enumerate(TEL8_GOAL)}}

# Recipes with it are kept as data, like the spark map's, in
# cyl_recipes.json beside this file (ecu/cylfuel.py writes them):
#
#     {"NAME": {"from": "a recipe above or a stored one",
#               "maps": {"1": [[8 bytes] x 6], "3": ..., "4": ..., "2": ...},
#               "why": "..."}}
#
# -- each cylinder's whole map, a row an engine speed. Such a recipe
# holds every cell of its `from` but the mask's and the factory map's,
# the patch beside whatever code its `from` has, and the four maps.
# `"select": true` makes it a `...-tel5` image (above): its `from` must
# send `...-tel4`'s frames, and each map's rows of 800 and 1,000 rpm must
# hold one byte throughout -- the byte a request replaces. `"save": N`
# (1-255, no other stored recipe's) makes it a `...-tel6` image in its
# place, on the same conditions: N is the release its status sends in b1,
# written at `TEL6_DATA_AT` with the compatibility its records are bound
# to (`m59tel.compat_of`). `"probe": true` beside `"save"` makes it a
# `...-tel7` image: `...-tel6`'s code and the front probe's frame 0x6B3
# (`TELEMETRY7_CODE`). `"trim": {"speed": KMH, "rpm": RPM, "coolant": C or
# null}` beside both makes it a `...-tel8` image (`TELEMETRY8_CODE`): the
# ECU trims the idle's four itself, an evaluation summed up to that road
# speed (0: standing alone) and engine speed and from that coolant (null:
# any) -- the three bytes at `TEL8_DATA_AT` (`m59tel.trim_data`); its
# records are bound to another compatibility than `...-tel7`'s with the
# same maps (the wrapper's meaning changed). `"target": {"1": UNITS, ...}`
# beside `"trim"` gives the trim a target of each cylinder's own
# (`TELEMETRY8T_CODE`): the mean roughness the rule leaves that cylinder
# at, in units, less the others' -- a cylinder left out stands at 0 --
# the four words at `TEL8_TARGET_AT` (`m59tel.target_data`); the records'
# compatibility is as without it.
CYL_RECIPES = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "cyl_recipes.json")

# `...-tel9` (the owner, 23/12/2026: the frames made anew and the spark and
# the fuel moved over CAN, in one write; frames.md, docs/proposals.md C32):
# `...-tel8`'s records, requests, trim and wrapper with m59bus.py's three
# frames in the place of 0x6B0, 0x6B1 and 0x6B3, and m59tune.py's
# correction beside the maps. Its code is kept by version in
# tel9_code.json (`m59bus.py --freeze`: the assembler's bytes as they
# stood), and its recipes in tune_recipes.json (`m59tune.py recipe`):
#
#     {"NAME": {"from": "a ...-tel8 recipe that trims to targets, or a -tel9",
#               "release": N, "code": VERSION,
#               "maps": {"cap": {"6240": {"40": [119, 160]}}},
#               "sets": [{"why": "...", "fuel 1 part": 2, "full 4000": -1}],
#               "default": 0, "why": "..."}}
#
# -- `maps`, where the image moves cells of the maps as well: the fields of
# spark_recipes.json's form, by the same rules (one image that goes to the
# car is one recipe and one release: the owner, 23/12/2026), and `fuel`,
# the cylinders' fuel maps: {"1": {"idle": [128, 131], "2000": {"36":
# [128, 131]}}}, each pair [the byte in `from`'s map, the new one], `idle`
# both rows under 1,480 rpm whole --
# everything of `from` but its frames' code; `sets` the numbered
# corrections 1, 2 ... in the flash (set 0 is always nought), a cell left
# out 0; `default` the set a start without a kept one takes. `"target":
# {"1": UNITS, ...}` gives the trim its targets anew, whole, in the place
# of `from`'s (release 15, the owner, 27/12/2026: the same four words at
# `TEL8_TARGET_AT`, the code as it is).
TUNE_RECIPES = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "tune_recipes.json")
TEL9_CODE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tel9_code.json")


def tel9_code(version, path=None):
    """{address: (the original's byte, ours)} of a version of the code,
    the call of its wrapper in the loop over the four cylinders with it."""
    with open(path or TEL9_CODE, encoding="utf-8") as fh:
        data = json.load(fh)
    if str(version) not in data:
        raise ValueError(f"no version {version!r} of the ...-tel9 code")
    out = {a: v for a, v in TELEMETRY5_CODE.items()
           if FUELSEL_CALL_AT <= a < FUELSEL_CALL_AT + len(FUELSEL_CALL)}
    for a, run in data[str(version)].items():
        now = bytes.fromhex(run["is"])
        was = bytes.fromhex(run["was"]) if "was" in run else b"\xff" * len(now)
        if len(was) != len(now):
            raise ValueError(f"version {version}, 0x{a}: two lengths")
        out.update({int(a, 16) + i: p for i, p in enumerate(zip(was, now))})
    return out


MAP_FIELDS = ("spark", "air", "closed", "closed_load", "cut_load", "cap", "vent", "jump", "warm",
              "retard", "cut_wait", "idle_air", "fuel")


def fuel_moved(maps, moved):
    """The four fuel maps with a recipe's `fuel` cells moved: refuses a
    cell that does not hold what its pair says it does, and a byte out of
    124 to 140."""
    out = {c: [list(r) for r in rows] for c, rows in maps.items()}

    def put(c, i, j, pair, where):
        if (not isinstance(pair, list) or len(pair) != 2
                or not all(isinstance(v, int) and not isinstance(v, bool) for v in pair)):
            raise ValueError(f"{where}: not [the byte in `from`'s map, the new one]: {pair!r}")
        if out[c][i][j] != pair[0]:
            raise ValueError(f"{where}: `from`'s byte is {out[c][i][j]}, {pair[0]} here")
        if not 124 <= pair[1] <= 140:
            raise ValueError(f"{where}: {pair[1]} is not 124 to 140")
        out[c][i][j] = pair[1]

    if not isinstance(moved, dict) or not moved or set(moved) - {"1", "2", "3", "4"}:
        raise ValueError("`fuel` names cylinders, 1 to 4")
    for c, rows in moved.items():
        for rpm, row in rows.items():
            if rpm == "idle":
                for i in (0, 1):
                    for j in range(len(CYL_FUEL_LOAD)):
                        put(int(c), i, j, row, f"cylinder {c}, the idle")
                continue
            if int(rpm) not in CYL_FUEL_RPM[2:]:
                raise ValueError(f"cylinder {c}: no row at {rpm} rpm over the idle's")
            for load, pair in row.items():
                if int(load) not in CYL_FUEL_LOAD:
                    raise ValueError(f"cylinder {c}, {rpm} rpm: no column at load {load}")
                put(int(c), CYL_FUEL_RPM.index(int(rpm)), CYL_FUEL_LOAD.index(int(load)), pair,
                    f"cylinder {c}, {rpm} rpm, load {load}")
    return {c: tuple(tuple(r) for r in rows) for c, rows in out.items()}


def tune_recipe(entry, recipes):
    """RECIPES' form of one entry of tune_recipes.json."""
    import m59tune
    base = recipes.get(entry.get("from"))
    if base is None:
        raise ValueError(f"its `from`, {entry.get('from')!r}, is no recipe")
    if base.get("target") is None or base.get("cylfuel") is None:
        raise ValueError("its `from` must be a ...-tel8 recipe that trims to targets, "
                         "or a ...-tel9 one")
    release = entry.get("release")
    if isinstance(release, bool) or not isinstance(release, int) or not 1 <= release <= 255:
        raise ValueError("`release` is 1 to 255")
    if any(r.get("fuelsave") == release for r in recipes.values()):
        raise ValueError(f"release {release} is another recipe's")
    if "maps" in entry:
        maps = entry["maps"]
        if not isinstance(maps, dict) or not maps or set(maps) - set(MAP_FIELDS):
            raise ValueError(f"`maps` holds {', '.join(MAP_FIELDS)}, one of them at least")
        fuel = maps.get("fuel")
        base = spark_recipe({**{k: v for k, v in maps.items() if k != "fuel"},
                             "from": entry["from"], "release": release}, recipes)
        if fuel is not None:
            base["cylfuel"] = fuel_moved(base["cylfuel"], fuel)
    if entry.get("target") is not None:       # the trim's target, anew: four words
        base = dict(base, target=target_of(entry["target"]))
    as_of = m59tune.named_as(release, entry.get("code"))
    sets = m59tune.sets_of(entry.get("sets", []), as_of)
    default = entry.get("default", 0)
    m59tune.data_bytes(sets, default, as_of)      # refuses a step out of its limits
    frames = (tel9_code(base["tune"]["code"]) if base.get("tune")
              else {**TELEMETRY4_CODE, **TELEMETRY8T_CODE})
    code = {a: v for a, v in base["code"].items()
            if a not in frames and a not in CYL_FUEL_CODE}
    new = tel9_code(entry.get("code"))
    hit = sorted(a for a in new if a in code or a in base["cells"])
    if hit:
        raise ValueError(f"the ...-tel9 code meets its `from`'s at 0x{hit[0]:05X}")
    return dict(base, code={**code, **CYL_FUEL_CODE, **new}, fuelsave=release,
                tune={"sets": sets, "default": default, "code": entry.get("code"),
                      "stands": own_stands(entry, base, new)})


def target_of(target):
    """A recipe's `target`, {"1": units, ...}, as {cylinder: units};
    refuses one that is not that, or whose cylinders stand too far apart
    (`m59tel.target_data`)."""
    import m59tel
    if (not isinstance(target, dict) or not target
            or any(k not in ("1", "2", "3", "4") or isinstance(v, bool)
                   or not isinstance(v, (int, float)) for k, v in target.items())):
        raise ValueError("`target` is {\"1\": units, ...}: a cylinder's mean "
                         "roughness less the others'")
    target = {int(k): float(v) for k, v in sorted(target.items())}
    m59tel.target_data(target)              # refuses targets too far apart
    return target


def own_stands(entry, base, code):
    """The idle's setting an image runs where none is kept (`m59try.py`), of
    its recipe's `stands`: 0, release 11's idle, where that names none --
    and it must be named, "0" too, where its `from` runs another."""
    import m59try
    if "stands" not in entry:
        was = (base.get("tune") or {}).get("stands", 0)
        if was:
            raise ValueError(f"its `from` runs {m59try.words(was)} at the idle by itself: "
                             f"say `stands`, \"0\" or a setting")
        return 0
    if not isinstance(entry["stands"], str):
        raise ValueError("`stands` is a setting in words, as m59try.parse() reads them")
    s = m59try.parse(entry["stands"])
    if s and m59try.ORDER not in code:
        raise ValueError(f"code version {entry.get('code')} has no settings of the idle")
    if m59try.rich(s) and m59try.RICH_HOOK not in code:
        raise ValueError(f"code version {entry.get('code')} has no threshold of the probe's among its settings")
    return s


def cylfuel_recipe(entry, recipes):
    """RECIPES' form of one entry of cyl_recipes.json."""
    base = entry.get("from")
    if base not in recipes:
        raise ValueError(f"its `from`, {base!r}, is no recipe")
    if recipes[base].get("tune"):
        raise ValueError("its `from` is a ...-tel9 image: move the maps of the "
                         "...-tel8 one it stands on, then `m59tune.py recipe` on that")
    maps = entry.get("maps")
    if not isinstance(maps, dict) or sorted(maps) != ["1", "2", "3", "4"]:
        raise ValueError("`maps` is not a map for each of the cylinders "
                         "1, 2, 3 and 4")
    out = {}
    for c in CYL_ORDER:
        rows = maps[str(c)]
        if (not isinstance(rows, list) or len(rows) != len(CYL_FUEL_RPM)
                or any(not isinstance(r, list) or len(r) != len(CYL_FUEL_LOAD)
                       or not all(isinstance(v, int) and 0 <= v <= 255
                                  for v in r) for r in rows)):
            raise ValueError(f"cylinder {c}: not {len(CYL_FUEL_RPM)} rows of "
                             f"{len(CYL_FUEL_LOAD)} bytes")
        out[c] = tuple(tuple(r) for r in rows)
    gone = set(range(FUEL_MAP_DATA, FUEL_MAP_DATA + 48)) | {CYL_MASK}
    cells = {a: v for a, v in recipes[base].get("cells", {}).items()
             if a not in gone}
    code = {**recipes[base].get("code", {}), **CYL_FUEL_CODE}
    select = entry.get("select", False)
    if select not in (True, False):
        raise ValueError("`select` is true or false")
    save = entry.get("save")
    if save is not None:
        if select:
            raise ValueError("`save` stands in `select`'s place, not beside it")
        if isinstance(save, bool) or not isinstance(save, int) or not 1 <= save <= 255:
            raise ValueError("`save` is the release, 1 to 255")
        if any(r.get("fuelsave") == save for r in recipes.values()):
            raise ValueError(f"release {save} is another recipe's")
    if select or save is not None:
        word = "select" if select else "save"
        have = recipes[base].get("code", {})
        if any(have.get(a) != v for a, v in TELEMETRY4_CODE.items()) and not (
                save is not None and recipes[base].get("fuelsave") is not None):
            raise ValueError(f"`{word}` needs a `from` that sends ...-tel4's frames"
                             + (" or is a ...-tel6 image" if save is not None else ""))
        flat = [len(set(out[c][0] + out[c][1])) == 1 for c in CYL_ORDER]
        if not all(flat):
            raise ValueError(f"`{word}` needs each map's rows of 800 and "
                             "1,000 rpm to hold one byte throughout")
        code.update(TELEMETRY6_CODE if save is not None else TELEMETRY5_CODE)
    probe = entry.get("probe", False)
    if not isinstance(probe, bool):
        raise ValueError("`probe` is true or false")
    if probe:
        if save is None:
            raise ValueError("`probe` stands beside `save`: a ...-tel7 image "
                             "is a ...-tel6 one with the probe's frame")
        code.update(TELEMETRY7_CODE)
    elif recipes[base].get("probe"):
        raise ValueError("its `from` is a ...-tel7 image: `probe` stays")
    trim = entry.get("trim")
    if trim is not None:
        if not probe:
            raise ValueError("`trim` stands beside `save` and `probe`: a "
                             "...-tel8 image is a ...-tel7 one that trims")
        if (not isinstance(trim, dict) or sorted(trim) != ["coolant", "rpm", "speed"]
                or any(isinstance(v, bool) or not isinstance(v, (int, float))
                       for k, v in trim.items() if not (k == "coolant" and v is None))):
            raise ValueError("`trim` is {\"speed\": km/h, \"rpm\": rpm, "
                             "\"coolant\": C or null}")
        import m59tel
        trim = (trim["speed"], trim["rpm"], trim["coolant"])
        m59tel.trim_data(*trim)             # refuses limits out of range
        code.update(TELEMETRY8_CODE)
    elif recipes[base].get("trim") is not None:
        raise ValueError("its `from` is a ...-tel8 image: `trim` stays")
    target = entry.get("target")
    if target is not None:
        if trim is None:
            raise ValueError("`target` stands beside `trim`: the trim's own")
        target = target_of(target)
        code.update(TELEMETRY8T_CODE)
    elif recipes[base].get("target") is not None:
        raise ValueError("its `from` trims to a target: `target` stays")
    return dict(recipes[base], cells=cells, cylfuel=out, code=code,
                fuelsel=select or save is not None, fuelsave=save,
                probe=bool(probe), trim=trim, target=target)


def cylfuel_bytes(orig, maps, select=False, save=None, trim=None, target=None):
    """{address: byte} of the four maps and their addresses, the axes
    taken from the original's map; refuses an image whose map at
    `FUEL_MAP` has other axes or whose flash for them is not erased.
    `select`: the table of the rows of 1,480 rpm at `FUELSEL_ROWS` as
    well (`m59tel.rows_table`), for a `...-tel5` image. `save` (the
    release, for a `...-tel6` image): that table, and at `TEL6_DATA_AT`
    the compatibility of its records (`m59tel.compat_of`, over the table
    and the four maps) and the release. `trim` (beside `save`: the
    highest road speed, km/h, the highest engine speed, rpm, the least
    coolant, C or None -- a `...-tel8` image): the compatibility as
    `...-tel8`'s code means a record, and the three limits at
    `TEL8_DATA_AT` (`m59tel.trim_data`). `target` (beside `trim`:
    {cylinder: units}, a target of each cylinder's own): the four words
    at `TEL8_TARGET_AT` (`m59tel.target_data`)."""
    try:
        r, c, start, _ = table(orig, FUEL_MAP)
    except ValueError as e:
        raise ValueError(f"no fuel factor map at 0x{FUEL_MAP:05X}: {e}") from None
    if ((r[0], c[0], start) != (164, 166, FUEL_MAP_DATA)
            or tuple(p * RPM_PER_UNIT for p in r[2]) != CYL_FUEL_RPM
            or tuple(c[2]) != CYL_FUEL_LOAD):
        raise ValueError(f"the table at 0x{FUEL_MAP:05X} is not the fuel "
                         "factor's map (other axes)")
    lo, hi = CYL_FUEL_FLASH
    if any(b != 0xFF for b in orig[lo:hi]):
        raise ValueError(f"0x{lo:05X}-0x{hi - 1:05X} is not erased flash")
    head = bytes(orig[FUEL_MAP:FUEL_MAP_DATA])
    out = {}
    for i, cyl in enumerate(CYL_ORDER):
        at = CYL_FUEL_MAPS[cyl]
        out[CYL_FUEL_PTRS + 2 * i] = at & 0xFF
        out[CYL_FUEL_PTRS + 2 * i + 1] = at >> 8
        data = [v for row in maps[cyl] for v in row]
        for k, b in enumerate(head + bytes(data)):
            out[at + k] = b
    if select or save is not None:
        import m59tel
        lo, hi = FUELSEL_ROWS
        if any(b != 0xFF for b in orig[lo:hi]):
            raise ValueError(f"0x{lo:05X}-0x{hi - 1:05X} is not erased flash")
        if (lo, hi - lo) != (m59tel.ROWS, m59tel.ROWS_SIZE):
            raise ValueError("the table's place is m59tel.py's")
        rows = m59tel.rows_table(head[8:], [maps[c][FUELSEL_ROWS_X] for c in CYL_ORDER])
        for k, b in enumerate(rows):
            out[lo + k] = b
    if save is not None:
        if TEL6_DATA_AT != m59tel.TEL6_DATA:
            raise ValueError("the release's place is m59tel.py's")
        if any(b != 0xFF for b in orig[TEL6_DATA_AT:TEL6_DATA_AT + 3]):
            raise ValueError(f"0x{TEL6_DATA_AT:05X}-0x{TEL6_DATA_AT + 2:05X} "
                             "is not erased flash")
        cells = [[v for row in maps[c] for v in row] for c in CYL_ORDER]
        if trim is None:
            compat = m59tel.compat_of(rows, cells)
        else:
            if (TEL8_DATA_AT, TEL8_TRIM_AT) != (m59tel.TRIM_DATA, m59tel.TRIM):
                raise ValueError("the trim's places are m59tel.py's")
            if any(b != 0xFF for b in orig[TEL8_DATA_AT:TEL8_DATA_AT + 3]):
                raise ValueError(f"0x{TEL8_DATA_AT:05X}-0x{TEL8_DATA_AT + 2:05X} "
                                 "is not erased flash")
            with m59tel.tel8():
                compat = m59tel.compat_of(rows, cells)
            for k, b in enumerate(m59tel.trim_data(*trim)):
                out[TEL8_DATA_AT + k] = b
            if target is not None:
                if TEL8_TARGET_AT != m59tel.TRIM_TARGET:
                    raise ValueError("the targets' place is m59tel.py's")
                if any(b != 0xFF for b in orig[TEL8_TARGET_AT:TEL8_TARGET_AT + 8]):
                    raise ValueError(f"0x{TEL8_TARGET_AT:05X}-0x{TEL8_TARGET_AT + 7:05X} "
                                     "is not erased flash")
                for k, b in enumerate(m59tel.target_data(target)):
                    out[TEL8_TARGET_AT + k] = b
        for k, b in enumerate(m59tel.tel6_data(compat, save)):
            out[TEL6_DATA_AT + k] = b
    elif trim is not None:
        raise ValueError("`trim` stands beside `save`")
    if target is not None and (save is None or trim is None):
        raise ValueError("`target` stands beside `trim`")
    return out


# Recipes for the main spark map kept as data (the owner, 19/12/2026: the
# map will be changed again, and no change should need the map found and
# decoded anew). ecu/sparkmap.py makes them from cells named by engine
# speed and load and stores them in spark_recipes.json beside this file:
#
#     {"NAME": {"from": "a recipe above or an earlier NAME",
#               "spark": {"5000": {"130": [60, 59], "140": [58, 57]}},
#               "air": {"5000": {"20": [30, 26], "40": [30, 23]}},
#               "closed_load": [22, 26, 36, 44],
#               "closed": {"3000": {"26": [51, 66], "36": [53, 69]}},
#               "release": 7,
#               "why": "..."}}
#
# -- for each cell the original's value and the new one, as every `cells`
# entry here; `air`: cells of the intake-air spark map below, a row of
# engine speed and a column of the intake air in whole degC; `closed`:
# cells of the released-pedal table below it, a row of engine speed from
# 1,800 rpm and a column of its load; `closed_load`: that table's load
# axis, where the recipe moves its two inner columns (its `closed` cells
# are then named by the new ones; a recipe without it keeps its
# `from`'s). `release`: the number the image's
# status on 0x6B2 carries -- its own, where the `from` carries one (a
# `...-tel6` image or later: two images are never one release, and
# ecu/tel_releases.json names each), and only there; the code and the
# kept records' compatibility are the `from`'s. They become RECIPES at
# import, so `shaped`, `verify` and flash_m59.py's --recipe know them
# with nothing else changed. A recipe holds every cell of its `from`,
# the spark cells over them; a cell set back to the original's value
# leaves the recipe.
SPARK_RECIPES = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "spark_recipes.json")


def spark_cell(rpm, load):
    """The address of the main spark map's cell at this row and column."""
    if rpm not in SPARK_MAP_RPM:
        raise ValueError(f"the spark map has no row at {rpm} rpm "
                         f"(rows: {', '.join(map(str, SPARK_MAP_RPM))})")
    if load not in SPARK_MAP_LOAD:
        raise ValueError(f"the spark map has no column at load {load} "
                         f"(columns: {', '.join(map(str, SPARK_MAP_LOAD))})")
    return (SPARK_MAP_DATA + 16 * SPARK_MAP_RPM.index(rpm)
            + SPARK_MAP_LOAD.index(load))


# The spark by the intake air (README, *The spark by the intake air*): the
# map the code adds to the main map's value, less its neutral 30 -- eight
# rows of engine speed by eight columns of the intake air (the byte 0x6B1
# sends, 0.75 degC a step from -48), a byte a cell, 0.75 degCA a step,
# floored to a whole step like every lookup. The original takes spark off
# in warm air at 1,000-4,000 rpm and holds 30 through the row at 5,000 rpm,
# which stands for every speed above. A column is named here by its whole
# degree; the points themselves are `AIR_SPARK_POINTS`.
AIR_SPARK_MAP = 0x0BAAA
AIR_SPARK_DATA = 0x0BABE
AIR_SPARK_RPM = (680, 920, 1000, 1480, 2000, 3000, 4000, 5000)
AIR_SPARK_C = (0, 10, 20, 40, 50, 60, 75, 90)
AIR_SPARK_POINTS = (0.0, 9.75, 20.25, 39.75, 50.25, 60.0, 75.0, 90.0)
AIR_SPARK_NEUTRAL = 30


def air_cell(rpm, c):
    """The address of the intake-air spark map's cell at this row and
    column (the column by its whole degree, `AIR_SPARK_C`)."""
    if rpm not in AIR_SPARK_RPM:
        raise ValueError(f"the intake-air map has no row at {rpm} rpm "
                         f"(rows: {', '.join(map(str, AIR_SPARK_RPM))})")
    if c not in AIR_SPARK_C:
        raise ValueError(f"the intake-air map has no column at {c} degC "
                         f"(columns: {', '.join(map(str, AIR_SPARK_C))})")
    return AIR_SPARK_DATA + 8 * AIR_SPARK_RPM.index(rpm) + AIR_SPARK_C.index(c)


# The spark with the pedal released (README, *The closed throttle's flag,
# and the spark it switches*): with the ECU's closed-throttle flag set
# (register 88 bit 1 -- the throttle body's idle switch) the spark is the
# table at `IDLE_TABLE`, not the main map: seven rows of engine speed by
# four columns of the load `A6`, 0.75 degCA a step. Its rows to 1,280 rpm
# are the idle's -- Stage Z's and a recipe's `rows` (`IGN_TABLES`,
# `ORIG_ROWS`) -- and a recipe's `closed` cells may lie only in the rows
# above them: the pedal released with the engine turning faster than an
# idle, where a light held pedal makes the switch chatter and every turn
# of it steps the spark between this table and the main map.
CLOSED_SPARK_DATA = 0x0B85F
CLOSED_SPARK_RPM = (600, 760, 960, 1280, 1800, 3000, 4000)
CLOSED_SPARK_LOAD = (22, 30, 36, 44)
CLOSED_SPARK_FROM = 1800
#: The load axis's four steps (`axis`: the first point is 256 less their
#: sum, the last step only fills the sum up). A recipe's `closed_load`
#: moves the two inner columns between the outer ones, which stay: under
#: the first the table holds one column, the plate really shut.
CLOSED_SPARK_LOAD_AT = 0x0B85B


def closed_load_cells(loads):
    """{address: (the original's step, the new one)} that makes the
    released-pedal table's load axis `loads`; refuses anything but four
    rising loads between the original's first and last."""
    orig = CLOSED_SPARK_LOAD
    if (not isinstance(loads, (list, tuple)) or len(loads) != len(orig)
            or not all(isinstance(v, int) and not isinstance(v, bool)
                       for v in loads)
            or any(b <= a for a, b in zip(loads, loads[1:]))
            or loads[0] != orig[0] or loads[-1] != orig[-1]):
        raise ValueError(
            f"the released-pedal table's load axis is four rising loads "
            f"from {orig[0]} to {orig[-1]}, the outer two kept: {loads!r}")
    steps = lambda pts: [b - a for a, b in zip(pts, pts[1:])]
    return {CLOSED_SPARK_LOAD_AT + i: (old, new)
            for i, (old, new) in enumerate(zip(steps(orig), steps(loads)))
            if new != old}


def closed_load_of(cells):
    """The released-pedal table's load axis under a recipe's `cells`."""
    orig = CLOSED_SPARK_LOAD
    out = [orig[0]]
    for i, (a, b) in enumerate(zip(orig, orig[1:])):
        out.append(out[-1] + cells.get(CLOSED_SPARK_LOAD_AT + i, (b - a, b - a))[1])
    return tuple(out)


def closed_cell(rpm, load, loads=CLOSED_SPARK_LOAD):
    """The address of the released-pedal spark table's cell at this row
    and column of the load axis `loads`; only the rows above the idle's."""
    if rpm not in CLOSED_SPARK_RPM or rpm < CLOSED_SPARK_FROM:
        raise ValueError(
            f"the released-pedal table has no row at {rpm} rpm a recipe may "
            f"move (rows: {', '.join(str(r) for r in CLOSED_SPARK_RPM if r >= CLOSED_SPARK_FROM)}"
            "; the rows below are the idle's)")
    if load not in loads:
        raise ValueError(f"the released-pedal table has no column at load "
                         f"{load} (columns: {', '.join(map(str, loads))})")
    return (CLOSED_SPARK_DATA + 4 * CLOSED_SPARK_RPM.index(rpm)
            + list(loads).index(load))


# ---- the load's cap ------------------------------------------------------
# (README, *The load's cap at the top row*). The map the ECU works the cap
# on the load `CA92` out of: eight rows of engine speed by eight columns of
# the throttle's angle (`B9`, 0.434 deg a count), a load a cell, in two
# tables the code blends that are byte for byte the same -- a recipe's `cap`
# cells go into both. A column is named here by its angle's nearest five
# degrees; under the first the map holds that column.
CAP_MAPS = {0x08D26: 0x08D3A, 0x08D7A: 0x08D8E}
CAP_RPM = (1040, 1840, 2000, 2640, 3040, 4000, 5040, 6240)
CAP_PLATE = (40, 50, 55, 60, 65, 70, 75, 80)
CAP_PLATE_POINTS = (92, 115, 127, 138, 150, 161, 173, 185)


def cap_cells(rpm, plate):
    """The addresses, one in each twin, of the cap's cell at this row of
    engine speed and column of the throttle's angle."""
    if rpm not in CAP_RPM:
        raise ValueError(f"the cap's map has no row at {rpm} rpm "
                         f"(rows: {', '.join(map(str, CAP_RPM))})")
    if plate not in CAP_PLATE:
        raise ValueError(f"the cap's map has no column at {plate} deg "
                         f"(columns: {', '.join(map(str, CAP_PLATE))})")
    at = 8 * CAP_RPM.index(rpm) + CAP_PLATE.index(plate)
    return tuple(data + at for data in CAP_MAPS.values())


# ---- the overrun's fuel cut, asked the load with the flag set too --------
# (README, *The overrun's fuel cut, and why it comes at a held pedal*). The
# factory's routine arms the cut with the closed-throttle flag (register `88`
# bit 1) set whatever the load, and with it clear at a load under the curve
# `D384` (10 to 14). A recipe's `cut_load` turns the ten bytes at `CUT_AT`:
# the cut is armed only with the flag set **and** the load `A6` at that
# figure or under -- a pedal let go, not one held where the idle switch
# closes. Ten bytes in place, no new code; `sparkmap.cut_check` runs both
# routines at the desk.
CUT_AT = 0x21574
CUT_OLD = bytes.fromhex("398807" "9B0184D3A6" "D93D")
CUT_NONE = 0x215BB                 # the pass that arms nothing
CUT_FLAG, CUT_LOAD_REG = 0x88, 0xA6
#: The limits of a `cut_load`: a pedal let go leaves `A6` at 6 to 21 and one
#: held where the switch closes at 23 and over (README: 274 of 281 cuts at a
#: pedal let go stand at 20 or under, the 38 at a held pedal at 23 to 32).
CUT_LOAD_LOW, CUT_LOAD_HIGH = 18, 26


def cut_bytes(load):
    """The ten bytes at `CUT_AT` for the cut armed only with the flag set
    and `A6` at `load` or under: `JBC 88,1` to the pass that arms nothing,
    `CMPB A6,#load`, `JH` to the same, two `NOP`."""
    if (isinstance(load, bool) or not isinstance(load, int)
            or not CUT_LOAD_LOW <= load <= CUT_LOAD_HIGH):
        raise ValueError(f"`cut_load` is the load `A6` the cut is armed "
                         f"under, {CUT_LOAD_LOW} to {CUT_LOAD_HIGH}: {load!r}")
    return bytes([0x31, CUT_FLAG, CUT_NONE - (CUT_AT + 3),
                  0x99, load, CUT_LOAD_REG,
                  0xD9, CUT_NONE - (CUT_AT + 8),
                  0xFD, 0xFD])


def cut_code(load):
    """`cut_bytes()` as a recipe's `code`: {address: (the original's byte,
    the new one)}, the bytes that stay left out."""
    return {CUT_AT + i: (old, new)
            for i, (old, new) in enumerate(zip(CUT_OLD, cut_bytes(load)))
            if old != new}


def cut_load_of(img):
    """The `cut_load` an image holds, None for the factory's ten bytes;
    refuses anything else there."""
    got = bytes(img[CUT_AT:CUT_AT + len(CUT_OLD)])
    if got == CUT_OLD:
        return None
    if CUT_LOAD_LOW <= got[4] <= CUT_LOAD_HIGH and got == cut_bytes(got[4]):
        return got[4]
    raise ValueError(f"0x{CUT_AT:05X}: neither the factory's fuel cut nor "
                     "a `cut_load`")


# ---- the learnt idle air's reset value -------------------------------------
# (README, *The learnt idle air, and what every write does to it*). The
# start-up that finds the kept memory lost -- a write, the battery off --
# loads `#8000` once at `IDLE_AIR_AT` and stores it to the working word
# `C4CE` (055.3), to `CE9E`, where an idle began, and to the four kept cells
# the word is taken from: `C4D2` and `C4D6` with the A/C off, `C4DA` and
# `C4DE` with it on. A recipe's `idle_air`, [128, the new high byte], starts
# the two cells of the A/C off, the word and `CE9E` (128 - new) x 256 counts
# under nought -- 512 one of the ECU's own steps an idle, 0.28 g/s -- in the
# same 54 bytes, their order changed: **the A/C's two cells first, at the
# `8000` the loop before leaves in F0** (a cell of theirs can never stand
# under it: the learning's own floor with the A/C on, `0x1DB0A`), then the
# high byte and the rest. Never over nought, never under 16 of the ECU's
# 20 steps of reach (`0x716A`).
IDLE_AIR_AT = 0x0C40E
IDLE_AIR_BEFORE = bytes.fromhex("B108F0" "B180F1" "A16CC5F2" "C6F3F1" "E0F0FA")   # F0 = 8000 behind it
IDLE_AIR_OLD = bytes.fromhex("A10080F0" "C301CEC4F0" "C3019ECEF0" "C301D2C4F0" "C301D0C400"
                             "C301D6C4F0" "C301D4C400" "C301DAC4F0" "C301D8C400" "C301DEC4F0"
                             "C301DCC400")
IDLE_AIR_NOUGHT, IDLE_AIR_LEAST = 0x80, 0x70
IDLE_AIR_CELLS = {"word": 0xC4CE, "began": 0xCE9E, "off": (0xC4D2, 0xC4D6), "on": (0xC4DA, 0xC4DE)}


def idle_air_bytes(high):
    """The 54 bytes at `IDLE_AIR_AT` for a reset value of `high` x 256:
    the A/C's two cells at F0's 8000, `LDB F1,#high`, the working word,
    where an idle began and the two cells of the A/C off, the four
    remainders at nought, a `NOP`."""
    if (isinstance(high, bool) or not isinstance(high, int)
            or not IDLE_AIR_LEAST <= high <= IDLE_AIR_NOUGHT):
        raise ValueError(f"`idle_air` is the reset word's high byte, {IDLE_AIR_LEAST} to "
                         f"{IDLE_AIR_NOUGHT} (nought): {high!r}")
    if high == IDLE_AIR_NOUGHT:
        return IDLE_AIR_OLD

    def st(reg, at):
        return bytes((0xC3, 0x01, at & 0xFF, at >> 8, reg))
    out = (st(0xF0, 0xC4DA) + st(0xF0, 0xC4DE) + bytes((0xB1, high, 0xF1))
           + st(0xF0, 0xC4CE) + st(0xF0, 0xCE9E) + st(0xF0, 0xC4D2) + st(0xF0, 0xC4D6)
           + b"".join(st(0x00, a) for a in (0xC4D0, 0xC4D4, 0xC4D8, 0xC4DC)) + b"\xfd")
    assert len(out) == len(IDLE_AIR_OLD)
    return out


def idle_air_code(pair):
    """A recipe's `idle_air`, [128, the new high byte], as `code`:
    {address: (the original's byte, the new one)}."""
    if not isinstance(pair, list) or len(pair) != 2 or pair[0] != IDLE_AIR_NOUGHT:
        raise ValueError(f"`idle_air` is [{IDLE_AIR_NOUGHT}, the new high byte]")
    return {IDLE_AIR_AT + i: (old, new)
            for i, (old, new) in enumerate(zip(IDLE_AIR_OLD, idle_air_bytes(pair[1])))
            if old != new}


def idle_air_of(img):
    """The reset word of the learnt idle air an image holds (0x8000 the
    factory's); refuses anything else at `IDLE_AIR_AT`, and an image
    whose loop before it does not leave F0 at 8000."""
    if bytes(img[IDLE_AIR_AT - len(IDLE_AIR_BEFORE):IDLE_AIR_AT]) != IDLE_AIR_BEFORE:
        raise ValueError(f"0x{IDLE_AIR_AT:05X}: not behind the loop that leaves F0 at 8000")
    got = bytes(img[IDLE_AIR_AT:IDLE_AIR_AT + len(IDLE_AIR_OLD)])
    if got == IDLE_AIR_OLD:
        return IDLE_AIR_NOUGHT << 8
    high = got[11]
    if IDLE_AIR_LEAST <= high < IDLE_AIR_NOUGHT and got == idle_air_bytes(high):
        return high << 8
    raise ValueError(f"0x{IDLE_AIR_AT:05X}: neither the factory's reset of the learnt idle "
                     "air nor an `idle_air`")


# ---- the venting valve's own test ------------------------------------------
# (README, *The venting valve's own test*). `vent`: its opening curve
# (`0x98E8`, eight points in half seconds, read at `0x13258` alone), the
# fourth to the seventh byte: how quickly the valve opens where the answer
# comes, and after it. The test, its limits, its end at 98 % and its fault
# stay. **From 11 s on no stretch may be steeper than the original's last**:
# the answer runs behind the valve (the gas's way to the probe, the lambda
# loop's ramp, the idle air's filter), so a curve that is slow at first and
# makes it up at the end stands at 98 %, and files the fault, before a sound
# valve's weak answer has come.
VENT_AT, VENT_OLD = 0x98F5, (31, 64, 156, 254)
VENT_TIMES = (6.0, 6.5, 7.5, 11.0, 14.0, 17.0)  # s after the opening: the four, and the points either side
VENT_BEFORE, VENT_BEHIND = 20, 255              # the curve's bytes at those two
VENT_STEEPEST = (254 - 156) / 3                 # of 256 a second, 11 to 14 s in the original


def vent_slopes(four):
    """How fast the curve opens between its points from 6 s on, of 256 a second."""
    duty = (VENT_BEFORE, *four, VENT_BEHIND)
    return [(b - a) / (t1 - t0) for a, b, t0, t1 in zip(duty, duty[1:], VENT_TIMES, VENT_TIMES[1:])]


def vent_cells(pairs):
    """{address: (the original's byte, the new one)} of a recipe's `vent`,
    [[31, a], [64, b], [156, c], [254, d]]."""
    if (not isinstance(pairs, list) or len(pairs) != 4
            or [p[0] if isinstance(p, list) and len(p) == 2 else None
                for p in pairs] != list(VENT_OLD)):
        raise ValueError("`vent` is [[31, a], [64, b], [156, c], [254, d]]")
    new = [p[1] for p in pairs]
    if (any(isinstance(v, bool) or not isinstance(v, int) for v in new)
            or not VENT_BEFORE <= new[0] <= new[1] <= new[2] <= new[3] <= VENT_BEHIND):
        raise ValueError(f"`vent` opens step by step, {VENT_BEFORE} to {VENT_BEHIND}")
    late = max(vent_slopes(new)[-2:])
    if late > VENT_STEEPEST:
        raise ValueError(f"`vent` opens by {late:.0f} of 256 a second after 11 s, the original by "
                         f"{VENT_STEEPEST:.0f}: a sound valve's weak answer would come after the fault")
    return {VENT_AT + i: (o, n) for i, (o, n) in enumerate(zip(VENT_OLD, new)) if o != n}


# ---- the released pedal's spark by the intake air ----------------------------
# (README, *The released pedal's spark by the intake air*). With the pedal
# released -- the idle, and the overrun -- the spark's sum takes no step of
# the intake-air map's (`AIR_SPARK_MAP`: that is the held pedal's) but this
# curve's, read at `0x21069`: three points of the intake air, 39.75, 60 and
# 80.25 degC, 30 / 26 / 22 in the original -- nothing, 3 and 6 degCA later,
# 0.75 a step from `AIR_SPARK_NEUTRAL`. A recipe's `warm` gives spark back
# at the second and the third point, [[26, a], [22, b]]: never later than
# the original, never earlier than at the first point, and not earlier in
# hotter air than in cooler.
WARM_SPARK = 0x0BB36
WARM_SPARK_DATA = 0x0BB3B
WARM_SPARK_POINTS = (39.75, 60.0, 80.25)
WARM_SPARK_OLD = (30, 26, 22)


def warm_curve(img):
    """The curve's three bytes; refuses an image whose curve at
    `WARM_SPARK` has other points."""
    ax = axis(img, WARM_SPARK)
    if (not ax or ax[3] != WARM_SPARK_DATA
            or tuple(0.75 * p - 48 for p in ax[2]) != WARM_SPARK_POINTS):
        raise ValueError(f"no curve of the intake air's at 0x{WARM_SPARK:05X}")
    return tuple(img[WARM_SPARK_DATA:WARM_SPARK_DATA + len(WARM_SPARK_OLD)])


def warm_at(img, byte):
    """The curve's step at the intake air's byte `9A` (0.75 degC a unit
    from -48), by the ECU's own lookup, its division cut off."""
    import cylfuel
    j, off, gap = cylfuel._seek(cylfuel._steps(list(axis(img, WARM_SPARK)[2])), byte)
    return cylfuel._along(list(warm_curve(img)), j, off, gap) >> 8


def warm_cells(pairs):
    """{address: (the original's byte, the new one)} of a recipe's `warm`,
    [[26, a], [22, b]]."""
    old = WARM_SPARK_OLD
    if (not isinstance(pairs, list) or len(pairs) != 2
            or [p[0] if isinstance(p, list) and len(p) == 2 else None
                for p in pairs] != list(old[1:])):
        raise ValueError(f"`warm` is [[{old[1]}, a], [{old[2]}, b]]")
    new = [p[1] for p in pairs]
    if (any(isinstance(v, bool) or not isinstance(v, int) for v in new)
            or not old[1] <= new[0] <= old[0] or not old[2] <= new[1] <= new[0]):
        raise ValueError(f"`warm` gives spark back: {old[1]} to {old[0]} at 60 degC, {old[2]} to "
                         f"that at 80, never earlier in hotter air")
    return {WARM_SPARK_DATA + 1 + i: (o, n) for i, (o, n) in enumerate(zip(old[1:], new)) if o != n}


# ---- the lambda loop's jump at the idle --------------------------------------
# (README, *The lambda controller*). `jump`: the jump's map in the two cells
# the warm idle runs between -- its first row (840 rpm) at the loads `A6` 30
# and 35, `LAMBDA_JUMP_DATA` -- as [the original's 35, the new one]. The
# code keeps 2 x floor(raw / 2). The ramp's two cells stay what `from` has:
# a smaller ramp makes the venting valve's test lean (plan.md, *The next
# image*, 8). Not over the original's, and not under 4: a jump of nought is
# a loop that only ramps, twice as slow as any driven.
JUMP_OLD, JUMP_LEAST = 35, 4


def jump_cells(pair):
    """{address: (the original's byte, the new one)} of a recipe's `jump`,
    [35, the new one]."""
    if (not isinstance(pair, list) or len(pair) != 2 or pair[0] != JUMP_OLD
            or isinstance(pair[1], bool) or not isinstance(pair[1], int)):
        raise ValueError(f"`jump` is [{JUMP_OLD}, the new one]")
    if not JUMP_LEAST <= pair[1] <= JUMP_OLD or pair[1] % 2 and pair[1] != JUMP_OLD:
        raise ValueError(f"`jump` is an even {JUMP_LEAST} to {JUMP_OLD - 1}, or {JUMP_OLD} for the original's")
    return {LAMBDA_JUMP_DATA + i: (JUMP_OLD, pair[1]) for i in range(2)}


# ---- how far one cylinder's knock retard may leave the four's mean ------------
# (README, *Knock control*, *How far one cylinder may be held back*). Ten bytes by
# engine speed, 0.75 degCA each, read without interpolation at 0x11952 and made into
# the mean plus and less that (`D2B7`, `D2B8`); two slots of the calibration's two
# variants point to these same bytes. Each cylinder alone is then held at a third
# more: 6 steps let one stand 8 over nought, 6 degCA. A recipe's `retard`:
# {"2000": [12, 6], ...}, the original's and the new one, never over the original's.
RETARD_AT = 0x0A1ED
RETARD_RPM = (760, 1480, 1720, 2000, 2520, 3000, 4000, 5000, 5520, 6200)
RETARD_OLD = (6, 7, 8, 12, 14, 14, 13, 8, 6, 6)
RETARD_LEAST = 4                  # 4 degCA for one alone: under it a knock's own two steps
#                                   and the next find no room


def retard_cells(moved):
    """{address: (the original's byte, the new one)} of a recipe's `retard`."""
    if not isinstance(moved, dict) or not moved:
        raise ValueError("`retard` is {rpm: [the original's, the new one]}")
    out = {}
    for rpm, pair in moved.items():
        if int(rpm) not in RETARD_RPM:
            raise ValueError(f"`retard` has no point at {rpm} rpm (they are: {', '.join(map(str, RETARD_RPM))})")
        i = RETARD_RPM.index(int(rpm))
        if (not isinstance(pair, list) or len(pair) != 2 or pair[0] != RETARD_OLD[i]
                or isinstance(pair[1], bool) or not isinstance(pair[1], int)
                or not RETARD_LEAST <= pair[1] <= RETARD_OLD[i]):
            raise ValueError(f"`retard` at {rpm} rpm is [{RETARD_OLD[i]}, {RETARD_LEAST} to {RETARD_OLD[i]}]")
        out[RETARD_AT + i] = tuple(pair)
    return out


# ---- how long the overrun's fuel cut waits -----------------------------------
# (README, *The overrun's fuel cut*). Six rows by the gear, 0 (none) to 5, of five columns by the
# coolant, 20 ms a count, slot 0x0384; the two warm columns alone are moved, together. The wait runs from
# the moment the load is down to the cut's limit, so a dashpot let go more slowly carries the cut with it.
# A recipe's `cut_wait`: {"2": [60, 40], ...}, the original's and the new one.
CUT_WAIT_AT = 0x0ADF4
CUT_WAIT_OLD = (60, 60, 60, 60, 50, 40)
CUT_WAIT_LEAST = 40                 # the shortest the factory has, 5th's: 0.8 s


def cut_wait_cells(moved):
    """{address: (the original's byte, the new one)} of a recipe's `cut_wait`."""
    if not isinstance(moved, dict) or not moved:
        raise ValueError("`cut_wait` is {gear: [the original's, the new one]}")
    out = {}
    for gear, pair in moved.items():
        if str(gear) not in [str(g) for g in range(1, 6)]:
            raise ValueError(f"`cut_wait` has no gear {gear!r} (1 to 5)")
        old = CUT_WAIT_OLD[int(gear)]
        if (not isinstance(pair, list) or len(pair) != 2 or pair[0] != old or isinstance(pair[1], bool)
                or not isinstance(pair[1], int) or not CUT_WAIT_LEAST <= pair[1] <= old):
            raise ValueError(f"`cut_wait` in gear {gear} is [{old}, {CUT_WAIT_LEAST} to {old}]")
        for k in (3, 4):
            out[CUT_WAIT_AT + 5 * int(gear) + k] = tuple(pair)
    return out


def spark_recipe(entry, recipes):
    """RECIPES' form of one entry of spark_recipes.json."""
    base = entry.get("from")
    if base not in recipes:
        raise ValueError(f"its `from`, {base!r}, is no recipe")
    cells = dict(recipes[base].get("cells", {}))
    if "closed_load" in entry:
        moved = closed_load_cells(entry["closed_load"])
        for i in range(len(CLOSED_SPARK_LOAD) - 1):
            cells.pop(CLOSED_SPARK_LOAD_AT + i, None)
        cells.update(moved)
    loads = closed_load_of(cells)
    for key, cell, what in (("spark", lambda r, c: (spark_cell(r, c),), "load"),
                            ("air", lambda r, c: (air_cell(r, c),),
                             "degC of the intake air"),
                            ("closed", lambda r, c: (closed_cell(r, c, loads),),
                             "load of the released-pedal table"),
                            ("cap", cap_cells, "deg of the throttle, the cap's map")):
        for rpm, row in entry.get(key, {}).items():
            for col, pair in row.items():
                at = cell(int(rpm), int(col))
                where = f"{rpm} rpm, {what} {col}"
                if (not isinstance(pair, list) or len(pair) != 2
                        or not all(isinstance(v, int) and not isinstance(v, bool)
                                   and 0 <= v <= 255 for v in pair)):
                    raise ValueError(f"{where}: not [the original's cell, "
                                     f"the new one]: {pair!r}")
                old, new = pair
                for a in at:
                    if a in cells and cells[a][0] != old:
                        raise ValueError(f"{where}: the original's cell is "
                                         f"{cells[a][0]} in {base!r}, {old} here")
                    if new == old:
                        cells.pop(a, None)
                    else:
                        cells[a] = (old, new)
    if "vent" in entry:
        cells.update(vent_cells(entry["vent"]))
    if "warm" in entry:
        for i in range(1, len(WARM_SPARK_OLD)):
            cells.pop(WARM_SPARK_DATA + i, None)
        cells.update(warm_cells(entry["warm"]))
    if "retard" in entry:
        for a, (old, new) in retard_cells(entry["retard"]).items():
            cells.pop(a, None)
            if new != old:
                cells[a] = (old, new)
    if "cut_wait" in entry:
        for a, (old, new) in cut_wait_cells(entry["cut_wait"]).items():
            cells.pop(a, None)
            if new != old:
                cells[a] = (old, new)
    if "jump" in entry:
        for a, (old, new) in jump_cells(entry["jump"]).items():
            if a in cells and cells[a][0] != old:
                raise ValueError(f"`jump`: the original's cell is {cells[a][0]} in {base!r}")
            if new == old:
                cells.pop(a, None)
            else:
                cells[a] = (old, new)
    more = {}
    if "cut_load" in entry:
        code = dict(recipes[base].get("code", {}))
        turned = cut_code(entry["cut_load"])
        if any(a in code for a in range(CUT_AT, CUT_AT + len(CUT_OLD))):
            raise ValueError("its `from` has the fuel cut's ten bytes turned "
                             "already")
        code.update(turned)
        more["code"] = code
    if "idle_air" in entry:
        code = dict(more.get("code", recipes[base].get("code", {})))
        for a in range(IDLE_AIR_AT, IDLE_AIR_AT + len(IDLE_AIR_OLD)):
            code.pop(a, None)
        code.update(idle_air_code(entry["idle_air"]))
        more["code"] = code
    release = entry.get("release")
    if recipes[base].get("fuelsave") is None:
        if release is not None:
            raise ValueError("`release` is for a `from` that carries one "
                             "(a ...-tel6 image or later)")
        return dict(recipes[base], cells=cells, **more)
    if (isinstance(release, bool) or not isinstance(release, int)
            or not 1 <= release <= 255):
        raise ValueError(f"its `from` is release {recipes[base]['fuelsave']}: "
                         "`release` names this image's own, 1 to 255")
    if any(r.get("fuelsave") == release for r in recipes.values()):
        raise ValueError(f"release {release} is another recipe's")
    return dict(recipes[base], cells=cells, fuelsave=release, **more)


def load_spark_recipes(path=SPARK_RECIPES, recipes=RECIPES):
    """Adds the recipes of spark_recipes.json to `recipes`, in the file's
    order (a recipe may stand on one before it); returns their names."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    names = []
    for name, entry in data.items():
        try:
            if name in recipes:
                raise ValueError("the name is taken")
            recipes[name] = spark_recipe(entry, recipes)
        except ValueError as e:
            raise ValueError(f"{os.path.basename(path)}: {name!r}: {e}") from None
        names.append(name)
    return names


def load_stored_recipes(recipes=RECIPES, stores=None):
    """Adds the recipes of the three stores -- spark_recipes.json,
    cyl_recipes.json and tune_recipes.json -- to `recipes`, each after the one it stands on,
    whichever file that is in; returns their names in that order."""
    if stores is None:
        stores = ((SPARK_RECIPES, spark_recipe), (CYL_RECIPES, cylfuel_recipe),
                  (TUNE_RECIPES, tune_recipe))
    waiting = []
    for path, make in stores:
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                waiting += [(path, name, entry, make)
                            for name, entry in json.load(fh).items()]
    names = []
    while waiting:
        left = []
        for path, name, entry, make in waiting:
            if entry.get("from") not in recipes and any(
                    entry.get("from") == other[1] for other in waiting):
                left.append((path, name, entry, make))
                continue
            try:
                if name in recipes:
                    raise ValueError("the name is taken")
                recipes[name] = make(entry, recipes)
            except ValueError as e:
                raise ValueError(
                    f"{os.path.basename(path)}: {name!r}: {e}") from None
            names.append(name)
        if len(left) == len(waiting):
            raise ValueError(
                f"{os.path.basename(left[0][0])}: {left[0][1]!r}: its "
                f"`from`, {left[0][2].get('from')!r}, stands on itself")
        waiting = left
    return names


load_stored_recipes()


def shaped(orig, name):
    """A shaped image by RECIPES[name]; returns (image, changes).

    Refuses anything but the original. A Stage Z base is built first
    (with its own balance); the shaped cells then add to the balance in
    one pass over the block, from the original's erased state.
    """
    if name not in RECIPES:
        raise ValueError(f"no recipe {name!r} (known: {', '.join(RECIPES)})")
    if hashlib.sha256(orig).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("not the original image (SHA-256 differs)")
    rec = RECIPES[name]
    if rec["base"]:
        img = bytearray(stagez(orig, rec["base"])[0])
        lo, hi = BALANCE
        img[lo:hi] = orig[lo:hi]        # rebalanced below, all in one
    else:
        img = bytearray(orig)
    r, c, start, rows = table(img, IDLE_TABLE)
    rpm = [p * RPM_PER_UNIT for p in r[2]]
    for want, value in rec["rows"].items():
        if want not in rpm:
            raise ValueError(f"0x{IDLE_TABLE:05X} has no {want}-rpm row")
        i = rpm.index(want)
        for j in range(c[1]):
            a = start + i * c[1] + j
            if orig[a] != ORIG_ROWS[want]:
                raise ValueError(f"0x{a:05X} holds {orig[a]}, not the "
                                 f"original's {ORIG_ROWS[want]}")
            img[a] = value
    if rec["idle"]:
        for o in IDLE_CURVES:
            ax = axis(img, o)
            if not ax or ax[0] != 155 or ax[1] != 4:
                raise ValueError(f"no idle-speed curve at 0x{o:05X}")
            d = ax[3]
            if tuple(orig[d:d + 4]) != IDLE_CURVE_ORIG:
                raise ValueError(f"0x{d:05X}: not the original idle curve")
            img[d:d + 4] = bytes(rec["idle"])
    for a, (old, new) in {**rec.get("cells", {}),
                          **rec.get("code", {})}.items():
        if orig[a] != old:
            raise ValueError(f"0x{a:05X} holds {orig[a]}, not the "
                             f"original's {old}")
        img[a] = new
    if rec.get("remap"):
        n = THROTTLE_SIZE
        for o, data in THROTTLE_MODELS.items():
            r, c, start, rows = table(orig, o)
            if (r[1], c[1], start) != (n, n, data):
                raise ValueError(f"0x{o:05X} is not the throttle model")
            for i, row in enumerate(remap_rows(c[2], rows, rec["remap"])):
                img[data + i * n:data + (i + 1) * n] = bytes(row)
    if rec.get("cylfuel"):
        save = rec.get("fuelsave")
        want = {**CYL_FUEL_CODE,
                **(tel9_code(rec["tune"]["code"]) if rec.get("tune")
                   else TELEMETRY8T_CODE if rec.get("target") is not None
                   else TELEMETRY8_CODE if rec.get("trim") is not None
                   else TELEMETRY7_CODE if rec.get("probe")
                   else TELEMETRY6_CODE if save is not None
                   else TELEMETRY5_CODE if rec.get("fuelsel") else {})}
        if img[CYL_MASK] != orig[CYL_MASK] or any(
                img[a] != new for a, (_, new) in want.items()):
            raise ValueError("a factor for each cylinder without its code, "
                             "or with the mask moved")
        for a, b in cylfuel_bytes(orig, rec["cylfuel"],
                                  rec.get("fuelsel", False) and save is None,
                                  save, rec.get("trim"), rec.get("target")).items():
            img[a] = b
        if rec.get("tune"):
            import m59tune
            data = m59tune.data_bytes(rec["tune"]["sets"], rec["tune"]["default"],
                                      m59tune.named_as(rec["fuelsave"], rec["tune"]["code"]))
            lo, hi = m59tune.DATA, m59tune.DATA + len(data)
            if any(b != 0xFF for b in orig[lo:hi]):
                raise ValueError(f"0x{lo:05X}-0x{hi - 1:05X} is not erased flash")
            img[lo:hi] = data
            if rec["tune"].get("stands"):
                import m59try
                if orig[m59try.OWN] != 0xFF:
                    raise ValueError(f"0x{m59try.OWN:05X} is not erased flash")
                img[m59try.OWN] = rec["tune"]["stands"]
    changes = [(a, orig[a], img[a]) for a in range(len(img))
               if img[a] != orig[a] and not BALANCE[0] <= a < BALANCE[1]]
    _balance(img, sum(new - old for _, old, new in changes))
    return bytes(img), changes


def shaped_cells(name):
    """Every address a recipe may change, the balance block included."""
    allowed = set(range(*BALANCE))
    rec = RECIPES[name]
    if rec["base"] or rec["rows"]:
        for ax, data, nr, nc, top in IGN_TABLES:
            allowed.update(range(data, data + nr * nc))
    if rec["idle"]:
        for o in IDLE_CURVES:
            allowed.update(range(o + 6, o + 10))
    allowed.update(rec.get("cells", {}))
    allowed.update(rec.get("code", {}))
    if rec.get("remap"):
        n = THROTTLE_SIZE
        for data in THROTTLE_MODELS.values():
            allowed.update(range(data, data + n * n))
    if rec.get("cylfuel"):
        allowed.update(range(CYL_FUEL_PTRS, CYL_FUEL_PTRS + 8))
        for at in CYL_FUEL_MAPS.values():
            allowed.update(range(at, at + CYL_FUEL_SIZE))
    if rec.get("fuelsel"):
        allowed.update(range(*FUELSEL_ROWS))
    if rec.get("fuelsave") is not None:
        allowed.update(range(TEL6_DATA_AT, TEL6_DATA_AT + 3))
    if rec.get("trim") is not None:
        allowed.update(range(TEL8_DATA_AT, TEL8_DATA_AT + 3))
    if rec.get("target") is not None:
        allowed.update(range(TEL8_TARGET_AT, TEL8_TARGET_AT + 8))
    if rec.get("tune"):
        import m59tune
        allowed.update(range(m59tune.DATA, m59tune.DATA_END))
        if rec["tune"].get("stands"):
            import m59try
            allowed.add(m59try.OWN)
    return allowed


def own_idle(release):
    """The idle's four a released image has in its own maps, in the firing
    order (1, 3, 4, 2), by its number on 0x6B2; None for a number no
    recipe has or one without a map for each cylinder."""
    for r in RECIPES.values():
        if r.get("fuelsave") == release and r.get("cylfuel"):
            return tuple(r["cylfuel"][c][0][0] for c in CYL_ORDER)
    return None


def own_setting(release):
    """The idle's setting a released image runs by itself, with none kept
    (`m59try.py`; 0 for one that has no settings), by its number on 0x6B2;
    None for a number no recipe has."""
    for r in RECIPES.values():
        if r.get("fuelsave") == release:
            return (r.get("tune") or {}).get("stands", 0)
    return None


def own_air(release):
    """The word the learnt idle air stands on after a write of a released
    image (055.3's cell `C4CE`; `idle_air_of`), by its number on 0x6B2:
    0x8000 to release 17, the recipe's `idle_air` from release 18; None for
    a number no recipe has."""
    for r in RECIPES.values():
        if r.get("fuelsave") == release:
            high = r.get("code", {}).get(IDLE_AIR_AT + 11)      # `LDB F1,#high`'s operand
            return (high[1] if high else IDLE_AIR_NOUGHT) << 8
    return None


def own_tune(release):
    """(the numbered set, its 22 cells) a released `...-tel9` image starts
    on with nothing kept over CAN -- its recipe's `default` (`m59tune.py`;
    release 17's is set 1, each cylinder's own spark at full load, where
    every image before it starts at nought) --, by its number on 0x6B2;
    None for a number no recipe has or an image without the tuning."""
    for r in RECIPES.values():
        if r.get("fuelsave") == release and r.get("tune"):
            return r["tune"]["default"], tuple(r["tune"]["sets"][r["tune"]["default"]])
    return None


# --------------------------------------------------------------- checks

def ident(img):
    return bytes(img[IDENT[0]:IDENT[1]]).decode("latin-1")


def verify(orig, img, steps, idle_only=False, recipe=None):
    """Every check a Stage Z image -- or, with `recipe`, a shaped image --
    must pass. Returns a list of failures.

    A recipe with `code` changes bytes above the calibration and balances
    them in the block inside it: the sum the ECU and NefMoto check (0xBF00)
    and the whole image's are kept, the calibration's own is not and is
    not asked."""
    bad = []
    code = RECIPES[recipe].get("code") if recipe in RECIPES else None
    if len(img) != SIZE:
        bad.append(f"size {len(img)}, not {SIZE}")
        return bad
    if ident(img) != ident(orig):
        bad.append("ident differs")
    if EXPECTED_SW not in img[IDENT[0]:IDENT[1]]:
        bad.append("software number missing")
    if (byte_sum(img) & 0xFFFF) != (byte_sum(orig) & 0xFFFF):
        bad.append("16-bit byte sum of the whole image differs")
    if not code and (byte_sum(img, 0, CAL_END) & 0xFFFF) != (
            byte_sum(orig, 0, CAL_END) & 0xFFFF):
        bad.append("16-bit byte sum of 0x0000-0xBFFF differs")
    if m59_sum(img) != stored_sum(img):
        bad.append("0xBF00 word does not match the sum")
    if stored_sum(img) != stored_sum(orig):
        bad.append("0xBF00 word changed")
    if marked(img):
        bad.append("a NefMoto calibration marker is set")
    if nefmoto_prepare(img) != img:
        bad.append("NefMoto's write would change the image")
    if recipe:
        ref, _ = shaped(orig, recipe)
        what = f"the shaped image {recipe!r}"
        allowed = shaped_cells(recipe)
    else:
        ref, _ = stagez(orig, steps, idle_only)
        what = (f"Stage Z at {steps} steps (negative: raised)"
                + (", idle rows only" if idle_only else ""))
        allowed = set()
        for ax, data, nr, nc, top in IGN_TABLES:
            allowed.update(range(data, data + nr * nc))
        allowed.update(range(*BALANCE))
    if img != ref:
        diff = [a for a in range(SIZE) if img[a] != ref[a]]
        bad.append(f"{len(diff)} bytes differ from {what}")
    stray = [a for a in range(SIZE) if img[a] != orig[a] and a not in allowed]
    if stray:
        bad.append(f"{len(stray)} bytes changed outside the cells it may "
                   f"change, first 0x{stray[0]:05X}")
    return bad


# --------------------------------------------------------------- printing

def deg(v):
    return v * DEG_PER_STEP + DEG_OFFSET


def print_table(img, o, show_deg=False):
    r, c, start, rows = table(img, o)
    print(f"0x{o:05X}: rows type {r[0]}, columns type {c[0]}, "
          f"data at 0x{start:05X}")
    print("  rpm   " + "".join(f"{x:>7d}" for x in c[2]))
    for p, row in zip(r[2], rows):
        cells = "".join(
            (f"{deg(v):7.2f}" if show_deg else f"{v:7d}") for v in row)
        print(f"{p * RPM_PER_UNIT:6d} {cells}")


def load(path):
    with open(path, "rb") as f:
        return f.read()


def main(argv=None):
    ap = argparse.ArgumentParser(description=" ".join(__doc__.split("\n\n")[0].split()))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("info"); s.add_argument("file")
    s = sub.add_parser("tables"); s.add_argument("file")
    s = sub.add_parser("table"); s.add_argument("file"); s.add_argument("addr")
    s.add_argument("--deg", action="store_true",
                   help="print ignition cells in degrees (fitted scale)")
    s = sub.add_parser("compare"); s.add_argument("a"); s.add_argument("b")
    s = sub.add_parser("calcheck"); s.add_argument("cal"); s.add_argument("full")
    s = sub.add_parser("unpack"); s.add_argument("b64"); s.add_argument("out")
    s.add_argument("--sha", required=True, help="the SHA-256 the artifact lists")
    s = sub.add_parser("shaped"); s.add_argument("orig"); s.add_argument("out")
    s.add_argument("--recipe", required=True, choices=sorted(RECIPES))
    for name in ("stagez", "verify"):
        s = sub.add_parser(name)
        s.add_argument("orig")
        s.add_argument("out" if name == "stagez" else "file")
        s.add_argument("--steps", type=int, default=4)
        s.add_argument("--advance", action="store_true",
                       help="raise the cells by --steps instead")
        s.add_argument("--idle-only", action="store_true",
                       help="leave the rows under 800 rpm alone -- the warm "
                            "idle's own (read 13/12): the idle's spark "
                            "stays the original's")
        if name == "verify":
            s.add_argument("--recipe", choices=sorted(RECIPES),
                           help="a shaped image; --steps and the rest "
                                "are then ignored")
    a = ap.parse_args(argv)

    if a.cmd == "unpack":
        import base64
        with open(a.b64, "rb") as f:
            img = base64.b64decode(b"".join(f.read().split()))
        sha = hashlib.sha256(img).hexdigest()
        if sha != a.sha.lower():
            print(f"REFUSED: SHA-256 {sha}, expected {a.sha}")
            return 1
        with open(a.out, "wb") as f:
            f.write(img)
        print(f"{a.out}: {len(img)} bytes, SHA-256 matches")
        return 0
    if a.cmd == "info":
        img = load(a.file)
        print(f"file      {a.file}")
        print(f"size      {len(img)}")
        print(f"sha256    {hashlib.sha256(img).hexdigest()}")
        print(f"original  {hashlib.sha256(img).hexdigest() == ORIGINAL_SHA256}")
        if len(img) >= IDENT[1]:
            print(f"ident     {ident(img)}")
        if len(img) == SIZE:
            end, i, j = hole_end(img)
            where = (f"found at 0x{i:05X}/0x{j:05X}" if i is not None
                     else "not found, the fallback")
            print(f"0xBF00    stored 0x{stored_sum(img):04X}, computed "
                  f"0x{m59_sum(img, end):04X} (hole to 0x{end:04X}, {where})")
            same = nefmoto_prepare(img) == img
            print(f"NefMoto   {'writes the file unchanged' if same else 'WOULD CHANGE THE FILE'}")
        print(f"byte sum  0x{byte_sum(img) & 0xFFFF:04X} (whole), "
              f"0x{byte_sum(img, 0, CAL_END) & 0xFFFF:04X} (0x0000-0xBFFF)")
        return 0
    if a.cmd == "tables":
        for t in walk(load(a.file)):
            if t[0] == "2d":
                _, o, t1, p1, t2, p2, e = t
                print(f"0x{o:05X} 2d {len(p1)}x{len(p2)} rows t{t1} {p1} "
                      f"cols t{t2} {p2} data 0x{e:05X}")
            else:
                _, o, t1, p1, data = t
                print(f"0x{o:05X} 1d t{t1} {p1} -> {data}")
        return 0
    if a.cmd == "table":
        print_table(load(a.file), int(a.addr, 16), a.deg)
        return 0
    if a.cmd == "compare":
        x, y = load(a.a), load(a.b)
        n = min(len(x), len(y))
        diff = [i for i in range(n) if x[i] != y[i]]
        print(f"sizes {len(x)} / {len(y)}, {len(diff)} bytes differ")
        for i in diff[:200]:
            print(f"  0x{i:05X}: {x[i]:3d} -> {y[i]:3d}")
        return 0 if not diff and len(x) == len(y) else 1
    if a.cmd == "calcheck":
        cal, full = load(a.cal), load(a.full)
        n = min(len(cal), CAL_END)
        # ECUFlasher fills 0x000-0x1FF and 0x400-0x4FF with 0xFF when it
        # writes; compare from 0x200 and skip 0x400-0x4FF.
        skip = set(range(0, 0x200)) | set(range(0x400, 0x500))
        # The held KWP1281 read does not return flash in two windows (the
        # blue cable's read of 11/12, every block answered): 0x1B00-0x1BDF
        # comes back as 0xFF over program code, and 0x1F60-0x1FFF, erased
        # in the image, comes back holding data the flash cannot hold
        # unprogrammed. Decision: both skipped, and each reported, so a
        # read that does return them is seen.
        for lo, hi, what in HELD_READ_WINDOWS:
            seg = cal[lo:min(hi, n)]
            state = ("all 0xFF" if seg and all(b == 0xFF for b in seg)
                     else "equal to the image" if seg == full[lo:min(hi, n)]
                     else "other bytes")
            print(f"skipped 0x{lo:04X}-0x{hi-1:04X} ({what}): read {state}")
            skip |= set(range(lo, hi))
        diff = [i for i in range(n) if i not in skip and cal[i] != full[i]]
        print(f"calibration read {len(cal)} bytes; compared 0x0200-0x{n-1:04X}"
              f" less 0x0400-0x04FF and the windows above;"
              f" {len(diff)} bytes differ")
        for i in diff[:50]:
            print(f"  0x{i:05X}: read {cal[i]:3d}, image {full[i]:3d}")
        if len(cal) != CAL_END:
            print(f"WARNING: expected {CAL_END} bytes")
        return 0 if not diff and len(cal) == CAL_END else 1
    if a.cmd == "stagez":
        orig = load(a.orig)
        steps = -a.steps if a.advance else a.steps
        img, changes = stagez(orig, steps, a.idle_only)
        bad = verify(orig, img, steps, a.idle_only)
        if bad:
            print("REFUSED:", "; ".join(bad))
            return 1
        with open(a.out, "wb") as f:
            f.write(img)
        print(f"{len(changes)} cells "
              f"{'raised' if a.advance else 'lowered'} by {a.steps} steps "
              f"({a.steps * DEG_PER_STEP:.2f} degrees)")
        if a.idle_only:
            print("NOTE: --idle-only keeps the rows the warm idle runs on "
                  "(ecu/README.md, *Which rows the idle runs on*): the "
                  "warm idle's spark stays the original's")
        for o, *_ in IGN_TABLES:
            print_table(img, o, show_deg=True)
        print(f"sha256 {hashlib.sha256(img).hexdigest()}")
        return 0
    if a.cmd == "shaped":
        orig = load(a.orig)
        img, changes = shaped(orig, a.recipe)
        bad = verify(orig, img, 0, recipe=a.recipe)
        if bad:
            print("REFUSED:", "; ".join(bad))
            return 1
        with open(a.out, "wb") as f:
            f.write(img)
        code = RECIPES[a.recipe].get("code", {})
        cells = [c for c in changes if c[0] not in code]
        print(f"{a.recipe}: {len(cells)} cells changed")
        for addr, old, new in cells:
            print(f"  0x{addr:05X}: {old:3d} -> {new:3d}")
        if code:
            at = [c[0] for c in changes if c[0] in code]
            print(f"and {len(at)} bytes of code, 0x{min(at):05X} to "
                  f"0x{max(at):05X} (m59tel.py prints them as instructions"
                  + ("; cylfuel.py code the fuel loop's"
                     if RECIPES[a.recipe].get("cylfuel") else "") + ")")
        for o, *_ in IGN_TABLES:
            print_table(img, o, show_deg=True)
        for o in IDLE_CURVES:
            d = axis(img, o)[3]
            print(f"0x{o:05X} idle rpm at -30/0/20/85 degC: "
                  + " ".join(str(v * 10) for v in img[d:d + 4]))
        print(f"sha256 {hashlib.sha256(img).hexdigest()}")
        return 0
    if a.cmd == "verify":
        orig, img = load(a.orig), load(a.file)
        bad = verify(orig, img, -a.steps if a.advance else a.steps,
                     a.idle_only, a.recipe)
        print("OK" if not bad else "FAILED: " + "; ".join(bad))
        return 0 if not bad else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
