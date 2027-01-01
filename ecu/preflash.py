#!/usr/bin/env python3
"""The gate before a write: an image run whole at the desk, and its verdict.

Not the canfuel firmware: this is for the car's own engine ECU (README,
*The gate before a write*; the owner, 23/12/2026). Every image that is to
be written runs first on `m59ecu.py`, the whole ECU at the desk, from its
reset, with the interrupts coming where they come:

    python3 ecu/preflash.py IMAGE ORIG --before THE_IMAGE_IN_THE_CAR \\
        [--changes "RPM-RPM" | --changes maps] --recipe NAME [--write]

`--before` is held to spark and injection beside it, cylinder by cylinder;
where they may differ is said by `--changes`, engine speeds, or `maps`: at
every point by as much as the two images' own maps (the main spark, the
spark by the intake air, the fuel by cylinder) say, and no more -- the way
for an image that moves them over the whole range. `--write`
stores the verdict under the image's SHA-256 in `preflash.json`;
**`flash_m59.py write` sends nothing without a passed one** made by the
checks as they stand (`FORMAT`). **Every check runs at the car's own pace**
(*the maintainer*, 24/12/2026; `Ecu.pace()`, what an `Ecu` starts at): none
asks for the desk's quicker one, and one goes slower for its last part (`law`). **The air is the load the car has** at that
engine speed (`IDLE`, `FULL`), and every cell the image moves in the spark's
and the fuel's maps is stood on (`cells`). **A reading of the maps is one or
the check fails** (`OffThePoint`): where the ECU has gone over to something
else than its maps the reason is said by name and nothing is compared. They
are the cloud's; the laptop only looks the verdict up. **One check runs
nothing** (`places`): the image is its recipe's byte for byte, which is why
a verdict needs `--recipe`, and none of its own bytes lies at or past its
bank's bound. **And one weighs it** (`budget`): what its own frames take
of the bus and its own code of the processor, each under a ceiling
(`BUS_CEILING`, `CPU_CEILING`); with the figures of the other checks that
measure -- the flash, the kept RAM, the stack, a pass -- they are stored
with the verdict as its `budget`, which `budgets.py` writes into the
repository's README.

What it does not show is in the README: the write itself, the electrics, the
engine's answer. The lambda loop at work is shown where a setting of the
idle's moves it -- the front probe's threshold (`richer`), on the desk's own
engine (`m59loop.py`), which is a model and no car. `firstlook.py` and the
first drive stay.

`python3 ecu/preflash.py --verdict SHA256` prints what is stored.
Reads the owner's images, and the desk's side file that lies beside the
original (`m59ecu.extras`): none is in the repository, and **without the side
file there is no verdict**. Standard library only.
"""
import argparse
import bisect
import collections
import datetime
import hashlib
import itertools
import json
import math
import multiprocessing
import os
import random
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59bus            # noqa: E402
import m59ecu            # noqa: E402
import m59tel as t       # noqa: E402
import m59try as y       # noqa: E402
import m59tune as tune   # noqa: E402
import m96cpu            # noqa: E402
import m96dis            # noqa: E402
import m59img            # noqa: E402
from m59img import ORIGINAL_SHA256  # noqa: E402

FORMAT = 22                         # raised when a check is added or made harder: an older
#                                     verdict is then no verdict
VERDICTS = os.path.join(HERE, "preflash.json")
FACTORY = (0x280, 0x288, 0x480, 0x488)
STATUS = 0x6B2
ASK = 0x6B8
# the sensors, by the multiplexer and the channel, ten bits each; the air mass
# meter hangs on the converter's channel 0 itself and is read every millisecond
# wherever the multiplexer stands, the knock's on channel 7 likewise
AIR, INTAKE, PLATE, FRONT, COOLANT, KNOCK = 0, (0, 2), (0, 4), (0, 1), (4, 5), 7
SHUT, HALF, OPEN = 870, 600, 100     # the throttle plate's
INTAKE_AT = {0: 668, 10: 570, 20: 476, 40: 312, 50: 257, 60: 209, 75: 142, 90: 101}  # degC: the reading
QUIET = 60                           # no knock: at 512 the control stands at its last step, 15 degCA, on all four
WARM = {COOLANT: 100, INTAKE: 400, PLATE: SHUT, FRONT: 100, KNOCK: QUIET}
METER, NO_FLOW = 0x07D1C, 1600       # the meter's curve: a word for each of 256 readings, and no flow's
AIR_OF_LOAD = 2 * 1.685e-3           # the curve's units a load (`A6`) and rpm: twice `CD6E`'s (`busframes.LOAD_OF_AIR`)
#: the car's loads, by `A6` (`120` and `129`), as the meter has to have them:
#: the warm idle's 30, and at full throttle its 139 / 133 / 143 / 148 / 142 /
#: 141 / 130 from 2,500 rpm on, less the 1 to 9 % the ECU itself puts on the
#: meter's reading by engine speed and plate (`CD72`); under 2,500 rpm, never
#: held open on either, *reasoned*
IDLE = 30
HOLE = 36                           # an idle at which a coil's charge begins beside a tooth (README, *A hole in the coils' interrupt*)
FULL = {1000: 108, 1500: 113, 2000: 123, 2500: 132, 3000: 126, 3750: 134, 4600: 140, 5000: 135, 5500: 131, 6000: 119}
FED = 0x048A                        # the fuel factor the maps' lookup leaves, the firing order
LAMBDA = 0xC802                     # the lambda controller's word, 0x8000 = 1
METERED, CAP, LOAD = 0xCD70, 0xCA92, 0xCA90   # the load by the meter, the cap on it and what the two leave (`A6`
#                                     its whole units), words, 100 a unit
RETARD = (0xCDF7, 0xCDF9, 0xCDFB, 0xCDFD)   # the knock control's, 0.75 deg a step, the firing order
#: RAM our code may write, and nobody else's: the kept window, the frames'
#: own message objects (9 and 11 to 15, and 10's spare bytes), the bank latch, the
#: cylinders' fuel factors
OURS = ((t.KAM[0], t.KAM[1]), (0xE890, 0xE900), (t.LATCH, t.LATCH + 1),
        (0x048A, 0x048E))
#: and, in an image with a spark of each cylinder's own (`cyls()`; release 16 on), the
#: ECU's four bytes of it, which its own program only reads
OURS_CYL = (tune.CYL_TERM, tune.CYL_TERM + 4)
#: and, in one that counts the knock control's decisions (`counts()`; release 19 on), its
#: counts -- and the slots' bytes the ECU's own store of a retard put back writes, which
#: stands in our code there (`m59try.build_put`)
OURS_KNOCK = (t.K_CELLS, (0xCDEF, 0xCDF6))
#: and, in one that reads the crank's teeth on the fuel cut (`reads_teeth()`; release 19 as
#: it was built anew), its sums and what a pass keeps of a segment
OURS_TEETH = (t.TE_CELLS,)
STACK = (0x0400, 0x0500)            # the processor's own RAM: the stack from its top down
SPARE = 16                          # bytes to be left between the deepest stack and the RAM's use
#: what an image may take of the bus and of the processor beside the original
#: (`budget`; the owner, 26/12/2026: ceilings, on the processor and the bus above all)
BUS_BITS = 500_000                  # a second: the drive train's bus, by the image's own bit timing
BUS_CEILING = 8.0                   # % of them for our own frames: with the factory's four from this ECU, 9.6 %,
#                                     and the car's other units, 12.2 % (`134`'s unfiltered capture, 25/12/2026),
#                                     the bus stays under 30 %
CPU_CEILING = 4.0                   # % of the processor's time in our own bytes: where the loop has no time left a
#                                     pass's limit comes first (2.3 % make it 0.6 ms longer at 6,150 rpm, and it
#                                     may take `PASS_LIMIT` more); this is for where no pass shows what ours takes


class Image:
    """An image and what of it is ours: the bytes that are not the
    original's, the frames it sends, its release."""

    def __init__(self, img, orig):
        self.img, self.orig = bytes(img), bytes(orig)
        self.own = bytearray(a != b for a, b in zip(self.img, self.orig))
        # a byte of ours that happens to equal the erased flash is ours too
        gap = 0
        for i in range(1, len(self.own) - 1):
            if self.own[i]:
                if gap and gap < 8:
                    self.own[i - gap:i] = b"\x01" * gap
                gap = 0
            elif self.own[i - 1] or gap:
                gap += 1
        self.release = self.img[t.TEL6_DATA + 2] if self.own[t.TEL6_DATA + 2] else 0
        self.sends = self.release > 0
        self.kept = None                            # the kept RAM after two quiet starts
        self.recipe = None                          # its recipe's name, where one was given
        self.entry = {m96dis.logical(o) for o in range(0x2080, len(self.own)) if self.own[o]}

    def offset(self, e):
        pc = e.cpu.pc
        return pc if pc < 0xC000 else e.bank * 0x4000 + pc - 0xC000


_original = None                     # the owner's, while a check runs (`one()`): whose curve the car's meter has


def meter(img):
    """What the air mass meter reads at a load and an engine speed, by the
    original's curve -- the meter is the car's, whatever an image makes of its
    reading -- or `img`'s without one: the car's mean there, not its pulsing."""
    img = _original or img
    curve = [(img[METER + 2 * i] | img[METER + 2 * i + 1] << 8) - NO_FLOW for i in range(256)]

    def reading(load, rpm):
        air = AIR_OF_LOAD * load * rpm
        i = min(max(bisect.bisect_right(curve, air) - 1, 0), 254)
        part = (air - curve[i]) / max(curve[i + 1] - curve[i], 1)
        return min(max(int(4 * (i + part) + 2), 0), 1023)
    return reading


def full(rpm):
    """The car's load at full throttle, between the speeds of `FULL`."""
    at = sorted(FULL)
    i = min(max(bisect.bisect_right(at, rpm) - 1, 0), len(at) - 2)
    a, b = at[i], at[i + 1]
    return FULL[a] + (FULL[b] - FULL[a]) * min(max((rpm - a) / (b - a), 0), 1)


def word(e, a):
    return e.m[a] | e.m[a + 1] << 8


def engine(img, rpm=0, kept=None, ram=0, key=True, wait=0.5, watch=False, **sensors):
    """An ECU with the ignition on for `wait` seconds, then the crank. **The
    air is given as the load**, `e.load` in `A6`'s units, the warm idle's
    until a check says another: the meter reads what that is at the crank's
    speed. `watch`: every write into the kept window's page noted from the
    power on (`kept_written`)."""
    e = m59ecu.Ecu(img, ram=ram, analog={**WARM, **sensors.pop("analog", {})})
    e.load, reads = IDLE, meter(img)
    e.analog.setdefault(AIR, lambda e: reads(e.load, e.rpm))
    e.power(kept)
    if watch:
        watch_kept(e)
    e.run(wait)
    if rpm:
        if key:
            e.key()
        e.crank(rpm)
        e.run(1.2)
    return e


def watch_kept(e):
    """Every write into the kept window's page noted from now on."""
    e.wslow = bytearray(e.wslow)
    e.wslow[t.KAM[0] >> 8] = 1
    e.writes = []


def kept_written(e):
    """The bytes of the kept window that were given something since
    `watch_kept`: no instruction of the factory's names one, so they are
    ours. A nought does not count: our code clears the whole window where
    it finds it not its own, and a cell in use holds something sooner or
    later."""
    return sorted({a for a, v, _ in e.writes or () if t.KAM[0] <= a < t.KAM[1] and v})


def frame_bits(ident, data):
    """The bits a standard data frame takes on the bus, the stuffed ones
    among them: from its start bit to the seven of its end, and the three
    of the intermission behind it."""
    b = [0] + [ident >> i & 1 for i in range(10, -1, -1)] + [0, 0, 0] + [len(data) >> i & 1 for i in range(3, -1, -1)]
    for x in data:
        b += [x >> i & 1 for i in range(7, -1, -1)]
    crc = 0
    for bit in b:
        crc = (crc << 1 ^ (0x4599 if (crc >> 14 ^ bit) & 1 else 0)) & 0x7FFF
    b += [crc >> i & 1 for i in range(14, -1, -1)]
    stuffed, run, last = 0, 0, None
    for bit in b:
        run = run + 1 if bit == last else 1
        last = bit
        if run == 5:                                # a bit of the other kind behind five alike, and it counts on
            stuffed, last, run = stuffed + 1, 1 - bit, 1
    return len(b) + stuffed + 13                    # the CRC's delimiter, the ACK's two, the end's seven, the three


def settle(img):
    """The kept RAM as a car's stands: a first start on an empty one is
    logged by the ECU as a reset of its own, and our code then takes no
    request until the next; two seconds of a still crank after that."""
    k = engine(img, wait=0.3).ram()
    return engine(img, kept=k, wait=2.4).ram()


def own_reset(e):
    """The resets that are not the factory's own as the crank stops with
    the ignition on (its reason 0x72, on the original as well)."""
    return [r for r in e.resets if r[2] != 0x72]


def frames(e, since, ident=None):
    c = collections.defaultdict(list)
    for at, i, d in e.sent:
        if at >= since:
            c[i].append(d)
    return c if ident is None else c.get(ident, [])


def status(e, wait=0.25):
    """0x6B2 as last sent, after `wait` seconds more; None if none came."""
    since = e.time
    e.run(wait)
    got = frames(e, since, STATUS)
    return t.status6(got[-1]) if got else None


def four_of(image):
    """The image's own idle bytes, by the ECU's own status at a clean start."""
    s = status(engine(image.img, wait=0.05), 0.4)
    return s and s["four"]


def says_own(e, since, own, running=True, setting=0):
    """What is wrong with 0x6B6's page 9 since a time, on an image that
    sends it: its four the image's own, the idle's `setting` in force and no
    order, and, with the engine running, the A/D scan's place one in its
    table."""
    n = [d for d in frames(e, since)[m59bus.REST] if d[0] >> 4 == m59bus.OWN_PAGE]
    if not n:
        return ["no page 9 on 0x6B6"]
    if any(tuple(d[1:5]) != tuple(own) or d[6:] != bytes((setting, 0)) for d in n):
        return [f"page 9 {n[-1].hex()}, the image's four {own}, its idle's setting {setting}"]
    if running and any(m59bus.scan_age(d[5]) is None for d in n):
        return [f"page 9's scan {sorted({d[5] for d in n})}"]
    return []


def ask(e, data):
    return e.can.receive(ASK, bytes(data))


# ------------------------------------------------------------ the checks
# each: f(image, before, arg) -> (passed, words), with its figures third
# where it measures

def nothing_for(words):
    """What a check gives an image that has nothing for it to run on: passed,
    and in the verdict `run` false (format 15; the audit's A030.5) -- to
    format 14 its words alone told it."""
    return True, words, {"not_run": True}


def erased(img):
    """The bytes of an image that are erased flash: `FF` in runs of sixteen
    and more."""
    return sum(len(m.group()) for m in re.finditer(rb"\xff{16,}", img))


def erased_tail(orig, bank):
    """Where the erased flash at the end of a bank begins in the original."""
    at = bank + 1 << 14
    while at > bank << 14 and orig[at - 1] == 0xFF:
        at -= 1
    return at


def places(image, before, arg):
    """Where the image's own bytes lie; no instruction is run. Release 13's
    second build (26/12/2026) had the tuning's part of bank 8 five bytes
    over its bound, and every check that runs the image passed it.

    With the recipe named, the image is its recipe's byte for byte: nothing
    changed beside the cells and the code the recipe names, the sums and
    the identification as they have to be (`m59img.verify()`, what
    `flash_m59.py` holds before a write). And in every bank of the flash
    none of the image's bytes differs from the original at or past the
    bank's bound, which the module that fills the bank gives
    (`m59bus.bound()`): the bytes the processor may fetch ahead into, left
    erased as the original leaves them, and bank 8's `END`."""
    img, orig = image.img, image.orig
    bad, left = [], {}
    if image.recipe and image.recipe not in m59img.RECIPES:
        bad.append(f"no recipe {image.recipe!r}")
    elif image.recipe:
        bad += m59img.verify(orig, img, 0, recipe=image.recipe)
    for bank in range(3, len(img) >> 14):
        end, lim, tail = bank + 1 << 14, m59bus.bound(bank), erased_tail(orig, bank)
        if tail > lim:
            bad.append(f"bank {bank}: the original's own bytes reach its bound 0x{lim:05X}")
        over = [a for a in range(lim, end) if img[a] != orig[a]]
        if over:
            bad.append(f"bank {bank}: {len(over)} of the image's bytes at or past its bound 0x{lim:05X}, "
                       f"the last at 0x{over[-1]:05X}")
        ours = [a for a in range(tail, lim) if img[a] != orig[a]]
        if ours:
            left[bank] = lim - 1 - ours[-1]
    if bad:
        return False, "; ".join(bad)
    changed = sum(a != b for a, b in zip(img, orig))
    return True, ((f"the recipe's {changed:,} bytes and no other" if image.recipe
                   else f"no recipe named, its {changed:,} bytes held to none")
                  + "; none at or past a bank's bound, the bytes left under it by bank -- "
                  + (", ".join(f"{k}: {n}" for k, n in left.items())
                     or "nothing of the image's in a bank's erased end")), {
        "flash": {"size": len(img), "changed": changed, "erased": erased(img), "erased_original": erased(orig),
                  "left": {str(k): n for k, n in left.items()}},
        "cells": sorted(kept_cells(image))}


def start(image, before, arg):
    """The ignition on with the RAM as `arg` says; the crank after it."""
    ram = random.Random(arg) if isinstance(arg, int) and arg > 255 else arg
    e = engine(image.img, 800, ram=ram, wait=1.0)
    n = frames(e, e.time - 1.0)
    bad = [f"0x{i:03X} {len(n[i])} times a second" for i in FACTORY if not 97 <= len(n[i]) <= 103]
    words = f"{len(e.resets)} resets, the factory's four frames at their 100 a second"
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    if image.sends:
        s = status(e)
        own = four_of(image)
        if not s or not s["whole"]:
            bad.append("0x6B2 silent or not whole")
        elif s["four"] != own or s["source"] not in ("IMAGE", "FALLBACK"):
            bad.append(f"0x6B2 {s}")
        else:
            words += f", 0x6B2 {s['source']} with the image's four"
        if tuple(e.m[FED:FED + 4]) != own:
            bad.append(f"fed {tuple(e.m[FED:FED + 4])}")
        if image.release >= m59bus.OWN_RELEASE:
            bad += says_own(e, e.time - 0.8, own, setting=by_itself(image.img))
            words += ", and 0x6B6 says them as its own"
        if by_itself(image.img):
            words += f"; the idle at {y.words(by_itself(image.img))}, none kept"
    return not bad, "; ".join(bad) or words


AIR_CELLS = (0xC4CE, 0xCE9E, 0xC4D2, 0xC4D6)      # the learnt idle air: the working word (055.3), where an idle
AIR_AC = (0xC4DA, 0xC4DE)                         # began, the two kept cells of the A/C off; the A/C's two; and
AIR_REST = (0xC4D0, 0xC4D4, 0xC4D8, 0xC4DC)       # the four remainders
AIR_STEP, AIR_FLOOR = 512, 0x6C00                 # what an idle may add (`0x716E`), and the learning's own floor


def air_rest(image, before, arg):
    """**The learnt idle air as a start without kept memory leaves it**
    (format 14; `m59img.idle_air_of`: a recipe's `idle_air`, C77): the
    image's 54 bytes at `m59img.IDLE_AIR_AT` are the factory's or a
    recipe's and nothing else; after a power on with the RAM all 00, all
    FF and noise the working word, where an idle began and the two cells
    of the A/C off stand on the image's reset word, **the A/C's two on
    `8000`** (they can never stand under it: the learning's floor with the
    A/C on), the remainders at nought -- the original beside, every one at
    `8000` there. Then half a minute of a warm idle: the word within one
    of the ECU's steps of the reset, over its floor, and no fault filed
    that the original does not file."""
    try:
        word = m59img.idle_air_of(image.img)
    except ValueError as x:
        return False, str(x)
    bad = []

    def rest(img, ram):
        e = engine(img, 0, ram=random.Random(ram) if ram > 255 else ram, wait=1.0)
        return ([e.m[a] | e.m[a + 1] << 8 for a in AIR_CELLS], [e.m[a] | e.m[a + 1] << 8 for a in AIR_AC],
                [e.m[a] | e.m[a + 1] << 8 for a in AIR_REST], len(e.resets))
    for ram in (0x00, 0xFF, 1001):
        ours, ac, rem, resets = rest(image.img, ram)
        if ours != [word] * 4 or ac != [0x8000] * 2 or any(rem) or resets:
            bad.append(f"the RAM {ram}: {[f'{v:04X}' for v in ours]}, the A/C's {[f'{v:04X}' for v in ac]}, "
                       f"the remainders {rem}, {resets} resets")
    theirs, ac, rem, _ = rest(image.orig, 0xFF)
    if theirs != [0x8000] * 4 or ac != [0x8000] * 2 or any(rem):
        bad.append(f"the original's own reset is not read at the desk: {theirs}, {ac}, {rem}")

    def idle(img):
        e = engine(img, 800, wait=1.0)
        e.run(30.0)
        return e.m[AIR_CELLS[0]] | e.m[AIR_CELLS[0] + 1] << 8, set(filed(e)), len(e.resets)
    (now, faults, resets), (_, was_faults, _) = idle(image.img), idle(image.orig)
    if abs(now - word) > AIR_STEP or now < AIR_FLOOR or resets or faults - was_faults:
        bad.append(f"half a minute of a warm idle: the word {now:04X} from {word:04X}, {resets} resets, "
                   f"faults the original does not file {sorted(faults - was_faults)}")
    return not bad, "; ".join(bad) or (
        f"the reset word {word:04X}"
        + (", the factory's" if word == 0x8000 else f", {(0x8000 - word) // AIR_STEP} of the ECU's steps under "
           f"nought ({(0x8000 - word) * 0.00054:.2f} g/s)")
        + ": after a power on with the RAM all 00, all FF and noise the working word, where an idle began and "
          "the two cells of the A/C off stand on it, the A/C's two on 8000, the remainders at nought, as "
          f"the original's stand on 8000; after half a minute of a warm idle the word at {now:04X}, no fault "
          "the original does not file")


KEEPS, FAST = 500 / 47, 500 / 36    # ms: a pass that keeps to its 10 -- 47 bursts and more in half a second -- and
#                                     the most from 5,000 rpm on, where `in_time` holds it beside the original's
PASS_LIMIT = 0.8                    # ms a pass may take over the original's, where that keeps to its 10 no more


def passes(e, since):
    """How long a pass has taken since a time, ms: 0x280 opens each."""
    at = [a for a, i, _ in e.sent if i == 0x280 and a >= since]
    return 1000 * (at[-1] - at[0]) / (len(at) - 1) if len(at) > 1 else 999.0


def late(rpm, now, was):
    """Whether a pass takes longer than it may beside the original's, `was`,
    at the same speed and load. **Under 5,000 rpm the factory's own program
    is the measure**: where it keeps its 10 ms an image has to as well; at
    4,500 and a light load it takes 10.4 to 10.9 itself, 46 to 48 bursts in
    half a second, so that 47 there was a limit the original did not keep."""
    return now > may(rpm, was)


def may(rpm, was):
    """The longest a pass may take in the sweep, ms, beside the original's."""
    return FAST if rpm >= 5000 else KEEPS if was < 10.1 else was + PASS_LIMIT


def weighed(rpm, load, now, was, limit):
    """A pass as the verdict's budget keeps it: where, how long, the
    original's and the longest it may be."""
    return {"rpm": rpm, "load": load, "now": round(now, 2), "was": round(was, 2), "may": round(limit, 2)}


PASS_PHASES = (0.0, 0.0023, 0.0047, 0.0071)   # s: the moments of the ECU's 10 ms a run is begun at (format 18)


def by_phase(rpm, load, now, was):
    """(fits, words, the budget's row) of a pass weighed at several moments:
    `now` and `was` the image's and the original's runs, one a moment. **The
    means are set against each other and the runs' spread is kept** (format
    18; the audit's A035.7): to format 17 one run of each decided, and by the
    moment it began at it reads up to 0.08 ms either side of its mean -- the
    third build of release 19 passed its nearest point by 0.01 ms, a first mend
    of it, next to nothing more at full throttle, was refused by 0.04 at another.
    The limit is as it was, `PASS_LIMIT` over the original's."""
    n, w = sum(now) / len(now), sum(was) / len(was)
    row = weighed(rpm, load, n, w, w + PASS_LIMIT)
    row["runs"], row["from"], row["to"] = len(now), round(min(now), 2), round(max(now), 2)
    return n <= w + PASS_LIMIT, f"{n:.2f} ms ({min(now):.2f} to {max(now):.2f}; the original's {w:.2f})", row


def sweep(image, before, arg):
    """The engine through its speeds at one load, `arg` (load, plate), the
    original beside it."""
    speeds = (800, 1500, 2500, 3500, 4500, 5500, 6200, 1000)

    def through(img):
        e = engine(img, 800)
        e.load, e.analog[PLATE] = arg
        out = []
        for rpm in speeds:
            e.crank(rpm)
            e.run(0.25)
            since = e.time
            e.run(2.0)                              # a pass over 10 ms is not the same twice: +-0.3 ms in half a second
            out.append((frames(e, since), passes(e, since)))
        return e, out
    (_, factory), (e, ours) = through(image.orig), through(image.img)
    lines, bad, longer, slow = [], [], [], []
    for rpm, (_, was), (n, now) in zip(speeds, factory, ours):
        if max(now, was) >= 10.1:                   # the loop out of time: a pass shows what the image takes
            slow.append(weighed(rpm, "full throttle" if arg[1] == OPEN else "a light load", now, was,
                                may(rpm, was)))
        said = n[0x280][-1] if n[0x280] else bytes(8)
        got = (said[2] | said[3] << 8) / 4
        if abs(got - rpm) > 0.015 * rpm + 5:
            bad.append(f"{rpm} rpm said as {got:.0f}")
        rates = collections.Counter({i: len(n[i]) for i in n})
        four = [rates[i] for i in FACTORY]
        if late(rpm, now, was):
            bad.append(f"at {rpm} rpm a pass {now:.2f} ms, the original's {was:.2f}")
        if max(four) > min(203, min(four) + 2):
            bad.append(f"at {rpm} rpm {({hex(i): rates[i] for i in FACTORY})} in two seconds")
        if now >= 10.1:
            longer.append(f"{now:.1f} at {rpm:,} (the original's {was:.1f})")
        lines.append(rates)
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    own = sorted({i for r in lines for i in r} - set(FACTORY))
    bad += uneven(lines, own)
    if image.sends and not own:
        bad.append("none of our frames")
    e.crank(0)
    e.run(0.6)
    if own_reset(e):
        bad.append(f"as the engine stopped: {own_reset(e)[:2]}")
    return not bad, "; ".join(bad) or (
        "no reset to 6,200 rpm and back to a stop, a burst every 10 ms"
        + (f", but {', '.join(longer)} rpm" if longer else "")
        + "; each of our frames its share of them at every speed: "
        + (", ".join(f"0x{i:03X}" for i in own) or "none of ours")), {"passes": slow}


def uneven(lines, own):
    """What is wrong with our frames' numbers at each speed: every one but
    the status goes with the bursts, all or one in so many of them, so its
    share of them has to stand."""
    bad, bursts = [], [r[FACTORY[0]] for r in lines]
    for i in own:
        n = [r[i] for r in lines]
        share = sum(n) / max(sum(bursts), 1)
        if i != STATUS and any(abs(a - share * b) > 2 for a, b in zip(n, bursts)):
            bad.append(f"0x{i:03X} {n} of {bursts} bursts, two seconds at each speed")
    return bad


class Trace:
    """A run in which every instruction of ours is stepped by itself: what
    it writes, which of its registers an interrupt's handler changes under
    it, the stack. With `push` two interrupts are brought forward behind
    each of our instructions, once: the millisecond's (compare channel 10)
    and the five milliseconds' (11); the ECU is then put back as it stood,
    but for every fortieth."""

    def __init__(self, image, push=False):
        self.image, self.push = image, push
        self.seen, self.pushed = set(), set()
        self.strays, self.clash = {}, {}
        self.ours = OURS + ((OURS_CYL,) if cyls(image) else ()) + (OURS_KNOCK if counts(image) else ())
        if reads_teeth(image):
            self.ours += OURS_TEETH
        self.deep = 0x500
        self.live = 0
        self.kept = set()                   # the kept window's bytes our instructions gave something but nought

    def run(self, e, seconds):
        im, cpu, m = self.image, e.cpu, e.m
        end = cpu.states + int(seconds * m59ecu.STATES)
        plain = e.wslow
        watched = bytearray(b"\x01" * 256)
        scratch, back = {}, None
        while cpu.states < end:
            if not im.own[im.offset(e)]:
                e.run((end - cpu.states) / m59ecu.STATES, stop=im.entry)
                if cpu.states >= end:
                    break
                if not im.own[im.offset(e)]:
                    e.wslow = plain
                    cpu.step()
                    if cpu.sp > (back or 0x500):
                        scratch, back = {}, None
                    continue
            off = im.offset(e)
            self.seen.add(off)
            sp, before = cpu.sp, bytes(m[0x1A:0x100])
            if back is None or sp > back:
                scratch, back = {}, sp
            e.wslow, e.writes = watched, []
            cpu.log = True
            cpu.taken.clear()
            cpu.step()
            cpu.log = False
            e.wslow = plain
            wrote, e.writes = e.writes, None
            if cpu.taken:                           # a tooth's time stored by the PTS among them
                wrote = []
            for a, v, _ in wrote:
                if t.KAM[0] <= a < t.KAM[1] and v:
                    self.kept.add(a)
                if STACK[0] <= a < STACK[1] and a >= cpu.sp - 2:
                    continue
                if a >= 0x200 and not any(lo <= a < hi for lo, hi in self.ours):
                    self.strays.setdefault(a, off)
            for i, (x, y) in enumerate(zip(before, m[0x1A:0x100])):
                if x != y and not cpu.taken:
                    scratch[0x1A + i] = m[0x1A + i]
            self.deep = min(self.deep, cpu.sp)
            if self.push and off not in self.pushed and cpu.psw & m96cpu.I and e.m[8] & 1 and im.own[im.offset(e)]:
                self._push(e, off, scratch)

    def _push(self, e, off, scratch):
        cpu, m = e.cpu, e.m
        if not e.epa[10] or not e.epa[11]:
            return
        pc, bank, sp = cpu.pc, e.bank, cpu.sp
        held = {r: m[r] for r in scratch}
        for n in (10, 11):
            was = e.save()
            e.match(n)
            cpu.service()
            if cpu.pc != pc:                        # let in here
                self.pushed.add(off)
                for _ in range(20000):
                    cpu.step()
                    self.deep = min(self.deep, cpu.sp)
                    if cpu.pc == pc and e.bank == bank and cpu.sp == sp:
                        break
                else:
                    raise m59ecu.Fault(f"an interrupt at {off:05X} never came back")
                for r, v in held.items():
                    if m[r] != v:
                        self.clash.setdefault(r, off)
                self.live += 1
                if self.live % 40 == 0:             # now and then our code goes on behind it
                    continue
            e.back(was)


