#!/usr/bin/env python3
"""The engine ECU's main spark map: show it, read the spark along the
full-throttle line, and make a recipe from cells named by engine speed
and load.

Written 19/12/2026 at the owner's word: this map will be changed again,
and no change should need the map found and decoded anew, nor a recipe
written out by hand in m59img.py. Everything that had to be worked out is
kept here once:

* **where the map is** -- `m59img.SPARK_MAP`, 0x0B72C: sixteen rows of
  engine speed (720 ... 6,520 rpm) by sixteen columns of the load every
  map reads, `A6` (20 ... 180), a byte a cell, 0.75 degCA a step. The
  axes are read from the image and held against those figures every
  time, so a file that is not this ECU's is refused;
* **what the ECU does with a cell** (ecu/README.md, *What 003.4 is, by
  the code*): the spark is 0.75 x (the map + a curve on engine speed -
  60) degBTDC, each lookup interpolated and floored to a whole step; the
  curve is at `CURVE`, 30 / 31 / 32 / 33 at 640 / 2,000 / 4,000 / 6,000
  rpm. That is what VCDS 003.4 shows at full throttle with no knock
  retard **when the load is the ECU's own `A6`** (the frame 0x6B0's,
  `tools/ecuframe.py`): of `91`'s 177 samples of 003 a second and a half
  or more into a pull with every retard at zero, 121 stand on this sum
  and 176 within a step of it (a sample and a frame are never of the
  same instant). `A6` reckoned from 003's air reads 6 lower there, and
  with it the same samples read one or two steps under the sum, as the
  drives before the frame did. The intake-air map (below)
  is not in this sum, at any engine speed: a full-throttle line of this
  tool stands before it;
* **the spark by the intake air** -- `m59img.AIR_SPARK_MAP`, 0x0BAAA:
  eight rows of engine speed (680 ... 5,000 rpm, the last for every speed
  above) by eight columns of the intake air (0 ... 90 degC), added to the
  main map's value less its neutral 30 and floored like it. The original
  holds 30 through the row at 5,000 rpm: nothing is taken off there in
  any air. Held to the car 21/12/2026: of 461 full-throttle samples at
  3,000-4,000 rpm in air of 20-40 degC, 417 stand on the sum with this
  map and 30 without it (0x6B1's spark, `94`, `97`-`101`);
* **the spark with the pedal released** -- `m59img.IDLE_TABLE`, 0x0B850:
  seven rows of engine speed (600 ... 4,000 rpm, the last for every
  speed above) by four columns of the load (22, 30, 36, 44), which
  stands in the main map's place while the ECU's closed-throttle flag --
  the throttle body's idle switch -- is set, the same curve added. On
  the frame a cell reads 0.75 x cell - 25 + 2.25 degBTDC
  (`closed_angle`; nine drives, 22/12/2026), 11-15 degCA under the main
  map's from 1,800 rpm in the original. A recipe moves the rows from
  1,800 rpm alone (the rows to 1,280 rpm are the idle's, `adv8`'s), and
  a cell is not raised more than 0.75 degCA over the main map's spark
  there without --beyond; **its load axis's two inner columns may be
  moved** between the outer ones (`--closed-load 22,26,36,44`), a moved
  column held to the same rule at its new load (ecu/README.md, *The closed throttle's flag,
  and the spark it switches*);
* **the load the pulls stand at** -- `FULL_LOAD`, `91`'s full-throttle
  frames by engine speed -- so the line a change moves is one command.

    python sparkmap.py show FILE [--recipe NAME] [--against NAME2] [--deg]
        the whole map: the file's (the original, or any image of this ECU
        -- a read-back, the 2018 remap), or with --recipe a recipe's built
        from the original, the cells it moves starred and listed;
        --against: the cells two recipes differ in; --deg: degBTDC by the
        code's sum in place of the bytes
    python sparkmap.py diff ORIG FILE
        the cells of the map another image holds apart from the original
    python sparkmap.py cells NAME...
        a recipe's cells in the map, with no image: row, column, the
        original's value, the recipe's
    python sparkmap.py line ORIG [--recipe NAME ...] [--at RPM:A6 ...]
        the spark along the full-throttle line, each recipe beside the
        original's; --at: other points than `FULL_LOAD`'s
    python sparkmap.py air FILE [--recipe NAME]
        the intake-air map, and what it takes off the spark in steps at
        each of its points
    python sparkmap.py best FILE [--recipe NAME]
        how many steps the spark at full throttle stands after the one the
        ECU itself holds to be the best, by engine speed and intake air,
        and what 1, 2, 4 and 7 steps earlier would bring by its own curve
    python sparkmap.py closed FILE [--recipe NAME]
        the released-pedal table, and the spark's step as the
        closed-throttle flag turns on -- the main map's by the code's sum
        less the table's -- at the points the flag was seen to turn at
    python sparkmap.py cut FILE [--recipe NAME]
        the overrun's fuel cut: the ten bytes that arm it as instructions
        -- the factory's, or a recipe's `cut_load` -- and, for a recipe
        that turns them, the two routines run at the desk against each
        other (`cut_check`)
    python sparkmap.py cap FILE [--recipe NAME]
        the map the ECU's cap on the load comes from, and the cap a shut
        and an open plate give by engine speed, worked out by the ECU's
        own routine run at the desk -- for a recipe beside the original's
    python sparkmap.py recipe NAME ORIG --from BASE
            [--set RPM:LOAD=VALUE ...] [--step RPM:LOAD=+-N ...]
            [--air RPM:C=VALUE ...] [--closed RPM:LOAD=VALUE ...]
            [--closed-load 22,L,L,44] [--cut-load A6]
            [--cap RPM:PLATE=VALUE ...] [--release N]
            [--why TEXT] [--beyond] [--write]
        a new recipe: BASE with those cells. RPM and LOAD are the map's
        own rows and columns, one, several (`130,140`) or a run
        (`120-150`); VALUE is a byte or `orig`, the original's cell;
        --step counts from BASE's cell. --air: cells of the intake-air
        map, its row and its column in whole degC (`5000:20=26`).
        --closed: cells of the released-pedal table, its row from 1,800
        rpm and its column of load (`3000:30,36=66`). --closed-load: that
        table's load axis with its two inner columns moved, --closed's
        columns then named by it (`--closed-load 22,26,36,44 --closed
        3000:26=66`). --cut-load: the overrun's fuel cut armed only with
        the closed-throttle flag set **and** the load `A6` at that figure
        or under (ten bytes of the ECU's own routine turned in place,
        `m59img.cut_bytes`; the factory's cut asks no load with the flag
        set, and comes at a pedal held where the idle switch closes);
        the recipe is refused unless `cut_check` passes. --cap: cells of
        the map the cap on the load comes from, its row and the throttle's
        angle in whole degrees (`6240:50-80=184`), or `rowRPM`, the
        original's cell of the same column in another row
        (`6240:50-80=row5040`); in both of its twins; refused unless
        `cap_check` passes. --release: the
        number the image's status on 0x6B2 carries, its own -- needed
        where BASE carries one (a `...-tel6` image or later), with its
        entry in tel_releases.json. Prints the cells, what looks odd
        about them, the full-throttle line before and after, the spark's
        step at the flag where the table was moved, and the built
        image's SHA-256 once `m59img.verify()` has passed it.
        **Stored only with --write** (which needs --why), in
        spark_recipes.json -- from then on `m59img.py shaped ORIG OUT
        --recipe NAME` and `flash_m59.py write ... --recipe NAME` know it.

**What a recipe may do.** Only cells of this map, of the intake-air
map, of the released-pedal table's rows from 1,800 rpm and of the load
cap's map, on their own
rows and columns, **and the one turn of code `--cut-load` names**; **a cell
of the cap's map never under the original's nor over the most the factory
has in its column** (lower would cut a load the engine does make, higher
is a guard the factory nowhere gives, --beyond or not); **a cell of the intake-air map never over the
original's** (that would add spark in warm air) nor more than
`MOST_UNDER` under it without --beyond; **a cell of the released-pedal
table raised no more than 0.75 degCA over the main map's spark at its
point** (the table is brought to the map, never over it) nor more than
`MOST_UNDER` under the original's. A cell more than `MOST_OVER` steps over the original's or
`MOST_UNDER` under it is refused without --beyond: the most this project
has written is four over (`gate`, 17/12/2026) and eleven under (the cap
at the top), and a slip of the hand in a figure should not reach an
image. A row that no longer falls with load, or a cell under the row
before it, is said and not refused (`wot4`'s row at 5,000 rpm stands a
step under the row at 4,600 on purpose).

**What it does not decide.** Which cells and how far: that is read on the
car (`tools/ecuframe.py --knocks`, `tools/knockbus.py --gears`,
`tools/knockscan.py --cells`; docs/engine-health/refuted.md D21) and is the
owner's word. A recipe stored here is a proposal until he names it.

ORIG is the original image and is never in the repository: the owner's
private artifact *Beetle AQY ECU flashes* in a cloud session (into the
scratchpad, deleted after), his own file on the laptop.

Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59img  # noqa: E402
import m96dis  # noqa: E402
from m96asm import Cpu  # noqa: E402

RPM = m59img.SPARK_MAP_RPM
LOAD = m59img.SPARK_MAP_LOAD
#: The curve on engine speed the code adds to the map's value (`D3F9`).
CURVE = 0x0B6A6
#: degCA a step, and what the code takes from map + curve.
STEP_DEG = 0.75
NEUTRAL = 60
#: The load `A6` the pulls stand at, by engine speed: the medians of
#: `91`'s frames (0x6B0's page 0) a second or more into a pull, by 100
#: rpm, 19/12/2026, on the throttle model as fitted 17/12. The spark of a
#: change is read along it; a point between two rows weighs both.
FULL_LOAD = ((3300, 132), (3500, 139), (4000, 142), (4300, 148), (4600, 145),
             (4800, 143), (4900, 142), (5000, 141), (5100, 139), (5200, 139),
             (5300, 139), (5400, 138), (5600, 135), (5800, 132), (6000, 128),
             (6200, 124))
#: A cell further from the original's than this, in steps, needs --beyond.
MOST_OVER = 4
MOST_UNDER = 12
AIR_RPM = m59img.AIR_SPARK_RPM
AIR_C = m59img.AIR_SPARK_C
#: The spark the ECU holds to be the best (slot `0x0358`) and what a later
#: one costs (slot `0x035A`; ecu/README.md, *The torque bytes of 0x280*):
#: the steps after it are `7F` - `D359` = (156 - `D3F9` - map) - (best + 30
#: - `D3F9`), nought where the spark stands before it.
BEST_MAP = 0x0AB51
BEST_RPM = (800, 1400, 1800, 2000, 2600, 3000, 3600, 4000, 4600, 5000, 5600, 6200)
BEST_LOAD = (20, 40, 60, 80, 100, 120, 130, 150, 160)
BEST_COST = 0x0ABD6
BEST_SUM = 126
BEST_AIR = (5, 15, 25, 35)
BEST_STEPS = (1, 2, 4, 7)             # 7: the most the tuning over CAN adds (m59tune.py)
CLOSED_RPM = m59img.CLOSED_SPARK_RPM
CLOSED_LOAD = m59img.CLOSED_SPARK_LOAD
#: The released-pedal table's spark is 0.75 x cell - 25 by the scale
#: fitted to VCDS 003 (`m59img.DEG_PER_STEP`, `DEG_OFFSET`); on the ECU's
#: own frame it reads this much over that (nine drives, 22/12/2026: the
#: median spark with the closed-throttle flag set against the table's
#: cell, 1,550-4,300 rpm).
CLOSED_OVER_DEG = 2.25
#: A `closed` cell may put the spark this far over the main map's at its
#: engine speed and load, by the code's sum, without --beyond: a step.
CLOSED_MOST_OVER_DEG = 0.75
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\Z")


# --- reading the map ----------------------------------------------------------

def grid(img):
    """The map's sixteen rows of sixteen cells; refuses an image whose
    table at `m59img.SPARK_MAP` has other axes."""
    try:
        r, c, start, rows = m59img.table(img, m59img.SPARK_MAP)
    except ValueError as e:
        raise ValueError(f"no spark map at 0x{m59img.SPARK_MAP:05X}: {e}") from None
    if (tuple(p * m59img.RPM_PER_UNIT for p in r[2]) != RPM
            or tuple(c[2]) != LOAD or start != m59img.SPARK_MAP_DATA):
        raise ValueError(f"the table at 0x{m59img.SPARK_MAP:05X} is not the "
                         "spark map this tool knows (other axes)")
    return rows


def curve(img):
    """([engine speed], [steps]) of the curve the code adds to the map."""
    ax = m59img.axis(img, CURVE)
    if not ax:
        raise ValueError(f"no curve at 0x{CURVE:05X}")
    return ([p * m59img.RPM_PER_UNIT for p in ax[2]],
            list(img[ax[3]:ax[3] + ax[1]]))


def air_grid(img):
    """The intake-air map's eight rows of eight cells; refuses an image
    whose table at `m59img.AIR_SPARK_MAP` has other axes."""
    try:
        r, c, start, rows = m59img.table(img, m59img.AIR_SPARK_MAP)
    except ValueError as e:
        raise ValueError(f"no intake-air map at 0x{m59img.AIR_SPARK_MAP:05X}: "
                         f"{e}") from None
    if (tuple(p * m59img.RPM_PER_UNIT for p in r[2]) != AIR_RPM
            or tuple(0.75 * v - 48 for v in c[2]) != m59img.AIR_SPARK_POINTS
            or start != m59img.AIR_SPARK_DATA):
        raise ValueError(f"the table at 0x{m59img.AIR_SPARK_MAP:05X} is not "
                         "the intake-air map this tool knows (other axes)")
    return rows


def closed_grid(img):
    """The released-pedal spark table's seven rows of four cells; refuses
    an image whose table at `m59img.IDLE_TABLE` has other axes."""
    try:
        r, c, start, rows = m59img.table(img, m59img.IDLE_TABLE)
    except ValueError as e:
        raise ValueError(f"no released-pedal table at "
                         f"0x{m59img.IDLE_TABLE:05X}: {e}") from None
    if (tuple(p * m59img.RPM_PER_UNIT for p in r[2]) != CLOSED_RPM
            or len(c[2]) != len(CLOSED_LOAD)
            or (c[2][0], c[2][-1]) != (CLOSED_LOAD[0], CLOSED_LOAD[-1])
            or start != m59img.CLOSED_SPARK_DATA):
        raise ValueError(f"the table at 0x{m59img.IDLE_TABLE:05X} is not the "
                         "released-pedal table this tool knows (other axes)")
    return rows


def closed_load(img):
    """The released-pedal table's load axis in this image: the original's
    22 / 30 / 36 / 44, or a recipe's `closed_load` (its inner two moved)."""
    closed_grid(img)
    return tuple(m59img.table(img, m59img.IDLE_TABLE)[1][2])


