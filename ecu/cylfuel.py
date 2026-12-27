#!/usr/bin/env python3
"""A fuel factor for each cylinder: the engine ECU's per-cylinder fuel
trim shown, set cylinder by cylinder, and its effect on the idle read
ahead from the captures.

Written 20/12/2026 at the owner's word: the factory's mask and its one
map dropped for a correction of each cylinder's own, with a tool that
moves each correction simply and says what to expect (docs/proposals.md
C2 until then; ecu/README.md, *A factor for each cylinder*). Everything
that had to be worked out is kept here once:

* **what the factory's code does** -- one map (`m59img.FUEL_MAP`, engine
  speed by the load `A6`, 128 = 1.0) looked up once a pass; the cylinders
  of the mask at 0x06D8C get its value, the others 1.0; the byte each
  cylinder's fuel is multiplied by stands at 0x048A + i, i its place in
  the firing order 1-3-4-2. Two levels, and the value even only: the
  path doubles half the product of the map and a coolant curve
  (`by_mask`), steps of 1.56 %;
* **the code that gives each cylinder a map of its own** -- `build()`,
  27 bytes in the branch that did that one lookup: the ECU's own map
  lookup called four times, each on the map whose address stands in a
  table of four for that cylinder. The factory's loop, the branch that
  sets all four to 1.0 while the factor is off and every reader of the
  four bytes stay as they are. `m59img.py` carries the same bytes fixed
  (`CYL_FUEL_PATCH`); `code` prints them as instructions and runs them at
  the desk, with --image on the ECU's own lookup routine, against the
  factory's code at every engine speed and load;
* **the four maps** -- the factory map's own axes, a byte a cell, and a
  byte is the factor itself (0.78 % a step). `compose()` makes them from
  three plain choices: the byte at the idle (the rows at 800 and 1,000
  rpm, as every fuel image so far), which cylinders keep the factory's
  rows from 1,480 rpm (as the factory's path delivered them), and single
  cells;
* **what the car has answered so far** -- `MODEL_CSV`, every warm stop
  of the fuel images with each cylinder's level and weak strokes
  (`stops` measures a capture into it with tools/cylscan.py), and
  `fit()`: a cylinder's level against its fuel after the lambda loop, a
  straight line a cylinder, and its weak strokes against the same, a
  rate that falls by a share for each per cent. `predict` reads a set of
  four bytes on it from the stops of the image it starts from.

    python cylfuel.py show FILE [--recipe NAME] [--maps]
        each cylinder's factor at the warm idle -- the byte, the factor,
        the fuel after the lambda loop -- of a file (the original, a
        read-back) or of a recipe built from the original; --maps: the
        four whole maps
    python cylfuel.py code [--image ORIG] [--recipe NAME]
        the patch as instructions and its desk run; --image: on the
        ECU's own lookup, the recipe's four bytes against what its maps
        say at every engine speed and load, and a twin of the factory's
        path against the factory's code
    python cylfuel.py model
        the fit: slopes, each cylinder's own level, the spread
    python cylfuel.py predict [--from BASE] (--recipe NAME | --idle C=V ...)
        the levels and weak strokes the stops so far expect of a set of
        bytes, beside BASE's own (default: the image of the newest stop)
    python cylfuel.py suggest [--from BASE] [--steps N] [--level PCT]
        the sets within N steps of BASE the fit likes best
    python cylfuel.py recipe NAME ORIG --from BASE [--idle C=V ...]
            [--share C,C | --share none] [--set C:RPM:LOAD=V ...]
            [--why TEXT] [--beyond] [--write]
        a new recipe: BASE with a map for each cylinder. C is a cylinder,
        V a byte (128 = 1.0) or +N / -N steps from BASE's. Prints the
        idle, the prediction, what looks odd, and the image's SHA-256
        once `m59img.verify()` has passed it. **Stored only with
        --write** (which needs --why), in cyl_recipes.json -- from then
        on `m59img.py shaped` and `flash_m59.py write --recipe NAME`
        know it.
    python cylfuel.py stops CAPTURE... --recipe NAME [--label NAME] [--write]
        a capture's warm stops, each cylinder's level and weak strokes,
        into the fit's table; NAME is the recipe the capture ran on
        (`original` for the factory's fuel; --label names an image that
        has no recipe, for the table)

    python cylfuel.py trim CAPTURE... [--signal] [--evaluations N]
            [--dead D] [--reach R] [--centre 1=V 2=V 3=V 4=V [--carry]]
            [--bytes 1=V 2=V 3=V 4=V]
        a slow trim of the idle's four by the ECU's own roughness (0x6B0),
        replayed over the captures' warm stops on the fit's line: every N
        evaluations of each cylinder one step from the smoothest to the
        roughest; each piece of five minutes as driven and trimmed, the
        bytes it stood on. --centre: every stop as if on these four, held
        and trimmed within the reach of them; --carry: each stop begins
        where the one before ended. --signal: the ECU's roughness beside
        the level by the camshaft's mark, and the line between them. A
        design read ahead (README, *The idle's bytes trimmed by the ECU*):
        no image does it

**What it does not decide.** Which bytes: `suggest` and `predict` read
the stops there are, a few points of level wide between two drives on
one image, and the owner names the image. A recipe stored here is a
proposal until he does. **Nothing here has run in the car**: the patch
is a change to the code the engine runs on (README, the same section,
for what was checked and what was not).

ORIG is the original image and is never in the repository (the owner's
private artifact *Beetle AQY ECU flashes* in a cloud session, into the
scratchpad; his own file on the laptop).

Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59img  # noqa: E402
import m59tel  # noqa: E402
import m96dis  # noqa: E402
from m96asm import Asm, Cpu  # noqa: E402

CYL = m59img.CYL_ORDER
#: The order the cylinders are printed in (the maintainer, 22/12/2026);
#: the ECU's memory, the wire, the CSV and the arithmetic keep CYL's.
SHOWN = (1, 2, 3, 4)
RPM = m59img.CYL_FUEL_RPM
LOAD = m59img.CYL_FUEL_LOAD
#: 128 is a factor of 1.0; a step is 1/128.
ONE = 128
STEP_PCT = 100.0 / ONE
#: The rows a fuel image sets for the idle, all eight columns of each
#: (as `fuel3` to `fuel34b` did): the warm idle stands at 780 to 800 rpm
#: with the load `A6` at 27 to 33, under the map's first column, so it
#: reads the first cell and nothing is interpolated.
IDLE_ROWS = (800, 1000)
#: The factory's mask (cylinders 1 and 4) and its map's cell at the idle.
FACTORY_MASK = 0x05
FACTORY_IDLE = 130
#: A cell outside these needs --beyond. The fuel images ran 128 to 138 at
#: the idle and once 148 (`fuel3`); under 128 nothing has run.
LOWEST, HIGHEST = 124, 140
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\Z")
F8, R1A, R1C, R1D = 0xF8, 0x1A, 0x1C, 0x1D   # the loop's counter; the lookup's own

MODEL_CSV = os.path.join(HERE, "..", "docs", "engine-health",
                         "cylinder-fuel.csv")
FIELDS = (("cap", "image", "t0", "min", "oil")
          + tuple(f"f{c}" for c in CYL) + tuple(f"d{c}" for c in CYL)
          + tuple(f"w{c}" for c in CYL) + ("n",))
#: A stop shorter than this is not measured; one of `FULL_MIN` minutes
#: and more weighs 1 in the fit, a shorter one its share.
MIN_STOP_S = 240.0
FULL_MIN = 20.0
#: The stops an image needs for its own to be what a prediction starts
#: from (their weights' sum); under it the fit's line stands in.
ANCHOR_WEIGHT = 2.0


# --- the code -----------------------------------------------------------------

def build():
    """The loop that stands in the factory's one lookup, as an `Asm`."""
    a = Asm(m96dis.logical(m59img.CYL_FUEL_AT))
    a.extern("past the factory's loop", m96dis.logical(m59img.CYL_FUEL_END))
    a.ldbze_imm(F8, 3)                      # the last in the firing order first
    a.label("the next cylinder")
    a.ld(R1A, F8)
    a.add(R1A, R1A)
    a.add_imm(R1A, m59img.CYL_FUEL_PTRS)    # where its map's address stands
    a.lcall(m59img.CYL_FUEL_LOOKUP)         # the ECU's own: 1D = the map's value
    a.stb_idx(R1D, m59img.CYL_FUEL_CELLS, F8)
    a.dec(F8)
    a.jc("the next cylinder")
    a.sjmp("past the factory's loop")
    return a


def patch():
    """The loop's bytes; the same as `m59img.CYL_FUEL_PATCH` or an error."""
    code = build().finish()
    if code != m59img.CYL_FUEL_PATCH:
        raise ValueError("the assembled loop is not m59img.CYL_FUEL_PATCH")
    return code


def listing():
    """The patch as `m96dis.py` reads it back, a line an instruction."""
    buf = bytearray(m59img.SIZE)
    at = m59img.CYL_FUEL_AT
    buf[at:at + len(m59img.CYL_FUEL_PATCH)] = patch()
    return m96dis.listing(buf, at, at + len(m59img.CYL_FUEL_PATCH))


def memory(img):
    """(data, code) for `Cpu`: what a data access and an instruction fetch
    see with the loop's bank in the window -- the calibration and the
    common code below 0xC000 for both, RAM above it for data."""
    data = bytearray(0x10000)
    data[0x2000:m96dis.FIXED_END] = img[0x2000:m96dis.FIXED_END]
    code = bytearray(0x10000)
    code[:m96dis.FIXED_END] = img[:m96dis.FIXED_END]
    bank = m59img.CYL_FUEL_AT - m59img.CYL_FUEL_AT % m96dis.WINDOW
    code[m96dis.FIXED_END:] = img[bank:bank + m96dis.WINDOW]
    return data, code


def run_site(img, rpm_units, a6, running=True, lookup=None, state=None):
    """The four bytes at 0x048A after one pass through the factor's code
    of `img` -- the factory's or the patch -- at this engine speed (in
    the axis's units of 40 rpm) and load. `running`: the two bits that
    let the factor run set that way. `lookup`: None runs the ECU's own
    routine out of `img`; a function (table address, data) -> byte stands
    in for it, for an image that holds none. `state`: the eight bytes of
    message object 13 a `...-tel5` image reads (`m59tel.state3`; RAM
    reads nought without)."""
    data, code = memory(img)
    if state is not None:
        data[m59tel.ST_FLAGS:m59tel.ST_FLAGS + 8] = bytes(state)
    data[0x24:0x26] = (0x6D00).to_bytes(2, "little")    # the calibration's base
    data[0x2A:0x2C] = (0x855A).to_bytes(2, "little")    # the slot table
    data[0xA4], data[0xA6] = rpm_units, a6
    data[0x7B] = 0x40 if running else 0x00
    cpu = Cpu(data, code)
    end = m96dis.logical(m59img.CYL_FUEL_END)
    call = m59img.CYL_FUEL_LOOKUP
    start = m96dis.logical(0x1F08A if lookup is None else m59img.CYL_FUEL_AT)
    stop = {end} if lookup is None else {end, call}
    cpu.pc = start
    for _ in range(64):
        cpu.run(cpu.pc, stop, limit=4000)
        if cpu.pc == end:
            break
        v = lookup(cpu.rw(cpu.rw(R1A)), data)           # the call, stood in for
        if getattr(lookup, "word", False):
            cpu.ww(R1C, v)                              # the word, in 256ths
        else:
            cpu.wb(R1D, v)
        cpu.pc = cpu._pop()
    else:
        raise RuntimeError("the loop did not end")
    cells = m59img.CYL_FUEL_CELLS
    stray = [(a, v) for a, v in cpu.writes if not cells <= a < cells + 4]
    if stray:
        raise RuntimeError(f"a write outside the four cells: {stray[:3]}")
    return tuple(data[cells:cells + 4])


# --- the ECU's lookup, as it reckons ---------------------------------------------

def _seek(steps, x):
    """(the lower point's index, how far `x` is above it, the gap to the
    next) as the routine at 0x03CC9 finds them: held at both ends."""
    n = len(steps)
    acc = x + steps[-1]
    if acc > 255:
        return n - 1, 0, steps[-1]
    for j in range(n - 2, -1, -1):
        acc += steps[j]
        if acc > 255:
            return j, acc - 256, steps[j]
    return 0, 0, steps[0]


def _along(cells, j, off, gap):
    """A row between two columns, in 256ths, cut off towards the left cell."""
    v = cells[j] << 8
    if off:
        d = cells[j + 1] - cells[j]
        q = (abs(d) << 8) * off // gap
        v += q if d >= 0 else -q
    return v


