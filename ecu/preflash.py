#!/usr/bin/env python3
"""The gate before a write: an image run whole at the desk, and its verdict.

Not the canfuel firmware: this is for the car's own engine ECU (README,
*The gate before a write*; the owner, 23/12/2026). Every image that is to
be written runs first on `m59ecu.py`, the whole ECU at the desk, from its
reset, with the interrupts coming where they come:

    python3 ecu/preflash.py IMAGE ORIG --before THE_IMAGE_IN_THE_CAR \\
        [--changes "RPM-RPM" | --changes maps] [--recipe NAME] [--write]

`--before` is held to spark and injection beside it, cylinder by cylinder;
where they may differ is said by `--changes`, engine speeds, or `maps`: at
every point by as much as the two images' own maps (the main spark, the
spark by the intake air, the fuel by cylinder) say, and no more -- the way
for an image that moves them over the whole range. `--write`
stores the verdict under the image's SHA-256 in `preflash.json`;
**`flash_m59.py write` sends nothing without a passed one** made by the
checks as they stand (`FORMAT`). The checks take about five minutes on
four processors and are the cloud's; the laptop only looks the verdict up.

What it does not show is in the README: the write itself, the electrics,
the engine's answer. `firstlook.py` and the first drive
stay.

`python3 ecu/preflash.py --verdict SHA256` prints what is stored.
Reads the owner's images; none is in the repository. Standard library only.
"""
import argparse
import collections
import datetime
import hashlib
import json
import math
import multiprocessing
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59bus            # noqa: E402
import m59ecu            # noqa: E402
import m59tel as t       # noqa: E402
import m59tune as tune   # noqa: E402
import m96cpu            # noqa: E402
import m96dis            # noqa: E402
from m59img import ORIGINAL_SHA256  # noqa: E402

FORMAT = 3                          # raised when a check is added or made harder: an older
#                                     verdict is then no verdict
VERDICTS = os.path.join(HERE, "preflash.json")
FACTORY = (0x280, 0x288, 0x480, 0x488)
STATUS = 0x6B2
ASK = 0x6B8
# the sensors, by the multiplexer and the channel, ten bits each
AIR, INTAKE, PLATE, FRONT, COOLANT = (0, 0), (0, 2), (0, 4), (0, 1), (4, 5)
SHUT, HALF, OPEN = 870, 600, 100     # the throttle plate's
WARM = {COOLANT: 100, INTAKE: 400, AIR: 120, PLATE: SHUT, FRONT: 100}
FED = 0x048A                        # the fuel factor the maps' lookup leaves, the firing order
#: RAM our code may write, and nobody else's: the kept window, the frames'
#: own message objects (9 and 11 to 15, and 10's spare bytes), the bank latch, the
#: cylinders' fuel factors
OURS = ((t.KAM[0], t.KAM[1]), (0xE890, 0xE900), (t.LATCH, t.LATCH + 1),
        (0x048A, 0x048E))
STACK = (0x0400, 0x0500)            # the processor's own RAM: the stack from its top down
SPARE = 16                          # bytes to be left between the deepest stack and the RAM's use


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
        self.entry = {m96dis.logical(o) for o in range(0x2080, len(self.own)) if self.own[o]}

    def offset(self, e):
        pc = e.cpu.pc
        return pc if pc < 0xC000 else e.bank * 0x4000 + pc - 0xC000


def engine(img, rpm=0, kept=None, ram=0, key=True, wait=0.5, **sensors):
    """An ECU with the ignition on for `wait` seconds, then the crank."""
    e = m59ecu.Ecu(img, ram=ram, analog={**WARM, **sensors.pop("analog", {})})
    e.power(kept)
    e.run(wait)
    if rpm:
        if key:
            e.key()
        e.crank(rpm)
        e.run(1.2)
    return e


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