def closed_angle(v):
    """degBTDC of a cell of the released-pedal table, as the frame reads it."""
    return m59img.DEG_PER_STEP * v + m59img.DEG_OFFSET + CLOSED_OVER_DEG


def closed_step(rows, crows, cv, rpm, a6, loads=CLOSED_LOAD):
    """degCA the spark falls when the closed-throttle flag turns on at
    this engine speed and load: the main map's less the table's (its
    load axis `loads`), each interpolated as the code does."""
    i, fr = _between(CLOSED_RPM, rpm)
    j, fl = _between(loads, a6)
    v = (crows[i][j] * (1 - fr) * (1 - fl) + crows[i + 1][j] * fr * (1 - fl)
         + crows[i][j + 1] * (1 - fr) * fl + crows[i + 1][j + 1] * fr * fl)
    return angle(rows, cv, rpm, a6) - closed_angle(math.floor(v + 1e-9))


def air_steps(rows, rpm, c):
    """What the intake-air map adds to the spark at this engine speed and
    intake air, in steps (0 or under it in the original): interpolated
    both ways, held past its ends, floored, less the neutral 30."""
    i, fr = _between(AIR_RPM, rpm)
    j, fc = _between(m59img.AIR_SPARK_POINTS, c)
    v = (rows[i][j] * (1 - fr) * (1 - fc) + rows[i + 1][j] * fr * (1 - fc)
         + rows[i][j + 1] * (1 - fr) * fc + rows[i + 1][j + 1] * fr * fc)
    return math.floor(v + 1e-9) - m59img.AIR_SPARK_NEUTRAL


def _between(points, x):
    """(index, share of the way to the next point), held at both ends."""
    if x <= points[0]:
        return 0, 0.0
    if x >= points[-1]:
        return len(points) - 2, 1.0
    i = max(k for k, p in enumerate(points) if p <= x)
    return i, (x - points[i]) / (points[i + 1] - points[i])


def lookup(rows, rpm, a6):
    """The map's value at this engine speed and load, interpolated both
    ways and held past its last rows and columns; not floored."""
    i, fr = _between(RPM, rpm)
    j, fl = _between(LOAD, a6)
    return (rows[i][j] * (1 - fr) * (1 - fl) + rows[i + 1][j] * fr * (1 - fl)
            + rows[i][j + 1] * (1 - fr) * fl + rows[i + 1][j + 1] * fr * fl)


def best_grid(img):
    """The best spark's twelve rows of nine cells; refuses other axes."""
    try:
        r, c, _, rows = m59img.table(img, BEST_MAP)
    except ValueError as e:
        raise ValueError(f"no best spark at 0x{BEST_MAP:05X}: {e}") from None
    if tuple(p * m59img.RPM_PER_UNIT for p in r[2]) != BEST_RPM or tuple(c[2]) != BEST_LOAD:
        raise ValueError(f"the table at 0x{BEST_MAP:05X} is not the best spark "
                         "this tool knows (other axes)")
    return rows


def best_cost(img):
    """([steps after the best], [the torque left, of 255])."""
    n = img[BEST_COST + 1]                # its first point is 0: `m59img.axis()` takes none
    inc = img[BEST_COST + 2:BEST_COST + 2 + n]
    if sum(inc) != 256 or n != 11:
        raise ValueError(f"no curve at 0x{BEST_COST:05X}")
    return ([sum(inc[:k]) for k in range(n)],
            list(img[BEST_COST + 2 + n:BEST_COST + 2 + 2 * n]))


