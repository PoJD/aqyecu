#!/usr/bin/env python3
"""The spark and the fuel off the idle moved over CAN (`...-tel9`; the
owner, 23/12/2026; ecu/README.md, *The correction, its cells and its
limits*): the record, the requests, the code that adds the correction to
the maps, and the same rules in Python.

    python3 ecu/m59tune.py              # the code's sizes, the desk's checks
    python3 ecu/m59tune.py --listing    # and the code as m96dis.py reads it back
    python3 ecu/m59tune.py --image ORIG # and its places in the original image
    python3 ecu/m59tune.py recipe NEW ORIG --from BASE --release N --code VERSION
        [--set "WHY: CELL=N, CELL=N" ...] [--fold "CELL=N, ..."] [--idle C=V ...]
        [--air RPM:C=VALUE ...] --why ".." --write   # an image with it; --fold: a
        correction found by driving put into BASE's maps for good
    python3 ecu/m59tune.py image ORIG --recipe NAME   # the checks on that very image

**One correction beside the maps, nought until asked for** -- 22 cells of
four bits, signed, two a byte (the lower cell the lower half):

* 0-5 the spark at full throttle at `SPARK_FULL_RPM`, 6-9 at part throttle
  at `SPARK_PART_RPM`, 0.75 degCA a step;
* 10-21 cylinders 1, 2, 3, 4, three cells each: the fuel factor at part
  throttle, 1/128 a step; **the cylinder's own spark at full throttle**,
  0.75 degCA a step (`CYL_FROM`: from release 16, the code's version 6; to
  release 15 the fuel factor at full throttle to 3,000 rpm, a cell no
  recipe and no request ever moved); the fuel factor at full throttle
  from 4,000 rpm.

Between its cells it runs in a line, as the maps do: by the engine speed,
and by the load: the spark's part from `SPARK_FROM` on and whole at
`SPARK_FROM + SPARK_SPAN`, the fuel's from `LOAD_PART` to `LOAD_FULL`. Under
the first speed it fades out: nothing of it reaches the idle. **A
cylinder's own spark is the ECU's own term for it** (README, *A spark of
each cylinder's own*: a signed byte a slot, `CYL_TERM`, which this image
switches on with three bytes of the factory's code, `CYL_SWITCH`): the
code here writes the four (`cyl_step`), in one pass of `CYL_EVERY` and at
once where a step earlier has to go (`emit_cyl`) -- the cell whole from
4,000 rpm and from the load at which the common spark's is whole, fading
out below both, nought from 3,000 rpm down and under `SPARK_FROM`. **The spark's
is the higher** (23/12, an audit of the plan): at a load of 100 to 120 the
maps stand at the ECU's own best already, and what full throttle still has
to gain begins at about 110 and is whole at about 140.

**The record** (`TUNE`, 14 bytes of the kept window, sent as it stands on
pages 7 and 8 of 0x6B6): b0 the state -- bits 1-0 `KINDS`, bit 2 the last
request refused, bit 3 the guard fell, bits 7-4 the numbered set it began
from --, b1 the number of the request taken last, b2-b12 the cells, b13
the CRC-8 over b0-b12 begun from the image's release. **A record that is
not whole is nought.** `KEPT_AT` holds a copy a KEEP made, read at every
boot; without one the image's default set stands.

Holds no ECU code but this project's own. Standard library only.
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59tel as t   # noqa: E402
import m59bus        # noqa: E402
import m96dis        # noqa: E402
from m96asm import Asm  # noqa: E402

TUNE, SIZE, APPLIED = m59bus.TUNE, m59bus.TUNE_SIZE, m59bus.APPLIED
TICK = APPLIED + 1                # `step`'s own count of the passes, whatever the bus does
KEPT_AT = 0xC740                  # the kept copy, fourteen bytes
ROOM = (0xC730, 0xC750)           # the kept window's bytes that are the tuning's, the last two
#                                   the idle's kept setting (`m59try.py`)
CELLS_AT, CELL_BYTES, CELLS = 2, 11, 22
CRC_AT = SIZE - 1
KINDS = ("DEFAULT", "TEMP", "KEPT", "FAULT")
DEFAULT, TEMP, KEPT, FAULT = range(4)
REFUSED, FELL = 0x04, 0x08        # b0's bits 2 and 3

# ---- the requests, on 0x6B8 as the idle's: 'T', the operation, four
# bytes, the number, the CRC-8 over the seven
KEY = ord("T")
OP_CELL, OP_LOAD, OP_KEEP = 0x71, 0x72, 0x73
OPS = {OP_CELL: "CELL", OP_LOAD: "LOAD", OP_KEEP: "KEEP"}

# ---- the shape
RPM = 40
SPARK_FULL_RPM = (3000, 4000, 4600, 5000, 5600, 6200)
SPARK_PART_RPM = (2000, 3000, 4000, 5000)
FULL_AXIS = (65, 75, 100, 115, 125, 140, 155)     # the engine speed's units; the
PART_AXIS = (37, 50, 75, 100, 125)                # first is where it begins at nought
LOAD_PART, LOAD_SPAN = 70, 32     # the fuel, A6: part throttle to 70, full from 102
SPARK_FROM, SPARK_SPAN = 110, 28  # the spark: part throttle to 110, full from 138
LOAD_FULL = LOAD_PART + LOAD_SPAN
FUEL_FROM, FUEL_WHOLE = 37, 50    # 1,480 rpm, where the idle's bytes end, to 2,000
FUEL_LOW, FUEL_SPAN = 75, 25      # full throttle: 3,000 rpm and 4,000
SPARK_LEAST, SPARK_MOST = -8, 7
FUEL_PART = (-4, 7)
FUEL_FULL = (0, 7)                # never leaner than the maps at full throttle
FACTOR = (t.FUEL_LOW, t.FUEL_HIGH)               # what the factor is held to: 124-140
GUARD = 8                         # units of 0.75 degCA: 6 degCA of a cylinder's retard
CYL_FROM = 16                     # the first release whose cells 11, 14, 17 and 20 are each
CYL_CODE = 6                      # cylinder's own spark, and the first version of its code
CYL_CELL = {1: 11, 2: 14, 3: 17, 4: 20}
CYL_TERM = t.CYL_TERM             # D3CD: the ECU's own four bytes, by slot: cylinders 1, 3, 4, 2;
#                                   signed, 0.75 degCA, a negative one earlier
CYL_SWITCH = 0x0F0D0              # bank 3: JBC 8B,2 -- the test of a switch this calibration
CYL_SWITCH_OLD = bytes.fromhex("328B2D")   # never turns, left out: the term added always
CYL_SWITCH_NEW = b"\xfd\xfd\xfd"
CYL_FALLS, CYL_STANDS = 1, 2          # bank 9's verdict on the guard, to `step` (`emit_cyl`)
CYL_EVERY = 4                     # the passes between two writes of the ECU's four bytes with no retard
LIVE = t.CYL_LIVE                 # E8F5, a scratch byte (version 8 on): nought while no step earlier
#                                   stands in the ECU's four bytes, else the load they were made at
#                                   less `CYL_SLACK` -- under it they are made anew at once
CYL_SLACK = 4                     # of the fade's 28: a seventh of a cell, under half a step of +3
EDGE_FIRST = 18                   # the first release with it (version 8 of the code; the audit's A028)
#                                   at the guard (a power of two: `TICK`'s low bits), version 7 on
WITHHELD = 0x40                   # `APPLIED` from the spark's hook to `step` (version 7 on): a
#                                   step earlier wanted and not added, a retard at the guard
GUARD_FIRST = 17                  # the first release whose common step reads the guard before it is added
CYL_SCALE = (32, 175)             # the two weights' product, 0 to 700, as 0 to 128
TOP_CYL, TOP_STEPS = 3, 2         # -- and at the top cylinder 3 two steps later still, where its own cell
TOP_FROM = 147                    # has it a step later at all (version 10, release 20; the owner,
TOP_FIRST = 20                    # 30/12/2026): from 5,880 rpm the load falls to where a cell is but
#                                   half given, and it was 3 alone that knocked there (`166`)
TOP_ANY = 21                      # the first release that gives them from a load of `SPARK_FROM` on
#                                   whatever the cell itself rounds to there (version 11; was
#                                   docs/proposals.md C89): in release 20 only where it was a step at all
PACE_FIRST, PACE_CODE = 21, 11    # the first release whose cell 12 is the dashpot's pace at a release of
PACE_CELL, PACE_MOST = 12, 2      # the pedal (`m59try.build_pace`; the owner, 1/1/2027; was C91): 0 the
#                                   factory's, 1 one and a half times as slow, 2 twice. To release 20 it
#                                   was "fuel 1 high"; the other three of those, cells 15, 18 and 21, act
SPARE_CELLS = (15, 18, 21)        # on nothing from it on: full throttle has the maps' fuel alone

# ---- the places
CODE = 0x23B70                    # bank 8, behind the frames' code (to version 2 0x23BD0, to
#                                   version 5 0x23BC4)
END = 0x23FF0                     # not to the bank's end: the processor fetches ahead of what it
#                                   runs, and the original leaves those bytes erased in every bank
DATA = 0x06C44                    # the common area: the axes, the numbered sets
DATA_END = 0x06C68                # (behind them `m59try.py`'s way to the dashpot's pace, from version 11,
#                                   then its way round the lambda controller at full load, `0x06C80`,
#                                   and its tables; to version 5 0x06C90, to version 10 0x06C80)
ENTRY = {k: m96dis.logical(CODE) + 3 * i
         for i, k in enumerate(("boot", "request", "step", "spark"))}
AXES_AT = DATA
DEFAULT_AT = DATA + len(FULL_AXIS) + len(PART_AXIS)
COUNT_AT = DEFAULT_AT + 1
SETS_AT = COUNT_AT + 1
MOST_SETS = min(16, (DATA_END - SETS_AT) // CELL_BYTES)
SPARK_HOOK = 0x20FE5              # bank 8: SUB F0,#001E, the main map's sum with the plate open
SPARK_HOOK_OLD = bytes.fromhex("691E00F0")


# ------------------------------------------------------------ the rules

def _old(release):
    """Whether `release` is an image before `CYL_FROM` (None: the code as
    it stands here)."""
    return release is not None and release < CYL_FROM


def named_as(release, code):
    """The release a recipe's cells are named and limited as: its own, or
    the last before `CYL_FROM` where its code is older than `CYL_CODE`,
    or before `PACE_FIRST` where it is older than `PACE_CODE` (a tool
    knows an image by its release alone; a recipe names both)."""
    if (code or 0) < CYL_CODE:
        return min(release, CYL_FROM - 1)
    return release if code >= PACE_CODE else min(release, PACE_FIRST - 1)


def paces(release):
    """Whether `release` has the dashpot's pace in `PACE_CELL` (None: the
    code as it stands here)."""
    return release is None or release >= PACE_FIRST


def limits(cell, release=None):
    """(least, most) step a request may leave in `cell` (the pace's and the
    spare cells' are the code's own, 0 to 7: a pace over `PACE_MOST` is
    `PACE_MOST`'s, and `ecutune.py` sends none)."""
    if not 0 <= cell < CELLS:
        raise ValueError(f"a cell is 0 to {CELLS - 1}")
    if cell < 10 or (cell - 10) % 3 == 1 and not _old(release):
        return SPARK_LEAST, SPARK_MOST
    return FUEL_FULL if (cell - 10) % 3 else FUEL_PART


def cell_of(kind, *where):
    """A cell's number: ("full", rpm), ("part", rpm) for the spark,
    ("cyl", cylinder) for a cylinder's own, ("fuel", cylinder, "part" |
    "high") -- and "low" for the cell that was the fuel's to release 15,
    "high" for those that were to release 20 --, ("pace",)."""
    if kind == "pace":
        return PACE_CELL
    if kind == "full":
        return SPARK_FULL_RPM.index(where[0])
    if kind == "part":
        return 6 + SPARK_PART_RPM.index(where[0])
    if kind == "cyl":
        if where[0] not in CYL_CELL:
            raise ValueError("a cylinder is 1 to 4")
        return CYL_CELL[where[0]]
    if kind == "fuel":
        c, k = where
        if c not in (1, 2, 3, 4):
            raise ValueError("a cylinder is 1 to 4")
        return 10 + 3 * (c - 1) + ("part", "low", "high").index(k)
    raise ValueError(kind)


def pack(cells):
    """22 steps, or {cell: step}, as the record's eleven bytes."""
    if isinstance(cells, dict):
        cells = [cells.get(i, 0) for i in range(CELLS)]
    if len(cells) != CELLS or any(not -8 <= v <= 7 for v in cells):
        raise ValueError(f"{CELLS} steps of -8 to 7")
    return bytes((cells[i] & 15) | (cells[i + 1] & 15) << 4 for i in range(0, CELLS, 2))


def unpack(data):
    """The eleven bytes as 22 steps."""
    out = []
    for b in bytes(data):
        out += [(v ^ 8) - 8 for v in (b & 15, b >> 4)]
    return out


def cell_names(release=None):
    """The cells' names in their order, as a recipe and a tool write them:
    "full 4000", "part 2000", "fuel 1 part", "cyl 1", "fuel 1 high" -- and
    for an image before `CYL_FROM` "fuel 1 low" where "cyl 1" stands;
    from `PACE_FIRST` on "pace" and "spare 2" to "spare 4" in the place of
    "fuel 1 high" to "fuel 4 high"."""
    mid = (lambda c: f"fuel {c} low") if _old(release) else (lambda c: f"cyl {c}")
    last = ((lambda c: f"spare {c}" if c > 1 else "pace") if paces(release) else (lambda c: f"fuel {c} high"))
    return ([f"full {r}" for r in SPARK_FULL_RPM] + [f"part {r}" for r in SPARK_PART_RPM]
            + [n for c in (1, 2, 3, 4) for n in (f"fuel {c} part", mid(c), last(c))])


def sets_of(entries, release=None):
    """A recipe's `sets` as lists of 22 steps, set 0 (nought) before them."""
    names, out = cell_names(release), [(0,) * CELLS]
    if not isinstance(entries, list):
        raise ValueError("`sets` is a list")
    for e in entries:
        odd = sorted(set(e) - set(names) - {"why"})
        if odd:
            raise ValueError(f"no cell {odd[0]!r} (they are: {', '.join(names)})")
        v = [e.get(n, 0) for n in names]
        if any(isinstance(x, bool) or not isinstance(x, int) for x in v) or not any(v):
            raise ValueError("a set is whole steps, one of them at least not 0")
        if paces(release) and (any(v[i] for i in SPARE_CELLS) or v[PACE_CELL] > PACE_MOST):
            raise ValueError(f"a spare cell acts on nothing, and the pace is 0 to {PACE_MOST}")
        out.append(tuple(v))
    return out


def crc(data, release):
    return t.crc8(bytes(data), release)


def record(cells=(0,) * CELLS, kind=DEFAULT, release=1, number=0, base=0,
           refused=False, fell=False):
    """The fourteen bytes."""
    b = bytes((kind | (REFUSED if refused else 0) | (FELL if fell else 0) | base << 4,
               number)) + pack(cells)
    return b + bytes((crc(b, release),))


def read(data, release):
    """A record's fields; `whole` False where its CRC is not the release's."""
    data = bytes(data)
    if len(data) != SIZE:
        raise ValueError("a record is fourteen bytes")
    return {"kind": KINDS[data[0] & 3], "refused": bool(data[0] & REFUSED),
            "fell": bool(data[0] & FELL), "set": data[0] >> 4, "number": data[1],
            "cells": unpack(data[CELLS_AT:CRC_AT]),
            "whole": crc(data[:CRC_AT], release) == data[CRC_AT], "release": release}


def words(r, release=None):
    """`read()`'s record in a line: whose it is, the set, the cells off
    nought by name (`release`'s names, else those of the release it was
    read for), the last request."""
    release = r.get("release") if release is None else release
    if not r["whole"]:
        return "NOT WHOLE: its sum is wrong for this release"
    kind = {"DEFAULT": "the image's own", "TEMP": "for this key cycle",
            "KEPT": "kept over the key", "FAULT": "at nought after a fault"}[r["kind"]]
    cells = ", ".join(f"{n} {v:+d}" for n, v in zip(cell_names(release), r["cells"]) if v)
    return (f"{kind}, from set {r['set']}: {cells or 'every cell at nought'}; "
            + (f"request {r['number']} last" if r["number"] else "no request since the reset")
            + (", REFUSED" if r["refused"] else "")
            + (", THE GUARD FELL: no spark added until the next key (a cylinder's "
               "knock retard reached 6 degCA)" if r["fell"] else ""))


def request(op, number, *args):
    """The eight bytes on 0x6B8: CELL (cell, step), LOAD (set), KEEP."""
    b = bytes((KEY, op, *(v & 0xFF for v in args), *(0,) * (4 - len(args)), number))
    return b + bytes((t.crc8(b),))


def data_bytes(sets=((0,) * CELLS,), default=0, release=None):
    """The common area's part: the two axes, the default set's number, how
    many sets there are, the sets. Set 0 is the image's own maps: nought."""
    sets = [pack(s) for s in sets]
    if not 1 <= len(sets) <= MOST_SETS:
        raise ValueError(f"1 to {MOST_SETS} sets")
    if any(sets[0]) or not 0 <= default < len(sets):
        raise ValueError("set 0 is nought, and the default is one of the sets")
    for s in sets:
        for i, v in enumerate(unpack(s)):
            if not limits(i, release)[0] <= v <= limits(i, release)[1]:
                raise ValueError(f"cell {i}: {v:+d} is out of its limits {limits(i, release)}")
    return (bytes(FULL_AXIS) + bytes(PART_AXIS) + bytes((default, len(sets)))
            + b"".join(sets))


def _lerp(lo, hi, f, d):
    return (lo * (d - f) + hi * f) // d


def _weight(load, least=LOAD_PART, span=LOAD_SPAN):
    return min(max(load - least, 0), span)


def _curve(axis, steps, speed):
    """In 16ths of a step, 128 for nought, as the code has it."""
    if speed < axis[0]:
        return 128
    lo = 128
    for k, v in enumerate(steps):
        hi = (v + 8) * 16
        if speed < axis[k + 1]:
            return _lerp(lo, hi, speed - axis[k], axis[k + 1] - axis[k])
        lo = hi
    return lo


def spark_step(cells, speed, load, fell=False):
    """The steps of 0.75 degCA the code adds to the four's spark at an
    engine speed (units of 40 rpm) and a load (A6)."""
    v = _lerp(_curve(PART_AXIS, cells[6:10], speed), _curve(FULL_AXIS, cells[:6], speed),
              _weight(load, SPARK_FROM, SPARK_SPAN), SPARK_SPAN)
    s = (v + 8 >> 4) - 8
    return 0 if fell and s > 0 else s


def cyl_step(cells, cylinder, speed, load, fell=False, release=None):
    """The steps of 0.75 degCA earlier the code gives one cylinder's own
    spark at an engine speed (units of 40 rpm) and a load (A6): its cell
    by the two weights -- the speed's from `FUEL_LOW` over `FUEL_SPAN`,
    the load's from `SPARK_FROM` over `SPARK_SPAN` --, to the nearest
    step; a step earlier dropped where `fell`: the guard fallen, or any
    cylinder's retard at `GUARD` on the pass's own reading (`emit_cyl`).
    Cylinder `TOP_CYL`'s, where its cell is a step later, `TOP_STEPS`
    later still from `TOP_FROM` on -- in an image of `TOP_FIRST` and
    after it, to `TOP_ANY` only where the cell rounds to a step there at
    all (`release` None: the code as it stands here)."""
    wr, wl = min(speed - FUEL_LOW, FUEL_SPAN), min(load - SPARK_FROM, SPARK_SPAN)
    if wr < 0 or wl < 0:
        return 0
    step = cells[CYL_CELL[cylinder]]
    q = abs(step) * (wr * wl * CYL_SCALE[0] // CYL_SCALE[1]) + 64 >> 7
    if (step < 0 and cylinder == TOP_CYL and speed >= TOP_FROM
            and (release is None or release >= TOP_ANY or q and release >= TOP_FIRST)):
        q += TOP_STEPS
    return (0 if fell else q) if step > 0 else -q


def cyl_bytes(cells, speed, load, fell=False, release=None):
    """`CYL_TERM`'s four bytes as the code leaves them, by slot."""
    return bytes(-cyl_step(cells, c, speed, load, fell, release) & 0xFF for c in t.FIRING)


def fuel_word(word, cells, cylinder, speed, load, release=None):
    """The factor (256ths of a byte) the injection takes for the lookup's
    `word`, at an engine speed (units) and a load. (The cell between the
    two is the cylinder's own spark: nought here; from `PACE_FIRST` on
    there is none at full throttle, the maps' own.)"""
    if speed <= FUEL_FROM or not any(cells[10:]):
        return word
    part, high = ((cells[k + 3 * cylinder] + 8) * 16 for k in (7, 9))
    high = 128 if paces(release) else high
    low = 128
    full = _lerp(low, high, min(max(speed - FUEL_LOW, 0), FUEL_SPAN), FUEL_SPAN)
    v = _lerp(part, full, _weight(load), LOAD_SPAN)
    if speed < FUEL_WHOLE:
        v = _lerp(128, v, speed - FUEL_FROM, FUEL_WHOLE - FUEL_FROM)
    return min(max(word + v * 16 - 2048, FACTOR[0] << 8), FACTOR[1] << 8)


# ------------------------------------------------------------- the code
# Registers: the map lookup's own scratch, E0-EF and 1A-1F, which every
# caller here has just let the lookup use; F0-F7 as each part says.
F0, F1, F2, F4, F5, F6, F7 = 0xF0, 0xF1, 0xF2, 0xF4, 0xF5, 0xF6, 0xF7
FA, FB = 0xFA, 0xFB
E0, E2, E4, E6, E8, EC, EE = 0xE0, 0xE2, 0xE4, 0xE6, 0xE8, 0xEC, 0xEE
R1A, R1C, R1E = 0x1A, 0x1C, 0x1E


def emit_nib(a, name="nib"):
    """E0 (a cell's number) -> E0, its step plus 8. Uses E2."""
    a.label(name)
    a.ld(E2, E0)
    a.shr(E2, 1)
    a.ldb_idx(E2, TUNE + CELLS_AT, E2)
    a.jbc(E0, 0, name + "_low")
    a.shrb(E2, 4)
    a.label(name + "_low")
    a.andb_imm(E2, 0x0F)
    a.xorb_imm(E2, 0x08)
    a.ldbze(E0, E2)
    a.ret()


def emit_lerp(a, name="lerp"):
    """E4 = (E4 x (EE - EC) + E8 x EC) / EE. Uses E2, E4-EB."""
    a.label(name)
    a.ld(E2, EE)
    a.sub(E2, EC)
    a.mulu(E4, E2)
    a.mulu(E8, EC)
    a.add(E4, E8)
    a.clr(E6)
    a.divu(E4, EE)
    a.ret()


def emit_weight(a, least, span, name="weight"):
    """EC = how far the load stands from part to full throttle, of EE."""
    a.label(name)
    a.ldbze(EC, t.Y_REG)
    a.sub_imm(EC, least)
    a.jc(name + "_up")                   # no borrow
    a.clr(EC)
    a.label(name + "_up")
    a.ld_imm(EE, span)
    a.cmp(EC, EE)
    a.jnc(name + "_in")                  # a borrow: under full throttle
    a.ld(EC, EE)
    a.label(name + "_in")
    a.ret()


def build(sel=None):
    """Bank 8's part: (the assembler, its bytes), for erased flash at
    `CODE`: a table of four jumps (`ENTRY`), then

    `boot`, from `build_sel()`'s once the records are read: the kept copy,
    or the image's default set. `request`: a frame whose b0 is `KEY`,
    before the start or with the engine running alike -- taken only with
    the car standing and the engine at the idle or still (the trim's own
    limits, `TRIM_DATA`), one step of one cell at most. `step`, once a
    pass by its own count, a burst sent or not (off the bus the engine
    runs on): the guard, and once in 16 the record held to its CRC. `spark`,
    in the place of `SPARK_HOOK`'s instruction."""
    import m59try
    if sel is None:
        sel = t.build_sel()[0].labels
    every = m59try.entry("every")
    a = Asm(m96dis.logical(CODE))
    for name in ("boot", "request", "step", "spark"):
        a.jump(name)

    def ours(no):
        a.ldb_mem(F7, t.OURS)            # something foreign in the window: hands off
        a.cmpb_imm(F7, t.OURS_KEY)
        a.jne(no)

    # ---- the spark, every pass: F0 the sum so far
    a.label("k_quit")                    # (before the entry: a short jump's reach)
    a.ret()
    a.label("spark")
    a.sub_imm(F0, 0x001E)                # the ECU's own instruction
    a.ldb_mem(FA, t.OURS)
    a.cmpb_imm(FA, t.OURS_KEY)
    a.jne("k_quit")
    a.ldb_mem(FA, TUNE + CELLS_AT)
    for k in range(1, 5):
        a.orb_mem(FA, TUNE + CELLS_AT + k)
    a.je("k_none")                       # ten noughts: FA is nought
    a.ldbze(R1C, t.X_REG)
    a.ld_imm(R1A, AXES_AT + len(FULL_AXIS))
    a.ldb_imm(FA, 6)
    a.ldb_imm(FB, 4)
    a.call("curve")
    a.push(E4)
    a.ld_imm(R1A, AXES_AT)
    a.clrb(FA)
    a.ldb_imm(FB, 6)
    a.call("curve")
    a.ld(E8, E4)
    a.pop(E4)
    a.call("weight")
    a.call("lerp")
    a.add_imm(E4, 8)
    a.shr(E4, 4)
    a.sub_imm(E4, 8)                     # the steps, signed
    a.je("k_add")                        # none,
    a.jbs(E4, 7, "k_add")                # or a step later: as it stands
    a.ldb_mem(FA, TUNE)                  # a step earlier: the guard is read here, before it
    a.jbs(FA, 3, "k_drop")               # is added (from version 7; to version 6 `step`
    a.ldb_imm(FA, GUARD - 1)             # read the four retards behind this sum, and a step
    for k in range(3):                   # stood in one computation of the spark with a
        a.cmpb_mem(FA, 0xCDF7 + 2 * k)   # retard at 6 degCA from before)
        a.jnc("k_held")                  # a borrow: 6 degCA or more
    a.cmpb_mem(FA, 0xCDF7 + 6)
    a.jc("k_add")
    a.label("k_held")
    a.ldb_imm(FA, WITHHELD)              # nothing added, and `step` told: it seals the guard
    a.clr(E4)                            # in this pass
    a.sjmp("k_none")
    a.label("k_drop")
    a.clr(E4)                            # the guard fell before: nothing added
    a.label("k_add")
    a.add(F0, E4)
    a.ldb(FA, E4)
    a.label("k_none")
    a.stb_mem(FA, APPLIED)
    a.ret()
    # ---- a row of the spark by the engine speed (1C): 1A its axis, FA its
    #      first cell, FB how many -> E4 in 16ths of a step, 128 nought
    a.label("curve")
    a.ld_imm(R1E, 128)
    a.ldbze_inc(EC, R1A)
    a.cmp(R1C, EC)
    a.jnc("v_out")                       # a borrow: below where it begins
    a.label("v_next")
    a.ldbze(E0, FA)
    a.call("nib")
    a.shl(E0, 4)
    a.ld(E8, E0)
    a.ldbze_inc(EE, R1A)
    a.cmp(R1C, EE)
    a.jc("v_on")                         # no borrow: at this cell's speed or over
    a.sub(EE, EC)
    a.ld(E0, R1C)
    a.sub(E0, EC)
    a.ld(EC, E0)
    a.ld(E4, R1E)
    a.sjmp("lerp")
    a.label("v_on")
    a.ld(R1E, E8)
    a.ld(EC, EE)
    a.incb(FA)
    a.djnz(FB, "v_next")
    a.label("v_out")
    a.ld(E4, R1E)
    a.ret()
    emit_nib(a)
    emit_lerp(a)
    emit_weight(a, SPARK_FROM, SPARK_SPAN)
    # ---- the boot (F0-F7 free)
    a.label("boot")
    ours("weight_in")                    # the RET just above
    a.stb_mem(0x00, APPLIED)
    a.ldb_mem(F7, KEPT_AT)
    a.cmpb_imm(F7, 0)
    a.je("b_own")                        # nothing kept
    a.andb_imm(F7, 0x03)
    a.cmpb_imm(F7, KEPT)
    a.jne("fault")
    a.ld_imm(F2, KEPT_AT)
    a.call("sum")
    a.cmpb_mem(F5, KEPT_AT + CRC_AT)
    a.jne("fault")
    a.ldbze_imm(F0, SIZE)
    a.label("b_copy")
    a.ldb_idx(F7, KEPT_AT - 1, F0)
    a.stb_idx(F7, TUNE - 1, F0)
    a.djnz(F0, "b_copy")
    a.ldb_imm(F2, CELLS - 1)             # and every cell within its limits: a CRC
    a.label("b_limit")                   # of one byte lets one wrong record in 256 by
    a.ldbze(E0, F2)
    a.call("nib")
    a.call("bounds")
    a.cmpb(E0, F4)
    a.jnc("fault")
    a.cmpb(F5, E0)
    a.jnc("fault")
    a.subb_imm(F2, 1)
    a.jc("b_limit")                      # no borrow: down to cell 0
    a.ldb_mem(F7, TUNE)
    a.andb_imm(F7, 0xFF ^ (REFUSED | FELL))
    a.sjmp("b_state")
    a.label("b_own")
    a.ldb_mem(F6, DEFAULT_AT)
    a.call("load")
    a.label("b_state")
    a.stb_mem(F7, TUNE)
    a.stb_mem(0x00, TUNE + 1)
    a.sjmp("seal")
    # ---- a record that is not whole: nought, and said so
    a.label("fault")
    a.ldbze_imm(F0, SIZE)
    a.label("f_clear")
    a.stb_idx(0x00, TUNE - 1, F0)
    a.djnz(F0, "f_clear")
    a.ldb_imm(F7, FAULT)
    a.stb_mem(F7, TUNE)
    a.label("seal")
    a.ld_imm(F2, TUNE)
    a.call("sum")
    a.stb_mem(F5, TUNE + CRC_AT)
    a.label("b_out")
    a.ret()
    a.label("sum")                       # F5 the CRC of thirteen bytes from F2
    a.ldb_mem(F5, t.TEL6_DATA + 2)       # begun from the image's release
    a.ldb_imm(F4, CRC_AT)
    a.lcall(sel["crc_on"])
    a.ret()
    a.label("load")                      # set F6's cells into the record; F7 its
    a.mulub_imm(F2, F6, CELL_BYTES)      # number in b0's high half
    a.ldbze_imm(F0, CELL_BYTES)
    a.label("l_copy")
    a.ldb_idx(F7, SETS_AT, F2)
    a.push(F2)
    a.ld_imm(F2, TUNE + CELLS_AT + CELL_BYTES)
    a.sub(F2, F0)
    a.stb_short(F7, 0, F2)
    a.pop(F2)
    a.add_imm(F2, 1)
    a.djnz(F0, "l_copy")
    a.ldb(F7, F6)
    a.shlb(F7, 4)
    a.ret()
    a.label("bounds")                    # cell F2's least and most, plus 8: F4, F5.
    a.ldb_imm(F4, 8 + SPARK_LEAST)       # Uses F0
    a.ldb_imm(F5, 8 + SPARK_MOST)        # (the fuel's most is the same)
    a.ldb(F0, F2)
    a.subb_imm(F0, 10)
    a.jnc("n_out")                       # a borrow: the spark's
    a.label("n_third")
    a.cmpb_imm(F0, 3)
    a.jnc("n_which")                     # a borrow: 0, 1 or 2 -- which of a cylinder's three
    a.subb_imm(F0, 3)
    a.sjmp("n_third")
    a.label("n_which")
    a.cmpb_imm(F0, 1)
    a.je("n_out")                        # the cylinder's own spark: the spark's limits
    a.ldb_imm(F4, 8 + FUEL_FULL[0])      # (a load changes no flag)
    a.jh("n_out")                        # the fuel at full throttle
    a.ldb_imm(F4, 8 + FUEL_PART[0])      # at part throttle
    a.label("n_out")
    a.ret()
    # ---- once a pass, a burst sent or not: the guard; once in 16 the
    #      record held to its CRC (F0-F7 free: the caller keeps them)
    a.label("step")
    ours("n_out")                        # the RET just above
    a.lcall(every)                       # the idle's order, while one runs
    a.jbc(*t.CUT, "s_teeth")             # the overrun's fuel cut: the crank's teeth round each
    a.ldb_imm(F7, m59try.TEETH_CALL)     # dead centre, bank 9's (version 9 built anew; C82)
    a.lcall(m59try.TRAMP9)
    a.label("s_teeth")
    # Each cylinder's own spark, bank 9's part (`emit_cyl`): the ECU's four bytes written
    # from the cells. **Called in one pass of `CYL_EVERY`** -- the cells' two weights move
    # slowly, and called every pass (version 6, and the first build of 7) it took a pass at
    # full throttle past what the gate allows over the original's --, **and at once (the
    # audit's A028, version 8 on)**: in a pass in which the spark's hook held its step back;
    # in one that finds the load under what the bytes were made for with a step earlier
    # standing in them (`LIVE`: to version 7 it stood for up to three passes behind a fall
    # of the load, A028.1); and in one that reads a retard at the guard **while a step
    # earlier stands or the common one is given** -- with none of either there is nothing
    # to take away, and the four retards are not read here at all (to version 7 a retard
    # held at the guard called every pass, the guard fallen long since or no step in the
    # set: A028.3). F5 `CYL_FALLS`: the guard falls.
    a.ldb_mem(F6, APPLIED)
    a.cmpb_imm(F6, WITHHELD)
    a.je("s_call")
    a.ldb_mem(F7, LIVE)
    a.cmpb(t.Y_REG, F7)
    a.jnc("s_call")                      # a borrow: the load fell under the bytes' own
    a.jbs(F6, 7, "s_stands")             # the common step later: as none
    a.orb(F7, F6)
    a.label("s_stands")
    a.cmpb_imm(F7, 0)
    a.je("s_tick")                       # no step earlier anywhere: one pass in four
    a.ldb_imm(F7, GUARD - 1)
    for k in range(4):
        a.cmpb_mem(F7, 0xCDF7 + 2 * k)
        a.jnc("s_call")                  # a borrow: 6 degCA or more
    a.label("s_tick")
    a.ldb_mem(F7, TICK)
    a.andb_imm(F7, CYL_EVERY - 1)
    a.jne("s_crc")
    a.label("s_call")
    a.ldb_imm(F7, m59try.CYL_CALL)
    a.lcall(m59try.TRAMP9)
    a.cmpb_imm(F5, CYL_FALLS)
    a.je("s_fell")
    a.label("s_crc")
    a.ldb_mem(F7, TICK)
    a.incb(F7)
    a.stb_mem(F7, TICK)
    a.andb_imm(F7, 0x0F)
    a.jne("s_out")
    a.ld_imm(F2, TUNE)
    a.call("sum")
    a.cmpb_mem(F5, TUNE + CRC_AT)
    a.jne("s_bad")
    a.label("s_out")
    a.ret()
    a.label("s_bad")
    a.jump("fault")
    a.label("s_fell")
    a.ldb_mem(F7, TUNE)
    a.jbs(F7, 3, "s_crc")
    a.ld_imm(F2, TUNE)                   # never a seal on a record not whole
    a.call("sum")
    a.cmpb_mem(F5, TUNE + CRC_AT)
    a.jne("s_bad")
    a.ldb_mem(F7, TUNE)
    a.orb_imm(F7, FELL)
    a.stb_mem(F7, TUNE)
    a.jump("seal")
    # ---- a request (F0-F7 free)
    a.label("request")
    ours("s_out")
    a.ldb_mem(F7, t.CFG_3)               # eight bytes received
    a.andb_imm(F7, 0xF0)
    a.cmpb_imm(F7, 0x80)
    a.jne("s_out")
    a.ldbze_imm(F0, 8)
    a.label("q_copy")
    a.ldb_idx(F7, t.DATA3 - 1, F0)
    a.stb_idx(F7, t.REQ - 1, F0)
    a.djnz(F0, "q_copy")
    a.ldb_mem(F7, t.CTL1_3)
    a.jbs(F7, 1, "q_no")                 # another came while this one was read
    a.ld_imm(F2, t.REQ)
    a.ldb_imm(F4, 7)
    a.lcall(sel["crc"])
    a.cmpb_mem(F5, t.REQ + 7)
    a.jne("q_no")
    a.ldb_mem(F7, t.REQ + 6)
    a.cmpb_imm(F7, 0)
    a.je("q_no")
    a.cmpb_mem(F7, TUNE + 1)
    a.jne("q_new")                       # taken already: the record says how
    a.label("q_no")
    a.ret()
    a.label("q_new")
    a.ld_imm(F2, TUNE)                   # the record whole before it is changed
    a.call("sum")
    a.cmpb_mem(F5, TUNE + CRC_AT)
    a.je("q_whole")
    a.call("fault")
    a.label("q_whole")
    a.ldb_mem(F7, t.REQ + 6)
    a.stb_mem(F7, TUNE + 1)
    a.ldb_mem(F7, TUNE)
    a.andb_imm(F7, 0xFF ^ REFUSED)
    a.stb_mem(F7, TUNE)
    a.ldb_mem(F7, t.SPEED)               # the car standing, the engine at the idle
    a.cmpb_mem(F7, t.TRIM_DATA)          # or still
    a.jh("q_near")
    a.ldb(F7, t.X_REG)
    a.cmpb_mem(F7, t.TRIM_DATA + 1)
    a.jh("q_near")
    a.ldb_mem(F7, t.REQ + 1)
    a.cmpb_imm(F7, m59try.OP_TRY)        # the idle's settings, `m59try.py`'s: TRY, STAND
    a.jnc("q_ours")                      # and, release 13 on, RESTORE -- the three as one
    a.cmpb_imm(F7, m59try.OP_RESTORE + 1)    # range, in the ten bytes the two took: this
    a.jnc("q_try")                       # part fills bank 8 to `END`, to the byte
    a.label("q_ours")
    a.ldb_mem(F7, t.REQ + 4)             # b4 and b5 are nobody's here
    a.orb_mem(F7, t.REQ + 5)
    a.jne("q_near")
    a.ldb_mem(F7, t.REQ + 1)
    a.cmpb_imm(F7, OP_CELL)
    a.je("q_cell")
    a.cmpb_imm(F7, OP_LOAD)
    a.je("q_load")
    a.cmpb_imm(F7, OP_KEEP)
    a.je("q_keep")
    a.label("q_near")
    a.sjmp("q_refuse")
    a.label("q_try")
    a.lcall(m59try.TRAMP9)
    a.cmpb_imm(F5, 0)
    a.jne("q_near")
    a.sjmp("seal")
    a.label("q_load")
    a.ldb_mem(F6, t.REQ + 2)
    a.cmpb_mem(F6, COUNT_AT)
    a.jc("q_near")                       # no borrow: no such set
    a.ldb_mem(F7, t.REQ + 3)
    a.cmpb_imm(F7, 0)
    a.jne("q_near")
    a.call("load")
    a.orb_imm(F7, TEMP)
    a.ldb_mem(F6, TUNE)
    a.andb_imm(F6, FELL)
    a.orb(F7, F6)
    a.stb_mem(F7, TUNE)
    a.jump("seal")
    a.label("q_keep")
    a.ldb_mem(F7, t.REQ + 2)
    a.orb_mem(F7, t.REQ + 3)
    a.jne("q_near")
    a.ldb_mem(F7, TUNE)
    a.andb_imm(F7, 0xFC)
    a.orb_imm(F7, KEPT)
    a.stb_mem(F7, TUNE)
    a.call("seal")
    a.stb_mem(0x00, KEPT_AT)             # out of use while it is written
    a.ldbze_imm(F0, SIZE)
    a.label("q_store")                   # its first byte, the state, last
    a.ldb_idx(F7, TUNE - 1, F0)
    a.stb_idx(F7, KEPT_AT - 1, F0)
    a.djnz(F0, "q_store")
    a.ret()
    # ---- one step of one cell: F6 the new step plus 8, F2 the cell
    a.label("q_cell")
    a.ldb_mem(F2, t.REQ + 2)
    a.cmpb_imm(F2, CELLS)
    a.jc("q_near")
    a.ldbze(E0, F2)
    a.push(E0)
    a.call("nib")
    a.pop(E0)
    a.ldb_mem(F6, t.REQ + 3)
    a.add_imm(F6, 8)                     # (F7 its high byte, taken after:
    a.ldb(F7, E2)                        #  where the cell stands, plus 8)
    a.call("bounds")
    a.cmpb(F6, F4)
    a.jnc("q_refuse")                    # below
    a.cmpb(F5, F6)
    a.jnc("q_refuse")                    # above
    a.ldb(F0, F6)                        # one step from where it stands, at most
    a.incb(F0)
    a.subb_reg(F0, F7)
    a.cmpb_imm(F0, 3)
    a.jc("q_refuse")
    a.xorb_imm(F6, 0x08)                 # as the record has it
    a.ldb_imm(F7, 0xF0)
    a.jbc(E0, 0, "q_put")
    a.shlb(F6, 4)
    a.ldb_imm(F7, 0x0F)
    a.label("q_put")
    a.shr(E0, 1)
    a.ldb_idx(F0, TUNE + CELLS_AT, E0)
    a.andb(F0, F7)
    a.orb(F0, F6)
    a.stb_idx(F0, TUNE + CELLS_AT, E0)
    a.ldb_mem(F7, TUNE)
    a.andb_imm(F7, 0xFC)
    a.orb_imm(F7, TEMP)
    a.sjmp("q_state")
    a.label("q_refuse")
    a.ldb_mem(F7, TUNE)
    a.orb_imm(F7, REFUSED)
    a.label("q_state")
    a.stb_mem(F7, TUNE)
    a.jump("seal")
    return a, a.finish()


def emit_fuel(a):
    """The wrapper's own part (bank 7, `m59tel.build_wrap`), where from
    1,480 rpm it leaves for the lookup: the lookup called, then the
    cylinder's cell for part throttle on its answer (1C, 256ths of a
    byte), fading to the maps' own at full throttle (to version 10 a
    second cell there, over 3,000 rpm: none was ever used). `INDEX`
    is the cylinder's place in the firing order. Uses F0, F1 and the
    lookup's registers."""
    a.lcall(t.LOOKUP)
    a.ldbze(F0, t.X_REG)                 # the engine speed (F1 its high byte: nought)
    a.sub_imm(F0, FUEL_FROM)
    a.je("u_ret")
    a.jnc("u_ret")                       # a borrow: the idle's rows
    a.ldb_mem(E0, t.OURS)
    a.cmpb_imm(E0, t.OURS_KEY)
    a.jne("u_ret")
    a.ldb_mem(E0, TUNE + CELLS_AT + 5)
    for k in range(6, CELL_BYTES):
        a.orb_mem(E0, TUNE + CELLS_AT + k)
    a.jne("u_on")
    a.label("u_ret")
    a.ret()
    a.label("u_on")
    a.push(R1C)
    a.ldbze(E0, t.INDEX)                 # places 0, 1, 2, 3 are cylinders 1, 3, 4, 2
    a.cmpb_imm(E0, 0)
    a.je("u_cyl")
    a.incb(E0)
    a.cmpb_imm(E0, 4)
    a.jne("u_cyl")
    a.ldb_imm(E0, 1)
    a.label("u_cyl")
    a.ld(E2, E0)
    a.shl(E0, 1)
    a.add(E0, E2)
    a.add_imm(E0, 10)                    # its cell
    a.ld_imm(E8, 128)                    # full throttle: the maps' own
    a.call("nib")
    a.shl(E0, 4)
    a.ld(E4, E0)                         # part throttle
    a.call("weight")
    a.call("lerp")
    a.cmp_imm(F0, FUEL_WHOLE - FUEL_FROM)
    a.jc("u_whole")
    a.ld(E8, E4)                         # 1,480 to 2,000 rpm: fading in
    a.ld_imm(E4, 128)
    a.ld(EC, F0)
    a.ld_imm(EE, FUEL_WHOLE - FUEL_FROM)
    a.call("lerp")
    a.label("u_whole")
    a.shl(E4, 4)
    a.pop(R1C)
    a.add(R1C, E4)
    a.sub_imm(R1C, 2048)
    a.cmp_imm(R1C, FACTOR[0] << 8)
    a.jc("u_low")
    a.ld_imm(R1C, FACTOR[0] << 8)
    a.label("u_low")
    a.cmp_imm(R1C, FACTOR[1] << 8)
    a.jnc("u_high")
    a.ld_imm(R1C, FACTOR[1] << 8)
    a.label("u_high")
    a.ret()
    emit_nib(a)
    emit_lerp(a)
    emit_weight(a, LOAD_PART, LOAD_SPAN)


def _cyl_slots():
    """[(the record's byte, whether its high half)] of each cylinder's
    own cell, by the ECU's slot."""
    return [divmod(CYL_CELL[c], 2) for c in t.FIRING]


def emit_cyl(a):
    """Bank 9's part for each cylinder's own spark (`m59try.build_order`'s
    `cyl`; from the tuning's `step`, the window ours -- in one pass of
    `CYL_EVERY`, and at once in a pass that finds the load fallen under
    the one a step earlier was made at (`LIVE`), the spark's step held
    back, or a retard at the guard with a step earlier standing or the
    common one given): `CYL_TERM`'s four bytes by `cyl_step`, and the
    guard's verdict in F5.

    **The four retards are read here, once, before a byte is written**
    (the audit's A027.1; to the build of 28/12/2026 evening `step` read
    them behind this part, so that a step earlier stood in the ECU's four
    bytes for the pass that found the guard fallen -- on its first pass
    at full load too, the retard at 6 degCA from before): with the guard
    fallen, or any retard at `GUARD` on this reading, or the spark's hook
    having held its step back in this pass (`WITHHELD`), no step earlier
    is written; a step later is, as ever. Under the cells' reach -- the
    engine speed or the load -- four noughts are written.

    **F5 `CYL_FALLS`** where a retard stood at `GUARD` (or the hook held
    its step back), the guard had not fallen and a step earlier was
    wanted or still stood in the four bytes as this pass found them
    (version 8, the audit's A028.2) -- a cylinder's own here, or the
    common one as the spark's
    hook last gave it (`APPLIED`), in the cylinders' reach and under it
    alike (to version 6 `step` judged the common one itself there) --,
    else `CYL_STANDS`. A step the hook held back is taken out of
    `APPLIED` here: the step given reads nought.

    **`LIVE`** (version 8) is left at the load these bytes were made at
    less `CYL_SLACK` where a step earlier is among them, else at nought.

    **With both weights whole** -- from 4,000 rpm at a load of 138 and
    over, where a pass has the least time -- a byte is its cell and
    nothing is multiplied. **Cylinder `TOP_CYL`'s byte, where its cell is a step
    later, `TOP_STEPS` later still from `TOP_FROM` on** (version 10; to
    it only where the byte itself was):
    there the load at full throttle is 120 to 127, where a cell of two
    steps is given as one. Uses F0-F7; the way back (`TRAMP9`) restores
    F6 and F7."""
    b = TUNE + CELLS_AT
    slots = _cyl_slots()
    a.label("y_none")                    # (before the entry: a short jump's reach)
    for k in range(4):
        a.stb_mem(0x00, CYL_TERM + k)
    a.label("y_live")                    # `LIVE` from F7's bit 0: a step earlier was written
    a.clrb(F6)
    a.jbc(F7, 0, "y_mark")
    a.ldb(F6, t.Y_REG)
    a.subb_imm(F6, CYL_SLACK)
    a.label("y_mark")
    a.stb_mem(F6, LIVE)
    a.label("y_judge")
    a.ldb_imm(F5, CYL_STANDS)
    a.jbc(F7, 6, "y_done")               # no retard at the guard, or it fell before
    a.ldb_mem(F6, APPLIED)
    a.cmpb_imm(F6, WITHHELD)
    a.jne("y_given")
    a.stb_mem(0x00, APPLIED)             # the hook held its step back: the step given is
    a.sjmp("y_falls")                    # nought, and the guard falls
    a.label("y_given")
    a.jbs(F7, 1, "y_falls")              # a cylinder's own step earlier was wanted
    a.jbs(F6, 7, "y_done")               # or the common one given: later, or none, is not
    a.cmpb_imm(F6, 0)
    a.je("y_done")
    a.label("y_falls")
    a.ldb_imm(F5, CYL_FALLS)
    a.label("y_done")
    a.ret()
    a.label("y_guard")                   # ---- F7 from the one reading. Uses F6
    a.clrb(F7)                           # bit 7: no step earlier to be written; 6: for a retard
    a.ldb_mem(F6, TUNE)                  # read now; 1: one was wanted, or stood; 0: one written
    a.jbs(F6, 3, "y_held")               # the guard fell before
    a.ldb_mem(F6, APPLIED)               # the spark's hook held its step back in this pass, a
    a.cmpb_imm(F6, WITHHELD)             # retard at the guard as it read them: this pass's
    a.je("y_high")                       # reading for the four bytes too
    a.ldb_imm(F6, GUARD - 1)
    for k in range(4):
        a.cmpb_mem(F6, 0xCDF7 + 2 * k)
        a.jnc("y_high")                  # a borrow: 6 degCA or more
    a.ret()
    a.label("y_high")
    a.orb_imm(F7, 0x40)
    a.ldb_mem(F6, LIVE)                  # a step earlier still standing in the four bytes
    a.cmpb_imm(F6, 0)                    # counts as one wanted (the audit's A028.2: to
    a.je("y_held")                       # version 7 a retard at the guard in a pass that
    a.orb_imm(F7, 0x02)                  # wanted none any more cleared them, unsealed)
    a.label("y_held")
    a.orb_imm(F7, 0x80)
    a.ret()
    a.label("y_out")                     # under the cells' reach: four noughts, and the
    a.call("y_guard")                    # common step's guard judged all the same
    a.jump("y_none")

    def top(k):                          # ---- the top: `TOP_CYL`'s byte in F0, before it is
        if t.FIRING[k] != TOP_CYL:       # written, `TOP_STEPS` later still where its cell is later
            return
        at, (byte, high) = f"y_low{a.pc:X}", slots[k]
        a.cmpb_imm(t.X_REG, TOP_FROM)
        a.jnc(at)                        # a borrow: under it
        a.ldb_mem(F1, b + byte)          # its cell's sign: a step later, whatever it rounds to
        a.jbc(F1, 7 if high else 3, at)  # at this load (version 11)
        for _ in range(TOP_STEPS):
            a.incb(F0)
        a.label(at)
    a.label("cyl")
    a.ldbze(F4, t.X_REG)                 # the engine speed's weight, 0 to `FUEL_SPAN`
    a.sub_imm(F4, FUEL_LOW)
    a.jnc("y_out")                       # a borrow: under 3,000 rpm
    a.ldbze(F2, t.Y_REG)                 # the load's, 0 to `SPARK_SPAN`
    a.sub_imm(F2, SPARK_FROM)
    a.jnc("y_out")
    a.cmp_imm(F4, FUEL_SPAN)
    a.jnc("y_part")                      # a borrow: on the way to 4,000
    a.cmp_imm(F2, SPARK_SPAN)
    a.jc("y_whole")                      # both whole: a byte is its cell
    a.ld_imm(F4, FUEL_SPAN)
    a.sjmp("y_load")
    a.label("y_part")
    a.cmp_imm(F2, SPARK_SPAN)
    a.jnc("y_load")
    a.ld_imm(F2, SPARK_SPAN)
    a.label("y_load")
    a.mulu(F4, F2)                       # the two together, 0 to 700, as 0 to 128: F4 (F5 0)
    a.shl(F4, CYL_SCALE[0].bit_length() - 1)
    a.ld_imm(F2, CYL_SCALE[1])
    a.divu(F4, F2)                       # (the remainder, in F6, is under 175)
    a.call("y_guard")                    # behind the division, which uses F6 and F7
    for k, (at, high) in enumerate(slots):
        a.ldb_mem(F0, b + at)
        if high:
            a.shrb(F0, 4)
        a.call("y_one")
        top(k)
        a.stb_mem(F0, CYL_TERM + k)
    a.jump("y_live")
    a.label("y_whole")                   # ---- both weights whole: the byte is the cell, negated
    a.call("y_guard")
    for k, (at, high) in enumerate(slots):
        a.ldb_mem(F0, b + at)
        if high:
            a.shrb(F0, 4)
        else:
            a.andb_imm(F0, 0x0F)
        a.jbs(F0, 3, f"w_later{k}")
        a.cmpb_imm(F0, 0)
        a.je(f"w_put{k}")
        a.orb_imm(F7, 0x02)              # a step earlier: wanted,
        a.jbs(F7, 7, f"w_drop{k}")       # and not written with the guard fallen or falling
        a.xorb_imm(F0, 0xFF)             # earlier: a negative byte
        a.incb(F0)
        a.orb_imm(F7, 0x01)
        a.sjmp(f"w_put{k}")
        a.label(f"w_drop{k}")
        a.clrb(F0)
        a.sjmp(f"w_put{k}")
        a.label(f"w_later{k}")           # a step later: its size, 16 less the half
        a.xorb_imm(F0, 0x0F)
        a.incb(F0)
        a.label(f"w_put{k}")
        top(k)
        a.stb_mem(F0, CYL_TERM + k)
    a.jump("y_live")
    a.label("y_one")                     # F0's low half, a cell -> F0 the slot's byte. Uses
    a.andb_imm(F0, 0x0F)                 # F1-F3 and F6; F7's bit 1 set where a step earlier
    a.clrb(F1)                           # is wanted
    a.clrb(F6)
    a.jbc(F0, 3, "y_size")
    a.xorb_imm(F0, 0x0F)                 # a step later: its size, 16 less the half
    a.incb(F0)
    a.incb(F6)
    a.label("y_size")
    a.mulu(F0, F4)
    a.add_imm(F0, 64)
    a.shr(F0, 7)                         # to the nearest step
    a.cmpb_imm(F6, 0)
    a.jne("y_ret")                       # later: a positive byte, as it stands
    a.cmpb_imm(F0, 0)
    a.je("y_ret")
    a.orb_imm(F7, 0x02)
    a.jbs(F7, 7, "y_drop")               # the guard fallen, or falling on this reading
    a.neg(F0)                            # earlier: a negative one
    a.orb_imm(F7, 0x01)
    a.ret()
    a.label("y_drop")
    a.clrb(F0)
    a.label("y_ret")
    a.ret()


def cyl_switch():
    """(the three bytes at `CYL_SWITCH`, ours): the ECU's own term for a
    cylinder's spark added whatever bit 2 of `8B` is."""
    return CYL_SWITCH_OLD, CYL_SWITCH_NEW


def spark_call():
    """(the four bytes at `SPARK_HOOK`, the call of `spark` and a NOP)."""
    d = (ENTRY["spark"] - (m96dis.logical(SPARK_HOOK) + 3)) & 0xFFFF
    return SPARK_HOOK_OLD, bytes((0xEF, d & 0xFF, d >> 8, 0xFD))


# ------------------------------------------------------------ the desk

class Desk:
    """One `...-tel9` ECU at the desk (`m59tel.Ecu6`), its tuning asked
    and read. Everything inside `with m59tel.tel9():`."""

    def __init__(self, sets=((0,) * CELLS,), default=0, kam=None, flash=None):
        self.release = t.DESK_DATA6[2]
        if flash is None:
            flash = bytearray(t.place(second=True))
            d = data_bytes(sets, default)
            flash[DATA:DATA + len(d)] = d
        self.flash = bytes(flash)
        self.ecu = t.Ecu6(self.flash, {**t.desk_maps(), **t.DESK_CELLS, 0xCDFB: 0}, kam)
        self.n = 0

    def record(self):
        return bytes(self.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE])

    def read(self):
        return read(self.record(), self.release)

    def ask(self, op, *args, running=False, number=None, cells=None, frame=None):
        self.n = self.n % 255 + 1 if number is None else number
        f = request(op, self.n, *args) if frame is None else frame
        if running:
            self.ecu.run(burst=1, cells=cells, frame=f)
        else:
            self.ecu.burst(cells=cells, frame=f)
        return self.read()

    def spark(self, speed, load, start=0x8040, cells=None):
        """The spark's hook run once: (the steps it added, instructions)."""
        data = t._data6(self.flash, {**self.ecu._cells(cells or {}), t.LATCH + 1: 0x38,
                                     t.X_REG: speed, t.Y_REG: load}, self.ecu.kam)
        cpu = t._Banked(data, self.flash)
        cpu.ww(F0, start)
        before = bytes(cpu.m[0x20:0x100])
        n = cpu.run(m96dis.logical(SPARK_HOOK), {m96dis.logical(SPARK_HOOK) + 4}, 2000)
        after = bytes(cpu.m[0x20:0x100])
        self.touched = {0x20 + i for i, (x, y) in enumerate(zip(before, after)) if x != y}
        self.ecu._keep(cpu)
        return (cpu.rw(F0) - (start - 0x1E) + 0x8000 & 0xFFFF) - 0x8000, n


    def cyl(self, speed, load, cells=None, burst=1, tick=0):
        """A pass of the running engine at an engine speed and a load:
        (the four bytes the code left in `CYL_TERM`, by slot -- None for
        one it did not write --, how many times it wrote there). `tick`:
        `step`'s count of the passes as this one finds it; the bytes are
        written where its low bits are nought (`CYL_EVERY`)."""
        self.ecu.kam[TICK - t.KAM[0]] = tick
        self.ecu.run(burst=burst, cells={t.X_REG: speed, t.Y_REG: load, **(cells or {})})
        w = [x for x in self.ecu.last9 if CYL_TERM <= x[0] < CYL_TERM + 4]
        last = dict(w)
        return tuple(last.get(CYL_TERM + k) for k in range(4)), len(w)


def fuel_run(flash, maps_cells, rec, place, speed, load):
    """The wrapper run on the ECU's own lookup, which `flash` must hold
    (the original image with this design on it): (1C, instructions)."""
    data = t._data6(flash, {**maps_cells, t.LATCH + 1: 0x37, t.X_REG: speed, t.Y_REG: load,
                            t.OURS: t.OURS_KEY})
    data[TUNE:TUNE + SIZE] = rec
    cpu = t._Banked(data, flash)
    cpu.ww(t.INDEX, place)
    cpu.ww(R1A, t.CYL_PTRS + 2 * place)
    n = cpu.run(m96dis.logical(t.CYL_CALL), {m96dis.logical(t.CYL_CALL) + 3}, 3000)
    return cpu.rw(R1C), n


def checks(img=None):
    """[(what, passed)] -- the code on the interpreter against the rules
    above; with the original image its places, and the fuel on the ECU's
    own lookup."""
    import random
    out, rnd = [], random.Random(9)
    with t.tel9():
        sa = t.build_sel()[0]
        a, code = build(sa.labels)
        flash = t.place(second=True)
        out.append((f"bank 8's part: {len(code)} bytes at {CODE:05X}, {END - CODE - len(code)} "
                    f"left, read back through m96dis.py as the {len(a.lines)} instructions "
                    f"written; the four ways in stand at its head",
                    t._readback(flash, a, CODE, len(code)) and CODE + len(code) <= END
                    and all(a.lines[i][2] == k for i, k in enumerate(ENTRY))))
        wa, wc = t.build_wrap()
        w = bytearray(b"\xff" * 0x40000)
        w[t.WRAP:t.WRAP + len(wc)] = wc
        out.append((f"the wrapper with the fuel's part: {len(wc)} bytes at {t.WRAP:05X}, "
                    f"{0x20000 - t.WRAP - len(wc)} of bank 7 left",
                    t._readback(bytes(w), wa, t.WRAP, len(wc)) and t.WRAP + len(wc) <= 0x20000))
        # ---- the boot
        d = Desk()
        d.ecu.burst()
        first = d.record()
        out.append(("an empty kept window at the boot: the default set, nought, whole",
                    first == record(release=d.release)))
        one = [0] * CELLS
        one[cell_of("full", 4000)] = -1
        d2 = Desk(sets=((0,) * CELLS, one), default=1)
        d2.ecu.burst()
        out.append(("an image whose default is set 1: its cells at the boot, set 1 named",
                    d2.record() == record(one, release=d2.release, base=1)))
        # ---- the requests
        d = Desk(sets=((0,) * CELLS, one))
        d.ecu.burst()
        c = cell_of("full", 4000)
        r = d.ask(OP_CELL, c, -1)
        out.append(("'the row at 4,000 one step down' is one request: that cell -1, TEMP, whole",
                    r == {"kind": "TEMP", "refused": False, "fell": False, "set": 0,
                          "number": 1, "cells": one, "whole": True, "release": d.release}))
        same = d.record()
        d.ask(OP_CELL, c, -2, number=1)
        out.append(("a number taken already changes nothing", d.record() == same))
        bad = bytearray(request(OP_CELL, 9, c, -2))
        bad[7] ^= 1
        d.ask(0, frame=bytes(bad), number=1)
        short = request(OP_CELL, 9, c, -2)[:7]
        d.ask(0, frame=short, number=1)
        out.append(("a frame whose CRC is wrong, or of seven bytes: nothing", d.record() == same))
        good = True
        for args, op in (((c, -3), OP_CELL), ((CELLS, 0), OP_CELL), ((c, 9), OP_CELL),
                         ((cell_of("fuel", 2, "high"), -1), OP_CELL), ((2, 0), OP_LOAD),
                         ((1, 1), OP_LOAD), ((1, 0), OP_KEEP), ((c, -2, 1), OP_CELL),
                         ((0, 0), 0x61)):
            r = d.ask(op, *args)
            good &= r["refused"] and r["cells"] == one and r["whole"] and r["kind"] == "TEMP"
        out.append(("refused, the cells as they stood: two steps at once, no such cell, a step "
                    "out of range, less fuel at full throttle, no such set, a byte too many, "
                    "another operation", good))
        walk, cells = Desk(), [0] * CELLS
        walk.ecu.burst()
        good = True
        for i in range(CELLS):
            for to in (1, -1):
                lim = limits(i)[to > 0]
                while cells[i] != lim:
                    cells[i] += to if (lim - cells[i]) * to > 0 else 0
                    r = walk.ask(OP_CELL, i, cells[i])
                    good &= not r["refused"] and r["cells"] == cells and r["whole"]
                r = walk.ask(OP_CELL, i, lim + to)
                good &= r["refused"] and r["cells"] == cells
        out.append(("every cell walked step by step to both its limits and refused past them, "
                    "the other 21 untouched", good))
        # ---- when it is taken
        d.ecu.crank = True
        d.ecu.burst()
        d.ecu.run(burst=1)
        idle = {t.SPEED: 0, t.X_REG: 20}
        r1 = d.ask(OP_CELL, c, -2, running=True, cells=idle)
        r2 = d.ask(OP_CELL, c, -3, running=True, cells={**idle, t.SPEED: 1})
        r3 = d.ask(OP_CELL, c, -3, running=True, cells={**idle, t.X_REG: 31})
        out.append(("with the engine running: taken standing at the idle, refused with the car "
                    "moving or the engine over 1,200 rpm",
                    not r1["refused"] and r1["cells"][c] == -2 and r2["refused"]
                    and r3["refused"] and r3["cells"][c] == -2))
        # ---- kept, and what a key does
        r = d.ask(OP_LOAD, 1, running=True, cells=idle)
        d.ask(OP_CELL, c + 1, -1, running=True, cells=idle)
        k = d.ask(OP_KEEP, running=True, cells=idle)
        kept = list(one)
        kept[c + 1] = -1
        d.ask(OP_CELL, c, -2, running=True, cells=idle)
        again = Desk(sets=((0,) * CELLS, one), kam=d.ecu.kam)
        again.ecu.burst()
        out.append(("a LOAD brings a numbered set; a KEEP outlives the key, a step after it "
                    "does not: the next boot has the kept one, KEPT, set 1 named",
                    r["set"] == 1 and r["cells"] == one and k["kind"] == "KEPT"
                    and again.record() == record(kept, KEPT, again.release, base=1)))
        good = True
        for at in range(SIZE):
            for flip in (0x01, 0x80):
                kam = bytearray(d.ecu.kam)
                kam[KEPT_AT - t.KAM[0] + at] ^= flip
                x = Desk(kam=kam)
                x.ecu.burst()
                r = x.read()
                good &= r["whole"] and r["kind"] == "FAULT" and not any(r["cells"])
        out.append(("a kept copy with any one bit of its bytes' ends turned: FAULT, nought", good))
        kam = bytearray(d.ecu.kam)
        kam[0xC760 - t.KAM[0]] = 1
        x = Desk(kam=kam)
        x.ecu.burst()
        held = bytes(x.ecu.kam) == bytes(kam)
        out.append(("something foreign in the kept window: not a byte of it written, and the "
                    "spark's hook adds nothing whatever stands there",
                    held and x.spark(100, 130)[0] == 0 and bytes(x.ecu.kam) == bytes(kam)))
        good = True
        for bursts in (range(1, 17), [5] * 16):          # the bus running, then off it
            x = Desk(kam=d.ecu.kam)
            x.ecu.burst()
            x.ecu.crank = True
            for k in bursts[:3]:
                x.ecu.run(burst=k)
            x.ecu.kam[TUNE - t.KAM[0] + 3] ^= 0x10
            n = 0
            while not x.read()["whole"] and n < 40:
                x.ecu.run(burst=bursts[n % 16])
                n += 1
            good &= 0 < n <= 16 and x.read()["kind"] == "FAULT" and not any(x.read()["cells"])
        out.append(("a cell changed by nobody: found within 16 passes, 160 ms, the ECU sending or "
                    "off the bus; FAULT, nought", good))
        good = True
        for i in range(CELLS):
            for v in range(-8, 8):
                cells = [0] * CELLS
                cells[i] = v
                kam = bytearray(d.ecu.kam)
                kam[KEPT_AT - t.KAM[0]:KEPT_AT - t.KAM[0] + SIZE] = record(cells, KEPT, d.release)
                x = Desk(kam=kam)
                x.ecu.burst()
                r = x.read()
                fits = limits(i)[0] <= v <= limits(i)[1]
                good &= r["whole"] and (r["kind"], r["cells"]) == (
                    ("KEPT", cells) if fits else ("FAULT", [0] * CELLS))
        out.append(("a kept copy with its CRC right and any one cell at any of its sixteen values: "
                    "taken within that cell's limits, FAULT and nought past them", good))
        # ---- the spark against the rule
        good, most, regs = True, 0, set()
        for k in range(40):
            cells = [rnd.randint(*limits(i)) for i in range(CELLS)]
            x = Desk()
            x.ecu.burst()
            x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(
                cells, TEMP, x.release, fell=k % 4 == 3)
            pts = ([(s, load) for s in range(0, 170) for load in (30, 110, 124, 140)] if k < 4 else
                   [(rnd.randint(0, 170), rnd.randint(0, 200)) for _ in range(60)])
            for s, load in pts:
                got, n = x.spark(s, load)
                good &= got == spark_step(cells, s, load, k % 4 == 3)
                good &= x.ecu.kam[APPLIED - t.KAM[0]] == got & 0xFF
                most, regs = max(most, n), regs | x.touched
        free = set(range(0xE0, 0xF0)) | set(range(0x1A, 0x20)) | {0xF0, 0xF1, 0xFA, 0xFB}
        out.append((f"the spark's hook gives `spark_step` at every speed to 6,800 rpm and any "
                    f"load, 40 records; {most} instructions at most; it changes the lookup's "
                    f"registers, FA, FB and the sum alone", good and regs <= free))
        idle_free = all(spark_step([SPARK_LEAST] * 6 + [SPARK_LEAST] * 4 + [0] * 12, s, load) == 0
                        for s in range(0, PART_AXIS[0] + 1) for load in range(30))
        out.append(("nothing of the spark's reaches the idle: nought to 1,480 rpm at any "
                    "light load, whatever the cells", idle_free))
        # ---- the guard
        cells = [0] * CELLS
        cells[cell_of("full", 5000)] = 2
        cells[cell_of("full", 4000)] = -2
        x = Desk()
        x.ecu.burst()
        x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, x.release)
        x.ecu.crank = True
        added = x.spark(125, 140)[0]
        x.ecu.run(burst=1, cells={0xCDFD: GUARD - 1})
        no = x.read()["fell"]
        x.spark(125, 140)
        x.ecu.run(burst=2, cells={0xCDFD: GUARD})
        fell = x.read()
        after = x.spark(125, 140)[0], x.spark(100, 140)[0]
        z = Desk()                       # off the bus: the burst counter stands
        z.ecu.burst()
        z.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, z.release)
        z.ecu.crank = True
        z.ecu.run(burst=7)
        z.spark(125, 140)
        z.ecu.run(burst=7, cells={0xCDFD: GUARD})
        off = z.read()["fell"] and z.spark(125, 140)[0] == 0
        y = Desk()
        y.ecu.burst()
        y.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, y.release)
        y.spark(100, 140)
        y.ecu.run(burst=2, cells={0xCDFD: 20})
        out.append(("the guard: a cylinder's knock retard at 6 degCA with spark added -- the "
                    "added steps gone, the taken ones stand, said in the record; at 5.25 not, "
                    "nor where the tuning takes spark away; off the bus as on it",
                    off and added == 2 and not no and fell["fell"] and fell["whole"]
                    and after == (0, -2) and not y.read()["fell"]))
        # the guard read before the common step is added (version 7; was C74): the retard
        # at the guard from before the load, the hook's first computation
        early, n = [], 0
        for source in range(4):
            for own in (0, 2, -2):               # a cylinder's cell at nought, earlier, later
                for speed, load in ((125, 140), (70, 140)):      # in the cylinders' reach, under it
                    cells = [0] * CELLS
                    cells[cell_of("full", 5000)] = 2
                    cells[cell_of("full", 3000)] = 2
                    cells[cell_of("cyl", 1 + source)] = own
                    x = Desk()
                    x.ecu.burst()
                    x.ecu.crank = True
                    x.ecu.run(burst=1)
                    x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, x.release)
                    at = lambda v: {0xCDF7 + 2 * j: v if j == source else 0 for j in range(4)}
                    want = spark_step(cells, speed, load)
                    near = x.spark(speed, load, cells=at(GUARD - 1))[0]
                    x.ecu.run(burst=2, cells={t.X_REG: speed, t.Y_REG: load, **at(GUARD - 1)})
                    still = x.read()["fell"]
                    first = x.spark(speed, load, cells=at(GUARD))[0]
                    said = x.ecu.kam[APPLIED - t.KAM[0]]
                    x.ecu.run(burst=3, cells={t.X_REG: speed, t.Y_REG: load, **at(GUARD)})
                    r = x.read()
                    after = x.spark(speed, load, cells=at(0))[0], x.ecu.kam[APPLIED - t.KAM[0]]
                    n += 1
                    if (want < 1 or near != want or still or first != 0 or said != WITHHELD
                            or not (r["fell"] and r["whole"]) or after != (0, 0)):
                        early.append((source, own, speed, want, near, still, first, said, r, after))
        cells = [0] * CELLS
        cells[cell_of("full", 5000)] = -2
        x = Desk()
        x.ecu.burst()
        x.ecu.crank = True
        x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, x.release)
        later = x.spark(125, 140, cells={0xCDF9: 20})[0], x.ecu.kam[APPLIED - t.KAM[0]]
        x.ecu.run(burst=2, cells={0xCDF9: 20})
        out.append((f"the guard read before the common step is added: a retard at 6 degCA from "
                    f"before the load, each cylinder's, a cylinder's own cell at nought, earlier "
                    f"or later, in the cylinders' reach and under it, {n} cases -- the hook's "
                    f"first computation adds nothing and says so, the pass seals the guard and "
                    f"the step given reads nought, none added after it; at 5.25 the step whole "
                    f"and no guard; a step later added whatever the retards, and no guard",
                    not early and later == (-2, 0xFE) and not x.read()["fell"]))
        # ---- each cylinder's own spark
        good, n = True, 0
        for k in range(24):
            cells = [rnd.randint(*limits(i)) for i in range(CELLS)]
            x = Desk()
            x.ecu.burst()
            x.ecu.crank = True
            x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(
                cells, TEMP, x.release, fell=k % 4 == 3)
            pts = ([(s, load) for s in range(60, 130, 3) for load in (100, 110, 111, 124, 138, 160)]
                   if k < 3 else [(rnd.randint(0, 170), rnd.randint(0, 200)) for _ in range(40)])
            for s, load in pts:
                got, wrote = x.cyl(s, load, {0xCDF7 + 2 * j: 0 for j in range(4)}, burst=n % 15 + 1)
                good &= bytes(got) == cyl_bytes(cells, s, load, k % 4 == 3) and wrote == 4
                n += 1
        def only(c, v):
            return [v if i == CYL_CELL[c] else 0 for i in range(CELLS)]

        whole = all(cyl_step(only(c, v), c, s, load) == v - (
                        TOP_STEPS if c == TOP_CYL and v < 0 and s >= TOP_FROM else 0)
                    for c in (1, 2, 3, 4) for v in range(-8, 8)
                    for s in (100, 140, 163) for load in (138, 200))
        gone = not any(cyl_step(only(c, v), c, s, load)
                       for c in (1, 2, 3, 4) for v in (-8, 7)
                       for s, load in [(s, 255) for s in range(76)]
                       + [(170 if v > 0 or c != TOP_CYL else TOP_FROM - 1, a) for a in range(111)])
        gone &= cyl_step(only(TOP_CYL, -1), TOP_CYL, TOP_FROM, SPARK_FROM) == -TOP_STEPS and not any(
            cyl_step(only(TOP_CYL, v), TOP_CYL, s, a) for v, s, a in ((-1, TOP_FROM, SPARK_FROM - 1),
                                                                     (0, 170, 255), (-1, TOP_FROM - 1, SPARK_FROM)))
        out.append((f"each cylinder's own spark: the ECU's four bytes as the pass of four writes "
                    f"them are `cyl_bytes`, {n} points of 24 records, a step earlier dropped where the "
                    f"guard fell; the cell whole from 4,000 rpm at a load of 138 and over, "
                    f"nought to 3,000 rpm and to a load of 110; cylinder {TOP_CYL}'s where its cell is a "
                    f"step later {TOP_STEPS} later still from {TOP_FROM * RPM:,} rpm, from a load of {SPARK_FROM} on", good and whole and gone))
        cells = [0] * CELLS
        x = Desk()
        x.ecu.burst()
        x.ecu.crank = True
        x.ecu.run(burst=1)
        nought = x.cyl(125, 160, burst=2) == ((0, 0, 0, 0), 4)
        cells[cell_of("cyl", 4)], cells[cell_of("cyl", 2)] = 3, -2
        x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, x.release)
        quiet = {0xCDF7 + 2 * j: 0 for j in range(4)}
        on = x.cyl(125, 160, quiet, burst=3)[0]
        low = x.cyl(125, 100, quiet, burst=4, tick=1)        # the load gone: at once (version 8)
        part = x.cyl(125, 100, {**quiet, 0xCDF9: GUARD}, burst=5)[0], x.read()["fell"]
        near = x.cyl(125, 160, {**quiet, 0xCDF9: GUARD - 1}, burst=6)[0], x.read()["fell"]
        trip = x.cyl(125, 160, {**quiet, 0xCDF9: GUARD}, burst=7)[0]
        fell = x.read()
        after = x.cyl(125, 160, quiet, burst=8)[0]
        out.append(("with the four at nought the four bytes are nought; cylinder 4 three steps "
                    "earlier and 2 two later are -3 in slot 2 and +2 in slot 3 at full throttle; "
                    "the guard falls for a cylinder's step as for the common one -- at 6 degCA "
                    "of any cylinder's retard, not at 5.25, not where no step is given or stands "
                    "-- and the step earlier is gone from the very pass that finds it, the later "
                    "one stands",
                    nought and on == (0, 0, 0xFD, 2) and low == ((0, 0, 0, 0), 4)
                    and part == ((0, 0, 0, 0), False)
                    and near == ((0, 0, 0xFD, 2), False) and trip == (0, 0, 0, 2)
                    and fell["fell"] and fell["whole"] and after == (0, 0, 0, 2)))
        # version 7: the four bytes written in one pass of `CYL_EVERY`, and at once in any
        # pass that reads a retard at the guard
        rest, trips = [], []
        for tick in range(1, 2 * CYL_EVERY):
            x = Desk()
            x.ecu.burst()
            x.ecu.crank = True
            x.ecu.run(burst=1)
            x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, x.release)
            first = x.cyl(125, 160, quiet, burst=2)
            rest.append((first, x.cyl(125, 160, quiet, burst=3, tick=tick), x.read()["fell"]))
            trips.append((x.cyl(125, 160, {**quiet, 0xCDF9: GUARD}, burst=4, tick=tick), x.read()["fell"]))
        wrote = ((0, 0, 0xFD, 2), 4)
        out.append((f"the four bytes are written in one pass of {CYL_EVERY} -- in the others, with no "
                    f"retard at the guard, not a byte of them -- and at once, in any pass, with a "
                    f"retard at 6 degCA: the step earlier gone in that pass and the guard fallen",
                    all(r == (wrote, wrote if not k % CYL_EVERY else ((None,) * 4, 0), False)
                        for k, r in enumerate(rest, 1))
                    and all(r == (((0, 0, 0, 2), 4), True) for r in trips)))
        # version 8, the audit's A028: what one pass of four left open
        def made(cells, fell=False, s=125, load=160):
            x = Desk()
            x.ecu.burst()
            x.ecu.crank = True
            x.ecu.run(burst=1)
            x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, x.release, fell=fell)
            return x, x.cyl(s, load, quiet, burst=2)[0]

        idle4 = ((None,) * 4, 0)
        four = [0] * CELLS
        for c, v in ((1, 3), (2, -2), (3, -1), (4, 2)):
            four[cell_of("cyl", c)] = v
        later = [0] * CELLS
        later[cell_of("cyl", 2)], later[cell_of("cyl", 3)] = -2, -1
        stale, n = [], 0
        for tick in range(1, CYL_EVERY):                 # A028.1: the load falls between two
            for to in (160 - CYL_SLACK, 159 - CYL_SLACK, 150, 138, 137, 124, 112, 110, 109, 60):
                x, first = made(four)
                got = x.cyl(125, to, quiet, burst=3, tick=tick)
                want = (idle4 if to >= 160 - CYL_SLACK
                        else (tuple(cyl_bytes(four, 125, to)), 4))
                n += 1
                if first != tuple(cyl_bytes(four, 125, 160)) or got != want:
                    stale.append((tick, to, first, got, want))
                again = x.cyl(125, to, quiet, burst=4, tick=tick)     # and once only
                if again != idle4:
                    stale.append((tick, to, "again", again))
            x, first = made(later)                       # no step earlier in them: not at once
            got = x.cyl(125, 60, quiet, burst=3, tick=tick)
            n += 1
            if got != idle4:
                stale.append((tick, "later", first, got))
        out.append((f"the load fallen between two passes of four (the audit's A028.1), {n} cases: "
                    f"with a step earlier standing in the ECU's four bytes they are made anew in "
                    f"the pass that finds the load more than {CYL_SLACK} under the one they were "
                    f"made at -- four noughts under the cells' reach --, once, and not within "
                    f"{CYL_SLACK}; with later steps alone the pass of four is waited for",
                    not stale))
        loose, n = [], 0
        for tick in range(CYL_EVERY):                    # A028.2: a retard at the guard in a pass
            for source in range(4):                      # that wants no step earlier any more
                for s, load in ((125, 100), (70, 160), (125, 111)):
                    x, first = made(four)
                    high = {0xCDF7 + 2 * j: GUARD if j == source else 0 for j in range(4)}
                    got = x.cyl(s, load, high, burst=3, tick=tick)
                    r = x.read()
                    back = x.cyl(125, 160, quiet, burst=4)[0]
                    n += 1
                    if (got != (tuple(cyl_bytes(four, s, load, True)), 4) or not (r["fell"] and r["whole"])
                            or back != tuple(cyl_bytes(four, 125, 160, True))):
                        loose.append((tick, source, s, load, got, r, back))
        x, first = made(later)                           # nothing earlier stood: no guard
        x.cyl(125, 100, {**quiet, 0xCDFB: GUARD}, burst=3)
        out.append((f"a retard at 6 degCA in a pass that wants no step earlier any more -- under "
                    f"the cells' reach by the load or the engine speed, or at the fade's foot -- "
                    f"while one still stands in the four bytes (the audit's A028.2), {n} cases by "
                    f"the pass and the cylinder: the guard falls and is sealed, and no step "
                    f"earlier comes back at full load; with later steps alone it does not fall",
                    not loose and not x.read()["fell"]))
        idle, n = [], 0
        for name, cells, fell in (("no step in the set", [0] * CELLS, False),
                                  ("the guard fallen", four, True), ("later steps alone", later, False)):
            x, first = made(cells, fell)
            for k in range(1, 3 * CYL_EVERY):
                got = x.cyl(125, 160, {**quiet, 0xCDF9: GUARD}, burst=2 + k, tick=k)
                n += 1
                if (got[1] != 0) != (not k % CYL_EVERY) or x.read()["fell"] != fell:
                    idle.append((name, k, got))
        out.append((f"a retard held at 6 degCA with nothing to take away -- no step in the set, the "
                    f"guard fallen before, later steps alone -- is no call at once: {n} passes, "
                    f"bank 9's part run in one of {CYL_EVERY} as with no retard (the audit's "
                    f"A028.3)", not idle))
        # the audit's A027.1: the retard at the guard from before the load, and the common
        # step's guard judged on the same one reading while a cylinder's cell is off nought
        late, n = [], 0
        for c in (1, 2, 3, 4):
            for source in range(4):
                for common in (0, 1):
                    cells = [0] * CELLS
                    cells[cell_of("cyl", c)] = 2 if not common else -2
                    cells[cell_of("full", 5000)] = common
                    x = Desk()
                    x.ecu.burst()
                    x.ecu.crank = True
                    x.ecu.run(burst=1)
                    x.ecu.kam[TUNE - t.KAM[0]:TUNE - t.KAM[0] + SIZE] = record(cells, TEMP, x.release)
                    high = {0xCDF7 + 2 * j: GUARD if j == source else 0 for j in range(4)}
                    want = cyl_bytes(cells, 125, 150, True)
                    got = [(x.cyl(125, 95, high, burst=2)[0], x.read()["fell"])]
                    if common:
                        x.ecu.kam[APPLIED - t.KAM[0]] = 1    # as the spark's hook leaves it
                    got += [(x.cyl(125, 150, high, burst=k)[0], x.read()["fell"]) for k in (3, 4)]
                    n += 1
                    if got != [((0, 0, 0, 0), False), (tuple(want), True), (tuple(want), True)]:
                        late.append((c, source, common, got))
        out.append((f"the retard at 6 degCA from before the load, by each cylinder's cell and each "
                    f"cylinder's retard, {n} cases: no step earlier in the ECU's four bytes on the "
                    f"pass that finds the guard fallen nor on the next, a step later whole; and with "
                    f"a cylinder's step later and the common one earlier the guard falls on that "
                    f"pass too (the audit's A027.1)", not late))
        kam = bytearray(x.ecu.kam)
        kam[0xC760 - t.KAM[0]] = 1
        y = Desk(kam=kam)
        y.ecu.burst()
        y.ecu.crank = True
        out.append(("something foreign in the kept window: the four bytes not written",
                    y.cyl(125, 160, quiet) == ((None,) * 4, 0)))
        if img is not None:
            out += _checks_image(img, rnd)
    return out