def says_own(e, since, own, running=True):
    """What is wrong with 0x6B6's page 9 since a time, on an image that
    sends it: its four the image's own and, with the engine running, the
    A/D scan's place one in its table."""
    n = [d for d in frames(e, since)[m59bus.REST] if d[0] >> 4 == m59bus.OWN_PAGE]
    if not n:
        return ["no page 9 on 0x6B6"]
    if any(tuple(d[1:5]) != tuple(own) or d[6:] != b"\0\0" for d in n):
        return [f"page 9 {n[-1].hex()}, the image's four {own}"]
    if running and any(m59bus.scan_age(d[5]) is None for d in n):
        return [f"page 9's scan {sorted({d[5] for d in n})}"]
    return []


def ask(e, data):
    return e.can.receive(ASK, bytes(data))


# ------------------------------------------------------------ the checks
# each: f(image, before, arg) -> (passed, words)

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
            bad += says_own(e, e.time - 0.8, own)
            words += ", and 0x6B6 says them as its own"
    return not bad, "; ".join(bad) or words


def sweep(image, before, arg):
    """The engine through its speeds at one load: `arg` (air, plate)."""
    e = engine(image.img, 800)
    e.analog[AIR], e.analog[PLATE] = arg
    lines, bad = [], []
    for rpm in (800, 1500, 2500, 3500, 4500, 5500, 6200, 1000):
        e.crank(rpm)
        e.run(0.25)
        since = e.time
        e.run(0.5)
        n = frames(e, since)
        said = n[0x280][-1] if n[0x280] else bytes(8)
        got = (said[2] | said[3] << 8) / 4
        if abs(got - rpm) > 0.015 * rpm + 5:
            bad.append(f"{rpm} rpm said as {got:.0f}")
        rates = {i: len(n[i]) for i in n}
        if any(not 47 <= rates.get(i, 0) <= 53 for i in FACTORY):
            bad.append(f"at {rpm} rpm {({hex(i): rates.get(i, 0) for i in FACTORY})} in half a second")
        lines.append(rates)
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    own = sorted({i for r in lines for i in r} - set(FACTORY))
    if image.sends:
        for i in own:
            r = [x.get(i, 0) for x in lines]
            if i != STATUS and min(r) < 0.8 * max(r):
                bad.append(f"0x{i:03X} {r} in half a second at each speed")
        if not own:
            bad.append("none of our frames")
    e.crank(0)
    e.run(0.6)
    if own_reset(e):
        bad.append(f"as the engine stopped: {own_reset(e)[:2]}")
    return not bad, "; ".join(bad) or ("no reset to 6,200 rpm and back to a stop, every frame at its "
                                       "rate: " + (", ".join(f"0x{i:03X}" for i in own) or "none of ours"))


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
        self.deep = 0x500
        self.live = 0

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
                if STACK[0] <= a < STACK[1] and a >= cpu.sp - 2:
                    continue
                if a >= 0x200 and not any(lo <= a < hi for lo, hi in OURS):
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
    if arg == "stopped":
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
                                                  ("fuel 3 high", 1))):
                    ask(e, tune.request(tune.OP_CELL, n + 1, tune.cell_names().index(cell), step))
                    e.run(0.2)
            e.analog[AIR], e.analog[PLATE] = 800, OPEN
        for k in range(3):
            if arg == "driving":
                e.crank((2400, 4200, 5600)[k])
            else:
                hold(e)
                for data in requests(image, 1)[k:k + 1]:
                    ask(e, data)
            tr.run(e, 1.6)
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    if tr.strays:
        bad.append("written outside our cells: "
                   + ", ".join(f"{a:04X} (from {o:05X})" for a, o in sorted(tr.strays.items())[:8]))
    if tr.clash:
        bad.append("a handler changed a register our code was using: "
                   + ", ".join(f"{r:02X} (at {o:05X})" for r, o in sorted(tr.clash.items())[:8]))
    if tr.deep < stack_floor():
        bad.append(f"the stack down to {tr.deep:04X}")
    return not bad, "; ".join(bad) or (
        f"{len(tr.seen)} of our instructions run, an interrupt behind {len(tr.pushed)} of them; "
        f"nothing written outside our cells, no register of ours changed under it, the stack down "
        f"to {tr.deep:04X} of {STACK[0]:04X}-{STACK[1] - 1:04X}")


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
    return out