def after_best(rows, air, best, rpm, a6, c):
    """Steps the spark stands after the ECU's best (under nought: before
    it), each lookup floored as the code does."""
    i, fr = _between(BEST_RPM, rpm)
    j, fl = _between(BEST_LOAD, a6)
    b = (best[i][j] * (1 - fr) * (1 - fl) + best[i + 1][j] * fr * (1 - fl)
         + best[i][j + 1] * (1 - fr) * fl + best[i + 1][j + 1] * fr * fl)
    return (BEST_SUM - math.floor(lookup(rows, rpm, a6) + 1e-9) - air_steps(air, rpm, c)
            - math.floor(b + 1e-9))


def brings(cost, after, steps):
    """Per cent of torque so many steps earlier give, by the ECU's curve."""
    def left(x):
        i, f = _between(cost[0], x)
        return cost[1][i] * (1 - f) + cost[1][i + 1] * f
    return 100.0 * (left(max(after - steps, 0)) / left(max(after, 0)) - 1)


def curve_at(cv, rpm):
    i, f = _between(cv[0], rpm)
    return cv[1][i] * (1 - f) + cv[1][i + 1] * f


def angle(rows, cv, rpm, a6):
    """degBTDC by the code's sum: each lookup floored to a whole step."""
    return STEP_DEG * (math.floor(lookup(rows, rpm, a6) + 1e-9)
                       + math.floor(curve_at(cv, rpm) + 1e-9) - NEUTRAL)


def image(orig, recipe=None):
    """The original, or the image a recipe makes of it."""
    return m59img.shaped(orig, recipe)[0] if recipe else orig