def traced(image, before, arg):
    """What our code writes, the interrupts, the stack: before the start
    with every kind of request, at the idle, at speed."""
    tr = Trace(image, push=True)
    bad = []
    if arg == "settings":
        if not tries(image):
            return nothing_for("the idle has one setting")
        e = at_idle(image)
        rough(e)
        asks = [(y.OP_TRY, 5, 25, 1, 2), (y.OP_STAND, 25), (y.OP_STAND, 0)]
        if richens(image):                  # the probe's compare by each of its two thresholds
            own = by_itself(image.img) & ~(y.RICH | y.HALF)
            asks += [(y.OP_STAND, own | y.RICH), (y.OP_STAND, own | y.RICH | y.HALF)]
        if restores(image):                 # the kept one dropped, and with none kept
            asks += [(y.OP_RESTORE,), (y.OP_RESTORE,)]
        for n, (op, *a) in enumerate(asks, 1):
            ask(e, tune.request(op, n, *a))
            tr.run(e, 1.6)
        if restores(image):
            at = restore_at(image.img)
            if at is None or at not in tr.seen or in_force(e) != by_itself(image.img):
                bad.append("the RESTORE was not run, or the idle is not the image's own behind it")
        if richens(image):
            stub = y.build_rich()[0]
            far = y.RICH_STUB + stub.labels["far"] - m96dis.logical(y.RICH_STUB)
            if not {y.RICH_STUB, far - 1, far} <= tr.seen:
                bad.append("the probe's compare was not run both as the image's own and with a threshold raised")
    elif arg == "stopped":
        e = engine(image.img, wait=0.3, kept=image.kept)
        for k, data in enumerate(requests(image, 1)):
            ask(e, data)
            tr.run(e, 0.45)
    else:
        e = engine(image.img, 800)
        rough(e)
        if arg == "driving":
            if image.sends and tunes(image):        # so that the correction's own way is run
                for n, (cell, step) in enumerate((("full 4000", -1), ("part 3000", -1), ("fuel 2 part", 1),
                                                  ("pace" if paced(image) else "fuel 3 high", 1))):
                    ask(e, tune.request(tune.OP_CELL, n + 1, tune.cell_names(image.release).index(cell), step))
                    e.run(0.2)
                if cyls(image):                     # and each cylinder's own spark's, bank 9's `cyl`:
                    for n, (c, step) in enumerate(((2, -1), (4, 1))):    # one later, one earlier (the guard's)
                        ask(e, tune.request(tune.OP_CELL, n + 5, tune.cell_of("cyl", c), step))
                        e.run(0.2)
            e.load, e.analog[PLATE] = 130, OPEN
        for k in range(3):
            if arg == "driving":
                e.crank((2400, 4200, 5600)[k])
            else:
                hold(e)
                for data in requests(image, 1)[k:k + 1]:
                    ask(e, data)
            tr.run(e, 1.6)
        if arg == "driving" and reads_teeth(image):  # and the pedal let go at speed: the fuel cut, the
            e.load, e.analog[PLATE] = TEETH_LOAD, SHUT  # teeth's part of every pass, bank 9's `teeth`
            e.drive(45)
            e.crank(TEETH_RPM)
            e.run(3.0)
            tr.run(e, 1.6)
            order = y.build_order()[0]
            at = order.labels["t_add"] - m96dis.logical(y.ORDER)
            # by its bytes: bank 9's code before it is longer or shorter in an image of another version
            added = image.img.find(bytes(order.code[at:at + 12]), y.ORDER, y.ORDER + len(order.code) + 256)
            if not e.m[t.CUT[0]] >> t.CUT[1] & 1 or added not in tr.seen:
                bad.append("the overrun's fuel cut did not come, or no segment's figure was added in it")
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    if tr.strays:
        bad.append("written outside our cells: "
                   + ", ".join(f"{a:04X} (from {o:05X})" for a, o in sorted(tr.strays.items())[:8]))
    astray = sorted(tr.kept - kept_cells(image))
    if astray:                                      # the next start would take the records for another's
        bad.append("a byte of the kept window given a value where the layout has no cell of ours: "
                   + ", ".join(f"{a:04X}" for a in astray[:8]))
    if tr.clash:
        bad.append("a handler changed a register our code was using: "
                   + ", ".join(f"{r:02X} (at {o:05X})" for r, o in sorted(tr.clash.items())[:8]))
    if tr.deep < stack_floor():
        bad.append(f"the stack down to {tr.deep:04X}")
    return not bad, "; ".join(bad) or (
        f"{len(tr.seen)} of our instructions run, an interrupt behind {len(tr.pushed)} of them"
        + (", the probe's compare by both of its thresholds among them" if arg == "settings" and richens(image)
           else "") + "; "
        f"nothing written outside our cells, no register of ours changed under it, the stack down "
        f"to {tr.deep:04X} of {STACK[0]:04X}-{STACK[1] - 1:04X}"), {"stack": tr.deep, "kept": sorted(tr.kept)}


def stack_floor():
    return VARIABLES + SPARE


#: the last byte of the processor's own RAM the factory's variables take
#: (0x0400 up: the teeth's times, the fuel factors, the timer's), read off
#: the original on the desk (`variables()`)
VARIABLES = 0x048D


def variables(orig):
    """The highest address under the stack the factory's program writes,
    the engine at the idle and at 6,000 rpm."""
    top = 0
    e = engine(orig, 800)
    for rpm in (800, 6000):
        e.crank(rpm)
        e.wslow[4] = 1
        e.writes = []
        low = 0x500
        end = e.cpu.states + m59ecu.STATES // 2
        while e.cpu.states < end:
            e.cpu.step()
            low = min(low, e.cpu.sp)
        top = max([top] + [a for a, _, _ in e.writes if STACK[0] <= a < low])
        e.wslow[4], e.writes = 0, None
    return top


# ---- the requests on 0x6B8

def requests(image, number):
    """One of each kind the image knows, the numbers from `number`."""
    if not image.sends:
        return []
    good = (128, 136, 132, 130)
    ops = [(t.OP_SET, good), (t.OP_SAVE, good), (t.OP_RESTORE, None)]
    if trims(image):
        ops.append((t.OP_FIX, None))
        ops.append((t.OP_RESTORE, None))
    out = [t.request6(op, four, number + i) for i, (op, four) in enumerate(ops)]
    if tunes(image):
        n = number + len(out)
        out += [tune.request(tune.OP_CELL, n, 1, -1), tune.request(tune.OP_KEEP, n + 1),
                tune.request(tune.OP_LOAD, n + 2, 1), tune.request(tune.OP_LOAD, n + 3, 0),
                tune.request(tune.OP_KEEP, n + 4)]
    if tries(image):
        n = number + len(out)
        out += [tune.request(y.OP_TRY, n, 0, 9, 1, 2), tune.request(y.OP_STAND, n + 1, 1),
                tune.request(y.OP_TRY, n + 2), tune.request(y.OP_STAND, n + 3)]
        if restores(image):
            out.append(tune.request(y.OP_RESTORE, n + 4))
    return out


def trims(image):
    """Whether the image trims the idle's bytes itself: the trim's code at
    `-tel8`'s place or at the later `-tel9`'s (`m59tel.TRIM9`, `TRIM13`)."""
    return any(image.own[a] and image.own[a + 1] for a in (t.TRIM, t.TRIM9, t.TRIM13))


def tunes(image):
    return image.own[tune.CODE] and image.own[tune.CODE + 1]


def kept_cells(image):
    """The bytes of the kept window the image's code has cells at, by the
    modules' own layout (`m59tel.py`): the two records and the mark of
    every image with a release, the trim's working cells where it trims,
    the tuning's room -- the idle's setting and its order in it -- where it
    tunes. The rest of the window the image's own code holds at nought, or
    takes its records for another's."""
    cells = set()
    if image.release:
        for at in t.SLOTS:
            cells |= set(range(at, at + t.RECORD))
        cells.add(t.MARK)
    if trims(image):
        cells |= set(range(*t.WORK))
    if image.recipe.endswith("-tel9") if image.recipe else tunes(image):    # an earlier version's code lies elsewhere
        cells |= set(range(*t.TUNE_ROOM))
    return cells


def cyls(image):
    """Whether each cylinder has a spark of its own: the factory's switch of
    that term left out (`m59tune.CYL_SWITCH`; release 16 on)."""
    return bytes(image.img[tune.CYL_SWITCH:tune.CYL_SWITCH + 3]) == tune.CYL_SWITCH_NEW


def holds(image):
    """Whether the lambda controller is held at nought while the full-load
    flag stands (`m59try.FULL_STUB`; release 16 on)."""
    return bool(image.own[y.FULL_STUB] and image.own[y.FULL_STUB + 1])


def tries(image):
    """Whether the idle has settings to try against each other (`m59try.py`)."""
    return all(image.own[a] and image.own[a + 1] for a in (y.TOOTH, y.ORDER))


def richens(image):
    """Whether the idle's settings have the front probe's threshold
    (`m59try.RICH`; release 13 on)."""
    return tries(image) and bool(image.own[y.RICH_STUB] and image.own[y.RICH_STUB + 1])


def restores(image):
    """Whether a request drops the idle's kept setting for the image's own
    (`m59try.OP_RESTORE`; release 13 on)."""
    return tries(image) and image.release >= y.RESTORE_FROM


#: The RESTORE's first instructions in bank 9: the operation's three bytes
#: held to nought, and the jump's opcode behind them.
RESTORE_BEGINS = bytes.fromhex("90F5F690F0F690F1F6D7")


def restore_at(img):
    """Where an image's own RESTORE begins, or None: found in the image by
    its first instructions, not by the present code's labels -- each
    version of the code (`tel9_code.json`) lays bank 9's part out anew,
    and release 13's is 39 bytes before release 14's."""
    end = y.ORDER + len(y.build_order()[0].code) + 256
    part = bytes(img[y.ORDER:end])
    at = part.find(RESTORE_BEGINS)
    if at < 0 or part.count(RESTORE_BEGINS) != 1:
        return None
    return y.ORDER + at


def by_itself(img):
    """The idle's setting an image runs where none is kept: `m59try.OWN`,
    erased flash in one that has none."""
    return img[y.OWN] if img[y.OWN] < y.MOST else 0


def asked(image, before, arg):
    """Good requests taken, bad ones not, a SAVE kept over the key; the
    engine stopped."""
    if not image.sends:
        return nothing_for("the image takes none")
    own, good = four_of(image), (128, 136, 132, 130)
    e = engine(image.img, wait=0.3, kept=image.kept)
    bad, n = [], 0

    def step(what, data, source, four, rejected=None, number=None):
        ask(e, data)
        s = status(e, 0.45)
        if (not s or not s["whole"] or s["source"] != source or s["four"] != tuple(four)
                or (rejected is not None and s["rejected"] != rejected)
                or (number is not None and s["number"] != number)):
            bad.append(f"{what}: {s}")
    step("nothing asked", bytes(8), "IMAGE", own)
    step("a SET", t.request6(t.OP_SET, good, 1), "TEMP", good, False, 1)
    step("a SET out of range", t.request6(t.OP_SET, (128, 141, 132, 130), 2), "TEMP", good, True)
    x = bytearray(t.request6(t.OP_SET, (130,) * 4, 3))
    x[7] ^= 1
    step("a SET with a wrong CRC", x, "TEMP", good)
    step("a SET a byte short", t.request6(t.OP_SET, (130,) * 4, 4)[:7], "TEMP", good)
    step("a SAVE", t.request6(t.OP_SAVE, good, 5), "SAVED", good, False, 5)
    kept = e.ram()
    e = engine(image.img, kept=kept, wait=0.05)
    step("the next start after a SAVE", bytes(8), "SAVED", good)
    step("a RESTORE", t.request6(t.OP_RESTORE, None, 6), "IMAGE", own, False, 6)
    kept = e.ram()
    e = engine(image.img, kept=kept, wait=0.05)
    step("the next start after a RESTORE", bytes(8), "IMAGE", own)
    if tunes(image):
        def tuned(what, data, kind, cells, refused=False):
            ask(e, data)
            e.run(0.45)
            r = record(e, image)
            if (not r["whole"] or r["kind"] != kind or r["refused"] != refused
                    or {i: v for i, v in enumerate(r["cells"]) if v} != cells):
                bad.append(f"{what}: {r}")
        begun = own_cells(image)                    # the image's own set: nought to release 16
        moved = {**begun, 1: -1}
        tuned("the tuning at the start", bytes(8), "DEFAULT", begun)
        tuned("a CELL", tune.request(tune.OP_CELL, 9, 1, -1), "TEMP", moved)
        tuned("two steps at once", tune.request(tune.OP_CELL, 10, 1, -3), "TEMP", moved, True)
        x = bytearray(tune.request(tune.OP_CELL, 11, 2, -1))
        x[7] ^= 0x80
        ask(e, x)
        tuned("a CELL with a wrong CRC", x, "TEMP", moved, True)
        tuned("a KEEP", tune.request(tune.OP_KEEP, 12), "KEPT", moved)
        e = engine(image.img, kept=e.ram(), wait=0.05)
        tuned("the next start after a KEEP", bytes(8), "KEPT", moved)
        if begun:                                   # set 0 is one request away, and the image's own another
            tuned("a LOAD of set 0", tune.request(tune.OP_LOAD, 13, 0), "TEMP", {})
            tuned("a LOAD of the image's own set", tune.request(tune.OP_LOAD, 14, own_set(image.img)), "TEMP", begun)
    cleared = ""
    if tunes(image):
        # the clearing's frame on the same identifier (`m59tel._clear`): whole it runs the
        # ECU's own clearing, counted in `CLEARED`; short it does not -- and from release 13
        # not behind a whole one either, whose last bytes the object still holds (the
        # audit's A016.4; to release 12 the length was not looked at)
        e = engine(image.img, kept=e.ram(), wait=0.3)
        key, counts = t.CLEAR_KEY, []
        for data in (key[:7], key, key[:7], key[:3], key[:7] + b"X", key):
            ask(e, data)
            e.run(0.3)
            counts.append(e.can.r[t.CLEARED - m59ecu.CAN])
        whole = image.release >= t.CLEAR_WHOLE_FROM
        if (counts[:2] != [0, 1] or counts[4] != counts[3] or counts[5] != counts[4] + 1
                or whole and counts != [0, 1, 1, 1, 1, 2]):
            bad.append(f"the clearing's frame of 7, 8, 7, 3 bytes, a wrong key and 8: {counts} clearings")
        s = status(e, 0.45)
        if not s or not s["whole"] or e.resets:
            bad.append(f"behind the clearing: {s}, resets {e.resets[:2]}")
        cleared = ("; the clearing's frame clears whole, and short it does not"
                   + ("" if whole else " -- but behind a whole one it does, as every release to 12"))
    return not bad, "; ".join(bad) or ("the good ones taken, one out of range, one with a wrong CRC and one a "
                                       "byte short not; a SAVE" + (" and a KEEP" if tunes(image) else "")
                                       + " there at the next start" + cleared)


def record(e, image):
    return tune.read(bytes(e.m[tune.TUNE:tune.TUNE + tune.SIZE]), image.release)


def damaged(image, before, arg):
    """The kept RAM damaged a bit at a time between two starts: `arg` of 4."""
    if not image.sends:
        return nothing_for("the image keeps nothing")
    own, saved = four_of(image), (128, 136, 132, 130)
    e = engine(image.img, wait=0.3, kept=image.kept)
    ask(e, t.request6(t.OP_SAVE, saved, 1))
    e.run(0.45)
    if tunes(image):
        ask(e, tune.request(tune.OP_CELL, 2, 1, -1))
        e.run(0.3)
        ask(e, tune.request(tune.OP_KEEP, 3))
        e.run(0.45)
    if tries(image):
        ask(e, tune.request(y.OP_STAND, 4, ANOTHER))
        e.run(0.45)
    kept = e.ram()
    rnd = random.Random(1)
    base = t.KAM[0] - m59ecu.RAM[0]
    size = t.KAM[1] - t.KAM[0]
    used = [i for i in range(size) if kept[base + i]]
    flips = [(i, b) for i in used for b in range(8)] + [(i, rnd.randrange(8)) for i in range(size)
                                                       if i not in used]
    bad, seen, stood = [], collections.Counter(), collections.Counter()
    for i, b in flips[arg::4]:
        k = bytearray(kept)
        k[base + i] ^= 1 << b
        e = engine(image.img, kept=k, wait=0.02)
        s = None
        for _ in range(4):
            s = s or status(e, 0.05)
        if not s or not s["whole"] or (s["source"], s["four"]) not in (
                ("SAVED", saved), ("FALLBACK", own), ("IMAGE", own)):
            bad.append(f"bit {b} of {t.KAM[0] + i:04X}: {s}")
        else:
            seen[s["source"]] += 1
        if tunes(image):
            r = record(e, image)
            cells = {j: v for j, v in enumerate(r["cells"]) if v}
            # the kept one, or nought behind a fault; the image's own where nothing kept is taken
            if r["whole"] and cells not in ({}, own_cells(image), {**own_cells(image), 1: -1}):
                bad.append(f"bit {b} of {t.KAM[0] + i:04X}: the tuning {cells}")
        if tries(image):
            # something foreign in the window: 0, and 0x6B2 says FALLBACK; its own pair not whole:
            # the image's own; a bit anywhere else: the kept one, untouched
            with t.tel9():
                foreign = t.evaluate6(k[base:base + size], image.img[t.TEL6_DATA:t.TEL6_DATA + 2], own)[3]
            want = (0 if foreign else by_itself(image.img) if t.KAM[0] + i in (y.KEPT, y.KEPT2) else ANOTHER)
            if in_force(e) != want or foreign and s and s["source"] != "FALLBACK":
                bad.append(f"bit {b} of {t.KAM[0] + i:04X}: the idle at {in_force(e)} for {want}")
            stood[y.words(want) + (", the window foreign" if foreign else "")] += 1
        if e.resets:
            bad.append(f"bit {b} of {t.KAM[0] + i:04X}: a reset")
    return not bad, "; ".join(bad[:4]) or (f"{len(flips[arg::4])} starts, each with one bit of the kept RAM "
                                           f"turned: {dict(seen)}, the saved four or the image's, never others"
                                           + (f"; the idle at {dict(stood)}, each as it should" if tries(image) else ""))


def cut(image, before, arg):
    """The ignition lost behind every write of a SAVE (0), a KEEP (1) or a
    STAND over another one (2) -- and, in an image that has it, of the
    RESTORE that drops a kept one."""
    if not image.sends or (arg and not (tunes if arg == 1 else tries)(image)):
        return nothing_for("nothing of the kind in the image")
    ok, words = cut_at(image, arg, False)
    if ok and arg == 2 and restores(image):
        ok, more = cut_at(image, arg, True)
        words = more if not ok else f"{words}; a RESTORE cut off: {more}"
    return ok, words


def cut_at(image, arg, restore):
    own, saved = four_of(image), (128, 136, 132, 130)
    e = engine(image.img, wait=0.3, kept=image.kept)
    if arg:
        ask(e, tune.request(tune.OP_CELL, 2, 1, -1) if arg == 1 else tune.request(y.OP_STAND, 2, ANOTHER))
        e.run(0.3)
    ask(e, tune.request(y.OP_RESTORE, 3) if restore else
        (t.request6(t.OP_SAVE, saved, 1), tune.request(tune.OP_KEEP, 3),
         tune.request(y.OP_STAND, 3, 0))[arg])
    shots, last = [], None
    end = e.cpu.states + m59ecu.STATES // 5
    lo, hi = t.KAM
    while e.cpu.states < end:                       # to the pass that takes it, then by the instruction
        pc = e.run(end / m59ecu.STATES - e.time, stop=image.entry)
        del pc
        for _ in range(4000):
            if not image.own[image.offset(e)]:
                break
            e.cpu.step()
            now = bytes(e.m[lo:hi])
            if now != last:
                shots.append(e.ram())
                last = now
        else:
            break
        if e.cpu.states < end:
            e.cpu.step()
    pick = shots if len(shots) <= 60 else shots[:30] + shots[-30:]
    bad, seen = [], collections.Counter()
    for i, k in enumerate(pick):
        e = engine(image.img, kept=k, wait=0.02)
        s = None
        for _ in range(4):
            s = s or status(e, 0.05)
        if not s or not s["whole"] or s["four"] not in (own, saved) or e.resets:
            bad.append(f"cut {i}: {s}")
        if arg == 2:
            s = in_force(e)
            seen[y.words(s)] += 1
            if s not in ((ANOTHER, by_itself(image.img)) if restore else
                         (ANOTHER, 0, by_itself(image.img))):
                bad.append(f"cut {i}: the idle at {s}")
        elif arg:
            r = record(e, image)
            cells = {j: v for j, v in enumerate(r["cells"]) if v}
            seen["with it" if cells.get(1) else "without"] += 1
            if not r["whole"] or cells not in ({}, own_cells(image), {**own_cells(image), 1: -1}):
                bad.append(f"cut {i}: the tuning {r}")
        elif s:
            seen[s["source"]] += 1
    if len(shots) < (3 if restore else 5):
        bad.append(f"only {len(shots)} writes seen: the request was not taken")
    return not bad, "; ".join(bad[:4]) or (f"the ignition lost behind {len(pick)} of {len(shots)} states of the "
                                           f"kept RAM: {dict(seen)} at the next start, nothing between")