def _names(img, cell, n):
    """The file offsets at which the address of one of `n` cells from
    `cell` stands in the image, low byte first -- as an operand, or by
    chance."""
    out = []
    for k in range(n):
        at = -1
        while True:
            at = img.find(bytes(((cell + k) & 0xFF, (cell + k) >> 8)), at + 1)
            if at < 0:
                break
            out.append(at)
    return sorted(out)


def _checks_image(img, rnd):
    out = []
    img = bytes(img)
    out.append((f"the original: SUB F0,#001E at {SPARK_HOOK:05X}, the main map's sum with the "
                f"plate open, nothing jumps into it",
                img[SPARK_HOOK:SPARK_HOOK + 4] == SPARK_HOOK_OLD
                and not [i for i in m96dis.disasm(img, 0x20000, 0x24000)
                         if i.target is not None and m96dis.logical(SPARK_HOOK) < i.target
                         < m96dis.logical(SPARK_HOOK) + 4]))
    out.append((f"the original: JBC 8B,2 at {CYL_SWITCH:05X}, the switch of the ECU's own term "
                f"for a cylinder's spark, nothing jumps into it; its four bytes, "
                f"{CYL_TERM:04X}-{CYL_TERM + 3:04X}, are named once in the whole image, by "
                f"the sum's own load at 0F0DB",
                img[CYL_SWITCH:CYL_SWITCH + 3] == CYL_SWITCH_OLD
                and not [i for i in m96dis.disasm(img, 0xC000, 0x10000)
                         if i.target is not None and m96dis.logical(CYL_SWITCH) < i.target
                         < m96dis.logical(CYL_SWITCH) + 3]
                and _names(img, CYL_TERM, 4) == [0x0F0DB + 2]))
    out.append((f"{DATA:05X}-{DATA_END - 1:05X} of the common area is erased flash",
                all(b == 0xFF for b in img[DATA:DATA_END])))
    base = bytearray(img)
    base[t.WRAP:0x20000] = b"\xff" * (0x20000 - t.WRAP)
    wc = t.build_wrap()[1]
    base[t.WRAP:t.WRAP + len(wc)] = wc
    old, new = t.wrap_call()
    base[t.CYL_CALL:t.CYL_CALL + 3] = new
    import m59img
    head = bytes(img[m59img.FUEL_MAP:m59img.FUEL_MAP_DATA])
    maps = {}
    for i, (c, at) in enumerate(m59img.CYL_FUEL_MAPS.items()):
        for k, b in enumerate(head + bytes(128 + (k * 7 + 3 * i) % 5 for k in range(48))):
            maps[at + k] = b
    for i, c in enumerate(m59img.CYL_ORDER):
        at = m59img.CYL_FUEL_MAPS[c]
        maps[t.CYL_PTRS + 2 * i], maps[t.CYL_PTRS + 2 * i + 1] = at & 0xFF, at >> 8
    for a_, b in maps.items():
        base[a_] = b
    base = bytes(base)
    plain = record(release=t.DESK_DATA6[2])
    good, most, idle = True, 0, True
    for k in range(24):
        cells = [rnd.randint(*limits(i)) for i in range(CELLS)]
        rec = record(cells, TEMP, t.DESK_DATA6[2])
        for _ in range(60):
            p, s, load = rnd.randrange(4), rnd.randint(18, 165), rnd.randint(20, 150)
            word, _ = fuel_run(base, maps, plain, p, s, load)
            got, n = fuel_run(base, maps, rec, p, s, load)
            good &= got == fuel_word(word, cells, t.FIRING[p], s, load)
            idle &= s > FUEL_FROM or got == word
            most = max(most, n)
    out.append((f"the wrapper on the ECU's own lookup gives `fuel_word`: 24 records, 1,440 "
                f"points, each cylinder by its own cells; to 1,480 rpm the lookup's answer "
                f"itself; {most} instructions at most a cylinder", good and idle))
    return out