def cells_of(recipe):
    """{(rpm, load): (the original's cell, the recipe's)} for the cells
    of a recipe that lie in the spark map."""
    out = {}
    lo = m59img.SPARK_MAP_DATA
    for a, (old, new) in m59img.RECIPES[recipe].get("cells", {}).items():
        if lo <= a < lo + 256 and new != old:
            out[(RPM[(a - lo) // 16], LOAD[(a - lo) % 16])] = (old, new)
    return out


def air_cells_of(recipe):
    """{(rpm, degC): (the original's cell, the recipe's)} for the cells
    of a recipe that lie in the intake-air map."""
    out = {}
    lo = m59img.AIR_SPARK_DATA
    for a, (old, new) in m59img.RECIPES[recipe].get("cells", {}).items():
        if lo <= a < lo + 64 and new != old:
            out[(AIR_RPM[(a - lo) // 8], AIR_C[(a - lo) % 8])] = (old, new)
    return out


def closed_cells_of(recipe):
    """{(rpm, load): (the original's cell, the recipe's)} for the cells
    of a recipe that lie in the released-pedal table's upper rows."""
    out = {}
    lo = m59img.CLOSED_SPARK_DATA
    cells = m59img.RECIPES[recipe].get("cells", {})
    loads = m59img.closed_load_of(cells)
    for a, (old, new) in cells.items():
        if lo <= a < lo + 28 and new != old:
            out[(CLOSED_RPM[(a - lo) // 4], loads[(a - lo) % 4])] = (old, new)
    return out


def cap_grid(img):
    """The cap's map, eight rows of eight cells; refuses an image whose
    two tables are not this map or not alike."""
    got = []
    for at, data in m59img.CAP_MAPS.items():
        try:
            r, c, start, rows = m59img.table(img, at)
        except ValueError as e:
            raise ValueError(f"no map of the load's cap at 0x{at:05X}: {e}") from None
        if (tuple(p * m59img.RPM_PER_UNIT for p in r[2]) != m59img.CAP_RPM
                or tuple(c[2]) != m59img.CAP_PLATE_POINTS or start != data):
            raise ValueError(f"the table at 0x{at:05X} is not the load cap's "
                             "map this tool knows (other axes)")
        got.append(rows)
    if got[0] != got[1]:
        raise ValueError("the two tables of the load's cap are not alike")
    return got[0]


# --- making a recipe ----------------------------------------------------------

def _points(text, axis, what):
    """The axis points a spec names: `130`, `130,140` or `120-150`."""
    out = []
    for part in text.split(","):
        m = re.fullmatch(r"(\d+)-(\d+)", part)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a not in axis or b not in axis or a > b:
                raise ValueError(f"{part}: not a run of the map's {what}s "
                                 f"({', '.join(map(str, axis))})")
            out += [p for p in axis if a <= p <= b]
        elif part.isdigit() and int(part) in axis:
            out.append(int(part))
        else:
            raise ValueError(f"{part!r} is no {what} of the map "
                             f"({', '.join(map(str, axis))})")
    return out


def edits(sets, steps, base_rows, orig_rows):
    """{(rpm, load): new value} from --set and --step specs."""
    out = {}
    for spec, relative in [(s, False) for s in sets] + [(s, True) for s in steps]:
        m = re.fullmatch(r"([\d,-]+):([\d,-]+)=(.+)", spec)
        if not m:
            raise ValueError(f"{spec!r}: write RPM:LOAD=VALUE")
        value = m.group(3)
        for rpm in _points(m.group(1), RPM, "row"):
            for load in _points(m.group(2), LOAD, "column"):
                i, j = RPM.index(rpm), LOAD.index(load)
                if relative:
                    if not re.fullmatch(r"[+-]?\d+", value):
                        raise ValueError(f"{spec!r}: a step is a whole number")
                    new = base_rows[i][j] + int(value)
                elif value == "orig":
                    new = orig_rows[i][j]
                elif value.isdigit():
                    new = int(value)
                else:
                    raise ValueError(f"{spec!r}: a value is a byte or `orig`")
                if not 0 <= new <= 255:
                    raise ValueError(f"{spec!r}: {new} is no byte")
                if (rpm, load) in out and out[(rpm, load)] != new:
                    raise ValueError(f"{rpm} rpm, load {load} is given twice")
                out[(rpm, load)] = new
    return out


def air_edits(specs, orig_rows):
    """{(rpm, degC): new value} from --air specs."""
    out = {}
    for spec in specs:
        m = re.fullmatch(r"([\d,-]+):([\d,-]+)=(.+)", spec)
        if not m:
            raise ValueError(f"{spec!r}: write RPM:C=VALUE")
        value = m.group(3)
        for rpm in _points(m.group(1), AIR_RPM, "row"):
            for c in _points(m.group(2), AIR_C, "column"):
                if value == "orig":
                    new = orig_rows[AIR_RPM.index(rpm)][AIR_C.index(c)]
                elif value.isdigit() and int(value) <= 255:
                    new = int(value)
                else:
                    raise ValueError(f"{spec!r}: a value is a byte or `orig`")
                if (rpm, c) in out and out[(rpm, c)] != new:
                    raise ValueError(f"{rpm} rpm, {c} degC is given twice")
                out[(rpm, c)] = new
    return out


def cap_edits(specs, orig_rows):
    """{(rpm, plate): new value} from --cap specs."""
    out = {}
    rows, plates = m59img.CAP_RPM, m59img.CAP_PLATE
    for spec in specs:
        m = re.fullmatch(r"([\d,-]+):([\d,-]+)=(orig|\d+|row\d+)", spec)
        if not m:
            raise ValueError(f"{spec!r}: write RPM:PLATE=VALUE, VALUE a byte, "
                             "`orig` or `rowRPM`")
        value = m.group(3)
        for rpm in _points(m.group(1), rows, "row"):
            for plate in _points(m.group(2), plates, "column"):
                if value.isdigit():
                    new = int(value)
                else:
                    src = rpm if value == "orig" else int(value[3:])
                    if src not in rows:
                        raise ValueError(f"{spec!r}: the cap's map has no row "
                                         f"at {src} rpm")
                    new = orig_rows[rows.index(src)][plates.index(plate)]
                if (rpm, plate) in out and out[(rpm, plate)] != new:
                    raise ValueError(f"{rpm} rpm, {plate} deg is given twice")
                out[(rpm, plate)] = new
    return out


def odd(new_rows, changed):
    """What looks odd about the changed cells, as sentences: a row that
    rises with load at one of them, a cell under the row before it at the
    same load. Only the changed cells and their neighbours are read: the
    original rises from load 30 to 40 in every row."""
    out = []
    for i in sorted({RPM.index(rpm) for rpm, _ in changed}):
        row = new_rows[i]
        up = [LOAD[j] for j in range(1, 16) if row[j] > row[j - 1]
              and ((RPM[i], LOAD[j]) in changed
                   or (RPM[i], LOAD[j - 1]) in changed)]
        if up:
            out.append(f"the row at {RPM[i]:,} rpm rises with load at "
                       f"{', '.join(map(str, up))}")
        under = [LOAD[j] for j in range(16)
                 if i and (RPM[i], LOAD[j]) in changed
                 and row[j] < new_rows[i - 1][j]]
        if under:
            out.append(f"the row at {RPM[i]:,} rpm stands under the row at "
                       f"{RPM[i - 1]:,} on load {', '.join(map(str, under))}")
    return out


def closed_edits(specs, orig_rows, loads=CLOSED_LOAD):
    """{(rpm, load): new value} from --closed specs, a column named by
    the load axis `loads` (the recipe's own where it moves it)."""
    out = {}
    rows = tuple(r for r in CLOSED_RPM if r >= m59img.CLOSED_SPARK_FROM)
    for spec in specs:
        m = re.fullmatch(r"([\d,-]+):([\d,-]+)=(.+)", spec)
        if not m:
            raise ValueError(f"{spec!r}: write RPM:LOAD=VALUE")
        value = m.group(3)
        for rpm in _points(m.group(1), rows, "row"):
            for load in _points(m.group(2), loads, "column"):
                if value == "orig":
                    new = orig_rows[CLOSED_RPM.index(rpm)][loads.index(load)]
                elif value.isdigit() and int(value) <= 255:
                    new = int(value)
                else:
                    raise ValueError(f"{spec!r}: a value is a byte or `orig`")
                if (rpm, load) in out and out[(rpm, load)] != new:
                    raise ValueError(f"{rpm} rpm, load {load} is given twice")
                out[(rpm, load)] = new
    return out


# --- the overrun's fuel cut at the desk ---------------------------------------
#: The routine: from where the cut is armed to where its pass is over.
CUT_START, CUT_END = 0x2154C, 0x21680
#: The cells the routine reads, as the car has them warm in 1st to 3rd
#: (README, *The overrun's fuel cut*): the speed the fuel comes back at
#: and the one the cut goes in over (x 40 rpm), the wait (x 20 ms), the
#: load limit with the flag clear, and the gates the cut passes
#: (`7D` at `D386`, `8B` bit 7).
CUT_CELLS = {0xD381: 33, 0xD382: 46, 0xD383: 60, 0xD384: 12, 0xD385: 1,
             0xD386: 3, 0xD387: 5, 0x7D: 3, 0x8B: 0x80}
CUT_BIT, CUT_ARMED, CUT_WAIT = (0x98, 0x01), (0x89, 0x08), 0xD0


def _cut_memory(img, start=CUT_START):
    data = bytearray(0x10000)
    data[0x2000:m96dis.FIXED_END] = img[0x2000:m96dis.FIXED_END]
    code = bytearray(0x10000)
    code[:m96dis.FIXED_END] = img[:m96dis.FIXED_END]
    bank = start - start % m96dis.WINDOW
    code[m96dis.FIXED_END:] = img[bank:bank + m96dis.WINDOW]
    data[0x24:0x26] = (0x6D00).to_bytes(2, "little")    # the calibration's base
    return data, code


def cut_pass(data, code, state):
    """One pass of the fuel cut's routine on `data` with `state` =
    {cell: byte} written first (and `CUT_CELLS`, which other code keeps)."""
    for a, v in {**CUT_CELLS, **state}.items():
        data[a] = v
    Cpu(data, code).run(m96dis.logical(CUT_START), {m96dis.logical(CUT_END)},
                        limit=400)
    return data


def cut_check(orig, img, load):
    """(passes run, passes that end apart) of the fuel cut's routine in
    `img` against the original's, one pass from every state of: the flag,
    the load `A6` 0 to 255, the engine speed under and over both limits,
    the cut on or off, the wait armed or not and run down or not, `D262`
    bit 3, and register `8A` bit 3 (the routine's other rule, which the
    ten bytes are no part of). **The two may end apart only where the
    factory's rule arms the cut and `cut_load`'s does not** -- the flag
    set with the load over `load`, or the flag clear with the load at the
    curve's limit or under, the cut off, the engine over the speed it
    goes in at, `8A` bit 3 clear -- **and there the new routine leaves
    the cut off, the wait unarmed and whole**. Raises ValueError
    otherwise."""
    over, limit, wait = CUT_CELLS[0xD382], CUT_CELLS[0xD384], CUT_CELLS[0xD383]
    ours, theirs = _cut_memory(img), _cut_memory(orig)
    passes = apart = 0
    for flag in (0, 2):
        for a6 in range(256):
            for a4 in (over - 16, over - 6, over + 1, over + 14):
                for cut in (0, CUT_BIT[1]):
                    for armed in (0, CUT_ARMED[1]):
                        for d0 in (0, 1, wait):
                            for d262 in (0, 8):
                                for other in (0, 8):
                                    state = {0x88: flag, 0xA6: a6, 0xA4: a4,
                                             CUT_BIT[0]: cut, CUT_ARMED[0]: armed,
                                             CUT_WAIT: d0, 0xD262: d262, 0x8A: other,
                                             0xCF54: 0}
                                    a = cut_pass(bytearray(theirs[0]), theirs[1], state)
                                    b = cut_pass(bytearray(ours[0]), ours[1], state)
                                    passes += 1
                                    if (a[:0x2000] == b[:0x2000]      # the RAM: the
                                            and a[m96dis.FIXED_END:]  # calibration
                                            == b[m96dis.FIXED_END:]):  # is a recipe's
                                        continue
                                    apart += 1
                                    where = (f"the flag {'set' if flag else 'clear'}, "
                                             f"A6 {a6}, engine speed {a4 * 40}")
                                    if (other or cut or a4 <= over or not (
                                            a6 > load if flag else a6 <= limit)):
                                        raise ValueError(
                                            "the fuel cut's routine ends apart from "
                                            f"the original's where it may not: {where}")
                                    if (b[CUT_BIT[0]] & CUT_BIT[1]
                                            or b[CUT_ARMED[0]] & CUT_ARMED[1]
                                            or b[CUT_WAIT] != wait):
                                        raise ValueError(
                                            "the fuel cut is armed where `cut_load` "
                                            f"says it is not: {where}")
    if not apart:
        raise ValueError("the fuel cut's routine is the original's: nothing turned")
    return passes, apart


def cut_runs(img, runs):
    """For each run of passes [(flag, A6, engine speed in units of 40
    rpm), ...] the pass the cut first stands at, None for never -- the
    routine of `img` from rest, pass after pass on one memory."""
    out = []
    for run in runs:
        data, code = _cut_memory(img)
        first = None
        for i, (flag, a6, a4) in enumerate(run):
            cut_pass(data, code, {0x88: 2 if flag else 0, 0xA6: a6, 0xA4: a4,
                                  0xD262: 8, 0xCF54: 0})
            if first is None and data[CUT_BIT[0]] & CUT_BIT[1]:
                first = i
        out.append(first)
    return out


# --- the load's cap at the desk -----------------------------------------------
#: The background loop's routine from the map's lookup to the instruction
#: that stores the cap `CA92`, its value then in register `F0`: a load x 100.
CAP_START, CAP_END, CAP_REG = 0x1E3C3, 0x1E446, 0xF0
#: What the routine reads beside the engine speed (`A4`, 40 rpm a count) and
#: the plate (`B9`): no offset into the slot table, no flag at `D0C5`.
CAP_CELLS = {0xC5DD: 0, 0xD0C5: 0}
#: The altitude factor the reports use, of 128: 0.97, where the fitted
#: throttle model has it.
CAP_FACTOR = 124
CAP_SPEEDS = (4000, 4520, 5040, 5400, 5720, 6000, 6240)


def cap_pass(memory, rpm, plate, factor=CAP_FACTOR, air=128, blend=128):
    """The cap (a load x 100) the image's own routine works out at this
    engine speed and plate (`B9`), the altitude factor and the intake
    air's (both of 128) and the twins' blend `D367` given."""
    data, code = memory
    for a, v in {**CAP_CELLS, 0xA4: rpm // m59img.RPM_PER_UNIT, 0xB9: plate,
                 0xC00F: factor, 0xD0D5: air, 0xD367: blend}.items():
        data[a] = v
    cpu = Cpu(data, code)
    cpu.run(m96dis.logical(CAP_START), {m96dis.logical(CAP_END)})
    return cpu.rw(CAP_REG)


def cap_check(orig, img):
    """(passes, passes that end apart, the most the cap is raised, as a
    load) of the ECU's own routine in `img` against the original's, over
    the engine speed, the plate, the altitude factor and the twins' blend.
    **The cap may stand nowhere under the original's, and over it only
    between the row before the first one moved and the row after the
    last.** Raises ValueError otherwise."""
    was, now = cap_grid(orig), cap_grid(img)
    moved = [i for i in range(8) if was[i] != now[i]]
    if not moved:
        raise ValueError("the load's cap is the original's: nothing moved")
    rows = m59img.CAP_RPM
    lo = rows[moved[0] - 1] if moved[0] else 0
    hi = rows[moved[-1] + 1] if moved[-1] < 7 else math.inf
    old, new = _cut_memory(orig, CAP_START), _cut_memory(img, CAP_START)
    passes = apart = most = 0
    for rpm in range(800, 6601, 80):
        for plate in (0, 60, *m59img.CAP_PLATE_POINTS, 104, 121, 167, 200):
            for factor, blend in ((90, 128), (CAP_FACTOR, 0), (CAP_FACTOR, 255)):
                a = cap_pass(old, rpm, plate, factor, blend=blend)
                b = cap_pass(new, rpm, plate, factor, blend=blend)
                passes += 1
                if a == b:
                    continue
                apart += 1
                where = f"{rpm} rpm, the plate at {plate * 0.434:.0f} deg"
                if b < a:
                    raise ValueError(f"the load's cap is lower than the "
                                     f"original's: {where}")
                if not lo < rpm < hi:
                    raise ValueError("the load's cap moves outside the rows "
                                     f"given: {where}")
                most = max(most, b - a)
    return passes, apart, most / 100


def report_cap(orig, img, out=sys.stdout):
    """The cap's map, a recipe's cells starred, and the cap by engine
    speed with the plate shut and open, by the ECU's own routine."""
    was, now = cap_grid(orig), cap_grid(img)
    print("    rpm \\ plate " + "".join(f"{p:>6d}" for p in m59img.CAP_PLATE),
          file=out)
    for rpm, a, b in zip(m59img.CAP_RPM, was, now):
        print(f"    {rpm:11d} " + "".join(
            f"{str(y) + ('*' if x != y else ' '):>6s}" for x, y in zip(a, b)),
            file=out)
    print(f"  the cap by the ECU's own routine, the altitude factor "
          f"{CAP_FACTOR / 128:.2f}:", file=out)
    print(f"    {'rpm':20s}" + "".join(f"{r:>7d}" for r in CAP_SPEEDS), file=out)
    mine = hashlib.sha256(orig).hexdigest() == m59img.ORIGINAL_SHA256
    for name, image_ in (("the original" if mine else "this one", orig), ("this one", img)):
        memory = _cut_memory(image_, CAP_START)
        for what, plate in (("shut", 0), ("open", 185)):
            print(f"    {name + ', ' + what:20s}" + "".join(
                f"{cap_pass(memory, r, plate) / 100:>7.0f}" for r in CAP_SPEEDS),
                file=out)
        if was == now:
            return
    passes, apart, most = cap_check(orig, img)
    print(f"  at the desk: {passes:,} passes of the routine against the "
          f"original's, {apart:,} end apart, none lower, the most by "
          f"{most:.0f}", file=out)


def report_cut(orig, img, out=sys.stdout):
    """The ten bytes as instructions, and the desk run where they are turned."""
    load = m59img.cut_load_of(img)
    at, n = m59img.CUT_AT, len(m59img.CUT_OLD)
    print(f"the overrun's fuel cut, armed at 0x{at:05X}: "
          + ("the factory's -- with the closed-throttle flag set the load is "
             "not asked" if load is None else
             f"only with the flag set and the load A6 at {load} or under"),
          file=out)
    for line in m96dis.listing(img, at, at + n).splitlines():
        print(f"    {line}", file=out)
    if load is None:
        return
    passes, apart = cut_check(orig, img, load)
    print(f"  at the desk: {passes:,} passes of the routine against the "
          f"original's, {apart:,} end apart -- every one where the factory "
          "arms the cut and this does not (the flag set over the load, or "
          "the flag clear under the curve's limit), the cut left off there",
          file=out)
    wait = CUT_CELLS[0xD383]
    fast = CUT_CELLS[0xD382] + 4
    runs = (("a pedal held at the switch (the flag set, A6 30)",
             [(1, 30, fast)] * (3 * wait)),
            ("a pedal let go (the flag set, A6 15)", [(1, 15, fast)] * (3 * wait)),
            (f"held {wait - 10} passes, then let go",
             [(1, 30, fast)] * (wait - 10) + [(1, 15, fast)] * (3 * wait)),
            ("the flag clear, A6 10", [(0, 10, fast)] * (3 * wait)))
    was, now = cut_runs(orig, [r for _, r in runs]), cut_runs(img, [r for _, r in runs])
    said = lambda v: "never" if v is None else f"at pass {v}"   # noqa: E731
    for (label, _), a, b in zip(runs, was, now):
        print(f"    {label}: the cut {said(a)} in the original, {said(b)} here",
              file=out)


def make(orig, name, base, changed, why="", beyond=False, air=None,
         closed=None, release=None, closed_axis=None, cut_load=None, cap=None):
    """(entry for spark_recipes.json, the built image, its rows) for BASE
    with the cells `changed` = {(rpm, load): value}, the intake-air
    map's `air` = {(rpm, degC): value} and the released-pedal table's
    `closed` = {(rpm, load): value}, its columns named by `closed_axis`,
    the table's load axis where the recipe moves its inner two (else
    BASE's); `cut_load`: the load the overrun's fuel cut is armed under
    with the flag set (`m59img.cut_bytes`; the image then has to pass
    `cut_check`); `cap` = {(rpm, plate): value}, cells of the map the
    cap on the load comes from (the image then has to pass `cap_check`);
    `release`: the image's own number
    on 0x6B2, needed where BASE carries one and refused where it does
    not; refuses a name taken, a change that changes nothing, a cell out
    of bounds and an image `m59img.verify()` does not pass."""
    air = air or {}
    closed = closed or {}
    cap = cap or {}
    if not NAME.match(name):
        raise ValueError(f"{name!r}: a name is lower-case words and figures "
                         "joined by hyphens")
    if name in m59img.RECIPES:
        raise ValueError(f"{name!r} is a recipe already")
    if base not in m59img.RECIPES:
        raise ValueError(f"no recipe {base!r}")
    base_img = image(orig, base)
    base_loads = closed_load(base_img)
    loads = tuple(closed_axis) if closed_axis else base_loads
    if closed_axis:
        m59img.closed_load_cells(list(loads))
    moved = loads != base_loads
    if cut_load is not None:
        m59img.cut_bytes(cut_load)
        if m59img.cut_load_of(base_img) is not None:
            raise ValueError(f"{base} has the fuel cut's ten bytes turned "
                             "already")
    if (not changed and not air and not closed and not moved and not cap
            and cut_load is None):
        raise ValueError(
            f"the released-pedal table's load axis is {base}'s already"
            if closed_axis else
            "no cell given: --set, --step, --air, --closed, --closed-load, "
            "--cut-load or --cap")
    for rpm, load in closed:
        m59img.closed_cell(rpm, load, loads)
    orig_rows, base_rows = grid(orig), grid(base_img)
    orig_air, base_air = air_grid(orig), air_grid(base_img)
    orig_closed, base_closed = closed_grid(orig), closed_grid(base_img)
    if (all(base_rows[RPM.index(rpm)][LOAD.index(load)] == new
            for (rpm, load), new in changed.items())
            and all(base_air[AIR_RPM.index(rpm)][AIR_C.index(c)] == new
                    for (rpm, c), new in air.items())
            and all(base_closed[CLOSED_RPM.index(rpm)][loads.index(load)] == new
                    for (rpm, load), new in closed.items())
            and all(cap_grid(base_img)[m59img.CAP_RPM.index(rpm)]
                    [m59img.CAP_PLATE.index(p)] == new
                    for (rpm, p), new in cap.items())
            and not moved and cut_load is None):
        raise ValueError(f"every cell given is {base}'s already")
    caps = {}
    for (rpm, plate), new in sorted(cap.items()):
        j = m59img.CAP_PLATE.index(plate)
        column = [row[j] for row in cap_grid(orig)]
        old = column[m59img.CAP_RPM.index(rpm)]
        if not old <= new <= max(column):
            raise ValueError(
                f"{rpm} rpm, the plate at {plate} deg: a cap of {new} is "
                f"outside {old}, the original's, to {max(column)}, the most "
                "the factory has in that column")
        caps.setdefault(str(rpm), {})[str(plate)] = [old, new]
    spark = {}
    for (rpm, load), new in sorted(changed.items()):
        old = orig_rows[RPM.index(rpm)][LOAD.index(load)]
        if not beyond and not -MOST_UNDER <= new - old <= MOST_OVER:
            raise ValueError(
                f"{rpm} rpm, load {load}: {new} is {new - old:+d} steps from "
                f"the original's {old} -- more than {MOST_OVER} over or "
                f"{MOST_UNDER} under needs --beyond")
        spark.setdefault(str(rpm), {})[str(load)] = [old, new]
    cells = {}
    for (rpm, c), new in sorted(air.items()):
        old = orig_air[AIR_RPM.index(rpm)][AIR_C.index(c)]
        if new > old:
            raise ValueError(
                f"{rpm} rpm, {c} degC of the intake air: {new} is over the "
                f"original's {old} -- the map only takes spark off")
        if not beyond and old - new > MOST_UNDER:
            raise ValueError(
                f"{rpm} rpm, {c} degC of the intake air: {new} is {new - old:+d} "
                f"steps from the original's {old} -- more than {MOST_UNDER} "
                "under needs --beyond")
        cells.setdefault(str(rpm), {})[str(c)] = [old, new]
    shut = {}
    cv = curve(orig)
    new_rows = [list(r) for r in base_rows]
    for (rpm, load), new in changed.items():
        new_rows[RPM.index(rpm)][LOAD.index(load)] = new
    # a column the recipe moves is held to the main map at its new load,
    # whether its cells are given here or are BASE's
    held = dict(closed)
    for j, load in enumerate(loads):
        if load != base_loads[j]:
            for i, rpm in enumerate(CLOSED_RPM):
                if rpm >= m59img.CLOSED_SPARK_FROM:
                    held.setdefault((rpm, load), base_closed[i][j])
    for (rpm, load), new in sorted(held.items()):
        old = orig_closed[CLOSED_RPM.index(rpm)][loads.index(load)]
        over = closed_angle(new) - angle(new_rows, cv, rpm, load)
        if not beyond and new > old and over > CLOSED_MOST_OVER_DEG + 1e-9:
            raise ValueError(
                f"{rpm} rpm, load {load} of the released-pedal table: {new} "
                f"is {closed_angle(new):.2f} deg, {over:+.2f} over the main "
                f"map's {angle(new_rows, cv, rpm, load):.2f} there -- more "
                f"than {CLOSED_MOST_OVER_DEG} over needs --beyond")
        if not beyond and old - new > MOST_UNDER:
            raise ValueError(
                f"{rpm} rpm, load {load} of the released-pedal table: {new} "
                f"is {new - old:+d} steps from the original's {old} -- more "
                f"than {MOST_UNDER} under needs --beyond")
        if (rpm, load) in closed:
            shut.setdefault(str(rpm), {})[str(load)] = [old, new]
    entry = {"from": base}
    if spark:
        entry["spark"] = spark
    if cells:
        entry["air"] = cells
    if moved:
        entry["closed_load"] = list(loads)
    if shut:
        entry["closed"] = shut
    if cut_load is not None:
        entry["cut_load"] = cut_load
    if caps:
        entry["cap"] = caps
    if release is not None:
        entry["release"] = release
    elif m59img.RECIPES[base].get("fuelsave") is not None:
        raise ValueError(
            f"{base} is release {m59img.RECIPES[base]['fuelsave']} on 0x6B2: "
            "this image needs its own, --release N (ecu/tel_releases.json "
            "holds the ones taken)")
    if why:
        entry["why"] = why
    m59img.RECIPES[name] = m59img.spark_recipe(entry, m59img.RECIPES)
    try:
        img, _ = m59img.shaped(orig, name)
        bad = m59img.verify(orig, img, 0, recipe=name)
    finally:
        del m59img.RECIPES[name]
    if bad:
        raise ValueError("the built image fails verify(): " + "; ".join(bad))
    if cut_load is not None:
        cut_check(orig, img, cut_load)
    if caps:
        cap_check(orig, img)
    return entry, img, grid(img)


def dumps(data):
    """spark_recipes.json's text: a recipe's row of the map on one line."""
    out = []
    for name, entry in data.items():
        lines = [f'    "from": {json.dumps(entry["from"])}']
        if entry.get("why"):
            lines.append(f'    "why": {json.dumps(entry["why"])}')
        if "closed_load" in entry:
            lines.append(f'    "closed_load": {json.dumps(entry["closed_load"])}')
        for key in ("spark", "air", "closed", "cap"):
            if key in entry:
                rows = [f"      {json.dumps(rpm)}: {json.dumps(row)}"
                        for rpm, row in entry[key].items()]
                lines.append(f'    "{key}": {{\n' + ",\n".join(rows) + "\n    }")
        if "cut_load" in entry:
            lines.append(f'    "cut_load": {json.dumps(entry["cut_load"])}')
        if "release" in entry:
            lines.append(f'    "release": {json.dumps(entry["release"])}')
        out.append(f"  {json.dumps(name)}: {{\n" + ",\n".join(lines) + "\n  }")
    text = "{\n" + ",\n".join(out) + "\n}\n"
    return text if json.loads(text) == data else json.dumps(data, indent=2) + "\n"


def store(name, entry, path=None):
    """Adds the recipe to spark_recipes.json and to `m59img.RECIPES`."""
    path = path or m59img.SPARK_RECIPES
    data = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    if name in data or name in m59img.RECIPES:
        raise ValueError(f"{name!r} is a recipe already")
    m59img.RECIPES[name] = m59img.spark_recipe(entry, m59img.RECIPES)
    data[name] = entry
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(dumps(data))


# --- reports ------------------------------------------------------------------

def report_map(rows, marked=(), cv=None, out=sys.stdout):
    """The grid; a cell in `marked` gets a star; with `cv` in degBTDC."""
    print("    rpm " + "".join(f"{x:>7d}" for x in LOAD), file=out)
    for i, row in enumerate(rows):
        cells = ""
        for j, v in enumerate(row):
            text = (f"{STEP_DEG * (v + math.floor(curve_at(cv, RPM[i]) + 1e-9) - NEUTRAL):.2f}"
                    if cv else str(v))
            cells += f"{text + ('*' if (RPM[i], LOAD[j]) in marked else ''):>7s}"
        print(f"{RPM[i]:7d} {cells}", file=out)


def report_cells(cells, first="the original", second="this one",
                 out=sys.stdout):
    """The cells two maps differ in, the first's value before the second's."""
    for (rpm, load), (old, new) in sorted(cells.items()):
        print(f"  {rpm:5d} rpm, load {load:3d}: {old:3d} -> {new:3d}  "
              f"({new - old:+d} steps, {STEP_DEG * (new - old):+.2f} deg)", file=out)
    if not cells:
        print(f"  none: {first} and {second} hold the same spark map", file=out)


def report_air(rows, marked=(), out=sys.stdout):
    """The intake-air map: its cells, a cell in `marked` starred, and
    beside each row what it takes off the spark at its own points."""
    print("    rpm " + "".join(f"{x:>7.2f}" for x in m59img.AIR_SPARK_POINTS)
          + "  degC of the intake air", file=out)
    for i, row in enumerate(rows):
        cells = "".join(f"{str(v) + ('*' if (AIR_RPM[i], AIR_C[j]) in marked else ''):>7s}"
                        for j, v in enumerate(row))
        print(f"{AIR_RPM[i]:7d} {cells}", file=out)
    print(f"  {m59img.AIR_SPARK_NEUTRAL} adds nothing; a step is {STEP_DEG} "
          "degCA; the last row stands for every speed above it, and between "
          "two points the line is floored to a whole step", file=out)


def report_air_cells(cells, first="the original", second="this one",
                     out=sys.stdout):
    for (rpm, c), (old, new) in sorted(cells.items()):
        print(f"  {rpm:5d} rpm, intake air {c:2d} degC: {old:3d} -> {new:3d}  "
              f"({new - old:+d} steps, {STEP_DEG * (new - old):+.2f} deg)", file=out)
    if not cells:
        print(f"  none: {first} and {second} hold the same intake-air map",
              file=out)


def report_air_line(named_rows, rpms=(4000, 4500, 5000),
                    temps=(5, 12, 16, 20, 25, 30, 35, 40, 45, 50, 60), out=sys.stdout):
    """What each map takes off the spark, in steps, by the intake air."""
    print("  the spark by the intake air, steps (0.75 degCA) off the main "
          "map's sum; 5,000 rpm stands for every speed above:", file=out)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:len(named_rows)]
    for letter, (name, _) in zip(letters, named_rows):
        print(f"    {letter} = {name}", file=out)
    print("      rpm      " + "".join(f"{t:>5d}" for t in temps) + "  degC", file=out)
    for rpm in rpms:
        for letter, (_, rows) in zip(letters, named_rows):
            print(f"    {rpm:5d}  {letter}    "
                  + "".join(f"{air_steps(rows, rpm, t):5d}" for t in temps), file=out)


#: Where the closed-throttle flag's step is read: the engine speeds and
#: loads a light held pedal makes the idle switch chatter at (refuted.md D19).
CLOSED_POINTS = tuple((rpm, a6) for rpm in (1400, 1800, 2200, 2600, 3000, 3500, 4000)
                      for a6 in (24, 26, 28, 30, 33, 36, 44))


def report_closed(crows, marked=(), out=sys.stdout, loads=CLOSED_LOAD):
    """The released-pedal table: its cells, a cell in `marked` starred."""
    print("    rpm " + "".join(f"{x:>7d}" for x in loads) + "  load A6"
          + ("" if tuple(loads) == CLOSED_LOAD else
             f"   (the original's columns: {', '.join(map(str, CLOSED_LOAD))})"),
          file=out)
    for i, row in enumerate(crows):
        cells = "".join(
            f"{str(v) + ('*' if (CLOSED_RPM[i], loads[j]) in marked else ''):>7s}"
            for j, v in enumerate(row))
        print(f"{CLOSED_RPM[i]:7d} {cells}"
              + ("" if CLOSED_RPM[i] >= m59img.CLOSED_SPARK_FROM
                 else "   the idle's"), file=out)
    print(f"  a step is {STEP_DEG} degCA; a cell reads {STEP_DEG} x cell "
          f"{m59img.DEG_OFFSET:+.0f} {CLOSED_OVER_DEG:+.2f} degBTDC on the "
          "ECU's frame; the last row stands for every speed above it, the "
          "first and last columns for every load beyond them", file=out)


def report_closed_cells(cells, first="the original", second="this one",
                        out=sys.stdout):
    for (rpm, load), (old, new) in sorted(cells.items()):
        print(f"  {rpm:5d} rpm, load {load:3d}: {old:3d} -> {new:3d}  "
              f"({new - old:+d} steps, {STEP_DEG * (new - old):+.2f} deg)", file=out)
    if not cells:
        print(f"  none: {first} and {second} hold the same released-pedal "
              "table", file=out)


def report_closed_step(named, cv, points=CLOSED_POINTS, out=sys.stdout):
    """What the spark falls by when the closed-throttle flag turns on,
    one column an image: `named` = [(name, main map rows, table rows,
    the table's load axis)]; and where each table stands furthest over
    the main map from its second column and 1,800 rpm on."""
    print("  the spark's step as the closed-throttle flag turns on, degCA "
          "(the main map's by the code's sum less the table's; before the "
          "intake-air map and the coolant's):", file=out)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:len(named)]
    for letter, (name, _, _, _) in zip(letters, named):
        print(f"    {letter} = {name}", file=out)
    print("      rpm   A6 " + "".join(f"{x:>8s}" for x in letters), file=out)
    for rpm, a6 in points:
        steps = [closed_step(rows, crows, cv, rpm, a6, loads)
                 for _, rows, crows, loads in named]
        print(f"    {rpm:5d}  {a6:3d} " + "".join(f"{x:8.2f}" for x in steps)
              + ("   <" if len(set(steps)) > 1 else ""), file=out)
    for letter, (_, rows, crows, loads) in zip(letters, named):
        step, rpm, a6 = closed_least_step(rows, crows, cv, loads)
        print(f"    {letter}: the least step from 1,800 rpm and load "
              f"{loads[1]} on {step:+.2f} degCA, at {rpm} rpm and load {a6}"
              + (" -- the table over the main map there" if step < 0 else ""),
              file=out)


def closed_least_step(rows, crows, cv, loads=CLOSED_LOAD):
    """(the least step, rpm, load) over the table's upper rows from its
    second column on, every 100 rpm and whole load: negative where the
    table stands over the main map between its cells."""
    return min((closed_step(rows, crows, cv, rpm, a6, loads), rpm, a6)
               for rpm in range(m59img.CLOSED_SPARK_FROM, CLOSED_RPM[-1] + 1, 100)
               for a6 in range(loads[1], loads[-1] + 1))


def report_line(named_rows, cv, points=FULL_LOAD, out=sys.stdout):
    """The spark along the full-throttle line, one column a map."""
    print("  full throttle by the code's sum, degBTDC: the main map and the curve on engine "
          "speed\n  alone -- before the intake-air map's part, at every engine speed (`air` "
          "shows it), and\n  before any knock retard:", file=out)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[:len(named_rows)]
    for letter, (name, _) in zip(letters, named_rows):
        print(f"    {letter} = {name}", file=out)
    print("      rpm   A6 " + "".join(f"{x:>8s}" for x in letters), file=out)
    for rpm, a6 in points:
        angles = [angle(rows, cv, rpm, a6) for _, rows in named_rows]
        print(f"    {rpm:5d}  {a6:3d} " + "".join(f"{x:8.2f}" for x in angles)
              + ("   <" if len(set(angles)) > 1 else ""), file=out)


def report_best(img, out=sys.stdout, points=FULL_LOAD, air_c=BEST_AIR):
    """How far the spark at full throttle stands from the ECU's best."""
    rows, air, best, cost = grid(img), air_grid(img), best_grid(img), best_cost(img)
    print("  full throttle: the steps (0.75 degCA) the spark stands after the ECU's own best, "
          "by the\n  intake air, and what " + " / ".join(map(str, BEST_STEPS)) +
          " steps earlier bring by its curve, % of "
          "torque", file=out)
    print("      rpm   A6 " + "".join(f"{c:>5d} C" for c in air_c)
          + f"     at {air_c[0]} C                   at {air_c[-1]} C", file=out)
    for rpm, a6 in points:
        after = [after_best(rows, air, best, rpm, a6, c) for c in air_c]
        print(f"    {rpm:5d}  {a6:3d} " + "".join(f"{x:7d}" for x in after)
              + "".join("     " + " / ".join(f"{brings(cost, x, n):3.1f}" for n in BEST_STEPS)
                        for x in (after[0], after[-1])), file=out)


#: `best`'s second table: the loads a pedal short of the floor stands at
BEST_AT_RPM, BEST_AT_LOAD = (3500, 4000, 4600, 5000, 5400), tuple(range(90, 151, 10))


def report_best_load(img, out=sys.stdout, c=BEST_AIR[0]):
    """The same by load: where under full throttle nothing is left to gain
    (the tuning's spark begins at `m59tune.SPARK_FROM` for it)."""
    rows, air, best = grid(img), air_grid(img), best_grid(img)
    print(f"  the same by the load, in air of {c} C (0: at the best, under it: before the best)",
          file=out)
    print("      rpm  A6 " + "".join(f"{a:6d}" for a in BEST_AT_LOAD), file=out)
    for rpm in BEST_AT_RPM:
        print(f"    {rpm:5d}     " + "".join(f"{after_best(rows, air, best, rpm, a, c):6d}"
                                             for a in BEST_AT_LOAD), file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="The engine ECU's main spark map: show it, read the "
                    "full-throttle line, make a recipe from cells named by "
                    "engine speed and load.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show", help="the whole map")
    s.add_argument("orig", metavar="FILE")
    s.add_argument("--recipe")
    s.add_argument("--against", metavar="NAME2",
                   help="the cells --recipe and NAME2 differ in")
    s.add_argument("--deg", action="store_true",
                   help="degBTDC by the code's sum in place of the bytes")
    s = sub.add_parser("diff", help="another image's cells apart from "
                                    "the original's")
    s.add_argument("orig")
    s.add_argument("file")
    s = sub.add_parser("cells", help="a recipe's cells in the map, no image")
    s.add_argument("names", nargs="+", metavar="NAME")
    s = sub.add_parser("line", help="the spark along the full-throttle line")
    s.add_argument("orig")
    s.add_argument("--recipe", nargs="+", default=[], metavar="NAME")
    s.add_argument("--at", nargs="+", default=[], metavar="RPM:A6")
    s = sub.add_parser("air", help="the intake-air map: what it takes off "
                                   "the spark")
    s.add_argument("orig", metavar="FILE")
    s.add_argument("--recipe")
    s = sub.add_parser("warm", help="the released pedal's spark by the intake "
                       "air: what warm air takes off the idle's spark")
    s.add_argument("orig", metavar="FILE")
    s.add_argument("--recipe")
    s = sub.add_parser("best", help="how far the spark at full throttle "
                       "stands from the ECU's own best, and what a step brings")
    s.add_argument("orig", metavar="FILE")
    s.add_argument("--recipe")
    s = sub.add_parser("cut", help="the overrun's fuel cut: the bytes that "
                       "arm it, and a recipe's turn of them run at the desk")
    s.add_argument("orig", metavar="FILE")
    s.add_argument("--recipe")
    s = sub.add_parser("cap", help="the map the load's cap comes from, and "
                       "the cap by the ECU's own routine run at the desk")
    s.add_argument("orig", metavar="FILE")
    s.add_argument("--recipe")
    s = sub.add_parser("closed", help="the released-pedal table: the spark "
                       "with the closed-throttle flag set, and the step to "
                       "the main map")
    s.add_argument("orig", metavar="FILE")
    s.add_argument("--recipe")
    s = sub.add_parser("recipe", help="a new recipe: BASE with other cells")
    s.add_argument("name")
    s.add_argument("orig")
    s.add_argument("--from", dest="base", required=True, metavar="BASE")
    s.add_argument("--set", nargs="+", default=[], metavar="RPM:LOAD=VALUE")
    s.add_argument("--step", nargs="+", default=[], metavar="RPM:LOAD=+-N")
    s.add_argument("--air", nargs="+", default=[], metavar="RPM:C=VALUE",
                   help="cells of the intake-air map: its row and its "
                        "column in whole degC")
    s.add_argument("--closed", nargs="+", default=[], metavar="RPM:LOAD=VALUE",
                   help="cells of the released-pedal table, rows 1800, 3000 "
                        "and 4000 rpm by the table's load (22, 30, 36, 44, "
                        "or --closed-load's): a byte, or `orig`")
    s.add_argument("--closed-load", metavar="22,L,L,44",
                   help="the released-pedal table's load axis with its two "
                        "inner columns moved; --closed then names its cells "
                        "by these")
    s.add_argument("--cut-load", type=int, metavar="A6",
                   help="the overrun's fuel cut armed only with the flag "
                        "set and the load at A6 or under")
    s.add_argument("--cap", nargs="+", default=[], metavar="RPM:PLATE=VALUE",
                   help="cells of the map the load's cap comes from, the "
                        "plate in whole degrees (40 to 80 by five): a byte, "
                        "`orig` or `rowRPM`")
    s.add_argument("--release", type=int, metavar="N",
                   help="the image's own release on 0x6B2, where BASE "
                        "carries one (a ...-tel6 image or later)")
    s.add_argument("--why", default="", help="a line kept with the recipe")
    s.add_argument("--beyond", action="store_true",
                   help=f"allow a cell more than {MOST_OVER} steps over the "
                        f"original's or {MOST_UNDER} under")
    s.add_argument("--write", action="store_true",
                   help="store it in spark_recipes.json")
    a = ap.parse_args(argv)
    try:
        return run(a)
    except BrokenPipeError:                 # `| head`
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0
    except (ValueError, OSError) as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 1


def report_warm(named, out=None):
    """The released pedal's spark by the intake air (`m59img.WARM_SPARK`)
    of each (name, image): its three bytes, and what it takes off the
    spark at whole temperatures, by the ECU's own lookup."""
    out = out or sys.stdout
    at = (20, 30, 40, 45, 50, 55, 60, 65, 70, 80, 90)
    print(f"the released pedal's spark by the intake air, 0x{m59img.WARM_SPARK:05X}: "
          f"points at {' / '.join(f'{p:g}' for p in m59img.WARM_SPARK_POINTS)} degC, "
          f"{STEP_DEG} deg a step from {m59img.AIR_SPARK_NEUTRAL}; the idle and the overrun, "
          f"not the held pedal", file=out)
    print(f"  {'degC of the intake air':<44}" + "".join(f"{c:>6}" for c in at), file=out)
    for name, img in named:
        took = [STEP_DEG * (m59img.warm_at(img, round((c + 48) / 0.75)) - m59img.AIR_SPARK_NEUTRAL)
                for c in at]
        label = f"{name[-30:]} ({' '.join(map(str, m59img.warm_curve(img)))})"
        print(f"  {label:<44}" + "".join(f"{v:>+6.1f}" if v else f"{'0':>6}" for v in took), file=out)


def whose(path, img):
    """What to call an image file: the original, or its name and hash."""
    digest = hashlib.sha256(img).hexdigest()
    if digest == m59img.ORIGINAL_SHA256:
        return "the original"
    return f"{os.path.basename(path)}, not the original (sha256 {digest[:12]}...)"


def run(a, out=None):
    out = out or sys.stdout
    known = m59img.RECIPES
    if a.cmd == "cells":
        for name in a.names:
            if name not in known:
                raise ValueError(f"no recipe {name!r}")
            print(f"{name}: the spark map's cells apart from the original", file=out)
            report_cells(cells_of(name), second=name, out=out)
        return 0
    orig = m59img.load(a.orig)
    cv = curve(orig)
    for name in ([a.recipe, a.against] if a.cmd == "show" else
                 [a.recipe] if a.cmd in ("air", "best", "closed", "cut", "cap", "warm") else
                 a.recipe if a.cmd == "line" else
                 [] if a.cmd == "diff" else [a.base]):
        if name and name not in known:
            raise ValueError(f"no recipe {name!r}")
    if a.cmd == "diff":
        other = m59img.load(a.file)
        if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
            raise ValueError(f"{a.orig} is not the original image")
        rows, mine = grid(other), grid(orig)
        apart = {(RPM[i], LOAD[j]): (mine[i][j], rows[i][j])
                 for i in range(16) for j in range(16)
                 if mine[i][j] != rows[i][j]}
        print(f"the main spark map of {os.path.basename(a.file)} (sha256 "
              f"{hashlib.sha256(other).hexdigest()[:12]}...), the cells apart "
              "from the original starred:", file=out)
        report_map(rows, apart, None, out)
        report_cells(apart, second=os.path.basename(a.file), out=out)
        return 0
    if a.cmd == "show":
        rows = grid(image(orig, a.recipe))
        cells = cells_of(a.recipe) if a.recipe else {}
        print(f"the main spark map, 0x{m59img.SPARK_MAP:05X}: engine speed by "
              f"load A6, {'degBTDC by the code' if a.deg else '0.75 deg a step'}"
              f" -- {a.recipe or whose(a.orig, orig)}", file=out)
        report_map(rows, cells, cv if a.deg else None, out)
        if a.recipe:
            print("the cells apart from the original (starred):", file=out)
            report_cells(cells, second=a.recipe, out=out)
        if a.against:
            other = grid(image(orig, a.against))
            apart = {(RPM[i], LOAD[j]): (other[i][j], rows[i][j])
                     for i in range(16) for j in range(16)
                     if other[i][j] != rows[i][j]}
            print(f"the cells apart from {a.against} (its value first):", file=out)
            report_cells(apart, a.against, a.recipe or "the original", out)
        return 0
    if a.cmd == "air":
        rows = air_grid(image(orig, a.recipe))
        cells = air_cells_of(a.recipe) if a.recipe else {}
        print(f"the spark's intake-air map, 0x{m59img.AIR_SPARK_MAP:05X}: "
              f"engine speed by the intake air -- {a.recipe or whose(a.orig, orig)}",
              file=out)
        report_air(rows, cells, out)
        named = [(whose(a.orig, orig), air_grid(orig))]
        if a.recipe:
            print("the cells apart from the original (starred):", file=out)
            report_air_cells(cells, second=a.recipe, out=out)
            named.append((a.recipe, rows))
        report_air_line(named, out=out)
        return 0
    if a.cmd == "warm":
        report_warm([(whose(a.orig, orig), orig)]
                    + ([(a.recipe, image(orig, a.recipe))] if a.recipe else []), out)
        return 0
    if a.cmd == "best":
        print(a.recipe or whose(a.orig, orig), file=out)
        report_best(image(orig, a.recipe), out)
        report_best_load(image(orig, a.recipe), out)
        return 0
    if a.cmd == "cut":
        if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
            raise ValueError(f"{a.orig} is not the original image")
        print(a.recipe or whose(a.orig, orig), file=out)
        report_cut(orig, image(orig, a.recipe), out)
        return 0
    if a.cmd == "cap":
        img = image(orig, a.recipe)
        print(f"the load cap's map, 0x{min(m59img.CAP_MAPS):05X} and its twin: "
              "engine speed by the throttle's angle, a load a cell -- "
              f"{a.recipe or whose(a.orig, orig)}", file=out)
        report_cap(orig, img, out)
        return 0
    if a.cmd == "closed":
        img = image(orig, a.recipe)
        crows = closed_grid(img)
        cells = closed_cells_of(a.recipe) if a.recipe else {}
        print(f"the released-pedal spark table, 0x{m59img.IDLE_TABLE:05X}: "
              "engine speed by load A6, the spark with the closed-throttle "
              f"flag set -- {a.recipe or whose(a.orig, orig)}", file=out)
        report_closed(crows, cells, out, closed_load(img))
        named = [(whose(a.orig, orig), grid(orig), closed_grid(orig), closed_load(orig))]
        if a.recipe:
            print("the cells apart from the original in the rows above the "
                  "idle's (starred):", file=out)
            report_closed_cells(cells, second=a.recipe, out=out)
            named.append((a.recipe, grid(img), crows, closed_load(img)))
        report_closed_step(named, cv, out=out)
        return 0
    if a.cmd == "line":
        points = FULL_LOAD
        if a.at:
            points = []
            for spec in a.at:
                m = re.fullmatch(r"(\d+):(\d+)", spec)
                if not m:
                    raise ValueError(f"{spec!r}: write RPM:A6")
                points.append((int(m.group(1)), int(m.group(2))))
        named = [(whose(a.orig, orig), grid(orig))] + [
            (n, grid(image(orig, n))) for n in a.recipe]
        report_line(named, cv, points, out)
        return 0
    if a.write and not a.why.strip():
        raise ValueError("--write needs --why: a line on what the recipe is "
                         "for, kept with it")
    base_rows, orig_rows = grid(image(orig, a.base)), grid(orig)
    changed = edits(a.set, a.step, base_rows, orig_rows)
    base_air = air_grid(image(orig, a.base))
    air = air_edits(a.air, air_grid(orig))
    base_closed = closed_grid(image(orig, a.base))
    base_loads = closed_load(image(orig, a.base))
    loads = base_loads
    if a.closed_load:
        if not re.fullmatch(r"\d+(,\d+)*", a.closed_load):
            raise ValueError(f"{a.closed_load!r}: write the four loads, "
                             "22,L,L,44")
        loads = tuple(int(x) for x in a.closed_load.split(","))
        m59img.closed_load_cells(list(loads))
    closed = closed_edits(a.closed, closed_grid(orig), loads)
    entry, img, rows = make(orig, a.name, a.base, changed, a.why, a.beyond,
                            air, closed, a.release,
                            loads if a.closed_load else None, a.cut_load,
                            cap_edits(a.cap, cap_grid(orig)) if a.cap else None)
    apart = {k: (base_rows[RPM.index(k[0])][LOAD.index(k[1])], v)
             for k, v in changed.items()
             if base_rows[RPM.index(k[0])][LOAD.index(k[1])] != v}
    print(f"{a.name}: {a.base} with {len(apart)} cells of the spark map "
          "moved (its value first)", file=out)
    report_cells(apart, a.base, a.name, out)
    for line in odd(rows, apart):
        print(f"  note: {line}", file=out)
    report_line([(a.base, base_rows), (a.name, rows)], cv, out=out)
    if air:
        air_apart = {k: (base_air[AIR_RPM.index(k[0])][AIR_C.index(k[1])], v)
                     for k, v in air.items()
                     if base_air[AIR_RPM.index(k[0])][AIR_C.index(k[1])] != v}
        print(f"  and {len(air_apart)} cells of the intake-air map (its value "
              "first)", file=out)
        report_air_cells(air_apart, a.base, a.name, out)
        report_air_line([(a.base, base_air), (a.name, air_grid(img))], out=out)
    if closed or loads != base_loads:
        shut = {k: (base_closed[CLOSED_RPM.index(k[0])][loads.index(k[1])], v)
                for k, v in closed.items()
                if base_closed[CLOSED_RPM.index(k[0])][loads.index(k[1])] != v}
        if loads != base_loads:
            print("  and the released-pedal table's load axis "
                  f"{', '.join(map(str, loads))} for its "
                  f"{', '.join(map(str, base_loads))}", file=out)
        print(f"  and {len(shut)} cells of the released-pedal table (its "
              "value first)", file=out)
        report_closed_cells(shut, a.base, a.name, out)
        report_closed_step([(a.base, base_rows, base_closed, base_loads),
                            (a.name, rows, closed_grid(img), loads)], cv, out=out)
    if a.cut_load is not None:
        report_cut(orig, img, out)
    if a.cap:
        print("  and the load cap's map (the cells apart from the original "
              "starred)", file=out)
        report_cap(orig, img, out)
    print(f"  sha256 {hashlib.sha256(img).hexdigest()}  (verify: OK)", file=out)
    if a.write:
        store(a.name, entry)
        print(f"  stored in {os.path.basename(m59img.SPARK_RECIPES)}: from now "
              f"`m59img.py shaped ORIG OUT --recipe {a.name}` and "
              f"`flash_m59.py write ... --recipe {a.name}` know it -- commit "
              "the file; a proposal until the owner names it", file=out)
    else:
        print("  not stored: --write keeps it", file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