def ecu_lookup(row_steps, col_steps, rows, x, y):
    """The byte the ECU's map lookup returns for the axis inputs `x`, `y`
    (the registers' own units): the row between its columns first, then
    between the two rows, every division cut off as the routine's are
    (`code --image` holds this against the routine itself)."""
    i, xo, xg = _seek(row_steps, x)
    j, yo, yg = _seek(col_steps, y)
    v0 = _along(rows[i], j, yo, yg)
    if not xo:
        return v0 >> 8
    v1 = _along(rows[i + 1], j, yo, yg)
    q = abs(v1 - v0) * xo // xg
    return (v0 + q if v1 >= v0 else v0 - q) >> 8


def ecu_word(row_steps, col_steps, rows, x, y):
    """`ecu_lookup`'s result before its byte is taken: the word the
    routine leaves in 1C, in 256ths (`...-tel5`'s wrapper reads it)."""
    i, xo, xg = _seek(row_steps, x)
    j, yo, yg = _seek(col_steps, y)
    v0 = _along(rows[i], j, yo, yg)
    if not xo:
        return v0
    v1 = _along(rows[i + 1], j, yo, yg)
    q = abs(v1 - v0) * xo // xg
    return v0 + q if v1 >= v0 else v0 - q


def table_word(at, data):
    """`table_lookup` as the word in 256ths: the stand-in for an image
    whose wrapper (`...-tel5`) reads 1C."""
    n1 = data[at + 1]
    rs = list(data[at + 2:at + 2 + n1])
    o = at + 2 + n1
    n2 = data[o + 1]
    cs = list(data[o + 2:o + 2 + n2])
    start = o + 2 + n2
    rows = [list(data[start + i * n2:start + (i + 1) * n2]) for i in range(n1)]
    return ecu_word(rs, cs, rows, data[data[at]], data[data[o]])


table_word.word = True


def table_lookup(at, data):
    """`ecu_lookup` on the table at `at` of a memory, the inputs read from
    the registers its axes name -- the stand-in `run_site` takes."""
    n1 = data[at + 1]
    rs = list(data[at + 2:at + 2 + n1])
    o = at + 2 + n1
    n2 = data[o + 1]
    cs = list(data[o + 2:o + 2 + n2])
    start = o + 2 + n2
    rows = [list(data[start + i * n2:start + (i + 1) * n2]) for i in range(n1)]
    return ecu_lookup(rs, cs, rows, data[data[at]], data[data[o]])


def _steps(points):
    return [b - a for a, b in zip(points, points[1:])] + [256 - points[-1]]