def image_checks(orig, name):
    """[(what, passed)] on the image a recipe builds, as the write would
    send it -- its own maps, sets, release and compatibility, no desk's
    data: the first start, the correction at nought, each numbered set
    loaded, a set kept over the key; and [(set, rpm, load, the four
    bytes of the maps, the four with the set)] on the grid
    set 1 is read on (`tools/probedrive.py`). For a recipe of the last
    version of the code in tel9_code.json alone: an older image's own
    checks are this file's as they were when it was built."""
    import m59img
    import m59try
    img = m59img.shaped(orig, name)[0]
    rec = m59img.RECIPES[name]
    sets, default = rec["tune"]["sets"], rec["tune"]["default"]
    out, rows = [], []
    with t.tel9(), t.target():
        built = m59bus.image_code()
        out.append(("every byte of the ...-tel9 code is the source's as it stands",
                    all(img[a] == b for a, (_, b) in built.items())))

        def new(kam=None):
            d = Desk(flash=img, kam=kam)
            d.ecu.extra = {**t.DESK_CELLS, 0xCDFB: 0}
            d.release = rec["fuelsave"]
            d.ecu.boot()
            d.ecu.burst()
            return d

        d = new()
        st = d.ecu.status()
        idle = [rec["cylfuel"][c][0][0] for c in t.FIRING]
        r = d.read()
        out.append((f"a start on an empty RAM: 0x6B2 says release {st[1]} and the maps' own "
                    f"idle bytes, the correction is set {r['set']}, its record whole",
                    st[1] == rec["fuelsave"] and list(st[2:6]) == idle
                    and r["whole"] and r["set"] == default and r["cells"] == list(sets[default])))
        own, got = rec["tune"].get("stands", 0), d.ecu.can[m59try.NOW]
        out.append((f"and the idle's setting is {m59try.words(own)}, none kept",
                    got == own and d.ecu.can[m59try.NOW2] == got ^ 0xFF
                    and not any(d.ecu.kam[m59try.KEPT - t.KAM[0]:m59try.CELLS[1] - t.KAM[0]])))
        if not any(sets[default]):
            out.append(("at nought the spark's hook adds nothing, at every speed to 6,800 rpm "
                        "and any load",
                        not any(d.spark(s, load)[0] for s in range(171)
                                for load in (20, 70, 86, 110, 140))))
        d.ecu.run(burst=1)
        seen = {}
        for k in range(1, 4 * m59bus.LAST_PAGE + 1):     # a page in every fourth burst
            d.ecu.run(burst=k & 15)
            if k & 1:
                f = m59bus.decode(m59bus.REST, m59bus._bytes(d.ecu, m59bus.REST))
                seen[f["page"]] = f
        out.append(("the engine running, 0x6B6 goes through all its pages",
                    set(seen) == set(range(m59bus.LAST_PAGE + 1))))
        words = {}

        def word(rec_, p, rpm, load):
            k = (rec_, p, rpm, load)
            if k not in words:
                words[k] = fuel_run(img, {}, rec_, p, rpm // RPM, load)[0]
            return words[k]

        plain = record(release=rec["fuelsave"])
        for i, cells in enumerate(sets):
            d = new()
            d.ask(OP_LOAD, i)
            r = d.read()
            out.append((f"set {i} asked for: taken, its {sum(map(bool, cells))} cells in the "
                        f"record", r["whole"] and not r["refused"] and r["set"] == i
                        and r["cells"] == list(cells)))
            good, now = True, d.record()
            for rpm in (800, 1000, 1240, 1480, 2000, 2520, 3000, 3520, 4000, 5000, 6240):
                for load in (20, 36, 43, 50, 60, 70, 90, 110, 130):
                    was = [word(plain, p, rpm, load) for p in range(4)]
                    got = [word(now, p, rpm, load) for p in range(4)]
                    good &= got == [fuel_word(w, cells, t.FIRING[p], rpm // RPM, load, rec["fuelsave"])
                                    for p, w in enumerate(was)]
                    if i:
                        rows.append((i, rpm, load, *(
                            [w[t.FIRING.index(c)] / 256 for c in (1, 2, 3, 4)]
                            for w in (was, got))))
            out.append((f"set {i}'s fuel through the image's wrapper and the ECU's own lookup "
                        f"is the rule's on its maps, 99 points a cylinder", good))
            if i:
                good = all(d.spark(s, load)[0] == spark_step(cells, s, load)
                           for s in range(20, 171, 3) for load in (30, 86, 130))
                d.ask(OP_KEEP)
                x = new(d.ecu.kam)
                r = x.read()
                out.append((f"set {i}'s spark is the rule's; kept, it stands after the key",
                            good and r["whole"] and r["kind"] == "KEPT" and r["set"] == i
                            and r["cells"] == list(cells)))
    return out, rows


def image(argv):
    """`image ORIG --recipe NAME`: `image_checks()` and the table."""
    ap = argparse.ArgumentParser(prog="m59tune.py image", description="the desk's checks on "
                                 "the very image a ...-tel9 recipe builds")
    ap.add_argument("orig", help="the original image")
    ap.add_argument("--recipe", required=True)
    a = ap.parse_args(argv)
    import m59img
    if not m59img.RECIPES.get(a.recipe, {}).get("tune"):
        raise ValueError(f"{a.recipe!r} is no ...-tel9 recipe")
    with open(a.orig, "rb") as fh:
        out, rows = image_checks(fh.read(), a.recipe)
    for what, ok in out:
        print(("ok     " if ok else "WRONG  ") + what)
    last = None
    for i, rpm, load, was, got in rows:
        if i != last:
            print(f"\nset {i}, the bytes of cylinders 1 2 3 4 (128 = the lookup's 1.0):\n"
                  f"   rpm   A6   the maps                        with the set")
            last = i
        if was != got:
            print(f"  {rpm:4d}  {load:3d}   " + " ".join(f"{v:6.1f}" for v in was) + "     "
                  + " ".join(f"{v:6.1f}" for v in got))
    return 0 if all(ok for _, ok in out) else 1


def fold_fuel(maps, cells, idle=None):
    """The fuel's twelve cells put into the four maps, as a recipe's
    `fuel`: at every cell of the maps from 2,000 rpm up what the
    correction gives there (`fuel_word`, not held to its limits), in whole
    steps, the four's sum that of the exact figures' -- what is left of it
    to the largest remainders. `idle`: {cylinder: byte} for the rows under
    1,480 rpm. The rows meet the correction's own corners, 1,480, 2,000,
    3,000 and 4,000 rpm; by the load it is whole from A6 102, the map's
    column is 110."""
    import math
    import m59img
    out = {}
    for c, v in sorted((idle or {}).items()):
        if v != maps[c][0][0]:
            out.setdefault(str(c), {})["idle"] = [maps[c][0][0], v]
    for i, rpm in enumerate(m59img.CYL_FUEL_RPM):
        for j, load in enumerate(m59img.CYL_FUEL_LOAD):
            if rpm < FUEL_WHOLE * RPM:
                continue
            w, up = _weight(load) / LOAD_SPAN, min(max(rpm / RPM - FUEL_LOW, 0), FUEL_SPAN) / FUEL_SPAN
            exact = {}
            for c in (1, 2, 3, 4):
                part, low, high = cells[7 + 3 * c:10 + 3 * c]
                exact[c] = part * (1 - w) + (low * (1 - up) + high * up) * w
            whole = {c: math.floor(v) for c, v in exact.items()}
            left = round(sum(exact.values())) - sum(whole.values())
            for c in sorted(exact, key=lambda c: whole[c] - exact[c])[:left]:
                whole[c] += 1
            for c, n in whole.items():
                if n:
                    was = maps[c][i][j]
                    out.setdefault(str(c), {}).setdefault(str(rpm), {})[str(load)] = [was, was + n]
    return out


def fold_spark(rows, orig_rows, cells):
    """The spark's ten cells put into the main map, as a recipe's `spark`
    ([the original's cell, the new one]): at every cell of the map the
    correction's own figure there, to the nearest step."""
    import math
    import sparkmap
    out = {}
    for i, rpm in enumerate(sparkmap.RPM):
        for j, load in enumerate(sparkmap.LOAD):
            v = _lerp(_curve(PART_AXIS, cells[6:10], rpm / RPM) * 1024,
                      _curve(FULL_AXIS, cells[:6], rpm / RPM) * 1024,
                      _weight(load, SPARK_FROM, SPARK_SPAN), SPARK_SPAN) / 16384 - 8
            n = math.floor(v + 0.5)
            if n:
                out.setdefault(str(rpm), {})[str(load)] = [orig_rows[i][j], rows[i][j] + n]
    return out


def fold_between(rows, new_rows, cells, speeds=None, loads=None):
    """{steps: how many inputs}: the folded map's spark less what the map before it gave with the correction `cells`
    beside it, at every engine speed of `speeds` (rpm) and load of `loads` (A6) -- each floored as the ECU floors its
    lookup (the audit's A034.3). **Nought at every cell of the map; between cells a step either way**: the code
    rounds the correction and adds it to the floored map, the fold rounds it into each cell and the lookup then
    floors the two together."""
    import collections
    import math
    import sparkmap
    speeds = sparkmap.RPM if speeds is None else speeds
    loads = sparkmap.LOAD if loads is None else loads
    out = collections.Counter()
    for rpm in speeds:
        for load in loads:
            live = math.floor(sparkmap.lookup(rows, rpm, load) + 1e-9) + spark_step(cells, rpm // RPM, load)
            out[math.floor(sparkmap.lookup(new_rows, rpm, load) + 1e-9) - live] += 1
    return dict(out)


def folded(orig, base, specs, idle, air):
    """`maps` of a recipe from `--fold`, `--idle` and `--air`: a correction
    found over CAN put into the maps of `base` for good."""
    import m59img
    import sparkmap
    names, cells = cell_names(), [0] * CELLS
    for spec in (specs or "").split(","):
        if spec.strip():
            k, _, v = spec.partition("=")
            if k.strip() not in names:
                raise ValueError(f"no cell {k.strip()!r} (they are: {', '.join(names)})")
            cells[names.index(k.strip())] = int(v)
    idle = {int(c): int(v) for c, _, v in (s.partition("=") for s in idle)}
    if set(idle) - {1, 2, 3, 4}:
        raise ValueError("--idle names cylinders: 1=V 2=V 3=V 4=V")
    img = m59img.shaped(orig, base)[0]
    maps = {}
    fuel = fold_fuel(m59img.RECIPES[base]["cylfuel"], cells, idle)
    if fuel:
        maps["fuel"] = fuel
    spark = fold_spark(sparkmap.grid(img), sparkmap.grid(orig), cells)
    if spark:
        maps["spark"] = spark
    first = sparkmap.air_grid(orig)
    for (rpm, c), v in sorted(sparkmap.air_edits(air, first).items()):
        was = first[sparkmap.AIR_RPM.index(rpm)][sparkmap.AIR_C.index(c)]
        maps.setdefault("air", {}).setdefault(str(rpm), {})[str(c)] = [was, v]
    return maps


def make(orig, name, entry):
    """(the built image) of a recipe not stored yet; refuses one
    `m59img.verify()` does not pass."""
    import m59img
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*-tel9", name):
        raise ValueError(f"{name!r}: a name is lower-case words and figures joined by "
                         "hyphens and ends in -tel9 (the routines know an image's frames "
                         "by its name's ending)")
    if name in m59img.RECIPES:
        raise ValueError(f"{name!r} is a recipe already")
    m59img.RECIPES[name] = m59img.tune_recipe(entry, m59img.RECIPES)
    try:
        img, _ = m59img.shaped(orig, name)
        bad = m59img.verify(orig, img, 0, recipe=name)
    finally:
        del m59img.RECIPES[name]
    if bad:
        raise ValueError("the built image fails verify(): " + "; ".join(bad))
    return img


def recipe(argv):
    """`recipe NEW ORIG --from BASE --release N [--set ...] --why ".." --write`."""
    import hashlib
    import m59img
    ap = argparse.ArgumentParser(prog="m59tune.py recipe", description="a ...-tel9 image: "
                                 "BASE's maps, trim and code with the frames of frames.md "
                                 "and this correction beside the maps")
    ap.add_argument("name")
    ap.add_argument("orig", help="the original image")
    ap.add_argument("--from", dest="base", required=True)
    ap.add_argument("--release", type=int, required=True)
    ap.add_argument("--code", type=int, required=True, metavar="VERSION",
                    help="the code's version in tel9_code.json")
    ap.add_argument("--set", action="append", default=[], metavar="'WHY: CELL=N, CELL=N'",
                    help="a numbered correction, in its order from 1 (cells: "
                         + ", ".join(cell_names()) + ")")
    ap.add_argument("--maps", default="", metavar="JSON", help="cells of the maps this image "
                    "moves as well, the fields of spark_recipes.json's form, e.g. "
                    '{"cap": {"6240": {"40": [119, 160]}}}')
    ap.add_argument("--fold", default="", metavar="'CELL=N, CELL=N'", help="a correction found "
                    "over CAN put into BASE's fuel and spark maps for good, beside --maps' cells "
                    "(the cells' names as --set's)")
    ap.add_argument("--idle", nargs="+", default=[], metavar="C=V",
                    help="the image's own idle bytes, by cylinder")
    ap.add_argument("--air", nargs="+", default=[], metavar="RPM:C=VALUE",
                    help="cells of the spark's intake-air map (sparkmap.py recipe --air)")
    ap.add_argument("--default", type=int, default=0, help="the set a start without a kept "
                    "one takes (0: nought, the maps as they are)")
    ap.add_argument("--stands", metavar="SETTING", help="the idle's setting in force where none "
                    "is kept, in m59try.py's words: tooth48, 0 (release 11's idle, and with "
                    "none said)")
    ap.add_argument("--target", nargs="+", default=[], metavar="C=UNITS",
                    help="the trim's target anew, every cylinder that has one (cylfuel.py's "
                    "--trim-target: the mean roughness the rule leaves a cylinder at, less the "
                    "others'; one left out stands at 0); without it BASE's")
    ap.add_argument("--why", default="")
    ap.add_argument("--write", action="store_true", help="store it in tune_recipes.json")
    a = ap.parse_args(argv)
    if a.write and not a.why.strip():
        raise ValueError("--write needs --why")
    sets = []
    for spec in a.set:
        why, _, cells = spec.rpartition(":")
        e = {"why": why.strip()}
        for c in cells.split(","):
            k, _, v = c.partition("=")
            e[k.strip()] = int(v)
        sets.append(e)
    entry = {"from": a.base, "release": a.release, "code": a.code, "sets": sets,
             "default": a.default, "why": a.why}
    if a.stands is not None:
        entry["stands"] = a.stands
    if a.target:
        import cylfuel
        entry["target"] = {str(c): u for c, u in sorted(cylfuel.parse_target(a.target).items())}
    if a.maps:
        try:
            entry["maps"] = json.loads(a.maps)
        except json.JSONDecodeError as e:
            raise ValueError(f"--maps is not JSON: {e}")
    with open(a.orig, "rb") as fh:
        orig = fh.read()
    if a.fold or a.idle or a.air:
        if a.base not in m59img.RECIPES:
            raise ValueError(f"no recipe {a.base!r}")
        more = folded(orig, a.base, a.fold, a.idle, a.air)
        both = set(more) & set(entry.get("maps", {}))
        if both:
            raise ValueError(f"--maps has {', '.join(sorted(both))} as well")
        entry["maps"] = {**entry.get("maps", {}), **more}
    img = make(orig, a.name, entry)
    base = m59img.shaped(orig, a.base)[0]
    lo, hi = m59img.BALANCE
    n = sum(x != y for i, (x, y) in enumerate(zip(img, base)) if not lo <= i < hi)
    print(f"{a.name}: release {a.release}, {n} bytes from {a.base} besides the balance; "
          f"{len(sets)} numbered sets, the default {a.default}; the idle by itself at "
          f"{a.stands or 0}")
    print(f"  sha256 {hashlib.sha256(img).hexdigest()}  (verify: OK)")
    if a.write:
        data = {}
        if os.path.exists(m59img.TUNE_RECIPES):
            with open(m59img.TUNE_RECIPES, encoding="utf-8") as fh:
                data = json.load(fh)
        data[a.name] = entry
        with open(m59img.TUNE_RECIPES, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        print(f"  stored in {os.path.basename(m59img.TUNE_RECIPES)}")
    else:
        print("  not stored: --write keeps it")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] in (["recipe"], ["image"]):
        try:
            return {"recipe": recipe, "image": image}[argv[0]](argv[1:])
        except ValueError as e:
            print(f"m59tune.py: {e}", file=sys.stderr)
            return 2
    ap = argparse.ArgumentParser(description=" ".join(__doc__.split("\n\n")[0].split()))
    ap.add_argument("--image", help="the original image, to check the places and the fuel in it")
    ap.add_argument("--listing", action="store_true", help="the code as m96dis.py reads it back")
    a = ap.parse_args(argv)
    img = None
    if a.image:
        with open(a.image, "rb") as f:
            img = f.read()
    if a.listing:
        with t.tel9():
            print(m96dis.listing(t.place(second=True), CODE, CODE + len(build()[1])))
    bad = 0
    for what, ok in checks(img):
        print(("ok     " if ok else "WRONG  ") + what)
        bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