def trims(image):
    """Whether the image trims the idle's bytes itself: the trim's code at
    `-tel8`'s place or at the later `-tel9`'s (`m59tel.TRIM9`)."""
    return any(image.own[a] and image.own[a + 1] for a in (t.TRIM, t.TRIM9))


def tunes(image):
    return image.own[tune.CODE] and image.own[tune.CODE + 1]


def asked(image, before, arg):
    """Good requests taken, bad ones not, a SAVE kept over the key; the
    engine stopped."""
    if not image.sends:
        return True, "the image takes none"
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
        tuned("the tuning at the start", bytes(8), "DEFAULT", {})
        tuned("a CELL", tune.request(tune.OP_CELL, 9, 1, -1), "TEMP", {1: -1})
        tuned("two steps at once", tune.request(tune.OP_CELL, 10, 1, -3), "TEMP", {1: -1}, True)
        x = bytearray(tune.request(tune.OP_CELL, 11, 2, -1))
        x[7] ^= 0x80
        ask(e, x)
        tuned("a CELL with a wrong CRC", x, "TEMP", {1: -1}, True)
        tuned("a KEEP", tune.request(tune.OP_KEEP, 12), "KEPT", {1: -1})
        e = engine(image.img, kept=e.ram(), wait=0.05)
        tuned("the next start after a KEEP", bytes(8), "KEPT", {1: -1})
    return not bad, "; ".join(bad) or ("the good ones taken, one out of range, one with a wrong CRC and one a "
                                       "byte short not; a SAVE" + (" and a KEEP" if tunes(image) else "")
                                       + " there at the next start")


def record(e, image):
    return tune.read(bytes(e.m[tune.TUNE:tune.TUNE + tune.SIZE]), image.release)


def damaged(image, before, arg):
    """The kept RAM damaged a bit at a time between two starts: `arg` of 4."""
    if not image.sends:
        return True, "the image keeps nothing"
    own, saved = four_of(image), (128, 136, 132, 130)
    e = engine(image.img, wait=0.3, kept=image.kept)
    ask(e, t.request6(t.OP_SAVE, saved, 1))
    e.run(0.45)
    if tunes(image):
        ask(e, tune.request(tune.OP_CELL, 2, 1, -1))
        e.run(0.3)
        ask(e, tune.request(tune.OP_KEEP, 3))
        e.run(0.45)
    kept = e.ram()
    rnd = random.Random(1)
    base = t.KAM[0] - m59ecu.RAM[0]
    size = t.KAM[1] - t.KAM[0]
    used = [i for i in range(size) if kept[base + i]]
    flips = [(i, b) for i in used for b in range(8)] + [(i, rnd.randrange(8)) for i in range(size)
                                                       if i not in used]
    bad, seen = [], collections.Counter()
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
            if r["whole"] and cells not in ({}, {1: -1}):
                bad.append(f"bit {b} of {t.KAM[0] + i:04X}: the tuning {cells}")
        if e.resets:
            bad.append(f"bit {b} of {t.KAM[0] + i:04X}: a reset")
    return not bad, "; ".join(bad[:4]) or (f"{len(flips[arg::4])} starts, each with one bit of the kept RAM "
                                           f"turned: {dict(seen)}, the saved four or the image's, never others")