def bus(image, before, arg):
    """The controller off the bus and back, a bit of the status in its RAM
    turned meanwhile (`arg`: which, None none), the engine at the idle."""
    e = engine(image.img, 800)
    own = four_of(image) if image.sends else None
    r = e.can.r
    obj = t.OBJ4 & 0xFF
    bad = []
    if image.sends and status(e) is None:
        return False, "0x6B2 silent before it"
    was = e.save()
    for bit in arg:
        e.back(was)
        e.can.bus_off()
        if image.sends:
            for n in range(9, 16):
                r[n << 4] = 0x55                    # the factory's set-up leaves the rest
            if bit is not None:
                r[obj + 7 + bit // 8] ^= 1 << bit % 8
        e.run(0.02)
        e.can.write(0, r[0] & ~1)
        e.run(0.05)
        if not image.sends:
            e.run(0.3)
            break
        s = status(e, 0.35)
        fed = tuple(e.m[FED:FED + 4])
        what = "no bit" if bit is None else f"bit {bit}"
        if not s:
            bad.append(f"{what}: 0x6B2 never came back, {fed} fed")
        elif not s["whole"] or s["four"] != own or fed != own:
            bad.append(f"{what}: {s}, {fed} fed")
        if tries(image) and (in_force(e), r[y.BLOCK & 0xFF]) != (by_itself(image.img), 0):
            bad.append(f"{what}: the idle at {in_force(e)}, its block {r[y.BLOCK & 0xFF]:02X}")
    n = frames(e, e.time - 0.3)
    if any(not n[i] for i in FACTORY):
        bad.append("the factory's frames did not come back")
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    return not bad, "; ".join(bad[:4]) or (f"{len(arg)} times off the bus and back, a bit of the status turned "
                                           f"meanwhile: 0x6B2 back each time, whole, the image's four fed"
                                           + (", the idle's setting its own" if tries(image) else ""))


def rough(e, share=0.012):
    """The crank slowing by the cylinders unequally: one rough, one calm."""
    e.shape = lambda h: (1 + 0.01 * math.cos(math.pi * h / 30)
                         + (share if 60 <= h < 120 else -share / 3))


def hold(e, seconds=60):
    """The conditions the trim asks for that a desk without an engine never
    meets: the lambda loop closed, the wheel's band learnt, the misfire
    detection counting."""
    m, end = e.m, e.time + seconds

    def again():
        m[t.LOOP[0]] |= 1 << t.LOOP[1]
        m[t.BAND] |= 1
        m[t.COUNTING] &= 0x7F
        if e.time < end:
            e.later(500, again)
    again()


def trimmed(image, before, arg):
    """The trim left to run a window and its step, the crank uneven: one
    step of the release's rule (`m59tel.trim_rule`) -- of one, of two from
    release 11, of three from release 13, whose window is a quarter as long
    and is looked at as often."""
    if not image.sends or not trims(image):
        return nothing_for("the image does not trim")
    own = four_of(image)
    rule = t.trim_rule(image.release)
    most = 1 + len(rule.far) if image.release >= m59bus.OWN_RELEASE else 1
    e = engine(image.img, 1180)
    watch_kept(e)                                   # from the running engine on: a first start tests the RAM
    rough(e)
    hold(e)
    bad = []
    s = None
    for _ in range(9 * 256 // rule.window):
        e.run(4.0 * rule.window / 256)
        s = status(e)
        if not s or not s["whole"]:
            bad.append(f"0x6B2 {s}")
            break
        if s["four"] != own:
            break
    else:
        bad.append("no step in 38 s")
    if s and not bad:
        d = [a - b for a, b in zip(s["four"], own)]
        if sorted(d) not in [[-n, 0, 0, n] for n in range(1, most + 1)]:
            bad.append(f"the step {d}")
        if image.release >= m59bus.OWN_RELEASE:
            bad += says_own(e, e.time - 0.8, own, setting=by_itself(image.img))
        e.crank(900)                                # under the maps' row of 1,000 rpm: nothing between
        e.run(1.0)
        if tuple(e.m[FED:FED + 4]) != s["four"]:
            bad.append(f"fed {tuple(e.m[FED:FED + 4])}, said {s['four']}")
        k = engine(image.img, kept=e.ram(), wait=0.05)
        s2 = status(k)
        if not s2 or s2["four"] != s["four"]:
            bad.append(f"the next start {s2}")
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    return not bad, "; ".join(bad) or (f"a step after {e.time:.0f} s, {own} to {s['four']} in the firing "
                                       f"order, fed at once, there at the next start"), {"kept": kept_written(e)}


# ---- spark and injection beside the image before

#: engine speed, load, plate: the pedal released at a load on either side of
#: the overrun's cut (`A6` 22), a light and a middling pedal, full throttle at
#: the car's own load
GRID = [(rpm, load, plate) for rpm in (1000, 1500, 2000, 2500, 3000, 3750, 5000, 6000)
        for load, plate in ((15, SHUT), (30, SHUT), (45, HALF + 150), (90, HALF), (FULL[rpm], OPEN))]
PARTS = 10
STEP_DEG = 0.75                         # a step of the spark's maps; a unit of the fuel's is 0.7 to 0.8 %
SPARK_LIMIT, FUEL_LIMIT = 0.4, 0.006    # deg, a part: one of either is caught


#: the highest crank speed the limiter leaves alone, on the original as on
#: ours: every injection whole for as long as it was run, 15 s; at 6,440 each
#: loses a quarter within a second and a half, at 6,480 one cylinder has none.
#: `A4` stands at 158 and 159 there, not quite half way between the maps' rows
#: of 6,200 and 6,520 rpm: the last row is read by its share in the lookup
HIGHEST = 6420


def centred(rpm):
    """The crank's speed in the middle of the unit an engine speed is in, of
    the byte the maps are looked up with (00A4, 40 rpm a unit, up to 0.7 % low
    at the top), so that it stands still; **at the most the highest the
    limiter leaves alone** (`HIGHEST`)."""
    return min(rpm // 40 * 40 + 20 + max(0, rpm - 3000) * 0.015, HIGHEST)


class OffThePoint(Exception):
    """The ECU was not on its maps where the gate meant to read them: said by
    name and the check failed, never averaged into a reading."""


#: what the ECU files for want of an engine and no map hangs on: a throttle
#: body that does not move (P1579, P1558, P1565; they come and go, and
#: `Ecu.key()` keeps the ECU from the substitute), and from 6,200 rpm misfires
#: (P0300 to P0304, P1300), the crank at the desk turning without a cylinder's
#: push -- spark and injection the same to 0.05 deg and 0.05 % before and after it
DESKS = {0x24, 0x27, 0x28, *range(0x12, 0x1E)}


def filed(e):
    """{the test's number: where its record stands} of the faults in the
    ECU's own memory, `DESKS` left out."""
    end = min(word(e, t.FAULTS_END), t.FAULTS_END)
    return {e.m[a]: a for a in range(t.FAULTS, end, 16) if e.m[a] not in DESKS}


def in_words(e, at):
    """A record of the fault memory by its code, as VCDS makes it of the
    record (README, *VCDS's fault reading, traced*), and what that means."""
    tools = os.path.join(HERE, "..", "tools")
    if tools not in sys.path:
        sys.path.insert(1, tools)
    import faultwords
    kinds, row = e.m[at + 1] & 0x0F or 1, t.CODES + 5 * e.m[at]
    code = e.flash[row] << 8 | e.flash[row + 5 - (kinds & -kinds).bit_length()]
    return f"P{code:04X}, {faultwords.words(code)}"


def on_maps(img, own=False, **sensors):
    """The engine the maps are read on, at 1,000 rpm, **the lambda controller
    held at one** and **the tuning at nought**: an image whose tuning begins
    on a numbered set of its own (`own_set`; release 17) has set 0 asked for
    first, as `bare` asks the idle's setting away -- what its own set does at
    the coils is `each`'s to read, with `own`. The front probe stands at one reading here: some ten
    seconds on the loop closes on it, runs the controller to its end, 1.25,
    and opens again, in each image at moments of its own -- 18 to 20 % of
    injection between two images whose maps said none. Held at the write
    (`Ecu.hold`) and not divided out of the pulses, for it moves within a
    reading. Nothing else is changed by it: until the loop closes the coils,
    the injections and every byte of the RAM are the same with it and without
    (release 11 at 2,500 rpm)."""
    e = engine(img, 1000, **sensors)
    e.hold(LAMBDA, 0x00)
    e.hold(LAMBDA + 1, 0x80)
    e.known = filed(e)
    if not own and own_set(img):
        ask(e, tune.request(tune.OP_LOAD, number(e), 0))
        e.run(0.25)
        if e.m[tune.TUNE] >> 4 or any(e.m[tune.TUNE + tune.CELLS_AT:tune.TUNE + tune.CRC_AT]):
            raise OffThePoint("the tuning did not go to nought")
    return e


def own_set(img):
    """The numbered set an image's tuning begins on by itself where that
    is not nought (release 17 on: each cylinder's own spark the image's
    default), else 0: by the image's own bytes, its code at the tuning's
    place and the default in its common area."""
    if _original is None or bytes(img[tune.CODE:tune.CODE + 2]) == bytes(_original[tune.CODE:tune.CODE + 2]):
        return 0
    return img[tune.DEFAULT_AT] if 0 < img[tune.DEFAULT_AT] < img[tune.COUNT_AT] <= tune.MOST_SETS else 0


def number(e):
    """A request's number the tuning takes next: one past the last taken."""
    return e.m[tune.TUNE + 1] % 255 + 1


def own_cells(image):
    """{cell: step} of the set the image's tuning begins on by itself
    (`own_set`), as its own bytes have it: {} to release 16."""
    num = own_set(image.img)
    at = tune.SETS_AT + tune.CELL_BYTES * num
    return {i: v for i, v in enumerate(tune.unpack(image.img[at:at + tune.CELL_BYTES])) if v} if num else {}


def beside_the_maps(point):
    """Whether the idle's settings have a part in what is read at `point`: the
    pedal released, under `m59try.TOP` -- the spark is then fired by time."""
    rpm, _, plate = point
    return plate == SHUT and 4 * rpm < y.TOP


def bare(e, point):
    """The setting an image runs by itself asked away (a STAND of 0) where it
    has a part in the reading; the ECU as it stood before that, else None.
    **Everywhere else the image is read as it runs in the car, its own setting
    in force**: that it has no part there is read with the rest."""
    if not by_itself(e.flash) or not beside_the_maps(point):
        return None
    was = e.save()
    ask(e, tune.request(y.OP_STAND, 255, 0))
    e.run(0.1)
    if in_force(e):
        raise OffThePoint("the idle's setting did not go to 0")
    return was


def off_the_maps(e, retards):
    """Why what `e` has just done is no reading of its maps, or None.
    `retards`: the four cells of the knock control's, as they stood through it.
    The case it was made for: with no engine to hear, the ECU judges both
    knock sensors dead at 5,000 rpm and full load, release 11 after 95 s, the
    original after 112, files P0327 and P0332 and puts 16 steps, 12 deg, into
    all four."""
    new = [at for n, at in filed(e).items() if n not in e.known]
    if new:
        return "the ECU has filed " + " and ".join(in_words(e, at) for at in new)
    if any(any(r) for r in retards):
        return f"the knock control holds the spark back, up to {max(max(r) for r in retards)} steps"
    fired = [len(f) for f in e.fuel]
    if max(fired) - min(fired) > 1:
        return "injections left out, {} / {} / {} / {} of cylinders 1 / 2 / 3 / 4".format(*fired)
    return None


#: the released pedal's table until a pedal has been held since the start; `IDLE_TABLE` after it
START_TABLE = 0x0B87B


def tables(m):
    """The maps in the spark as the ECU has just summed it (0x20EE1-0x21097),
    by the flags the sum goes by and leaves. **With the pedal released the
    released pedal's table alone** (`sparkmap.py closed`), under the overrun's
    fuel cut as well, and no step of the intake air's; with it held the main
    map and that step, over a load of 10."""
    left = m[0xD409]
    if left & 8:                                    # a table of a state no check has met
        return ()
    if m[0x8B] & 0x80:
        return (m59img.IDLE_TABLE if left & 4 else START_TABLE,)
    return (() if left & 2 else (m59img.SPARK_MAP,)) + ((m59img.AIR_SPARK_MAP,) if left & 1 or m[0x88] & 1 else ())


def turn(rpm):
    """No turn of the slow loop is longer, s: in it the ECU looks up the
    fuel's maps, the intake air's and the cap on the load. Release 11 at the
    car's pace: up to 0.10 s at 800 rpm, 0.25 at 3,000, 0.92 at 3,500 and a
    part load, 1.22 at 4,600 and full load, 0.83 at 6,200."""
    return 0.4 if rpm <= 3000 else 1.3


def outputs(e, rpm, load, plate):
    """The engine a second at one point (three with the plate shut: the
    overrun's cut waits 1.2; two and a half where the slow loop takes its
    time, `turn`), then eight tenths of a second of its outputs
    (`reading`)."""
    if plate == SHUT and rpm >= 1500:                # a pedal let go was held before
        e.load, e.analog[PLATE] = 50, HALF
        e.crank(rpm)
        e.run(0.6)
    e.load, e.analog[PLATE] = load, plate
    e.drive(rpm / 40 if rpm >= 1500 else 0)     # 3rd gear, about
    e.crank(centred(rpm))
    e.run(3.0 if plate == SHUT else 2.5 if turn(rpm) > 1 else 1.0)
    return reading(e, 0.8)


def reading(e, seconds):
    """What comes out in so many seconds: each cylinder's spark by the coils
    (the crank's degrees from half a turn's start) and pulse, their means; the
    load `A6` and the intake air's byte `9A` (0.75 degC a unit from -48) at
    the end; and the three bytes the maps are looked up with, `A4` (the engine
    speed, 40 rpm a unit), `A6` and `9A`, and the maps in the spark's sum
    (`tables`), at sixteen moments: what stands at the edge of a unit goes to
    and fro. Raises `OffThePoint` where the ECU was not on its maps."""
    e.coils.clear()
    e.fuel = [[], [], [], []]
    at, retards = [], set()
    for _ in range(16):
        e.run(seconds / 16)
        at.append((e.m[0xA4], e.m[0xA6], e.m[0x9A], tables(e.m)))
        retards.add(tuple(e.m[a] for a in RETARD))
    why = off_the_maps(e, retards)
    if why:
        raise OffThePoint(f"{40 * e.m[0xA4]} rpm at a load of {e.m[0xA6]}: {why}")
    return by_turn(e.coils), tuple(e.pulses()), e.m[0xA6], e.m[0x9A], at


def by_turn(coils):
    """Each half turn's mean spark by the coils, the crank's degrees from the
    half turn's start: four where every cylinder fired."""
    spark, was = collections.defaultdict(list), None
    for _, v, a in coils:
        if was is not None and v & ~was & 3:
            spark[int((a + 60) % 720 // 180)].append(a % 180)
        was = v
    return tuple(sum(s) / len(s) for _, s in sorted(spark.items()))


def fired(img, points):
    """`outputs` at each of `points`, the idle's own setting asked away for
    those alone that it has a part in (`bare`)."""
    e, out = on_maps(img), []
    for p in points:
        was = bare(e, p)
        out.append(outputs(e, *p))
        if e.resets:
            raise m59ecu.Fault(f"resets {e.resets[:2]}")
        if was:
            e.back(was)
    return out


def scatter(img, point, times=4):
    """One point read `times` times, the crank at another place to the
    program's millisecond each time: a tenth of a second at another speed
    moves it. **Each time from where the start ended**: at 3,000 rpm with the
    pedal released the ECU judges the knock sensors dead after 16 s
    (`off_the_maps`), and four readings one behind the other take 22."""
    e = on_maps(img)
    bare(e, point)
    was, out = e.save(), []
    for i in range(times):
        e.back(was)
        e.crank(point[0] * (1.013 + 0.004 * i))
        e.run(0.1)
        out.append(outputs(e, *point))
    return out


def apart(x, y):
    """The cylinders' largest difference in spark and in injection between
    two of `fired`; the injection's None where one alone has none."""
    if len(x[0]) != 4 or len(y[0]) != 4:
        return 999.0, None
    if min(x[1]) == 0 or min(y[1]) == 0:            # the overrun's cut
        fuel = 0.0 if max(x[1]) == max(y[1]) == 0 else None
    else:
        fuel = max((q / p - 1 for p, q in zip(x[1], y[1])), key=abs)
    return max((q - p for p, q in zip(x[0], y[0])), key=abs), fuel


def nearest(xs, ys):
    """The least `apart` of the readings `xs` against `ys`, or None where a
    pair stands within the limits."""
    def far(d):
        return 99 if d[1] is None else max(abs(d[0]) / SPARK_LIMIT, abs(d[1]) / FUEL_LIMIT)
    d = min((apart(x, y) for x in xs for y in ys), key=far)
    return d if far(d) > 1 else None


def looked_up(img, at, x, y):
    """A map's byte by the ECU's own lookup, its divisions cut off as the
    ECU's are, at the bytes its two axes had."""
    import cylfuel
    r, c, _, rows = m59img.table(img, at)
    return cylfuel.ecu_lookup(cylfuel._steps(list(r[2])), cylfuel._steps(list(c[2])), rows, x, y)


def maps_step(old, new, x, y):
    """What the two images' own maps change at a point, by the ECU's
    lookups at the bytes each of the readings `x` (of `old`) and `y` had,
    their means: (degrees of spark, + earlier, all four alike; the
    injection's ratio for cylinders 1, 2, 3, 4, as `Ecu.pulses` has them).
    **The spark by the maps the ECU itself had in its sum** (`tables`), not
    by the plate; and by none where the two summed others: that one image
    takes the released pedal's table where the other takes the main map is
    no map's doing, and has to stand out."""
    import cylfuel
    steps, fuel = [], []
    for img, r in ((old, x), (new, y)):
        steps.append(sum(looked_up(img, at, n, air if at == m59img.AIR_SPARK_MAP else load)
                         for n, load, air, summed in r[4] for at in summed) / len(r[4]))
        rows = cylfuel.maps_of(img)
        fuel.append([sum(cylfuel.at(rows[c], m59img.RPM_PER_UNIT * n, load) for n, load, *_ in r[4]) / len(r[4])
                     for c in cylfuel.SHOWN])
    if {a[3] for a in x[4]} != {a[3] for a in y[4]}:
        steps = [0, 0]
    return (steps[1] - steps[0]) * STEP_DEG, tuple(b / a for a, b in zip(*fuel))


def as_maps(old, new, x, y):
    """The reading `x` of `old` as `new`'s maps would have made it."""
    if len(x[0]) != 4:
        return x
    deg, fuel = maps_step(old, new, x, y)
    return (tuple(p - deg for p in x[0]), tuple(p * f for p, f in zip(x[1], fuel)), *x[2:])


def beside(image, before, arg):
    """Spark and injection against `before` at a part of the grid. Where
    the two stand apart, the point is run again with the crank at four
    places to the millisecond, for a load at a unit's edge may stand a unit
    apart in them; a reading of the one has to meet one of the other. With
    `maps` for the changes the reading of the image before is first moved
    by what the maps of the two say (`as_maps`)."""
    if before is None:
        return False, "no image to stand beside: --before"
    img, changes = before
    points = GRID[arg::PARTS]
    bad, moved, most, again = [], [], [0.0, 0.0], 0
    by_maps = changes == ("maps",)
    said = [0.0, 0.0]                       # the most the maps themselves move
    for point, x, y in zip(points, fired(img, points), fired(image.img, points)):
        if by_maps:
            deg, fuel = maps_step(img, image.img, x, y)
            said = [max(said[0], abs(deg)), max(said[1], *(abs(f - 1) for f in fuel))]
            x = as_maps(img, image.img, x, y)
        ds, df = apart(x, y)
        if df is None or abs(ds) > SPARK_LIMIT or abs(df) > FUEL_LIMIT:
            again += 1
            xs = [x] + scatter(img, point)
            ys = scatter(image.img, point)
            if by_maps:
                xs = [x] + [as_maps(img, image.img, a, y) for a in xs[1:]]
            far = nearest(xs, ys)
            if far:
                ds, df = far
                words = (f"{point[0]} rpm at a load of {x[2]} / {y[2]}: the spark {-ds:+.1f} deg, "
                         + ("the injection cut in one alone" if df is None else f"the injection {100 * df:+.1f} %"))
                if by_maps:
                    words += " beside what the maps say"
                (moved if not by_maps and any(lo <= point[0] <= hi for lo, hi in changes) else bad).append(words)
        else:
            most = [max(most[0], abs(ds)), max(most[1], abs(df))]
    return not bad, "; ".join(bad or moved) or (
        f"{len(points)} points, each cylinder's spark within {most[0]:.2f} deg and injection within "
        f"{100 * most[1]:.1f} %" + (f" of what the maps of the two say (up to {said[0]:.2f} deg, "
                                    f"{100 * said[1]:.1f} %)" if by_maps else "")
        + (f", {again} within the scatter of the image before" if again else ""))


WARM_POINTS = ((1000, 15, SHUT), (2000, 15, SHUT))    # the idle, and a pedal let go: the load under every
#                                                       column the released pedal's table has moved


def warm(image, before, arg):
    """The released pedal's spark by the intake air (`m59img.WARM_SPARK`),
    beside the image before: the pedal released at the idle's speed and on
    the overrun, the intake air at each of `INTAKE_AT`'s temperatures -- the
    grid (`beside`) stands at some 29 degC, under the curve's first point,
    and the intake-air map's cells (`cells`) are the held pedal's. At each
    the spark of the two stands apart by what their two curves say at the
    bytes the ECU read the air as, by its own lookup."""
    if before is None:
        return False, "no image to stand beside: --before"
    bad, said, most = [], [], 0.0

    def curve(img, r):
        return sum(m59img.warm_at(img, air) for *_, air, _ in r[4]) / len(r[4])
    for c, reading in sorted(INTAKE_AT.items()):
        steps = []
        for point in WARM_POINTS:
            got = []
            for img in (before[0], image.img):
                e = on_maps(img, analog={INTAKE: reading})
                bare(e, point)
                got.append(outputs(e, *point))
            x, y = got
            if len(x[0]) != 4 or len(y[0]) != 4:
                bad.append(f"{c} degC at {point[0]} rpm: not four cylinders' spark")
                continue
            deg = (curve(image.img, y) - curve(before[0], x)) * STEP_DEG
            off = max((p - q - deg for p, q in zip(x[0], y[0])), key=abs)
            most = max(most, abs(off))
            steps.append(deg)
            if abs(off) > SPARK_LIMIT:
                bad.append(f"{c} degC at {point[0]} rpm: the spark {off:+.1f} deg beside what the curves say "
                           f"({deg:+.2f})")
        said.append(f"{c}: " + " / ".join(f"{d:+.2f}" for d in steps))
    return not bad, "; ".join(bad) or (
        f"the pedal released at {' and '.join(f'{p[0]:,}' for p in WARM_POINTS)} rpm, the intake air at "
        f"{len(INTAKE_AT)} temperatures: the spark earlier than the image before's by what the two curves say "
        f"(degC: deg -- {'; '.join(said)}), each cylinder within {most:.2f} deg of it")


def moved_cells(image, other):
    """{map: its cells that differ from another image's}, (row, column) by
    their values: the main spark's, the spark's by the intake air, the fuel's
    of any cylinder."""
    import cylfuel
    import sparkmap as s

    def of(rows, columns, a, b):
        return {(r, c) for r, x, y in zip(rows, a, b) for c, u, v in zip(columns, x, y) if u != v}
    f, g = cylfuel.maps_of(image), cylfuel.maps_of(other)
    return {"spark": of(s.RPM, s.LOAD, s.grid(image), s.grid(other)),
            "air": of(s.AIR_RPM, s.AIR_C, s.air_grid(image), s.air_grid(other)),
            "fuel": set().union(*(of(cylfuel.RPM, cylfuel.LOAD, f[c], g[c]) for c in cylfuel.SHOWN))}


def share(points, q, v):
    """How much of a lookup at `v` along an axis is its point `q`'s own: 1 on it, 0 from the next one on."""
    i = points.index(q) + (1 if v > q else -1)
    return max(0.0, 1 - abs(v - q) / abs(points[i] - q)) if 0 <= i < len(points) else 1.0


CELL_PARTS = {"spark": 4, "air": 2, "fuel": 3}      # each a check of its own, so that they run beside each other
UNDER_CAP = 2.5                     # units of `A6` the load aimed at stays under the cap: the meter can be told one
#                                     to 1.5 of them at the top (`still`)
WALK = 8                            # cells read behind one start at the most: the last ends 20 s after it (release 11)


def walks_of(places, by_air):
    """The places in walks: one engine speed, the plate half open or open, `WALK` cells at the most."""
    out = []
    for _, row in itertools.groupby(places, key=lambda p: (p[0], by_air or p[1] >= 100)):
        row = list(row)
        out += [row[i:i + WALK] for i in range(0, len(row), WALK)]
    return out


def slow_maps(img):
    """What the ECU looks up in its slow loop and not in every pass, by the
    three bytes it looks them up with (`reading`): the four fuel factors and
    the intake air's step."""
    import cylfuel
    rows = cylfuel.maps_of(img)
    return lambda n, load, air: (*(cylfuel.at(rows[c], m59img.RPM_PER_UNIT * n, load) for c in cylfuel.SHOWN),
                                 looked_up(img, m59img.AIR_SPARK_MAP, n, air))


def still(es, load, rpm):
    """The engines run on at a load of the meter's until it and the intake
    air have stood still through a whole turn of the slow loop in every one,
    the load under the cap and **the slow loop's maps saying one thing at
    every byte seen in that turn**: a load at the edge of a unit goes to and
    fro between two, and where the maps differ there the ECU may have the one
    while the reading sees the other. Such a load is given as the next one
    down the meter can tell from it: the ECU reads it in 256 steps, 1.8 to
    2.6 % apart at a load of 70 and more from 1,480 rpm up, 5 at 1,000 rpm and
    30."""
    n, maps = int(turn(rpm) / 0.02), [slow_maps(e.flash) for e in es]
    for _ in range(6):
        seen = [collections.deque(maxlen=n) for _ in es]
        for _ in range(n + 100):
            for e, was in zip(es, seen):
                e.load = load
                e.run(0.02)
                was.append((word(e, LOAD), word(e, METERED) < word(e, CAP), (e.m[0xA4], e.m[0xA6], e.m[0x9A])))
            if all(len(was) == n and max(was)[0] - min(was)[0] <= 30 and len({at[2] for *_, at in was}) == 1
                   for was in seen):
                break
        else:
            break
        if all(len({say(*at) for at in {at for *_, at in was}}) == 1 and all(under for _, under, _ in was)
               for say, was in zip(maps, seen)):
            return
        e = es[0]
        told = e.analog[AIR](e) >> 2
        while e.analog[AIR](e) >> 2 == told:
            load = e.load = load * 0.998
    raise OffThePoint(f"{rpm} rpm: a load of {es[0].m[0xA6]} does not come to stand still")


def even(e):
    """No pulse of the reading stands more than 1 % off the others of its cylinder."""
    return all(max(f) <= 1.01 * min(f) for f in e.fuel if f)


def stand_on(images, walks, which, met):
    """Both images side by side at each place of `walks`, lists of (rpm, the
    column's value), warm and on the road: [(a reading of the one, one of the
    other, how often they were read again)]. **Every walk begins where the
    start ended** (`Ecu.save`), so none lasts until the ECU's own diagnoses
    find that there is no engine: the first cost a comparison at 95 s
    (`off_the_maps`). The meter's load is found on the first image and given
    to both, so that `A6` is the column's -- **or as high as the lower of the
    two caps lets it**: over that the one is fed for less air than the other.

    **Two readings that do not meet (`met`) while one pulse stands out of its
    cylinder's others are taken again** 0.3 s later, up to three times, and
    then only a pair of even pulses counts, or the last. For a load's byte
    that goes a unit down the ECU takes 4.5 % out of one pulse at 2,000 rpm
    and 36: in the one image it fell into the reading, in the other just
    before it, 0.7 % of a mean of six. What two images' maps or code do
    otherwise is in every pulse, and fails at once."""
    es = [on_maps(img, analog={INTAKE: INTAKE_AT[10]}) for img in images]   # no image's intake-air map steps there
    begin, out, by_air = [e.save() for e in es], [], which == "air"
    for walk in walks:
        rpm, wide = walk[0][0], by_air or walk[0][1] >= 100
        for e, was in zip(es, begin):
            e.back(was)
            e.load, e.analog[PLATE], e.analog[INTAKE] = 60, OPEN if wide else HALF, INTAKE_AT[10]
            for r in range(1750, rpm, 750):
                e.crank(r)
                e.run(0.05)
            e.drive(rpm / 40)
            e.crank(centred(rpm))
            e.run(0.6 + turn(rpm))                      # the cap on the load is the slow loop's as well
        for _, c in walk:
            for e in es:
                if by_air:
                    e.analog[INTAKE] = INTAKE_AT[c]
                e.load = (140 if by_air else c) / 1.05      # the ECU puts a few per cent of its own on the meter's
                e.run(0.3)
            most = min(word(e, CAP) for e in es) / 100 - UNDER_CAP
            load = es[0].load * 100 * min((140 if by_air else c) + 0.5, most) / max(word(es[0], METERED), 1)
            still(es, load, rpm)
            for again in range(4):
                if again:
                    for e in es:
                        e.run(0.3)
                pair = [reading(e, max(0.2, 720 / rpm)) for e in es]        # six strokes and more a cylinder
                if not again and met(*pair) or all(map(even, es)):
                    break
            out.append((*pair, again))
    for e in es:
        if e.resets:
            raise m59ecu.Fault(f"resets {e.resets[:2]}")
    return out


def cells(image, before, arg):
    """**Every cell the image moves in a map, stood on** (`arg`: "spark",
    "air" or "fuel", and which of its `CELL_PARTS`; against the image before
    and against the original): both images there, the spark at the coils and
    each injection apart by what the two images' maps say. A cell the ECU does
    not go to -- over the cap on the load, or past the limiter -- is read as
    near as it goes, by the maps' own interpolation, and named; one moved
    against the image before that `--changes` keeps quiet about fails."""
    import cylfuel
    import sparkmap as s
    if before is None:
        return False, "no image to stand beside: --before"
    (old, changes), (which, part) = before, arg
    unit = " degC" if which == "air" else ""
    now = moved_cells(image.img, old)[which]
    unsaid = [] if changes == ("maps",) else sorted(c for c in now if not any(lo <= c[0] <= hi for lo, hi in changes))
    if unsaid:
        return False, (f"{len(unsaid)} cells moved against the image before and --changes does not say so: "
                       + ", ".join(f"{r} rpm at {c}{unit}" for r, c in unsaid[:6]))
    places = sorted(c for c in now | moved_cells(image.img, image.orig)[which] if c[0] >= 800)    # under it: the start
    walks = walks_of(places, which == "air")[part::CELL_PARTS[which]]
    if not walks:
        return nothing_for("none moved" if not places else f"none of the {len(places)} moved cells falls to this part")
    rows, columns = {"spark": (s.RPM, s.LOAD), "air": (s.AIR_RPM, s.AIR_C), "fuel": (cylfuel.RPM, cylfuel.LOAD)}[which]
    bad, most, said, near, twice = [], [0.0, 0.0], [0.0, 0.0], [], []
    places = [c for w in walks for c in w]

    def beside_maps(x, y):
        ds, df = apart(as_maps(old, image.img, x, y), y)
        return ds, df, df is not None and abs(ds) <= SPARK_LIMIT and abs(df) <= FUEL_LIMIT

    for (rpm, c), (x, y, again) in zip(places, stand_on((old, image.img), walks, which,
                                                        lambda x, y: beside_maps(x, y)[2])):
        deg, fuel = maps_step(old, image.img, x, y)
        said = [max(said[0], abs(deg)), max(said[1], *(abs(f - 1) for f in fuel))]
        if again:
            twice.append(f"{rpm} rpm at {c}{unit}")
        ds, df, fits = beside_maps(x, y)
        if not fits:
            bad.append(f"{rpm} rpm at {c}{unit} (loads {x[2]} / {y[2]}): the spark {-ds:+.2f} deg, "
                       + ("the injection cut in one alone" if df is None else f"the injection {100 * df:+.1f} %")
                       + " beside what the maps say")
        else:
            most = [max(most[0], abs(ds)), max(most[1], abs(df))]
        own = sum(share(rows, rpm, m59img.RPM_PER_UNIT * n)
                  * share(columns, c, 0.75 * air - 48 if which == "air" else load)
                  for n, load, air, _ in y[4]) / len(y[4])
        if own < 0.5:
            near.append(f"{rpm} rpm at {c}{unit} ({own:.2f})")
    return not bad, "; ".join(bad[:6]) or (
        f"{len(places) - len(near)} of {len(places)} moved cells stood on, each cylinder's spark within "
        f"{most[0]:.2f} deg and injection within {100 * most[1]:.1f} % of what the maps of the two say (up to "
        f"{said[0]:.2f} deg, {100 * said[1]:.1f} %); as near as the ECU goes, with the cell's share in what the maps "
        "gave: " + (", ".join(near) or "none")
        + (f"; read again, a pulse out of its cylinder's line: {', '.join(twice)}" if twice else ""))


def tuning(image, before, arg):
    """The correction asked for reaches the coils and the injectors, where
    it should and nowhere else."""
    if not image.sends or not tunes(image):
        return nothing_for("the image has no tuning over CAN")
    points = [(3000, 138, OPEN), (2500, 50, HALF), (1500, 35, HALF + 150)]
    names = tune.cell_names(image.release)

    def run(cells):
        e = on_maps(image.img)
        for name, steps in cells:
            for _ in range(abs(steps)):
                ask(e, tune.request(tune.OP_CELL, number(e), names.index(name),
                                    record(e, image)["cells"][names.index(name)] + (1 if steps > 0 else -1)))
                e.run(0.25)
        r = record(e, image)
        return r, [[outputs(e, *q) for _ in (0, 1)][1] for q in points]
    _, zero = run([])
    r, got = run([("full 3000", -2), ("fuel 1 part", 2)])
    bad = []
    if {names[i]: v for i, v in enumerate(r["cells"]) if v} != {"full 3000": -2, "fuel 1 part": 2}:
        bad.append(f"the record {r}")
    ds = [sum(b[0]) / 4 - sum(a[0]) / 4 for a, b in zip(zero, got)]
    df = []
    for a, b in zip(zero, got):                     # each cylinder against the others: the loop moves all four
        r4 = [y / x for x, y in zip(a[1], b[1])]
        mid = sorted(r4)[1]
        df.append([x / mid - 1 for x in r4])
    where = "at 3,000 rpm and full throttle, 2,500 at half and 1,500 at a light load"
    if not 1.2 <= ds[0] <= 1.8 or abs(ds[1]) > SPARK_LIMIT or abs(ds[2]) > SPARK_LIMIT:
        bad.append(f"two steps later at full throttle moved the spark by {[round(-x, 2) for x in ds]} deg {where}")
    if not 0.011 <= df[1][0] <= 0.021 or max(map(abs, df[1][1:])) > 0.005:
        bad.append(f"two steps of cylinder 1 moved the injection by "
                   f"{[[round(100 * x, 1) for x in y] for y in df]} % {where}")
    return not bad, "; ".join(bad) or (
        f"two steps later at full throttle: {-ds[0]:+.2f} deg at the coils at 3,000 rpm (load {got[0][2]}), "
        f"{-ds[1]:+.2f} at 2,500 and half throttle and {-ds[2]:+.2f} at a light load; cylinder 1 two steps richer: "
        f"{100 * df[1][0]:+.1f} % at its injector at 2,500 rpm (load {got[1][2]}), the others within "
        f"{100 * max(map(abs, df[1][1:])):.1f} %")


CYL_SPARK = 0xD3F5                  # the spark the ECU summed for each slot, as it keeps it (0x0F504)
FULL_AT = 4600                      # the full-load flag rises at once from 4,200 rpm (`A4` 105); under it
#                                     only after ten seconds of an open plate, or in warm intake air


def each(image, before, arg):
    """Each cylinder's own spark (release 16 on): a cell asked for reaches
    that one cylinder's coil at full throttle, and no other; nothing of it
    at part throttle; with the four at nought the ECU's four bytes are
    nought."""
    if not image.sends or not tunes(image) or not cyls(image):
        return nothing_for("the image has no spark of each cylinder's own")
    names = tune.cell_names(image.release)
    points = [(4600, full(4600), OPEN), (2500, 50, HALF)]

    def run(cells, own=False):
        e = on_maps(image.img, own)
        for name, steps in cells:
            for _ in range(abs(steps)):
                ask(e, tune.request(tune.OP_CELL, number(e), names.index(name),
                                    record(e, image)["cells"][names.index(name)] + (1 if steps > 0 else -1)))
                e.run(0.25)
        r, out = record(e, image), []
        for q in points:
            got = [outputs(e, *q) for _ in (0, 1)][1]
            term = bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4])
            want = tune.cyl_bytes(r["cells"], e.m[0xA4], e.m[0xA6], release=image.release)
            seen = []                               # a slot's sum is written at its own ignition, and
            for _ in range(25):                     # the map's value under it goes a count to and fro
                e.run(0.013)
                seen.append(bytes(e.m[CYL_SPARK:CYL_SPARK + 4]))
            out.append((got[0], term, want, [sorted(v[i] for v in seen)[12] for i in range(4)], got[2]))
        return r, out
    _, zero = run([])
    bad, moved, said = [], {}, []
    if any(z[1] != bytes(4) for z in zero):
        bad.append(f"with the four at nought the ECU's bytes are {[z[1].hex() for z in zero]}")
    for c, steps in ((1, 2), (2, 2), (3, 2), (4, 2), (2, -2)):
        r, got = run([(f"cyl {c}", steps)])
        if {names[i]: v for i, v in enumerate(r["cells"]) if v} != {f"cyl {c}": steps}:
            bad.append(f"cylinder {c}: the record {r}")
            continue
        slot = t.FIRING.index(c)
        (coils, term, want, kept, load), (coils2, term2, _, _, _) = got
        d = [b - a for a, b in zip(zero[0][0], coils)]
        far = [i for i, x in enumerate(d) if abs(x) > SPARK_LIMIT]
        ks = [(b - a + 128 & 0xFF) - 128 for a, b in zip(zero[0][3], kept)]
        if term != want or want != bytes(-steps & 0xFF if i == slot else 0 for i in range(4)):
            bad.append(f"cylinder {c} at {steps:+d}: the ECU's four bytes {term.hex()} at full throttle "
                       f"(load {load}), the rule's {want.hex()}")
        elif len(far) != 1 or not 0.75 * abs(steps) - 0.3 <= abs(d[far[0]]) <= 0.75 * abs(steps) + 0.3 \
                or (d[far[0]] < 0) != (steps > 0):
            bad.append(f"cylinder {c} at {steps:+d} moved the four coils by {[round(x, 2) for x in d]} deg")
        elif ks[slot] - sorted(ks[:slot] + ks[slot + 1:])[1] != -steps or max(ks[:slot] + ks[slot + 1:]) \
                - min(ks[:slot] + ks[slot + 1:]) > 1:      # each slot's middle of 25 looks; the others a
            #                                                count of the map's apart at the most
            bad.append(f"cylinder {c} at {steps:+d}: the ECU's own sum by slot moved by {ks}")
        elif term2 != bytes(4) or max(abs(b - a) for a, b in zip(zero[1][0], coils2)) > SPARK_LIMIT:
            bad.append(f"cylinder {c} at {steps:+d} at half throttle: the bytes {term2.hex()}, the coils "
                       f"{[round(b - a, 2) for a, b in zip(zero[1][0], coils2)]} deg")
        else:
            if steps > 0:
                moved[c] = far[0]
            said.append(f"{c} {d[far[0]]:+.2f}")
    if not bad and len(set(moved.values())) != 4:
        bad.append(f"the four cylinders' cells moved the coils' turns {moved}: not one each")
    num, itself = own_set(image.img), ""
    if num and not bad:
        # the set the image begins on, with nothing asked: the record, the four bytes, the coils
        at = tune.SETS_AT + tune.CELL_BYTES * num
        cells = tune.unpack(image.img[at:at + tune.CELL_BYTES])
        r, got = run([], own=True)
        (coils, term, want, _, load), (coils2, term2, _, _, load2) = got
        steps = [tune.cyl_step(cells, c, FULL_AT // 40, load, release=image.release) for c in (1, 2, 3, 4)]
        com = [tune.spark_step(cells, q[0] // 40, a) for q, a in zip(points, (load, load2))]
        d = [coils[moved[c]] - zero[0][0][moved[c]] + STEP_DEG * (v + com[0]) for c, v in zip((1, 2, 3, 4), steps)]
        d2 = [b - a + STEP_DEG * com[1] for a, b in zip(zero[1][0], coils2)]
        if r["cells"] != cells or r["set"] != num or r["kind"] != "DEFAULT" or not r["whole"] or r["fell"] \
                or r["refused"]:
            bad.append(f"by itself the image stands on the record {r}, its set {num} is {cells}")
        elif term != want or steps != [cells[names.index(f"cyl {c}")] for c in (1, 2, 3, 4)]:
            bad.append(f"by itself, at full throttle (load {load}): the ECU's four bytes {term.hex()}, the rule's "
                       f"{want.hex()}, the cylinders' steps {steps}")
        elif max(map(abs, d)) > 0.3:
            bad.append(f"by itself the four coils stand {[round(x, 2) for x in d]} deg off its set's steps, "
                       f"cylinders 1, 2, 3, 4")
        elif term2 != bytes(4) or max(map(abs, d2)) > SPARK_LIMIT:
            bad.append(f"by itself at half throttle: the bytes {term2.hex()}, the coils "
                       f"{[round(x, 2) for x in d2]} deg")
        else:
            itself = ("; **by itself, nothing asked, the image stands on its set {}**: cylinders 1 / 2 / 3 / 4 at "
                      "{} steps, each coil within {:.2f} deg of them at full throttle, nothing at half"
                      ).format(num, " / ".join(f"{v:+d}" for v in steps), max(map(abs, d)))
    return not bad, "; ".join(bad) or (
        f"a cylinder's cell two steps earlier (and 2's two later) at 4,600 rpm and full throttle (load "
        f"{zero[0][4]}), deg at that cylinder's coil: {', '.join(said)}; the other three within {SPARK_LIMIT}, "
        f"the ECU's own four bytes the rule's and its sum by slot moved by the steps; nothing at 2,500 rpm and "
        f"half throttle; with the four at nought the bytes nought" + itself)


RETARDS = tuple(0xCDF7 + 2 * k for k in range(4))   # the knock control's retard by slot, 0.75 deg a count
CYL_READ = 0x0F0DB                  # the ignition's own read of a slot's term (LDBSE F0,D3CD[E0], bank 3)
PASS_S = 0.012                      # a pass of the 10 ms loop, and what its jitter adds


def guarded(image, before, arg):
    """Each cylinder's own spark and the guard, on the whole board (format
    12, the audit's A027.1): **what the ignition itself reads of the ECU's
    four bytes** -- every read at `CYL_READ`, at each slot's own ignition
    -- and every write to them, at full throttle with a cylinder's cell
    two steps earlier and another's two later.

    - **The retard at 6 degCA from before the load**, on that cylinder's
      slot and on another, the plate opened at three moments of the pass:
      not one byte of a step earlier written, not one read by the
      ignition, the guard fallen in the record, the step later whole and
      read.
    - **The retard rising with the step acting**, at three moments: from
      the first pass that can read it no byte earlier is written again,
      and the ignition reads none more than a pass behind the rise.

    The ECU sends its frames or not as it does on the car: the passes
    with a burst and those without are both in every run."""
    if not image.sends or not tunes(image) or not cyls(image):
        return nothing_for("the image has no spark of each cylinder's own")
    names = tune.cell_names(image.release)
    at = m96dis.logical(CYL_READ) + 5               # behind the read: F0 the term, E0 the slot

    def looked(e, seconds):
        """[(time, slot, the term the ignition read)], [(time, slot, byte written)]."""
        e.watch()
        seen, end = [], e.time + seconds
        while e.time < end - 1e-6:
            if e.run(end - e.time, stop=(at,)) == at and e.bank == 3 and e.time < end:
                seen.append((e.time, e.m[e.cpu.reg(0xE0)], e.m[e.cpu.reg(0xF0)]))
        wrote = [(a - tune.CYL_TERM, v) for a, v, _ in e.writes if tune.CYL_TERM <= a < tune.CYL_TERM + 4]
        e.watch(False)
        return seen, wrote

    def wide(e):
        e.load, e.analog[PLATE] = full(FULL_AT), OPEN
        e.drive(FULL_AT / 40)
        e.crank(centred(FULL_AT))

    bad, runs, reads_n = [], 0, 0
    for c in (4, 1, 2, 3):
        other = 2 if c != 2 else 3
        e = on_maps(image.img)
        for name, d in ((f"cyl {c}", 1), (f"cyl {c}", 1), (f"cyl {other}", -1), (f"cyl {other}", -1)):
            i = names.index(name)
            ask(e, tune.request(tune.OP_CELL, number(e), i, record(e, image)["cells"][i] + d))
            e.run(0.25)
        r = record(e, image)
        slot, late = t.FIRING.index(c), t.FIRING.index(other)
        if {names[i]: v for i, v in enumerate(r["cells"]) if v} != {f"cyl {c}": 2, f"cyl {other}": -2}:
            bad.append(f"cylinder {c}: the record {r}")
            continue
        was = e.save()
        for k in range(3):
            # the retard there before the load
            e.back(was)
            for a in RETARDS:                       # (a hold outlives `back`)
                e.hold(a, 0)
            outputs(e, 2500, 50, HALF)
            e.run(0.0037 * k)
            source = (slot + k) % 4
            for j, a in enumerate(RETARDS):
                e.hold(a, tune.GUARD if j == source else 0)
            wide(e)
            seen, wrote = looked(e, 0.8)
            r = record(e, image)
            runs += 1
            reads_n += len(seen)
            want = tune.cyl_bytes(r["cells"], e.m[0xA4], e.m[0xA6], True, image.release)
            if any(v & 0x80 for _, v in wrote) or any(v & 0x80 for _, _, v in seen):
                bad.append(f"cylinder {c}, the retard on slot {source} from before the load, moment {k}: a step "
                           f"earlier written {sum(1 for _, v in wrote if v & 0x80)} times and read by the "
                           f"ignition {sum(1 for _, _, v in seen if v & 0x80)} times")
            elif not r["fell"] or not r["whole"]:
                bad.append(f"cylinder {c}, the retard on slot {source} from before the load: the record {r}")
            elif bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4]) != want or want[late] != 2 \
                    or not any(s == late and v == 2 for _, s, v in seen):
                bad.append(f"cylinder {c}: the step later not whole behind the guard's fall, the four bytes "
                           f"{bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4]).hex()} for {want.hex()}")
            # the retard rising with the step acting
            e.back(was)
            for a in RETARDS:
                e.hold(a, 0)
            wide(e)
            seen, _ = looked(e, 1.0 + 0.0037 * k)
            acting = sum(1 for _, s, v in seen[-40:] if s == slot and v == 0xFE)
            rise = e.time
            e.hold(RETARDS[source], tune.GUARD)
            seen, wrote = looked(e, 0.5)
            r = record(e, image)
            runs += 1
            reads_n += len(seen)
            # a pass that began before the rise may still write what it had read
            last = max((x for x, _, v in seen if v & 0x80), default=rise)
            again = [v for v in ([v for _, v in wrote][4:]) if v & 0x80]
            if not acting:
                bad.append(f"cylinder {c}: its step not read by the ignition at full throttle, nothing to take away")
            elif again or last - rise > PASS_S or not r["fell"]:
                bad.append(f"cylinder {c}, the retard rising on slot {source}, moment {k}: a step earlier written "
                           f"{len(again)} times behind the first pass, read by the ignition to "
                           f"{(last - rise) * 1000:.1f} ms behind the rise, the record {r}")
            elif not any(s == late and v == 2 for _, s, v in seen[-40:]):
                bad.append(f"cylinder {c}: the step later not read behind the guard's fall")
    common = ""
    if image.release >= tune.GUARD_FIRST:
        more, common = common_guard(image, names)
        bad += more
    return not bad, "; ".join(bad[:4]) or (
        f"a cylinder's cell two steps earlier and another's two later at {FULL_AT:,} rpm and full throttle, each "
        f"cylinder, three moments of the pass, {runs} runs, {reads_n} reads by the ignition: with a retard at 6 deg "
        f"from before the load no step earlier written nor read; with it rising under the step none written again "
        f"from the first pass on and none read more than {PASS_S * 1000:.0f} ms behind; the guard fallen in the "
        f"record, the step later whole and read" + common)


FALL_TO = ((17, HALF), (60, HALF), (105, OPEN), (115, OPEN), (125, OPEN))   # a load, and the plate with it
FALL_MOMENTS, FALL_S = 16, 0.0031   # the fall begun at so many moments this far apart: four passes of the
#                                     ECU's and more, the cycle version 7 of the code made the bytes in
PULSE_AT = (-0.008, -0.004, 0.0, 0.002, 0.004, 0.006, 0.008, 0.010, 0.012, 0.016, 0.024, 0.040)
PULSE_S = 0.040                     # a retard at the guard for so long, begun so far from the fall: three
#                                     passes and more of it, from before the fall to four passes behind


def _steps_earlier(byte):
    """A term's steps earlier, 0 for none or later: a larger sum is a later spark."""
    return 256 - byte if byte & 0x80 else 0


def _edge_engine(image, names):
    """The engine at nought of everything but the cylinders' own steps: the
    image's own set where that holds a step earlier, else cylinder 4 two
    earlier and 2 two later asked for; (the engine, the record's cells)."""
    own = own_cells(image)
    early = any(v > 0 for i, v in own.items() if i in tune.CYL_CELL.values())
    e = on_maps(image.img, own=early)
    if not early:
        for name, d in (("cyl 4", 1), ("cyl 4", 1), ("cyl 2", -1), ("cyl 2", -1)):
            i = names.index(name)
            ask(e, tune.request(tune.OP_CELL, number(e), i, record(e, image)["cells"][i] + d))
            e.run(0.25)
    cells = record(e, image)["cells"]
    if not any(cells[i] > 0 for i in tune.CYL_CELL.values()):
        raise OffThePoint(f"no cylinder's step earlier in the record: {cells}")
    return e, cells


def fallen(image, before, rpm):
    """**The load falling from full throttle, at moments through four
    passes and more** (format 14; the audit's A028.1): what the ignition
    itself reads of the ECU's four bytes behind it -- every read at
    `CYL_READ` -- with the load the ECU has at that read (`A6`) beside
    each. To version 7 of the code the bytes were made in one pass of four
    and stood between, a step earlier read up to three passes behind the
    load and under the cells' reach.

    The ECU makes its load once a pass, and our code makes the bytes
    further on in the same pass: a read between the two finds the bytes of
    the pass before. **That one pass is all a byte may be behind**:

    - **a step earlier that is more than the cells give at the ECU's load**
      (and `m59tune.CYL_SLACK` over it) **is read only in the pass that
      first had the load so low** -- no later than one pass of the ECU's
      behind the first read or sum of the map that found it so; under the
      cells' reach (`A6` under `m59tune.SPARK_FROM`) that is any step
      earlier at all, and the reads of one there are counted;
    - **at the end** no byte holds more steps earlier than the cells give
      where the engine stands (the bytes follow a load that only drifts in
      one pass of four, inside `CYL_SLACK`), and the guard has not fallen
      for it."""
    if not image.sends or not tunes(image) or not cyls(image) or image.release < tune.EDGE_FIRST:
        return nothing_for("the image has no spark of each cylinder's own made at once on a fall of the load")
    names = tune.cell_names(image.release)
    rd, hook = m96dis.logical(CYL_READ) + 5, m96dis.logical(tune.SPARK_HOOK)
    e, cells = _edge_engine(image, names)
    e.load, e.analog[PLATE] = full(rpm), OPEN
    e.drive(rpm / 40)
    e.crank(centred(rpm))
    e.run(0.7)
    was = e.save()
    bad, runs, reads_n, most, behind, worst, late = [], 0, 0, 0, 0, 0.0, 0

    def over(four, at):
        """Whether a byte holds more steps earlier than the cells give at (the speed, the load)."""
        due = tune.cyl_bytes(cells, at[0], min(255, at[1] + tune.CYL_SLACK), release=image.release)
        return [_steps_earlier(x) > _steps_earlier(y) for x, y in zip(four, due)]
    for to, plate in FALL_TO:
        for k in range(FALL_MOMENTS):
            e.back(was)
            e.load, e.analog[PLATE] = full(rpm), OPEN       # the board's own, which `back()` does not hold
            e.run(0.08 + k * FALL_S)
            if not any(b & 0x80 for b in e.m[tune.CYL_TERM:tune.CYL_TERM + 4]):
                raise OffThePoint(f"{rpm:,} rpm, moment {k}: no step earlier in the four bytes at full throttle")
            start = e.time
            e.load, e.analog[PLATE] = to, plate
            low, stale, four, since = 0, [], None, None
            while e.time < start + 0.12:
                at = e.run(start + 0.121 - e.time, stop=(rd, hook))
                now, has = bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4]), (e.m[0xA4], e.m[0xA6])
                if now != four:                      # made anew: nothing of it is behind yet
                    four, since = now, None
                if since is None and any(over(four, has)):
                    since = e.time                   # the load first seen under what these bytes were made for
                if at == rd and e.bank == 3:
                    slot, term = e.m[e.cpu.reg(0xE0)], e.m[e.cpu.reg(0xF0)]
                    reads_n += 1
                    if term & 0x80:
                        low += has[1] < tune.SPARK_FROM
                        if over(four, has)[slot]:
                            behind += 1
                            worst = max(worst, e.time - since)
                            if e.time - since > PASS_S:
                                stale.append((round(1000 * (e.time - start), 1), slot, term, has,
                                              round(1000 * (e.time - since), 1)))
            runs += 1
            most = max(most, low)
            late += len(stale)
            r = record(e, image)
            end = bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4])
            if stale:
                bad.append(f"{rpm:,} rpm to a load of {to}, moment {k}: a step earlier read {len(stale)} times more "
                           f"than a pass behind the load's fall under the bytes' own, first {stale[0]}")
            elif r["fell"] or not r["whole"] or any(over(end, (e.m[0xA4], e.m[0xA6]))):
                bad.append(f"{rpm:,} rpm to a load of {to}, moment {k}: at the end the four bytes {end.hex()} at "
                           f"a load of {e.m[0xA6]}, where the cells give "
                           f"{bytes(tune.cyl_bytes(cells, e.m[0xA4], e.m[0xA6], release=image.release)).hex()}; the record {r}")
            if e.resets:
                bad.append(f"resets {e.resets[:2]}")
    return not bad, (f"{late} such reads in {runs} falls; " if late else "") + "; ".join(bad[:3]) if bad else (
        f"full throttle at {rpm:,} rpm with a cylinder's step earlier acting, then the load to "
        f"{', '.join(str(a) for a, _ in FALL_TO)} at {FALL_MOMENTS} moments {FALL_S * 1000:.1f} ms apart, {runs} "
        f"falls, {reads_n} reads by the ignition: a step earlier over what the cells give at the ECU's load "
        f"read {behind} times, each in the pass that first had the load so low (the latest {worst * 1000:.1f} ms "
        f"behind it, of the {PASS_S * 1000:.0f} ms a pass may take); under a load of {tune.SPARK_FROM} {most} reads "
        f"of a step earlier at the most; at the end no byte over what the cells give there, the guard standing")


SLOW_RATES = (400, 1500, 4000)      # rpm a second the engine speed falls at through the cells' fade
SLOW_FROM, SLOW_TO = 4300, 2900     # at full throttle: over the fade's top to under its foot
SLOW_BOUND = (tune.CYL_EVERY + 1) * PASS_S


def slowed(image, before, arg):
    """**The engine speed falling at a standing full load** (format 16; the
    audit's A029.3, was docs/proposals.md C79): what the ignition reads of
    the ECU's four bytes while the speed comes down through the cells'
    fade, **measured from the write of the engine speed's byte** (`A4`,
    looked at every half millisecond) that first left a byte with more
    steps earlier than the cells give there. A fall of the load makes the
    bytes anew at once (`fallen`); **a fall of the speed waits for the one
    pass of `m59tune.CYL_EVERY`**, and this check says how far behind that
    is and holds it there:

    - no read of a byte **two steps** or more over what the cells give at
      the ECU's own speed and load;
    - no read of one a step over **later than `SLOW_BOUND`** behind the
      write that made it so -- the passes between two makings and one
      more;
    - at the end, under the fade's foot, no step earlier in any byte, and
      the guard standing."""
    if not image.sends or not tunes(image) or not cyls(image) or image.release < tune.EDGE_FIRST:
        return nothing_for("the image has no spark of each cylinder's own made at once on a fall of the load")
    names = tune.cell_names(image.release)
    rd = m96dis.logical(CYL_READ) + 5
    e, cells = _edge_engine(image, names)
    e.load, e.analog[PLATE] = full(SLOW_FROM), OPEN
    e.drive(SLOW_FROM / 40)
    e.crank(centred(SLOW_FROM))
    e.run(0.7)
    if not any(b & 0x80 for b in e.m[tune.CYL_TERM:tune.CYL_TERM + 4]):
        raise OffThePoint(f"{SLOW_FROM:,} rpm: no step earlier in the four bytes at full throttle")
    was = e.save()
    bad, reads_n, behind, worst, most = [], 0, 0, 0.0, 0

    def over(four, at):
        due = tune.cyl_bytes(cells, at[0], min(255, at[1] + tune.CYL_SLACK), release=image.release)
        return [_steps_earlier(x) - _steps_earlier(y) for x, y in zip(four, due)]
    for rate in SLOW_RATES:
        e.back(was)
        e.analog[PLATE] = OPEN
        start, rpm, since, four, a4 = e.time, float(SLOW_FROM), None, None, e.m[0xA4]
        while rpm > SLOW_TO or e.time < start + (SLOW_FROM - SLOW_TO) / rate + 0.15:
            if rpm > SLOW_TO:
                rpm = max(SLOW_TO, SLOW_FROM - rate * (e.time - start))
                e.load = full(int(rpm))
                e.crank(rpm)
            at = e.run(0.0005, stop=(rd,))
            now, has = bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4]), (e.m[0xA4], e.m[0xA6])
            if now != four:
                four, since = now, None
            if has[0] != a4:                         # the speed's byte written anew
                a4 = has[0]
                if since is None and max(over(four, has)) > 0:
                    since = e.time
            if since is not None and max(over(four, has)) <= 0:
                since = None
            if at == rd and e.bank == 3:
                slot = e.m[e.cpu.reg(0xE0)]
                reads_n += 1
                by = over(four, has)[slot]
                if by > 0 and since is not None:
                    behind += 1
                    most = max(most, by)
                    worst = max(worst, e.time - since)
                    if by > 1 or e.time - since > SLOW_BOUND:
                        bad.append(f"{rate:,} rpm/s: slot {slot} read {by} steps over what the cells give at "
                                   f"{has[0] * 40:,} rpm, {1000 * (e.time - since):.1f} ms behind the speed's byte")
        r, end = record(e, image), bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4])
        if r["fell"] or not r["whole"] or any(b & 0x80 for b in end):
            bad.append(f"{rate:,} rpm/s: at the end the four bytes {end.hex()} at {e.m[0xA4] * 40:,} rpm; the record {r}")
        if e.resets:
            bad.append(f"resets {e.resets[:2]}")
    return not bad, "; ".join(bad[:3]) if bad else (
        f"full throttle from {SLOW_FROM:,} to {SLOW_TO:,} rpm at {', '.join(f'{x:,}' for x in SLOW_RATES)} rpm a "
        f"second with a cylinder's step earlier acting, {reads_n} reads by the ignition: a byte over what the "
        f"cells give at the ECU's own speed read {behind} times, by {most} step at the most, the latest "
        f"{worst * 1000:.1f} ms behind the write of the speed's byte that made it so, of the "
        f"{SLOW_BOUND * 1000:.0f} ms the pass of {tune.CYL_EVERY} may leave it; at the end no step earlier in any "
        f"byte, the guard standing"), {"reads": reads_n, "behind": behind, "steps": most, "ms": round(worst * 1000, 1)}