def at(rows, rpm, a6):
    """A map's byte at an engine speed and load, as the ECU reckons it."""
    return ecu_lookup(_steps([r // m59img.RPM_PER_UNIT for r in RPM]),
                      _steps(list(LOAD)), rows,
                      max(0, min(255, rpm // m59img.RPM_PER_UNIT)),
                      max(0, min(255, a6)))


# --- the four maps ----------------------------------------------------------------

def even(v):
    """What the factory's path delivers of a map's byte: twice its half."""
    return 2 * (v // 2)


def by_mask(mask, rows):
    """The four maps the factory's path makes of the mask and its one
    map: the map's bytes made even for a cylinder of the mask (bit i the
    i-th in the firing order), 128 throughout for the others."""
    return {c: tuple(tuple(even(v) for v in r) if mask >> i & 1
                     else (ONE,) * len(r) for r in rows)
            for i, c in enumerate(CYL)}


def _rows_at(img, o):
    """The rows of a fuel factor map at `o`; refuses other axes."""
    try:
        r, c, start, rows = m59img.table(img, o)
    except ValueError as e:
        raise ValueError(f"no fuel factor map at 0x{o:05X}: {e}") from None
    if (tuple(p * m59img.RPM_PER_UNIT for p in r[2]) != RPM
            or tuple(c[2]) != LOAD or (r[0], c[0]) != (164, 166)):
        raise ValueError(f"the table at 0x{o:05X} is not a fuel factor map "
                         "(other axes)")
    return tuple(tuple(r) for r in rows)


def factory(img):
    """The one map at the factory's place, as the image holds it."""
    return _rows_at(img, m59img.FUEL_MAP)


def patched(img):
    """Whether a file holds the loop that gives each cylinder its map
    (calling the lookup, or `...-tel5`'s or `...-tel6`'s wrapper round
    it: `selects`)."""
    a = m59img.CYL_FUEL_AT
    return bytes(img[a:a + len(m59img.CYL_FUEL_PATCH)]) in (
        m59img.CYL_FUEL_PATCH, m59img.CYL_FUEL_PATCH5)


def selects(img):
    """Whether a file's loop calls a wrapper (`...-tel5`'s or
    `...-tel6`'s): its four idle bytes may be chosen over CAN before the
    start."""
    a = m59img.CYL_FUEL_AT
    return bytes(img[a:a + len(m59img.CYL_FUEL_PATCH)]) == m59img.CYL_FUEL_PATCH5


def tunes(img):
    """Whether a file's wrapper is `...-tel9`'s: `...-tel8`'s with the
    tuning's fuel on the lookup's answer from 1,480 rpm (m59tune.py)."""
    with m59tel.tel9():
        w = m59tel.build_wrap()[1]
    a = m59img.FUELSEL_WRAP_AT
    return selects(img) and bytes(img[a:a + len(w)]) == w


def saves(img):
    """Whether a file's wrapper is `...-tel6`'s or `...-tel8`'s: it reads
    the format 6 status, the four may be saved in the ECU's kept memory."""
    a = m59img.FUELSEL_WRAP_AT
    return tunes(img) or selects(img) and bytes(img[a:a + len(m59img.FUELSEL6_WRAP)]) in (
        m59img.FUELSEL6_WRAP, m59img.FUELSEL8_WRAP)


def trims(img):
    """Whether a file's wrapper is `...-tel8`'s: it takes the status's
    four for the ECU's own source too -- the four the trim has reached."""
    a = m59img.FUELSEL_WRAP_AT
    return tunes(img) or (
        selects(img) and bytes(img[a:a + len(m59img.FUELSEL8_WRAP)]) == m59img.FUELSEL8_WRAP)


def maps_of(img):
    """{cylinder: its map's rows} as a file feeds the four: through the
    patch's four addresses when the file holds it, by the factory's mask
    and map otherwise."""
    if patched(img):
        out = {}
        for i, c in enumerate(CYL):
            p = m59img.CYL_FUEL_PTRS + 2 * i
            out[c] = _rows_at(img, img[p] | img[p + 1] << 8)
        return out
    return by_mask(img[m59img.CYL_MASK], factory(img))


def idle_of(recipe):
    """{cylinder: the byte at the warm idle} of a recipe, with no image;
    None or "original" is the factory's."""
    mask, v = FACTORY_MASK, FACTORY_IDLE
    if recipe not in (None, "original"):
        if recipe not in m59img.RECIPES:
            raise ValueError(f"no recipe {recipe!r}")
        rec = m59img.RECIPES[recipe]
        if rec.get("cylfuel"):
            return {c: rec["cylfuel"][c][0][0] for c in CYL}
        cells = rec.get("cells", {})
        mask = cells.get(m59img.CYL_MASK, (mask, mask))[1]
        v = cells.get(m59img.FUEL_MAP_DATA, (v, v))[1]
    return {c: even(v) if mask >> i & 1 else ONE for i, c in enumerate(CYL)}


def idle_bytes(maps):
    return {c: maps[c][0][0] for c in CYL}


def after_loop(idle):
    """{cylinder: its fuel in per cent over the four's mean}: what is
    left of the four factors once the lambda loop has trimmed the sum."""
    mean = sum(idle[c] for c in CYL) / 4.0
    return {c: 100.0 * (idle[c] / mean - 1.0) for c in CYL}


def pairs(fuel):
    """(pair 1/4's mean, pair 2/3's) of a fuel by cylinder: the cylinders
    a crank half apart, whose levels move together."""
    return (fuel[1] + fuel[4]) / 2.0, (fuel[2] + fuel[3]) / 2.0


def compose(base_maps, factory_rows, idle=None, share=None, cells=None):
    """The four maps of a new recipe: `base_maps` with, in this order,
    the rows from 1,480 rpm set by `share` (a set of cylinders that take
    the factory map's rows there as its path delivered them, the others
    128; None leaves them), the idle rows set by `idle` ({cylinder:
    byte}) and single cells ({(cylinder, rpm, load): byte})."""
    maps = {c: [list(r) for r in base_maps[c]] for c in CYL}
    if share is not None:
        for c in CYL:
            for i, rpm in enumerate(RPM):
                if rpm not in IDLE_ROWS:
                    maps[c][i] = [even(v) if c in share else ONE
                                  for v in factory_rows[i]]
    for c, v in (idle or {}).items():
        for rpm in IDLE_ROWS:
            maps[c][RPM.index(rpm)] = [v] * len(LOAD)
    for (c, rpm, load), v in (cells or {}).items():
        maps[c][RPM.index(rpm)][LOAD.index(load)] = v
    return {c: tuple(tuple(r) for r in maps[c]) for c in CYL}


# --- what the car has answered: the stops and the fit ------------------------------

def load_stops(path=None):
    """The table's rows, numbers as numbers."""
    path = path or MODEL_CSV
    if not os.path.exists(path):
        return []
    out = []
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            r = {"cap": row["cap"], "image": row["image"]}
            for k in FIELDS[2:]:
                r[k] = float(row[k]) if k in ("min", "oil") or k[0] == "d" \
                    else int(row[k])
            out.append(r)
    return out


def save_stops(rows, path=None):
    rows = sorted(rows, key=lambda r: (int(r["cap"]), r["t0"]))
    with open(path or MODEL_CSV, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(FIELDS)
        for r in rows:
            w.writerow([r["cap"], r["image"], r["t0"], f"{r['min']:.1f}",
                        f"{r['oil']:.0f}"]
                       + [r[f"f{c}"] for c in CYL]
                       + [f"{r[f'd{c}']:.2f}" for c in CYL]
                       + [r[f"w{c}"] for c in CYL] + [r["n"]])


def measure(path, recipe, left=None):
    """A capture's warm standing stops of `MIN_STOP_S` and more, each
    cylinder named by the camshaft's mark: rows for the table. **On a
    `select` recipe (`...-tel5`) or a `save` one (`...-tel6`) the four
    bytes are the ones the capture's own 0x6B2 says the ECU used from the
    start** (`ecuframe.selection`), the maps' own when none was in force
    (on `...-tel6` IMAGE or FALLBACK); a capture without 0x6B2 is refused
    on such a recipe, and one with it on any other, or of the other
    format (the audit's A012.3: no selection taken on trust), and so is
    one whose 0x6B2 does not settle the four (`selection()["settled"]`:
    a status after the start, the last two before it unlike, two starts;
    A013.1; on `...-tel6` a running status that says other four).
    **On a `trim` recipe (`...-tel8`) the four move with the engine
    running**: a stop is cut where its statuses change their four or
    their source (`ecuframe.held_spans`), and each piece of `MIN_STOP_S`
    and more held on one four is a row, on those four; what is shorter
    is left out (`left`: a list that takes each as (t0, seconds))."""
    tools = os.path.join(HERE, "..", "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import cylscan
    import ecuframe
    cap = ecuframe.capture_id(path)[0]
    if not cap:
        raise ValueError(f"{path}: neither a registered capture nor a name "
                         "that starts with its number")
    idle = idle_of(recipe)
    chosen = ecuframe.selection(path)
    select = recipe not in (None, "original") and m59img.RECIPES[recipe].get("fuelsel")
    if select and chosen is None:
        raise ValueError(f"{path}: {recipe} chooses its idle bytes over CAN and "
                         "the capture holds no 0x6B2 to say which it used")
    if chosen is not None and not select:
        raise ValueError(f"{path}: the capture holds 0x6B2 (a ...-tel5 or "
                         f"...-tel6 image) and {recipe} is no such recipe")
    if select:
        want = 6 if m59img.RECIPES[recipe].get("fuelsave") is not None else 5
        if chosen["version"] != want:
            raise ValueError(f"{path}: the capture's 0x6B2 is format "
                             f"{chosen['version']} and {recipe}'s is {want}")
    if select and not chosen["settled"]:
        raise ValueError(f"{path}: the four bytes the ECU used are not known "
                         f"from its 0x6B2 ({chosen['why']}): no stop read on "
                         "a selection taken on trust (the audit's A013.1)")
    if select and chosen["used"] is not None:
        idle = dict(zip(CYL, chosen["used"]))
    trim = bool(select) and m59img.RECIPES[recipe].get("trim") is not None
    if trim != bool(select and chosen.get("trim")):
        raise ValueError(f"{path}: the capture's 0x6B2 names release "
                         f"{chosen['release']}, which "
                         f"{'trims' if chosen.get('trim') else 'does not trim'}, and "
                         f"{recipe} {'does' if trim else 'does not'}")
    seen = ([(t, s) for t, s in ecuframe.fuel_status(path)
             if s.get("version") == 6 and s["whole"]] if trim else None)
    data = cylscan.read(path)
    out = []
    for run in cylscan.idle_runs(data):
        t0, t1 = run.T[1], run.T[-1]
        oil = cylscan.oil_at(data["oil"], t0)
        if (t1 - t0 < MIN_STOP_S or oil is None
                or oil < cylscan.WARM_OIL_C or not run.named):
            continue
        spans = [(t0, t1, None)] if not trim else ecuframe.held_spans(seen, t0, t1)
        for a, b, status in spans:
            if b - a < MIN_STOP_S:
                if left is not None:
                    left.append((int(round(a)), b - a))
                continue
            whole = (a, b) == (t0, t1)
            i0, i1 = (None, None) if whole else run.span(a, b)
            d = cylscan.deviation(run) if whole else cylscan.deviation(run, i0, i1)
            if d is None:
                continue
            w, n = cylscan.weak(run) if whole else cylscan.weak(run, i0, i1)
            four = idle
            if status is not None:
                used = ecuframe.used_four(status, True)
                four = dict(zip(CYL, used)) if used is not None else idle_of(recipe)
            row = {"cap": cap, "image": recipe or "original",
                   "t0": int(round(a)), "min": (b - a) / 60.0, "oil": oil,
                   "n": min(n.values())}
            for c in CYL:
                row[f"f{c}"], row[f"d{c}"], row[f"w{c}"] = four[c], d[c], w[c]
            out.append(row)
    return out


def _cap_of(path):
    tools = os.path.join(HERE, "..", "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import ecuframe
    return ecuframe.capture_id(path)[0] or os.path.basename(path)


def weight(stop):
    return min(1.0, stop["min"] / FULL_MIN)


def stop_fuel(stop):
    return after_loop({c: stop[f"f{c}"] for c in CYL})


def stop_rate(stop, c):
    """Weak strokes a thousand of the cylinder's own, half a stroke added
    so that a stop with none still has a logarithm."""
    return 1000.0 * (stop[f"w{c}"] + 0.5) / stop["n"]


def _solve(a, b):
    """Gaussian elimination with pivoting; `a` is square."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        p = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[p][col]) < 1e-12:
            raise ValueError("the stops do not tell the fit's figures apart")
        m[col], m[p] = m[p], m[col]
        for r in range(n):
            if r != col:
                f = m[r][col] / m[col][col]
                m[r] = [x - f * y for x, y in zip(m[r], m[col])]
    return [m[i][n] / m[i][i] for i in range(n)]


def _least_squares(rows, ys, ws, free=None):
    """(the figures, each one's standard error) of a weighted fit; `free`
    is how many of the rows are free (default: all of them)."""
    n = len(rows[0])
    ata = [[sum(w * r[i] * r[j] for r, w in zip(rows, ws)) for j in range(n)]
           for i in range(n)]
    atb = [sum(w * r[i] * y for r, y, w in zip(rows, ys, ws)) for i in range(n)]
    x = _solve(ata, atb)
    left = sum(w * (y - sum(a * b for a, b in zip(r, x))) ** 2
               for r, y, w in zip(rows, ys, ws))
    dof = (free or len(rows)) - n
    var = left / dof if dof > 0 else float("nan")
    err = []
    for i in range(n):
        unit = [1.0 if j == i else 0.0 for j in range(n)]
        err.append(math.sqrt(max(0.0, var * _solve(ata, unit)[i])))
    return x, err


def fit(stops):
    """The stops as two lines a cylinder.

    **The level**: a cylinder's work is its own share plus a slope times
    its fuel after the loop, and its level is that less the four's mean
    -- own[c] + slope[c] f[c] - mean over the four of the same. Seven
    figures (the four `own` sum to nothing), least squares, a stop
    weighing by its length (`weight`). **The weak strokes**: the
    logarithm of a cylinder's rate a straight line of its own fuel,
    `rate0[c]` at none and falling by `fall[c]` a per cent.

    Returns a dict: slope and slope_se (its standard error: a stop's
    four levels sum to nothing, so three of them are free), own,
    level_sd (what a stop stands off the line, by cylinder), fall and
    fall_se, rate0, rate_sd (the same in logarithms), span ({cylinder:
    (lowest, highest fuel the stops hold)}), stops."""
    if len(stops) < 8:
        raise ValueError(f"{len(stops)} stops: too few for the fit")
    rows, ys, ws = [], [], []
    for s in stops:
        f = stop_fuel(s)
        for i, c in enumerate(CYL):
            row = [0.0] * 7
            for j, other in enumerate(CYL):
                share = (1.0 if i == j else 0.0) - 0.25
                row[3 + j] = share * f[other]
                if j < 3:                       # the fourth `own` is minus the rest
                    row[j] = (1.0 if i == j else 0.0) - (1.0 if i == 3 else 0.0)
            rows.append(row)
            ys.append(s[f"d{c}"])
            ws.append(weight(s))
    x, err = _least_squares(rows, ys, ws, free=3 * len(stops))
    own = dict(zip(CYL, x[:3] + [-sum(x[:3])]))
    slope = dict(zip(CYL, x[3:]))
    model = {"own": own, "slope": slope, "slope_se": dict(zip(CYL, err[3:])),
             "stops": len(stops)}
    left = {c: [] for c in CYL}
    for s in stops:
        line = level_line(model, stop_fuel(s))
        for c in CYL:
            left[c].append((s[f"d{c}"] - line[c], weight(s)))
    model["level_sd"] = {c: _spread(left[c]) for c in CYL}
    for k in ("fall", "fall_se", "rate0", "rate_sd", "span"):
        model[k] = {}
    for c in CYL:
        fs = [stop_fuel(s)[c] for s in stops]
        ys = [math.log(stop_rate(s, c)) for s in stops]
        ws = [weight(s) for s in stops]
        (a, b), (_, model["fall_se"][c]) = _least_squares(
            [[1.0, f] for f in fs], ys, ws)
        model["rate0"][c], model["fall"][c] = math.exp(a), -b
        model["rate_sd"][c] = _spread(
            [(y - a - b * f, w) for y, f, w in zip(ys, fs, ws)])
        model["span"][c] = (min(fs), max(fs))
    return model


def _spread(pairs_):
    tw = sum(w for _, w in pairs_)
    return math.sqrt(sum(w * v * v for v, w in pairs_) / tw) if tw else 0.0


def level_line(model, fuel):
    """The fit's own level for each cylinder at a fuel after the loop."""
    work = {c: model["own"][c] + model["slope"][c] * fuel[c] for c in CYL}
    mean = sum(work.values()) / 4.0
    return {c: work[c] - mean for c in CYL}


def anchor(stops, idle):
    """The stops that ran on these four bytes, and their weights' sum."""
    mine = [s for s in stops if all(s[f"f{c}"] == idle[c] for c in CYL)]
    return mine, sum(weight(s) for s in mine)


def predict(model, stops, base, new):
    """What the fit expects of the bytes `new`, starting from the image
    whose bytes are `base`: **from that image's own stops** when it has
    `ANCHOR_WEIGHT` of them -- their mean level and their mean rate (in
    logarithms), moved by the fit's slopes over the difference in fuel --
    and from the fit's line when it has not.

    Returns {"level": {c: %}, "rate": {c: weak a thousand}, "from":
    "stops" or "line", "n": the stops used, "base_level", "base_rate"}."""
    fb, fn = after_loop(base), after_loop(new)
    mine, tw = anchor(stops, base)
    if tw >= ANCHOR_WEIGHT:
        lvl0 = {c: sum(weight(s) * s[f"d{c}"] for s in mine) / tw for c in CYL}
        rate0 = {c: math.exp(sum(weight(s) * math.log(stop_rate(s, c))
                                 for s in mine) / tw) for c in CYL}
        src = "stops"
    else:
        lvl0 = level_line(model, fb)
        rate0 = {c: model["rate0"][c] * math.exp(-model["fall"][c] * fb[c])
                 for c in CYL}
        src, mine = "line", []
    move = {c: model["slope"][c] * (fn[c] - fb[c]) for c in CYL}
    mean = sum(move.values()) / 4.0
    return {"level": {c: lvl0[c] + move[c] - mean for c in CYL},
            "rate": {c: rate0[c] * math.exp(-model["fall"][c] * (fn[c] - fb[c]))
                     for c in CYL},
            "base_level": lvl0, "base_rate": rate0, "from": src,
            "n": len(mine)}


def odd(model, base, new):
    """What a reader should know about a set of bytes before it is
    written: where it leaves what the stops cover."""
    out = []
    fb, fn = after_loop(base), after_loop(new)
    p14, p23 = pairs(fn)
    if abs(p14 - p23) > 1.0:
        out.append(f"the pairs are not fed alike: 1/4 {p14:+.1f} %, 2/3 "
                   f"{p23:+.1f} % after the loop (alike, they levelled to "
                   "under a point; evidence.md S1, *The four against their fuel*)")
    for c in CYL:
        lo, hi = model["span"][c]
        if not lo - 0.05 <= fn[c] <= hi + 0.05:
            out.append(f"cylinder {c} at {fn[c]:+.1f} % is outside what the "
                       f"stops hold for it ({lo:+.1f} to {hi:+.1f} %): the "
                       "line is drawn on, not measured")
    mb, mn = (sum(v[c] for c in CYL) / 4.0 for v in (base, new))
    if abs(mn - mb) >= 0.25:
        out.append(f"the four's mean moves {100.0 * (mn / mb - 1.0):+.1f} %: "
                   "nothing with the lambda loop closed, which takes it out; "
                   "that much fuel wherever the loop is open and these rows "
                   "are read")
    return out


def candidates(model, stops, base, steps=2, level=2.0):
    """Every set within `steps` of `base` on each cylinder that keeps the
    lowest byte where it is (a step on all four alike is nothing to the
    closed loop), stays inside the fuel the stops hold for each cylinder
    and is expected within `level` per cent of the mean on every one:
    [(weak strokes a thousand over the four, largest level, bytes,
    prediction)], the fewest weak strokes first."""
    low = min(base.values())
    out = []
    for moves in itertools.product(range(-steps, steps + 1), repeat=4):
        new = {c: base[c] + d for c, d in zip(CYL, moves)}
        if min(new.values()) != low:
            continue
        fn = after_loop(new)
        if any(not model["span"][c][0] - 0.05 <= fn[c] <= model["span"][c][1] + 0.05
               for c in CYL):
            continue
        p = predict(model, stops, base, new)
        worst = max(abs(v) for v in p["level"].values())
        if worst > level and new != base:
            continue
        out.append((sum(p["rate"].values()) / 4.0, worst, new, p))
    return sorted(out, key=lambda t: (t[0], t[1]))


# --- a trim by the ECU's own roughness, replayed ------------------------------

#: The rule as designed (README, *The idle's bytes trimmed by the ECU*;
#: docs/proposals.md's C18 until 21/12/2026). A window is this many
#: evaluations of each cylinder -- 39 s at 780 rpm;
TRIM_EVALUATIONS = 256
#: the roughest and the smoothest cylinder stand this far apart, in the
#: units of the ECU's roughness, before a step is made: a step moves the
#: two 0.34 to 0.43 towards each other (the fit's slopes), so one made at
#: the band's edge leaves them inside it, and one made on noise alone is
#: taken back by a later window;
TRIM_DEAD = 0.3
#: and no byte leaves the start's own by more than this many steps.
TRIM_REACH = 4
#: One evaluation counts for no more than this either way: a freak value
#: (+128 at a start) is not a window's mean. The misfires the ECU counts
#: at the idle read 4 to 7 (`100`) and pass whole.
TRIM_CLIP = 8.0
#: A point of a cylinder's level by the mark is 1 / `ROUGH_POINTS` units
#: of the ECU's mean roughness, less (`trim --signal` fits it: 26 pieces
#: of five minutes of the six warm stops of `97`-`101` and `103`, a piece
#: +-1.0 point off the line with an offset of each cylinder's own).
ROUGH_POINTS = 9.9
TRIM_PIECE_MIN = 5


def trim_step(means, steps, base, dead=TRIM_DEAD, reach=TRIM_REACH, target=None):
    """The rule at a window's end: (the cylinder that gains a step, the
    one that gives it), or None. `means`: each cylinder's mean roughness
    over the window, the ECU's sign (the higher the weaker); `steps`: how
    far each byte stands from `base` now. **The roughest gains a step
    from the smoothest** when the two stand `dead` apart and neither
    would leave `reach` steps of its base nor `LOWEST`-`HIGHEST` -- one
    step a window at most, and **the four idle bytes' sum never moves**:
    at the idle's own cells the lambda loop and 032 see the fuel they
    saw. Off them the maps are read between their cells and floored, each
    cylinder's by itself, and the sum fed there stands from three counts
    under to one over (the audit's E06.1). `target`: {cylinder: the
    mean roughness the rule leaves it at, less the others'} -- each
    cylinder is read less its target (`m59tel.target_data`, the image's)."""
    if target:
        means = {c: means[c] - target.get(c, 0.0) for c in CYL}
    hi = max(CYL, key=lambda c: means[c])
    lo = min(CYL, key=lambda c: means[c])
    if means[hi] - means[lo] < dead:
        return None
    if steps[hi] >= reach or steps[lo] <= -reach:
        return None
    if base[hi] + steps[hi] >= HIGHEST or base[lo] + steps[lo] <= LOWEST:
        return None
    return hi, lo


def trim_far(means, steps, base, move, double, reach=TRIM_REACH, target=None):
    """How many steps `move` (`trim_step`'s) is: two where the roughest
    stands `double` or more from the smoothest and both have two to go,
    else one -- the rule of release 11 (`m59tel.TRIM_DOUBLE`). `double`
    as several figures: a step more for each the two have passed, the
    most that both have to go -- release 13's three, two or one
    (`m59tel.RULE_13`)."""
    if double is None:
        return 1
    far = sorted([double] if isinstance(double, (int, float)) else double)
    hi, lo = move
    apart = means[hi] - means[lo]
    if target:
        apart -= target.get(hi, 0.0) - target.get(lo, 0.0)
    for n in range(1 + sum(apart >= f for f in far), 1, -1):
        if (steps[hi] + n <= reach and steps[lo] - n >= -reach
                and base[hi] + steps[hi] + n <= HIGHEST and base[lo] + steps[lo] - n >= LOWEST):
            return n
    return 1


def trim_rule(release):
    """(the evaluations a window, the dead band, the further steps'
    figures or None, the reach) of the trim in the image of `release`, in
    this replay's units (`m59tel.trim_rule`)."""
    rule = m59tel.trim_rule(release)
    unit = float(m59tel.TARGET_UNIT)
    return (rule.window, round(rule.dead / unit, 2),
            tuple(round(f / unit, 2) for f in rule.far) or None, rule.reach)


def trim_replay(evals, base, slope, n=TRIM_EVALUATIONS, dead=TRIM_DEAD,
                reach=TRIM_REACH, clip=TRIM_CLIP, start=None, centre=None,
                target=None, double=None):
    """The rule replayed over a stop as it was driven. `evals`: [(t,
    cylinder, roughness)] in time's order, as the ECU made them on the
    bytes `base`. **The plant is the fit's line, not the engine**: a
    step of a byte moves that cylinder's level by `slope` points a per
    cent of its fuel over the four's mean, and its roughness by that
    over `ROUGH_POINTS`, at once. A window ends when every cylinder has
    `n` evaluations in it (on a capture the adapter loses a few); an
    evaluation counts for `clip` at most, either way, as it was driven.
    **An estimate, in fractions the ECU does not keep** (the audit's
    E02.2, and K01.2 for release 13's rule): the ECU floors every
    evaluation -- to a sixteenth of a unit in a window of 256, to a
    sixty-fourth in release 13's of 64 (`m59tel.trim_count`) -- and holds
    the sums' gap to whole counts (1,229 a window to release 12; 2,048,
    3,687 and 5,325 from 13), so a window within a floor's width of a
    threshold can step here and not in the car, or the other way: 64
    evaluations of 125, -2, 100 and 100 256ths stand 127/256 of a unit
    apart here and step in the ECU. **On the car's own evaluations it is
    rare**: of 2,100 windows of 64 on `136`, `137` and `140` to `142`, 79
    stood within a sixty-fourth of a threshold and 2 decided otherwise.
    A step is the car's where 0x6B2 says so, and `m59tel.Trim8` is the
    ECU's own arithmetic.
    `centre`: the four the reach is counted from (an image's own; the
    default `base`); `start`: the four the stop begins on (what was
    learnt before it; the default `centre`); `target`: `trim_step`'s;
    `double`: `trim_far`'s.

    -> [(t, {cylinder: steps from base})]: the start's at the first
    evaluation, then one entry a step made."""
    centre = centre or base
    start = start or centre
    steps = {c: start[c] - base[c] for c in CYL}
    track = [(evals[0][0] if evals else 0.0, dict(steps))]
    acc = {c: 0.0 for c in CYL}
    cnt = {c: 0 for c in CYL}
    for t, c, v in evals:
        mean = sum(steps.values()) / 4.0
        acc[c] += (max(-clip, min(clip, v))
                   - slope[c] * STEP_PCT * (steps[c] - mean) / ROUGH_POINTS)
        cnt[c] += 1
        if min(cnt.values()) < n:
            continue
        means = {x: acc[x] / cnt[x] for x in CYL}
        away = {x: base[x] + steps[x] - centre[x] for x in CYL}
        move = trim_step(means, away, centre, dead, reach, target)
        if move:
            far = trim_far(means, away, centre, move, double, reach, target)
            steps[move[0]] += far
            steps[move[1]] -= far
            track.append((t, dict(steps)))
        acc = {x: 0.0 for x in CYL}
        cnt = {x: 0 for x in CYL}
    return track


def trim_mean(track, a, b):
    """{cylinder: its steps' mean over the seconds a to b} of a replay."""
    out = {c: 0.0 for c in CYL}
    ends = [t for t, _ in track[1:]] + [b]
    for (ta, steps), tb in zip(track, ends):
        lo, hi = max(ta, a), min(tb, b)
        if hi > lo:
            for c in CYL:
                out[c] += steps[c] * (hi - lo)
    return {c: out[c] / (b - a) for c in CYL}


def trim_moved(level, weak, steps, model):
    """A piece's levels and weak strokes as the fit's line has them with
    each byte `steps` (a mean, not whole) from where it was driven:
    ({cylinder: level %}, {cylinder: weak strokes})."""
    mean = sum(steps.values()) / 4.0
    fuel = {c: STEP_PCT * (steps[c] - mean) for c in CYL}
    new = {c: level[c] + model["slope"][c] * fuel[c] for c in CYL}
    off = sum(new.values()) / 4.0
    return ({c: new[c] - off for c in CYL},
            {c: weak[c] * math.exp(-model["fall"][c] * fuel[c]) for c in CYL})


def trim_signal(points):
    """The ECU's roughness as a level: `points` [(cylinder, its mean
    roughness less the four's, its level by the mark)] -> (points of
    level a unit of roughness -- one slope, within the cylinders --,
    {cylinder: its own offset}, what a point stands off its line)."""
    num = den = 0.0
    at = {}
    for c in CYL:
        mine = [(x, y) for cc, x, y in points if cc == c]
        if len(mine) < 2:
            raise ValueError(f"cylinder {c}: {len(mine)} pieces, too few")
        mx = sum(x for x, _ in mine) / len(mine)
        my = sum(y for _, y in mine) / len(mine)
        at[c] = (mx, my)
        num += sum((x - mx) * (y - my) for x, y in mine)
        den += sum((x - mx) ** 2 for x, _ in mine)
    if not den:
        raise ValueError("the roughness does not move: no line")
    k = num / den
    own = {c: at[c][1] - k * at[c][0] for c in CYL}
    left = [y - k * x - own[c] for c, x, y in points]
    return k, own, math.sqrt(sum(v * v for v in left) / len(left))


def trim_bytes(path, chosen, table, given=None):
    """The four bytes a capture's idle ran on: `given`; else what its own
    0x6B2 settles (`chosen`, `ecuframe.selection`); else the fit's table's
    rows of that capture. Refused when none of them says."""
    if given:
        return dict(given), "as given"
    if chosen is not None and chosen.get("settled") and chosen.get("used"):
        return dict(zip(CYL, chosen["used"])), "as its 0x6B2 says"
    cap = _cap_of(path)
    mine = {tuple(r[f"f{c}"] for c in CYL) for r in table if r["cap"] == cap}
    if len(mine) == 1:
        return dict(zip(CYL, mine.pop())), "the fit's table"
    raise ValueError(f"{path}: the idle's four bytes are not known -- no "
                     "settled selection on its 0x6B2 and no stop of it in "
                     f"{os.path.basename(MODEL_CSV)}: --bytes 1=V 2=V 3=V 4=V")


def trim_stops(path, given=None, table=None):
    """A capture's warm standing stops of `TRIM_PIECE_MIN` minutes and
    more that the mark names and the ECU's frame covers: [dict] with t0,
    t1, base (the bytes, `trim_bytes`), whose (where they are from),
    evals ([(t, cylinder, roughness)], `ecuframe.evaluations`) and
    pieces -- [(a, b, level by the mark, weak strokes, strokes, mean
    roughness)] by cylinder, each `TRIM_PIECE_MIN` minutes held whole."""
    tools = os.path.join(HERE, "..", "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import canlog
    import cylscan
    import ecuframe
    frames = canlog.parse_file(path)
    rows, _ = ecuframe.read(path, frames)
    if not rows:
        raise ValueError(f"{path}: no 0x6B0, the ECU's own roughness is not "
                         "in this capture")
    base, whose_ = trim_bytes(path, ecuframe.selection(path, frames),
                              load_stops() if table is None else table, given)
    ev, _ = ecuframe.evaluations(rows)
    data = cylscan.read(path, frames)
    out = []
    for run in cylscan.idle_runs(data):
        t0, t1 = run.T[1], run.T[-1]
        oil = cylscan.oil_at(data["oil"], t0)
        if (t1 - t0 < 60.0 * TRIM_PIECE_MIN or oil is None
                or oil < cylscan.WARM_OIL_C or not run.named):
            continue
        evals = sorted((t, c, v) for c in CYL for t, v in ev[c] if t0 <= t <= t1)
        pieces = []
        a = 0
        while t0 + 60.0 * (a + TRIM_PIECE_MIN) <= t1:
            ta, tb = t0 + 60.0 * a, t0 + 60.0 * (a + TRIM_PIECE_MIN)
            i0, i1 = run.span(ta, tb)
            level = cylscan.deviation(run, i0, i1)
            weak, strokes = cylscan.weak(run, i0, i1)
            seen = {c: [v for t, cc, v in evals if cc == c and ta <= t < tb]
                    for c in CYL}
            if level and all(seen.values()):
                pieces.append((a, a + TRIM_PIECE_MIN, level, weak, strokes,
                               {c: sum(seen[c]) / len(seen[c]) for c in CYL}))
            a += TRIM_PIECE_MIN
        out.append({"t0": t0, "t1": t1, "base": base, "whose": whose_,
                    "evals": evals, "pieces": pieces})
    return out


def report_trim(paths, given=None, n=TRIM_EVALUATIONS, dead=TRIM_DEAD,
                reach=TRIM_REACH, signal=False, centre=None, carry=False,
                out=sys.stdout, target=None, double=None):
    """Prints the replay stop by stop and its sum; with `signal` the
    ECU's roughness beside the mark's level piece by piece and the line
    between them in place of the replay. `centre`: every stop read as if
    on these four -- held ("fixed") and trimmed within the reach of them
    -- whatever it was driven on; `carry`: each stop begins on the four
    the stop before ended on (what a trim that keeps its bytes would
    do), the stops in the order given. `target`: a target of each
    cylinder's own (`trim_step`), as an image with one would trim;
    `double`: a step of two from so many units on (`trim_far`)."""
    table = load_stops()
    model = fit(table)
    four = lambda v, fmt: " ".join(format(v[c], fmt) for c in SHOWN)  # noqa: E731
    spread = lambda v: max(v.values()) - min(v.values())           # noqa: E731
    points, sums, learnt = [], [0.0] * 6, None
    count = 0
    by = [{c: 0.0 for c in CYL} for _ in range(4)]     # strokes; weak: driven, held, trimmed
    for path in paths:
        name = _cap_of(path)
        stops = trim_stops(path, given, table)
        if not stops:
            print(f"{name}: no warm standing stop of {TRIM_PIECE_MIN} minutes "
                  "that the mark names", file=out)
        for s in stops:
            base = s["base"]
            head = (f"{name}: the stop at {s['t0']:.0f} s, "
                    f"{(s['t1'] - s['t0']) / 60.0:.1f} min, on "
                    + " / ".join(str(base[c]) for c in SHOWN)
                    + f" ({s['whose']})")
            for a, b, level, weak, strokes, rough in s["pieces"]:
                mean = sum(rough.values()) / 4.0
                points += [(c, rough[c] - mean, level[c]) for c in CYL]
            if signal:
                print(head, file=out)
                for a, b, level, weak, strokes, rough in s["pieces"]:
                    print(f"    {a:2d}-{b:<2d} min  level {four(level, '+5.1f')}"
                          f"  | the ECU's roughness {four(rough, '+5.2f')}",
                          file=out)
                continue
            mid = centre or base
            first = learnt if carry and learnt else mid
            track = trim_replay(s["evals"], base, model["slope"], n, dead,
                                reach, start=first, centre=mid, target=target, double=double)
            learnt = {c: base[c] + track[-1][1][c] for c in CYL}
            held = {c: mid[c] - base[c] for c in CYL}
            print(head + f" -- from {' / '.join(str(first[c]) for c in SHOWN)}"
                  f" {len(track) - 1} steps, ends at "
                  + " / ".join(str(learnt[c]) for c in SHOWN), file=out)
            for a, b, level, weak, strokes, rough in s["pieces"]:
                at = trim_mean(track, s["t0"] + 60.0 * a, s["t0"] + 60.0 * b)
                fixed, w_fixed = trim_moved(level, weak, held, model)
                new, fewer = trim_moved(level, weak, at, model)
                strokes_ = sum(strokes.values())
                w0, w1, w2 = (1000.0 * sum(w.values()) / strokes_
                              for w in (weak, w_fixed, fewer))
                for c in CYL:
                    for k, v in enumerate((strokes, weak, w_fixed, fewer)):
                        by[k][c] += v[c]
                line = (f"    {a:2d}-{b:<2d} min  as driven "
                        f"{four(level, '+5.1f')}  spread {spread(level):4.1f}"
                        f"  weak {w0:4.1f}")
                if centre:
                    line += (f"  | held {four(fixed, '+5.1f')}  spread "
                             f"{spread(fixed):4.1f}  weak {w1:4.1f}")
                print(line + f"  | trimmed {four(new, '+5.1f')}  spread "
                      f"{spread(new):4.1f}  weak {w2:4.1f}  | bytes "
                      + " ".join(f"{base[c] + at[c]:5.1f}" for c in SHOWN),
                      file=out)
                for i, v in enumerate((spread(level), spread(fixed), spread(new),
                                       w0, w1, w2)):
                    sums[i] += v
                count += 1
    if signal:
        k, own, sd = trim_signal(points)
        print(f"the ECU's roughness as a level, {len(points) // 4} pieces of "
              f"{TRIM_PIECE_MIN} minutes: level by the mark = {k:+.2f} x (the "
              "cylinder's mean roughness less the four's) "
              + ", ".join(f"{c} {own[c]:+.2f}" for c in SHOWN)
              + f"; a piece +-{sd:.2f} points off its line", file=out)
        return 0
    if count:
        m = count
        print(f"{m} pieces of {TRIM_PIECE_MIN} minutes: the four's spread "
              f"(the highest level less the lowest) {sums[0] / m:.1f} points "
              "as driven, "
              + (f"{sums[1] / m:.1f} held on "
                 f"{' / '.join(str(centre[c]) for c in SHOWN)}, " if centre else "")
              + f"{sums[2] / m:.1f} trimmed; weak strokes a thousand "
              f"{sums[3] / m:.1f}, "
              + (f"{sums[4] / m:.1f}, " if centre else "")
              + f"{sums[5] / m:.1f}", file=out)
        per = lambda k: " / ".join(                                 # noqa: E731
            f"{1000.0 * by[k][c] / by[0][c]:.1f}" for c in SHOWN)
        print("  weak strokes a thousand of each cylinder's own, 1 / 2 / 3 / 4: "
              f"{per(1)} as driven, "
              + (f"{per(2)} held, " if centre else "") + f"{per(3)} trimmed",
              file=out)
    more = "" if double is None else "".join(
        f", {w} from {f:g}" for w, f in zip(("two", "three"), sorted(
            [double] if isinstance(double, (int, float)) else double)))
    print(f"  the rule: every {n} evaluations of each cylinder one step from "
          f"the smoothest to the roughest when they stand {dead:g} apart{more}, "
          f"within {reach} steps of "
          + ("the centre's bytes" if centre else "the stop's own bytes")
          + f" and {LOWEST}-{HIGHEST}, an evaluation counting {TRIM_CLIP:g} "
          "at most; "
          + ("each cylinder read less its target ("
             + ", ".join(f"{c}: {target.get(c, 0.0):+.2f}" for c in SHOWN)
             + "); " if target else "")
          + ("each stop begins on what the one before ended on; " if carry else
             "each stop begins on the centre's; " if centre else "")
          + "levels and bytes by cylinder, 1 2 3 4", file=out)
    print("  a replay on the fit's line (`model`), not the engine: a step "
          "is taken to move its cylinder as the stops so far say, at once; "
          f"the roughness read as {ROUGH_POINTS:g} points of level a unit "
          "(`trim --signal`)", file=out)
    return 0


# --- making a recipe --------------------------------------------------------------

def parse_idle(specs, base):
    """{cylinder: byte} from `C=V`: V a byte, or +N / -N steps from BASE's."""
    out = {}
    for spec in specs:
        m = re.fullmatch(r"([1-4])=([+-]?)(\d+)", spec)
        if not m:
            raise ValueError(f"{spec!r}: write C=BYTE, C=+N or C=-N "
                             "(C a cylinder, 128 = 1.0)")
        c, sign, n = int(m.group(1)), m.group(2), int(m.group(3))
        if c in out:
            raise ValueError(f"cylinder {c} given twice")
        out[c] = base[c] + (n if sign == "+" else -n) if sign else n
    return out


def parse_share(text):
    if text is None:
        return None
    if text == "none":
        return set()
    if not re.fullmatch(r"[1-4](,[1-4])*", text):
        raise ValueError(f"--share {text!r}: cylinders joined by commas, "
                         "or none")
    return {int(c) for c in text.split(",")}


def parse_cells(specs):
    out = {}
    for spec in specs:
        m = re.fullmatch(r"([1-4]):(\d+):(\d+)=(\d+)", spec)
        if not m:
            raise ValueError(f"{spec!r}: write C:RPM:LOAD=BYTE")
        c, rpm, load, v = map(int, m.groups())
        if rpm not in RPM or load not in LOAD:
            raise ValueError(
                f"{spec!r}: the maps' rows are {', '.join(map(str, RPM))} "
                f"rpm, their columns load {', '.join(map(str, LOAD))}")
        out[(c, rpm, load)] = v
    return out


def parse_target(specs):
    """--trim-target's C=UNITS as {cylinder: units}."""
    out = {}
    for spec in specs:
        m = re.fullmatch(r"([1-4])=([+-]?\d+(?:\.\d+)?)", spec)
        if not m or int(m.group(1)) in out:
            raise ValueError(f"{spec!r}: a target is C=UNITS, a cylinder once "
                             "(1=-0.3)")
        out[int(m.group(1))] = float(m.group(2))
    return out


def make(orig, name, base, maps, why="", beyond=False, select=False,
         save=None, probe=False, trim=None, target=None):
    """(entry for cyl_recipes.json, the built image) for BASE with the
    four maps; refuses a name taken, maps that are BASE's own, a cell out
    of bounds and an image `m59img.verify()` does not pass. `select`: a
    `...-tel5` image, its four idle bytes chosen over CAN before the start
    (the name ends in -tel5, BASE in -tel4 or -tel5; maps that are BASE's
    own are then allowed when BASE has no selection). `save`: a
    `...-tel6` image of this release (1-255, no other recipe's), the four
    chosen over CAN and saved in the ECU's kept memory (the name ends in
    -tel6, BASE in -tel4 or -tel6; maps that are BASE's own are allowed
    when BASE is -tel4). `probe`, beside `save`: a `...-tel7` image, that
    one with the front probe's frame 0x6B3 (the name ends in -tel7, BASE
    in -tel4, -tel6 or -tel7; maps that are BASE's own are allowed when
    BASE is not -tel7). `trim`, beside both: a `...-tel8` image, whose
    ECU trims the idle's four itself -- (the highest road speed in km/h,
    0 for standing alone; the highest engine speed in rpm; the least
    coolant in C or None) an evaluation is summed at (the name ends in
    -tel8, BASE in -tel4, -tel6, -tel7 or -tel8; maps that are BASE's
    own are allowed when BASE is not -tel8). `target`, beside `trim`:
    {cylinder: units} -- the mean roughness the trim leaves each
    cylinder at, less the others' (`m59tel.target_data`; maps that are
    BASE's own are allowed when BASE's targets are others or none)."""
    if not NAME.match(name):
        raise ValueError(f"{name!r}: a name is lower-case words and figures "
                         "joined by hyphens")
    if name in m59img.RECIPES:
        raise ValueError(f"{name!r} is a recipe already")
    if base not in m59img.RECIPES:
        raise ValueError(f"no recipe {base!r}")
    tail = re.search(r"-tel\d*\Z", base)
    was_save = m59img.RECIPES[base].get("fuelsave")
    was_select = bool(m59img.RECIPES[base].get("fuelsel")) and was_save is None
    was_probe = bool(m59img.RECIPES[base].get("probe"))
    was_trim = m59img.RECIPES[base].get("trim")
    if trim is not None and not probe:
        raise ValueError("--trim stands beside --save RELEASE --probe: a "
                         "...-tel8 image is a ...-tel7 one that trims")
    if was_trim is not None and trim is None:
        raise ValueError(f"{base} trims its idle bytes: so must {name!r} "
                         "(--trim)")
    was_target = m59img.RECIPES[base].get("target")
    if target is not None:
        if trim is None:
            raise ValueError("--trim-target stands beside --trim: the trim's own")
        target = {int(c): float(u) for c, u in sorted(target.items())}
        m59tel.target_data(target)          # refuses a fifth cylinder, targets too far apart
    if was_target is not None and target is None:
        raise ValueError(f"{base} trims to a target of each cylinder's own: "
                         f"so must {name!r} (--trim-target)")
    if probe and save is None:
        raise ValueError("--probe stands beside --save RELEASE: a ...-tel7 "
                         "image is a ...-tel6 one with the probe's frame")
    if was_probe and not probe:
        raise ValueError(f"{base} sends the front probe's frame: so must "
                         f"{name!r} (--probe)")
    if select and save is not None:
        raise ValueError("--select or --save, not both")
    if was_save is not None and save is None:
        raise ValueError(f"{base} saves its idle bytes in the ECU: so must "
                         f"{name!r} (--save RELEASE)")
    if was_select and not select:
        raise ValueError(f"{base} chooses its idle bytes over CAN: so must "
                         f"{name!r} (--select)")
    if save is not None:
        bases = (("-tel4", "-tel6", "-tel7", "-tel8") if trim is not None
                 else ("-tel4", "-tel6", "-tel7") if probe else ("-tel4", "-tel6"))
        if not (tail and tail.group(0) in bases):
            raise ValueError("--save needs a BASE that sends ...-tel4's frames "
                             "(-tel4 or -tel6" + (", -tel7 or -tel8)" if trim is not None
                                                  else ", or -tel7)" if probe else ")"))
        ending = "-tel8" if trim is not None else "-tel7" if probe else "-tel6"
        if not name.endswith(ending):
            raise ValueError(f"{name!r}: a recipe with --save"
                             f"{' --probe' if probe else ''}"
                             f"{' --trim' if trim is not None else ''} ends in {ending} "
                             "(the routines know an image's frames by its "
                             "name's ending)")
    elif select:
        if not (tail and tail.group(0) in ("-tel4", "-tel5")):
            raise ValueError("--select needs a BASE that sends ...-tel4's frames")
        if not name.endswith("-tel5"):
            raise ValueError(f"{name!r}: a recipe with --select ends in -tel5 "
                             "(the routines know an image's frames by its "
                             "name's ending)")
    elif tail and not name.endswith(tail.group(0)):
        raise ValueError(
            f"{base} ends in {tail.group(0)} and {name!r} does not: the "
            "routines know an image's frames by its name's ending")
    base_img = m59img.shaped(orig, base)[0]
    if (patched(base_img) and maps_of(base_img) == maps and select == was_select
            and (save is None) == (was_save is None) and probe == was_probe
            and (trim is None) == (was_trim is None) and target == was_target):
        raise ValueError(f"these are {base}'s own maps")
    for c in CYL:
        for rpm, row in zip(RPM, maps[c]):
            for load, v in zip(LOAD, row):
                if not beyond and not LOWEST <= v <= HIGHEST:
                    raise ValueError(
                        f"cylinder {c}, {rpm} rpm, load {load}: {v} "
                        f"({STEP_PCT * (v - ONE):+.1f} %) -- under {LOWEST} "
                        f"or over {HIGHEST} needs --beyond")
    entry = {"from": base}
    if select:
        entry["select"] = True
    if save is not None:
        entry["save"] = save
    if probe:
        entry["probe"] = True
    if trim is not None:
        entry["trim"] = dict(zip(("speed", "rpm", "coolant"), trim))
    if target is not None:
        entry["target"] = {str(c): u for c, u in target.items()}
    if why:
        entry["why"] = why
    entry["maps"] = {str(c): [list(r) for r in maps[c]] for c in CYL}
    m59img.RECIPES[name] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
    try:
        img, _ = m59img.shaped(orig, name)
        bad = m59img.verify(orig, img, 0, recipe=name)
    finally:
        del m59img.RECIPES[name]
    if bad:
        raise ValueError("the built image fails verify(): " + "; ".join(bad))
    if maps_of(img) != maps:
        raise ValueError("the built image does not read back as these maps")
    return entry, img


def dumps(data):
    """cyl_recipes.json's text: a row of a map on one line."""
    out = []
    for name, entry in data.items():
        lines = [f'    "from": {json.dumps(entry["from"])}']
        if entry.get("select"):
            lines.append('    "select": true')
        if entry.get("save") is not None:
            lines.append(f'    "save": {json.dumps(entry["save"])}')
        if entry.get("probe"):
            lines.append('    "probe": true')
        if entry.get("trim") is not None:
            lines.append(f'    "trim": {json.dumps(entry["trim"])}')
        if entry.get("target") is not None:
            lines.append(f'    "target": {json.dumps(entry["target"])}')
        if entry.get("why"):
            lines.append(f'    "why": {json.dumps(entry["why"])}')
        blocks = []
        for c, rows in entry["maps"].items():
            body = ",\n".join(f"        {json.dumps(r)}" for r in rows)
            blocks.append(f"      {json.dumps(c)}: [\n{body}\n      ]")
        lines.append('    "maps": {\n' + ",\n".join(blocks) + "\n    }")
        out.append(f"  {json.dumps(name)}: {{\n" + ",\n".join(lines) + "\n  }")
    text = "{\n" + ",\n".join(out) + "\n}\n"
    return text if json.loads(text) == data else json.dumps(data, indent=2) + "\n"


def store(name, entry, path=None):
    """Adds the recipe to cyl_recipes.json and to `m59img.RECIPES`."""
    path = path or m59img.CYL_RECIPES
    data = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    if name in data or name in m59img.RECIPES:
        raise ValueError(f"{name!r} is a recipe already")
    m59img.RECIPES[name] = m59img.cylfuel_recipe(entry, m59img.RECIPES)
    data[name] = entry
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(dumps(data))


# --- reports ----------------------------------------------------------------------

def _pct(v, digits=1):
    """A signed figure, never a negative nothing."""
    return f"{round(v, digits) + 0.0:+.{digits}f}"


def _row(label, values, fmt):
    return f"    {label:<24s}" + "".join(f"{fmt(values[c]):>13s}" for c in SHOWN)


def report_idle(idle, out=sys.stdout, title="at the warm idle"):
    fuel = after_loop(idle)
    p14, p23 = pairs(fuel)
    print(f"  {title} (800 rpm, the load under the first column):", file=out)
    print(_row("cylinder", {c: c for c in CYL}, str), file=out)
    print(_row("byte (128 = 1.0)", idle, str), file=out)
    print(_row("factor", idle, lambda v: f"{STEP_PCT * (v - ONE):+.1f} %"),
          file=out)
    print(_row("after the lambda loop", fuel, lambda v: f"{_pct(v)} %"),
          file=out)
    print(f"    the pairs after the loop: 1/4 {_pct(p14)} %, 2/3 {_pct(p23)} %",
          file=out)


def report_maps(maps, against=None, out=sys.stdout):
    for c in SHOWN:
        print(f"  cylinder {c}:", file=out)
        print("      rpm " + "".join(f"{x:>6d}" for x in LOAD), file=out)
        for i, rpm in enumerate(RPM):
            cells = ""
            for j, v in enumerate(maps[c][i]):
                star = "*" if against and against[c][i][j] != v else ""
                cells += f"{str(v) + star:>6s}"
            print(f"    {rpm:5d} {cells}", file=out)


def report_model(model, stops, out=sys.stdout):
    print(f"the fit on {model['stops']} warm stops "
          f"(captures {stops[0]['cap']} to {stops[-1]['cap']}; "
          f"{os.path.basename(MODEL_CSV)}):", file=out)
    print(_row("cylinder", {c: c for c in CYL}, str), file=out)
    print(_row("level a % of fuel",
               {c: (model["slope"][c], model["slope_se"][c]) for c in CYL},
               lambda v: f"{v[0]:+.2f} ±{v[1]:.2f}"), file=out)
    print(_row("its own level, %", model["own"], lambda v: f"{v:+.1f}"),
          file=out)
    print(_row("a stop off the line", model["level_sd"],
               lambda v: f"±{v:.1f}"), file=out)
    print(_row("weak strokes a % of fuel", model["fall"],
               lambda v: f"{100.0 * (math.exp(-v) - 1.0):+.0f} %"), file=out)
    print(_row("  within its error",
               {c: (model["fall"][c], model["fall_se"][c]) for c in CYL},
               lambda v: f"{100.0 * (math.exp(-v[0] - v[1]) - 1.0):+.0f}"
                         f"…{100.0 * (math.exp(-v[0] + v[1]) - 1.0):+.0f} %"),
          file=out)
    print(_row("a stop off that line", model["rate_sd"],
               lambda v: f"×÷{math.exp(v):.2f}"), file=out)
    print(_row("fuel the stops hold, %", model["span"],
               lambda v: f"{v[0]:+.1f}…{v[1]:+.1f}"), file=out)
    want = level_wish(model)
    print(_row("fuel that levels them, %", want, lambda v: f"{v:+.1f}"),
          file=out)
    print("  (level: per cent of a stroke's work over the four's mean, "
          "tools/cylscan.py; fuel: per cent over the four's mean, after the "
          "lambda loop; ± a figure's standard error; the last row is the "
          "fuel at which the line puts all four level)", file=out)


def level_wish(model):
    """The fuel after the loop at which the fit's line has the four level."""
    inv = {c: 1.0 / model["slope"][c] for c in CYL}
    k = sum(model["own"][c] * inv[c] for c in CYL) / sum(inv.values())
    return {c: (k - model["own"][c]) * inv[c] for c in CYL}


def report_prediction(model, stops, base, new, base_name, out=sys.stdout):
    p = predict(model, stops, base, new)
    fb, fn = after_loop(base), after_loop(new)
    if p["from"] == "stops":
        print(f"  read from the {p['n']} stops on {base_name}'s four bytes, "
              "moved by the fit's slopes:", file=out)
    else:
        print(f"  too few stops on {base_name}'s four bytes: read off the "
              "fit's line:", file=out)
    print(_row("cylinder", {c: c for c in CYL}, str), file=out)
    print(_row("byte", {c: f"{base[c]}>{new[c]}" for c in CYL}, str), file=out)
    print(_row("fuel after the loop, %",
               {c: f"{fb[c]:+.1f}>{fn[c]:+.1f}" for c in CYL}, str), file=out)
    print(_row("level, %", {c: f"{p['base_level'][c]:+.1f}>{p['level'][c]:+.1f}"
                            for c in CYL}, str), file=out)
    print(_row("  a stop's spread", model["level_sd"], lambda v: f"±{v:.1f}"),
          file=out)
    print(_row("weak strokes a 1000",
               {c: f"{p['base_rate'][c]:.1f}>{p['rate'][c]:.1f}" for c in CYL},
               str), file=out)
    print(_row("  a stop's spread", model["rate_sd"],
               lambda v: f"×÷{math.exp(v):.2f}"), file=out)
    b4, n4 = (sum(v.values()) / 4.0 for v in (p["base_rate"], p["rate"]))
    print(f"    over the four: {b4:.2f} > {n4:.2f} weak strokes a thousand "
          f"({100.0 * (n4 / b4 - 1.0):+.0f} %); the largest level "
          f"{max(abs(v) for v in p['base_level'].values()):.1f} > "
          f"{max(abs(v) for v in p['level'].values()):.1f} %", file=out)
    for line in odd(model, base, new):
        print(f"  note: {line}", file=out)
    return p


def whose(path, img):
    digest = hashlib.sha256(img).hexdigest()
    if digest == m59img.ORIGINAL_SHA256:
        return "the original"
    return f"{os.path.basename(path)}, not the original (sha256 {digest[:12]}...)"


# --- the desk checks --------------------------------------------------------------

def check_code(out=sys.stdout):
    """The patch as instructions, and one pass through it at the desk on
    a made-up set of maps with the lookup stood in for."""
    print(f"the loop, {len(patch())} bytes at 0x{m59img.CYL_FUEL_AT:05X} "
          "(the branch the factory's one lookup stood in):", file=out)
    print(listing(), file=out)
    img = bytearray(m59img.SIZE)
    a = m59img.CYL_FUEL_AT
    img[a:a + len(m59img.CYL_FUEL_PATCH)] = patch()
    head = (bytes([164, len(RPM)])
            + bytes(_steps([r // m59img.RPM_PER_UNIT for r in RPM]))
            + bytes([166, len(LOAD)]) + bytes(_steps(list(LOAD))))
    for i, c in enumerate(CYL):
        o = m59img.CYL_FUEL_MAPS[c]
        img[m59img.CYL_FUEL_PTRS + 2 * i:m59img.CYL_FUEL_PTRS + 2 * i + 2] = \
            o.to_bytes(2, "little")
        img[o:o + len(head)] = head
        img[o + len(head):o + len(head) + 48] = bytes([ONE + c] * 48)
    got = run_site(bytes(img), 20, 30, lookup=table_lookup)
    want = tuple(ONE + c for c in CYL)
    print(f"desk run, the lookup stood in for: the four cells {got}"
          f"{' -- each cylinder its own map' if got == want else ' -- WRONG'}",
          file=out)
    return got == want


#: The states `check_select` runs a `select` recipe's image in: (what, the
#: four bytes or how they are made of the maps' own, active, rejected,
#: what the sum byte is less its right value, the four the result must
#: be the maps' with).
def _select_states(own):
    lo, hi = m59tel.FUEL_LOW, m59tel.FUEL_HIGH
    moved = tuple(min(hi, max(lo, v + d)) for v, d in zip(own, (4, -4, 6, -6)))
    ends = (lo, hi, lo, hi)
    return (
        ("object 13 reads nought (no state)", None, None, None, 0, own),
        ("the image's own four, not active", own, False, False, 0, own),
        ("the image's own four, active", own, True, False, 0, own),
        (f"four others, active ({' '.join(map(str, moved))})", moved, True, False, 0, moved),
        (f"the range's ends, active ({' '.join(map(str, ends))})", ends, True, False, 0, ends),
        ("four others, active, the last request refused", moved, True, True, 0, moved),
        ("four others, not active", moved, False, False, 0, own),
        ("four others, active, the sum one off", moved, True, False, 1, own),
        (f"active, a byte at {hi + 1}", (hi + 1,) + own[1:], True, False, 0, own),
        (f"active, a byte at {lo - 1}", own[:3] + (lo - 1,), True, False, 0, own),
    )


#: The states a `save` recipe's image (`...-tel6`) is run in: (what, object
#: 13's eight bytes or None, the four the result must be the maps' with).
#: The wrapper takes the four of a TEMP or SAVED status alone, whatever its
#: lock, its refused bit and its release, each byte within the range; it
#: reads no CRC (object 13 is the ECU's own RAM, written by its own code).
def _save_states(own, trim=False):
    """`trim`: a `...-tel8` image's -- the ECU's own source (IMAGE)
    carries the four the trim has reached, and the wrapper takes them."""
    lo, hi = m59tel.FUEL_LOW, m59tel.FUEL_HIGH
    moved = tuple(min(hi, max(lo, v + d)) for v, d in zip(own, (4, -4, 6, -6)))
    ends = (lo, hi, lo, hi)
    s6 = m59tel.state6
    temp, saved = m59tel.SRC_TEMP, m59tel.SRC_SAVED
    crc_off = bytearray(s6(moved, temp))
    crc_off[7] ^= 1
    m = " ".join(map(str, moved))
    return (
        ("object 13 reads nought (no state)", None, own),
        ("IMAGE, the image's own four", s6(own), own),
        (f"IMAGE, four others ({m})" + (": the trim's" if trim else ""), s6(moved),
         moved if trim else own),
        ("TEMP, the image's own four", s6(own, temp), own),
        (f"TEMP, four others ({m})", s6(moved, temp), moved),
        (f"SAVED, four others ({m})", s6(moved, saved), moved),
        (f"TEMP, the range's ends ({' '.join(map(str, ends))})", s6(ends, temp), ends),
        ("SAVED, four others, locked", s6(moved, saved, locked=True), moved),
        ("TEMP, four others, the last request refused",
         s6(moved, temp, rejected=True), moved),
        ("TEMP, four others, another release", s6(moved, temp, release=7), moved),
        ("TEMP, four others, the CRC one off (the wrapper reads none)",
         bytes(crc_off), moved),
        ("FALLBACK, four others", s6(moved, m59tel.SRC_FALLBACK), own),
        ("format 5's status, active, four others",
         m59tel.state3(moved, True, 7, 7), own),
        (f"TEMP, a byte at {hi + 1}", s6((hi + 1,) + own[1:], temp), own),
        (f"SAVED, a byte at {lo - 1}", s6(own[:3] + (lo - 1,), saved), own),
    ) + (((f"IMAGE, the range's ends ({' '.join(map(str, ends))})", s6(ends), ends),
          ("IMAGE, four others, locked", s6(moved, locked=True), moved),
          (f"IMAGE, a byte at {hi + 1}", s6((hi + 1,) + own[1:]), own),
          (f"IMAGE, a byte at {lo - 1}", s6(own[:3] + (lo - 1,)), own))
         if trim else ())


def check_select(orig, recipe, out=sys.stdout, every=1, against=None,
                 lookup=None):
    """A `select` recipe's image (`...-tel5`), or a `save` recipe's
    (`...-tel6`, and `...-tel8`, whose wrapper takes the ECU's own
    source's four too; in `_save_states`), at the desk, the ECU's own
    lookup run by the interpreter through the wrapper in bank 7
    (`m59tel.build_wrap`): in each of `_select_states` the four bytes at
    every engine speed and load (`every`: a step through the axes'
    inputs) against `ecu_lookup` on the recipe's maps with the rows of
    800 and 1,000 rpm holding the four the state should give -- the
    image's own unless a request was accepted. `against`: a recipe
    without the selection and with the same maps (the image in the car);
    in each state that should give the maps' own four, its four bytes by
    the ECU's lookup as well, and in each that should give four others,
    the bytes of its image with those four written into its maps' rows
    of 800 and 1,000 rpm -- the image a write of them would make. `lookup`: a stand-in for the ECU's routine
    (`table_word`), for an image that holds none. Returns whether all
    held."""
    if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        raise ValueError("not the original image (SHA-256 differs)")
    img = m59img.shaped(orig, recipe)[0]
    maps = maps_of(img)
    own = tuple(idle_bytes(maps)[c] for c in CYL)
    rs, cs = (_steps([r // m59img.RPM_PER_UNIT for r in RPM]), _steps(list(LOAD)))
    grid = [(x, y) for x in range(0, 256, every) for y in range(0, 256, every)]
    ok = True
    ref = None
    if against:
        ref = m59img.shaped(orig, against)[0]
        if selects(ref) or maps_of(ref) != maps:
            raise ValueError(f"{against} is not the same maps without the selection")
    six = m59img.RECIPES[recipe].get("fuelsave") is not None
    eight = m59img.RECIPES[recipe].get("trim") is not None
    if six != saves(img) or eight != trims(img):
        raise ValueError(f"{recipe}'s wrapper is not its recipe's")
    print(f"{recipe}: the idle's four bytes chosen over CAN"
          f"{' and saved in the ECU' if six else ''}"
          f"{', or trimmed by it' if eight else ''}, at the desk "
          f"({len(grid)} engine speeds and loads in each state; the maps' "
          f"own {' '.join(str(v) for _, v in sorted(zip(CYL, own)))} on cylinders 1 2 3 4):", file=out)
    if six:
        states = _save_states(own, eight)
    else:
        states = []
        for what, four, active, rejected, off, expect in _select_states(own):
            state = None
            if four is not None:
                state = bytearray(m59tel.state3(four, active, 7, 7, rejected))
                state[7] = (state[7] + off) & 0xFF
            states.append((what, state, expect))
    for what, state, expect in states:
        want = {c: tuple(((v,) * len(r)) if i < 2 else r
                         for i, r in enumerate(maps[c]))
                for c, v in zip(CYL, expect)}
        bad = 0
        flashed = None
        if ref is not None and expect != own:
            flashed = bytearray(ref)
            for c, v in zip(CYL, expect):
                at = m59img.CYL_FUEL_MAPS[c] + m59img.CYL_FUEL_HEAD
                flashed[at:at + 2 * len(LOAD)] = bytes([v] * (2 * len(LOAD)))
            flashed = bytes(flashed)
        try:
            for x, y in grid:
                got = run_site(img, x, y, state=state, lookup=lookup)
                if got != tuple(ecu_lookup(rs, cs, want[c], x, y) for c in CYL):
                    bad += 1
                elif ref is not None and got != run_site(
                        ref if flashed is None else flashed, x, y, lookup=lookup):
                    bad += 1
        except (NotImplementedError, RuntimeError, IndexError) as e:
            raise ValueError(f"the wrapper did not run at the desk: {e}") from None
        ok &= bad == 0
        print(f"  {'ok' if not bad else 'WRONG':5s}  {what}: "
              + ("every one as the maps with "
                 + ("these four" + (f", and as {against} with them written"
                                    if ref is not None else "")
                    if expect != own else "their own four"
                    + (f", and as {against}" if ref is not None else ""))
                 if not bad else f"{bad} differ"), file=out)
    return ok


def check_image(orig, recipe=None, out=sys.stdout, every=1):
    """With the original image: the ECU's own lookup run by the
    interpreter. (1) `ecu_lookup` against the routine on the factory
    map; (2) a twin of the factory's path -- the four maps `by_mask`
    makes of the factory's own mask and map -- against the factory's
    code; (3) with a recipe, its four bytes against its maps. Each at
    every engine speed and load (`every`: a step through the axes'
    inputs, for a test). Returns whether all held."""
    if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        raise ValueError("not the original image (SHA-256 differs)")
    a = m59img.CYL_FUEL_AT
    if bytes(orig[a:a + len(m59img.CYL_FUEL_OLD)]) != m59img.CYL_FUEL_OLD:
        raise ValueError("the factory's lookup is not where the patch goes")
    try:
        return _check_image(orig, recipe, out, every)
    except (NotImplementedError, RuntimeError, IndexError) as e:
        raise ValueError(f"the factor's code did not run at the desk: {e}") \
            from None


def _check_image(orig, recipe, out, every):
    a = m59img.CYL_FUEL_AT
    fac = factory(orig)
    grid = [(x, y) for x in range(0, 256, every) for y in range(0, 256, every)]
    rs, cs = (_steps([r // m59img.RPM_PER_UNIT for r in RPM]),
              _steps(list(LOAD)))
    ok = True
    # (2) and (1): the twin's image, and the factory's code as it stands
    twin = by_mask(orig[m59img.CYL_MASK], fac)
    img = bytearray(orig)
    img[a:a + len(m59img.CYL_FUEL_PATCH)] = patch()
    for addr, b in m59img.cylfuel_bytes(orig, twin).items():
        img[addr] = b
    img = bytes(img)
    port = same = within = 0
    worst = 0
    for x, y in grid:
        old = run_site(orig, x, y)
        new = run_site(img, x, y)
        raw = ecu_lookup(rs, cs, fac, x, y)
        port += old == tuple(even(raw) if orig[m59img.CYL_MASK] >> i & 1
                             else ONE for i in range(4))
        same += old == new
        gap = max(abs(p - q) for p, q in zip(old, new))
        within += gap <= 1
        worst = max(worst, gap)
    n = len(grid)
    print(f"on the ECU's own lookup, {n} points of engine speed and load:",
          file=out)
    print(f"  the factory's code as `ecu_lookup` and `by_mask` reckon it: "
          f"{port} of {n}", file=out)
    print(f"  the factory's mask and map as four maps, against the "
          f"factory's code: the same four bytes at {same} of {n}, one "
          f"byte apart at the most at {within} (the most apart {worst}: "
          "between two cells the old path made the result even, a map is "
          "made even cell by cell)", file=out)
    ok &= port == n and within == n
    off = run_site(img, 20, 30, running=False), run_site(orig, 20, 30, running=False)
    print(f"  the factor off (the two bits the other way): {off[0]} with "
          f"the patch, {off[1]} without", file=out)
    ok &= off[0] == off[1] == (ONE,) * 4
    if recipe:
        built = m59img.shaped(orig, recipe)[0]
        if not patched(built):
            raise ValueError(f"{recipe} holds no map for each cylinder")
        maps = maps_of(built)
        hit = sum(run_site(built, x, y)
                  == tuple(ecu_lookup(rs, cs, maps[c], x, y) for c in CYL)
                  for x, y in grid)
        print(f"  {recipe}: the four bytes are its four maps' at {hit} of "
              f"{n}", file=out)
        ok &= hit == n
    return ok


# --- the command line -------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="The engine ECU's fuel factor, a map for each cylinder: "
                    "show it, set it cylinder by cylinder, read ahead what "
                    "the idle does with it.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show", help="each cylinder's factor at the idle")
    s.add_argument("orig", metavar="FILE")
    s.add_argument("--recipe")
    s.add_argument("--maps", action="store_true", help="the four whole maps")
    s = sub.add_parser("code", help="the patch as instructions, its desk run")
    s.add_argument("--image", metavar="ORIG",
                   help="run it on the ECU's own lookup, against the "
                        "factory's code")
    s.add_argument("--recipe", help="with --image: a recipe's bytes "
                                    "against its maps (a `select` or `save` "
                                    "one's in every state of its object 13 "
                                    "as well)")
    s.add_argument("--against", metavar="NAME",
                   help="with a `select` or `save` recipe: the same maps "
                        "without the selection, whose bytes it must give "
                        "unless a request was accepted")
    sub.add_parser("model", help="the fit of the stops so far")
    s = sub.add_parser("predict", help="what the stops expect of a set of bytes")
    s.add_argument("--from", dest="base", metavar="BASE")
    s.add_argument("--recipe")
    s.add_argument("--idle", nargs="+", default=[], metavar="C=V")
    s = sub.add_parser("suggest", help="the sets near BASE the fit likes best")
    s.add_argument("--from", dest="base", metavar="BASE")
    s.add_argument("--steps", type=int, default=2,
                   help="how far from BASE's byte, each cylinder (default 2)")
    s.add_argument("--level", type=float, default=2.0, metavar="PCT",
                   help="the largest level a set may be expected to leave "
                        "(default 2.0)")
    s.add_argument("--top", type=int, default=8)
    s = sub.add_parser("recipe", help="a new recipe: BASE with a map for "
                                      "each cylinder")
    s.add_argument("name")
    s.add_argument("orig")
    s.add_argument("--from", dest="base", required=True, metavar="BASE")
    s.add_argument("--idle", nargs="+", default=[], metavar="C=V",
                   help="a cylinder's byte at the idle: a byte, +N or -N "
                        "steps from BASE's")
    s.add_argument("--share", metavar="C,C",
                   help="the cylinders that take the factory map's rows "
                        "from 1,480 rpm, or none (default: as BASE)")
    s.add_argument("--set", nargs="+", default=[], metavar="C:RPM:LOAD=V",
                   help="single cells")
    s.add_argument("--why", default="", help="a line kept with the recipe")
    s.add_argument("--beyond", action="store_true",
                   help=f"allow a cell under {LOWEST} or over {HIGHEST}")
    s.add_argument("--select", action="store_true",
                   help="a ...-tel5 image: the four idle bytes chosen over "
                        "CAN before the start (tools/ecufuel.py), the maps' "
                        "own until then")
    s.add_argument("--save", type=int, metavar="RELEASE",
                   help="a ...-tel6 image of this release (1-255, no other "
                        "recipe's): the four idle bytes chosen over CAN "
                        "before the start and saved in the ECU's kept "
                        "memory (tools/ecufuel.py), the maps' own until "
                        "then")
    s.add_argument("--probe", action="store_true",
                   help="beside --save: a ...-tel7 image, that one with the "
                        "front probe at every conversion on 0x6B3 (the "
                        "engine running; tools/ecuframe.py --probe)")
    s.add_argument("--trim", action="store_true",
                   help="beside --save --probe: a ...-tel8 image, whose ECU "
                        "trims the idle's four itself from each cylinder's "
                        "roughness (README, *The idle's bytes trimmed by "
                        "the ECU*)")
    s.add_argument("--trim-speed", type=float, default=0.0, metavar="KMH",
                   help="with --trim: the highest road speed an evaluation "
                        "is summed at (default 0: standing alone)")
    s.add_argument("--trim-rpm", type=int, default=1200, metavar="RPM",
                   help="with --trim: the highest engine speed (default 1200)")
    s.add_argument("--trim-coolant", type=float, metavar="C",
                   help="with --trim: the least coolant (default: any)")
    s.add_argument("--trim-target", nargs="+", default=[], metavar="C=UNITS",
                   help="with --trim: a target of each cylinder's own -- the "
                        "mean roughness the trim leaves cylinder C at, in the "
                        "ECU's units, less the others' (1=-0.3 3=-0.3: 1 and "
                        "3 fed until they stand 0.3 units under 2 and 4; a "
                        "cylinder left out stands at 0; README, *The trim's "
                        "target*)")
    s.add_argument("--write", action="store_true",
                   help="store it in cyl_recipes.json")
    s = sub.add_parser("stops", help="a capture's warm stops into the "
                                     "fit's table")
    s.add_argument("captures", nargs="+", metavar="CAPTURE")
    s.add_argument("--recipe", required=True,
                   help="the recipe the capture ran on, or `original`")
    s.add_argument("--label", metavar="NAME",
                   help="the image's name in the table, where it is not "
                        "the recipe's (an image of `m59img.py build` on "
                        "the factory's fuel)")
    s.add_argument("--write", action="store_true")
    s = sub.add_parser("trim", help="a slow trim of the idle's four by the "
                                    "ECU's own roughness, replayed over "
                                    "captures (the design of README, *The "
                                    "idle's bytes trimmed by the ECU*)")
    s.add_argument("captures", nargs="+", metavar="CAPTURE")
    s.add_argument("--bytes", nargs=4, metavar="C=V", dest="given",
                   help="the four bytes the captures' idle ran on, where "
                        "neither 0x6B2 nor the fit's table says")
    s.add_argument("--evaluations", type=int, metavar="N",
                   help="of each cylinder, a window "
                        f"(default {TRIM_EVALUATIONS})")
    s.add_argument("--dead", type=float,
                   help="the roughest less the smoothest before a step, in "
                        f"the roughness's units (default {TRIM_DEAD})")
    s.add_argument("--double", type=float, nargs="+", metavar="UNITS",
                   help="two steps at once where the two stand so far apart "
                        "(release 11's rule: 0.9; without it always one); a "
                        "second figure: three from there")
    s.add_argument("--release", type=int, metavar="N",
                   help="the rule of the image of this release whole -- its "
                        "window, dead band, further steps and reach (13: 64 "
                        "evaluations, 0.5, two from 0.9 and three from 1.3, "
                        "6); an option given beside it stands over it")
    s.add_argument("--reach", type=int,
                   help="steps a byte may leave the stop's own (default "
                        f"{TRIM_REACH})")
    s.add_argument("--signal", action="store_true",
                   help="the ECU's roughness beside the mark's level piece "
                        "by piece, and the line between them; no replay")
    s.add_argument("--centre", nargs=4, metavar="C=V",
                   help="every stop read as if on these four (an image's "
                        "own): held, and trimmed within the reach of them")
    s.add_argument("--target", nargs="+", default=[], metavar="C=UNITS",
                   help="a target of each cylinder's own, as `recipe "
                        "--trim-target` builds it into an image: the mean "
                        "roughness the rule leaves cylinder C at, less the "
                        "others' (1=-0.3 3=-0.3)")
    s.add_argument("--carry", action="store_true",
                   help="each stop begins on the four the stop before ended "
                        "on, in the order given: a trim that keeps its bytes")
    a = ap.parse_args(argv)
    try:
        return run(a)
    except BrokenPipeError:                 # `| head`
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0
    except (ValueError, OSError) as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 1


def _base(a, stops):
    """The recipe a prediction starts from: --from, or the newest stop's."""
    if a.base:
        return a.base, idle_of(a.base)
    if not stops:
        raise ValueError("no stops in the table yet: give --from BASE")
    return stops[-1]["image"], {c: stops[-1][f"f{c}"] for c in CYL}


def run(a, out=None):
    out = out or sys.stdout
    if a.cmd == "code":
        if a.against and not (a.image and a.recipe):
            raise ValueError("--against needs --image and --recipe")
        if a.recipe and not a.image:
            raise ValueError("--recipe needs --image")
        ok = check_code(out)
        if a.image:
            ok &= check_image(m59img.load(a.image), a.recipe, out)
            if a.recipe and m59img.RECIPES[a.recipe].get("fuelsel"):
                ok &= check_select(m59img.load(a.image), a.recipe, out,
                                   against=a.against)
        return 0 if ok else 1
    if a.cmd == "stops":
        if a.recipe != "original" and a.recipe not in m59img.RECIPES:
            raise ValueError(f"no recipe {a.recipe!r}")
        rows = load_stops()
        for path in a.captures:
            left = []
            new = measure(path, None if a.recipe == "original" else a.recipe, left)
            for r in new:
                r["image"] = a.label or r["image"]
            cap = new[0]["cap"] if new else _cap_of(path)
            rows = [r for r in rows if r["cap"] != cap] + new
            print(f"{os.path.basename(path)}: {len(new)} warm stops of "
                  f"{MIN_STOP_S / 60.0:.0f} minutes and more on {a.recipe}",
                  file=out)
            trimmed = m59img.RECIPES.get(a.recipe, {}).get("trim") is not None
            if new and not trimmed:
                print("  the idle's bytes it ran on: "
                      + " ".join(f"{c}={new[0][f'f{c}']}" for c in SHOWN)
                      + (" (as its 0x6B2 says)" if m59img.RECIPES.get(
                          a.recipe, {}).get("fuelsel") else ""), file=out)
            if trimmed:
                print("  the ECU trims the four: each stop cut where its 0x6B2 "
                      f"changes them, a piece of {MIN_STOP_S / 60.0:.0f} minutes "
                      "and more a row on its own four"
                      + (f"; {len(left)} shorter pieces left out, "
                         f"{sum(s for _, s in left) / 60.0:.1f} minutes"
                         if left else ""), file=out)
            for r in new:
                print(f"  {r['t0']:6d} s {r['min']:5.1f} min  "
                      + (" ".join(f"{c}={r[f'f{c}']}" for c in SHOWN) + "  "
                         if trimmed else "") + "level "
                      + " ".join(f"{c} {r[f'd{c}']:+5.1f}" for c in SHOWN)
                      + "  weak a 1000 "
                      + " ".join(f"{c} {1000.0 * r[f'w{c}'] / r['n']:4.1f}"
                                 for c in SHOWN), file=out)
        if a.write:
            save_stops(rows)
            print(f"  written to {os.path.basename(MODEL_CSV)}", file=out)
        else:
            print("  not written: --write keeps them", file=out)
        return 0
    if a.cmd == "trim":
        rule = (trim_rule(a.release) if a.release is not None else
                (TRIM_EVALUATIONS, TRIM_DEAD, None, TRIM_REACH))
        a.evaluations, a.dead, a.double, a.reach = (
            r if v is None else v
            for v, r in zip((a.evaluations, a.dead, a.double, a.reach), rule))
        if a.double is not None and (len(a.double) > 2 or min(a.double) <= a.dead):
            raise ValueError("--double: one or two figures over the dead band")
        if a.evaluations < 1 or a.dead <= 0 or a.reach < 1:
            raise ValueError("--evaluations, --dead and --reach are positive")
        given = None
        if a.given:
            if not all(re.fullmatch(r"[1-4]=\d+", g) for g in a.given):
                raise ValueError("--bytes takes bytes: 1=V 2=V 3=V 4=V")
            given = parse_idle(a.given, {})
            if sorted(given) != sorted(CYL):
                raise ValueError("--bytes names each cylinder once: 1=V 2=V 3=V 4=V")
        centre = None
        if a.centre:
            if not all(re.fullmatch(r"[1-4]=\d+", g) for g in a.centre):
                raise ValueError("--centre takes bytes: 1=V 2=V 3=V 4=V")
            centre = parse_idle(a.centre, {})
            if sorted(centre) != sorted(CYL):
                raise ValueError("--centre names each cylinder once: 1=V 2=V 3=V 4=V")
            if not all(LOWEST <= v <= HIGHEST for v in centre.values()):
                raise ValueError(f"--centre: each byte {LOWEST} to {HIGHEST}")
        if a.carry and not centre:
            raise ValueError("--carry needs --centre: the four the reach is "
                             "counted from on every stop")
        target = parse_target(a.target) if a.target else None
        if target is not None:
            m59tel.target_data(target)      # refuses what an image would
        return report_trim(a.captures, given, a.evaluations, a.dead, a.reach,
                           a.signal, centre, a.carry, out, target,
                           a.double)
    if a.cmd in ("model", "predict", "suggest"):
        stops = load_stops()
        model = fit(stops)
        if a.cmd == "model":
            report_model(model, stops, out)
            return 0
        base_name, base = _base(a, stops)
        if a.cmd == "predict":
            if bool(a.recipe) == bool(a.idle):
                raise ValueError("give --recipe NAME or --idle C=V ...")
            new = idle_of(a.recipe) if a.recipe else {
                **base, **parse_idle(a.idle, base)}
            print(f"{a.recipe or 'these bytes'} from {base_name}, at the "
                  "warm idle:", file=out)
            report_prediction(model, stops, base, new, base_name, out)
            return 0
        got = candidates(model, stops, base, a.steps, a.level)
        mine = next(t for t in got if t[2] == base)
        print(f"within {a.steps} steps of {base_name} "
              f"({' '.join(f'{c}={base[c]}' for c in SHOWN)}), every level "
              f"expected within {a.level:.1f} %, each cylinder inside the "
              "fuel its stops hold; the fewest weak strokes first:", file=out)
        print("    bytes 1/2/3/4        after the loop, %          level, %"
              "                 weak a 1000    over the four", file=out)
        for rate, worst, new, p in got[:a.top] + (
                [] if mine in got[:a.top] else [mine]):
            fn = after_loop(new)
            print("    " + "/".join(str(new[c]) for c in SHOWN) + "   "
                  + " ".join(f"{fn[c]:+5.1f}" for c in SHOWN) + "    "
                  + " ".join(f"{p['level'][c]:+5.1f}" for c in SHOWN) + "    "
                  + " ".join(f"{p['rate'][c]:4.1f}" for c in SHOWN)
                  + f"    {rate:5.2f} ({100.0 * (rate / mine[0] - 1.0):+.0f} %)"
                  + ("   < " + base_name if new == base else ""), file=out)
        print(f"  a stop's spread, by cylinder: level "
              + " ".join(f"±{model['level_sd'][c]:.1f}" for c in SHOWN)
              + "; weak strokes "
              + " ".join(f"×÷{math.exp(model['rate_sd'][c]):.2f}" for c in SHOWN),
              file=out)
        return 0
    orig = m59img.load(a.orig)
    if a.cmd == "show":
        if a.recipe and a.recipe not in m59img.RECIPES:
            raise ValueError(f"no recipe {a.recipe!r}")
        img = m59img.shaped(orig, a.recipe)[0] if a.recipe else orig
        maps = maps_of(img)
        how = ("a map for each cylinder" if patched(img) else
               f"the factory's code: mask {img[m59img.CYL_MASK]:02X} and one map")
        print(f"the fuel factor by cylinder -- {a.recipe or whose(a.orig, orig)}"
              f" ({how}):", file=out)
        report_idle(idle_bytes(maps), out)
        if a.maps:
            report_maps(maps, out=out)
        return 0
    # recipe
    if a.base not in m59img.RECIPES:
        raise ValueError(f"no recipe {a.base!r}")
    if a.write and not a.why.strip():
        raise ValueError("--write needs --why: a line on what the recipe is "
                         "for, kept with it")
    if not (a.idle or a.share is not None or a.set or a.select
            or a.save is not None):
        raise ValueError("nothing given: --idle, --share, --set, --select or --save")
    base_maps = maps_of(m59img.shaped(orig, a.base)[0])
    base = idle_bytes(base_maps)
    maps = compose(base_maps, factory(orig), parse_idle(a.idle, base),
                   parse_share(a.share), parse_cells(a.set))
    trim = (a.trim_speed, a.trim_rpm, a.trim_coolant) if a.trim else None
    if trim is not None:
        m59tel.trim_data(*trim)             # refuses limits out of range
    target = parse_target(a.trim_target) if a.trim_target else None
    if target is not None and trim is None:
        raise ValueError("--trim-target stands beside --trim")
    entry, img = make(orig, a.name, a.base, maps, a.why, a.beyond, a.select,
                      a.save, a.probe, trim, target)
    moved = sum(v != w for c in CYL for r, q in zip(maps[c], base_maps[c])
                for v, w in zip(r, q))
    print(f"{a.name}: {a.base} with a map for each cylinder, {moved} cells "
          "apart from what it feeds now (starred)", file=out)
    report_maps(maps, base_maps, out)
    report_idle(idle_bytes(maps), out)
    if trim is not None:
        kmh, rpm, c = m59tel.trim_limits(m59tel.trim_data(*trim))
        print("  trimmed by the ECU from these: an evaluation summed "
              + ("standing" if kmh == 0 else f"to {kmh:.1f} km/h")
              + f", to {rpm} rpm, "
              + ("at any coolant" if c is None else f"from {c:.0f} C")
              + f"; within {m59tel.TRIM_REACH} steps of them (a `-tel9` image from "
              + f"release {m59tel.RULE_13_FROM} on: {m59tel.RULE_13.reach})", file=out)
    if target is not None:
        units = m59tel.target_units(m59tel.target_data(target))
        print("  to a target of each cylinder's own, mean roughness in units "
              "less the highest's: "
              + ", ".join(f"{c}: {units[c]:+.2f}" for c in SHOWN)
              + " (a cylinder under the others is fed until it stands there)",
              file=out)
    stops = load_stops()
    if stops:
        print("  what the stops so far expect at the warm idle:", file=out)
        report_prediction(fit(stops), stops, base, idle_bytes(maps), a.base, out)
    print(f"  sha256 {hashlib.sha256(img).hexdigest()}  (verify: OK)", file=out)
    if a.write:
        store(a.name, entry)
        print(f"  stored in {os.path.basename(m59img.CYL_RECIPES)}: from now "
              f"`m59img.py shaped ORIG OUT --recipe {a.name}` and "
              f"`flash_m59.py write ... --recipe {a.name}` know it -- commit "
              "the file; a proposal until the owner names it", file=out)
    else:
        print("  not stored: --write keeps it", file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