def cut(image, before, arg):
    """The ignition lost behind every write of a SAVE (0) or a KEEP (1)."""
    if not image.sends or (arg and not tunes(image)):
        return True, "nothing of the kind in the image"
    own, saved = four_of(image), (128, 136, 132, 130)
    e = engine(image.img, wait=0.3, kept=image.kept)
    if arg:
        ask(e, tune.request(tune.OP_CELL, 2, 1, -1))
        e.run(0.3)
    ask(e, tune.request(tune.OP_KEEP, 3) if arg else t.request6(t.OP_SAVE, saved, 1))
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
        if arg:
            r = record(e, image)
            cells = {j: v for j, v in enumerate(r["cells"]) if v}
            seen["with it" if cells else "without"] += 1
            if not r["whole"] or cells not in ({}, {1: -1}):
                bad.append(f"cut {i}: the tuning {r}")
        elif s:
            seen[s["source"]] += 1
    if len(shots) < 5:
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
    n = frames(e, e.time - 0.3)
    if any(not n[i] for i in FACTORY):
        bad.append("the factory's frames did not come back")
    if e.resets:
        bad.append(f"resets {e.resets[:2]}")
    return not bad, "; ".join(bad[:4]) or (f"{len(arg)} times off the bus and back, a bit of the status turned "
                                           f"meanwhile: 0x6B2 back each time, whole, the image's four fed")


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
    """The trim left to run a window and its step, the crank uneven."""
    if not image.sends or not trims(image):
        return True, "the image does not trim"
    own = four_of(image)
    e = engine(image.img, 1180)
    rough(e)
    hold(e)
    bad = []
    s = None
    for _ in range(9):
        e.run(4.0)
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
        if sorted(d) not in ([-1, 0, 0, 1], [-2, 0, 0, 2]) or (
                max(d) == 2 and image.release < m59bus.OWN_RELEASE):
            bad.append(f"the step {d}")
        if image.release >= m59bus.OWN_RELEASE:
            bad += says_own(e, e.time - 0.8, own)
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
                                       f"order, fed at once, there at the next start")


# ---- spark and injection beside the image before

#: engine speeds at which half a turn is whole milliseconds: the program
#: samples the air each millisecond, and at any other speed one sample more
#: or less in the half turn moves the load, the spark and the pulse about
#: with it, what the air mass meter reads at full throttle for the loads the
#: car has there (A6 80 to 110)
SPEEDS = {1000: 420, 1500: 550, 2000: 620, 2500: 660, 3000: 720, 3750: 780, 5000: 860, 6000: 880}
GRID = [(rpm, air, plate) for rpm, full in SPEEDS.items()
        for air, plate in ((120, SHUT), (250, SHUT), (250, HALF + 150), (full - 150, HALF), (full, OPEN))]
PARTS = 10
SPARK_LIMIT, FUEL_LIMIT = 0.5, 0.012    # deg, a part; the same image twice stays under 0.2 and 0.6 %