KNOCK_BACK = m96dis.logical(y.KNOCK_BACK)
PUT_AT = m96dis.logical(y.PUT_HOOK)
KNOCKS = ((QUIET, 0.6), (300, 0.252), (QUIET, 0.798), (500, 0.15), (QUIET, 1.2))    # the sensor's level, for so long:
#   whole ignitions of 6 ms each, so that no change falls inside a window (format 21; 0.25 and 0.8 s to it: one did)


def counts(image):
    """Whether the image counts the knock control's decisions (version 9
    of `...-tel9`'s code; release 19 on): the hook in the decision's place."""
    return bytes(image.img[y.KNOCK_HOOK:y.KNOCK_HOOK + 3]) != y.KNOCK_OLD[:3] and bool(image.own[y.KNOCK])


def hears(image):
    """Whether the image keeps how loud each decided knock was (version 10
    of the code; release 20): the ring's count written in the decision."""
    return bytes((0xC7, 0x01, t.HEARD_N & 0xFF, t.HEARD_N >> 8)) in bytes(image.img[y.KNOCK:y.KNOCK + 0x100])


SPARK_STRAY, SPARK_STRAYS = 1.6, 2  # deg, of a run's sparks: a coil event late by itself (`_beside`)
SPEED_TURN = 0.04                   # s: a pass of the program, the map's slower turn behind it and the coil's charge
SPARK_TURN = 0.08                   # s: a turn of the program's slower loops, with a pass run free


def _knocked(img, cam=None, late=0.0):
    """One run of the knock control at 5,000 rpm and full throttle with the
    sensor's level by `KNOCKS`, then a light load and back (a region left
    and entered again): ([each decision: (the slot, whether a knock)], [the
    slot of each stored retard put back], the four retards at each
    decision, the engine); `late`: both raisings of the level that much
    later, the run as long. `e.limits`: at each decision what the update
    of the retard goes by besides the four -- the step and the two limits
    about the four's mean (`D2B2`, `D2B7`, `D2B8`), the count that holds
    those off (`D2BD`), the limit outright (`D2AE`) and the three bits the
    update branches on (`0x0F9E1`-`0x0FA6D`)."""
    e = engine(img, 1000)
    if cam is not None:
        e.CAM = cam
    e.drive(5000 / 40)
    e.analog[PLATE] = OPEN
    for r in (2000, 3500, 5000):
        e.load = full(r)
        e.crank(centred(r))
        e.run(0.3)
    # the run up to 5,000 rpm is behind; **the record begins between two decisions** (format 19: at the run-up's
    # end one falls within some tens of us, and fifteen instructions more moved it over the line: one ignition
    # more in one run than in the other, every slot beside its neighbour) **and before the next one's window opens**:
    # the level is raised whole ignitions behind this moment, and 3 ms on it would be raised inside a window
    # -- and, format 21, **so far behind a decision, not behind a moment of the clock**: a decision, the spark 0.7 ms
    # on, the next window over 3 ms on. By the clock release 21's record began within some tens of us of a spark,
    # which the one run then had and the other had not: every spark beside its neighbour again, the same decisions
    # (of one cylinder's: the run-up may end between the two runs' turns at the same decision)
    while e.run(0.02, stop=(KNOCK_BACK,)) != KNOCK_BACK or e.bank != 3 or e.m[e.cpu.reg(0xE0)]:
        if e.time > 5:
            raise OffThePoint("no decision of the knock control's at 5,000 rpm")
    e.run(0.0013)
    e.since = len(e.sent)
    e.begun = e.time
    judged, put, trace = [], [], []
    e.first = {a: e.m[a] for a in range(*t.K_CELLS)}

    def go(seconds):
        end = e.time + seconds
        while end - e.time > 1e-5:
            at = e.run(end - e.time, stop=(KNOCK_BACK, PUT_AT))
            if at == KNOCK_BACK and e.bank == 3:
                judged.append((e.m[e.cpu.reg(0xE0)] >> 1, e.m[e.cpu.reg(0xFC)] >> 7))
                if judged[-1][1]:                        # a knock: what the decision compared
                    e.loud.append((judged[-1][0], e.m[e.cpu.reg(0xF5)], e.m[e.cpu.reg(0xF1)]))
                trace.append(bytes(e.m[a] for a in RETARD))
                e.limits.append((e.m[0xD2B2], e.m[0xD2B7], e.m[0xD2B8], e.m[0xD2BD], e.m[0xD2AE], e.m[0x88] & 2, e.m[0x90] & 2,
                                 e.m[0xA2] & 0x20))
                e.times.append(e.time)
                e.speeds.append(e.m[0xA4])
            elif at == PUT_AT and e.bank == 8:
                if e.m[e.cpu.reg(0xFB)] & 0x20 and e.m[e.cpu.reg(0xF2)]:
                    put.append(e.m[e.cpu.reg(0xFE)])
    e.limits, e.times, e.speeds, e.loud, e.heard = [], [], [], [], e.m[t.HEARD_N]
    for n, (level, seconds) in enumerate(KNOCKS):
        e.analog[KNOCK] = level
        go(seconds + (late if n == 0 else -late if n == len(KNOCKS) - 1 else 0))
    e.steady = (len(judged), len(e.coils))          # to here one region, the two images' runs side by side
    e.load = 60
    e.crank(centred(2500))
    go(1.0)
    e.load = full(5000)
    e.crank(centred(5000))
    go(1.0)
    e.moved = (len(judged), len(put), sum(k for _, k in judged))
    go(2.5)                                         # every slot's page behind the last count
    return judged, put, trace, e


KNOCK_LATE = (0.0, 0.12, 0.48)      # s: the level raised so much later too (the audit's A035.1)


