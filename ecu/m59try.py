#!/usr/bin/env python3
"""The idle's settings, and two of them tried against each other in one
stop (`...-tel9` from release 12 on; ecu/README.md, *The idle's settings,
tried against each other*): one byte that says how the idle is run, the
code that runs it so, the order of blocks that sets one against the
other, and the same rules in Python.

    python3 ecu/m59try.py              # the code's sizes, the desk's checks
    python3 ecu/m59try.py --listing    # and the code as m96dis.py reads it back
    python3 ecu/m59try.py --image ORIG # and its places in the original image

**The setting, one byte, 0 = as release 11 runs the idle** (which of them an
image runs where none is kept is one byte of its flash, `OWN`, out of its
recipe's `stands`):

* bits 1-0 the last tooth in the timed spark: 0 none, else `GAINS` --
  microseconds for every quarter of a rpm that the last tooth before the
  mark is quicker or slower than the half turn the stabiliser's time was
  made of, the wheel's own error of that tooth (`WHEEL`) taken off, held
  to `REACH`, and nothing from `TOP` up;
* bit 2 the stabiliser's three curves halved round 128 -- without bit 6;
* bits 5-3 the end of the injection `TEETH` teeth of the wheel earlier,
  standing at the idle alone;
* bit 6, from release 13 (`RICH_FROM`; to release 12 nought, a request
  with it refused): the lambda controller takes the front probe for rich
  from a higher voltage, standing at the idle alone -- `RICH_AT`, 500 mV
  without bit 2 and 550 with it, for the image's own 435; the curves are
  then not halved;
* bit 7 nought: a request with it is refused.

**The order**: a request TRY names two settings A and B, a block's length
and how many blocks; the ECU goes through them by itself, block n with A
where n has an even number of ones in binary, B where odd (`turn()`: A B
B A B A A B ...), and back to the kept setting when it is through, on a
request, or as soon as the car no longer stands at the idle with the
pedal let go. STAND keeps one setting for every later start. Both are
operations of the tuning's requests (`m59tune.py`), taken where those
are. 0x6B6 says which setting is in force, whether an order runs, in
which block, and what is left of it (`frames.md`).

**A stroke the coil has no time for is the ECU's own.** At a very low supply
the charge wants more time than the last tooth would leave between the mark
and the spark (under some 7.5 V at an idle): the law then leaves that stroke
as release 11 fires it. The ECU's own code reckons the charge's beginning
there by its own time (0x0F426) and with another would have it before the
mark: the channel armed for a moment gone by, the coil left charging, the
spark lost.

**The cells.** The setting in force, with the order's bit on top, its
complement, and the block's number are three bytes of message object 10,
which is never a valid object (its second and third arbitration bytes
and its configuration, of which the upper six bits hold what is
written); the boot sets them, whatever the kept window holds. A pair
that does not fit is nought, and mended within a pass. The order's own
figures, with a check over them and the block's number, are seven bytes
of the kept window, nought but while an order runs; a check that does
not fit ends the order. The kept setting and its check are the two bytes
behind the tuning's kept copy, which releases 10 and 11 leave alone: the
way back to them stays open. **A 0 that is kept is not nothing kept**: the
kept byte has `IS_KEPT` on it, so a 0 asked for stands against an image that
runs another by itself. A pair that does not fit is gone, the image's own
in force, and its check says so at every key until the next STAND.

Holds no ECU code but this project's own. Standard library only.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59tel as t   # noqa: E402
import m96dis        # noqa: E402
from m96asm import Asm  # noqa: E402

# ---- the setting
GAINS = (0, 12, 8, 16)            # us a quarter rpm, by the setting's bits 1-0: 48 us
#                                   (0.23 degCA) a rpm, 32 and 64
HALF = 0x04                       # the curves halved -- where `RICH` is not set
TEETH = (0, 3, 5, 10, 15, 20, 30, 40)     # of 6 degCA, by bits 5-3
RICH = 0x40                       # the front probe's threshold raised (release 13 on), and
RICH_AT = (138, 148)              # the byte it is compared with then: without bit 2, with it
#                                   (5 mV a count over 38: 500 and 550 mV)
RICH_OWN = 125                    # the image's own, 435 mV (0x71A9), in the original and every
#                                   image built from it: compared everywhere else, and by itself
RICH_FROM = 13                    # the first release whose code knows `RICH`
MOST = 128                        # settings: 0 to 127 (to release 12 `MOST_12`)
MOST_12 = 64
WHEEL = (95, -16)                 # quarters of a rpm by which the wheel itself makes the last
#                                   tooth quicker than the half turn: at places 0 and 2 of
#                                   the firing order -- cylinders 1 and 4, the first whole
#                                   tooth behind the wheel's gap -- and at 1 and 3, cylinders
#                                   3 and 2. This car's own (36 warm stops: README): read anew
#                                   after any work on the crank's sensor or its sender wheel
REACH = 80                        # quarters of a rpm, either way: 20 rpm, 0.96 ms at 48 us
TOP = 0x1000                      # the half turn's speed the tooth is left out from: 1,024 rpm.
#                                   (The wheel's error is a share of the speed; `WHEEL` is it
#                                   at the idle, and at 1,250 rpm 5 degCA wrong at 1 and 4)
SPEED_OF = 4_000_000              # over a tooth's period in us: its speed, quarters of a rpm
#: The stabiliser's own two curves (0x0A9D5, 0x0A9E3; README, *The idle's
#: spark is fired by time*): tens of rpm from the target, 128 = 1.0.
OVER = ((0, 128), (1, 130), (2, 133), (4, 137), (8, 141), (16, 143))
UNDER = ((0, 128), (1, 125), (2, 122), (4, 119), (8, 115), (16, 108))

# ---- the cells
NOW, NOW2 = t.OBJ + 0x13, t.OBJ + 0x14    # E8A3, E8A4: the setting in force, its complement;
RUNS = 0x80                       # NOW's bit 7: an order runs
#                                   (E8A5, behind them, has three bits that need not hold
#                                   what is written: not used)
BLOCK = t.OBJ + 0x16              # E8A6: 4 x the order's block, from 0 -- or 4 x why the last
#                                   one ended:
ENDS = ("no order since the key", "the order went through", "stopped on request",
        "the car left the standing idle", "a cell of the setting or of the order was not whole")
THROUGH, ASKED, GONE, LOST = 1, 2, 3, 4
KEPT, KEPT2 = 0xC74E, 0xC74F      # the kept setting with `IS_KEPT` on it; its check (`check()`).
#                                   Two noughts: nothing kept; nought and `LOST`: one was, and
#                                   was found damaged
IS_KEPT = 0x80
CELLS = (0xC750, 0xC757)          # the order's own: nought but while one runs
SET_A, SET_B, LENGTH, BLOCKS = (CELLS[0] + i for i in range(4))
LEFT = CELLS[0] + 4               # a word: the passes left in this block, never more than its length
SUM = CELLS[0] + 6                # the four and the block's number put together (`total()`)
MEND = 0xFF                       # bank 9's part called for a pair that does not fit

# ---- the requests: `m59tune.request(op, number, ...)`
OP_TRY, OP_STAND = 0x74, 0x75     # A, B, the length, the blocks (all nought: stop); a setting
OP_RESTORE = 0x76                 # four noughts behind it: the kept setting dropped, the image's
#                                   own in force at once and at every later start -- whatever
#                                   that is, so that who asks need not know it (the owner,
#                                   26/12/2026: the converter not rebuilt for an image's new
#                                   default), as the fuel's RESTORE gives the image's own four
RESTORE_FROM = 13                 # the first release whose code takes it; to 12 refused
UNIT = 256                        # passes a unit of the length: 2.56 s
MOST_BLOCKS = 64                  # an even number, 2 to this
IDLE_LEAST = 10                   # the engine speed's units (400 rpm): under it no idle
PEDAL = (0x88, 1)                 # register, bit: the throttle closed (the stabiliser's own test)
STARTING = (0x88, 2)              # the engine being started

# ---- the places
DATA = 0x06C90                    # the common area, behind the tuning's sets
DATA_END = 0x06CA0
GAINS_AT, WHEEL_AT, TEETH_AT = DATA, DATA + 4, DATA + 8
TRAMP9 = 0x06CA0                  # behind it, before `m59tel.TEL6_DATA`: the way into bank 9
OWN = 0x06CBD                     # behind that: the image's own setting, in force where none is
#                                   kept (the recipe's `stands`; 0 where that names none and
#                                   the byte stays erased)
TOOTH = 0x0FCB0                   # bank 3, behind the ECU's own code
INJECT = 0x13D30                  # bank 4, the same
LAW = 0x22870                     # bank 8, before `m59tel.SEL`
ORDER = 0x25A40                   # bank 9, behind the ECU's own code
RICH_STUB = 0x06CED               # the common area's last 19 bytes, behind `m59tel.TRAMP`
RICH_CALL = 0x01                  # what bank 9's part is called for from there: no request's
#                                   operation, not `MEND`, no setting with an order running
# -- and, from version 5 of the code (release 14), for three things that are not the
# idle's settings' but want bank 9's room (bank 8 has none):
PAGE_CALL = 0x02                  # 0x6B6's fault page, the freeze frames behind the records
SUMS_CALL = 0x03                  # the trim's window before an evaluation is added: begun,
#                                   or held to its check and thrown away where it does not fit
SEAL_CALL = 0x04                  # and after it: the count on, the check made anew
CHECK_FROM = 14                   # the first release with them, and with the trim's window
#                                   dropped where a request changes the idle's setting
# -- and, from version 6 (release 16), each cylinder's own spark (`m59tune.emit_cyl`):
CYL_CALL = 0x05                   # the ECU's four bytes written, once a pass -- from the
#                                   tuning's `step`, while one of the four cells is not nought
# -- and, from version 9 as it was built anew (release 19; was C82), the crank's teeth on the
# overrun's fuel cut:
TEETH_CALL = 0x06                 # once a pass while the cut stands, from the tuning's `step`
# -- and, from version 10 (release 20; was C85), the camshaft's place against the crank: a
# fault of our own for a belt that has jumped. Called where the ECU's own diagnosis of a
# camshaft adjuster, which this calibration leaves out, takes that entry's fault back every
# 80 ms (0x1CF54), in the place of that
BELT_CALL = 0x07
BELT_HOOK, BELT_OLD = 0x1CF54, bytes.fromhex("A15600E0EFA666")   # LD E0,#0056; LCALL 03601
# -- and, from version 11 (release 21; was C91), the dashpot's pace at a release of the pedal:
# the share of what is left of the idle positioner's way that the ECU takes every 20 ms
# (README, *The dashpot*), looked up at 0x206AB, and where the tuning's cell asks for it the
# smaller of that and the factory's own curve cut by a third or a half. **Worked out, no table
# of ours**: a read of data from 0xC000 up is the RAM's, whatever bank the latch names, so a
# curve would want the common area, which has no room left
PACE_CALL = 0x08
PACE_HOOK, PACE_OLD = 0x206AB, bytes.fromhex("EF9975")           # LCALL 03C47
PACE_LOOKUP, PACE_LOOKUP_AT = 0x3C47, 0x3C4D     # the ECU's: a curve by its slot; by its address (E0)
PACE_STUB = 0x06C68               # the common area, behind the tuning's sets: 24 bytes
PACE_CURVE = 0xB036               # the factory's, with the A/C off
PACE_FADE, PACE_TO = 75, 100      # 3,000 rpm, to where the cut is whole, and 4,000, where it is gone
PACE_AXIS = bytes((0xA4, 6, 13, 12, 25, 25, 25, 131))    # the factory curves' own: engine speed, 1,000 /
#                                   1,520 / 2,000 / 3,000 / 4,000 / 5,000 rpm
PACE_OWN = (12, 14, 16, 22, 28, 34)              # the factory's (0xB036, 0xB044), of 256 every 20 ms
PACE_AC = (5, 8, 13, 22, 28, 34)                 # with the A/C on (0xB052, 0xB060)
PACE_CUTS = (0, 85, 128)          # of 256, by the step: a third less is one and a half times as slow --
#                                   8 / 9 / 11 / 15 to 3,000 rpm --, a half twice: 6 / 7 / 8 / 11
FILE, HEAL = 0x33A0, 0x3601       # the ECU's own: a fault filed (E0 the entry, E5 its kind), taken back


def fault_tables():
    """{the place: (the original's bytes, ours)}: the entry `m59tel.BELT_ENTRY`
    made a fault's own in the ECU's tables, as the crank sender's P0321 has
    it -- confirmed at its first filing, the lamp at once --, its code in
    both readers' tables and a number of its own in the one the last filed
    is told by. To release 19 the entry has none (`FF00`): the filing
    routine turns back from it."""
    n = t.BELT_ENTRY
    code = bytes.fromhex(t.BELT_CODE[1:])
    code = code[:1] + code[1:] * 4
    old = bytes.fromhex("8423232323")
    return {0x7460 + 5 * n: (old, code), 0x79EE + 5 * n: (old, code),
            0x7681 + n: (b"\x0f", b"\x10"), 0x76EE + n: (b"\x00", b"\x44"),
            0x775B + n: (b"\x00", b"\x12"), 0x7386 + 2 * n: (b"\x00\xff", b"\x71\x00")}


def belt(place):
    """What the code says of an edge at `place` degCA: None in its place, else
    the kind of fault (`BELT_LATE`, `BELT_EARLY`)."""
    return (t.BELT_EARLY if place < t.BELT_LEAST else
            t.BELT_LATE if place > t.BELT_MOST else None)


#: -- and, from version 6, the lambda controller held at nought while the full-load flag
#: stands (README, *Who closes the loop, and when*; plan.md, *Release 16*, C71 B): the
#: update's own test of "the controller alive" (JBC FC,4,04C11, in the common area) goes
#: through a part that takes the full-load flag for "not alive" as well -- what the slow
#: loop's verdict says of it at its next turn, up to 1.2 s later, said at once
FULL_STUB = 0x06C80               # the common area, between the tuning's sets and `DATA`
FULL_HOOK, FULL_OLD = 0x04BF7, bytes.fromhex("34FC17")
FULL_ON = (0x4BFA, 0x4C11)        # the update goes on; the controller at nought, its states at rest
ALIVE = (0xFC, 4)                 # the update's copy of `C804`: bit 4, the controller alive
FULL_LOAD = (0x88, 0)             # register, bit: the full-load flag
#: the original's bytes where this part comes in
TOOTH_HOOK, TOOTH_OLD = 0x0F3E2, bytes.fromhex("4D0800F8F4")    # MULU F4,F8,#0008
TOOTH_ON = 0xF3FF                 # the logical address the law goes on at, past the limits
INJECT_HOOK, INJECT_OLD = 0x106C6, bytes.fromhex("328B1A")      # JBC 8B,2,106E3
INJECT_ON = (0xC6C9, 0xC6E3)      # bit set, bit clear
LAW_HOOK, LAW_OLD = 0x213D0, bytes.fromhex("B30146D3F9")        # LDB F9,D346
# ---- the knock control's decisions counted (version 9 of the code, release 19; was
# docs/proposals.md C83)
KNOCK = 0x0FD80                   # bank 3, behind `TOOTH`'s: the decision itself, with its counts
KNOCK_HOOK, KNOCK_BACK = 0x0F817, 0x0F829      # CMPB F5,F1 .. LDB FA,F5: the decision, 18 bytes
KNOCK_OLD = bytes.fromhex("98F1F5D9079B0196D2FAD1069180FCB0F5FA")
PUT = 0x228C8                     # bank 8, between `LAW`'s part and `m59tel.SEL`: a stored retard
PUT_HOOK, PUT_OLD = 0x2194E, bytes.fromhex("C7FDEFCDF2")   # put back, STB F2,CDEF[FC]
HALF_HOOK, HALF_OLD = 0x2146C, bytes.fromhex("B3011D00FB")      # LDB FB,001D
#: the lambda controller's compare of the front probe's byte with its threshold, in
#: the common area (README, *The update*): CMPB F0,04A9[24], and the JC behind it
RICH_HOOK, RICH_OLD = 0x04C71, bytes.fromhex("9B25A904F0")
RICH_BASE, RICH_CELL = 0x24, 0x71A9      # the register that holds 0x6D00; the threshold's cell
FLAGS = 0xD346                    # the stabiliser's flags: bits 0-4 the ECU's, 5-7 nobody's
CEE0, CA8E = 0xCEE0, 0xCA8E       # its time after the mark; the half turn's mean speed before
CEDE = 0xCEDE                     # the coil's charge, us
#: The mark's own edge and the one before it, us, as the mark's interrupt
#: copies them (0x016B1, 0x018A2) before the ring goes on behind them: the
#: tooth before the mark. The ECU's F8, the ring's two newest, is that
#: tooth only while the interrupt gets there before the next edge -- at
#: the car's pace not above 1,100 rpm, and at the idle with 0.15 ms in hand.
EDGE, EDGE_BEFORE = 0x0448, 0x0446
#: -- and the repair, which is always on: the coil's interrupt where the
#: charge begins behind the eighth tooth (README, *A hole in the coils'
#: interrupt*)
RACE, RACE_OLD = 0x028A9, bytes.fromhex(
    "FAEC71EF8BA14000F0C301641FF0A3019A1FF0650600F0C301661FF0B102C3F5F0")
RACE_NEW = bytes.fromhex(
    "EC71EF8BAD40F0A1641FF4C2F5F071F709A3F434F0650600F0C2F4F0B102C3F5F0")


# ------------------------------------------------------------ the rules

def millivolts(byte):
    """The front probe's byte (`C816`) in mV, as 033.2 shows it."""
    return 5 * (byte - 38)


RICH_MV = tuple(millivolts(b) for b in RICH_AT)


def most(release=None):
    """One past the highest setting an image of `release` takes: bit 6
    from `RICH_FROM` on (None: the code as it stands here)."""
    return MOST if release is None or release >= RICH_FROM else MOST_12


def setting(gain=0, half=False, teeth=0, rich=0):
    """The byte for a gain in us a rpm (0, 32, 48, 64), the curves halved
    or not, the injection's teeth, and the voltage the front probe is
    rich from at the idle (0: the image's own; one of `RICH_MV`, and then
    not `half`)."""
    if gain not in [4 * g for g in GAINS] or teeth not in TEETH:
        raise ValueError(f"a gain is one of {sorted(4 * g for g in GAINS)} us a rpm, "
                         f"the teeth one of {', '.join(map(str, TEETH))}")
    if rich and rich not in RICH_MV:
        raise ValueError(f"the probe's threshold is one of {', '.join(map(str, RICH_MV))} mV")
    if rich and half:
        raise ValueError("`half` and a threshold of the probe's share a bit: one or the other")
    return (GAINS.index(gain // 4) | (HALF if half else 0) | TEETH.index(teeth) << 3
            | (RICH | (HALF if rich == RICH_MV[1] else 0) if rich else 0))


def fields(s):
    """(gain in us a rpm, the curves halved, the injection's teeth);
    `rich()` has the fourth."""
    if not 0 <= s < MOST:
        raise ValueError(f"a setting is 0 to {MOST - 1}")
    return 4 * GAINS[s & 3], bool(s & HALF) and not s & RICH, TEETH[s >> 3 & 7]


def rich(s):
    """The voltage the front probe is taken for rich from with setting
    `s`, standing at the idle, mV: 0 the image's own."""
    return RICH_MV[bool(s & HALF)] if s & RICH else 0


def threshold(s, idle=True, whole=True, own=RICH_OWN):
    """The byte the lambda controller compares the front probe's with
    (`RICH_HOOK`): `RICH_AT`'s with `RICH` in the setting, the car
    standing at the idle with the pedal let go and the engine started
    (`idle`) and the setting's pair whole; the image's own else."""
    return RICH_AT[bool(s & HALF)] if s & RICH and idle and whole else own


def words(s):
    """A setting as the tools write it: "0", "tooth48", "tooth48+half",
    "early10", "tooth48+early30+rich550" ..."""
    if s >= MOST:
        return f"{s} (no setting)"
    g, half, teeth = fields(s)
    out = ([f"tooth{g}"] if g else []) + (["half"] if half else []) \
        + ([f"early{teeth}"] if teeth else []) + ([f"rich{rich(s)}"] if rich(s) else [])
    return "+".join(out) or "0"


def parse(text):
    """`words()` read back; "tooth" alone is the middle gain."""
    gain, half, teeth, mv = 0, False, 0, 0
    for part in text.strip().lower().split("+"):
        if part == "0":
            continue
        name = part.rstrip("0123456789")
        n = part[len(name):]
        if name == "tooth" and not gain:
            gain = int(n or 48)
        elif part == "half" and not half:
            half = True
        elif name == "early" and n and not teeth:
            teeth = int(n)
        elif name == "rich" and n and not mv:
            mv = int(n)
        else:
            raise ValueError(f"{text!r} is no setting: 0, or of tooth32, tooth48, tooth64, "
                             f"half, early{'|'.join(map(str, TEETH[1:]))}, "
                             f"rich{'|'.join(map(str, RICH_MV))}, joined by +")
    return setting(gain, half, teeth, mv)


def kept_words(s):
    """The kept setting as `read()` has it, in words."""
    return "nothing, the image's own" if s is None else words(s)


def turn(n):
    """Whether block `n` has B: n's ones in binary counted, odd or even."""
    return bin(n).count("1") & 1


def check(b, release):
    """The byte kept behind the kept one, `b` (`IS_KEPT` and the setting)."""
    return (b ^ 0xFF ^ release) & 0xFF


def pair(s, release):
    """The two bytes a setting is kept as."""
    return s | IS_KEPT, check(s | IS_KEPT, release)


def total(a, b, length, blocks, block):
    """The byte kept behind a running order's figures, made anew with
    every block: no single bit of the five or of itself can turn unseen."""
    return a ^ b ^ length ^ blocks ^ block ^ 0xFF


def timed(before, spark, target, half=False):
    """The stabiliser's own time after the mark, us (`CEE0`): the half
    turn's mean speed one mark before in quarters of a rpm, the spark's
    byte (`7E`), the idle speed asked for in tens of rpm (`5D`)."""
    tens = before // 40
    far, curve = abs(target - tens), OVER if tens >= target else UNDER
    factor = curve[-1][1]
    for (x0, y0), (x1, y1) in zip(curve, curve[1:]):
        if far < x1:
            factor = y0 + (y1 - y0) * (far - x0) // (x1 - x0)
            break
    if half:
        factor = halved(factor)
    return (12500 // target * spark * factor >> 8) * 2


def tooth_term(gain, period, before, place):
    """The microseconds added to the timed spark: `gain` us a rpm, the
    period of the tooth before the mark in us, the half turn's mean speed
    one mark before in quarters of a rpm, the cylinder's place in the
    firing order."""
    if before >= TOP:
        return 0
    x = SPEED_OF // period - before - WHEEL[place & 1]
    return gain // 4 * min(max(x, -REACH), REACH)


def held(v, newest):
    """A time after the mark within the ECU's own limits, 8 and 14 teeth."""
    return min(max(v, 8 * newest), 14 * newest)


def moved(s, cee0, period, before, place, newest=None, charge=0):
    """The time the law sets, or None where the stroke is the ECU's own: no
    gain, `TOP` and over, or less time than the coil's charge wants."""
    if not fields(s)[0] or before >= TOP:
        return None
    v = held(cee0 + tooth_term(fields(s)[0], period, before, place), newest or period)
    return v if v >= charge else None


def fired(s, cee0, period, before, place, newest=None, charge=0):
    """The spark's time after the mark, us: the stabiliser's own with the
    setting's term, held to the ECU's own limits -- by the ring's newest
    tooth, `newest`, where it is not that one any more; the stabiliser's own
    alone where the law leaves the stroke (`moved()`)."""
    v = moved(s, cee0, period, before, place, newest, charge)
    return held(cee0, newest or period) if v is None else v


def halved(factor):
    """A curve's factor (128 = 1.0) as bit 2 has it."""
    return (factor >> 1) + 64


def ends(s, teeth, idle=True):
    """Where the injection ends, in teeth before the ECU's own mark (a
    word as `INJECT_HOOK` has it), with setting `s`; `idle`: the car
    stands at the idle with the pedal let go, the engine started."""
    more = fields(s)[2] if idle else 0
    if not more:
        return teeth
    v = teeth + more & 0xFFFF
    return v if v < 0x100 else 0xFF


class Order:
    """The order in Python, a pass at a time: what `NOW`, the block and
    the passes left are. `request()` as a frame taken, `step()` a pass."""

    def __init__(self, release, kept=(0, 0), own=0, most_of=None, restores=None):
        self.most = most_of or most(release)
        self.restores = release >= RESTORE_FROM if restores is None else restores
        self.release, self.kept, self.own = release, kept, own if own < self.most else 0
        self.now, self.runs, self.block, self.left = 0, False, 0, 0
        s, whole = self._kept()
        if not whole:
            self.kept = (0, LOST)
        self.now, self.block = s, 0 if whole else LOST

    def _kept(self):
        b, c = self.kept
        if not b and not c:
            return self.own, True
        whole = c == check(b, self.release) and IS_KEPT <= b < IS_KEPT + self.most
        return (b - IS_KEPT if whole else self.own), whole

    def end(self, why):
        self.runs, self.left, self.block = False, 0, why
        self.now = self._kept()[0]

    def _begin(self, n):
        self.runs, self.block = True, n
        self.now, self.left = self.two[turn(n)], self.length * UNIT

    def request(self, op, b2=0, b3=0, b4=0, b5=0, idle=True):
        """True taken, False refused. `idle`: the engine turning at its
        idle, the pedal let go."""
        if max(b2, b3) >= self.most or op not in (OP_TRY, OP_STAND, OP_RESTORE):
            return False
        if op == OP_RESTORE:
            if b2 or b3 or b4 or b5 or not self.restores:
                return False
            self.kept = (0, 0)               # a `LOST` behind a damaged one gone with it
            self.end(ASKED)
            return True
        if op == OP_STAND:
            if b3 or b4 or b5:
                return False
            self.kept = pair(b2, self.release)
            self.end(ASKED)
            return True
        if not b4 and not b5:
            if b2 or b3:
                return False
            self.end(ASKED)
            return True
        if not b4 or b5 & 1 or not 0 < b5 <= MOST_BLOCKS or not idle:
            return False
        self.two, self.length, self.blocks = (b2, b3), b4, b5
        self._begin(0)
        return True

    def step(self, idle=True):
        if not self.runs:
            return
        if not idle:
            self.end(GONE)
            return
        self.left -= 1
        if not self.left:
            if self.block + 1 >= self.blocks:
                self.end(THROUGH)
            else:
                self._begin(self.block + 1)

    def shown(self):
        """(`trial_now`, `trial_block`, `trial_left`, `trial_kept`), the
        four bytes 0x6B6 carries."""
        return (self.now | (RUNS if self.runs else 0), self.block << 2, self.left >> 8,
                self.kept[0])


def read(now, block=0, left=0, kept=0):
    """What the four bytes of 0x6B6 say (`frames.md`): the setting in force,
    whether an order runs, its block and the seconds left of it, or why the
    last one ended, and the setting kept, None with none."""
    runs, n = bool(now & RUNS), block >> 2
    return {"setting": now & MOST - 1, "runs": runs,
            "kept": kept - IS_KEPT if kept >= IS_KEPT else None,
            "block": n if runs else None,
            "left": left * UNIT / 100 if runs else None,
            "ended": None if runs else ENDS[n] if n < len(ENDS) else f"not known ({block})"}


def data_bytes():
    """The common area's part: the four gains, the wheel's two words, the
    eight counts of teeth."""
    return (bytes(GAINS) + b"".join((w & 0xFFFF).to_bytes(2, "little") for w in WHEEL)
            + bytes(TEETH))


# ------------------------------------------------------------- the code
F0, F1, F2, F4, F5, F6, F7 = 0xF0, 0xF1, 0xF2, 0xF4, 0xF5, 0xF6, 0xF7
E0, E2, E4, E5 = 0xE0, 0xE2, 0xE4, 0xE5
R1C = 0x1C                         # the lookup's answer in its high byte, 1D
F8, F9, FB = 0xF8, 0xF9, 0xFB
F3 = 0xF3
RICH_TEXT = f"CMPB {F0:02X},{RICH_CELL - 0x6D00:04X}[{RICH_BASE:02X}]"
PLACE = 0x3E                      # register: the cylinder's place in the firing order


def build_tooth():
    """Bank 3's part, called by the mark's interrupt in the place of its
    8 x F8 (`TOOTH_HOOK`; F8 the ring's newest tooth in us, F0-F7 its own
    scratch, F4 what it goes on with). No gain in the flags' bits 6-5, the
    engine at `TOP` and over, or a time shorter than the coil's charge: that
    product, and the ECU's own limits run on as they stand. Else the time of
    `moved()` in F4, and on past those limits, which stand here a second
    time."""
    a = Asm(m96dis.logical(TOOTH))
    a.ldb_mem(F0, FLAGS)                 # (F9 had them; F8's word has it now)
    a.shrb(F0, 5)
    a.andb_imm(F0, 0x03)
    a.je("off")
    a.ld_mem(F4, CA8E)
    a.cmpb_imm(F5, TOP >> 8)
    a.jnc("on")                          # a borrow: under it
    a.label("off")
    a.ld(F4, F8)
    a.shl(F4, 3)
    a.ret()
    a.label("on")
    a.ldbze(F6, F0)
    a.ldb_idx(F6, GAINS_AT, F6)          # the gain (F7 nought)
    a.ld_mem(F4, EDGE)
    a.ld_mem(F0, EDGE_BEFORE)
    a.sub(F4, F0)                        # the tooth before the mark, us
    a.ld_imm(F0, SPEED_OF & 0xFFFF)
    a.ld_imm(F2, SPEED_OF >> 16)
    a.divu(F0, F4)                       # its speed, quarters of a rpm
    a.ldbze(F2, PLACE)
    a.andb_imm(F2, 0x01)
    a.shl(F2, 1)
    a.ld_idx(F2, WHEEL_AT, F2)           # the wheel's own error of that tooth
    a.ld_mem(F4, CA8E)
    a.add(F2, F4)                        # and the half turn's the time was made of
    a.sub(F0, F2)
    a.jc("more")                         # no borrow: quicker
    a.cmp_imm(F0, -REACH & 0xFFFF)       # held to REACH either way
    a.jc("in")
    a.ld_imm(F0, -REACH & 0xFFFF)
    a.sjmp("in")
    a.label("more")
    a.cmp_imm(F0, REACH + 1)
    a.jnc("in")
    a.ld_imm(F0, REACH)
    a.label("in")
    a.mulu(F0, F6)                       # signed: its product's low word is right as well
    a.ld_mem(F4, CEE0)
    a.jbc(F1, 7, "later")
    a.add(F4, F0)
    a.jc("sum")                          # a carry: the difference is not under nought
    a.clr(F4)
    a.sjmp("sum")
    a.label("later")
    a.add(F4, F0)
    a.jnc("sum")
    a.ld_imm(F4, 0xFFFF)
    a.label("sum")
    a.ld(F0, F8)                         # not before 8 teeth
    a.shl(F0, 3)
    a.cmp(F4, F0)
    a.jc("late")                         # no borrow
    a.ld(F4, F0)
    a.label("late")
    a.shl(F0, 1)                         # nor behind 14
    a.sub(F0, F8)
    a.sub(F0, F8)
    a.cmp(F0, F4)
    a.jc("done")
    a.ld(F4, F0)
    a.label("done")
    a.ld_mem(F0, CEDE)                   # no time for the coil's charge: the ECU's own stroke
    a.cmp(F4, F0)
    a.jc("fits")                         # no borrow
    a.sjmp("off")
    a.label("fits")
    a.pop(F0)                            # past the ECU's own limits
    a.ljmp(TOOTH_ON)
    return a, a.finish()


def build_inject():
    """Bank 4's part, in the place of the jump at `INJECT_HOOK`: F0 (and
    F1) is where the injection ends, in teeth before a mark of its own;
    with teeth in the setting, the car standing at the idle with the
    pedal let go and the engine started, that many are added, held to
    255. Uses F4 and F5, which the ECU's code loads anew behind it."""
    a = Asm(m96dis.logical(INJECT))
    a.ldb_mem(F4, NOW)
    a.xorb_imm(F4, 0xFF)
    a.cmpb_mem(F4, NOW2)
    a.jne("out")                         # not whole: nought
    a.xorb_imm(F4, 0xFF)
    a.shrb(F4, 3)
    a.andb_imm(F4, 0x07)
    a.je("out")
    a.ldb_mem(F5, t.SPEED)
    a.cmpb_mem(F5, t.TRIM_DATA)
    a.jh("out")
    a.ldb(F5, t.X_REG)
    a.cmpb_mem(F5, t.TRIM_DATA + 1)
    a.jh("out")
    a.jbc(*PEDAL, "out")
    a.jbs(*STARTING, "out")
    a.clrb(F5)
    a.ldb_idx(F4, TEETH_AT, F4)
    a.add(F0, F4)
    a.cmpb_imm(F1, 0)
    a.je("out")
    a.ldbze_imm(F0, 0xFF)
    a.label("out")
    a.jbc(0x8B, 2, "clear")              # the ECU's own instruction
    a.ljmp(INJECT_ON[0])
    a.label("clear")
    a.ljmp(INJECT_ON[1])
    return a, a.finish()


#: **Cylinder 2's sound** (version 11; the owner, 1/1/2027): every knock decided at 2,000 to 3,000 rpm on
#: the drives from `120` to `168` was cylinder 2's, the plate at half or less where it was looked up, its
#: level at the most 1.18 of what it was held to and no less for a spark 9 degCA later -- the exhaust's resonance,
#: most likely. There, for that slot alone and with the throttle plate under `HUM_PLATE`, a knock has to pass a
#: quarter more. **By the plate itself and not by the full-load flag** (the audit's A037.1a): in the first hundred
#: seconds behind a start the flag stays down for up to ten seconds at a floored pedal under 4,200 rpm.
HUM_SLOT, HUM_RPM = 3, (50, 75)      # slot 3 is cylinder 2; register A4, 40 rpm a count: 2,000 to 3,039 rpm
HUM_PLATE = (0xB9, 120)              # the plate's register (003.3) and from where the ECU's own limit holds: 0.434 deg a
#                                      count, 52 deg; the sounds lay at 34 to 112, the full-load flag's own curve at 149 to 161
HUM_SHIFT = 2                        # what it is held to and a quarter of it


def hum_limit(slot, a4, plate, limit):
    """What the decision holds the window's level to, `limit` the ECU's own."""
    if slot != HUM_SLOT or plate >= HUM_PLATE[1] or not HUM_RPM[0] <= a4 <= HUM_RPM[1]:
        return limit
    return min(limit + (limit >> HUM_SHIFT), 0xFF)


def build_knock():
    """The knock control's decision with its counts (bank 3, entered by a
    jump from `KNOCK_HOOK` and left for `KNOCK_BACK`): the ECU's own
    eighteen bytes instruction for instruction -- the integral over the
    slot's reference times its threshold (F5 over F1), else the level
    over `D296` outright; a knock sets FC's bit 7 and takes F5 for FA --
    and beside them, **which of the two it was**, a byte each for the slot
    (E0 is twice it: `m59tel.K_COUNTS`), and **every ignition judged**, a
    word (`K_JUDGED`); and from version 10 **how loud a decided one was**:
    F5, and F1 it was held to, into `m59tel.HEARD_AT`'s ring with its
    number and its slot. FD and F0 are the scratch: the ECU loads both
    anew before it reads them (0x0F829, 0x0F844, 0x0F865). **From version 11
    a level over F1 is held to `hum_limit` first**: one of cylinder 2's
    that does not pass it is no knock and in no count, and goes on with
    F5 for FA, as a decided one does, so that the slot's reference does
    not learn it; the level outright counts as before. The counts turn over and are never set; nothing the
    ECU's own reads them."""
    E0, FA, FC, FD, F1, F5 = 0xE0, 0xFA, 0xFC, 0xFD, 0xF1, 0xF5
    a = Asm(m96dis.logical(KNOCK))
    a.cmpb(F5, F1)
    a.jh("k_over")
    a.cmpb_mem(FA, 0xD296)
    a.jh("k_level")
    a.sjmp("k_judged")
    a.label("k_over")
    a.cmpb_imm(E0, 2 * HUM_SLOT)
    a.jne("k_ref")
    a.cmpb_imm(*HUM_PLATE)
    a.jc("k_ref")
    a.cmpb_imm(0xA4, HUM_RPM[0])
    a.jnc("k_ref")
    a.cmpb_imm(0xA4, HUM_RPM[1])
    a.jh("k_ref")
    a.ldb(F0, F1)
    a.shrb(F0, HUM_SHIFT)
    a.addb(F1, F0)
    a.jnc("k_held")
    a.ldb_imm(F1, 0xFF)
    a.label("k_held")
    a.cmpb(F5, F1)
    a.jh("k_ref")
    a.cmpb_mem(FA, 0xD296)
    a.jh("k_level")
    a.ldb(FA, F5)
    a.sjmp("k_judged")
    a.label("k_level")
    a.ldb_idx(FD, t.K_COUNTS + 1, E0)
    a.incb(FD)
    a.stb_idx(FD, t.K_COUNTS + 1, E0)
    a.sjmp("k_knock")
    a.label("k_ref")
    a.ldb_idx(FD, t.K_COUNTS, E0)
    a.incb(FD)
    a.stb_idx(FD, t.K_COUNTS, E0)
    a.label("k_knock")
    a.push(E0)                           # version 10 (was C88): how loud it was, into the ring
    a.ldb_mem(FD, t.HEARD_N)
    a.incb(FD)                           # its number
    a.ldb(F0, FD)
    a.shlb(F0, 2)
    a.shrb(E0, 1)                        # the slot
    a.orb(F0, E0)
    a.ldbze(E0, FD)
    a.andb_imm(E0, t.HEARD_ROOM - 1)
    a.stb_idx(F0, t.HEARD_AT, E0)
    a.stb_idx(F5, t.HEARD_LOUD, E0)
    a.stb_idx(F1, t.HEARD_LIMIT, E0)
    a.stb_mem(FD, t.HEARD_N)             # last: a page never sees half of one
    a.pop(E0)
    a.orb_imm(FC, 0x80)
    a.ldb(FA, F5)
    a.label("k_judged")
    a.ldb_mem(FD, t.K_JUDGED)
    a.incb(FD)
    a.stb_mem(FD, t.K_JUDGED)
    a.jne("k_out")
    a.ldb_mem(FD, t.K_JUDGED + 1)
    a.incb(FD)
    a.stb_mem(FD, t.K_JUDGED + 1)
    a.label("k_out")
    a.ljmp(m96dis.logical(KNOCK_BACK))
    return a, a.finish()


def build_put():
    """A stored retard put back, counted (bank 8, called from `PUT_HOOK`
    in the place of the ECU's store of F2 at `CDEF` + FC): the store, and
    where the region is entered (FB's bit 5: the value goes into the slow
    retard as well) with a value that is not nought, the slot's count one
    up (`m59tel.K_PUT` + FE, the slot). F2 comes back as it went in."""
    FB, FC, FE = 0xFB, 0xFC, 0xFE
    a = Asm(m96dis.logical(PUT))
    a.stb_idx(F2, 0xCDEF, FC)
    a.jbc(FB, 5, "u_out")
    a.cmpb_imm(F2, 0)
    a.je("u_out")
    a.ldb_idx(F2, t.K_PUT, FE)
    a.incb(F2)
    a.stb_idx(F2, t.K_PUT, FE)
    a.ldb_idx(F2, 0xCDEF, FC)
    a.label("u_out")
    a.ret()
    return a, a.finish()


def build_law():
    """Bank 8's part. `bits`, in the place of the stabiliser's load of its
    flags (`LAW_HOOK`, every 20 ms): the flags with the setting's bits 2-0
    in their bits 7-5 -- bit 2 only without `RICH` --, which the routine
    stores with its own at its end -- so the spark's interrupt and the
    curves have the same setting.
    `half`, in the place of the curve's factor being fetched. `every`,
    once a pass from the tuning's: on into bank 9 while an order runs, or
    where the setting's pair does not fit."""
    a = Asm(m96dis.logical(LAW))
    a.label("bits")
    a.ldb_mem(F9, FLAGS)
    a.andb_imm(F9, 0x1F)
    a.ldb_mem(F8, NOW)
    a.xorb_imm(F8, 0xFF)
    a.cmpb_mem(F8, NOW2)
    a.jne("b_out")                       # not whole: nought
    a.xorb_imm(F8, 0xFF)
    a.jbc(F8, 6, "b_plain")              # with `RICH`, bit 2 is the threshold's: the curves
    a.andb_imm(F8, 0xFF ^ HALF)          # as they are
    a.label("b_plain")
    a.shlb(F8, 5)
    a.orb(F9, F8)
    a.label("b_out")
    a.ret()
    a.label("half")
    a.ldb(FB, 0x1D)                      # the lookup's answer, as the ECU takes it
    a.jbc(F9, 7, "h_out")
    a.shrb(FB, 1)
    a.subb_imm(FB, 0xC0)                 # plus 64
    a.label("h_out")
    a.ret()
    a.label("every")
    a.ldb_mem(F7, NOW)
    a.ldb_mem(F6, NOW2)
    a.xorb(F6, F7)
    a.cmpb_imm(F6, 0xFF)
    a.je("e_whole")
    a.ldb_imm(F7, MEND)
    a.label("e_whole")
    a.jbc(F7, 7, "h_out")
    a.lcall(TRAMP9)
    a.ret()
    return a, a.finish()


def build_full():
    """The common area's part the lambda controller's update goes
    through in the place of its test of "the controller alive"
    (`FULL_HOOK`): that test as it stood, and the full-load flag taken
    for "not alive" as well -- the controller's word at nought and its
    states at rest for as long as the flag stands, by the ECU's own
    instructions at `FULL_ON[1]`. No register used, no flag the update
    reads behind it changed."""
    a = Asm(m96dis.logical(FULL_STUB))
    a.jbc(*ALIVE, "f_rest")              # the ECU's own test
    a.jbs(*FULL_LOAD, "f_rest")
    a.ljmp(FULL_ON[0])
    a.label("f_rest")
    a.ljmp(FULL_ON[1])
    return a, a.finish()


def build_rich():
    """The common area's part, called in the place of the lambda
    controller's compare of the front probe's byte with its threshold
    (`RICH_HOOK`; F0 the byte, the carry what the jump behind it goes
    by): **that compare as it stood, unless the setting in force has
    `RICH`** -- then on to bank 9's part through `TRAMP9`, whose way
    back changes no flag, with `RICH_CALL`. Uses F7 -- and bank 9's part
    F1 and F6 --, which the controller loads anew before it reads them
    (0x04D38, 0x04BFA: README, *The update*)."""
    a = Asm(m96dis.logical(RICH_STUB))
    a.extern("tramp9", m96dis.logical(TRAMP9))
    a.ldb_mem(F7, NOW)
    a.jbs(F7, 6, "far")
    a._emit(RICH_TEXT, *RICH_OLD)        # the ECU's own instruction
    a.ret()
    a.label("far")
    a.ldb_imm(F7, RICH_CALL)
    a.sjmp("tramp9")
    return a, a.finish()


def pace_share(step, rpm, ac=False):
    """The share, of 256 every 20 ms, the code takes of what is left of the
    positioner's way at an engine speed (units of 40 rpm), by the pace's
    step: under `PACE_TO` the smaller of the factory's own -- its curve of
    the A/C with that on -- and its curve without the A/C cut by
    `PACE_CUTS`, the cut whole to `PACE_FADE` and gone at `PACE_TO`. Each
    lookup as the ECU does it: whole at its points, the way between them
    cut towards the point before."""
    at = (25, 38, 50, 75, 100, 125)

    def look(curve):
        if rpm <= at[0]:
            return curve[0]
        for k in range(1, len(at)):
            if rpm < at[k]:
                return curve[k - 1] + (curve[k] - curve[k - 1]) * (rpm - at[k - 1]) // (at[k] - at[k - 1])
        return curve[-1]
    own = look(PACE_AC if ac else PACE_OWN)
    if not step or rpm >= PACE_TO:
        return own
    cut = look(PACE_OWN) * PACE_CUTS[min(step, len(PACE_CUTS) - 1)]
    if rpm > PACE_FADE:
        cut = cut * (PACE_TO - rpm) // (PACE_TO - PACE_FADE)
    return min(own, look(PACE_OWN) * 256 - cut + 128 >> 8)


def build_pace():
    """The common area's part, called in the place of the dashpot's lookup
    of its share (`PACE_HOOK`; 1A the slot, the answer in 1D): **that
    lookup as it stood, and nothing more at 4,000 rpm and over or with the
    tuning's cell at nought**; else on to bank 9's part through `TRAMP9`
    with the cell in F5. Uses F5 to F7 beside the lookup's own registers:
    no path behind the dashpot reads them before it writes them."""
    import m59tune
    byte, high = divmod(m59tune.PACE_CELL, 2)
    assert not high
    a = Asm(m96dis.logical(PACE_STUB))
    a.extern("tramp9", m96dis.logical(TRAMP9))
    a.lcall(PACE_LOOKUP)                 # the ECU's own
    a.cmpb_imm(t.X_REG, PACE_TO)
    a.jc("p_out")                        # no borrow: 4,000 rpm and over
    a.ldb_mem(F5, m59tune.TUNE + m59tune.CELLS_AT + byte)
    a.andb_imm(F5, 0x0F)
    a.je("p_out")
    a.ldb_imm(F7, PACE_CALL)
    a.sjmp("tramp9")
    a.label("p_out")
    a.ret()
    return a, a.finish()


def build_tramp9():
    """The common area's way from bank 8 into bank 9 (`m59tel.build_tramp`'s
    shape): the latch read back and kept, bank 9 named, the call, the
    latch put back. F7 goes in; it comes out as it was, the stack holding
    it with F6, which is used; an answer comes in F5."""
    a = Asm(m96dis.logical(TRAMP9))
    a.ldb_mem(F6, t.LATCH + 1)
    a.push(F6)
    a.andb_imm(F6, 0xF0)
    a.orb_imm(F6, ORDER >> 14)
    a.stb_mem(F6, t.LATCH)
    a.lcall(m96dis.logical(ORDER))
    a.pop(F6)
    a.stb_mem(F6, t.LATCH)
    a.ret()
    return a, a.finish()


def build_order():
    """Bank 9's part, called through `TRAMP9` with F7 saying what for:
    bit 7 set (`NOW` itself) a pass of a running order, `MEND` a pair
    that does not fit, 0 the boot, `RICH_CALL` the lambda controller's
    compare of the front probe (`build_rich`; F0 the byte, the flags the
    answer, nothing else touched but F1, F6 and F7), else a request's
    operation -- its
    bytes in `REQ`, its frame, number, the standing car and the idle's
    speed judged by the tuning's code, the window ours; back with F5 0
    taken, 1 refused. Uses F0-F7."""
    import m59bus
    import m59tune
    a = Asm(m96dis.logical(ORDER))
    a.cmpb_imm(F7, RICH_CALL)
    a.jne("o_ours")
    a.jump("rich")                       # the probe's threshold: no order's business
    a.label("o_ours")
    a.cmpb_imm(F7, CYL_CALL)
    a.jne("o_rest")
    a.jbs(*t.CUT, "o_cyl")               # the cut away: the teeth's wait begins anew and no
    a.stb_mem(0x00, t.TE_WAIT)           # part of a segment is kept
    a.stb_mem(0x00, t.TE_STATE)
    a.label("o_cyl")
    a.jump("cyl")                        # each cylinder's own spark
    a.label("o_rest")
    a.cmpb_imm(F7, TEETH_CALL)
    a.jne("o_boot")
    a.jump("teeth")                      # the crank's teeth on the fuel cut
    a.label("o_boot")
    a.cmpb_imm(F7, BELT_CALL)
    a.jne("o_boot2")
    a.jump("belt")                       # the camshaft's place against the crank
    a.label("o_boot2")
    a.cmpb_imm(F7, PACE_CALL)
    a.jne("o_boot3")
    a.jump("pace")                       # the dashpot's pace
    a.label("o_boot3")
    a.cmpb_imm(F7, 0)
    a.je("boot")
    a.cmpb_imm(F7, CYL_CALL + 1)
    a.jc("o_asks")                       # no borrow: a request's operation, or a pass
    a.cmpb_imm(F7, PAGE_CALL)
    a.jne("o_sums")
    a.jump("page")
    a.label("o_sums")
    a.cmpb_imm(F7, SUMS_CALL)
    a.jne("o_seal")
    a.jump("sums")
    a.label("o_seal")
    a.jump("seal")
    a.label("o_asks")
    a.jbc(F7, 7, "a_ask")
    a.jump("pass")
    a.label("a_ask")
    a.jump("ask")
    # ---- the boot: the kept setting in force, no order
    a.label("boot")
    a.ld_imm(F2, t.TE_CELLS[0])           # the teeth's cells: nothing kept, all nought
    a.ldb_imm(F4, t.TE_CELLS[1] - t.TE_CELLS[0])
    a.label("b_teeth")
    a.stb_short(0x00, 0, F2)
    a.add_imm(F2, 1)
    a.djnz(F4, "b_teeth")
    a.stb_mem(0x00, t.T_THROWN)          # no window thrown away since
    a.ldb_mem(F7, t.OURS)
    a.cmpb_imm(F7, t.OURS_KEY)
    a.je("b_ours")
    a.clrb(F7)                           # something foreign in the window: not read, not
    a.stb_mem(F7, BLOCK)                 # written, nought in force
    a.sjmp("put")
    a.label("b_ours")
    a.call("kept")
    a.cmpb_imm(F5, 0)
    a.je("b_whole")
    a.stb_mem(0x00, KEPT)                # damaged, or another release's: gone, and said so at
    a.stb_mem(F5, KEPT2)                 # every key until the next STAND: `LOST` fits no nought
    a.label("b_whole")
    a.ldb(F7, F5)                        # 0 or LOST
    # ---- an order's end, F7 why: its cells nought, the kept setting in force
    a.label("end")
    a.shlb(F7, 2)
    a.stb_mem(F7, BLOCK)
    a.ldbze_imm(F0, CELLS[1] - CELLS[0])
    a.label("e_clear")
    a.stb_idx(0x00, CELLS[0] - 1, F0)
    a.djnz(F0, "e_clear")
    a.call("kept")
    a.label("put")                       # F7 into force
    a.stb_mem(F7, NOW)
    a.xorb_imm(F7, 0xFF)
    a.stb_mem(F7, NOW2)
    a.ret()
    # ---- the kept setting: F7, the image's own with none or one not whole; F5 0, or LOST
    #      for that
    a.label("kept")
    a.clrb(F5)
    a.ldb_mem(F7, KEPT)
    a.ldb(F6, F7)
    a.orb_mem(F6, KEPT2)
    a.je("k_own")                        # both nought: nothing kept
    a.ldb_mem(F6, t.TEL6_DATA + 2)       # the image's release
    a.xorb(F6, F7)
    a.xorb_imm(F6, 0xFF)
    a.cmpb_mem(F6, KEPT2)
    a.jne("k_bad")
    a.xorb_imm(F7, IS_KEPT)              # (over 63 without that bit)
    a.cmpb_imm(F7, MOST)
    a.jnc("k_out")                       # a borrow: a setting
    a.label("k_bad")
    a.ldb_imm(F5, LOST)
    a.label("k_own")
    a.ldb_mem(F7, OWN)
    a.cmpb_imm(F7, MOST)
    a.jnc("k_out")                       # a borrow: a setting; else erased, nought
    a.clrb(F7)
    a.label("k_out")
    a.ret()
    # ---- a pass of a running order
    a.label("pass")
    a.stb_mem(0x00, t.T_N)               # the trim waits: its window begins anew behind the
    a.stb_mem(0x00, t.T_SETTLE)          # order, however that ends (a store changes no flag)
    a.cmpb_imm(F7, MEND)
    a.ldb_imm(F7, LOST)                  # (nor does a load)
    a.je("p_end")
    a.call("total")                      # the order's own figures whole?
    a.cmpb_mem(F5, SUM)
    a.jne("p_end")
    a.ldb_imm(F7, GONE)                  # the car standing at the idle, the pedal let go?
    a.ldb_mem(F0, t.SPEED)
    a.cmpb_mem(F0, t.TRIM_DATA)
    a.jh("p_end")
    a.ldb(F0, t.X_REG)
    a.cmpb_mem(F0, t.TRIM_DATA + 1)
    a.jh("p_end")
    a.cmpb_imm(F0, IDLE_LEAST)
    a.jnc("p_end")
    a.jbc(*PEDAL, "p_end")
    a.ldb_imm(F7, LOST)
    a.ld_mem(F0, LEFT)
    a.dec(F0)
    a.cmpb_mem(F1, LENGTH)               # more left than the block is long (nought is, too)
    a.jc("p_end")                        # no borrow
    a.st_mem(F0, LEFT)
    a.cmp_imm(F0, 0)
    a.jne("p_out")
    a.ldb_mem(F6, BLOCK)                 # the next block
    a.shrb(F6, 2)
    a.incb(F6)
    a.ldb_imm(F7, THROUGH)
    a.cmpb_mem(F6, BLOCKS)
    a.jnc("begin")                       # no borrow: that was the last
    a.label("p_end")
    a.jump("end")
    a.label("begin")                     # block F6: its length, its setting
    a.ldb(F7, F6)
    a.shlb(F7, 2)
    a.stb_mem(F7, BLOCK)
    a.call("total")
    a.stb_mem(F5, SUM)
    a.clrb(F0)
    a.ldb_mem(F1, LENGTH)
    a.st_mem(F0, LEFT)
    for n in (4, 2, 1):                  # F6's ones, odd or even, in its bit 0
        a.ldb(F7, F6)
        a.shrb(F7, n)
        a.xorb(F6, F7)
    a.ldb_mem(F7, SET_A)
    a.jbc(F6, 0, "p_put")
    a.ldb_mem(F7, SET_B)
    a.label("p_put")
    a.orb_imm(F7, RUNS)
    a.sjmp("put")
    a.label("p_out")
    a.ret()
    # ---- F5: `total()` of the cells as they stand
    a.label("total")
    a.ldb_mem(F5, BLOCK)
    a.shrb(F5, 2)
    for cell in (SET_A, SET_B, LENGTH, BLOCKS):
        a.ldb_mem(F4, cell)
        a.xorb(F5, F4)
    a.xorb_imm(F5, 0xFF)
    a.ret()
    # ---- a request
    a.label("ask")
    a.ldb_mem(F6, t.REQ + 2)
    a.ldb_mem(F5, t.REQ + 3)
    a.ldb(F4, F6)
    a.orb(F4, F5)
    a.andb_imm(F4, 0xFF ^ (MOST - 1))
    a.jne("no")                          # no setting
    a.ldb_mem(F0, t.REQ + 4)
    a.ldb_mem(F1, t.REQ + 5)
    a.cmpb_imm(F7, OP_STAND)
    a.je("stand")
    a.cmpb_imm(F7, OP_RESTORE)
    a.je("restore")
    a.cmpb_imm(F7, OP_TRY)
    a.jne("no")
    a.ldb(F4, F0)
    a.orb(F4, F1)
    a.jne("try")
    a.orb(F6, F5)                        # four noughts: stop
    a.jne("no")
    a.sjmp("asked")
    a.label("try")
    a.cmpb_imm(F0, 0)
    a.je("no")
    a.jbs(F1, 0, "no")                   # the blocks: an even number, 2 to MOST_BLOCKS
    a.cmpb_imm(F1, 0)
    a.je("no")
    a.cmpb_imm(F1, MOST_BLOCKS + 1)
    a.jc("no")
    a.ldb(F4, t.X_REG)                   # the engine at its idle, the pedal let go
    a.cmpb_imm(F4, IDLE_LEAST)
    a.jnc("no")
    a.jbc(*PEDAL, "no")
    a.stb_mem(F6, SET_A)
    a.stb_mem(F5, SET_B)
    a.stb_mem(F0, LENGTH)
    a.stb_mem(F1, BLOCKS)
    a.stb_mem(0x00, t.T_N)               # the trim's half-made window is the setting's just
    a.stb_mem(0x00, t.T_SETTLE)          # left: dropped before this pass can end it
    a.clrb(F6)
    a.call("begin")
    a.sjmp("yes")
    a.label("no")
    a.ldb_imm(F5, 1)
    a.ret()
    a.label("restore")                   # the kept setting dropped: both cells nought, which
    a.orb(F6, F5)                        # is "nothing kept" -- the image's own, `kept` finds
    a.orb(F6, F0)
    a.orb(F6, F1)
    a.jne("no")                          # four noughts behind the operation
    a.stb_mem(0x00, KEPT2)               # cut off between the two: a check that fits no
    a.stb_mem(0x00, KEPT)                # setting, so the image's own at the next start too
    a.sjmp("asked")
    a.label("stand")
    a.ldb(F4, F5)
    a.orb(F4, F0)
    a.orb(F4, F1)
    a.jne("no")
    a.orb_imm(F6, IS_KEPT)               # a 0 too
    a.stb_mem(0x00, KEPT2)               # out of use while it is written
    a.stb_mem(F6, KEPT)
    a.ldb_mem(F4, t.TEL6_DATA + 2)
    a.xorb(F4, F6)
    a.xorb_imm(F4, 0xFF)
    a.stb_mem(F4, KEPT2)
    a.label("asked")
    a.ldb_mem(F4, NOW)                   # what was in force
    a.ldb_imm(F7, ASKED)
    a.call("end")
    a.cmpb_mem(F4, NOW)
    a.je("yes")                          # nothing changed: the trim goes on as it was
    a.stb_mem(0x00, t.T_N)               # another setting: the half-made window dropped,
    a.stb_mem(0x00, t.T_SETTLE)          # the settling begun again, the four kept
    a.label("yes")
    a.clrb(F5)
    a.ret()
    # ---- the crank's teeth on the overrun's fuel cut (`TEETH_CALL`, once a pass while the cut
    #      stands; version 9 built anew, was C82). The ECU keeps every tooth's time by
    #      itself (`m59tel.TEETH_RING`); what is wanted of a segment is four of its stamps --
    #      the mark's, 72 deg before the dead centre, and those 18 deg before it, 18 behind
    #      and 72 behind --, and of those the time of the stretch behind the dead centre
    #      less the one before it: what the cylinder gave back less what it took. **Nothing
    #      here is in an interrupt**: a pass takes what the running segment has (`TE_PART`),
    #      and the next pass, which finds the ring a segment on, the rest of it where it has
    #      not been written over -- every segment while a pass is shorter than one, to
    #      3,000 rpm. The stamps and `3E` are read between two readings of the PTS's pointer
    #      that agree: no tooth came between. **Not before the cut has stood `TE_SETTLE`
    #      passes**: what was injected before it has burnt by then. Uses F0-F7
    #      -- **and everything kept of a segment is dropped by every pass that does not take
    #      its stamps, and the wait and it by the cylinders' part with the cut away**, one
    #      pass of `m59tune.CYL_EVERY`, the bus alive or not (the audit's A035.2: the
    #      tuning's count of passes is a byte, and a cut that came back 256 passes behind the
    #      last looked like the pass after it)
    a.label("t_begun")                   # the cut was not standing a pass ago
    a.stb_mem(0x00, t.TE_WAIT)
    a.label("t_no")
    a.stb_mem(0x00, t.TE_STATE)          # nothing of a segment is kept over this pass
    a.ret()
    a.label("teeth")
    a.ldb_mem(F7, m59tune.TICK)
    a.ldb_mem(F6, t.TE_CALLED)
    a.stb_mem(F7, t.TE_CALLED)
    a.subb_reg(F7, F6)
    a.cmpb_imm(F7, 1)
    a.jne("t_begun")
    a.ldb_mem(F7, t.TE_WAIT)
    a.cmpb_imm(F7, t.TE_SETTLE)
    a.jc("t_stood")
    a.incb(F7)
    a.stb_mem(F7, t.TE_WAIT)
    a.ret()
    a.label("t_stood")
    a.ldb(F0, t.X_REG)
    a.cmpb_imm(F0, t.TE_LOW)
    a.jnc("t_no")                        # a borrow: under the speeds it is read at
    a.cmpb_imm(F0, t.TE_HIGH)
    a.jc("t_no")
    a.ld_mem(F2, t.TEETH_NEXT)
    a.ld_mem(F0, t.TEETH_MID)
    a.st_mem(F0, t.TE_MID)
    a.ld_mem(F0, t.TEETH_EARLY)
    a.ld_mem(F4, t.TEETH_LATE)
    a.ldb(F6, 0x3E)
    a.stb_mem(F6, t.TE_NOW)
    a.ld_mem(F6, t.TEETH_MARK)
    a.cmp_mem(F2, t.TEETH_NEXT)
    a.jne("t_no")                        # a tooth came: the next pass
    a.sub_imm(F2, t.TEETH_RING)
    a.je("t_no")                         # at the mark itself `3E` may be either segment's
    a.cmp_imm(F2, 61)
    a.jc("t_no")                         # no place in the ring
    early, mid, late = (2 * i for i in t.TEETH_AT)
    a.push(F6)                           # the mark's stamp
    a.ldb_mem(F7, m59tune.TICK)
    a.subb_mem(F7, t.TE_PASS)
    a.cmpb_imm(F7, 1)
    a.jne("t_fresh")                     # what is kept is not the pass before's
    a.ldb_mem(F3, t.TE_STATE)
    a.ldb_mem(F7, t.TE_NOW)
    a.subb_reg(F7, F3)
    a.andb_imm(F7, 0x03)
    a.je("t_same")
    a.cmpb_imm(F7, 1)
    a.jne("t_fresh")
    a.ldb(F7, F3)                        # the segment before: how many of its stamps were had;
    a.andb_imm(F3, 0x03)                 # the rest where the ring still holds them
    a.shrb(F7, 2)
    a.andb_imm(F7, 0x07)
    a.cmpb_imm(F7, 1)
    a.jne("t_two")
    a.cmpb_imm(F2, early + 1)
    a.jc("t_fresh")
    a.ld_mem(F6, t.TE_PART)
    a.sub(F6, F0)
    a.sjmp("t_mid")
    a.label("t_two")
    a.cmpb_imm(F7, 2)
    a.jne("t_three")
    a.cmpb_imm(F2, mid + 1)
    a.jc("t_fresh")
    a.ld_mem(F6, t.TE_PART)
    a.label("t_mid")
    a.sub_mem(F6, t.TE_MID)
    a.sjmp("t_rest")
    a.label("t_three")
    a.cmpb_imm(F7, 3)
    a.jne("t_fresh")
    a.cmpb_imm(F2, late + 1)
    a.jc("t_fresh")
    a.ld_mem(F6, t.TE_PART)
    a.label("t_rest")
    a.add(F6, F4)
    a.call("t_add")
    a.sjmp("t_fresh")
    a.label("t_same")                    # the same segment as the pass before: added already?
    a.andb_imm(F3, 0x1C)
    a.cmpb_imm(F3, 0x10)
    a.ldb_imm(F3, 0x80)
    a.je("t_take")
    a.label("t_fresh")
    a.clrb(F3)
    a.label("t_take")                    # what the running segment has
    a.pop(F6)
    a.orb_imm(F3, 0x04)
    a.cmpb_imm(F2, early + 2)
    a.jnc("t_put")                       # a borrow: that stamp not written
    a.sub(F6, F0)
    a.xorb_imm(F3, 0x0C)
    a.cmpb_imm(F2, mid + 2)
    a.jnc("t_put")
    a.sub_mem(F6, t.TE_MID)
    a.xorb_imm(F3, 0x04)
    a.cmpb_imm(F2, late + 2)
    a.jnc("t_put")
    a.add(F6, F4)
    a.xorb_imm(F3, 0x1C)
    a.jbs(F3, 7, "t_put")
    a.push(F2)
    a.ldb_mem(F3, t.TE_NOW)
    a.call("t_add")
    a.pop(F2)
    a.label("t_put")
    a.st_mem(F6, t.TE_PART)
    a.andb_imm(F3, 0x1C)
    a.orb_mem(F3, t.TE_NOW)
    a.stb_mem(F3, t.TE_STATE)
    a.ldb_mem(F7, m59tune.TICK)
    a.stb_mem(F7, t.TE_PASS)
    a.ret()
    a.label("t_add")                     # F6 into the sum of the segment F3, where it is a
    a.push(F0)                           # figure a segment can have; F0-F7 as they were
    a.push(F2)
    a.ld(F0, F6)
    a.add_imm(F0, t.TE_MOST)
    a.cmp_imm(F0, 2 * t.TE_MOST)
    a.jc("t_added")
    a.ldbze(F2, F3)
    a.add(F2, F2)
    a.ld_idx(F0, t.TE_NET, F2)
    a.add(F0, F6)
    a.stb_idx(F0, t.TE_NET, F2)
    a.stb_idx(F1, t.TE_NET + 1, F2)
    a.shr(F2, 1)
    a.ldb_idx(F0, t.TE_SEEN, F2)
    a.incb(F0)
    a.stb_idx(F0, t.TE_SEEN, F2)
    a.label("t_added")
    a.pop(F2)
    a.pop(F0)
    a.ret()
    # ---- the camshaft's place against the crank (`BELT_CALL`, every 80 ms at the idle, from the ECU's own
    #      diagnoses; version 10, was C85): an edge found out of its place `BELT_PASSES` times
    #      running is filed by the ECU's own routine, once -- its bit then stands
    #      --, and one back in its place taken back by the ECU's own, as every fault's test
    #      does. With the engine out of the speeds, starting, or either sender not to be
    #      trusted nothing is judged and the count begins anew. Uses F0, F1 and what the two
    #      routines use
    a.label("belt")
    a.ldb_mem(F0, 0xC0F8)                # the crank sender's fault or the camshaft's: theirs
    a.andb_imm(F0, 0x03)
    a.jne("j_none")
    a.jbs(*STARTING, "j_none")
    a.cmpb_imm(t.X_REG, t.BELT_RPM[0])
    a.jnc("j_none")                      # a borrow: under it
    a.cmpb_imm(t.X_REG, t.BELT_RPM[1])
    a.jc("j_none")
    a.cmpb_imm(t.CAM_TURNS, 0x55)
    a.je("j_turns")
    a.cmpb_imm(t.CAM_TURNS, 0xAA)
    a.jne("j_none")
    a.label("j_turns")
    a.ldb_mem(F0, t.CAM_PLACE)
    a.ldb_imm(F1, t.BELT_EARLY)
    a.cmpb_imm(F0, t.BELT_LEAST)
    a.jnc("j_out")                       # a borrow: before its place
    a.ldb_imm(F1, t.BELT_LATE)
    a.cmpb_imm(F0, t.BELT_MOST + 1)
    a.jc("j_out")                        # no borrow: behind it
    a.ldb_mem(F0, t.BELT_BIT[0])         # in its place: a fault filed for it taken back
    a.jbc(F0, t.BELT_BIT[1], "j_none")
    a.ld_imm(E0, t.BELT_ENTRY)
    a.lcall(HEAL)
    a.label("j_none")
    a.stb_mem(0x00, t.BELT_N)
    a.ret()
    a.label("j_out")
    a.ldb_mem(F0, t.BELT_BIT[0])
    a.jbs(F0, t.BELT_BIT[1], "j_none")   # filed already
    a.ldb_mem(F0, t.BELT_N)
    a.incb(F0)
    a.stb_mem(F0, t.BELT_N)
    a.cmpb_imm(F0, t.BELT_PASSES)
    a.jnc("j_ret")                       # a borrow: not so long yet
    a.ldb(E5, F1)
    a.ld_imm(E0, t.BELT_ENTRY)
    a.lcall(FILE)
    a.sjmp("j_none")
    a.label("j_ret")
    a.ret()
    # ---- the trim's window before an evaluation is added (`SUMS_CALL`): begun, its sums
    #      cleared -- or, half made, held to the check the last evaluation left; one that
    #      does not fit is thrown away and counted, the four as they are. Uses F0, F4, F5
    a.label("sums")
    a.ldb_mem(F4, t.T_N)
    a.cmpb_imm(F4, 0)
    a.je("s_begin")
    a.call("fold")
    a.cmpb_mem(F5, t.T_CHECK)
    a.je("s_out")
    a.ldb_mem(F4, t.T_THROWN)
    a.incb(F4)
    a.je("s_begin")                      # held at 255
    a.stb_mem(F4, t.T_THROWN)
    a.label("s_begin")
    a.stb_mem(0x00, t.T_N)
    for k in range(4):
        a.st_mem(0x00, t.T_SUMS + 2 * k)
    a.label("s_out")
    a.ret()
    # ---- and after it (`SEAL_CALL`): the count on by a window's step and held to those
    #      steps, so that a count that was never ours still comes round to nought; the
    #      check anew; F5 the count
    a.label("seal")
    a.ldb_mem(F4, t.T_N)
    a.ldb_imm(F5, 256 // t.TRIM_WINDOW9)
    a.addb(F4, F5)
    a.andb_imm(F4, -(256 // t.TRIM_WINDOW9) & 0xFF)
    a.stb_mem(F4, t.T_N)
    a.call("fold")
    a.stb_mem(F5, t.T_CHECK)
    a.ldb_mem(F5, t.T_N)
    a.ret()
    # ---- F5: `sums_check()` of the four sums and the count as they stand. Uses F0, F4
    a.label("fold")
    a.ldb_imm(F5, 0xFF)
    a.ldbze_imm(F0, 9)
    a.label("f_next")
    a.ldb_idx(F4, t.T_SUMS - 1, F0)
    a.xorb(F5, F4)
    a.djnz(F0, "f_next")
    a.ret()
    # ---- 0x6B6's fault page (`PAGE_CALL`) into its object, which the caller holds: the
    #      records as `m59tel.fault_page_code` shows them, a record in three frames
    #      running, and behind the last record the freeze frames, a slot in four. Uses
    #      F0, F1, F6 and F7
    d = t.OBJ6 + 7
    a.label("page")
    a.ldb_mem(F0, m59bus.TURN)           # the page being filled
    a.cmpb_imm(F0, m59bus.TEETH_PAGE)
    a.jne("g_knock")
    # ---- page 12 (version 9, built anew; was C82): the teeth's sums of one pair of
    #      cylinders that pass their dead centres on the same teeth, the other pair the
    #      next time the page comes; filled where the sums are made, so one reading
    a.ldb_mem(F0, t.TE_PAIR)
    a.xorb_imm(F0, 0x01)
    a.andb_imm(F0, 0x01)
    a.stb_mem(F0, t.TE_PAIR)
    a.ldbze(F6, F0)
    a.ldb_idx(F1, t.TE_SEEN, F6)
    a.stb_mem(F1, d + 6)
    a.ldb_idx(F1, t.TE_SEEN + 2, F6)
    a.stb_mem(F1, d + 7)
    a.add(F6, F6)
    for k in range(4):                   # a word of `3E` 0 or 1, then of 2 or 3
        a.ldb_idx(F1, t.TE_NET + (0, 1, 4, 5)[k], F6)
        a.stb_mem(F1, d + 2 + k)
    a.jbc(*t.CUT, "g_teeth")
    a.orb_imm(F0, 0x02)                  # the cut stands
    a.label("g_teeth")
    a.stb_mem(F0, d + 1)
    a.ret()
    a.label("g_knock")
    a.cmpb_imm(F0, m59bus.HEARD_PAGE)
    a.jne("g_counts")
    # ---- page 13 (version 10; was C88): the two knocks behind those the page showed last;
    #      with one new, it and the one before; with none, the last two again
    a.ldb_mem(F0, t.HEARD_N)
    a.stb_mem(F0, d + 7)
    a.ldb(F6, F0)
    a.subb_mem(F6, t.HEARD_SHOWN)        # how many it has not shown
    a.cmpb_imm(F6, t.HEARD_ROOM + 1)
    a.jnc("h_held")                      # a borrow: all of them still in the ring
    a.subb_imm(F0, t.HEARD_ROOM - 2)     # the oldest two the ring has
    a.sjmp("h_at")
    a.label("h_held")
    a.cmpb_imm(F6, 2)
    a.jnc("h_at")                        # a borrow: none or one, up to the newest
    a.ldb_mem(F0, t.HEARD_SHOWN)
    a.incb(F0)
    a.incb(F0)
    a.label("h_at")
    a.stb_mem(F0, t.HEARD_SHOWN)
    for k in (1, 0):                     # the newer into b4-b6, the older into b1-b3
        a.ldbze(F6, F0)
        a.andb_imm(F6, t.HEARD_ROOM - 1)
        for j, at in enumerate((t.HEARD_AT, t.HEARD_LOUD, t.HEARD_LIMIT)):
            a.ldb_idx(F1, at, F6)
            a.stb_mem(F1, d + 1 + 3 * k + j)
        if k:
            a.subb_imm(F0, 1)
    a.ret()
    a.label("g_counts")
    a.cmpb_imm(F0, m59bus.KNOCK_PAGE)
    a.jne("g_faults")
    # ---- page 11 (version 9; was C83, C84): the knock control's counts, a slot each time
    #      the page comes, and the camshaft's edge
    a.ldb_mem(F0, t.K_TURN)
    a.incb(F0)
    a.andb_imm(F0, 0x03)
    a.stb_mem(F0, t.K_TURN)
    a.ldbze(F6, F0)
    a.ldb_idx(F1, t.K_PUT, F6)
    a.stb_mem(F1, d + 4)
    a.add(F6, F6)
    a.ldb_idx(F1, t.K_COUNTS, F6)
    a.stb_mem(F1, d + 2)
    a.ldb_idx(F1, t.K_COUNTS + 1, F6)
    a.stb_mem(F1, d + 3)
    a.ldb_mem(F1, t.CAM_REF + 1)         # the learnt place, 78-138 degCA, in b1's six bits
    a.subb_imm(F1, t.CAM_REF_LEAST)      # over the slot
    a.andb_imm(F1, 0x3F)
    a.shlb(F1, 2)
    a.orb(F1, F0)
    a.stb_mem(F1, d + 1)
    a.ld_mem(F0, t.K_JUDGED)
    a.stb_mem(F0, d + 5)
    a.stb_mem(F1, d + 6)
    a.ldb_mem(F1, t.CAM_EDGE)
    a.stb_mem(F1, d + 7)
    a.ret()
    a.label("g_faults")
    a.ld_mem(F6, t.FAULTS_END)           # behind the last record
    a.sub_imm(F6, t.FAULTS)
    a.jnc("g_none")                      # below the list: as the ECU's own readers, nothing
    a.cmp_imm(F6, t.FAULTS_END - t.FAULTS)
    a.jh("g_none")                       # beyond its room
    a.shr(F6, 4)                         # how many records
    a.jne("g_some")
    a.label("g_none")
    a.stb_mem(0x00, d + 1)
    a.stb_mem(0x02, d + 2)               # register 02 reads all ones: no record
    a.ldb_mem(F0, t.CLEARED)             # clearings over CAN since the ignition came on
    a.stb_mem(F0, d + 3)
    a.ldb_mem(F0, t.T_THROWN)            # the trim's windows thrown away since the boot
    a.stb_mem(F0, d + 4)
    for at in range(5, 8):
        a.stb_mem(0x00, d + at)
    a.ret()
    a.label("g_some")
    a.stb_mem(F6, d + 1)
    a.ldb_mem(F0, t.SHOWN)               # b2 of the fault page sent last
    a.cmpb_imm(F0, t.FREEZE_PART << 6)
    a.jnc("g_rec")                       # a borrow: a record's part
    a.incb(F0)                           # a slot's: its next chunk, or the next slot's first
    a.je("g_first")                      # (255 is no slot's)
    a.sjmp("g_slots")
    a.label("g_rec")
    a.add_imm(F0, 0x40)                  # the same record's next part (F1 is scratch)
    a.cmpb_imm(F0, t.FREEZE_PART << 6)
    a.jnc("g_part")                      # a borrow: one of its three
    a.andb_imm(F0, 0x3F)
    a.incb(F0)                           # the next record, from its first part
    a.cmpb(F0, F6)
    a.jnc("g_part")                      # a borrow: still inside the list
    a.ldb_imm(F0, t.FREEZE_PART << 6)    # behind the last: the first slot's first chunk
    a.label("g_slots")
    a.ldb_mem(F1, t.FREEZE_N)
    a.cmpb_imm(F1, t.FREEZE_ROOM + 1)
    a.jc("g_first")                      # no borrow: beyond the table's room, none shown
    a.shlb(F1, 2)                        # four chunks a slot
    a.orb_imm(F1, t.FREEZE_PART << 6)
    a.cmpb(F0, F1)
    a.jc("g_first")                      # no borrow: past the last slot that holds a frame
    a.jump("g_chunk")
    a.label("g_first")
    a.clrb(F0)                           # round again: the first record
    a.label("g_part")
    a.clrb(F1)
    a.orb(F1, F0)
    a.andb_imm(F1, 0x3F)                 # which record
    a.cmpb(F1, F6)
    a.jnc("g_inside")                    # a borrow: still inside the list
    a.clrb(F0)
    a.label("g_inside")
    t.fault_record_code(a, d, t.SHOWN, "g_sent")
    a.label("g_sent")
    a.ret()
    a.label("g_chunk")                   # F0: the part's bits, 4 x the slot, the chunk
    a.stb_mem(F0, t.SHOWN)
    a.stb_mem(F0, d + 2)
    a.andb_imm(F0, 0x3F)
    a.ldbze(F6, F0)
    a.shl(F6, 2)                         # 16 x the slot + 4 x the chunk
    a.andb_imm(F0, 0x03)
    a.ldbze(F0, F0)
    a.add(F6, F0)                        # and the chunk once more: five bytes each
    a.cmpb_imm(F0, t.FREEZE_CHUNKS - 1)
    a.je("g_tail")
    for k in range(5):
        a.ldb_idx(F0, t.FREEZE + k, F6)
        a.stb_mem(F0, d + 3 + k)
    a.ret()
    a.label("g_tail")                    # the slot's byte 15; how many slots hold a frame;
    a.ldb_idx(F0, t.FREEZE, F6)          # the trim's windows thrown away
    a.stb_mem(F0, d + 3)
    a.ldb_mem(F0, t.FREEZE_N)
    a.stb_mem(F0, d + 4)
    a.ldb_mem(F0, t.T_THROWN)
    a.stb_mem(F0, d + 5)
    a.stb_mem(0x00, d + 6)
    a.stb_mem(0x00, d + 7)
    a.ret()
    # ---- the front probe's byte, F0, against the threshold of the setting in force
    #      (`threshold()`): the flags are the answer, and `TRAMP9` brings them back.
    #      Uses F1, F6 and F7 alone
    a.label("rich")
    a.ldb_mem(F7, NOW)
    a.ldb(F1, F7)
    a.xorb_imm(F1, 0xFF)
    a.cmpb_mem(F1, NOW2)
    a.jne("r_own")                       # not whole: the image's own
    a.jbc(F7, 6, "r_own")
    a.ldb_mem(F6, t.SPEED)               # standing at the idle, the pedal let go, started --
    a.cmpb_mem(F6, t.TRIM_DATA)          # as the injection's end
    a.jh("r_own")
    a.ldb(F6, t.X_REG)
    a.cmpb_mem(F6, t.TRIM_DATA + 1)
    a.jh("r_own")
    a.jbc(*PEDAL, "r_own")
    a.jbs(*STARTING, "r_own")
    a.ldb_imm(F1, RICH_AT[0])
    a.jbc(F7, 2, "r_set")
    a.ldb_imm(F1, RICH_AT[1])
    a.label("r_set")
    a.cmpb(F0, F1)
    a.ret()
    a.label("r_own")
    a._emit(RICH_TEXT, *RICH_OLD)        # the ECU's own instruction
    a.ret()
    # ---- the dashpot's pace (`pace_share`): 1D the factory's share, F5 the tuning's cell, not
    #      nought. The smaller of the two stays in 1D. Uses the lookup's registers, F7
    a.label("pace")
    a.ldb_mem(F7, t.OURS)
    a.cmpb_imm(F7, t.OURS_KEY)
    a.jne("c_ret")                       # something foreign in the window: the factory's
    a.push(R1C)
    a.ld_imm(E0, PACE_CURVE)
    a.lcall(PACE_LOOKUP_AT)
    a.ldbze(E4, 0x1D)
    a.ld_imm(E2, PACE_CUTS[1])
    a.cmpb_imm(F5, 2)
    a.jnc("c_cut")                       # a borrow: step 1
    a.ld_imm(E2, PACE_CUTS[2])
    a.label("c_cut")
    a.mulu(E4, E2)
    a.ld_imm(E2, PACE_TO)
    a.ldbze(E0, t.X_REG)
    a.sub(E2, E0)                        # over nought: the stub asks under `PACE_TO` alone
    a.cmp_imm(E2, PACE_TO - PACE_FADE)
    a.jc("c_whole")                      # no borrow: to 3,000 rpm
    a.mulu(E4, E2)
    a.ld_imm(E2, PACE_TO - PACE_FADE)
    a.divu(E4, E2)
    a.label("c_whole")
    a.clrb(R1C)                          # 1C the share in 256ths
    a.sub(R1C, E4)
    a.add_imm(R1C, 128)                  # to the nearest, in 1D
    a.pop(E0)                            # E1 the factory's own
    a.cmpb(0x1D, E0 + 1)
    a.jnc("c_ret")                       # a borrow: ours is the slower
    a.ldb(0x1D, E0 + 1)                  # (with the A/C on the factory's may be)
    a.label("c_ret")
    a.ret()
    m59tune.emit_cyl(a)                  # `cyl`: the tuning's, in this bank's room
    return a, a.finish()


def _call(at, to, old):
    """(the original's bytes at `at`, a call of `to` and NOPs behind it)."""
    d = (to - (m96dis.logical(at) + 3)) & 0xFFFF
    return old, bytes((0xEF, d & 0xFF, d >> 8)) + b"\xfd" * (len(old) - 3)


def _jump(at, to, old):
    d = (to - (m96dis.logical(at) + 3)) & 0xFFFF
    return old, bytes((0xE7, d & 0xFF, d >> 8)) + b"\xfd" * (len(old) - 3)


def belt_call():
    """The seven bytes at `BELT_HOOK`: LDB F7,#`BELT_CALL`, the call of
    `TRAMP9`, a NOP."""
    d = (m96dis.logical(TRAMP9) - (m96dis.logical(BELT_HOOK) + 6)) & 0xFFFF
    return bytes((0xB1, BELT_CALL, F7, 0xEF, d & 0xFF, d >> 8, 0xFD))


def placed():
    """This part as `m59tel.placed()` lists the others: [(its place in
    erased flash, its bytes, {the place of a hook: (the original's bytes,
    ours)})]."""
    law, lc = build_law()
    return [
        (DATA, data_bytes(), {}),
        (TRAMP9, build_tramp9()[1], {}),
        (PACE_STUB, build_pace()[1], {
            PACE_HOOK: _call(PACE_HOOK, m96dis.logical(PACE_STUB), PACE_OLD)}),
        (TOOTH, build_tooth()[1], {
            TOOTH_HOOK: _call(TOOTH_HOOK, m96dis.logical(TOOTH), TOOTH_OLD),
            RACE: (RACE_OLD, RACE_NEW)}),
        (INJECT, build_inject()[1], {
            INJECT_HOOK: _jump(INJECT_HOOK, m96dis.logical(INJECT), INJECT_OLD)}),
        (LAW, lc, {LAW_HOOK: _call(LAW_HOOK, law.labels["bits"], LAW_OLD),
                   HALF_HOOK: _call(HALF_HOOK, law.labels["half"], HALF_OLD)}),
        (ORDER, build_order()[1], {
            BELT_HOOK: (BELT_OLD, belt_call()), **fault_tables()}),
        (KNOCK, build_knock()[1], {
            KNOCK_HOOK: _jump(KNOCK_HOOK, m96dis.logical(KNOCK), KNOCK_OLD)}),
        (PUT, build_put()[1], {PUT_HOOK: _call(PUT_HOOK, m96dis.logical(PUT), PUT_OLD)}),
        (RICH_STUB, build_rich()[1], {
            RICH_HOOK: _call(RICH_HOOK, m96dis.logical(RICH_STUB), RICH_OLD)}),
        (FULL_STUB, build_full()[1], {
            FULL_HOOK: _jump(FULL_HOOK, m96dis.logical(FULL_STUB), FULL_OLD)}),
    ]


def entry(name):
    """The logical address of a way in of bank 8's part."""
    return build_law()[0].labels[name]


# ------------------------------------------------------------- the desk

def _parts(img=None):
    """A flash with this part alone on it -- on the original `img`, its
    hooks in; without one, the probe's own threshold in its cell."""
    f = bytearray(img if img is not None else b"\xff" * 0x40000)
    for at, code, hooks in placed():
        f[at:at + len(code)] = code
        for h, (_, new) in hooks.items():
            f[h:h + len(new)] = new
    f[t.TRIM_DATA:t.TRIM_DATA + 3] = bytes(t.DESK_TRIM)
    if img is None:
        f[RICH_CELL] = RICH_OWN
    return bytes(f)


def law_bits(s):
    """The setting's three bits as the stabiliser's flags carry them
    (`build_law`): the gain's two, and `HALF` without `RICH`."""
    return s & 3 | (s & HALF if not s & RICH else 0)


def _run(flash, bank, pc, stop, cells, words=()):
    """Bank `bank`'s code from `pc` to `stop`, `cells` in memory, `words`
    ((register, value), ..) in the registers: (the Cpu, instructions)."""
    cpu = t._Banked(t._data6(flash, {t.LATCH + 1: 0x30 | bank, **cells}), flash)
    for r, v in words:
        cpu.ww(r, v)
    return cpu, cpu.run(pc, stop, 400)


def _pair(s):
    return {NOW: s, NOW2: s ^ 0xFF}


def _word(a, v):
    return {a: v & 0xFF, a + 1: v >> 8 & 0xFF}


def checks(img=None):
    """[(what, passed)]: every part on the interpreter against the rules
    above; with the original image its places as well."""
    import random
    import m59tune
    rnd, out = random.Random(12), []
    flash = _parts()
    parts = {TOOTH: build_tooth(), INJECT: build_inject(), LAW: build_law(),
             TRAMP9: build_tramp9(), ORDER: build_order(), RICH_STUB: build_rich(),
             FULL_STUB: build_full(), PACE_STUB: build_pace()}
    out.append(("the parts read back through m96dis.py as written: "
                + ", ".join(f"{len(c)} bytes at {at:05X}" for at, (_, c) in parts.items())
                + f"; {len(data_bytes())} of data at {DATA:05X}",
                all(t._readback(flash, a, at, len(c)) for at, (a, c) in parts.items())
                and len(data_bytes()) <= DATA_END - DATA
                and LAW + len(parts[LAW][1]) <= t.SEL and m59tune.DATA_END == PACE_STUB
                and PACE_STUB + len(parts[PACE_STUB][1]) <= FULL_STUB
                and FULL_STUB + len(parts[FULL_STUB][1]) <= DATA
                and TRAMP9 + len(parts[TRAMP9][1]) <= t.TEL6_DATA
                and t.TRAMP + len(t.build_tramp()[1]) <= RICH_STUB
                and RICH_STUB + len(parts[RICH_STUB][1]) <= 0x6D00))
    # ---- the last tooth
    at, back = m96dis.logical(TOOTH_HOOK), m96dis.logical(TOOTH_HOOK) + 5
    good, most, left, short, within = True, 0, 0, 0, [0, 0, 0]
    for n in range(24000):
        s = rnd.randrange(MOST)
        gain = fields(s)[0]
        place = n & 3
        if n % 3:                        # a tooth and a half turn that belong together
            rpm = rnd.uniform(420, 1300)
            before = int(4 * rpm * rnd.uniform(.94, 1.06))
            period = min(int(1e6 / rpm * rnd.uniform(.9, 1.1)), 2000)
        else:                            # and any two that do not
            period, before = rnd.randrange(62, 2001), rnd.randrange(16, 0x1100 if n & 4 else 0xFF00)
        edge = rnd.randrange(0x10000)    # the timer turns over where it will
        newest = period if n & 8 else rnd.randrange(62, 2001)     # the next edge there already
        cee0 = rnd.choice((rnd.randrange(0x10000), rnd.randrange(4000, 16000),
                           rnd.randrange(1400), 0, 0xFFFF))
        charge = rnd.choice((0, rnd.randrange(2000, 5000), rnd.randrange(6000, 16000),
                             rnd.randrange(0x10000)))
        law = moved(s, cee0, period, before, place, newest, charge)
        if n % 7 == 0 and law is not None:        # just enough for the charge, and one short
            charge = law + (n >> 3 & 1)
            law = moved(s, cee0, period, before, place, newest, charge)
        cpu, k = _run(flash, 3, at, {back, TOOTH_ON},
                      {FLAGS: law_bits(s) << 5 | rnd.randrange(32), PLACE: place,
                       **_word(EDGE, edge), **_word(EDGE_BEFORE, edge - period & 0xFFFF),
                       **_word(CA8E, before), **_word(CEE0, cee0), **_word(CEDE, charge)},
                      ((F8, newest),))
        most = max(most, k)
        if law is not None:
            good &= cpu.pc == TOOTH_ON and cpu.rw(F4) == law >= charge
            x = SPEED_OF // period - before - WHEEL[place & 1]
            within[0 if x < -REACH else 2 if x > REACH else 1] += 1
        else:
            left += bool(gain) and before >= TOP
            short += bool(gain) and before < TOP
            good &= cpu.pc == back and cpu.rw(F4) == 8 * newest
        good &= cpu.sp == cpu.STACK and cpu.rw(F8) == newest \
            and not [w for w in cpu.writes if w[0] >= 0x100 and w[0] < 0x8000]
    out.append((f"the last tooth: 24,000 marks at every gain, place, period and time -- "
                f"`fired()` to the microsecond, the next edge there already or not, "
                f"{within[1]} within the reach and {within[0]} and {within[2]} held at its ends; "
                f"without a gain, {left} times at {TOP // 4:,} rpm and over with one and {short} "
                f"times where the coil's charge wants more than that time, 8 x F8 and the ECU's "
                f"own limits behind it; at most {most} instructions; nothing but F0-F7 changed",
                good and left > 1000 and short > 1000 and min(within) > 500))
    # ---- the flags and the curves
    law = parts[LAW][0].labels
    good = True
    for s in range(MOST):
        for flags in range(0, 256, 5):
            want = law_bits(s) << 5 | flags & 0x1F
            for pair, w in ((_pair(s), want), (_pair(s | RUNS), want),
                            ({NOW: s, NOW2: rnd.randrange(1, 256) ^ s ^ 0xFF}, flags & 0x1F)):
                cpu, _ = _run(flash, 8, m96dis.logical(LAW_HOOK), {m96dis.logical(LAW_HOOK) + 5},
                              {FLAGS: flags, **pair})
                good &= cpu.m[F9] == w and not [x for x in cpu.writes if 0x100 <= x[0] < 0x8000]
    for f in range(256):
        for flags in (0x00, 0x7F, 0x80, 0xFF):
            cpu, _ = _run(flash, 8, m96dis.logical(HALF_HOOK), {m96dis.logical(HALF_HOOK) + 5},
                          {0x1D: f, F9: flags})
            good &= cpu.m[FB] == (halved(f) if flags & 0x80 else f) and cpu.m[F9] == flags
    out.append(("the stabiliser's flags carry the setting's bits 2-0 in their bits 7-5 -- bit 2 "
                "only without bit 6, where it is the threshold's --, the ECU's own five as they "
                "came, nought where the pair does not fit; a curve's factor as the ECU looked it "
                "up, halved round 128 with bit 2 alone", good))
    # ---- the injection's end
    good = True
    on, off = INJECT_ON
    idle = {t.SPEED: 0, t.X_REG: 20, PEDAL[0]: 1 << PEDAL[1]}
    for s in range(MOST):
        for teeth in (0, 6, 12, 200, 235, 236, 240, 250, 255, rnd.randrange(256), 0xFF80, 0xFFFF):
            for extra, at_idle in (({}, True), ({t.SPEED: 1}, False),
                                   ({t.X_REG: t.DESK_TRIM[1] + 1}, False),
                                   ({t.X_REG: t.DESK_TRIM[1]}, True), ({PEDAL[0]: 0}, False),
                                   ({PEDAL[0]: 1 << PEDAL[1] | 1 << STARTING[1]}, False),
                                   ({NOW2: s}, False)):
                for wide in (0, 4):
                    cpu, _ = _run(flash, 4, m96dis.logical(INJECT_HOOK), {on, off},
                                  {**idle, **_pair(s), 0x8B: wide, **extra}, ((F0, teeth),))
                    good &= (cpu.pc == (on if wide else off) and cpu.sp == cpu.STACK
                             and cpu.rw(F0) == ends(s, teeth, at_idle)
                             and not [w for w in cpu.writes if 0x100 <= w[0] < 0x8000])
    out.append(("the injection's end: the setting's teeth earlier standing at the idle with the "
                "pedal let go, at most 255; as it was with the car moving, the engine over its "
                "limit, the pedal, the start, a pair that does not fit", good))
    # ---- the front probe's threshold
    good, most_n, far, kept = True, 0, 0, True
    plain = 7                            # the call, the stub's four, the two NOPs behind the call
    at, back = m96dis.logical(RICH_HOOK), m96dis.logical(RICH_HOOK) + 5
    base = ((RICH_BASE, 0x6D00),)
    probes = sorted({0, 1, 0xFF, *(v + d for v in (RICH_OWN, *RICH_AT) for d in (-1, 0, 1))})
    for s in range(MOST):
        for extra, at_idle, whole in (({}, True, True), ({t.SPEED: 1}, False, True),
                                      ({t.X_REG: t.DESK_TRIM[1] + 1}, False, True),
                                      ({t.X_REG: t.DESK_TRIM[1]}, True, True),
                                      ({PEDAL[0]: 0}, False, True),
                                      ({PEDAL[0]: 1 << PEDAL[1] | 1 << STARTING[1]}, False, True),
                                      ({NOW2: s}, False, False),
                                      ({NOW: s | RUNS, NOW2: (s | RUNS) ^ 0xFF}, True, True)):
            for bank in (3, 8, 9, 10):
                for probe in probes if bank == 10 else (RICH_OWN, RICH_AT[0], RICH_AT[1] - 1):
                    cpu, k = _run(flash, bank, at, {back}, {**idle, **_pair(s), **extra, F0: probe},
                                  (*base, (F2, 0x1234), (F4, 0x5678)))
                    most_n = max(most_n, k)
                    far += k > plain
                    want = threshold(s, at_idle, whole)
                    good &= (cpu.pc == back and cpu.c == (probe >= want)
                             and cpu.z == (probe == want) and cpu.sp == cpu.STACK
                             and cpu.m[F0] == probe and cpu.rw(F2) == 0x1234
                             and cpu.rw(F4) == 0x5678 and cpu.m[t.LATCH + 1] == 0x30 | bank)
                    kept &= ([w for w, _ in cpu.writes] == ([t.LATCH] * 2 if s & RICH else [])
                             and (k == plain) == (not s & RICH))
    out.append((f"the front probe's threshold: in the place of the lambda controller's compare, "
                f"every setting standing at the idle, with the car moving, the engine over its "
                f"limit, the pedal, the start, a pair that does not fit and an order running, "
                f"from four banks, the probe's byte at and beside {RICH_OWN}, {RICH_AT[0]} and "
                f"{RICH_AT[1]} -- the carry and the zero flag as a compare with `threshold()` "
                f"leaves them ({millivolts(RICH_OWN)} mV, and {RICH_MV[0]} or {RICH_MV[1]} with "
                f"bit 6 standing at the idle alone), F0, F2-F5 and the stack as they came, the "
                f"bank back; without bit 6 {plain} instructions, nothing written and no bank "
                f"changed, with it at most {most_n} and the latch alone written",
                good and kept and far > 1000))
    # ---- the lambda controller at full load
    good, most_n = True, 0
    for alive in (0, 1):
        for full in (0, 1):
            for bank in (3, 4, 8, 9):
                for _ in range(8):
                    fc = rnd.randrange(256) & ~(1 << ALIVE[1]) | alive << ALIVE[1]
                    r88 = rnd.randrange(256) & ~(1 << FULL_LOAD[1]) | full << FULL_LOAD[1]
                    cpu, k = _run(flash, bank, m96dis.logical(FULL_HOOK), set(FULL_ON),
                                  {ALIVE[0]: fc, FULL_LOAD[0]: r88},
                                  ((F0, 0x1234), (F2, 0x5678), (F4, 0x9ABC), (F6, 0xDEF0)))
                    most_n = max(most_n, k)
                    good &= (cpu.pc == FULL_ON[not (alive and not full)] and not cpu.writes
                             and cpu.sp == cpu.STACK and cpu.m[ALIVE[0]] == fc
                             and cpu.m[FULL_LOAD[0]] == r88
                             and [cpu.rw(r) for r in (F0, F2, F4, F6)]
                             == [0x1234, 0x5678, 0x9ABC, 0xDEF0])
    out.append((f"the lambda controller's update, in the place of its test of the controller "
                f"alive: on into the update ({FULL_ON[0]:04X}) with it alive and the full-load "
                f"flag clear, to the controller at nought ({FULL_ON[1]:04X}) with it not alive "
                f"as before -- and with the full-load flag set, whatever else the two bytes "
                f"hold, from four banks; {most_n} instructions at most, nothing written, no "
                f"register changed", good and most_n <= 4))
    out += _order_checks(rnd) + _hum_checks() + _pace_checks(img)
    if img is not None:
        out += _image_checks(img)
    return out


#: the desk's idle, for the tuning's requests and the order's passes
IDLE = {t.SPEED: 0, t.X_REG: 19, PEDAL[0]: 1 << PEDAL[1]}


class Desk:
    """One ECU at the desk with the order in it (`m59tune.Desk`), its
    rule in Python beside it; everything inside `with m59tel.tel9():`."""

    def __init__(self, kam=None, own=0):
        import m59tune
        self.tune = m59tune.Desk(kam=kam)
        self.ecu, self.release, self.own = self.tune.ecu, self.tune.release, own
        if own:                          # else the byte stays erased
            self.ecu.flash = self.ecu.flash[:OWN] + bytes((own,)) + self.ecu.flash[OWN + 1:]
        self.good = True
        self.boot()

    def _kam(self, a, n=1):
        return bytes(self.ecu.kam[a - t.KAM[0]:a - t.KAM[0] + n])

    def boot(self):
        """The key off and on again: a new start of the program."""
        kept = tuple(self._kam(KEPT, 2))
        self.ecu.boot()
        self.ecu.burst()
        self.rule = Order(self.release, kept, self.own, most_of=MOST, restores=True)
        return self.same()

    def shown(self):
        """The rule's four bytes, as the ECU's cells have them."""
        return (self.ecu.can[NOW], self.ecu.can[BLOCK], self._kam(LEFT + 1)[0],
                self._kam(KEPT)[0])

    def same(self):
        whole = self.ecu.can[NOW] ^ self.ecu.can[NOW2] == 0xFF
        order = self._kam(CELLS[0], CELLS[1] - CELLS[0])
        r = self.rule
        kept = tuple(self._kam(KEPT, 2)) == r.kept
        self.good &= (whole and kept and self.shown() == r.shown()
                      and int.from_bytes(self._kam(LEFT, 2), "little") == r.left
                      and (r.runs or not any(order)))
        if r.runs:
            self.good &= order[:4] == bytes((*r.two, r.length, r.blocks)) \
                and order[SUM - CELLS[0]] == total(*r.two, r.length, r.blocks, r.block)
        return self.good

    def ask(self, op, *args, cells=None, running=True, frame=None, number=None):
        """A request by the ECU and by the rule: whether taken."""
        c = {**IDLE, **(cells or {})} if running else {t.X_REG: 0, **(cells or {})}
        idle = running and not self._gone(c)
        was = self.rule.runs
        r = self.tune.ask(op, *args, running=running, cells=c, frame=frame, number=number)
        ok = self.rule.request(op, *args, idle=idle)
        if was and self.rule.runs is was and not ok:
            self.rule.step(idle)
        self.same()
        self.good &= r["refused"] == (not ok) and r["whole"]
        return ok

    @staticmethod
    def _gone(c):
        return (c[t.SPEED] > t.DESK_TRIM[0] or c[t.X_REG] > t.DESK_TRIM[1]
                or c[t.X_REG] < IDLE_LEAST or not c[PEDAL[0]] >> PEDAL[1] & 1)

    def step(self, n=1, cells=None):
        c = {**IDLE, **(cells or {})}
        for _ in range(n):
            self.ecu.run(burst=self.ecu.step & 15, cells=c)
            self.ecu.step += 1
            self.rule.step(not self._gone(c))
            self.same()

    def near(self, left=2):
        """The block's rest cut to `left` passes, by hand: the wait is not
        what is checked."""
        self.ecu.kam[LEFT - t.KAM[0]:LEFT - t.KAM[0] + 2] = left.to_bytes(2, "little")
        self.rule.left = left


def _order_checks(rnd):
    out = []
    with t.tel9():
        d = Desk()
        out.append(("an empty kept window at the boot: no setting, no order", d.good
                    and d.shown() == (0, 0, 0, 0)))
        d.ask(OP_TRY, 1, 0, 1, 2)
        d.step(600)
        out.append(("an order of two blocks of 256 passes, pass by pass: A, B, through, and "
                    "back to no setting", d.good and d.shown() == (0, THROUGH << 2, 0, 0)))
        d.ask(OP_TRY, 0x15, 0x02, 3, MOST_BLOCKS)
        seen = []
        while d.rule.runs:
            seen.append((d.ecu.can[NOW] & MOST - 1, d.ecu.can[BLOCK] >> 2))
            d.step(2)
            d.near()
            d.step(2)
        want = [((0x15, 0x02)[turn(n)], n) for n in range(MOST_BLOCKS)]
        out.append((f"an order of {MOST_BLOCKS} blocks: each its number, A and B by "
                    f"`turn()`, 32 of each; back to none at its end",
                    d.good and seen == want and len(seen) == MOST_BLOCKS
                    and sum(s == 0x15 for s, _ in seen) == MOST_BLOCKS // 2))
        # ---- what ends one
        good, why = True, []
        for c in ({t.SPEED: 1}, {t.X_REG: t.DESK_TRIM[1] + 1}, {t.X_REG: IDLE_LEAST - 1},
                  {PEDAL[0]: 0}, {t.X_REG: 0}):
            d.ask(OP_TRY, 1, 0, 4, 8)
            d.step(5)
            d.step(1, c)
            why.append(d.ecu.can[BLOCK] >> 2)
            d.step(3)
        d.ask(OP_TRY, 1, 0, 4, 8)
        d.step(5)
        d.ask(OP_TRY)
        stopped = d.ecu.can[BLOCK] >> 2
        out.append(("an order ends at once with the car moving, the engine over the limit, "
                    "under 400 rpm or still, the pedal pressed -- said so; and on a request",
                    d.good and why == [GONE] * 5 and stopped == ASKED and d.shown()[0] == 0))
        d.ask(OP_TRY, 1, 0, 4, 8)
        d.step(2)
        d.ecu.kam[t.T_N - t.KAM[0]] = 77
        d.ecu.kam[t.T_SETTLE - t.KAM[0]] = 32
        d.step()
        out.append(("while one runs the trim's window is begun anew every pass",
                    not d._kam(t.T_N)[0] and not d._kam(t.T_SETTLE)[0] and d.good))
        # ---- a request in the middle of an order, refused ones
        d.step(7)
        d.ask(OP_TRY, 3, 1, 9, 2)
        begun = d.shown()
        out.append(("another order in the middle of one begins at its own first block",
                    d.good and begun[:2] == (3 | RUNS, 0)))
        before, good = d.shown(), True
        for args in ((OP_TRY, MOST, 0, 4, 8), (OP_TRY, 0, 0x81, 4, 8), (OP_TRY, 1, 0, 0, 8),
                     (OP_TRY, 1, 0, 4, 0), (OP_TRY, 1, 0, 4, 3), (OP_TRY, 1, 0, 4, 66),
                     (OP_TRY, 1, 0, 0, 0), (OP_TRY, 0, 1, 0, 0), (OP_STAND, MOST, 0, 0, 0),
                     (OP_STAND, 1, 1, 0, 0), (OP_STAND, 1, 0, 1, 0), (OP_STAND, 1, 0, 0, 1)):
            good &= not d.ask(*args) and d.rule.runs
        out.append((f"refused, the order running on: a setting past {MOST - 1}, no length, no blocks, an "
                    "odd number or over 64 of them, a byte too many", d.good and good
                    and d.shown()[0] == before[0]))
        # ---- what the tuning's own requests take is taken by these
        d.ask(OP_TRY)
        good = not d.ask(OP_TRY, 1, 0, 4, 8, cells={PEDAL[0]: 0})
        good &= not d.ask(OP_TRY, 1, 0, 4, 8, running=False)
        out.append(("an order is refused with the pedal pressed and with the engine still",
                    d.good and good))
        import m59tune
        n = d.tune.n
        for c in ({t.SPEED: 3}, {t.X_REG: t.DESK_TRIM[1] + 1}):
            for args in ((OP_TRY, 1, 0, 4, 8), (OP_STAND, 1)):
                r = d.tune.ask(*args, running=True, cells={**IDLE, **c})
                good &= r["refused"] and d.shown() == (0, ASKED << 2, 0, 0)
        out.append(("refused with the car moving and the engine over the limit, an order and a "
                    "setting to keep", good and n > 0))
        # ---- frames that are nobody's, and one that came already
        d.ask(OP_TRY, 9, 2, 4, 8)
        d.step(3)
        last, good = d.tune.n, True
        spoiled = [bytearray(m59tune.request(OP_TRY, 200, 1, 0, 4, 8)) for _ in range(64)]
        for bit, f in enumerate(spoiled):
            f[bit >> 3] ^= 1 << (bit & 7)
        other = bytes((ord("S"),)) + m59tune.request(OP_TRY, 201, 1, 0, 4, 8)[1:7]
        none = m59tune.request(OP_TRY, 0, 1, 0, 4, 8)
        for f in (*map(bytes, spoiled), m59tune.request(OP_TRY, 202, 1, 0, 4, 8)[:7],
                  other + bytes((t.crc8(other),)), none,
                  m59tune.request(OP_TRY, last, 1, 0, 4, 8), m59tune.request(OP_STAND, last, 1)):
            d.tune.ask(0, frame=f, running=True, cells=IDLE)
            d.rule.step()
            r = d.tune.read()
            good &= d.same() and r["number"] == last and not r["refused"] and d.rule.runs
        d.tune.n = last
        out.append(("nobody's, the order running on as it was: a frame with any one of its 64 bits "
                    "turned, a short one, another's key, no number, a number taken already",
                    good))
        # ---- every value of every byte, and the operations nobody has
        good, took = True, [0, 0, 0, 0]
        for v in range(256):
            for k, args in enumerate(((OP_TRY, v, 0, 4, 8), (OP_TRY, 0, v, 4, 8),
                                      (OP_TRY, 1, 0, 4, v), (OP_STAND, v))):
                took[k] += d.ask(*args)
                good &= d.good
            good &= d.ask(OP_TRY, 1, 0, v, 8) == bool(v)
        good &= took == [MOST, MOST, MOST_BLOCKS // 2, MOST]
        d.ask(OP_STAND, 0)
        d.ask(OP_TRY, 9, 2, 4, 8)
        d.step(3)
        for op in (0x00, 0x70, 0x77, 0x78, 0x7F, 0xF4, 0xFF):
            r = d.tune.ask(op, 1, 0, 0, 0, running=True, cells=IDLE)
            d.rule.step()
            good &= r["refused"] and d.same() and d.rule.runs
        d.ask(OP_TRY)
        out.append((f"every value of A, of B, of the length, of the blocks and of a setting to "
                    f"keep: taken as the rule has it, {took[0]}, {took[1]}, 255, {took[2]} and "
                    f"{took[3]} of 256; an operation nobody has: refused, the order running on",
                    good and d.good))
        # ---- the trim's window where the setting changes (release 14; the audit's A022.6)
        def window(n=None):
            if n is not None:
                d.ecu.kam[t.T_N - t.KAM[0]] = n
                d.ecu.kam[t.T_SETTLE - t.KAM[0]] = t.TRIM_SETTLE
            return d._kam(t.T_N)[0], d._kam(t.T_SETTLE)[0]

        d.ask(OP_STAND, 0)
        good, fills = True, 0
        for n in range(0, 256, 256 // t.TRIM_WINDOW9):
            full = n, t.TRIM_SETTLE
            window(n)
            good &= d.ask(OP_STAND, 5) and window() == (0, 0)            # another, kept
            window(n)
            good &= d.ask(OP_STAND, 5) and window() == full              # the same again
            good &= not d.ask(OP_STAND, MOST) and window() == full       # refused
            good &= not d.ask(OP_TRY, 1, 0, 4, 3) and window() == full
            d.step(2)
            good &= window() == full                                     # no order: no pass's
            good &= d.ask(OP_TRY, 5, 5, 4, 8) and window() == (0, 0)     # an order, at once,
            window(n)                                                    # A the one in force
            d.step()
            good &= window() == (0, 0)                                   # and every pass of it
            window(n)
            good &= d.ask(OP_TRY) and window() == (0, 0)                 # a STOP
            window(n)
            good &= d.ask(OP_TRY) and window() == full                   # a STOP with none
            d.ask(OP_TRY, 5, 2, 4, 8)
            window(n)
            d.step(1, {t.SPEED: 1})                                      # its own end
            good &= window() == (0, 0) and not d.rule.runs
            window(n)
            good &= d.ask(OP_RESTORE) and window() == (0, 0)             # the image's own, 0
            window(n)
            good &= d.ask(OP_RESTORE) and window() == full               # and again: no change
            fills += 1
        d.ask(OP_TRY, 5, 2, 4, 8)
        d.step(2)
        window(40)
        d.ecu.kam[SUM - t.KAM[0]] ^= 1                                   # the order's figures lost
        d.rule.end(LOST)
        d.ecu.run(burst=d.ecu.step & 15, cells=IDLE)
        good &= window() == (0, 0) and d.same()
        out.append((f"the trim's half-made window is dropped where a request changes the "
                    f"setting in force, the settling begun again -- a setting kept, an order "
                    f"begun (whatever its A), a STOP, a RESTORE --, on every pass of an order "
                    f"and at its end, lost figures included; a request that changes nothing "
                    f"-- the same setting kept again, a STOP with no order, a RESTORE with "
                    f"nothing kept, a refused one -- leaves it as it stood: all {fills} "
                    f"fillings of the count", good and d.good and fills == t.TRIM_WINDOW9))
        d.ask(OP_STAND, 0)
        # ---- the kept setting
        d.ask(OP_STAND, 1)
        kept = d.shown()
        d.step(3)
        d.boot()
        out.append(("a setting kept: in force at once and at the next start, as "
                    f"{' '.join(f'{b:02X}' for b in pair(1, d.release))} at release {d.release}",
                    d.good and kept[0] == 1 and d.shown() == (1, 0, 0, IS_KEPT | 1)))
        d.ask(OP_TRY, 0, 2, 4, 8)
        d.step(5)
        d.step(1, {t.SPEED: 4})
        after = d.shown()
        d.ask(OP_TRY, 0, 2, 4, 8)
        d.step(5)
        d.boot()
        out.append(("an order falls back to the kept setting, not to none; the key off in the "
                    "middle of one leaves nothing of it",
                    d.good and after[0] == 1 and d.shown() == (1, 0, 0, IS_KEPT | 1)))
        # ---- the image's own, and a 0 kept against it
        empty = bytes(t.KAM[1] - t.KAM[0])
        x = Desk(kam=empty, own=1)
        good = x.shown() == (1, 0, 0, 0)
        x.ask(OP_TRY, 0, 2, 4, 8)
        good &= x.shown()[0] == RUNS
        x.ask(OP_TRY)
        good &= x.shown() == (1, ASKED << 2, 0, 0)
        x.ask(OP_STAND, 0, running=False)
        good &= x.shown() == (0, ASKED << 2, 0, IS_KEPT)
        x.boot()
        good &= x.shown() == (0, 0, 0, IS_KEPT)
        x.ask(OP_TRY, 9, 1, 4, 8)
        x.step(1, {t.SPEED: 4})
        good &= x.shown() == (0, GONE << 2, 0, IS_KEPT)
        x.ask(OP_STAND, 1)
        x.boot()
        good &= x.shown() == (1, 0, 0, IS_KEPT | 1) and x.good
        for own in range(MOST, 256):     # erased, or no setting: nought
            good &= Desk(kam=empty, own=own).shown() == (0, 0, 0, 0)
        out.append((f"an image that runs {words(1)} by itself: in force on an empty window and "
                    f"behind an order; a 0 kept against it stands over the key and behind an "
                    f"order too, the engine still or not; an erased byte is nought", good))
        # ---- the kept setting dropped: the image's own, whatever it is
        good = True
        for own in (0, 1, 49, RICH | 49):
            for s in (0, 1, 9, MOST - 1):
                for running in (False, True):
                    x = Desk(kam=empty, own=own)
                    x.ask(OP_STAND, s)
                    x.boot()
                    good &= x.shown() == (s, 0, 0, IS_KEPT | s)
                    for args in ((1,), (0, 1), (0, 0, 1), (0, 0, 0, 1), (MOST,)):
                        good &= not x.ask(OP_RESTORE, *args, running=running)
                    good &= x.shown() == (s, 0, 0, IS_KEPT | s)
                    good &= x.ask(OP_RESTORE, running=running)
                    good &= x.shown() == (own, ASKED << 2, 0, 0) \
                        and x._kam(KEPT, 2) == bytes(2)
                    x.boot()
                    good &= x.shown() == (own, 0, 0, 0) and x.good
            x = Desk(kam=empty, own=own)         # in an order: over, and the image's own
            x.ask(OP_STAND, 9)
            x.ask(OP_TRY, 0, 2, 4, 8)
            x.step(3)
            good &= x.ask(OP_RESTORE) and x.shown() == (own, ASKED << 2, 0, 0)
            good &= x.ask(OP_RESTORE) and x.shown() == (own, ASKED << 2, 0, 0)   # with none kept
            x.ask(OP_STAND, 9)                   # behind a damaged one: its mark gone as well
            x.ecu.kam[KEPT2 - t.KAM[0]] ^= 0x10
            x.boot()
            good &= x.shown() == (own, LOST << 2, 0, 0) and x._kam(KEPT2)[0] == LOST
            good &= x.ask(OP_RESTORE, running=False) and x._kam(KEPT, 2) == bytes(2)
            x.boot()
            good &= x.shown() == (own, 0, 0, 0) and x.good
            for c in ({t.SPEED: 3}, {t.X_REG: t.DESK_TRIM[1] + 1}):     # the car moving: refused
                x.ask(OP_STAND, 9)
                r = x.tune.ask(OP_RESTORE, running=True, cells={**IDLE, **c})
                good &= r["refused"] and x.shown()[0] == 9
        out.append(("a RESTORE drops the kept setting: the image's own in force at once and at "
                    "the next start, whichever it is, the engine still or at the idle, in an "
                    "order too, and a damaged one's mark with it; refused with a byte behind "
                    "it or the car moving, nothing changed", good))
        # ---- damage
        good = True
        for own in (0, 1):
            d = Desk(kam=empty, own=own)
            for s in (0, 1, 9, 63, RICH | 49, MOST - 1):
                for bit in range(16):
                    d.ask(OP_STAND, s)
                    d.ecu.kam[KEPT - t.KAM[0] + (bit >> 3)] ^= 1 << (bit & 7)
                    for _ in range(2):   # and at every key after it
                        d.boot()
                        good &= d.shown() == (own, LOST << 2, 0, 0)
            for b in range(256):
                for r in (d.release, 11):
                    k = bytearray(d.ecu.kam)
                    k[KEPT - t.KAM[0]:KEPT - t.KAM[0] + 2] = bytes((b, check(b, r)))
                    x = Desk(kam=k, own=own)
                    fits = r == d.release and IS_KEPT <= b < IS_KEPT + MOST
                    good &= x.good and x.shown()[0] == (b - IS_KEPT if fits else own)
                    good &= x.ecu.can[BLOCK] == (0 if fits or not b and not check(b, r)
                                                 else LOST << 2)
            good &= d.good
        out.append((f"a kept setting with any bit of its two bytes turned, of another release, or "
                    f"past {MOST - 1}: gone, the image's own in force, and said so at every key "
                    f"until the next STAND", good))
        d = Desk()
        good = True
        for turned in (NOW, NOW2):
            for bit in range(8):
                d.ask(OP_STAND, 1)
                d.ecu.can[turned] ^= 1 << bit
                d.ecu.run(burst=3, cells=IDLE)
                good &= d.shown() == (1, LOST << 2, 0, IS_KEPT | 1) and d.ecu.can[NOW2] == 0xFE
                d.rule.end(LOST)
                d.same()
        out.append(("the setting in force with any bit of its pair turned by nobody: the kept "
                    "one again within a pass, said so", good and d.good))
        good, longer = True, 0
        for cell in range(*CELLS):
            for bit in range(8):
                d.ask(OP_TRY, 9, 2, 5, 6)
                d.step(3)
                d.ecu.kam[cell - t.KAM[0]] ^= 1 << bit
                d.ecu.run(burst=3, cells=IDLE)
                if cell in (LEFT, LEFT + 1) and d.ecu.can[NOW] & RUNS:
                    d.rule.left = int.from_bytes(d._kam(LEFT, 2), "little")
                    longer = max(longer, d.rule.left)
                    d.ask(OP_TRY)
                    continue
                good &= d.shown() == (1, LOST << 2, 0, IS_KEPT | 1) and not any(
                    d._kam(CELLS[0], CELLS[1] - CELLS[0]))
                d.rule.end(LOST)
                d.same()
        for bit in range(2, 8):          # (the two under them do not hold what is written)
            d.ask(OP_TRY, 9, 2, 5, 6)
            d.step(3)
            d.ecu.can[BLOCK] ^= 1 << bit
            d.ecu.run(burst=3, cells=IDLE)
            good &= d.shown() == (1, LOST << 2, 0, IS_KEPT | 1)
            d.rule.end(LOST)
            d.same()
        out.append(("an order with any bit of its figures or of its block's number turned by "
                    "nobody: over within a pass, said so, the kept setting in force; one of the "
                    f"passes left: the same, or this block {longer} passes long, never more than "
                    "were asked for", good and d.good and longer <= 5 * UNIT))
        # ---- something foreign in the window
        k = bytearray(rnd.randrange(1, 256) for _ in range(t.KAM[1] - t.KAM[0]))
        x = Desk(kam=k, own=1).tune      # an image that runs another by itself, too
        good = x.ecu.can[t.OURS] != t.OURS_KEY and x.ecu.can[NOW] == 0 \
            and x.ecu.can[NOW2] == 0xFF and x.ecu.can[BLOCK] == 0
        for op, args in ((OP_TRY, (1, 0, 4, 8)), (OP_STAND, (1,)), (OP_RESTORE, ())):
            x.ask(op, *args, running=True, cells=IDLE)
        for _ in range(20):
            x.ecu.run(burst=1, cells=IDLE)
        out.append(("something foreign in the kept window: 0 in force, no request taken, not a "
                    "byte of it written", good and bytes(x.ecu.kam) == bytes(k)
                    and x.ecu.can[NOW] == 0))
    return out + _belt_checks()


def _belt_checks():
    """The camshaft's place held to its belt (`BELT_CALL`), from the hook in
    the ECU's own diagnoses to the instruction behind it, look by look on
    one memory: the filing and the taking back of the ECU's own as two
    stubs that note the call and turn the entry's bit."""
    import random
    out, rnd = [], random.Random(20)
    f = bytearray(_parts())
    for at, v in ((FILE, 1), (HEAL, 0)):
        a = Asm(at)
        a.stb_mem(E0, 0xD700), a.stb_mem(E5, 0xD701)
        a.ldb_imm(E5, 0x80 | v), a.stb_mem(E5, 0xD702)
        a.ldb_imm(E5, v), a.stb_mem(E5, t.BELT_BIT[0]), a.ret()
        c = a.finish()
        f[at:at + len(c)] = c
    f = bytes(f)
    good_at = {"rpm": 21, "turns": 0xAA, "own": 0, "flags": 0}

    def cpu_():
        return t._Banked(t._data6(f, {t.LATCH + 1: 0x37}), f)

    def go(cpu, place, rpm, turns, own, flags):
        """One look: what was called (None, `FILE`'s kind, 0 taken back)."""
        cpu.wb(t.X_REG, rpm), cpu.wb(t.CAM_TURNS, turns), cpu.wb(STARTING[0], flags)
        cpu.wb(0xC0F8, own), cpu.wb(t.CAM_PLACE, place), cpu.wb(0xD702, 0)
        cpu.run(m96dis.logical(BELT_HOOK), {m96dis.logical(BELT_HOOK) + 7}, 400)
        v = cpu.rb(0xD702)
        fine[0] &= cpu.sp == cpu.STACK and cpu.rb(t.LATCH + 1) == 0x37 and (
            not v or cpu.rb(0xD700) == t.BELT_ENTRY)
        return None if not v else cpu.rb(0xD701) if v & 1 else 0

    fine, good = [True], True
    for place in range(0, 178, 3):
        cpu, first, calls = cpu_(), None, 0
        for n in range(1, 2 * t.BELT_PASSES + 30):
            got = go(cpu, place, **good_at)
            if got is not None:
                calls, first = calls + 1, first or (n, got)
        kind = belt(place)
        good &= (first, calls) == (((t.BELT_PASSES, kind), 1) if kind else (None, 0))
        back = [go(cpu, 105, **good_at) for _ in range(3)]
        good &= back == [0 if kind else None, None, None]
    out.append((f"the camshaft's place: every place an edge can have, in the {t.BELT_BIT[0]:04X} "
                f"entry's own words -- at {t.BELT_LEAST} to {t.BELT_MOST} degCA nothing, out of it "
                f"filed once, at the look number {t.BELT_PASSES} and as the side says, and taken back once when "
                f"the edge is in its place again", good and fine[0]))
    good = True
    for bad in ({"rpm": t.BELT_RPM[0] - 1}, {"rpm": t.BELT_RPM[1]}, {"rpm": 160}, {"rpm": 0},
                {"turns": 0}, {"turns": 0xFF}, {"turns": 0x5A}, {"own": 1}, {"own": 2},
                {"flags": 1 << STARTING[1]}):
        cpu = cpu_()
        good &= not any(go(cpu, 0, **{**good_at, **bad}) is not None for _ in range(260))
        for _ in range(t.BELT_PASSES - 1):   # and one such pass begins the count anew
            good &= go(cpu, 123, **good_at) is None
        good &= go(cpu, 123, **{**good_at, **bad}) is None
        for _ in range(t.BELT_PASSES - 1):
            good &= go(cpu, 123, **good_at) is None
        good &= go(cpu, 123, **good_at) == t.BELT_LATE
        good &= go(cpu, 105, **{**good_at, **bad}) is None      # nor is it taken back in one
    for lo, hi in ((t.BELT_RPM[0], 0x55), (t.BELT_RPM[1] - 1, 0xAA)):
        cpu = cpu_()
        got = [go(cpu, 90, lo, hi, 0x20, 0) for _ in range(t.BELT_PASSES)]
        good &= got[:-1] == [None] * (t.BELT_PASSES - 1) and got[-1] == t.BELT_EARLY
    out.append((f"the camshaft's place is judged from {t.BELT_RPM[0] * 40} rpm to under "
                f"{t.BELT_RPM[1] * 40:,} alone, not while starting, with neither sender at fault and "
                f"the camshaft's level turning over; one look out of that and the count begins anew, "
                f"and a fault filed is not taken back in one", good and fine[0]))
    return out


def _pace_run(f, step, rpm, slot=0x3AE, ours=None, far=None):
    """The dashpot from its hook to the instruction behind it: the Cpu."""
    import m59tune
    rec = m59tune.record({m59tune.PACE_CELL: step}, m59tune.TEMP, 21)
    cpu = t._Banked(t._data6(f, {t.LATCH + 1: 0x38, t.X_REG: rpm, t.OURS: t.OURS_KEY if ours is None else ours,
                                 **{m59tune.TUNE + i: b for i, b in enumerate(rec)}, **(far or {})}), f)
    cpu.ww(0x1A, slot), cpu.ww(0x2A, 0x855A)
    for r in range(0xF0, 0x100, 2):
        cpu.ww(r, 0x1111 * (r - 0xEF & 15))
    cpu.was = bytes(cpu.m[0x20:0x100])
    cpu.n = cpu.run(m96dis.logical(PACE_HOOK), {m96dis.logical(PACE_HOOK) + 3}, 400)
    return cpu


def _hum_checks():
    """The knock control's decision from its hook, by slot, engine speed,
    the plate and the level, against the rule in words."""
    import random
    E0, FA, FC, FD, F1, F5, F0_ = 0xE0, 0xFA, 0xFC, 0xFD, 0xF1, 0xF5, 0xF0
    rnd, f, good, held, most = random.Random(21), _parts(), True, 0, 0
    at, back = m96dis.logical(KNOCK_HOOK), m96dis.logical(KNOCK_BACK)
    for n in range(12000):
        slot, flags = rnd.randrange(4), rnd.randrange(256)         # (the full-load flag among them: nothing by it)
        plate = rnd.choice((0, 34, 112, 119, 120, 121, 160, 255, rnd.randrange(256)))
        rpm = rnd.choice((0, 49, 50, 51, 62, 74, 75, 76, 125, rnd.randrange(256)))
        limit = rnd.choice((rnd.randrange(15, 60), rnd.randrange(256)))
        level = max(0, min(255, rnd.choice((limit, limit + 1, limit + limit // 4, limit + limit // 4 + 1,
                                           rnd.randrange(256)))))
        whole, cap, fc, number = rnd.randrange(256), rnd.choice((179, rnd.randrange(256))), rnd.randrange(128), n & 0xFF
        far = {FC: fc, 0x88: flags, HUM_PLATE[0]: plate, 0xA4: rpm, 0xD296: cap, t.HEARD_N: number, FA: whole, F5: level, F1: limit, FD: 0x77}
        was = {c: rnd.randrange(256) for c in range(t.K_COUNTS, t.K_COUNTS + 8)}
        cpu, count = _run(f, 3, at, (back,), {**far, **was}, ((E0, 2 * slot),))
        most = max(most, count)
        to = hum_limit(slot, rpm, plate, limit) if level > limit else limit
        sound, by = limit < level <= to, None
        if level > to:
            by = 0
        elif whole > cap:
            by = 1
        held += sound and by is None
        want = dict(was)
        if by is not None:
            want[t.K_COUNTS + 2 * slot + by] = was[t.K_COUNTS + 2 * slot + by] + 1 & 0xFF
            i = number + 1 & t.HEARD_ROOM - 1
            good &= (cpu.rb(t.HEARD_N) == (number + 1 & 0xFF) and cpu.rb(t.HEARD_LOUD + i) == level
                     and cpu.rb(t.HEARD_LIMIT + i) == to)
        else:
            good &= cpu.rb(t.HEARD_N) == number
        good &= (all(cpu.rb(c) == v for c, v in want.items()) and cpu.rb(FC) == fc | (0x80 if by is not None else 0)
                 and cpu.rb(FA) == (level if by is not None or sound else whole) and cpu.rb(F5) == level
                 and cpu.rw(E0) == 2 * slot and cpu.sp == cpu.STACK)
    return [(f"a knock decided: the ECU's own rule in every slot; cylinder 2's at {40 * HUM_RPM[0]:,} to "
             f"{40 * HUM_RPM[1]:,} rpm with the plate under {HUM_PLATE[1]} counts has to pass a quarter more, one that does not "
             f"({held} of 12,000) in no count and in no ring and its slot's reference led as by a knock, "
             f"{most} instructions at most", good and held > 100)]


def _pace_checks(img):
    """The dashpot's pace from its hook: without the original on two stubs
    in the place of the ECU's lookup, with it on the lookup itself."""
    out = []
    f = bytearray(_parts())
    for at, cell in ((PACE_LOOKUP, 0xD700), (PACE_LOOKUP_AT, 0xD701)):
        a = Asm(at)
        if at == PACE_LOOKUP:            # (six bytes of room)
            a.ldb_mem(0x1D, cell), a.ret()
        else:
            a.st_mem(E0, 0xD702), a.ldb_mem(0x1D, cell), a.ret()
        c = a.finish()
        f[at:at + len(c)] = c
    f, good, most = bytes(f), True, 0
    for step in range(8):
        for rpm in (20, 25, 60, 75, 76, 88, 99, 100, 150):
            for first, second in ((14, 9), (5, 16), (12, 12), (22, 22), (28, 28)):
                for ours in (None, 0):
                    cpu = _pace_run(f, step, rpm, ours=ours, far={0xD700: first, 0xD701: second, 0xD702: 0, 0xD703: 0})
                    far = bool(step) and rpm < PACE_TO and ours is None
                    cut = second * PACE_CUTS[min(step, 2)] * min(PACE_TO - rpm, 25) // 25
                    now = bytes(cpu.m[0x20:0x100])
                    changed = {0x20 + i for i, (x, y) in enumerate(zip(cpu.was, now)) if x != y}
                    good &= (cpu.rb(0x1D) == (min(first, second * 256 - cut + 128 >> 8) if far else first)
                             and cpu.sp == cpu.STACK and cpu.rw(0xD702) == (PACE_CURVE if far else 0)
                             and cpu.rb(t.LATCH + 1) == 0x38 and changed <= set(range(E0, 0xF0)) | {F5, F6, F7})
                    most = max(most, cpu.n)
    out.append((f"the dashpot's pace: with the cell at nought, at {PACE_TO * 40:,} rpm and over or with "
                f"something foreign in the window the ECU's own share; else the smaller of that and its "
                f"curve without the A/C cut by the step's part, a step over 2 as 2; bank 8 named again, "
                f"F5 to F7 alone changed beside the lookup's registers, {most} instructions at most "
                f"beside the lookup's", good))
    good = all(pace_share(s, 25, ac) <= pace_share(0, 25, ac) for s in (1, 2) for ac in (False, True)) and all(
        0 < pace_share(s, r) <= pace_share(s - 1, r) for s in (1, 2) for r in range(15, 160))
    out.append(("no step is ever quicker than the one before it, nor than the factory's", good))
    if img is not None:
        g, good, n = _parts(img), True, 0
        good &= all(bytes(img[at:at + 14]) == PACE_AXIS + bytes(c)
                    for at, c in ((0xB036, PACE_OWN), (0xB044, PACE_OWN), (0xB052, PACE_AC), (0xB060, PACE_AC)))
        good &= img[PACE_HOOK:PACE_HOOK + 3] == PACE_OLD
        for step in (0, 1, 2, 3, 7):
            for rpm in range(10, 200):
                for slot, ac in ((0x3AE, False), (0x3B0, True), (0x3B6, False), (0x3B8, True)):
                    cpu = _pace_run(g, step, rpm, slot)
                    good &= cpu.rb(0x1D) == pace_share(step, rpm, ac) and cpu.sp == cpu.STACK
                    n += 1
        out.append((f"the dashpot's pace on the ECU's own lookup, both of its curves and their copies, "
                    f"{n} points: `pace_share()` to the unit", good))
    return out


def _image_checks(img):
    """The places in the original: every hook's bytes, every place erased,
    and no jump of the ECU's into what is replaced."""
    out = []
    parts = placed()
    out.append(("in the original: " + ", ".join(f"{at:05X}-{at + len(c) - 1:05X}"
                                                for at, c, _ in parts) + " are erased flash",
                all(set(img[at:at + len(c)]) == {0xFF} for at, c, _ in parts)))
    hooks = {h: old for _, _, hk in parts for h, (old, _) in hk.items()}
    out.append((f"the {len(hooks)} places changed hold the instructions named: "
                + ", ".join(f"{h:05X}" for h in sorted(hooks)),
                all(img[h:h + len(old)] == old for h, old in hooks.items())))
    inside = set()
    for h, old in hooks.items():
        if h in fault_tables():          # the ECU's tables: no instruction stands there
            continue
        base = m96dis.logical(h)
        bank = h // 0x4000 if h >= 0xC000 else None
        for lo, hi in (((0x200, 0x400), (0x500, 0x1F00), (0x2000, 0xC000)) if bank is None
                       else ((bank * 0x4000, bank * 0x4000 + 0x4000),)):
            for i in m96dis.disasm(img, lo, hi):
                d = i.target
                if d is not None and base < d < base + len(old) and not h <= i.off < h + len(old):
                    inside.add((h, i.off))
        if bank is None:                 # the common area is reached from every bank
            for b in range(3, 16):
                for i in m96dis.disasm(img, b * 0x4000, (b + 1) * 0x4000):
                    if i.target is not None and base < i.target < base + len(old):
                        inside.add((h, i.off))
    out.append(("no jump or call of the ECU's goes into the middle of one"
                + ("" if not inside else f": {[(hex(a), hex(b)) for a, b in inside]}"),
                not inside))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--listing", action="store_true", help="the code as m96dis.py reads it")
    ap.add_argument("--image", metavar="ORIG", help="the places in the original image as well")
    args = ap.parse_args(argv)
    img = open(args.image, "rb").read() if args.image else None
    with t.tel9(), t.target():
        for at, code, hooks in placed():
            print(f"{at:05X}-{at + len(code) - 1:05X}  {len(code):4d} bytes"
                  + "".join(f", from {h:05X}" for h in hooks))
        if args.listing:
            f = _parts()
            for at, code, _ in placed():
                print()
                print(m96dis.listing(f, at, at + len(code)))
        good = True
        for what, ok in checks(img):
            print(f"{'ok    ' if ok else 'WRONG '} {what}")
            good &= ok
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