def outputs(e, rpm, air, plate):
    """The engine a second at one point (three with the plate shut: the
    overrun's cut waits 1.2), then eight tenths of a second of
    its outputs: each cylinder's spark by the coils (the crank's degrees
    from half a turn's start) and pulse, their means; the load A6, the
    intake air's byte (009A, 0.75 degC a unit from -48)."""
    if plate == SHUT and rpm >= 1500:                # a pedal let go was held before
        e.analog[AIR], e.analog[PLATE] = 300, HALF
        e.crank(rpm)
        e.run(0.6)
    e.analog[AIR], e.analog[PLATE] = air, plate
    e.drive(rpm / 40 if rpm >= 1500 else 0)     # 3rd gear, about
    e.crank(rpm)
    e.run(3.0 if plate == SHUT else 1.0)
    e.coils.clear()
    e.fuel = [[], [], [], []]
    e.run(0.8)
    spark, was = collections.defaultdict(list), None
    for _, v, a in e.coils:
        if was is not None and v & ~was & 3:
            spark[int((a + 60) % 720 // 180)].append(a % 180)
        was = v
    return (tuple(sum(s) / len(s) for _, s in sorted(spark.items())),
            tuple(e.pulses()), e.m[0xA6], e.m[0x9A])


def fired(img, points):
    """`outputs` at each of `points`."""
    e = engine(img, 1000)
    out = [outputs(e, *p) for p in points]
    if e.resets:
        raise m59ecu.Fault(f"resets {e.resets[:2]}")
    return out


def scatter(img, point, times=4):
    """One point read `times` times, the crank at another place to the
    program's millisecond each time: a tenth of a second at another speed
    moves it."""
    e = engine(img, 1000)
    outputs(e, *point)
    out = []
    for i in range(times):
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


def maps_step(old, new, point, x, y):
    """What the two images' own maps change at a point, by the ECU's
    lookups at the load and the intake air each of the readings `x` (of
    `old`) and `y` has: (degrees of spark, + earlier, all four alike; the
    injection's ratio for cylinders 1, 2, 3, 4, as `Ecu.pulses` has them). With the plate shut
    the spark is the released pedal's table's or the idle's, and the
    intake air's map alone may move it; with the fuel cut nothing may: the
    ECU then holds the spark at an angle of its own, neither map in it."""
    import cylfuel
    import sparkmap as s
    rpm, steps = point[0], [0, 0]
    for i, (img, r) in enumerate(((old, x), (new, y))):
        steps[i] = s.air_steps(s.air_grid(img), rpm, 0.75 * r[3] - 48)
        if point[2] != SHUT:
            steps[i] += math.floor(s.lookup(s.grid(img), rpm, r[2]) + 1e-9)
    if max(x[1]) == max(y[1]) == 0:
        steps = [0, 0]
    a, b = cylfuel.maps_of(old), cylfuel.maps_of(new)
    return ((steps[1] - steps[0]) * s.STEP_DEG,
            tuple(cylfuel.at(b[c], rpm, y[2]) / cylfuel.at(a[c], rpm, x[2]) for c in cylfuel.SHOWN))


def as_maps(old, new, point, x, y):
    """The reading `x` of `old` as `new`'s maps would have made it."""
    if len(x[0]) != 4:
        return x
    deg, fuel = maps_step(old, new, point, x, y)
    return (tuple(p - deg for p in x[0]), tuple(p * f for p, f in zip(x[1], fuel)), *x[2:])


def beside(image, before, arg):
    """Spark and injection against `before` at a part of the grid. Where
    the two stand apart, the point is run again with the crank at four
    places to the millisecond, for the image before scatters by itself
    there; a reading of the one has to meet one of the other. With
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
            deg, fuel = maps_step(img, image.img, point, x, y)
            said = [max(said[0], abs(deg)), max(said[1], *(abs(f - 1) for f in fuel))]
            x = as_maps(img, image.img, point, x, y)
        ds, df = apart(x, y)
        if df is None or abs(ds) > SPARK_LIMIT or abs(df) > FUEL_LIMIT:
            again += 1
            xs = [x] + scatter(img, point)
            ys = scatter(image.img, point)
            if by_maps:
                xs = [x] + [as_maps(img, image.img, point, a, y) for a in xs[1:]]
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
                                    f"{100 * said[1]:.1f} %)" if by_maps else "") + (f", {again} within the scatter of the image before" if again else ""))


def tuning(image, before, arg):
    """The correction asked for reaches the coils and the injectors, where
    it should and nowhere else."""
    if not image.sends or not tunes(image):
        return True, "the image has no tuning over CAN"
    points = [(3000, 850, OPEN), (2500, 450, HALF), (1500, 250, HALF + 150)]
    names = tune.cell_names()

    def run(cells):
        e = engine(image.img, 1000)
        n = 0
        for name, steps in cells:
            for _ in range(abs(steps)):
                n += 1
                ask(e, tune.request(tune.OP_CELL, n, names.index(name),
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


PASS_LIMIT = 0.8                    # ms a pass may take over the original's


def in_time(image, before, rpm):
    """At the car's own pace, where a pass no longer fits its 10 ms: how
    long it takes beside the original's (0x280 opens each)."""
    def period(img):
        e = engine(img, 1000)
        e.drive(rpm / 40)
        e.analog[AIR], e.analog[PLATE] = 880, OPEN
        for r in list(range(1500, rpm, 750)) + [rpm]:
            e.crank(r)
            e.run(0.1)
        e.pace()
        e.run(0.4)
        since = e.time
        e.run(2.0)
        at = [a for a, i, _ in e.sent if i == 0x280 and a >= since]
        return 1000 * (at[-1] - at[0]) / (len(at) - 1), len(own_reset(e))
    (was, _), (now, resets) = period(image.orig), period(image.img)
    return not resets and now <= was + PASS_LIMIT, (
        f"a pass {now:.2f} ms at {rpm:,} rpm, the original's {was:.2f}; {resets} resets")


def upshift(image, before, phases):
    """An upshift at the car's own pace: full throttle at 6,000 rpm, the
    plate shut for 0.4 s, full throttle again at 4,600 -- by the moment it
    comes at in the slow loop, how long the load stood cut to an old cap."""
    def held(img):
        e = engine(img, 1000)
        e.held[0xC00F] = e.m[0xC00F] = 124          # the altitude factor learnt, 0.97
        e.wslow[0xC0] = 1

        def at(plate, air, rpm):
            e.analog[PLATE], e.analog[AIR], e.rpm = plate, air, rpm
        e.drive(150)
        for r in range(1500, 6001, 500):
            at(OPEN, 880, r)
            e.run(0.1)
        e.pace()
        e.run(1.2)
        was, out = e.save(), []
        for phase in phases:
            e.back(was)
            at(OPEN, 880, 6000)
            e.run(phase)
            for k in range(40):
                at(SHUT, 200, 6000 - 10 * k)
                e.run(0.01)
            n = 0
            for _ in range(90):
                at(OPEN, 930, 4600)
                e.run(0.01)
                n += e.m[0xA6] >= (e.m[0xCA92] | e.m[0xCA93] << 8) / 100 - 1.5
            out.append((n / 100, e.m[0xA6]))
        return out, len(own_reset(e))
    now, resets = held(image.img)
    words = f"the load cut to an old cap for {', '.join(f'{x:.2f}' for x, _ in now)} s, {now[-1][1]} at the end"
    ok = not resets and all(a > 130 for _, a in now)
    if before is not None:
        was, _ = held(before[0])
        words += f"; the image before {', '.join(f'{x:.2f}' for x, _ in was)} s"
        ok = ok and not (max(x for x, _ in now) > 0.15 and max(x for x, _ in was) <= 0.15)
    return ok, words


CHECKS = ([("start, the RAM all 00", start, 0x00), ("start, the RAM all FF", start, 0xFF)]
          + [(f"start, the RAM noise {i}", start, 1000 + i) for i in (1, 2, 3)]
          + [("speeds, a light load", sweep, (200, HALF)), ("speeds, full throttle", sweep, (900, OPEN)),
             ("interrupts, before the start", traced, "stopped"),
             ("interrupts, at the idle", traced, "idle"),
             ("interrupts, driving", traced, "driving"),
             ("requests", asked, None)]
          + [(f"kept RAM damaged {i + 1}/4", damaged, i) for i in range(4)]
          + [("a SAVE cut off", cut, 0), ("a KEEP cut off", cut, 1)]
          + [(f"off the bus {i + 1}/4", bus, [None] + list(range(i, 64, 4))) for i in range(4)]
          + [("the trim's step", trimmed, None)]
          + [(f"spark and fuel beside {i + 1}/{PARTS}", beside, i) for i in range(PARTS)]
          + [("the tuning at the outputs", tuning, None)]
          + [(f"a pass in time at {r:,} rpm, the car's pace", in_time, r) for r in (5250, 6150)]
          + [("an upshift 1/2, the car's pace", upshift, (0, 0.25)), ("an upshift 2/2, the car's pace", upshift, (0.5, 0.75))])
#: the slowest first, so that four processors end together
SLOW = (trimmed, traced, beside, upshift, damaged, tuning, in_time, bus)


def one(args):
    name, img, orig, before, kept = args
    f, arg = next((f, a) for n, f, a in CHECKS if n == name)
    began = time.time()
    try:
        image = Image(img, orig)
        image.kept = kept
        ok, words = f(image, before, arg)
    except (m59ecu.Fault, m59ecu.Reset) as x:
        ok, words = False, f"stopped: {x}"
    return name, bool(ok), words, time.time() - began


def judge(img, orig, before=None, changes=(), only=None, jobs=None, say=None):
    """Every check on `img`: [(name, passed, words)] in the list's order."""
    names = [n for n, _, _ in CHECKS if not only or any(o in n for o in only)]
    order = {n: i for i, (n, _, _) in enumerate(CHECKS)}
    fun = {n: f for n, f, _ in CHECKS}
    todo = sorted(names, key=lambda n: SLOW.index(fun[n]) if fun[n] in SLOW else 99)
    try:
        kept = settle(img)
    except m96cpu.Fault as e:                    # it does not get through a start
        return [(n, False, f"the processor stopped before the checks: {e}") for n in sorted(names, key=order.get)]
    work = [(n, img, orig, (before, tuple(changes)) if before is not None else None, kept) for n in todo]
    out = []
    with multiprocessing.Pool(jobs or min(4, os.cpu_count() or 1)) as pool:
        for name, ok, words, took in pool.imap_unordered(one, work):
            out.append((name, ok, words))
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
    ap.add_argument("--recipe", help="the image's recipe, for the verdict's record")
    ap.add_argument("--only", action="append", help="checks with this in their name; never stored")
    ap.add_argument("--write", action="store_true", help="store the verdict")
    ap.add_argument("--verdict", metavar="SHA256")
    a = ap.parse_args(argv)
    if a.verdict:
        v = verdicts().get(a.verdict)
        print(json.dumps(v, indent=1) if v else "none stored")
        why = refusal(a.verdict)
        print(f"REFUSED: {why}" if why else "may be written")
        return 1 if why else 0
    if not a.image or not a.orig:
        ap.error("IMAGE and ORIG")
    if a.write and a.only:
        ap.error("a verdict is of every check: no --only with --write")
    read = lambda p: open(p, "rb").read()  # noqa: E731
    img, orig = read(a.image), read(a.orig)
    if hashlib.sha256(orig).hexdigest() != ORIGINAL_SHA256:
        sys.exit("ORIG is not the original image (SHA-256 differs)")
    before = read(a.before) if a.before else None
    if "maps" in a.changes and a.changes != ["maps"]:
        ap.error("--changes maps stands alone")
    changes = a.changes if a.changes == ["maps"] else [tuple(int(x) for x in c.split("-")) for c in a.changes]
    sha = hashlib.sha256(img).hexdigest()
    print(f"{a.image}  {sha}")
    began = time.time()
    got = judge(img, orig, before, changes, a.only, say=lambda s: print(s, flush=True))
    ok = all(p for _, p, _ in got)
    print(f"{'PASSED' if ok else 'NOT PASSED'}: {sum(p for _, p, _ in got)} of {len(got)} checks, "
          f"{time.time() - began:.0f} s")
    if a.write:
        all_ = verdicts()
        all_[sha] = {"format": FORMAT, "passed": ok, "date": datetime.date.today().strftime("%d/%m/%Y"),
                     "recipe": a.recipe, "before": before and hashlib.sha256(before).hexdigest(),
                     "changes": a.changes,
                     "checks": [{"check": n, "passed": p, "words": w} for n, p, w in got]}
        with open(VERDICTS, "w", encoding="utf-8") as f:
            json.dump(all_, f, indent=1)
            f.write("\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