def _beside(img, bare, late):
    """The image's run of `_knocked` and that of the image without the
    counts, side by side: (the image's run, what is wrong, a few words).

    **The decisions are held the same to the end, the retards and the
    sparks while the two runs stand under the same limits** (format 18;
    the audit's A035.1). The retard a knock may reach is the four's mean
    and a table's value over it (`D2B7`; bank 3's `D8E0`-`D9B4` writes it
    with the step `D2B2` and the lower limit `D2B8`), made anew by the
    program's background, some 0.2 to 1.2 s apart and at moments a few
    instructions more in a pass move by tenths of a second. A raising of
    the level that such a moment falls into is held at 8 steps in one run
    and goes on to 16 in the other, with the same decisions: both are the
    factory's own rule, and which of them a knock meets on the car is as
    free. **So the retards are held by the update itself**: wherever the
    two runs stand at the same four retards under the same limits, the
    four at the next ignition are the same; they may part only where the
    limits did. The sparks are held side by side to where the retards
    part."""
    judged, put, trace, e = run = _knocked(img, late=late)
    judged0, put0, trace0, e0 = _knocked(bare, late=late)
    bad = []
    if e.resets or e0.resets:
        bad.append(f"resets {e.resets[:2]} {e0.resets[:2]}")
    (nj, nc), (nj0, nc0) = e.steady, e0.steady
    whole = min(len(judged), len(judged0))         # (the run's end may cut one ignition off either)
    if judged[:whole] != judged0[:whole] or abs(len(judged) - len(judged0)) > 1:
        k = next((i for i, (a, b) in enumerate(zip(judged, judged0)) if a != b), min(len(judged), len(judged0)))
        bad.append(f"the decisions differ from the image without the counts, first at ignition {k} of "
                   f"{len(judged)} and {len(judged0)}")
    n_ = min(nj, nj0)
    same = next((i for i in range(n_) if trace[i] != trace0[i]), n_)    # to here the same four retards at each
    # ... and wherever the two stand at the same four retards under the same limits, the same four at the next
    step = [i for i in range(n_ - 1) if trace[i] == trace0[i] and e.limits[i] == e0.limits[i]
            and trace[i + 1] != trace0[i + 1]]
    if nj != nj0 or step:
        bad.append(f"the retards differ from the image without the counts behind the same four under the same "
                   f"limits, {len(step)} times of {nj} and {nj0} ignitions, first at {step[:1]}")
    if same < n_ and e.limits[same - 1] == e0.limits[same - 1] and same:
        bad.append(f"the retards part at ignition {same} with the limits the same before it")
    end = min(q.times[same - 1] - q.begun for q in (e, e0)) if 0 < same < n_ else None
    a, b = ([x for x in sparks_of(q, 0) if q.begun < x[0] <= (q.coils[n - 1][0] if end is None else q.begun + end)]
            for q, n in ((e, nc), (e0, nc0)))
    def between(p, others, limit=SPARK_LIMIT):
        """Whether the spark `p` is one of `others`, or lies between two of them: where the retard moves
        from one ignition to the next, a pass of one run can catch a value on the way that the other's
        passes, which fall elsewhere against the crank, step over."""
        d = [(q[1] - p[1] + 360) % 720 - 360 for q in others]
        return bool(d) and min(d) <= limit and max(d) >= -limit
    # a step the program makes in the spark's sum may fall some ignitions apart in the two: the 10 ms loop's by
    # a pass, **and a term its slower loops bring in by one of their turns** (format 17: at 5,000 rpm and full
    # throttle five steps come in some tenths of a second behind the plate, 0.24 s on one image and 0.64 s on
    # another, the original included -- the passes run free there and a few instructions move which turn sees
    # it). So a spark is held to the same cylinder's in the other run within `SPARK_TURN` s, not to its own number,
    # and from the moment the engine stands at 5,000 rpm: on the way up the map moves under every spark --
    # **each run's sparks in the other's** (format 18: one way alone a spark of the other run could go unheld),
    # **a spark between two of the other's as good as one of them** (`between`; with the engine steady the two
    # it lies between are one value, and the limit is as it was)
    far = [(words, round(p[0] - x[0][0], 4), round(p[1], 2), p, o, i)
           for words, x, z in (("the image's", a, b), ("the other's", b, a)) for i, p in enumerate(x)
           for o in [[z[k] for k in range(i % 4, len(z), 4) if abs(z[k][0] - p[0]) <= SPARK_TURN]]
           if not between(p, o)]
    # ... **and one coil event in some hundreds comes late by itself, in the original too** (format 18: at 5,000
    # rpm a degree is 33 us, an interrupt held off by the factory's own for so long; of some 9,150 sparks at
    # full throttle ten over 1 deg in the original, to 1.30, and ten in release 19, to 1.21; the farthest met
    # here, 1.44, had not one byte of ours run in the 0.3 ms about it). `SPARK_STRAYS` of a run's some 500 may
    # stand to `SPARK_STRAY` deg off, **each with the same cylinder's next spark in its place again**: anything
    # the counts did to the spark would be in every one
    # ... **and the engine speed's byte a unit off its place for one pass moves the map's cell** (format 19: 124
    # for 125 for 10 ms at a steady 5,000 rpm, `A4` as the factory measures it, and three sparks a step earlier,
    # with no knock decided yet): a spark a map's step off within `SPEED_TURN` s behind such a pass is its
    off = {}
    for words, q in (("the image's", e), ("the other's", e0)):
        steady = collections.Counter(q.speeds[:len(q.speeds) // 3]).most_common(1)[0][0]
        off[words] = [t_ - q.begun for t_, v in zip(q.times, q.speeds) if abs(v - steady) == 1]
    far = [f for f in far if not (between(f[3], f[4], SPARK_LIMIT + 0.75) and any(
        0 <= f[3][0] - q.begun - t_ <= SPEED_TURN
        for words, q in (("the image's", e), ("the other's", e0)) if words == f[0] for t_ in off[words]))]
    lone = {(f[0], f[5]) for f in far}
    stray = [f for f in far if between(f[3], f[4], SPARK_STRAY) and (f[0], f[5] + 4) not in lone]
    far = [f[:3] for f in far] if len(stray) != len(far) or any(
        sum(f[0] == w for f in stray) > SPARK_STRAYS for w in ("the image's", "the other's")) else []
    if (len(a) != len(b) if end is None else abs(len(a) - len(b)) > 1) or far:
        bad.append(f"the sparks differ from the image without the counts: {len(a)} and {len(b)}, {far[:4]}")
    return run, bad, (f"{sum(k for _, k in judged)} knocks, the two at the same retards "
                      + ("throughout" if same >= n_ else f"to ignition {same} of {nj}, then each by its own")
                      + f", {len(a)} sparks held")


def counted(image, before, arg):
    """**The knock control's decisions counted** (format 16; was
    docs/proposals.md C83): the sensor's level raised twice at 5,000 rpm
    and full throttle, a region left and entered again.

    - **The counts change nothing**: the same run on the image with the
      ECU's own eighteen bytes and its store back in the hooks' places
      gives, while the engine stands in one region, the same decision at
      every ignition judged, the same four retards at each and the same
      sparks at the coils (`SPARK_LIMIT`; a step the program makes in the
      spark's sum within `SPARK_TURN` s, a turn of its slower loops), and
      the same decisions to the end. **Behind a change of the region the two are not held side by
      side**: at 5,000 rpm and full throttle the 10 ms loop runs free, the
      few instructions more move it against the crank, and which pass
      first sees the new region is then another -- the retards go through
      the same values some milliseconds apart. **Nor past the first
      ignition at which the two stand under another limit of the retard**
      (format 18, the audit's A035.1; `_beside`): from there each run is
      held to its own limit, and the whole is run with the level raised
      `KNOCK_LATE` later too.
    - **The counts are the decisions**: by slot, the knocks counted (by
      the reference and by the level together) are the decisions that
      set the knock's bit; the ignitions judged are the passes through
      the decision; the stored retards put back are the stores of a value
      not nought on entering a region.
    - **Page 11 sends them**: every frame of it the cells of its slot as
      they stood, a slot after the other, and the camshaft's edge.
    - **Page 13 says how loud each was** (from release 20; was C88): every
      knock decided is shown, its number, its cylinder, the integral and
      what it was held to being the decision's own registers."""
    if not image.sends or not counts(image):
        return nothing_for("the image does not count the knock control's decisions")
    bare = bytearray(image.img)
    for at, old in ((y.KNOCK_HOOK, y.KNOCK_OLD), (y.PUT_HOOK, y.PUT_OLD)):
        bare[at:at + len(old)] = old
    bad, told = [], []
    for late in KNOCK_LATE:
        run, wrong, words = _beside(image.img, bytes(bare), late)
        bad += [f"{w} (the level raised {1000 * late:.0f} ms later)" if late else w for w in wrong]
        told.append(words)
        if not late:
            judged, put, trace, e = run
    a = [x for x in sparks_of(e, 0) if e.begun < x[0] <= e.coils[e.steady[1] - 1][0]]
    knocks = sum(k for _, k in judged)
    if not knocks or not put:
        raise OffThePoint(f"{knocks} knocks decided and {len(put)} stored retards put back: nothing to count")
    cell = lambda at: (e.m[at] - e.first[at]) & 0xFF  # noqa: E731
    for slot in range(4):
        want = sum(k for s, k in judged if s == slot)
        got = cell(t.K_COUNTS + 2 * slot) + cell(t.K_COUNTS + 2 * slot + 1)
        if got != want:
            bad.append(f"slot {slot}: {got} knocks counted, {want} decided")
        if cell(t.K_PUT + slot) != put.count(slot):
            bad.append(f"slot {slot}: {cell(t.K_PUT + slot)} put back counted, {put.count(slot)} made")
    n = (word(e, t.K_JUDGED) - (e.first[t.K_JUDGED] | e.first[t.K_JUDGED + 1] << 8)) & 0xFFFF
    if n != len(judged):
        bad.append(f"{n} ignitions counted as judged, {len(judged)} were")
    pages = [m59bus.decode(m59bus.REST, d) for _, i, d in e.sent[e.since:] if i == m59bus.REST]
    pages = [d for d in pages if d and d["page"] == m59bus.KNOCK_PAGE]
    turn = [d["knock_slot"] for d in pages]
    if len(pages) < 8 or any(y_ != (x + 1) % 4 for x, y_ in zip(turn, turn[1:])):
        bad.append(f"page {m59bus.KNOCK_PAGE}: {len(pages)} frames, the slots {turn[:12]}")
    last = {d["knock_slot"]: d for d in pages}
    for slot, d in sorted(last.items()):
        if (d["knock_ref"] + d["knock_level"] - e.m[t.K_COUNTS + 2 * slot] - e.m[t.K_COUNTS + 2 * slot + 1]) & 0xFF \
                or d["knock_put"] != e.m[t.K_PUT + slot] or d["cam_edge"] != e.m[t.CAM_EDGE]:
            bad.append(f"page {m59bus.KNOCK_PAGE}'s last frame of slot {slot} is not the cells: {d}")
    said = ""
    if hears(image):
        want = {(e.heard + 1 + k) & 0xFF: (t.FIRING[slot], loud, limit) for k, (slot, loud, limit) in enumerate(e.loud)}
        frames_ = [m59bus.decode(m59bus.REST, d) for _, i, d in e.sent[e.since:] if i == m59bus.REST]
        frames_ = [d for d in frames_ if d and d["page"] == m59bus.HEARD_PAGE]
        got, twice = {}, []
        for d in frames_:
            for n_, *one in m59bus.heard(d):
                twice += [n_] if got.setdefault(n_, tuple(one)) != tuple(one) else []
        got = {k: v for k, v in got.items() if k in want or (k - e.heard - 1 & 0xFF) < 128}
        if twice or got != want or e.m[t.HEARD_N] != (e.heard + len(e.loud)) & 0xFF:
            bad.append(f"page {m59bus.HEARD_PAGE}: {len(frames_)} frames show {sorted(got.items())[:6]}, decided were "
                       f"{sorted(want.items())[:6]}; {e.m[t.HEARD_N]} counted, told twice apart {twice[:3]}")
        said = (f"; page {m59bus.HEARD_PAGE} shows every one of them once decided, its cylinder, how loud and what it was "
                f"held to as the decision compared them, {min(b / c for _, b, c in e.loud):.2f} to "
                f"{max(b / c for _, b, c in e.loud):.2f} times over")
    return not bad, "; ".join(bad[:3]) if bad else (
        f"5,000 rpm at full throttle, the knock sensor's level raised twice, a region left and entered again: "
        f"{len(judged)} ignitions judged, {knocks} knocks decided, {len(put)} stored retards put back -- the same "
        f"decisions as with the ECU's own bytes in the hooks' places, the same four retards at each and the same "
        f"sparks while the two stand under the same limits of the retard, the level raised as written and "
        f"{', '.join(f'{1000 * x:.0f}' for x in KNOCK_LATE[1:])} ms later ({'; '.join(told)}); counted by slot as decided, {n} judged; page {m59bus.KNOCK_PAGE} {len(pages)} times, "
        f"a slot after the other, its last frames the cells{said}"), {
        "judged": len(judged), "knocks": knocks, "put": len(put), "pages": len(pages)}


def reads_teeth(image):
    """Whether the image reads the crank's teeth on the overrun's fuel cut
    (version 9 of `...-tel9`'s code as it was built anew; release 19): the
    call for it in the tuning's pass."""
    return bytes((0x30 | t.CUT[1], t.CUT[0], 6, 0xB1, y.TEETH_CALL, 0xF7)) in bytes(image.img)


TEETH_RPM, TEETH_LOAD = 2000, 14    # an overrun in gear: the pedal let go, the cut standing
#: the firing dead centre of cylinders 1 to 4 on `Ecu.angle()`'s degrees (`m59loop.FIRES`), and
#: what each is given here: its teeth behind the dead centre so much longer, those before it
#: so much shorter -- a cylinder that gives back less than it took
TEETH_DEAD = {1: 441, 2: 261, 3: 621, 4: 81}
TEETH_LOSS = {1: 0.0, 2: -0.002, 3: 0.004, 4: 0.001}
TEETH_SHARE = 0.85                  # of the segments run, the least that have to be in the sums
TEETH_PASS = 0.3                    # ms a pass may take over the original's with the cut standing


def _uneven(h):
    """A tooth's time over the mean by the half tooth (`Ecu.shape`): the
    crank slowed into every dead centre, and each cylinder's `TEETH_LOSS`."""
    out = 1.0
    for c, dead in TEETH_DEAD.items():
        d = (3 * h - dead + 360) % 720 - 360
        if -90 <= d < 90:
            out += 0.02 * math.cos(math.pi * d / 180) + (TEETH_LOSS[c] if d >= 0 else -TEETH_LOSS[c])
    return out


def _overrun(img, rpm, load=TEETH_LOAD, wait=4.0):
    """An engine at `rpm` in gear with the pedal let go for `wait` s, its
    crank uneven."""
    e = engine(img, 1000)
    e.drive(45)
    e.shape = _uneven
    e.load = load
    e.crank(rpm)
    e.run(wait)
    return e


def _signed(v):
    return (v + 0x8000 & 0xFFFF) - 0x8000


TEETH_GAPS = (30, 225, 255, 256, 257, 481, 512, 768)     # passes away from the cut, or out of its speeds: the count's turn is 256
TEETH_RINGS = (15000, 19365, 23000)            # us a segment: 2,000, 1,549 and 1,304 rpm


def cut_again(img, away, period, phase=0, speeds=False):
    """The teeth's routine by itself on an even ring (the audit's A035.2):
    45 passes with the cut, `away` passes without it -- or, `speeds`, with
    it and the engine over the speeds it is read at --, then the cut again,
    no page ever filled: what is dropped is dropped with the bus silent
    too. 225 and 481: a whole wait behind them the part kept is a turn of
    the count old (the audit's follow-up). (the wait as
    the first pass back left it, the passes to the first segment added
    behind it, how far the worst sum stands from its count of the ring's
    one figure, the segments added before): on an even ring every figure
    is the same, whatever was kept of a segment."""
    cells = {t.LATCH + 1: 0x38, t.OURS: t.OURS_KEY, t.X_REG: 750000 // period, t.Y_REG: 14}
    with t.tel9():
        cpu = t._Banked(t._data6(img, cells), img)

        def call(at):
            cpu._push(0xAAAA)
            cpu.run(at, {0xAAAA})

        def a_pass(i, cut, fast=False):
            at = i * 10000 + phase
            seg, n = divmod(at * 30 // period, 30)
            cpu.m[t.CUT[0]] = cut << t.CUT[1]
            cpu.m[t.X_REG] = t.TE_HIGH + 4 if fast else 750000 // period
            cpu.m[0x3E] = seg % 4
            cpu.ww(t.TEETH_NEXT, t.TEETH_RING + 2 * n)
            cpu.ww(t.TEETH_MARK, seg * period & 0xFFFF)
            for j in t.TEETH_AT:                    # the stamp `j` holds: this segment's, or still the last's
                cpu.ww(t.TEETH_RING + 2 * j, ((seg - (n <= j)) * period + (j + 1) * period // 30) & 0xFFFF)
            call(tune.ENTRY["step"])
            return sum(cpu.m[t.TE_SEEN:t.TE_SEEN + 4])

        call(tune.ENTRY["boot"])
        for i in range(45):
            before = a_pass(i, 1)
        for i in range(45, 45 + away):
            a_pass(i, 0 if not speeds else 1, speeds)
        wait, first = None, None
        for n in range(1, 60):
            now = a_pass(44 + away + n, 1)
            if n == 1:
                wait = cpu.m[t.TE_WAIT]
            if now > before and first is None:
                first = n
        e_, m_, l_ = ((j + 1) * period // 30 for j in t.TEETH_AT)
        one = l_ - m_ - e_                          # a segment's figure on this ring: the stamps' rounding
        off = max(abs(_signed(cpu.rw(t.TE_NET + 2 * k) - one * cpu.m[t.TE_SEEN + k])) for k in range(4))
    return wait, first, off, before


def teeth(image, before, arg):
    """**The crank's teeth on the overrun's fuel cut** (format 17; was
    docs/proposals.md C82): an overrun at `TEETH_RPM` with the cut
    standing, the crank uneven and each cylinder given a loss of its own
    (`TEETH_LOSS`).

    - **The sums are the stamps'**: every figure added to a cylinder's sum
      is, to the count, what the ECU's own four stamps of one segment of
      that cylinder say -- the running segment's or the one before --, no
      segment is added twice, each add counts one, and `TEETH_SHARE` of
      the segments run are in the sums.
    - **The cylinders are the cylinders**: by the page's own names, 3 less
      2 and 1 less 4 come out as the losses given.
    - **The page**: one pair after the other, the cut's bit set, its last
      frames the cells.
    - **Nothing off the cut or off the speeds**: at the idle, at
      `TEETH_RPM` with the pedal held and with the cut at 3,000 rpm the
      sums stand at nought.
    - **Not at the cut's ends**: with the pedal let go at speed no segment
      is added before the cut has stood `m59tel.TE_SETTLE` passes -- what
      was injected before it burns in the first --, and with the pedal
      pressed again none from the pass that takes the cut away.
    - **The cut again** (format 18, the audit's A035.2: the count of
      passes the routine goes by is a byte): the pedal let go a second
      time, the wait anew; and the routine by itself on an even ring
      (`cut_again`), the cut away -- or kept, with the engine out of the
      speeds -- for `TEETH_GAPS` passes at `TEETH_RINGS`, the cut taken
      away at eight places of a segment: a wait of its own behind every
      return, and no sum off what an even ring gives.
    - **A pass with the cut standing** takes no more than `TEETH_PASS` ms
      over the original's; no fault filed, no reset."""
    if not image.sends or not reads_teeth(image):
        return nothing_for("the image does not read the crank's teeth")
    bad = []
    e = _overrun(image.img, TEETH_RPM)
    if not e.m[t.CUT[0]] >> t.CUT[1] & 1:
        raise OffThePoint("the fuel cut did not come")
    known, since, begun = filed(e), len(e.sent), e.time
    first = bytes(e.m[t.TE_CELLS[0]:t.TE_CELLS[1]])
    e.watch()
    e.run(4.0)
    wrote, slot_now = e.writes, e.m[0x3E]
    e.watch(False)
    # the ring as the PTS and the ECU's own code wrote it, segment by segment
    mem = {}
    segs = [{}]                                     # each: the mark's stamp and the three read beside it
    sums = [first[2 * k] | first[2 * k + 1] << 8 for k in range(4)]
    seen = list(first[8:12])
    adds = []                                       # (the segment running then, `3E`'s place, the figure)
    stood = [[(sums[k], seen[k])] for k in range(4)]    # what each sum and its count held together
    for a, v, _ in wrote:
        mem[a] = v
        if a == t.TEETH_MARK + 1:
            segs.append({"mark": mem.get(a - 1, 0) | v << 8})
        elif a - 1 in (t.TEETH_EARLY, t.TEETH_MID, t.TEETH_LATE):
            segs[-1][a - 1] = mem.get(a - 1, 0) | v << 8
        elif t.TE_NET <= a < t.TE_NET + 8 and a & 1:
            k = a - t.TE_NET >> 1
            now = mem.get(a - 1, 0) | v << 8
            adds.append((len(segs) - 1, k, _signed(now - sums[k])))
            sums[k] = now
        elif t.TE_SEEN <= a < t.TE_SEEN + 4:
            k = a - t.TE_SEEN
            if (v - seen[k]) & 0xFF != 1 or not adds or adds[-1][1] != k:
                bad.append(f"the count of `3E` {k} from {seen[k]} to {v} with no figure added before it")
            seen[k] = v
            stood[k].append((sums[k], v))
    last = len(segs) - 1                            # the segment running at the end is `3E`'s now
    place = lambda n: (slot_now - (last - n)) & 3   # noqa: E731
    figure = lambda g: (_signed(g[t.TEETH_LATE] - g[t.TEETH_MID] - g[t.TEETH_EARLY] + g["mark"])  # noqa: E731
                        if len(g) == 4 else None)
    used = set()
    for n, k, v in adds:
        if n < 2:                                   # of a segment begun before the watch
            continue
        of = [m_ for m_ in (n, n - 1) if m_ >= 1 and place(m_) == k]
        if not of or figure(segs[of[0]]) != v or of[0] in used:
            bad.append(f"a figure of {v} us added for `3E` {k} in segment {n}: the stamps say "
                       f"{[figure(segs[m_]) for m_ in of]}" + (", added before" if of and of[0] in used else ""))
        else:
            used.add(of[0])
    whole = [n for n in range(2, last) if len(segs[n]) == 4]
    if len(whole) < 100 or len(used) < TEETH_SHARE * len(whole):
        bad.append(f"{len(used)} of {len(whole)} segments in the sums")
    # the page, and the cylinders by its names
    pages = [m59bus.decode(m59bus.REST, d) for _, i, d in e.sent[since:] if i == m59bus.REST]
    pages = [d for d in pages if d and d["page"] == m59bus.TEETH_PAGE]
    turn = [d["teeth_pair"] for d in pages]
    if len(pages) < 6 or any(a == b for a, b in zip(turn, turn[1:])) or not all(d["teeth_cut"] for d in pages):
        bad.append(f"page {m59bus.TEETH_PAGE}: {len(pages)} frames, the pairs {turn[:12]}, the cut's bit "
                   f"{[d['teeth_cut'] for d in pages[:12]]}")
    mean = {}
    for d in {d["teeth_pair"]: d for d in pages}.values():
        for c, name in zip(m59bus.TEETH_PAIRS[d["teeth_pair"]], ("teeth_first", "teeth_second")):
            k = t.FIRING.index(c)
            if (d[name] & 0xFFFF, d[name + "_n"]) not in stood[k]:
                bad.append(f"page {m59bus.TEETH_PAGE}'s last frame of cylinder {c} is nothing the cells held: {d}")
            got = _signed(d[name] - (first[2 * k] | first[2 * k + 1] << 8))
            count = (d[name + "_n"] - first[8 + k]) & 0xFF
            mean[c] = got / count if count else None
    us = 1_000_000 / TEETH_RPM                      # a tooth; `TEETH_SIDE` behind the dead centre, as many before
    for a, b in m59bus.TEETH_PAIRS:
        want = 2 * t.TEETH_SIDE * us * (TEETH_LOSS[a] - TEETH_LOSS[b])
        if mean.get(a) is None or mean.get(b) is None or abs(mean[a] - mean[b] - want) > max(3.0, 0.2 * abs(want)):
            bad.append(f"cylinder {a} less {b}: {mean.get(a)} less {mean.get(b)} us a segment, {want:.1f} given")
    for k in range(4):
        if word(e, t.TE_NET + 2 * k) != sums[k] or e.m[t.TE_SEEN + k] != seen[k]:
            bad.append(f"the cells of `3E` {k} are not what was written")
    new = sorted(set(filed(e)) - set(known))
    if new or e.resets:
        bad.append(f"faults {[in_words(e, filed(e)[k]) for k in new]}, resets {e.resets[:2]}")
    took = passes(e, begun)
    o = _overrun(image.orig, TEETH_RPM)
    at = o.time
    o.run(4.0)
    was = passes(o, at)
    if took > was + TEETH_PASS:
        bad.append(f"a pass with the cut standing takes {took:.2f} ms, the original's {was:.2f}")
    # nothing off the cut, nothing off the speeds
    quiet = []
    for words, rpm, load, cut_ in (("at the idle", 820, IDLE, 0), (f"at {TEETH_RPM:,} rpm with the pedal held",
                                                                    TEETH_RPM, 60, 0),
                                   ("with the cut at 3,000 rpm", 3000, TEETH_LOAD, 1)):
        q = _overrun(image.img, rpm, load, wait=3.0) if rpm != 820 else engine(image.img, 820)
        q.run(1.5)
        if (q.m[t.CUT[0]] >> t.CUT[1] & 1) != cut_:
            raise OffThePoint(f"{words}: the cut's bit is not {cut_}")
        if any(q.m[t.TE_NET:t.TE_SEEN + 4]) or q.resets:
            bad.append(f"{words}: the sums {bytes(q.m[t.TE_NET:t.TE_SEEN + 4]).hex()}, resets {q.resets[:2]}")
        quiet.append(words)
    # the cut's two ends
    q = _overrun(image.img, TEETH_RPM, 60, wait=2.0)
    cut_on = lambda: q.m[t.CUT[0]] >> t.CUT[1] & 1  # noqa: E731
    seen_ = lambda: bytes(q.m[t.TE_NET:t.TE_SEEN + 4])  # noqa: E731

    def until(what, most):
        end = q.time + most
        while q.time < end and not what():
            q.run(0.002)
        return q.time if what() else None
    if cut_on() or any(seen_()):
        raise OffThePoint("the pedal held: the cut stands, or a segment was added")
    q.load = TEETH_LOAD
    came = until(cut_on, 4.0)
    first_add = came and until(lambda: any(seen_()), 2.0)
    settle = t.TE_SETTLE * 0.01
    if not first_add or not settle - 0.012 <= first_add - came <= settle + 0.15:
        bad.append(f"the first segment added {None if not first_add else round(first_add - came, 3)} s behind "
                   f"the cut's coming, {settle:.2f} s wanted")
    q.run(1.0)
    q.load, q.analog[PLATE] = 60, HALF
    gone = until(lambda: not cut_on(), 2.0)
    held = seen_()
    q.run(1.0)
    if gone is None or seen_() != held or cut_on():
        bad.append("a segment added behind the cut's end" if gone else "the cut did not end with the pedal pressed")
    # the cut again (the audit's A035.2): on the whole ECU a wait of its own, and the routine by itself on an
    # even ring over every turn of the passes' count, the cut away and the engine out of the speeds
    q.load, q.analog[PLATE] = TEETH_LOAD, SHUT
    back = until(cut_on, 4.0)
    again = back and until(lambda: seen_() != held, 2.0)
    if not again or not settle - 0.012 <= again - back <= settle + 0.15:
        bad.append(f"the cut again: the first segment added {None if not again else round(again - back, 3)} s "
                   f"behind its coming, {settle:.2f} s wanted")
    turns = wrong = 0
    for period in TEETH_RINGS:
        for away in TEETH_GAPS:
            for speeds in (False, True):
                for phase in range(0, period, period // 7):
                    wait, first_, off, had = cut_again(image.img, away, period, phase, speeds)
                    turns += 1
                    if off or not had or first_ is None or (not speeds and (wait > 1 or first_ < t.TE_SETTLE)):
                        wrong += 1
                        if wrong == 1:
                            bad.append(f"the cut {'kept, the engine out of the speeds' if speeds else 'away'} for "
                                       f"{away} passes at {period} us a segment: the wait {wait} on the first "
                                       f"pass back, a segment added {first_} passes behind it, the sums "
                                       f"{off} us off an even ring's")
    return not bad, "; ".join(bad[:3]) if bad else (
        f"an overrun at {TEETH_RPM:,} rpm with the fuel cut, the crank uneven, 4 s: {len(used)} of {len(whole)} "
        f"segments in the sums, each figure the ECU's own four stamps' to the count, none twice; by the "
        f"page's names cylinder 3 less 2 {mean[3] - mean[2]:+.1f} us a segment and 1 less 4 "
        f"{mean[1] - mean[4]:+.1f}, as given; page {m59bus.TEETH_PAGE} {len(pages)} times, a pair after the "
        f"other; the first segment added {first_add - came:.2f} s behind the cut's coming and none behind its end, and {again - back:.2f} s behind its coming again; the routine by itself on an even ring, the cut away or the engine out of the speeds for {', '.join(map(str, TEETH_GAPS))} passes, {turns} runs: a wait of its own every time and no figure off the ring's; a pass {took:.2f} ms, the original's {was:.2f}; the sums at nought {', '.join(quiet)}; no "
        f"fault filed, no reset"), {
        "segments": len(whole), "added": len(used), "pass": round(took, 2), "pass_original": round(was, 2),
        "pages": len(pages)}


CAM_MOVES = (0, 5, -5, 10)          # half teeth of the crank wheel, 3 degCA each: a belt a tooth out is some five


def cam(image, before, arg):
    """**The camshaft's edge on page 11** (format 16; was docs/proposals.md
    C84): the desk's camshaft pin put `CAM_MOVES` half teeth from its
    place, from the start and at a jump with the engine running. The byte
    of the page is the place by so many counts, the engine running on as it
    did; **and the program files nothing for it, but our own fault where
    the image has one and the edge is out of its place** (`belts()`;
    `moved` holds that by itself)."""
    if not image.sends or not counts(image):
        return nothing_for("the image does not send the camshaft's edge")
    bad, seen, base = [], [], None

    def edge(e, since):
        pages = [m59bus.decode(m59bus.REST, d) for _, i, d in e.sent[since:] if i == m59bus.REST]
        return [d["cam_edge"] for d in pages if d and d["page"] == m59bus.KNOCK_PAGE]
    for move in CAM_MOVES:
        e = engine(image.img, 0, kept=image.kept)
        e.CAM = (m59ecu.Ecu.CAM + move) % 120
        e.key()
        e.crank(820)
        e.run(2.5)
        known, since = filed(e), len(e.sent)
        e.run(2.0)
        got = edge(e, since)
        if base is None:
            base = got[-1] if got else None
        if not got or set(got) != {(base + move) & 0xFF}:
            bad.append(f"the pin {move:+d} half teeth from the start: the page says {sorted(set(got))}, "
                       f"{base} with the pin in its place")
        e.CAM = (e.CAM + 5) % 120                   # and a jump of a tooth with the engine running
        e.run(1.0)
        since, coils = len(e.sent), len(e.coils)
        e.run(2.0)
        got = edge(e, since)
        if not got or set(got) != {(base + move + 5) & 0xFF}:
            bad.append(f"the pin jumped 5 half teeth from {move:+d}: the page says {sorted(set(got))}")
        new = sorted(set(filed(e)) - set(known) - ({t.BELT_ENTRY} if belts(image) else set()))
        if new or e.resets or len(sparks_of(e, coils)) < 40:
            bad.append(f"the pin at {move:+d} and jumped: faults {[in_words(e, filed(e)[k]) for k in new]}, "
                       f"resets {e.resets[:2]}")
        seen.append((move, got[-1] if got else None))
    return not bad, "; ".join(bad[:3]) if bad else (
        f"the camshaft's pin {', '.join(f'{m:+d}' for m in CAM_MOVES)} half teeth from its place at the start, "
        f"and jumped five more at an 820 rpm idle: page {m59bus.KNOCK_PAGE}'s byte {base} with the pin in its "
        f"place and one more a half tooth every time; no fault of the ECU's filed for any of it, no reset, the sparks on"), {
        "edge": base}


def belts(image):
    """Whether the image files a fault of our own for a camshaft out of
    its place against the crank (version 10 of `...-tel9`'s code; release
    20 on)."""
    return bytes(image.img[y.BELT_HOOK:y.BELT_HOOK + 7]) != y.BELT_OLD


#: (half teeth from the car's place, rpm, the kind of fault or None): the places either side of both
#: ends, at the idle and where a car drives
BELT_RUNS = ((6, 820, t.BELT_LATE), (-6, 820, t.BELT_EARLY), (5, 820, t.BELT_LATE), (4, 820, None),
             (-3, 820, None), (-4, 820, t.BELT_EARLY), (6, 2600, t.BELT_LATE), (-6, 2600, t.BELT_EARLY),
             (4, 2600, None), (12, 3400, None))
#: filed within this, by the engine speed: 25 looks, one each time round the ECU's own diagnosis -- 80 ms at
#: the idle, some 95 at 1,500 rpm and 170 at 2,600, the program having less time over
BELT_S = {820: 2.4, 1500: 3.2, 2600: 5.6}


def on_page(e, entry, wait=3.6):
    """The record of the fault table's `entry` **as the bus says it**: the
    three parts of 0x6B6's page 6 put together, `m59bus.decode`'s names, and

    - `bytes`: the record's own sixteen bytes in the memory;
    - `off`: every cell of the three parts, the count of the records
      with them, that is not what the memory held as the part was sent
      (the memory looked at every `LOOK`, over the last two passes before
      the frame and at once behind it: a fault of the desk's own company
      is filed and taken back within one pass, again and again);
    - `edges`: the camshaft's edge, degCA, of the page 11s among the parts
      or within a round of the pages behind the last (`BESIDE`): an older
      or a later one is not beside the record;
    - `span`: the seconds from the first part to the last thing used.

    None where no whole one came. The page is set to the record first: with
    the desk's own company in the memory its turn is some 15 s away; and set anew where the record has
    moved, one before it taken out."""
    end, at = e.time + wait, None
    while e.time < end:
        now = filed(e).get(entry)
        if now is None:
            return None
        if now != at:
            at, n, since, looks = now, (now - t.FAULTS) // 16, e.time, []
            e.can.r[t.SHOWN & 0xFF] = n - 1 | 0x80 if n else 0xFF     # the cell is a message object's
        looks.append((e.time, min(word(e, t.FAULTS_END), t.FAULTS_END) - t.FAULTS >> 4, bytes(e.m[at:at + 16])))
        e.run(LOOK)
        parts, edges = {}, []
        for when, ident, d in e.sent:
            if ident != m59bus.REST or when < since:
                continue
            v = m59bus.decode(m59bus.REST, d)
            if v["page"] == m59bus.FAULT_PAGE and v.get("fault_i") == n and v.get("fault_part", 3) < 3:
                parts[v["fault_part"]] = when, v
            elif v["page"] == m59bus.KNOCK_PAGE:
                edges.append((when, v["cam_edge"] % 60 * 3))
        if len(parts) < 3:
            continue
        first, last = min(w for w, _ in parts.values()), max(w for w, _ in parts.values())
        edges = [(w, x) for w, x in edges if first <= w <= last + BESIDE]
        if edges and looks[-1][0] >= last:
            off = []
            for part, (when, v) in sorted(parts.items()):
                near = [x for k, x in enumerate(looks) if x[0] >= when - 0.02 - 1e-6 and (k == 0 or looks[k - 1][0] < when)]
                ways = [[f"{k} {v[k]:02X} for {w:02X}" for k, w in sent_of(part, records, r).items() if v[k] != w] for _, records, r in near]
                off += min(ways, key=len)
            return dict({k: x for _, v in parts.values() for k, x in v.items()}, bytes=looks[-1][2], off=off,
                        edges=[x for _, x in edges], span=max(last, edges[-1][0]) - first)
    return None


LOOK, BESIDE = 0.005, 0.56           # `on_page()`'s look at the memory, s; a round of 0x6B6's pages is 0.52


def sent_of(part, records, r):
    """What a part of the fault page has to carry of the record `r` with
    `records` in the memory: every cell of it by `m59tel`'s own table."""
    out = {"faults": records}
    for f in t.FAULT_PARTS[part]:
        if f.kind != "code":
            out[f.name] = r[f.addr] | r[f.addr + 1] << 8 if f.kind == "recw" else r[f.addr]
    return out


def the_same(stages):
    """What of one record changed from stage to stage, [(when, `on_page()`'s)]:
    whatever the ECU does with it later, who filed it, of which kind, how
    often, with what cells and when stay (the audit's A036.2)."""
    of = lambda x: dict({k: x[k] for k in ("fault_code", "fault_entry", "fault_count", "first_a", "first_b", "first_time",  # noqa: E731
                                           "last_a", "last_b", "last_time")}, kind=x["fault_state"] & 0x0F)
    told = [(when, of(x)) for when, x in stages if x]
    return [f"{when}: {k} {v:02X} for {told[0][1][k]:02X}" for when, x in told[1:] for k, v in x.items() if v != told[0][1][k]]


def unlike(told, entry, kind, present, cells=None):
    """What is wrong with `on_page()`'s record: our code, `kind`, whether
    `present`, filed once, its number -- and every cell the page carries the
    memory's as it was sent (`off`; bytes 3, 5 and 6 of a record never travel);
    `cells`: what the first two stored cells have to be about, (the engine
    speed's byte, the load), each to within four."""
    if told is None:
        return ["no whole record on page 6"]
    bad = []
    said = dict(fault_code=int(t.BELT_CODE[1:], 16), fault_entry=entry, fault_count=1)
    bad += [f"{k} {told[k]:02X} for {v:02X}" for k, v in said.items() if told[k] != v] + told["off"]
    if told["fault_state"] & 0x0F != kind or bool(told["fault_state"] & 0x40) != present or not told["fault_obd"]:
        bad.append(f"its state {told['fault_state']:02X}, {told['fault_obd']:02X}")
    if cells and any(abs(told[k] - v) > 4 for k, v in zip(("first_a", "first_b"), cells)):
        bad.append(f"its cells {told['first_a']}, {told['first_b']} for {cells}")
    return bad


def moved(image, before, arg):
    """**A camshaft out of its place files our own fault** (format 19; was
    docs/proposals.md C85; what the bus says of it, format 20), on the whole ECU with every other test of its
    own running: the pin at the car's place, then jumped with the engine
    running.

    - **At the car's own place, and to +12 and -9 degCA of it, nothing is
      filed**; a tooth of the belt either way, some 18 degCA, is filed
      once within `BELT_S` (two seconds at the
      idle, some four at 2,600 rpm), as `BELT_CODE` in the table VCDS's reading
      takes, of the side it moved to, confirmed at once (byte 2), the
      engine firing on and no other fault for it.
    - **The lamp comes on** with it (0x480's b1 bit 3), and the record is
      a present one until the edge is home again, a sporadic one from
      then, as every record's.
    - **Over the speeds it is read at nothing is filed**, and what jumped
      there is once the engine is back under them.
    - **A start with the belt already out** files it as well, not before
      the start is over; a sender whose level stands files the ECU's own
      P0341 and not ours; an engine stopped and started with the belt
      right files nothing.
    - **The bus says it** (format 20; the audit's A036.2): 0x6B6's page 6,
      its three parts decoded (`on_page()`), is the record in the memory
      cell by cell as each was sent, the records counted right -- our code, the side, present or not, filed once, the
      engine speed and the load of the filing (the cells the entry names)
      --, beside a page 11 with the edge out of its place; with the edge
      home the same record, a sporadic one, **beside an edge in its
      place**; and after the ignition off and on, the memory kept and the
      crank still, the record as it was, page 11 with no edge yet; **the
      four of one record alike** in all that stays (`the_same()`)."""
    if not image.sends or not belts(image):
        return nothing_for("the image files no fault of our own for the camshaft's place")
    bad, said, mine, pages, longest = [], [], t.BELT_ENTRY, 0, 0.0
    home = m59ecu.Ecu.CAM

    def began(rpm, cam_=home, wait=3.4):         # the factory's own lamp test is 3.1 s of the engine running
        e = engine(image.img, 0, kept=image.kept)
        e.CAM = cam_
        e.key()
        e.crank(rpm)
        e.run(wait)
        return e

    def lamp(e):
        d = [d for _, i, d in e.sent if i == 0x480]
        return bool(d and d[-1][1] & 0x08)

    def until(e, seconds, want=True):
        end = e.time + seconds
        while e.time < end:
            if (mine in filed(e)) == want:
                return e.time
            e.run(0.04)
        return None
    for move, rpm, kind in BELT_RUNS:
        e = began(rpm)
        known, dark = set(filed(e)), not lamp(e)
        if mine in known or not dark:
            bad.append(f"at the car's place, {rpm} rpm: {'filed' if mine in known else 'the lamp on'}")
        e.CAM, at, coils = (home + move) % 120, e.time, len(e.coils)
        most = BELT_S.get(rpm, 3.0)
        got = until(e, most + 0.4)
        e.run(1.0)
        new = set(filed(e)) - known
        if (got is None) == (kind is not None) or new - {mine} or e.resets \
                or len(sparks_of(e, coils)) < rpm / 60 * 2 * (e.time - at) * 0.9 - 4:
            bad.append(f"the pin {move:+d} half teeth at {rpm} rpm: filed after "
                       f"{None if got is None else round(got - at, 2)} s, new faults {sorted(new)}, "
                       f"resets {e.resets[:1]}, {len(sparks_of(e, coils))} sparks")
            continue
        if kind is None:
            continue
        a = filed(e)[mine]
        r = bytes(e.m[a:a + 16])
        if in_words(e, a)[:5] != t.BELT_CODE or r[1] & 0x0F != kind or not r[1] & 0x40 or not r[2] \
                or r[7] != 1 or got - at > most or got - at < 1.6:
            bad.append(f"the pin {move:+d} at {rpm} rpm: the record {r.hex()}, {in_words(e, a)}, "
                       f"{got - at:.2f} s behind the jump")
        if not lamp(e):
            bad.append(f"the pin {move:+d} at {rpm} rpm: filed, and no lamp")
        told, off = [], abs(move) == 6
        if off:
            told.append(("out", on_page(e, mine), True, lambda x: y.belt(x) == kind))
            f = engine(image.img, 0, kept=e.ram())      # the ignition off and on, the memory kept
            told.append(("out, the ignition off and on", on_page(f, mine), True, lambda x: x == 0))
        e.CAM = home
        e.run(1.0)
        if mine not in filed(e) or e.m[filed(e)[mine] + 1] & 0x40:
            bad.append(f"the pin back from {move:+d}: the record {e.m[a + 1]:02X}, a present one still")
        if off:
            told.append(("home again", on_page(e, mine), False, lambda x: y.belt(x) is None))
            f = engine(image.img, 0, kept=e.ram())
            told.append(("home again, the ignition off and on", on_page(f, mine), False, lambda x: x == 0))
        for when, was, present, fits in told:
            wrong = unlike(was, mine, kind, present, (rpm / 40, e.load))
            if was and not all(fits(x) for x in was["edges"]):
                wrong.append(f"page 11's edge {sorted(set(was['edges']))} degCA")
            if wrong:
                bad.append(f"the pin {move:+d} at {rpm} rpm, {when}: " + ", ".join(wrong))
        changed = the_same([(when, was) for when, was, *_ in told])
        if changed:
            bad.append(f"the pin {move:+d} at {rpm} rpm, one record and not alike: " + ", ".join(changed))
        longest = max([longest] + [was["span"] for _, was, *_ in told if was])
        pages += len(told)
        said.append(f"{move:+d} at {rpm:,} rpm in {got - at:.1f} s")
    e = began(3400)                                 # what jumped over the speeds, found under them
    e.CAM = (home + 6) % 120
    e.run(1.5)
    over = mine in filed(e)
    e.crank(1500)
    if over or until(e, BELT_S[1500] + 0.4) is None:
        bad.append("a jump at 3,400 rpm: " + ("filed there" if over else "not filed at 1,500 rpm"))
    e = began(820, (home - 6) % 120, 0.1)           # the belt out before the start
    got = until(e, 6.0)
    if got is None:
        bad.append("the belt out before the start: not filed in 6 s of the engine turning")
    e = began(820)                                  # the sender dead: the ECU's own fault alone
    e.CAM = -1
    e.run(4.0)
    if mine in filed(e) or not e.m[0xC0F8] & 0x02:
        bad.append(f"the sender's level standing: ours {mine in filed(e)}, P0341's bit {e.m[0xC0F8] & 2}")
    e = began(820)                                  # stopped and started, the belt right
    e.crank(0)
    e.run(1.5)
    e.crank(820)
    e.run(3.5)
    if mine in filed(e):
        bad.append("stopped and started with the belt right: filed")
    return not bad, "; ".join(bad[:4]) if bad else (
        f"the camshaft's edge at the car's place ({t.BELT_LEAST}-{t.BELT_MOST} degCA are the belt's own): nothing "
        f"filed, running, stopped and started again; {t.BELT_CODE} filed once, confirmed at once and the lamp on, "
        f"for {', '.join(said)}, half teeth of 3 degCA, sporadic as soon as the edge is home; page 6 says it as the "
        f"memory had it as each part was sent, {pages} times read, whole within {longest:.1f} s: the code, the side, present or not, the engine speed and the load, the four readings of a record alike in all that stays, with the "
        f"edge out, home again beside a page 11 in its place, and after the ignition off and on; nothing at +4 and -3, "
        f"nor over {t.BELT_RPM[1] * 40:,} rpm until the engine is back under it; at a start with the belt out "
        f"{0 if got is None else got:.1f} s from the power on; the sender dead is P0341 alone; no reset, the engine "
        f"firing on"), {"filed": said}


TOP_RUNS = ((5600, False), (6000, True), (6200, True), (6400, True))   # rpm, whether over `TOP_FROM`


def read_as(read, want):
    """Whether the ignition read each slot's own byte: `read` {slot: the
    values read}, `want` the four."""
    return all(read.get(k) == {v} for k, v in enumerate(want))


def top(image, before, arg):
    """**Cylinder 3's own spark at the top** (format 19; release 20 on; the
    owner, 30/12/2026): at full throttle at the loads the car has there
    (`TOP_LOADS`), with nothing asked, the ECU's four bytes are the
    rule's, cylinder 3's `TOP_STEPS` later over `TOP_FROM` than its cell
    gives and the others' what their cells do; what the ignition reads is
    that, **each slot its own byte and no other, and every slot read**
    (the audit's A037.3d: cylinder 3's value read in any slot passed). With the tuning on set 0 the four are nought there."""
    if not image.sends or not tunes(image) or not cyls(image) or image.release < tune.TOP_FIRST:
        return nothing_for("the image has no step of cylinder 3's own at the top")
    bad, said = [], []
    names = tune.cell_names(image.release)
    rd = m96dis.logical(CYL_READ) + 5
    num, cells = own_set(image.img), own_cells(image)
    cells = [cells.get(i, 0) for i in range(tune.CELLS)]
    e = engine(image.img, 1000, kept=image.kept)
    e.drive(5000 / 40)
    e.analog[PLATE] = OPEN
    for r in (2000, 3500, 5000):
        e.load = 120
        e.crank(centred(r))
        e.run(0.3)
    slot = t.FIRING.index(tune.TOP_CYL)
    for rpm, over in TOP_RUNS:
        for load in TOP_LOADS[image.release < tune.TOP_ANY:]:
            e.load = load
            e.crank(centred(rpm))
            e.drive(rpm / 40)
            e.run(0.5)
            read, end = {}, e.time + 0.06
            while e.time < end:
                if e.run(max(end - e.time, 1e-4), stop=(rd,)) == rd and e.bank == 3:
                    read.setdefault(e.m[e.cpu.reg(0xE0)] & 3, set()).add(e.m[e.cpu.reg(0xF0)])
            x, y_ = e.m[0xA4], e.m[0xA6]
            got = bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4])
            want = tune.cyl_bytes(cells, x, y_, release=image.release)
            plain = tune.cyl_bytes(cells, x, y_, release=tune.TOP_FIRST - 1)
            more = want[slot] - plain[slot]
            cell = cells[tune.CYL_CELL[tune.TOP_CYL]]
            later = tune.TOP_STEPS if over and (plain[slot] or cell < 0 and image.release >= tune.TOP_ANY) else 0
            if got != want or more != later or [v for k, v in enumerate(want) if k != slot] \
                    != [v for k, v in enumerate(plain) if k != slot]:
                bad.append(f"{rpm} rpm, load {y_}: the four bytes {got.hex()}, the rule's {want.hex()}, "
                           f"{plain.hex()} without the top's step")
            elif not read_as(read, want):
                bad.append(f"{rpm} rpm, load {y_}: the ignition read, by slot, {read} for {want.hex()}")
            else:
                said.append(f"{rpm:,} at {y_} {-want[slot]:+d}")
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    return not bad, "; ".join(bad[:3]) if bad else (
        f"cylinder {tune.TOP_CYL}'s own spark at full throttle, steps of 0.75 degCA, the image on its set {num}: "
        f"{'; '.join(said)} -- its cell of {cells[names.index(f'cyl {tune.TOP_CYL}')]:+d} by the load, and "
        f"{tune.TOP_STEPS} later still over {tune.TOP_FROM * tune.RPM:,} rpm; the others' four bytes as before, the "
        f"ignition reading them"), {}


TOP_LOADS = (105, 110, 114, 118)    # the air given (the first from format 21, where the cell alone rounds to
#                                     nought: release 21's own; docs/proposals.md's C89); `A6` comes out some eight over: at full throttle over 5,900
#                                     rpm on capture 166 it was 120 to 127


def paced(image):
    """Whether the image has the dashpot's pace in the tuning
    (`m59try.build_pace`; release 21 on)."""
    return bool(image.sends and tunes(image) and image.release >= tune.PACE_FIRST)


DASH, GOAL, LEARNT = 0xCF58, 128, 0xC4C4     # the dashpot's cell; what it falls to, half a count; the throttle body's adaptation, its bit 6 done and no other:
#                                     the desk's EEPROM is empty, and without it the dashpot stands at nought
PACE_RUNS = ((2500, 0, 4), (2500, 1, 4), (2500, 2, 4), (1600, 0, 4), (1600, 2, 4), (4400, 0, 4), (4400, 2, 4),
             (2050, 0, 3), (2050, 1, 3), (2050, 2, 3), (2050, 2, 4), (2050, 2, 5), (2500, 2, 2),    # rpm, pace, gear; None:
             (2500, None, 4), (2050, None, 3))                                  # nothing asked, as the image begins (format 22)
RATIOS = {2: 76.2, 3: 49.55, 4: 37.7, 5: 30.66}        # rpm a km/h (`tools/revmatch.py`)
LET_GO = (11, 37)                   # the load behind a release as the car has it: what is left of it, and what goes with the dashpot's
#                                     cell (91 releases of `160`-`168`, 0x6B6's load, to 1.4 at the median)
CUT_BY = 2.0                        # s behind the pedal the overrun's cut may come at the latest (the owner, 1/1/2027)


def let_go(img, rpm, pace, seconds=2.3, gear=4):
    """The pedal let go in gear: ([the dashpot's cell at each of its
    passes], the seconds to the fuel's cut or None, the engine). **The
    load falls with the dashpot's air** (`LET_GO`), as in the car: the
    cut's wait runs from the load under the cut's limit. To 1/1/2027
    evening it fell at once, and a pace of 2 read 1.57 s where the car's
    own load gives up to 2.1. `pace` None: nothing asked for at all, the
    image's own set in force as behind a write."""
    e = on_maps(img, own=pace is None)
    for s in range(1, (pace or 0) + 1):
        ask(e, tune.request(tune.OP_CELL, number(e), tune.PACE_CELL, s))
        e.run(0.25)
    e.hold(LEARNT, 0x40)
    e.load, e.analog[PLATE] = sum(LET_GO), HALF
    e.drive(rpm / RATIOS[gear])
    e.crank(centred(rpm))
    e.run(1.5)
    cells, since, cut = [word(e, DASH)], e.time, None
    e.analog[PLATE] = SHUT
    while e.time < since + seconds:
        e.run(0.005)
        v = word(e, DASH)
        e.load = LET_GO[0] + LET_GO[1] * min(v / max(cells[0], 1), 1)
        if v != cells[-1]:
            cells.append(v)
        if cut is None and e.m[t.CUT[0]] >> t.CUT[1] & 1:
            cut = e.time - since
    return cells, cut, e


def dashpot(image, before, arg):
    """**The dashpot's pace** (format 21; release 21 on; was
    docs/proposals.md's C91): the pedal let go in gear at 1,600 to
    4,400 rpm (`PACE_RUNS`), the pace asked for over CAN. Every pass of the routine the
    cell falls by the rule's share (`m59try.pace_share`) of what is left
    to its target, to the count; at the pace of 0 it is the original's, at 4,400
    with the pace at 2 as well; the fuel's cut comes, and by `CUT_BY`. **And
    with nothing asked at all it is the pace the image's own set says**
    (format 22, release 22: 1; to format 21 an image that began on one was
    refused)."""
    if not paced(image):
        return nothing_for("the image has no pace of the dashpot's")
    bad, said, begins = [], [], own_cells(image).get(tune.PACE_CELL, 0)
    if not 0 <= begins <= tune.PACE_MOST:
        bad.append(f"the image begins on a pace of {begins}")
    for rpm, asked_for, gear in PACE_RUNS:
        cells, cut, e = let_go(image.img, rpm, asked_for, gear=gear)
        pace = begins if asked_for is None else asked_for
        share = y.pace_share(pace, e.m[0xA4])
        high = [(a, b) for a, b in zip(cells, cells[1:]) if b >= 0x0800 and b < a - 1]  # (one: the stand before it)
        off = [(a, b) for a, b in high if a - b != (a - GOAL) * share >> 8]
        if len(high) < 8 or off:
            bad.append(f"{rpm:,} rpm, pace {pace}: {len(high)} falls of the cell, not by {share} of 256: {off[:3]}")
        if rpm >= 1900 and (cut is None or cut > CUT_BY):
            bad.append(f"{rpm:,} rpm in {gear}, pace {pace}: the fuel's cut at {cut} s")
        if e.resets:
            bad.append(f"resets {e.resets[:2]}")
        said.append(f"{rpm:,} in {gear} at {pace}: {share} of 256 a pass"
                    + (", nothing asked" if asked_for is None else "") + (f", the cut at {cut:.2f} s" if cut else ""))
        if asked_for == 0 and gear == 4:                             # and the original's own, by the same rule
            own, _, e = let_go(image.orig, rpm, 0, 0.6)
            falls = [(a, b) for a, b in zip(own, own[1:]) if b >= 0x0800 and b < a - 1]
            if len(falls) < 8 or any(a - b != (a - GOAL) * share >> 8 for a, b in falls):
                bad.append(f"{rpm:,} rpm: the original's fall is not {share} of 256")
    return not bad, "; ".join(bad[:3]) if bad else (
        f"the pedal let go in gear, the idle positioner's way let go a pass of 20 ms by: {'; '.join(said)} -- at "
        f"the pace of 0 as the original's own, and with nothing asked at the image's own, {begins}"), {}


ROOM = ((2200, 3), (2700, 4), (3030, 5), (3400, 5))    # rpm and the point of `m59img.RETARD_AT` it stands under
SINCE = 0xCD56                      # the tenths of a second since the start, a word (`0x13813`)
FIRST_S = 400                       # the tenths a start is old in a check's "early": under the hundred seconds before which the
#                                     full-load flag waits for a pedal held down (`SINCE`)


def sounded(e, seconds):
    """`seconds` of the knock control's decisions: [(slot, the level, the
    ECU's limit, the level outright, `A4`, the plate, the full-load flag,
    the outright's limit, whether it decided a knock, the four retards
    behind the one before)], each entered at the decision's hook and left
    behind it. One the time cuts in two is left out."""
    entry, out, came = m96dis.logical(y.KNOCK_HOOK), [], None
    r_ = lambda a: e.m[e.cpu.reg(a)]  # noqa: E731
    end = e.time + seconds
    while end - e.time > 1e-5:
        at = e.run(end - e.time, stop=(entry, KNOCK_BACK))
        if e.bank != 3:
            continue
        if at == entry:
            came = (r_(0xE0) >> 1, r_(0xF5), r_(0xF1), r_(0xFA), e.m[0xA4], e.m[y.HUM_PLATE[0]], e.m[0x88] & 1,
                    e.m[0xD296])
        elif at == KNOCK_BACK and came:
            out.append(came + (bool(r_(0xFC) >> 7), tuple(e.m[c] for c in RETARD)))
            came = None
    return out


KNOCKS_SEEN = 8                     # knocks of the stroke sounded that a run of `room` wants, 1.5 s of it
AGES = {"just started": FIRST_S, "established": 1100}


def alone(img, rpm, place, age, hooked=True):
    """One stroke alone over its limit at full throttle for 1.5 s: {the
    knocks decided by slot, the most each slot was held back, `A4`, the
    plate and the flag at the decisions, the resets}. Not `hooked`, an
    image without our hook in the decision's place: the retards alone,
    looked at every 5 ms."""
    e = engine(img, 1000)
    e.hold(SINCE, age & 0xFF), e.hold(SINCE + 1, age >> 8)
    e.drive(rpm / 40)
    e.analog[PLATE] = OPEN
    for r in (1700, 2000, rpm):
        e.load = full(r)
        e.crank(centred(r))
        e.run(0.3)
    e.analog[KNOCK] = lambda e: 600 if e.m[y.PLACE] == place else QUIET
    if not hooked:
        most = [0] * 4
        for _ in range(300):
            e.run(0.005)
            most = [max(a, e.m[c]) for a, c in zip(most, RETARD)]
        return {"most": most, "resets": e.resets[:2]}
    rows = sounded(e, 1.5)
    span = lambda k: [min((r[k] for r in rows), default=None), max((r[k] for r in rows), default=None)]  # noqa: E731
    return {"most": [max((r[9][k] for r in rows), default=0) for k in range(4)],
            "knocks": [sum(r[8] and r[0] == k for r in rows) for k in range(4)],
            "A4": span(4), "plate": span(5), "flag": sorted({r[6] for r in rows}), "resets": e.resets[:2]}


def room(image, before, arg):
    """**How far one cylinder alone is held back** (format 21; was
    docs/proposals.md's C87): at full throttle the sensor's level raised
    for one cylinder's stroke alone, a second and a half, each of the four
    in turn, an engine just started and one a hundred seconds old, `arg`
    (rpm, the point of `m59img.RETARD_AT` it stands under). **Which slot a
    stroke is, the original says** (the audit's A037.1b, round 1): the one
    its own program holds back for it. That slot has to decide
    `KNOCKS_SEEN` knocks at the least and no other one; its retard never
    stands a third over the image's own byte and comes to within a step
    and a half of it; the other three stand at nought at every decision.
    The image before the same way beside it, in the evidence alone, with
    the `A4`, the plate and the flag of every run (A037.1a)."""
    rpm, i = arg
    hooked_ = lambda img: bytes(img[y.KNOCK_HOOK:y.KNOCK_HOOK + 3]) != y.KNOCK_OLD[:3]  # noqa: E731
    byte, bad, got, slots = image.img[m59img.RETARD_AT + i], [], [], []
    for place in range(4):
        own = alone(image.orig, rpm, place, AGES["established"], False)
        held = [k for k in range(4) if own["most"][k]]
        if len(held) != 1 or own["resets"]:
            raise OffThePoint(f"{rpm:,} rpm, stroke {place}: the original held slots {held} back, resets {own['resets']}")
        slots += held
    if sorted(slots) != [0, 1, 2, 3]:
        raise OffThePoint(f"{rpm:,} rpm: the original's slots for the four strokes {slots}")
    for name, img, judged in [("the image", image.img, True)] + (
            [("the image before", before[0], False)] if before and hooked_(before[0]) else []):
        for age, tenths in AGES.items():
            each_ = [None] * 4
            for place, slot in enumerate(slots):
                r = alone(img, rpm, place, tenths)
                each_[slot] = r
                if not judged:
                    continue
                where, most = f"{rpm:,} rpm, {age}, stroke {place}", r["most"]
                if [k for k in range(4) if r["knocks"][k]] != [slot] or r["knocks"][slot] < KNOCKS_SEEN or r["resets"]:
                    bad.append(f"{where}: knocks by slot {r['knocks']}, slot {slot}'s wanted, resets {r['resets']}")
                elif any(most[k] for k in range(4) if k != slot) or not 4 * byte / 3 - 1.5 <= most[slot] <= 4 * byte / 3:
                    bad.append(f"{where}: slot {slot} alone, the four held {most} steps, the table's {byte}")
            by = lambda f: [f(t.FIRING.index(c)) for c in (1, 2, 3, 4)]  # noqa: E731
            got.append({"of": name, "start": age, "most": by(lambda k: each_[k]["most"][k]),
                        "knocks": by(lambda k: each_[k]["knocks"][k]), "others": max(
                            each_[k]["most"][j] for k in range(4) for j in range(4) if j != k),
                        "stroke": by(slots.index), **{f: by(lambda k: each_[k][f]) for f in ("A4", "plate", "flag")}})
    said = lambda g: " / ".join(f"{0.75 * n:g}" for n in g["most"])  # noqa: E731
    return not bad, "; ".join(bad[:3]) if bad else (
        f"one cylinder alone knocking at full throttle at {rpm:,} rpm, 1 / 2 / 3 / 4 in turn, is held back at the most "
        + ", ".join(f"{said(g)} deg ({g['of']}, {g['start']})" for g in got)
        + ", the others not at all at any decision"), {"evidence": got}


def hums(image):
    """Whether cylinder 2's knock between 2,000 and 3,000 rpm has to pass
    a quarter more (`m59try.hum_limit`; version 11, release 21)."""
    return counts(image) and bytes((0x99, 2 * y.HUM_SLOT, 0xE0)) in bytes(image.img[y.KNOCK:y.KNOCK + 0x20])


HUMS = (("half throttle", 2500, 60, HALF, 1100, True), ("half throttle", 3030, 60, HALF, 1100, True),
        ("full throttle", 2500, full(2500), OPEN, 1100, False), ("full throttle", 3030, full(3030), OPEN, 1100, False),
        ("full throttle, just started", 2500, full(2500), OPEN, FIRST_S, False),
        ("full throttle, just started", 3030, full(3030), OPEN, FIRST_S, False),
        ("half throttle", 3400, 60, HALF, 1100, False))     # rpm, load, plate, the start's age, cylinder 2's held
HUM_SEEN = 3                        # of every slot, in every row: so many levels over its limit by no more than a quarter


def hum(image, before, arg):
    """**Cylinder 2's sound at 2,000 to 3,000 rpm** (format 21; the owner,
    1/1/2027): the sensor's level led up and down over every cylinder's
    limit, every decision on the whole ECU held to the rule
    (`m59try.hum_limit`) by what stood in the registers as it was entered
    and as it was left. At 2,500 and 3,030 rpm and half throttle cylinder
    2's within a quarter of its limit is none; **at full throttle every
    one is, an engine just started too, the full-load flag still down**
    (the audit's A037.1a), and at 3,400 rpm. Of each of the four slots, in
    every row, `HUM_SEEN` such levels are wanted and some under the limit
    and over the quarter, the other three's every one decided, and their
    counts are kept (A037.1b)."""
    if not hums(image):
        return nothing_for("the image holds cylinder 2's knock to the ECU's own limit")
    bad, said, kept = [], [], []
    for words, rpm, load, plate, age, acts in HUMS:
        e = engine(image.img, 1000)
        e.hold(SINCE, age & 0xFF), e.hold(SINCE + 1, age >> 8)
        e.drive(rpm / 40)
        e.analog[PLATE] = plate
        for x in (1700, 2000, rpm):
            e.load = load
            e.crank(x if x == 3030 else centred(x))
            e.run(0.3)
        begun = e.time
        e.analog[KNOCK] = lambda e, begun=begun: QUIET + int(450 * abs((3.1 * (e.time - begun)) % 2 - 1))
        rows, where = sounded(e, 6.5), f"{words} at {rpm:,} rpm"
        under, within, decided, over = [0] * 4, [0] * 4, [0] * 4, [0] * 4
        for slot, level, limit, whole, a4, b9, flag, cap, was, _ in rows:
            if was != (level > (y.hum_limit(slot, a4, b9, limit) if level > limit else limit) or whole > cap):
                bad.append(f"{where}: slot {slot}, level {level} over {limit}: decided {was}")
            if whole <= cap:
                under[slot] += level <= limit
                over[slot] += level > limit + (limit >> 2)
                if limit < level <= limit + (limit >> 2):
                    within[slot] += 1
                    decided[slot] += was
        want = [0 if acts and k == y.HUM_SLOT else within[k] for k in range(4)]
        if decided != want or min(within) < HUM_SEEN or not min(under) or not min(over):
            bad.append(f"{where}: by slot {decided} of {within} within the quarter decided, {under} under, {over} over")
        flags, plates, fours = ({r[6] for r in rows}, sorted({r[5] for r in rows}), sorted({r[4] for r in rows}))
        if e.resets or flags != {int(plate == OPEN and age >= 1000)}:
            bad.append(f"{where}: resets {e.resets[:2]}, the full-load flag {sorted(flags)}")
        by = lambda v: [v[t.FIRING.index(c)] for c in (1, 2, 3, 4)]  # noqa: E731
        kept.append({"at": where, "A4": [fours[0], fours[-1]], "plate": [plates[0], plates[-1]], "flag": sorted(flags),
                     "under": by(under), "within": by(within), "decided": by(decided), "over": by(over)})
        said.append(f"{decided[y.HUM_SLOT]} of {within[y.HUM_SLOT]} at {where}")
    return not bad, "; ".join(bad[:3]) if bad else (
        f"of cylinder 2's levels up to a quarter over the ECU's own limit decided a knock: {'; '.join(said)}; the other "
        f"three's every one in every row"), {"evidence": kept}


def pulsed(image, before, arg):
    """**A retard at the guard about a fall of the load** (format 14; the
    audit's A028.2): a cylinder's retard at 6 degCA for `PULSE_S`, begun at
    `PULSE_AT` from the fall, each slot. To version 7 a pass that wanted no
    step earlier any more wrote four noughts on such a retard and left the
    guard standing, with a step earlier still in the bytes as it began.

    - **Where a step earlier stood in the four bytes as the retard rose**,
      the guard has fallen and is sealed, and none comes back at full
      throttle with the retards at nought again.
    - **Where none stood** -- the bytes made anew for the lower load before
      it -- the guard stands, and the four bytes are again what the cells
      give at the load the ECU then has (at some moments of such a fall the
      air mass meter's own diagnosis puts the throttle model's load in the
      meter's place for 2.3 s, the original's too: `m59shift.py`).
    - **No step earlier is read by the ignition** more than a pass behind
      the rise in either.
    - **With no step in the set** (set 0) nothing falls and the four bytes
      stay nought."""
    if not image.sends or not tunes(image) or not cyls(image) or image.release < tune.EDGE_FIRST:
        return nothing_for("the image has no spark of each cylinder's own sealed on what stands")
    names = tune.cell_names(image.release)
    rd = m96dis.logical(CYL_READ) + 5

    def wide(e):
        e.load, e.analog[PLATE] = full(FULL_AT), OPEN
        e.drive(FULL_AT / 40)
        e.crank(centred(FULL_AT))

    def reads(e, seconds):
        seen, end = [], e.time + seconds
        while e.time < end - 1e-6:
            if e.run(end - e.time, stop=(rd,)) == rd and e.bank == 3 and e.time < end:
                seen.append((e.time, e.m[e.cpu.reg(0xE0)], e.m[e.cpu.reg(0xF0)]))
        return seen

    e, cells = _edge_engine(image, names)
    wide(e)
    e.run(0.7)
    was = e.save()
    bad, runs, stood_n, clear_n, back_n = [], 0, 0, 0, 0
    for source in range(4):
        for d in PULSE_AT:
            e.back(was)
            wide(e)                                 # the board's own, which `back()` does not hold
            for a in RETARDS:
                e.hold(a, 0)
            e.run(0.08 + 0.0031 * source)
            if not any(b & 0x80 for b in e.m[tune.CYL_TERM:tune.CYL_TERM + 4]):
                raise OffThePoint(f"slot {source}, {d * 1000:+.0f} ms: no step earlier in the four bytes at full throttle")
            fall = e.time
            if d < 0:
                e.run(0.012 + d)                    # the retard first
            else:
                e.run(0.012)
                e.load, e.analog[PLATE] = 17, HALF
                e.run(d)
            stood = any(b & 0x80 for b in e.m[tune.CYL_TERM:tune.CYL_TERM + 4])
            rise = e.time
            e.hold(RETARDS[source], tune.GUARD)
            if d < 0:
                seen = reads(e, -d)
                e.load, e.analog[PLATE] = 17, HALF
                seen += reads(e, PULSE_S + d)
            else:
                seen = reads(e, PULSE_S)
            e.hold(RETARDS[source], 0)
            seen += reads(e, 0.05)
            r = record(e, image)
            wide(e)
            after = reads(e, 0.6)
            runs += 1
            stood_n += stood
            clear_n += not stood
            last = max((x for x, _, v in seen if v & 0x80), default=rise)
            back = sum(1 for _, _, v in after[-40:] if v & 0x80)
            now = bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4])
            due = bytes(tune.cyl_bytes(cells, e.m[0xA4], e.m[0xA6], release=image.release))
            back_n += not stood and bool(back)
            where = f"the retard on slot {source} {d * 1000:+.0f} ms from the fall"
            if last - rise > PASS_S:
                bad.append(f"{where}: a step earlier read {(last - rise) * 1000:.1f} ms behind the rise")
            elif stood and not (r["fell"] and r["whole"]):
                bad.append(f"{where}: a step earlier stood in the bytes as it rose and the guard did not fall, {r}")
            elif stood and back:
                bad.append(f"{where}: the guard fell and a step earlier is read again at full throttle")
            elif not stood and (r["fell"] or now != due):
                bad.append(f"{where}: no step earlier stood as it rose; the guard {'fell' if r['fell'] else 'stands'}"
                           f", the four bytes {now.hex()} at full throttle after, the cells give {due.hex()} at a "
                           f"load of {e.m[0xA6]}")
            if e.resets:
                bad.append(f"resets {e.resets[:2]}")
    if not stood_n or not clear_n or not back_n:
        bad.append(f"the moments did not stand on both sides: a step earlier stood at {stood_n}, none at {clear_n}, "
                   f"and was back behind {back_n} of those")
    # no step in the set: nothing to fall for
    e = on_maps(image.img)
    wide(e)
    e.run(0.7)
    e.watch()
    e.run(0.1)
    e.load, e.analog[PLATE] = 17, HALF
    e.hold(RETARDS[1], tune.GUARD)
    e.run(PULSE_S)
    e.hold(RETARDS[1], 0)
    wide(e)
    e.run(0.4)
    wrote = [v for a, v, _ in e.writes if tune.CYL_TERM <= a < tune.CYL_TERM + 4]
    e.watch(False)
    r = record(e, image)
    if any(wrote) or r["fell"] or not r["whole"]:
        bad.append(f"with the tuning at nought: {sum(1 for v in wrote if v)} bytes off nought written, the record {r}")
    return not bad, "; ".join(bad[:4]) or (
        f"a cylinder's retard at 6 deg for {PULSE_S * 1000:.0f} ms about a fall from full throttle at {FULL_AT:,} rpm, "
        f"each slot, begun {PULSE_AT[0] * 1000:+.0f} to {PULSE_AT[-1] * 1000:+.0f} ms from the fall, {runs} runs: "
        f"with a step earlier still standing in the four bytes as it rose ({stood_n}) the guard fallen and sealed "
        f"and none back at full throttle; with none standing ({clear_n}) the guard stands and the four bytes are "
        f"again what the cells give at the ECU's load, a step earlier back behind {back_n}; "
        f"none read more than {PASS_S * 1000:.0f} ms behind the rise; with the tuning at nought nothing written "
        f"but noughts and no guard")


SETTLE_S = 1.0                    # behind `common_guard`'s 0.8 s of the turn itself, before a coil is read


def common_guard(image, names):
    """**The common step and the guard** (format 13; release 17, the code's
    version 7): the four's step at full throttle a step earlier, and what
    the spark's own sum adds of it -- every write to `m59tune.APPLIED` --
    and the coils, beside the same engine with no step asked.

    - **A retard at 6 degCA from before the load**, on each slot in turn,
      the plate opened at three moments of the pass: not once a step
      earlier added, the four coils where they stand with no step, the
      guard fallen in the record. To version 6 the sum added the step and
      `step` read the retards behind it: one computation of the spark
      stood a step earlier on a retard at the guard.
    - **The same at a count under the guard**: the step whole at all four
      coils, the guard standing.
    - **The retard rising with the step acting**: not one sum adds the
      step again more than a pass behind the rise.

    -> (what is wrong, the words for what is right)."""
    cell = names.index(f"full {FULL_AT}")
    wrong, runs, most = [], 0, 0.0

    def wide(e):
        e.load, e.analog[PLATE] = full(FULL_AT), OPEN
        e.drive(FULL_AT / 40)
        e.crank(centred(FULL_AT))

    def opened(e, was, source, held, k):
        """The plate opened on a retard of `held` on `source`: the steps the
        sum added through the turn, the four coils behind it, the record."""
        e.back(was)
        for a in RETARDS:
            e.hold(a, 0)
        outputs(e, 2500, 50, HALF)
        e.run(0.0037 * k)
        for j, a in enumerate(RETARDS):
            e.hold(a, held if j == source else 0)
        wide(e)
        e.watch()
        e.run(0.8)
        added = [v for a, v, _ in e.writes if a == tune.APPLIED]
        e.watch(False)
        e.run(SETTLE_S)                  # the ECU's own spark behind a load's rise, some 2 deg
        e.coils.clear()                  # earlier at first and back within a second and a half
        e.run(1.0)
        return added, by_turn(e.coils), record(e, image)

    plain = on_maps(image.img)
    was0 = plain.save()
    e = on_maps(image.img)
    ask(e, tune.request(tune.OP_CELL, number(e), cell, 1))
    e.run(0.25)
    r = record(e, image)
    if {names[i]: v for i, v in enumerate(r["cells"]) if v} != {f"full {FULL_AT}": 1}:
        return [f"the common step: the record {r}"], ""
    was = e.save()
    for source in range(4):
        k = source % 3
        for held in (tune.GUARD, tune.GUARD - 1):
            _, base, _ = opened(plain, was0, source, held, k)
            added, coils, r = opened(e, was, source, held, k)
            runs += 2
            where = f"the common step, a retard of {held} on slot {source} from before the load, moment {k}"
            if len(base) != 4 or len(coils) != 4:
                wrong.append(f"{where}: not four cylinders' spark")
                continue
            d = [b - a for a, b in zip(base, coils)]
            early = sum(1 for v in added if 0 < v < tune.WITHHELD)
            if held == tune.GUARD:
                if early or max(map(abs, d)) > SPARK_LIMIT:
                    wrong.append(f"{where}: a step earlier added {early} times of {len(added)} sums, the coils "
                                 f"{[round(-x, 2) for x in d]} deg earlier than with no step")
                elif not r["fell"] or not r["whole"]:
                    wrong.append(f"{where}: the record {r}")
                most = max(most, *map(abs, d))
            elif r["fell"] or not all(STEP_DEG - 0.3 <= -x <= STEP_DEG + 0.3 for x in d):
                wrong.append(f"{where}: the step not whole under the guard, the coils "
                             f"{[round(-x, 2) for x in d]} deg earlier, the record {r}")
        # the retard rising with the step acting
        e.back(was)
        for a in RETARDS:
            e.hold(a, 0)
        wide(e)
        e.run(1.0 + 0.0037 * k)
        acting = e.m[tune.APPLIED] == 1
        e.watch()
        rise = e.time
        e.hold(RETARDS[source], tune.GUARD)
        late, end = [], e.time + 0.5
        while e.time < end - 1e-6:
            n = len(e.writes)
            e.run(min(0.001, end - e.time))
            late += [e.time - rise for a, v, _ in e.writes[n:] if a == tune.APPLIED and 0 < v < tune.WITHHELD]
        e.watch(False)
        r = record(e, image)
        runs += 1
        if not acting:
            wrong.append(f"the common step not added at full throttle (slot {source}): nothing to take away")
        elif any(x > PASS_S for x in late) or not r["fell"]:
            wrong.append(f"the common step, the retard rising on slot {source}, moment {k}: a step earlier added to "
                         f"{1000 * max(late, default=0):.1f} ms behind the rise, the record {r}")
    return wrong, (
        f"; **the common step, a step earlier at {FULL_AT:,} rpm** ({runs} runs): with a retard at 6 deg from "
        f"before the load, on each slot, not once added by the spark's sum, the four coils within {most:.2f} deg "
        f"of where they stand with no step, the guard fallen in the record; a count under the guard the step whole "
        f"at all four; with the retard rising under it none added more than {PASS_S * 1000:.0f} ms behind")


LOOP_STATE, FULL_FLAG = 0xC804, y.FULL_LOAD


def fullload(image, before, arg):
    """The lambda controller at full load (release 16 on, C71 B): with the
    loop closed and the controller off nought, the plate opened wide at
    `FULL_AT` rpm -- from the pass behind the one in which the full-load
    flag comes up the controller's word is nought, and at every look
    while the flag stands. At three moments of the slow loop. The image
    before beside it, in words. **Under 4,200 rpm the flag waits ten
    seconds of an open plate** (`0x184E7`-`0x18557`: the timer `CD58`,
    passed over from `A4` 105 and in warm intake air), the ECU's own
    verdict leaves the loop closed there, and so does the hold."""
    def run(img):
        e = engine(img, 1000)

        def at(plate, load, rpm):
            e.analog[PLATE], e.load = plate, load
            e.crank(rpm)
        e.drive(2500 / 40)
        at(HALF, 50, 2500)
        for _ in range(600):                        # the loop closes on the desk's probe and runs
            e.run(0.05)
            if e.m[LOOP_STATE] & 4 and abs(word(e, LAMBDA) - 0x8000) >= 0x0A00:
                break
        else:
            return None
        was, out = e.save(), []
        for wait in (0.0, 0.31, 0.62):
            e.back(was)
            e.run(wait)
            first = word(e, LAMBDA) * 100 / 32768 - 100
            at(OPEN, full(FULL_AT), FULL_AT)
            up = off = late = 0
            for k in range(600):
                e.run(0.0025)
                if e.m[FULL_FLAG[0]] >> FULL_FLAG[1] & 1:
                    up += 1
                    if word(e, LAMBDA) != 0x8000:
                        off += 1
                        late = up
            out.append((first, up * 0.0025, off * 0.0025, late * 0.0025))
        return out, len(own_reset(e))
    if not holds(image):
        return nothing_for("the image leaves the controller at full load to the slow loop's verdict")
    got = run(image.img)
    if got is None:
        return False, "the loop did not close at 2,500 rpm and half throttle in 30 s: nothing shown"
    now, resets = got
    ok = not resets and all(up > 1.0 and late <= 0.0125 for _, up, _, late in now)
    words = (f"the plate opened at {FULL_AT:,} rpm from a controller at "
             + ", ".join(f"{f:+.1f}" for f, *_ in now) + " %: off nought with the full-load flag up for "
             + ", ".join(f"{1000 * off:.1f}" for _, _, off, _ in now) + " ms, never later than "
             + f"{1000 * max(late for *_, late in now):.1f} ms behind the flag, which stood "
             + f"{min(up for _, up, _, _ in now):.2f} s and more")
    if before is not None:
        was = run(before[0])
        words += ("; the image before: the loop did not close" if was is None else
                  "; the image before off nought for " + ", ".join(f"{off:.2f}" for _, _, off, _ in was[0]) + " s")
    return ok, words


class Crank:
    """The crank as the car's turns at an idle: every half turn's own speed,
    and its last tooth's before the mark with the wheel's own error in it
    (`m59try.WHEEL`, a share of the speed). `spread`: the half turns' and the
    teeth's scatter, rpm."""

    def __init__(self, e, spread=(12, 6), seed=1):
        self.e, self.spread, self.rnd = e, spread, random.Random(seed)
        self.v = self.w = None
        e.shape = self

    def __call__(self, h):
        q = h % 120
        if q in (4, 64) or self.v is None:          # behind a mark: the next half turn's
            own = y.WHEEL[0 if q != 4 else 1] / 4 / 797
            self.v = self.e.rpm + self.rnd.gauss(0, self.spread[0])
            self.w = self.v * (1 + own) + self.rnd.gauss(0, self.spread[1])
        last = q in (2, 3, 62, 63)
        return (5e5 / self.w if last else (3e7 / self.v - 1e6 / self.w) / 58) / (5e5 / self.e.rpm)


SET_AT = 0xF415                     # bank 3: the time from the mark in F4, the spark about to be set


def at_marks(e, seconds):
    """`seconds` run: for every mark whose spark is fired by time what the
    interrupt made the time of, `m59try.fired()`'s arguments, the time, and
    when on the ECU's clock its spark is due. A mark once: another interrupt
    before that place's own instruction has it met twice."""
    out, end, edge = [], e.time + seconds, None
    while e.time < end:
        e.run(end - e.time, stop=(SET_AT,))
        if e.cpu.pc == SET_AT and e.bank == 3 and e.m[0xD346] & 1 and edge != word(e, y.EDGE):
            edge = word(e, y.EDGE)
            newest, set_ = word(e, e.cpu.reg(0xF8)), word(e, e.cpu.reg(0xF4))
            out.append({"cee0": word(e, y.CEE0), "period": word(e, y.EDGE) - word(e, y.EDGE_BEFORE) & 0xFFFF,
                        "before": word(e, y.CA8E), "place": e.m[y.PLACE], "newest": newest, "set": set_,
                        "charge": word(e, y.CEDE),
                        "due": e.time + (set_ - (e.timer(0) - word(e, y.EDGE) & 0xFFFF)) / 1e6})
        if e.time < end:
            e.cpu.step()
    return out


def not_the_law(marks, s):
    """The marks whose time is not the setting's own."""
    keys = ("cee0", "period", "before", "place", "newest", "charge")
    return [m for m in marks if m["set"] != y.fired(s, *(m[k] for k in keys))]


def unfired(marks, sparks, now):
    """What is wrong with the sparks, their times, to `at_marks`: each mark
    has one, on its time to 0.06 ms, and there is none between them that is
    no mark's. A time beside the eighth tooth behind the mark is held more
    loosely. Every image fires at that tooth at the earliest: up to half a
    millisecond late where the teeth run slower than the one the time was
    made from; and it fires there at once where less than 0.16 ms is left
    (`0x02878`-`0x028A7`). One still to come at `now` is not asked for."""
    due = [m for m in marks if m["due"] < now - 1e-3]
    if not due:
        return "no spark was due"

    def on_time(m, at):
        soon, late = (2e-4, 6e-4) if m["set"] < 8.6 * m["newest"] else (6e-5, 6e-5)
        return -soon < at - m["due"] < late
    without = sum(1 for m in due if sum(1 for at in sparks if on_time(m, at)) != 1)
    there = sum(1 for at in sparks if due[0]["due"] - 1e-3 < at < due[-1]["due"] + 1e-3)
    if without or there != len(due):
        return f"{without} of {len(due)} marks without their one spark, {there} sparks between the first and the last"
    return None


ANOTHER = 2                         # a setting to be kept in a check that no image runs by itself: `tooth32`
WEAK = 7.0                          # V: the coil's charge asks for more time at an idle than the last tooth leaves


def supply(volts):
    """The ECU's supply as its converter reads it, for an engine's `analog`."""
    return {m59ecu.SUPPLY[0]: round((m59ecu.SUPPLY[1] - 2) * volts / 13.6) + 2}


def in_force(e):
    """The idle's setting in force, off its cell."""
    return e.can.r[y.NOW & 0xFF]


def shown(e, wait=0.04 * m59bus.LAST_PAGE + 0.03):
    """The idle's setting as 0x6B6 has it (`m59try.read()`)."""
    since, got = e.time, {}
    e.run(wait)
    for d in frames(e, since, m59bus.REST):
        got.update({k: v for k, v in m59bus.decode(m59bus.REST, d).items() if k.startswith("trial")})
    return y.read(got["trial_now"], got["trial_block"], got["trial_left"], got["trial_kept"])


def at_idle(image, kept=None):
    """The warm idle with the stabiliser on: it comes with the speed under
    its target once."""
    e = engine(image.img, 800, kept=kept or image.kept)
    e.crank(760)
    e.run(0.4)
    e.crank(797)
    e.run(0.4)
    return e


def law(image, before, arg):
    """Every time set at the marks held to the settings' own formula, on a
    crank with the car's wheel, and a spark to each of them, also where the
    coil's charge begins beside the tooth (`HOLE`) and where the supply is so
    low (`WEAK`) that it asks for more time than the tooth would leave; from
    1,024 rpm up release 11's law. At the end once slower than the car, the
    interrupt so late that the ring's newest tooth is no longer the mark's."""
    if not tries(image):
        return nothing_for("the idle has one setting")
    e, n, bad, words = at_idle(image), 0, [], []
    Crank(e)

    def held(s, what, seconds=1.6, least=30):
        nonlocal n
        n += 1
        ask(e, tune.request(y.OP_STAND, n, s))
        e.run(0.1)
        c0 = max(len(e.coils) - 1, 0)
        got = at_marks(e, seconds)
        wrong, lost = not_the_law(got, s), unfired(got, [at for at, _ in sparks_of(e, c0)], e.time)
        if wrong or len(got) < least or e.m[y.FLAGS] >> 5 != s & 7:
            bad.append(f"{what}, {y.words(s)}: {len(wrong)} of {len(got)} times not its own {wrong[:1]}")
        if lost:
            bad.append(f"{what}, {y.words(s)}: {lost}")
        return got
    count = sum(len(held(s, "at the idle")) for s in (0, 1, 2, 3, 5))
    e.load = HOLE
    e.run(1.0)
    count += sum(len(held(s, f"at a load of {HOLE}")) for s in (0, 1))
    e.load = IDLE
    e.analog.update(supply(WEAK))
    e.run(1.0)
    weak = [m for s in (0, 1) for m in held(s, f"at {WEAK:.0f} V")]
    own = sum(m["set"] < m["charge"] for m in weak)
    if not own:
        bad.append(f"the coil's charge has its time at every mark at {WEAK:.0f} V: it shows nothing")
    count += len(weak)
    e.analog.update(supply(13.6))
    e.run(1.0)
    moved = [m["set"] - m["cee0"] for m in held(1, "at the idle", 3.2)]
    if max(moved) - min(moved) < 300:
        bad.append(f"the tooth moves nothing: {min(moved)} to {max(moved)} us")
    e.crank(1000)
    e.run(0.4)
    held(1, "at 1,000 rpm", 1.2)
    for rpm in (1060, 1500):
        e.crank(rpm)
        e.run(0.4)
        got = held(1, f"at {rpm:,} rpm", 1.0)
        put = [m for m in got if m["set"] != min(max(m["cee0"], 8 * m["newest"]), 14 * m["newest"])]
        if put:
            bad.append(f"the tooth is in {len(put)} sparks at {rpm:,} rpm")
    e.crank(797)
    e.pace(2)                                       # a pass half as long again as the car's
    e.run(0.4)
    late = held(1, "slower than the car")
    behind = sum(m["period"] != m["newest"] for m in late)
    if 2 * behind < len(late):
        bad.append(f"the next edge is there already at {behind} of {len(late)} marks only: it shows nothing")
    if own_reset(e):
        bad.append(f"resets {own_reset(e)}")
    return not bad, "; ".join(bad) or (
        f"{count + len(moved)} sparks at the idle by five settings, at loads of {IDLE} and {HOLE} and at {WEAK:.0f} V "
        f"({own} of {len(weak)} there with less time than the coil's charge asks for), and those at 1,000, 1,060 and "
        f"1,500 rpm as the formula has them, to the microsecond, none lost; the last tooth moves them {min(moved):+} to "
        f"{max(moved):+} us, from 1,024 rpm up not at all; the same with the interrupt so late that the next tooth is in "
        f"the ring at {behind} of {len(late)} marks")


def order(image, before, arg):
    """Two settings against each other: through a whole order, broken off by
    each of its ends, refused where it should be; one kept over the key, 0 as
    well, against the one the image runs by itself; a kept one damaged."""
    if not tries(image):
        return nothing_for("the idle has one setting")
    bad, n = [], 0

    def step(what, op, a=(), wait=0.3, number=None, **want):
        nonlocal n
        n += number is None
        ask(e, tune.request(op, number or n, *a))
        if wait:
            e.run(wait)
        s = shown(e)
        if any(s[k] != v for k, v in want.items()) or e.m[y.FLAGS] >> 5 != s["setting"] & 7:
            bad.append(f"{what}: {s}, D346 {e.m[y.FLAGS]:02X}")
    def start(what, ram, **want):
        e = at_idle(image, kept=ram)
        s = shown(e)
        if any(s[k] != v for k, v in want.items()) or own_reset(e):
            bad.append(f"{what}: {s}, resets {own_reset(e)}")
        return e
    own = dict(setting=by_itself(image.img), kept=None, runs=False)
    e = start("the first start", None, ended=y.ENDS[0], **own)
    step("an order with none kept", y.OP_TRY, (0, 9, 1, 4), runs=True, kept=None)
    step("and stopped", y.OP_TRY, ended=y.ENDS[y.ASKED], **own)
    step("an order as the key goes off", y.OP_TRY, (0, 9, 1, 4), runs=True, kept=None)
    e = start("the next start after it", e.ram(), ended=y.ENDS[0], **own)
    step("a setting kept", y.OP_STAND, (ANOTHER,), setting=ANOTHER, kept=ANOTHER, runs=False)
    e = start("the next start after it", e.ram(), setting=ANOTHER, kept=ANOTHER)
    # a whole order over it: 0 / 9 / 9 / 0, the kept one behind
    n += 1
    ask(e, tune.request(y.OP_TRY, n, 0, 9, 1, 4))
    turns, end = [], e.time + 4 * 2.56 + 0.5
    while e.time < end:
        e.run(0.05)
        now = e.can.r[y.NOW & 0xFF]
        if not turns or turns[-1] != now:
            turns.append(now)
    want = [y.RUNS | (9 if y.turn(k) else 0) for k in range(4)]
    want = [v for k, v in enumerate(want) if not k or want[k - 1] != v] + [ANOTHER]
    if turns != want:
        bad.append(f"an order of 0 and 9: {[f'{v:02X}' for v in turns]}, not {[f'{v:02X}' for v in want]}")
    step("a request with an odd number of blocks", y.OP_TRY, (0, 9, 1, 3), setting=ANOTHER, runs=False)
    ends = [("stopped on request", y.ASKED, lambda: ask(e, tune.request(y.OP_TRY, n + 1))),
            ("the accelerator", y.GONE, lambda: e.analog.update({PLATE: HALF})),
            ("the car rolling", y.GONE, lambda: e.drive(6)),
            ("a cell of it damaged", y.LOST, lambda: e.wb(y.LENGTH, e.m[y.LENGTH] ^ 0x40))]
    for what, why, do in ends:
        step(f"an order before {what}", y.OP_TRY, (0, 9, 1, 4), runs=True, kept=ANOTHER)
        do()
        n += 1
        e.run(0.4)
        s = shown(e)
        if s["runs"] or s["ended"] != y.ENDS[why] or s["setting"] != ANOTHER:
            bad.append(f"an order ended by {what}: {s}")
        if why == y.GONE:
            step(f"asked for with {what}", y.OP_TRY, (0, 9, 1, 4), runs=False, setting=ANOTHER)
            e.analog[PLATE] = SHUT
            e.drive(0)
            e.run(1.0)
    step("nought kept", y.OP_STAND, (0,), setting=0, kept=0, runs=False)
    if own_reset(e):
        bad.append(f"resets {own_reset(e)}")
    e = start("the next start after nought", e.ram(), setting=0, kept=0)
    e.wb(y.KEPT, e.m[y.KEPT] ^ 1)
    for what in ("the kept one damaged", "the start after that"):       # said until the next STAND
        e = start(what, e.ram(), setting=by_itself(image.img), kept=None, ended=y.ENDS[y.LOST])
    if restores(image):
        step("a RESTORE behind the damaged one", y.OP_RESTORE, ended=y.ENDS[y.ASKED], **own)
        e = start("the start after it, the mark gone", e.ram(), ended=y.ENDS[0], **own)
        step("another kept", y.OP_STAND, (ANOTHER,), setting=ANOTHER, kept=ANOTHER, runs=False)
        for k, a in enumerate(((1,), (0, 1), (0, 0, 1), (0, 0, 0, 1))):
            step(f"a RESTORE with a byte behind it ({k})", y.OP_RESTORE, a, setting=ANOTHER,
                 kept=ANOTHER, runs=False)
        step("a RESTORE", y.OP_RESTORE, ended=y.ENDS[y.ASKED], **own)
        e = start("the start after a RESTORE", e.ram(), ended=y.ENDS[0], **own)
        step("nought kept again", y.OP_STAND, (0,), setting=0, kept=0, runs=False)
        step("an order over it", y.OP_TRY, (0, 9, 1, 4), runs=True, kept=0)
        step("a RESTORE in the order", y.OP_RESTORE, ended=y.ENDS[y.ASKED], **own)
        e.drive(6)
        e.run(0.4)
        step("nought asked for rolling", y.OP_STAND, (0,), **own)
        step("a RESTORE asked for rolling", y.OP_RESTORE, **own)
        e.drive(0)
        e.run(1.0)
        step("nought kept, standing", y.OP_STAND, (0,), setting=0, kept=0, runs=False)
        e.drive(6)
        e.run(0.4)
        step("a RESTORE rolling, nought kept", y.OP_RESTORE, setting=0, kept=0, runs=False)
        e.drive(0)
        e.run(1.0)
        if own_reset(e):
            bad.append(f"resets {own_reset(e)}")
    else:                                   # to release 12 nobody's operation: refused
        step("a RESTORE, which this release has not", y.OP_RESTORE, setting=by_itself(image.img),
             kept=None, ended=y.ENDS[y.LOST])
        step("nought kept", y.OP_STAND, (0,), setting=0, kept=0, runs=False)
        step("a RESTORE over it, which this release has not", y.OP_RESTORE, setting=0, kept=0,
             runs=False)
    restored = ("; a RESTORE drops the kept one for the image's own, at once and at the next start, in an "
                "order too, and a damaged one's mark with it; refused with a byte behind it, and rolling"
                if restores(image) else "; a RESTORE, which this release has not, refused")
    return not bad, "; ".join(bad) or (
        f"{y.words(by_itself(image.img))} with none kept, behind an order too and where the key went off in one; "
        "another kept over the key, and 0; an order of four blocks in its turns and the kept one behind it; stopped "
        "on request, by the accelerator, by the car rolling, by a damaged cell of it, each time back to the kept "
        "one; refused with an odd number of blocks, with the plate open and rolling; a kept one damaged: the image's "
        "own, and said so at the next start too" + restored)


def lived(image, before, arg):
    """A start, an arrival hanging 150 rpm over, a blip, a clutch taken up
    and a stall with a setting kept, beside the same at 0; `arg`: the setting
    and the supply."""
    if not tries(image):
        return nothing_for("the idle has one setting")
    k = engine(image.img, wait=0.3, kept=image.kept)
    runs, (setting, volts) = [], arg
    if setting is None:                         # the one the image runs by itself
        setting = by_itself(image.img)
        if setting in (0, 1):
            return nothing_for(f"the image's own is {y.words(setting)}: run above, or the 0 it is set beside")
    for s in (0, setting):
        ask(k, tune.request(y.OP_STAND, 1 + s, s))
        k.run(0.2)
        e = engine(image.img, kept=k.ram(), analog=supply(volts))
        e.key()
        turn, c0 = Crank(e), len(e.coils)
        for rpm, ramp, hold, plate in (
                    (200, 0, 0.6, SHUT), (1100, 0.3, 0.2, SHUT), (760, 0.8, 0.3, SHUT), (797, 0.1, 1.0, SHUT),
                (947, 0.3, 0.3, SHUT), (775, 2.0, 0.6, SHUT),          # an arrival that hangs
                (2600, 0.35, 0, OPEN), (700, 1.0, 0, SHUT), (650, 0.2, 0, SHUT), (797, 0.4, 0.8, SHUT),   # a blip
                (620, 0.5, 0.1, SHUT), (840, 0.5, 0.2, SHUT), (797, 0.2, 0.5, SHUT),     # a clutch taken up
                (400, 0.4, 0, SHUT), (250, 0.3, 0, SHUT), (0, 0, 0.5, SHUT)):            # a stall
            e.analog[PLATE], was = plate, e.rpm or rpm
            e.load = full(rpm) if plate == OPEN else 15 if rpm < was - 300 else IDLE
            for i in range(1, round(ramp / 0.05) + 1):
                e.crank(was + (rpm - was) * i * 0.05 / ramp)
                e.run(0.05)
            e.crank(rpm)
            e.run(hold)
        e.shape = None
        fired_ = [a for _, a in sparks_of(e, c0)]
        runs.append((len(fired_), len(e.opened), own_reset(e), fired_))
        del turn
    (a, fa, ra, sa), (b, fb, rb, sb) = runs
    far = max((abs((x - z + 180) % 360 - 180) for x, z in zip(sa, sb)), default=0)
    ok = not ra and not rb and a == b and abs(fa - fb) <= 1
    return ok, (f"with {y.words(setting)} {b} sparks and {fb} injections, with 0 {a} and {fa}; the sparks at most "
                f"{far:.1f} deg apart; resets {rb or 'none'}")


#: the probe's threshold on the desk's engine: seconds of idle a setting, the
#: strokes left out at its start; how much richer each threshold has to make
#: the idle than the one under it, and the most the higher may (a share of
#: lambda): the desk's probe passes from 435 to 550 mV in 0.4 % of lambda, a
#: loop gone to its limit would stand at 25 %
RICH_S, RICH_SKIP = 30.0, 200
RICH_WAIT, RICH_SETTLED = 60.0, 100     # for the loop to close, s; strokes left out behind its first move
RICH_LEAST, RICH_MOST = 0.0005, 0.015


def whole_turns(rs, head):
    """The strokes of whole turns of the lambda loop: from the controller's
    first rise through its middle to its last -- a mean over a part of a
    turn is the swing's, not the mixture's."""
    ctl = [r[head.index("controller %")] for r in rs]
    mid = sorted(ctl)[len(ctl) // 2]
    ups = [i for i in range(1, len(ctl)) if ctl[i - 1] < mid <= ctl[i]]
    return rs[ups[0]:ups[-1]] if len(ups) > 2 else rs


def richer(image, before, arg):
    """The front probe's threshold raised (`m59try.RICH`), the image whole
    with the desk's engine at its warm idle (`m59loop.py`, the lambda loop
    closed, the burns without scatter): the image's own setting, then each of
    the two thresholds kept beside it. The mixture's mean a little richer
    with each, the loop still turning, the idle where it was."""
    if not richens(image):
        return nothing_for("the idle's settings have no threshold of the probe's")
    import m59loop
    head, own = m59loop.HEAD, by_itself(image.img) & ~(y.RICH | y.HALF)
    runs, bad = [], []
    for s in (own, own | y.RICH, own | y.RICH | y.HALF):
        kept = image.kept
        if s != by_itself(image.img):
            k = engine(image.img, wait=0.3, kept=image.kept)
            ask(k, tune.request(y.OP_STAND, 1, s))
            k.run(0.3)
            kept = k.ram()
        loop = m59loop.idle(image.img, kept=kept, still=True, quick=True)
        # the setting is measured over RICH_S of the closed loop, whenever the desk's engine lets it close:
        # with the threshold raised and the idle's own bytes a step leaner (release 14) it closed 8 s later,
        # and RICH_S from the start left three turns to judge it by
        closed, waited = None, 0.0
        while closed is None and waited < RICH_WAIT:
            loop.run(5.0)
            waited += 5.0
            closed = next((i for i, r in enumerate(m59loop.rows(loop)) if r[head.index("controller %")]), None)
        if closed is None:
            bad.append(f"{y.words(s)}: the lambda loop not closed in {RICH_WAIT:.0f} s")
            closed = 0
        skip = max(RICH_SKIP, closed + RICH_SETTLED)
        for _ in range(int(RICH_S + RICH_WAIT) // 5):   # strokes of RICH_S at the idle's 26 a second
            if len(m59loop.rows(loop)) >= skip + int(26 * RICH_S):
                break
            loop.run(5.0)
        rs = whole_turns(m59loop.rows(loop)[skip:], head)
        f = m59loop.figures(m59loop.rows(loop), skip)
        mv = [r[head.index("probe mV")] for r in rs]
        runs.append(dict(
            s=s, lam=sum(r[head.index("lambda")] for r in rs) / len(rs), rpm=f["rpm"], period=f["period"],
            over=sum(m >= y.millivolts(y.RICH_OWN) for m in mv) / len(mv)))
        if in_force(loop) != s:
            bad.append(f"{y.words(s)}: in force {in_force(loop)}")
        if loop.resets:
            bad.append(f"{y.words(s)}: resets {loop.resets[:2]}")
    a, b, c = runs
    for lean, rich_ in ((a, b), (b, c)):
        if not lean["lam"] - rich_["lam"] >= RICH_LEAST:
            bad.append(f"{y.words(rich_['s'])} is not richer than {y.words(lean['s'])}: lambda "
                       f"{rich_['lam']:.4f} for {lean['lam']:.4f}")
    if a["lam"] - c["lam"] > RICH_MOST:
        bad.append(f"{y.words(c['s'])}: lambda {c['lam']:.4f} for {a['lam']:.4f}, the loop is not at its work")
    for r in (b, c):
        if abs(r["rpm"] - a["rpm"]) > 10 or not r["period"] or not 0.7 <= r["period"] / a["period"] <= 1.3:
            bad.append(f"{y.words(r['s'])}: the idle at {r['rpm']:.0f} rpm for {a['rpm']:.0f}, the loop's turn "
                       f"{r['period']} s for {a['period']:.2f}")
        if not 0.25 <= r["over"] <= 0.80:
            bad.append(f"{y.words(r['s'])}: the probe over {y.millivolts(y.RICH_OWN)} mV in "
                       f"{100 * r['over']:.0f} % of the strokes: the loop does not turn round it")
    return not bad, "; ".join(bad[:4]) or (
        f"the desk's engine at its warm idle, {RICH_S:.0f} s of the closed loop a setting: with {y.words(a['s'])} lambda {a['lam']:.4f}, "
        f"the loop's turn {a['period']:.2f} s, {a['rpm']:.0f} rpm; with the probe rich from {y.RICH_MV[0]} mV "
        f"{100 * (a['lam'] - b['lam']):.2f} % richer, from {y.RICH_MV[1]} mV {100 * (a['lam'] - c['lam']):.2f} %, "
        f"the turn {b['period']:.2f} and {c['period']:.2f} s, the idle within "
        f"{max(abs(r['rpm'] - a['rpm']) for r in (b, c)):.0f} rpm, no reset")


def sparks_of(e, since):
    """The coils' sparks behind the `since`-th change, (seconds, degrees):
    a coil let go, its bit back up; its bit going down begins the charge."""
    return [(at, a) for (_, was, _), (at, now, a) in zip(e.coils[since:], e.coils[since + 1:])
            for b in (1, 2) if now & ~was & b]


def in_time(image, before, rpm):
    """Where a pass no longer fits its 10 ms: how long it takes beside the
    original's (0x280 opens each)."""
    def period(img, phase):
        e = engine(img, 1000)
        e.run(phase)
        e.drive(rpm / 40)
        e.analog[PLATE] = OPEN
        for r in list(range(1500, rpm, 750)) + [rpm]:
            e.load = full(r)
            e.crank(r)
            e.run(0.1)
        e.run(0.4)
        since = e.time
        e.run(2.0)
        return passes(e, since), len(own_reset(e))
    was = [period(image.orig, x)[0] for x in PASS_PHASES]
    runs = [period(image.img, x) for x in PASS_PHASES]
    resets = sum(r for _, r in runs)
    fits, words, row = by_phase(rpm, "full throttle at the car's own load", [n for n, _ in runs], was)
    return fits and not resets, (f"a pass at {rpm:,} rpm, {len(PASS_PHASES)} runs of each begun at as many moments: {words}; "
                                 f"{resets} resets"), {"passes": [row]}


HELD_AT = (tune.GUARD, 20)           # a retard at the guard, and well over it (6 and 15 degCA)
HELD_WAIT = 0.25                     # s at 1,000 rpm before the ramp, in which set 0 is taken
#: engine speed and slot: every cylinder's where a pass is nearest its limit
HELD_ON = [(5250, 1)] + [(6150, k) for k in range(4)]


def in_time_held(image, before, arg):
    """The same **with a cylinder's retard held at the guard and over it**,
    on the image's own tuning and with it at nought (format 14; the audit's
    A028.3 and its follow-up): to version 7 of the code a retard at 6 degCA
    called the cylinders' part in every pass, whatever there was to take
    away, and a pass at 6,150 rpm took a millisecond more than the
    original's. The original runs with the same retard held. `arg`: the
    engine speed and the retard's slot. **The three are weighed alike**
    (format 15; the audit's A029): the wait set 0 is asked for in is every
    run's, and what the tuning stands on is read behind the ramp, before the
    retard. **An image before version 8 is not weighed so**: release 17 is
    known not to hold it (12.20 ms, 1.00 over the original's; the audit's
    A028.3) and release 16 as written stands at nought -- each is in the car
    or was, weighed as it was written. **Each at several moments, by the
    mean** (`by_phase`, format 18)."""
    if not image.sends or not tunes(image) or not cyls(image) or image.release < tune.EDGE_FIRST:
        return nothing_for("the image has no spark of each cylinder's own called only with something to take away")
    rpm, slot = arg
    own = own_cells(image)

    def period(img, retard, want, phase):
        """`want`: the tuning's cells off nought to weigh it on; None: the
        original, which has none."""
        e = engine(img, 1000)
        if want is not None and want != own:
            ask(e, tune.request(tune.OP_LOAD, number(e), 0))
        e.run(HELD_WAIT)
        e.run(phase)
        e.drive(rpm / 40)
        e.analog[PLATE] = OPEN
        for r in list(range(1500, rpm, 750)) + [rpm]:
            e.load = full(r)
            e.crank(r)
            e.run(0.1)
        if want is not None:
            r = record(e, image)
            if not r["whole"] or r["fell"] or {i: v for i, v in enumerate(r["cells"]) if v} != want:
                raise OffThePoint(f"the tuning before the retard: {tune.words(r)}")
        e.hold(RETARDS[slot], retard)
        e.run(0.4)
        since = e.time
        e.run(2.0)
        return passes(e, since), len(own_reset(e))
    bad, said, figures = [], [], []
    for retard in HELD_AT:
        was = [period(image.orig, retard, None, x)[0] for x in PASS_PHASES]
        for want in (own, {}) if own else ({},):
            runs = [period(image.img, retard, want, x) for x in PASS_PHASES]
            resets = sum(r for _, r in runs)
            which = "its own tuning" if want or not own else "the tuning at nought"
            fits, words, row = by_phase(rpm, f"full throttle, a retard held at {0.75 * retard:.2f} deg on cylinder "
                                             f"{t.FIRING[slot]}, {which}", [n for n, _ in runs], was)
            said.append(f"{which} {words}")
            figures.append(row)
            if resets or not fits:
                bad.append(f"a retard held at {0.75 * retard:.2f} deg, {which}: a pass at {rpm:,} rpm {words}; {resets} resets")
    return not bad, "; ".join(bad) or (
        f"a pass at {rpm:,} rpm with cylinder {t.FIRING[slot]}'s retard held at "
        f"{' and '.join(f'{0.75 * r:.2f}' for r in HELD_AT)} deg, {len(PASS_PHASES)} runs of each: " + ", ".join(said)), {"passes": figures}


def rates(sent):
    """{an identifier: (frames, bits) a second} of frames sent, [(when,
    the identifier, the data)]: each by its own period, from its first to
    its last, so that a window's two ends do not count."""
    by = collections.defaultdict(list)
    for at, i, d in sent:
        by[i].append((at, d))
    out = {}
    for i, v in by.items():
        if len(v) > 1 and v[-1][0] > v[0][0]:
            rate = (len(v) - 1) / (v[-1][0] - v[0][0])
            out[i] = (rate, rate * sum(frame_bits(i, d) for _, d in v) / len(v))
    return out


def taken(image, img, rpm):
    """One of the two images at one point for two seconds, the first half
    second of them instruction by instruction: the share of the processor's
    time with the program counter in the image's own bytes, %; the share the
    interrupts leave the main loop, %; the stack's lowest; {an identifier:
    (frames, bits) a second}; the kept window's bytes written from the power
    on; the resets. The idle is the warm one with the trim's conditions met
    (`hold`), any other speed full throttle at the car's load, driven up to
    as `in_time` does. **The interrupts' time** is every PTS cycle, every
    call of a routine and all that runs until that routine has come back,
    another's inside it too: the routines are followed by the place and the
    stack each was called at."""
    im = Image(img, image.orig)
    if rpm < 1000:
        e = engine(img, rpm, kept=image.kept, watch=True)
        hold(e)
        e.run(1.0)
    else:
        e = engine(img, 1000, kept=image.kept, watch=True)
        e.drive(rpm / 40)
        e.analog[PLATE] = OPEN
        for r in list(range(1500, rpm, 750)) + [rpm]:
            e.load = full(r)
            e.crank(r)
            e.run(0.1)
        e.run(0.4)
    cpu, since = e.cpu, e.time
    service, served = cpu.service, [0]

    def serve():                                    # the states a PTS cycle or a routine's call takes
        was = cpu.states
        got = service()
        served[0] += cpu.states - was
        return got
    cpu.service, cpu.log, cpu.taken = serve, True, []
    began = cpu.states
    ours, away, low, nest = 0, 0, STACK[1], []
    while cpu.states < began + m59ecu.STATES // 2:
        mine, was, n, due, deep = im.own[im.offset(e)], cpu.states, len(cpu.taken), served[0], bool(nest)
        cpu.step()
        if mine:
            ours += cpu.states - was
        away += cpu.states - was if deep else served[0] - due
        low = min(low, cpu.sp)
        for _, k, back in cpu.taken[n:]:
            if k < 16:                              # a routine called: its return pushed; a PTS cycle pushes nothing
                nest.append((back, cpu.sp + 2))
        while nest and (cpu.sp > nest[-1][1] or (cpu.pc, cpu.sp) == nest[-1]):
            nest.pop()
    del cpu.service
    cpu.log, cpu.taken = False, []
    spent = cpu.states - began
    e.run(1.5)
    return (100 * ours / spent, 100 - 100 * away / spent, low, rates([x for x in e.sent if x[0] >= since]),
            kept_written(e), own_reset(e))


def budget(image, before, arg):
    """What the image takes of the car beside the original, weighed and
    held under its ceilings (*the owner*, 26/12/2026): **of the bus**, the
    bits a second of the frames that are not the factory's four, at the
    idle, where a pass is shortest and the frames come quickest
    (`BUS_CEILING`); **of the processor**, the share of its time in the
    image's own bytes, at the idle with the trim at work and at 6,150 rpm
    and full throttle (`CPU_CEILING`). **What the interrupts leave the
    main loop** is said with it, the original's too: all of ours runs in
    the loop, and where the loop has no time left a pass grows by what ours
    takes over that share. The stack's lowest and the kept window's bytes
    are said beside them; what holds those is `traced` and `places`, and a
    pass's length `sweep` and `in_time`."""
    rpms = (800, 6150)
    ours = [taken(image, image.img, r) for r in rpms]
    theirs = [taken(image, image.orig, r) for r in rpms]
    ours, loop = [(x[0],) + x[2:] for x in ours], [[round(x[1], 1) for x in xs] for xs in (ours, theirs)]
    theirs = [(x[0],) + x[2:] for x in theirs]
    bad = []
    bits = [sum(b for i, (_, b) in x[2].items() if i not in FACTORY) for x in ours]
    factory = sum(b for i, (_, b) in ours[0][2].items() if i in FACTORY)
    own, fac = 100 * max(bits) / BUS_BITS, 100 * factory / BUS_BITS
    if own > BUS_CEILING:
        bad.append(f"our own frames take {own:.2f} % of the bus's bits, over the {BUS_CEILING:.0f} they may")
    cpu = [x[0] for x in ours]
    if max(cpu) > CPU_CEILING:
        bad.append(f"the processor {max(cpu):.2f} % of its time in our own code, over the {CPU_CEILING:.0f} it may")
    if any(x[4] for x in ours):
        bad.append(f"resets {[x[4][:2] for x in ours if x[4]]}")
    n, m = (sum(f for f, _ in x[0][2].values()) for x in (ours, theirs))
    each = {f"{i:03X}": round(f, 1) for i, (f, _) in sorted(ours[0][2].items()) if i not in FACTORY}
    low, low0 = (min(x[1] for x in xs) for xs in (ours, theirs))
    return not bad, "; ".join(bad) or (
        f"the bus at the idle: {n:.0f} frames a second for the original's {m:.0f}, our own {own:.1f} % of its "
        f"bits, {BUS_CEILING:.0f} at the most, beside the factory's four at {fac:.1f}; the processor: {cpu[0]:.1f} % "
        f"of its time in our own code at the idle and {cpu[1]:.1f} at {rpms[1]:,} rpm and full throttle, "
        f"{CPU_CEILING:.0f} at the most, where the interrupts leave the main loop {loop[0][0]:.0f} % and "
        f"{loop[0][1]:.0f} % of it (the original's {loop[1][0]:.0f} and {loop[1][1]:.0f}); the stack down to "
        f"{low:04X}, the original's to {low0:04X}"), {
        "bus": {"frames": [round(n, 1), round(m, 1)], "own": round(own, 2), "factory": round(fac, 2), "ours": each},
        "cpu": [round(c, 2) for c in cpu], "loop": loop[0], "loop_original": loop[1],
        "stack": low, "stack_original": low0, "kept": sorted(set(ours[0][3]) | set(ours[1][3]))}


def summary(figures):
    """The verdict's `budget` from what the checks that measure have said
    (`{a check's name: its figures}`): the flash and the kept window's
    bytes laid out for our cells (`places`), those given something in any
    of the checks and how many of them outside the cells, the stack's lowest in any, every
    pass over 10 ms with what it may be (`sweep`, `in_time`), the bus and
    the processor (`budget`), and the limits they were held to. `budgets.py`
    writes it into the repository's README."""
    out, kept, cells, low, slow = {}, set(), set(), STACK[1], []
    for fig in figures.values():
        kept |= set(fig.get("kept", ()))
        cells |= set(fig.get("cells", ()))
        low = min(low, fig.get("stack", STACK[1]))
        slow += fig.get("passes", ())
        for k in ("flash", "bus", "cpu", "loop", "loop_original", "stack_original"):
            if k in fig:
                out[k] = fig[k]
    out.update(passes=sorted(slow, key=lambda x: (x["rpm"], x["load"])),
               ram={"cells": len(cells), "given": len(kept), "outside": len(kept - cells),
                    "of": t.KAM[1] - t.KAM[0]}, stack=low,
               limits={"bus": BUS_CEILING, "cpu": CPU_CEILING, "pass": PASS_LIMIT, "stack": stack_floor(),
                       "stack_top": STACK[1]})
    return out


#: The upshift (`upshift()`): moments of a second, the most of them a
#: hundred that may end on the throttle model's load -- the original at 0
#: and 2, the images at 1 or 2 of a hundred, 13 in 800 of them all
#: (`m59shift.py`, 28/12/2026): six and over is a chance in a hundred and
#: fifty -- and how long behind the lift the model's load may stand: the
#: diagnosis's own twenty passes, 2.3 s, and a pass.
MOMENTS = 100
MODEL_MOST, MODEL_S = 5, 2.6


def upshift(image, before, factor):
    """An upshift at `MOMENTS` moments of a second, the altitude factor the
    throttle model reads at `factor`, "reset" or "learnt": full throttle at 6,000 rpm, the plate shut for 0.4 s,
    full throttle again at 4,600. How long the load stood cut to an old
    cap; and **how many of the moments ended on the throttle model's load
    in the air mass meter's place, and for how long** (`m59shift.shifts()`;
    README, *An upshift at every moment*): the meter's own diagnosis
    (`C524` bit 4) puts it there for 2.3 s where a pass of it falls inside
    the desk's step of a lift, at one or two moments of a hundred, the
    original's as often. An image that changes the plate's or the meter's
    reading, that diagnosis or the timing of the passes at a lift shows
    here. (To format 9 at four moments, the factor at its reset value and
    the model's load not looked at.)

    **A moment is on the model's load by the guard's own bit at the end of
    its 0.9 s, and every moment is held to "not for good" and to the 2.6 s**
    (format 12, the audit's A027.2: format 11 named those moments by their
    load, more than 3 under the highest of the hundred, and looked for a
    stuck guard among them alone -- a hundred moments all on the model's
    load, for good, had passed). The loads are a second look: every moment
    on the meter's has to end over 130, and none more than 3 under the
    others.

    **The throttle body's two faults of the bare board are held off**
    (`C0F4` bits 3 and 6, P1579 and P1565: the desk has no positioner to
    adapt): with them the ECU takes the load itself for the load its
    throttle model gives (`0x18663`), and the load then stands where it
    stood, for good -- the original's too. The car has neither fault."""
    import m59shift                                  # it reads this module's engine
    stands = m59shift.FACTORS[factor]
    at = [round(i / MOMENTS, 4) for i in range(MOMENTS)]
    now, _, resets = m59shift.shifts(image.img, at, stands)
    model = m59shift.kept_model(now)                 # by the guard's own bit at the end of each
    clear = [m for m in now if not (m.kept > 0 or m.stuck)]
    behind = max((m59shift.AFTER_S + m.kept for m in now), default=0.0) if model else 0.0
    stuck = any(m.stuck for m in now)
    short = [m for m in clear if m.end <= 130]       # the meter's load, and not the full one
    low = m59shift.low_end(now)
    cut = max(m.cut for m in now)
    words = (f"{len(now)} moments: cut to an old cap {cut:.2f} s at the most; the model's load in the "
             f"meter's place at the end of {len(model)}, {MODEL_MOST} at the most"
             + (f" ({', '.join(f'{m.at:.2f}' for m in model[:6])}), {'for good' if stuck else f'back by {behind:.2f} s behind the lift'}"
                f", the load {min(m.end for m in model)} to {max(m.end for m in model)} there" if model else "")
             + (f"; on the meter's {min(m.end for m in clear)} to {max(m.end for m in clear)} at the end"
                if clear else "; on the meter's at none")
             + (f"; THE GUARD CLEAR AND THE LOAD UNDER THE OTHERS' at {len(low)} "
                f"({', '.join(f'{m.at:.2f}' for m in low[:6])})" if low else ""))
    if resets:
        return False, words + f"; RESETS {resets}"
    ok = (bool(clear) and not short and not low and not stuck and behind <= MODEL_S
          and len(model) <= MODEL_MOST)
    if cut > 0.15 and before is not None:
        was, _, _ = m59shift.shifts(before[0], [m.at for m in now if m.cut > 0.15][:8], stands)
        words += f"; the image before {max(m.cut for m in was):.2f} s"
        ok = ok and max(m.cut for m in was) > 0.15
    return ok, words


CHECKS = ([("the image's own bytes in their places", places, None)]
          + [("start, the RAM all 00", start, 0x00), ("start, the RAM all FF", start, 0xFF)]
          + [(f"start, the RAM noise {i}", start, 1000 + i) for i in (1, 2, 3)]
          + [("the learnt idle air at its reset", air_rest, None)]
          + [("speeds, a light load", sweep, (40, HALF)), ("speeds, full throttle", sweep, (130, OPEN)),
             ("interrupts, before the start", traced, "stopped"),
             ("interrupts, at the idle", traced, "idle"),
             ("interrupts, driving", traced, "driving"),
             ("interrupts, the idle's settings", traced, "settings"),
             ("requests", asked, None)]
          + [(f"kept RAM damaged {i + 1}/4", damaged, i) for i in range(4)]
          + [("a SAVE cut off", cut, 0), ("a KEEP cut off", cut, 1), ("a STAND cut off", cut, 2)]
          + [(f"off the bus {i + 1}/4", bus, [None] + list(range(i, 64, 4))) for i in range(4)]
          + [("the trim's step", trimmed, None)]
          + [(f"spark and fuel beside {i + 1}/{PARTS}", beside, i) for i in range(PARTS)]
          + [(f"{name} moved cells {i + 1}/{CELL_PARTS[which]}", cells, (which, i))
             for name, which in (("the spark map's", "spark"), ("the intake air's", "air"), ("the fuel maps'", "fuel"))
             for i in range(CELL_PARTS[which])]
          + [("the released pedal's spark by the intake air", warm, None)]
          + [("the tuning at the outputs", tuning, None),
             ("each cylinder's own spark at the coils", each, None),
             ("each cylinder's own spark and the guard", guarded, None)]
          + [(f"each cylinder's own spark behind a fall of the load, {r:,} rpm", fallen, r) for r in (4600, 5600)]
          + [("each cylinder's own spark behind a fall of the engine speed", slowed, None),
             ("the knock control's decisions counted", counted, None),
             ("the camshaft's edge on its page", cam, None),
             ("a camshaft out of its place filed", moved, None),
             ("cylinder 3's spark at the top", top, None),
             ("the dashpot's pace at a release", dashpot, None),
             *((f"how far one cylinder alone is held back at {r:,} rpm", room, (r, k)) for r, k in ROOM),
             ("cylinder 2's sound at 2,000 to 3,000 rpm", hum, None),
             ("the crank's teeth on the fuel cut", teeth, None)]
          + [("each cylinder's own spark, a retard about the fall", pulsed, None),
             ("the lambda controller at full load", fullload, None)]
          + [("the idle's settings, their law", law, None), ("the idle's settings, an order", order, None),
             ("the idle's settings, the probe's threshold", richer, None)]
          + [(f"the idle's settings, {w}", lived, s) for w, s in
             (("a start to a stall with tooth48", (1, 13.6)), ("the same with tooth48 and early10", (25, 13.6)),
              (f"the same with tooth48 at {WEAK:.0f} V", (1, WEAK)),
              ("the same with the image's own setting", (None, 13.6)),
              (f"the same with the image's own setting at {WEAK:.0f} V", (None, WEAK)))]
          + [(f"a pass in time at {r:,} rpm", in_time, r) for r in (5250, 6150)]
          + [(f"a pass in time at {r:,} rpm, cylinder {t.FIRING[k]}'s retard held", in_time_held, (r, k)) for r, k in HELD_ON]
          + [("the bus and the processor under their ceilings", budget, None)]
          + [(f"an upshift, the altitude factor {f}", upshift, f) for f in ("reset", "learnt")])
#: the slowest first, so that four processors end together
SLOW = (hum, room, upshift, dashpot, cells, order, richer, trimmed, fallen, pulsed, traced, law, lived, beside, warm, each, guarded,
        damaged, tuning, fullload, in_time_held,
        in_time, bus)


def one(args):
    global _original
    name, img, orig, before, kept, recipe = args
    _original = orig
    f, arg = next((f, a) for n, f, a in CHECKS if n == name)
    began = time.time()
    try:
        image = Image(img, orig)
        image.kept, image.recipe = kept, recipe
        ok, words, *figures = f(image, before, arg)         # a check that measures gives its figures too
    except (m59ecu.Fault, m59ecu.Reset) as x:
        ok, words, figures = False, f"stopped: {x}", []
    except OffThePoint as x:
        ok, words, figures = False, f"the gate did not stand on the point: {x}", []
    return name, bool(ok), words, time.time() - began, figures[0] if figures else None


def judge(img, orig, before=None, changes=(), only=None, jobs=None, say=None, recipe=None, figures=None):
    """Every check on `img`: [(name, passed, words)] in the list's order.
    `recipe`: the image's, which `places` holds its bytes to. `figures`: a
    dict the checks that measure fill, by their names (`summary`)."""
    names = [n for n, _, _ in CHECKS if not only or any(o in n for o in only)]
    order = {n: i for i, (n, _, _) in enumerate(CHECKS)}
    fun = {n: f for n, f, _ in CHECKS}
    # `places` runs nothing and says in the first seconds what the rest would take ten minutes to pass
    todo = sorted(names, key=lambda n: -1 if fun[n] is places else SLOW.index(fun[n]) if fun[n] in SLOW else 99)
    try:
        kept = settle(img)
    except m96cpu.Fault as e:                    # it does not get through a start
        return [(n, False, f"the processor stopped before the checks: {e}") for n in sorted(names, key=order.get)]
    work = [(n, img, orig, (before, tuple(changes)) if before is not None else None, kept, recipe)
            for n in todo]
    out = []
    with multiprocessing.Pool(jobs or min(4, os.cpu_count() or 1)) as pool:
        for name, ok, words, took, fig in pool.imap_unordered(one, work):
            out.append((name, ok, words))
            if figures is not None and fig:
                figures[name] = fig
            if say:
                say(f"{'pass' if ok else 'FAIL'}  {name} ({took:.0f} s): {words}")
    return sorted(out, key=lambda x: order[x[0]])


# ------------------------------------------------------------ the verdicts

def verdicts(path=VERDICTS):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def refusal(sha, path=VERDICTS):
    """Why an image of this SHA-256 may not be written, or None."""
    v = verdicts(path).get(sha)
    if v is None:
        return "no verdict of preflash.py for this image"
    if v.get("format") != FORMAT:
        return f"its verdict is of the checks' format {v.get('format')}, not {FORMAT}: run them again"
    if v.get("passed") is not True or not v.get("checks") or not all(c["passed"] for c in v["checks"]):
        return "preflash.py did not pass it"
    if not all(isinstance(c.get("run"), bool) for c in v["checks"]):
        return "its verdict does not say which checks were run"
    if {c["check"] for c in v["checks"]} != {n for n, _, _ in CHECKS}:
        return "its verdict leaves checks out"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("image", nargs="?")
    ap.add_argument("orig", nargs="?")
    ap.add_argument("--before", help="the image in the car, whose spark and injection are held beside")
    ap.add_argument("--changes", action="append", default=[], metavar="RPM-RPM",
                    help="engine speeds at which the two may differ; `maps`: everywhere, by "
                    "what the two images' own maps say")
    ap.add_argument("--recipe", help="the image's recipe: its bytes are held to it (`places`), and "
                    "the verdict records it; needed with --write")
    ap.add_argument("--only", action="append", help="checks with this in their name; never stored")
    ap.add_argument("--write", action="store_true", help="store the verdict")
    ap.add_argument("--verdict", metavar="SHA256")
    ap.add_argument("--jobs", type=int, help="checks run at once (four, or as many as there are processors)")
    a = ap.parse_args(argv)
    if a.verdict:
        v = verdicts().get(a.verdict)
        print(json.dumps(v, indent=1) if v else "none stored")
        for c in v["checks"] if v else ():
            if c.get("run") is False:       # the audit's A029: 68 of 68, five not run
                print(f"not run on this image: {c['check']} -- {c['words']}")
        why = refusal(a.verdict)
        print(f"REFUSED: {why}" if why else "may be written")
        return 1 if why else 0
    if not a.image or not a.orig:
        ap.error("IMAGE and ORIG")
    if a.write and a.only:
        ap.error("a verdict is of every check: no --only with --write")
    if a.write and not a.recipe:
        ap.error("a verdict holds the image to its recipe: --recipe NAME with --write")
    read = lambda p: open(p, "rb").read()  # noqa: E731
    img, orig = read(a.image), read(a.orig)
    if hashlib.sha256(orig).hexdigest() != ORIGINAL_SHA256:
        sys.exit("ORIG is not the original image (SHA-256 differs)")
    if not m59ecu.extras(beside=a.orig):
        sys.exit(f"no {m59ecu.EXTRAS} beside ORIG, nor where {m59ecu.WHERE} says: without the owner's side file the "
                 "desk leaves injections and sparks out, so no check is run and no verdict given (README, *The gate "
                 "before a write*)")
    before = read(a.before) if a.before else None
    if "maps" in a.changes and a.changes != ["maps"]:
        ap.error("--changes maps stands alone")
    changes = a.changes if a.changes == ["maps"] else [tuple(int(x) for x in c.split("-")) for c in a.changes]
    sha = hashlib.sha256(img).hexdigest()
    print(f"{a.image}  {sha}")
    began = time.time()
    figures = {}
    got = judge(img, orig, before, changes, a.only, a.jobs, say=lambda s: print(s, flush=True),
                recipe=a.recipe, figures=figures)
    ok = all(p for _, p, _ in got)
    print(f"{'PASSED' if ok else 'NOT PASSED'}: {sum(p for _, p, _ in got)} of {len(got)} checks, "
          f"{time.time() - began:.0f} s")
    if a.write:
        all_ = verdicts()
        all_[sha] = {"format": FORMAT, "passed": ok, "date": datetime.date.today().strftime("%d/%m/%Y"),
                     "recipe": a.recipe, "before": before and hashlib.sha256(before).hexdigest(),
                     "changes": a.changes, "pace": m59ecu.CAR_WAIT, "budget": summary(figures),
                     "checks": [{"check": n, "passed": p, "run": not figures.get(n, {}).get("not_run", False),
                                 "words": w, **({"evidence": figures[n]["evidence"]}      # what it counted, where
                                                if "evidence" in figures.get(n, {}) else {})}     # a check keeps it
                                for n, p, w in got]}
        with open(VERDICTS, "w", encoding="utf-8") as f:
            json.dump(all_, f, indent=1)
            f.write("\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
