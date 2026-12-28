#!/usr/bin/env python3
"""Two settings of the idle against each other in one stop: what the ECU's
own changing between them says.

Written 24/12/2026 with the image that changes them (release 12 on,
`ecu/m59try.py`; ecu/README.md, *The idle's settings, tried against each
other*). `ecutry.py --try A B` asks for the order; the ECU then goes A B B
A B A A B ... by itself and names the block and the setting on 0x6B6 three
times a second. This reads them off a capture, one still being written too.

    python tools/abtest.py CAPTURE --wheel            # the crank wheel's two constants
    python tools/abtest.py CAPTURE                    # what is there so far
    python tools/abtest.py CAPTURE --lang cs          # its last line for the car
    python tools/abtest.py CAPTURE CAPTURE2           # the same two settings in two stops
    python tools/abtest.py CAPTURE --pairs            # and every pair of blocks
    python tools/abtest.py CAPTURE --intake 30 45     # and the pairs by the intake air

**First the wheel** (`--wheel`, a warm stop at any setting). The settings
with the last tooth lean on the one before the ECU's mark, and
the wheel makes that tooth read quicker than the half turn before cylinders
1 and 4, slower before 2 and 3: two constants measured on this car and
built into the code (`m59try.WHEEL`). The ECU sends its timed spark in
eighths of that very tooth, so an ordinary idle shows both, from release 10
on; with the tooth in the spark its share is worked out of the byte first.
RIGHT, exit 0: each within `WHEEL_OFF` rpm of the one built in; NOT RIGHT,
exit 1: further off, or the two the wrong way round -- then the idle is put
at 0 (`ecutry.py --stand 0`) until the constants are read anew: the gain is
lost and the spark can stand 9 degrees apart between the halves; 2: not
enough heard. **And in an order, from its first block with the last tooth in
the spark**: the spark fired by half against the formula; the halves
`SPARK_APART` degrees apart and more is a STOP.

**How it is read.** The first `--drop` seconds of a block are left out.
Blocks 0 and 1, 2 and 3, ... are a pair, one of A and one of B, in turned
order: a pair's difference B less A is free of what drifts, and **the
error is the pairs' own scatter**, no model of the engine. **The radiator
fan is held apart**: it comes on by itself for some twenty seconds in
every hundred and calms the idle by more than a setting may; what it does
is measured inside the blocks that have it on and off, and that step is
taken off the strokes with it on. (Strokes set only against their like
would lose a pair in five: a short block can be the fan's whole.) Which
seconds are the fan's is `loadstep.py`'s to say (*The fan's seconds*,
below).

**What is read**: the scatter of the stroke-to-stroke step, the steady
pattern of the four strokes taken off (the figure with the least error,
the one the verdict goes by); `IdleHealth` over the block, unfiltered; the
falls of more than 8 and 10 rpm from one stroke to the next; the slow
swing, 0.5 to 1.2 Hz; the misfires the ECU counted; its spark and the
engine speed, which say what the change cost; **the lambda controller's
mean**, whose difference between two settings is how much richer the idle
runs in one than in the other -- what a `rich...` setting (release 13 on)
is for: with it B less A is the mixture's shift itself, the adaptation's
cells standing still inside one stop. **The misfires are no
yardstick between a setting with the last tooth and one without**: with
it the engine speed turns back a stroke sooner behind a weak burn, and
that turn is what the ECU's roughness is made of -- on the car (`135`,
25/12/2026) the roughness scattered a fifth more for a crank 15 % calmer,
and as many or more were counted (ecu/README.md, *Read on the car*; the
desk had said fewer); the row says so.

**The verdict**, one line at the end. *B calmer* (or A) where the steps or
`IdleHealth` part by more than the 99 % interval and the other does not
speak against it: the capture is looked at again and again while it grows,
so the usual 95 % would be fooled too often. *No difference* where the
steps' 90 % interval lies inside +-`--least` per cent (the usual test that
two things are alike). Else *not enough yet*, and about how long still.
Under eight pairs it is always that. **"No difference" is said of the
intake air the pairs ran in, and the line names it** (the audit's K02.1,
27/12/2026): `141`'s order ran at 48 to 63 degC and says nothing of a port
just cooled by a drive. **And it takes the pairs for independent**: on the
five orders of `135`-`142` the differences of neighbouring pairs go
together by -0.04 on average (-0.36 to +0.12, one of the five beyond
chance and that one the other way), so they are; but a verdict near its
margin is near it -- `141`'s interval reaches 4.4 of the 5, and with its
pairs put in twos at random it passes 5 one time in six.

**What it can see** (the warm stands of `94`-`132`, 353 minutes, read as if
an order had run in them with nothing changed): with blocks of 23 to 26 s
the steps part by some 9 % from one half of a pair to the other, so 25
minutes know them to 1.5 % (one standard error), `IdleHealth` to 2.9; with
blocks of a minute to 2.0 and 3.0, of two minutes to 2.9 and 3.7. The
fan not looked at: 2.0 and 4.3.

**By the intake air** (`--intake C ...`, 27/12/2026). An idle is roughest in
the first minutes after a drive, the intake air still cool, and a setting
may tell there alone (evidence.md S1, *What made release 13's stops calmer*):
the pairs in bands of the intake air -- each pair's own mean, 0x6B6's page
1 -- with `IdleHealth` and the steps for each, B less A and its 95 %
interval, **and a verdict of the band's own** (the audit's A021.1,
27/12/2026: the last line pools every temperature, so a "no difference"
there can hide a gain in the cool minutes, and a few cool pairs were being
read as an answer). By `IdleHealth`, one of five and never two:
*not enough* -- under `BAND_PAIRS` pairs, or the 95 % interval wider than
+-`BAND_LEAST` points; *B calmer* or *A calmer* -- the 95 % interval clear
of nought, and whether it also shows `BAND_LEAST` points, which is a
stronger thing to say; *alike* -- the 90 % interval inside +-`BAND_LEAST`;
*open* -- none of these. The pairs of an order differ by 3 to 7 points
from one to the next (`135`-`142`), which is why ten: seven points know the
difference to +-5.0 there. It is read once, at the order's end. The last
line stays the whole order's and says so. **A pair whose two blocks lie
either side of a band's edge** is in the band of its mean, and each band
says how many of its pairs are such.

**The fan's seconds** (`FAN_RULE`; the audit's A022.1, 27/12/2026, and
the owner's word of 28/12/2026). Two rules find the strokes that ran with
the radiator fan on. **`loadstep.py`'s** (`fan_by_steps()`): the torque
asked for, the injection, the fuel, the supply and the speed's dip weighed
together, a cycle kept where the coolant bears it out. **The supply's fall
alone** (`fan()`): the rule every order to `145` was read on. **The figures
and the verdict are made on a second either of them finds, from 28/12/2026**
(`FAN_RULE` "both", `joined()`; for some hours that day on `loadstep.py`'s
alone) -- changed before the next order was run, and no reading made before
it is read again: on release 13's stops the supply falls less with the fan
than it did (0.6 to 1.9 units for 2 to 3) and `fan()` finds some half of
the cycles (181 s of `142`'s order for 364, 8 of its 17 cycles not at all;
on `138` and `145` the two agree), and the strokes it leaves in make the
pairs noisier: the same 32 pairs know `IdleHealth`'s difference to +-1.4
points by `loadstep.py`'s rule for +-1.9 on `142`, +-1.9 for +-2.5 on
`141`. The report sets the supply's rule beside it: the seconds each finds
and both, and `IdleHealth` and the steps made again with nothing changed
but the list of the fan's spans -- for the whole order and, under
`--intake`, for each band with the verdict it would have. **That one
decides nothing**; where its verdict is another the report says so, and
that is said with the answer. **Neither rule finds every cycle** (read
28/12/2026, with the change): on `137`, release 12, it is `loadstep.py`'s
that misses 7 of the fan's 18 runs, each in its place in the rhythm of 83 s
-- the torque asked for and the injection did not step there, the supply
and the speed's dip did -- and the same 31 pairs know the difference to
+-2.0 points by it for the supply's +-1.2. **A second either rule finds**
is within 0.2 points of the better of the two on each of the six orders of `135`-`145` (+-2.0, 1.2, 2.2, 1.9, 1.3,
2.0 for `loadstep.py`'s 2.1, 2.0, 2.2, 1.9, 1.4, 2.1 and the supply's 1.8,
1.2, 2.2, 2.5, 1.9, 2.1) and changes no verdict (the owner's word,
28/12/2026; was `docs/proposals.md`'s F24): a third rule, chosen on those
six orders' errors and not on their signs, and a cycle both miss it misses
too. Neither rule is a switch on
the fan, and `loadstep.py`'s looks at the speed an order is to explain
(`--pairs`: every span with the rule that found it). It reads a warm
standing idle alone -- the oil and the coolant at `loadstep.WARM_C` and
over, the A/C off --, and a line says how much of an order lay outside
one, the fan not looked for there. **`pairs_of()` stays on the supply's
rule**: `lab/held.py` read `142`'s order through it by rules frozen before
the score was read (the audit's A019), and that reading is not to move.

**The first block** (A022.2). The order begins while the adapter's port
changes hands, so the capture has the first block's end alone -- 0.7 s of
23.0 on `138`, 13.3 and 13.7 on `141` and `142` -- and of that `--drop`
seconds are left out like any block's. A line says how much of it was
seen, how many of the order's pairs were read and which were not.
"""
import argparse
import math
import os
import statistics
import sys

import busframes
import canlog
import cylscan
import ecuframe
import m59try
from ecuframe import m59tel

DROP_S, LEAST = 5.0, 5.0
#: Strokes a block must have to be read, and a part of it with the fan on
#: or off; the blocks with both that its step is measured in; the pairs
#: before anything is said.
STROKES, PART, FAN_BLOCKS, PAIRS = 100, 40, 3, 8
#: A band of the intake air (`band_judged()`): the pairs it wants, and the
#: points of IdleHealth that are its precision and its margin.
BAND_PAIRS, BAND_LEAST = 10, 5.0
#: The first block is said to be cut short from this much of it missing: a
#: page that names the block comes every second or so.
FIRST_GONE_S = 2.0
DEADBAND = 3.0                          # rpm, IdleHealth's own (canfuel's idledips.py)
SWING = (0.5, 1.2)                      # Hz
WINDOW_S, RATE = 12.0, 20.0             # the swing's windows, half over each other, and its samples
#: The rule the fan's seconds are found by for the figures and the verdict
#: (the owner, 28/12/2026; was `docs/proposals.md`'s F19 and F24): "steps",
#: `fan_by_steps()`, loadstep.py's -- "supply", `fan()`, the one every order
#: to `145` was read on -- or "both", a second either of them finds
#: (`joined()`), the one in force. The rule in `BESIDE` is set beside
#: it and decides nothing.
FAN_RULE = "both"
#: A rule in the report's words: (English, Czech; its short name in each).
RULES = {"steps": ("loadstep.py's rule: torque, injection, fuel, supply and the speed's dip",
                   "pravidlo z loadstep.py: moment, vstřik, palivo, napětí a propad otáček",
                   "loadstep.py's rule", "pravidlo z loadstep.py"),
         "supply": ("the supply's fall alone, the rule every order to `145` was read on",
                    "jen pokles napětí, pravidlo všech střídání do `145`",
                    "the supply", "napětí"),
         "both": ("a second either rule finds", "vteřina, kterou najde aspoň jedno pravidlo",
                  "both rules together", "obě pravidla dohromady")}
BESIDE = {"steps": "supply", "supply": "steps", "both": "supply"}
#: Seconds of an order outside the idles `fan_by_steps()` reads, from which
#: the report says so.
UNREAD_S = 5.0
#: The fan in the supply (raw, 0.07 V a unit): this far under the level of
#: the minute and a half about it; looked for on the medians of 3.5 s.
FAN_DROP, FAN_HALF_S, FAN_LEVEL = 1.3, 45.0, 0.65
FAN_EDGE_S = 1.0                        # either side of its edges nothing is read
#: The wheel's check: the strokes of a half it wants, at these speeds; how
#: far a constant may stand from the one built in (rpm: from stop to stop
#: they moved by 0.5, with the A/C on by 2, over 840 rpm by 7); how far
#: apart the two halves' sparks may stand from their formula (degCA).
WHEEL_STROKES, WHEEL_RPM = 150, (765, 830)
WHEEL_OFF, SPARK_APART = 4.0, 2.0
HALVES = ("1 and 4", "2 and 3")         # by the place in the firing order, 1-3-4-2, even and odd

FIGURES = (
    ("steps", "the steps' scatter, rpm", "rozptyl kroků, ot/min", 2),
    ("health", "IdleHealth", "IdleHealth", 1),
    ("falls8", "falls over 8 rpm, of 1,000", "propady přes 8 ot/min, z 1 000", 1),
    ("falls10", "falls over 10 rpm, of 1,000", "propady přes 10 ot/min, z 1 000", 1),
    ("swing", "slow swing 0.5-1.2 Hz, rpm", "pomalé houpání 0,5-1,2 Hz, ot/min", 2),
    ("misf", "the ECU's misfires a minute", "vynechání podle jednotky, za min", 2),
    ("spark", "the spark, deg before TDC", "předstih, ° před HÚ", 2),
    ("rpm", "engine speed, /min", "otáčky, 1/min", 1),
    ("lambda", "the lambda controller, %", "lambda regulátor, %", 2),
)
#: The figures that are no share of their own level.
PLAIN = ("spark", "rpm", "lambda")


def blocks_of(second):
    """[[(its number, setting, from, to)] of every order seen]: a block
    from the first reading that names it to the last."""
    orders = []
    for t, s in busframes.trials(second):
        if not s["runs"]:
            if orders and orders[-1]:
                orders.append([])
            continue
        n = s["block"]
        if not orders or (orders[-1] and n < orders[-1][-1][0]):
            orders.append([])
        order = orders[-1]
        if order and order[-1][0] == n:
            order[-1][3] = t
        else:
            order.append([n, s["setting"], t, t])
    return [[tuple(b) for b in o] for o in orders if o]


def fan(second, t0, t1):
    """[(from, to)] with the radiator fan on between `t0` and `t1`, by the
    supply's fall."""
    got = [(t, v) for t, v in ecuframe.series(second, "supply") if t0 <= t <= t1]
    if len(got) < 20:
        return []
    ts = [t for t, _ in got]
    step = statistics.median(b - a for a, b in zip(ts, ts[1:])) or 0.36
    half, wide = max(1, round(1.75 / step)), max(5, round(FAN_HALF_S / step))
    v = [x for _, x in got]
    m = [statistics.fmean(sorted(v[max(0, i - half):i + half + 1])[half // 2:-(half // 2) or None])
         for i in range(len(v))]
    out = []
    for i, x in enumerate(m):
        near = sorted(m[max(0, i - wide):i + wide + 1])
        if x - near[int(FAN_LEVEL * (len(near) - 1))] < -FAN_DROP:
            if out and ts[i] - out[-1][1] < 3.0:
                out[-1][1] = ts[i]
            else:
                out.append([ts[i], ts[i]])
    return [(a - half * step / 2, b + half * step / 2) for a, b in out if 6.0 <= b - a <= 70.0]


def marks(rows, bursts, second, spans):
    """[(t, the setting in force, the place in the firing order, the half
    turn's speed at the mark before and at this one in quarters of a rpm,
    the spark's byte, `7E`, the speed asked for)] of every mark in `spans`
    that 0x6B4 and 0x280 showed whole: the frames of the second pass behind
    a mark and later hold its counter, its spark and its speed."""
    spark = {r.t: r.fields["spark"] for r in second if "spark" in r.fields}
    slow = {k: ecuframe.series(second, k) for k in ("spark_all", "idle_set")}
    tried = [(t, s["setting"]) for t, s in busframes.trials(second)] or [(-1, 0)]    # release 10: no page 9, no setting
    cells = [dict(at=0, seen=v) for v in (slow["spark_all"], slow["idle_set"], tried)]
    out, group, before, b = [], [], None, 0
    for r in rows:
        if r.page != busframes.FAST or r.t not in spark:
            continue
        place = r.fields["cyl"]
        if group and (place != group[-1][1] or r.t - group[-1][0] > 0.05):
            t, was, byte = group[-1]
            while b + 1 < len(bursts) and bursts[b + 1][0] <= t:
                b += 1
            near = min(bursts[b:b + 2], key=lambda x: abs(x[0] - t), default=(-9, 0))
            speed = round(4 * near[1]) if len(group) > 1 and abs(near[0] - t) < 0.006 else None
            if speed and before and any(a <= t < z for a, z in spans):
                have = []
                for c in cells:
                    while c["at"] < len(c["seen"]) and c["seen"][c["at"]][0] <= t:
                        c["at"] += 1
                    have.append(c["seen"][c["at"] - 1][1] if c["at"] else None)
                if None not in have:
                    out.append((t, have[2], was, before, speed, byte, have[0], have[1]))
            follows = (place - was) % 4 == 1 and r.t - group[0][0] < 0.06
            before, group = (speed if follows else None), []
        group.append((r.t, place, spark[r.t]))
    return out


def by_half(seen, tooth=None):
    """[(the last tooth less its half turn, rpm; the spark fired less the
    formula's, degCA; the strokes)] of the two `HALVES`, of `marks()` at
    settings with the last tooth in the spark (`tooth` True), without it
    (False), or at any (None)."""
    got = [([], []), ([], [])]
    for _, s, place, before, speed, byte, spark, target in seen:
        gain, half, _ = m59try.fields(s)
        if (tooth is not None and bool(gain) != tooth or not target
                or not WHEEL_RPM[0] <= speed / 4 <= WHEEL_RPM[1]):
            continue
        time = m59try.timed(before, spark, target, half)
        if not 64 < byte < 112:                       # held to the ECU's 8 and 14 teeth
            continue
        wheel, g = m59try.WHEEL[place & 1] / 4, gain
        # the spark is sent as 8 x time / the tooth, and the time has g x (tooth - ...) in it
        eighth = 125000 * (byte + 0.5)
        if g:
            p = time - g * (before / 4 + wheel)
            tooth_rpm = (math.sqrt(p * p + 4 * g * eighth) - p) / (2 * g)
        else:
            tooth_rpm = eighth / time
        if abs(tooth_rpm - speed / 4 - wheel) > 40:   # not a spark by time, or a mark lost
            continue
        foretold = (time + g * (speed - before) / 4) * (speed / 4 + wheel) / 125000
        got[place & 1][0].append(tooth_rpm - speed / 4)
        got[place & 1][1].append(0.75 * (byte + 0.5 - foretold))
    return [(statistics.fmean(a), statistics.fmean(b), len(a)) if a else (None, None, 0)
            for a, b in got]


def halves_line(got, lang, each):
    """`by_half()`'s two as one phrase, `each(k, its three)` the figure."""
    names = [h.replace(" and ", " a ") if lang == "cs" else h for h in HALVES]
    return ", ".join(f"{names[k]} {each(k, g)}" for k, g in enumerate(got))


def wheel(path, lang="en", out=sys.stdout, frames=None):
    """`--wheel`: the wheel's two constants as this capture's standing
    idles show them, beside the two built in; 0 right, 1 not right, 2 not
    enough heard."""
    if frames is None:
        frames = canlog.parse_file(path)
    rows, bursts, second = ecuframe.read_both(path, frames)
    spans = [(r.T[1], r.T[-1]) for r in cylscan.idle_runs(cylscan.read(path, frames))]
    got = by_half(marks(rows, bursts, second, spans))
    cs = lang == "cs"
    n = min(g[2] for g in got)
    if n < WHEEL_STROKES:
        print((f"KOLO ZATÍM NEPŘEČTENO: {n} zážehů na půlku kola, chce to {WHEEL_STROKES} při "
               f"{WHEEL_RPM[0]}-{WHEEL_RPM[1]} ot/min, stojící auto." if cs else
               f"THE WHEEL NOT READ YET: {n} sparks a half of it, {WHEEL_STROKES} wanted at "
               f"{WHEEL_RPM[0]}-{WHEEL_RPM[1]} rpm, standing."), file=out)
        return 2
    line = halves_line(got, lang, lambda k, g:
                       f"{number(g[0], 1, lang, True)} ({'v kódu' if cs else 'built in'} "
                       f"{number(m59try.WHEEL[k] / 4, 1, lang, True)})")
    turned = got[0][0] < got[1][0]
    right = not turned and all(abs(g[0] - m59try.WHEEL[k] / 4) <= WHEEL_OFF for k, g in enumerate(got))
    what = (f"poslední zub proti půlotáčce, ot/min: válce {line}; {n} zážehů na půlku" if cs else
            f"the last tooth less its half turn, rpm: cylinders {line}; {n} sparks a half")
    if right:
        print(f"KOLO SEDÍ: {what}." if cs else f"THE WHEEL IS RIGHT: {what}.", file=out)
        return 0
    why = (("půlky jsou prohozené" if cs else "the halves are the wrong way round") if turned else
           (f"víc než {WHEEL_OFF:.0f} ot/min vedle" if cs else f"more than {WHEEL_OFF:.0f} rpm off"))
    print(f"KOLO NESEDÍ, VOLNOBĚH NA 0 ({why}): {what}." if cs else
          f"THE WHEEL IS NOT RIGHT, THE IDLE TO 0 ({why}): {what}.", file=out)
    return 1


def swing_power(run, spans):
    """(the power of the engine speed in `SWING` over `spans` [(from, to)],
    rpm^2, the windows it is the mean of)."""
    n = int(WINDOW_S * RATE)
    hann = [0.5 - 0.5 * math.cos(2 * math.pi * (k + 0.5) / n) for k in range(n)]
    norm = sum(w * w for w in hann)
    bins = range(math.ceil(SWING[0] * WINDOW_S - 1e-9), math.floor(SWING[1] * WINDOW_S + 1e-9) + 1)
    waves = [[(math.cos(2 * math.pi * b * k / n), math.sin(2 * math.pi * b * k / n))
              for k in range(n)] for b in bins]
    got = []
    for a, z in spans:
        while a + WINDOW_S <= z + 0.5:
            i, _ = run.span(a - 0.2, z)
            i, x = max(i, 1), []
            for k in range(n):
                t = a + k / RATE
                while i + 1 < len(run) and run.T[i] < t:
                    i += 1
                p, q = run.T[i - 1], run.T[i]
                part = 0.0 if q <= p else min(max((t - p) / (q - p), 0.0), 1.0)
                x.append(run.R[i - 1] + part * (run.R[i] - run.R[i - 1]))
            mean = statistics.fmean(x)
            x = [(v - mean) * w for v, w in zip(x, hann)]
            got.append(sum(2 * (sum(v * c for v, (c, _) in zip(x, wave)) ** 2
                                + sum(v * s for v, (_, s) in zip(x, wave)) ** 2)
                           for wave in waves) / (n * norm))
            a += WINDOW_S / 2
    return (statistics.fmean(got) if got else None), len(got)


def cut_out(spans, holes, edge=FAN_EDGE_S):
    """`spans` without `holes` and `edge` seconds round each."""
    for a, b in holes:
        spans = [s for x, y in spans
                 for s in ((x, min(y, a - edge)), (max(x, b + edge), y)) if s[1] - s[0] > 1.0]
    return spans


def figures(run, spans, sparks, misfires, lambdas=()):
    """What a stretch says: ({figure: value}, the strokes in it); None
    under `PART` strokes. `lambdas`: the lambda controller, (t, %)."""
    step, held = [[], [], [], []], []
    for a, b in spans:
        i, j = run.span(a, b)
        for k in range(max(i, 1), j):
            if run.S[k] is not None and not run.cut[k]:
                step[k % 4].append(run.S[k])
                held.append(run.R[k])
    n = len(held)
    if n < PART or min(map(len, step)) < PART // 8:
        return None
    rest = [s - statistics.fmean(q) for q in step for s in q]
    power, windows = swing_power(run, spans)
    inside = lambda t: any(a <= t < b for a, b in spans)  # noqa: E731
    lit = [v for t, v in sparks if inside(t)]
    out = {"steps": math.sqrt(sum(r * r for r in rest) / (n - 4)),
           "health": 50 * statistics.fmean(max(0.0, abs(s) - DEADBAND) for q in step for s in q),
           "falls8": 1000 * sum(r < -8 for r in rest) / n,
           "falls10": 1000 * sum(r < -10 for r in rest) / n,
           "misf": 60 * sum(x for t, x in misfires if inside(t)) / sum(b - a for a, b in spans),
           "rpm": statistics.fmean(held)}
    if windows:
        out["swing"] = math.sqrt(power)
    if lit:
        out["spark"] = statistics.fmean(lit)
    loop = [v for t, v in lambdas if inside(t)]
    if loop:
        out["lambda"] = statistics.fmean(loop)
    return out, n


def without_fan(blocks):
    """{its number: ({figure: value}, the share of its strokes with the fan
    on)} of {number: (`figures()` with the fan off, on)}: what the fan does
    to each figure, the mean of the blocks that have both, taken off the
    strokes with it on -- or those left out where too few say it."""
    step = {}
    for key, *_ in FIGURES:
        both = [(on[0][key] - off[0][key], off[1] * on[1] / (off[1] + on[1]))
                for off, on in blocks.values() if off and on and key in off[0] and key in on[0]]
        if len(both) >= FAN_BLOCKS:
            step[key] = sum(d * w for d, w in both) / sum(w for _, w in both)
    out = {}
    for n, (off, on) in blocks.items():
        got = {}
        for key, *_ in FIGURES:
            parts = [(off[0][key], off[1])] if off and key in off[0] else []
            if on and key in on[0] and key in step:
                parts.append((on[0][key] - step[key], on[1]))
            if key == "swing" and parts or sum(w for _, w in parts) >= STROKES:
                got[key] = sum(v * w for v, w in parts) / sum(w for _, w in parts)
        if "steps" in got:
            out[n] = got, (on[1] if on else 0) / ((on[1] if on else 0) + (off[1] if off else 0))
    return out


def fan_by_steps(path, frames, t0, t1, idles=None):
    """[(from, to)] with the radiator fan on between `t0` and `t1` by
    `loadstep.fan_cycles()` -- the torque asked for, the injection, the
    fuel, the supply and the speed's dip weighed together -- the cycles the
    coolant bears out, at the warm standing idles `loadstep.stretches()`
    reads. `idles`: a list those idles are added to, [(from, to)]."""
    import loadstep
    data = loadstep.read(path, frames)
    found = loadstep.stretches(data)
    if idles is not None:
        idles += [(data["e"][i0][0], data["e"][i1 - 1][0]) for i0, i1 in found]
    return sorted((on, off) for i0, i1 in found
                  for on, off, cooled in loadstep.fan_cycles(data, i0, i1)
                  if cooled and off > t0 and on < t1)


def joined(one, two, apart=3.0):
    """The spans of `one` and of `two` [(from, to)] as one list: what either
    has, two spans no more than `apart` seconds from each other as one."""
    out = []
    for a, b in sorted(list(one) + list(two)):
        if out and a <= out[-1][1] + apart:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(x) for x in out]


def outside(idles, t0, t1):
    """The seconds between `t0` and `t1` in none of `idles` [(from, to)]:
    where `fan_by_steps()` did not look."""
    return (t1 - t0) - sum(max(0.0, min(b, t1) - max(a, t0)) for a, b in idles)


def together(one, two, t0, t1):
    """(the seconds of `one`, of `two`, of both) between `t0` and `t1`, and
    how many spans of `one` and of `two` the other has no second of."""
    def cut(spans):
        return [(max(a, t0), min(b, t1)) for a, b in spans if b > t0 and a < t1]
    one, two = cut(one), cut(two)
    both = sum(max(0.0, min(b, d) - max(a, c)) for a, b in one for c, d in two)
    alone = [sum(not any(min(b, d) > max(a, c) for c, d in other) for a, b in spans)
             for spans, other in ((one, two), (two, one))]
    return sum(b - a for a, b in one), sum(b - a for a, b in two), both, alone[0], alone[1]


def first_block(order, read):
    """What the capture has of an order's beginning: dict(first -- the
    number of the first block seen --, seen -- the seconds of it in the
    capture --, length -- a block's, from one's first reading to the next's;
    None with too few --, pairs -- how many of the order's pairs have both
    blocks in the capture --, unread -- [the first block's number] of those
    not in `read`)."""
    when = {n: t0 for n, _, t0, _ in order}
    steps = [when[n + 1] - when[n] for n in when if n + 1 in when]
    n0, _, t0, t1 = order[0]
    whole = [n for n in when if not n % 2 and n + 1 in when]
    return dict(first=n0, seen=(when[n0 + 1] if n0 + 1 in when else t1) - t0,
                length=statistics.median(steps) if len(steps) >= 3 else None,
                pairs=len(whole), unread=sorted(set(whole) - set(read)))


def pairs_of(path, drop=DROP_S, frames=None, rule="supply"):
    """[dict(a, b -- the two settings --, order, blocks -- (a's, b's) number
    --, fan -- the share of it in the two --, got -- {figure: (A, B)})] of a
    capture; what was seen: [(the order's settings, blocks, seconds)]; and
    `marks()` in the blocks with the last tooth in the spark. A pair's
    `intake` is the intake air's mean over its two blocks, degC, and `airs`
    the two blocks' own (A's, B's); None where the capture has none
    there. **The fan by the supply's rule unless `rule` says otherwise**,
    as it was when `lab/held.py` read `142`'s order through this (rules
    frozen before a score is read: the audit's A019); the report's own
    pairs are `orders_read()`'s, on `FAN_RULE`."""
    got = orders_read(path, drop, frames, rule)
    return got["pairs"], got["seen"], got["teeth"]


def orders_read(path, drop=DROP_S, frames=None, rule=None):
    """What the report is made of: dict(pairs -- as `pairs_of()`, the fan
    found by `rule` (`FAN_RULE` if None) --, seen, teeth -- `pairs_of()`'s
    other two --, rule, beside -- the pairs made again with the fan found by
    the rule `BESIDE` it and nothing else changed --, fans -- [(the order's first
    and last second, the supply's spans, `fan_by_steps()`'s)] --, unread --
    [the seconds of each order outside the idles `fan_by_steps()` reads] --,
    first -- [`first_block()` of each order])."""
    rule = rule or FAN_RULE
    if rule not in RULES:
        raise ValueError(f"no rule for the fan called {rule!r}: {', '.join(RULES)}")
    if frames is None:
        frames = canlog.parse_file(path)
    data = cylscan.read(path, frames)
    rows, bursts, second = ecuframe.read_both(path, frames)
    orders = blocks_of(second)
    if not orders:
        return dict(pairs=[], seen=[], teeth=[], rule=rule, beside=[], fans=[], unread=[], first=[])
    runs = cylscan.idle_runs(data)
    sparks = [(t, m59tel.scaled2("spark", v)) for t, v in ecuframe.series(second, "spark")]
    misfires = [x for got in ecuframe.misfires(rows).values() for x in got]
    lambdas = [(t, m59tel.scaled("lambda", v)) for t, v in ecuframe.series(rows, "lambda")]
    air = [(t, m59tel.scaled2("intake", v)) for t, v in ecuframe.series(second, "intake")]
    out, seen, again, fans_of, firsts, unread, idles = [], [], [], [], [], [], []
    with_tooth = marks(rows, bursts, second, [(t0 + 0.5, t1) for order in orders
                                              for _, s, t0, t1 in order if m59try.fields(s)[0]])
    by_steps = fan_by_steps(path, frames, orders[0][0][2] - FAN_HALF_S,
                            orders[-1][-1][3] + FAN_HALF_S, idles)

    def paired(o, order, a, b, fans):
        """The order's pairs with the fan on in `fans`."""
        got, read = [], {}
        for n, _, t0, t1 in order:
            run = next((r for r in runs if r.T[1] <= t0 + drop < r.T[-1]), None)
            if run is None or b is None:
                continue
            span = (t0 + drop, min(t1, run.T[-1]))
            on = [(max(x, span[0]), min(y, span[1])) for x, y in fans if y > span[0] and x < span[1]]
            read[n] = [figures(run, s, sparks, misfires, lambdas) for s in (
                cut_out([span], on),
                [(x + FAN_EDGE_S, y - FAN_EDGE_S) for x, y in on if y - x > 2 * FAN_EDGE_S])]
        read = without_fan(read)
        when = {n: (t0, t1) for n, _, t0, t1 in order}
        for n in range(0, max(read, default=-1) + 1, 2):
            if n in read and n + 1 in read:
                one, two = (n, n + 1) if not m59try.turn(n) else (n + 1, n)
                warm = [v for t, v in air if when[n][0] <= t < when[n + 1][1]]
                each = [[v for t, v in air if when[k][0] <= t < when[k][1]] for k in (one, two)]
                got.append(dict(a=a, b=b, order=o, blocks=(one, two),
                                intake=statistics.fmean(warm) if warm else None,
                                airs=tuple(statistics.fmean(x) if x else None for x in each),
                                fan=(read[one][1] + read[two][1]) / 2,
                                got={k: (v, read[two][0][k]) for k, v in read[one][0].items()
                                     if k in read[two][0]}))
        return got

    for o, order in enumerate(orders):
        settings = [{s for n, s, _, _ in order if m59try.turn(n) == w} for w in (0, 1)]
        if max(map(len, settings)) > 1:
            raise SystemExit(f"{path}: an order names more than two settings: read the capture")
        a, b = (next(iter(s), None) for s in settings)
        seen.append(((a, b), len(order), order[-1][3] - order[0][2]))
        fans = fan(second, order[0][2] - FAN_HALF_S, order[-1][3] + FAN_HALF_S)
        found = {"supply": fans, "steps": by_steps}
        found["both"] = joined(fans, by_steps)
        got = paired(o, order, a, b, found[rule])
        out += got
        again += paired(o, order, a, b, found[BESIDE[rule]])
        fans_of.append(((order[0][2], order[-1][3]), fans, by_steps))
        unread.append(outside(idles, order[0][2], order[-1][3]))
        firsts.append(first_block(order, [min(p["blocks"]) for p in got]))
    return dict(pairs=out, seen=seen, teeth=with_tooth, rule=rule, beside=again, fans=fans_of,
                unread=unread, first=firsts)


def student(p, df):
    """The two-sided `p` point of Student's t (0.95, 0.99) with `df`
    degrees of freedom: from the normal's by its expansion, within 3 % from
    three on."""
    z = statistics.NormalDist().inv_cdf(0.5 + p / 2)
    return (z + (z ** 3 + z) / (4 * df) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * df ** 2)
            + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * df ** 3))


def differences(pairs):
    """{figure: (A, B, B - A, the standard error, the pairs)} over the
    pairs, each counting alike; None for the error of a single one."""
    out = {}
    for key, *_ in FIGURES:
        got = [p["got"][key] for p in pairs if key in p["got"]]
        if not got:
            continue
        d = [b - a for a, b in got]
        out[key] = (statistics.fmean(a for a, _ in got), statistics.fmean(b for _, b in got),
                    statistics.fmean(d),
                    statistics.stdev(d) / math.sqrt(len(d)) if len(d) > 1 else None, len(d))
    return out


def judged(diff, least=LEAST):
    """("B", "A", "none" or "more", the pairs still wanted for "more")."""
    if "steps" not in diff or diff["steps"][4] < PAIRS:
        return "more", PAIRS - (diff["steps"][4] if "steps" in diff else 0)
    parts = []
    for key in ("steps", "health"):
        a, _, d, se, n = diff[key]
        parts.append((d, d / (student(0.99, n - 1) * se) if se else math.copysign(math.inf, d)))
    for sign, name in ((-1, "B"), (1, "A")):
        if (any(z * sign >= 1 for _, z in parts)
                and all(d * sign > 0 or abs(z) < 0.5 for d, z in parts)):
            return name, 0
    a, _, d, se, n = diff["steps"]
    reach = 100 * student(0.95, n - 1) * se / a
    if abs(100 * d / a) + 100 * student(0.90, n - 1) * se / a <= least:
        return "none", 0
    goal = max(least - abs(100 * d / a), abs(100 * d / a) / 1.4, 1.0)      # one of the two will do
    return "more", max(1, math.ceil(n * (reach / goal) ** 2) - n)


def number(v, digits, lang, signed=False):
    text = f"{v:{'+' if signed else ''},.{digits}f}"
    return text.replace(",", " ").replace(".", ",") if lang == "cs" else text


def air_of(pairs):
    """(the lowest, the highest) intake air of the pairs, degC, or None
    with none heard."""
    air = [p["intake"] for p in pairs if p.get("intake") is not None]
    return (min(air), max(air)) if air else None


def last_line(diff, least, pair_min, names, lang="en", air=None):
    """The verdict in a line. `air`: `air_of()` the pairs -- "no
    difference" names the intake air it was read in."""
    verdict, more = judged(diff, least)
    if "steps" not in diff:
        return ("ZATÍM MÁLO: žádný celý pár bloků." if lang == "cs" else
                "NOT ENOUGH YET: no whole pair of blocks.")
    f = lambda v, n=1: number(v, n, lang)  # noqa: E731
    a, b, d, se, n = diff["steps"]
    ha, hb = diff["health"][:2]
    reach = 100 * student(0.95, n - 1) * se / a if se is not None else float("nan")
    share = f"{'+' if d >= 0 else '−'}{f(abs(100 * d / a))} % ± {f(reach)}"
    names = {"A": f"A ({names[0]})", "B": f"B ({names[1]})"}
    if lang == "cs":
        what = f"kroky B proti A {share}, IdleHealth {f(ha)} → {f(hb)}, {n} párů bloků"
        where = "" if air is None else f", při sání {f(air[0], 0)} až {f(air[1], 0)} °C"
        return {"B": f"{names['B']} JE KLIDNĚJŠÍ: {what}.",
                "A": f"{names['A']} JE KLIDNĚJŠÍ, B neklidnější: {what}.",
                "none": f"ŽÁDNÝ ROZDÍL, který by stál za řeč (do {f(least, 0)} %{where}): {what}.",
                "more": f"ZATÍM MÁLO: {what}; ještě asi {max(1, round(more * pair_min))} min."}[verdict]
    what = f"the steps of B against A {share}, IdleHealth {f(ha)} -> {f(hb)}, {n} pairs of blocks"
    where = "" if air is None else f", at an intake air of {f(air[0], 0)} to {f(air[1], 0)} °C"
    return {"B": f"{names['B']} IS CALMER: {what}.",
            "A": f"{names['A']} IS CALMER, B rougher: {what}.",
            "none": f"NO DIFFERENCE worth having (within {f(least, 0)} %{where}): {what}.",
            "more": f"NOT ENOUGH YET: {what}; about {max(1, round(more * pair_min))} min more."}[verdict]


def no_yardstick(settings, lang="en"):
    """The words under the misfires' row where the two settings do not take
    the last tooth alike, else None."""
    if len({m59try.fields(s)[0] for s in settings if s is not None}) < 2:
        return None
    return ("není to měřítko: se zubem má neklid podle jednotky asi o pětinu větší rozptyl i při "
            "klidnější klice, napočítá jich stejně nebo víc" if lang == "cs" else
            "no yardstick here: with the last tooth the ECU's roughness scatters a fifth more "
            "for a calmer crank, and as many or more are counted")


def richer(settings, d, lang="en"):
    """The words under the lambda controller's row where the two settings
    differ in the probe's threshold (`m59try.rich()`), else None: B less A
    of the controller's mean is the idle's mixture richer in B."""
    if len({m59try.rich(s) for s in settings if s is not None}) < 2:
        return None
    f = number(d, 2, lang, True)
    return (f"práh sondy: volnoběh v B o {f} % paliva proti A (+ = bohatší)" if lang == "cs" else
            f"the probe's threshold: the idle in B on {f} % of fuel against A (+ = richer)")


def by_intake(pairs, edges):
    """[(lower edge or None, upper edge or None, `differences()` of the
    pairs whose intake air lies there)], the bands in order; a band with no
    pair left out, and the pairs with no intake air."""
    edges = sorted(edges)
    out = []
    for lo, hi in zip([None] + edges, edges + [None]):
        got = [p for p in pairs if p.get("intake") is not None
               and (lo is None or p["intake"] >= lo) and (hi is None or p["intake"] < hi)]
        if got:
            out.append((lo, hi, differences(got)))
    return out


def astride(pairs, edges, lo, hi):
    """How many of the band's pairs have one of their two blocks' own
    intake air (`airs`) outside it: a pair is in the band of its mean."""
    def inside(v):
        return v is not None and (lo is None or v >= lo) and (hi is None or v < hi)
    return sum(1 for p in pairs if inside(p.get("intake"))
               and not all(inside(v) for v in p.get("airs", (p["intake"],) * 2)))


def beside_lines(read, pairs, intake, least, lang="en"):
    """The fan by the rule the figures are not read on, beside the one they
    are (the audit's A022.1), in lines; [] where neither rule found the fan
    in any order. `read`: `orders_read()`'s of every capture, `pairs`: the
    report's own."""
    cs = lang == "cs"
    f = lambda v, n=1, signed=False: number(v, n, lang, signed)  # noqa: E731
    sums = [0.0, 0.0, 0.0, 0, 0]
    for got in read:
        for (t0, t1), one, two in got["fans"]:
            sums = [x + y for x, y in zip(sums, together(one, two, t0, t1))]
    if not sums[0] and not sums[1]:
        return []
    rule = read[0].get("rule", FAN_RULE)
    other = BESIDE[rule]
    long, short, mine = RULES[other][cs], RULES[other][2 + cs], RULES[rule][2 + cs]
    steps = RULES["steps"][2 + cs]
    again = [p for got in read for p in got["beside"]]
    lines = [(f"  větrák podle druhého pravidla ({long}; nerozhoduje):" if cs else
              f"  the fan by the other rule ({long}; it decides nothing):"),
             (f"    podle napětí zapnutý {f(sums[0], 0)} s, podle {steps} {f(sums[1], 0)} s, podle obou "
              f"{f(sums[2], 0)} s; úseků, které má jen jedno: napětí {sums[3]}, {steps} {sums[4]}" if cs else
              f"    on for {f(sums[0], 0)} s by the supply, {f(sums[1], 0)} s by {steps}, "
              f"{f(sums[2], 0)} s by both; spans only one has: the supply {sums[3]}, {steps} {sums[4]}")]

    def line(name, diff, word):
        parts = []
        for key, what in (("health", "IdleHealth B - A"),
                          ("steps", "kroky" if cs else "the steps")):
            if key not in diff:
                continue
            a, _, d, se, n = diff[key]
            scale = 1.0 if key == "health" else 100.0 / a
            reach = "" if se is None else f" ± {f(scale * student(0.95, n - 1) * se)}"
            parts.append(f"{what} {f(scale * d, 1, True)}{reach}{'' if key == 'health' else ' %'}")
        n = diff["steps"][4] if "steps" in diff else 0
        count = (f"{n} {'pár' if n == 1 else 'páry' if 1 < n < 5 else 'párů'}" if cs else
                 f"{n} pair{'' if n == 1 else 's'}")
        return f"    {name}: {count}, " + ", ".join(parts) + f" -- {word}"

    apart = []
    if intake:
        first = {(lo, hi): band_judged(d)[0] for lo, hi, d in by_intake(pairs, intake)}
        for lo, hi, diff in by_intake(again, intake):
            band = ((f"pod {hi:g} °C" if cs else f"under {hi:g} °C") if lo is None else
                    (f"od {lo:g} °C" if cs else f"{lo:g} °C and over") if hi is None else
                    (f"{lo:g} až {hi:g} °C" if cs else f"{lo:g} to {hi:g} °C"))
            lines.append(line(band, diff, band_words(diff, lang)))
            if first.get((lo, hi)) != band_judged(diff)[0]:
                apart.append(band)
    diff = differences(again)
    words = {"B": "B KLIDNĚJŠÍ", "A": "A KLIDNĚJŠÍ", "none": "ŽÁDNÝ ROZDÍL", "more": "ZATÍM MÁLO"} \
        if cs else {"B": "B CALMER", "A": "A CALMER", "none": "NO DIFFERENCE", "more": "NOT ENOUGH YET"}
    if diff:
        lines.append(line("celé střídání" if cs else "the whole order", diff,
                          words[judged(diff, least)[0]]))
        if judged(diff, least)[0] != judged(differences(pairs), least)[0]:
            apart.append("celé střídání" if cs else "the whole order")
    if apart:
        lines.append((f"    POZOR: podle druhého pravidla ({short}) vychází jinak: {', '.join(apart)}. "
                      f"Odpověď je ta podle prvního ({mine}); tohle se k ní řekne." if cs else
                      f"    NOTE: by the other rule ({short}) the verdict is another for: "
                      f"{', '.join(apart)}. The answer stays the first's ({mine}); this is said "
                      f"with it."))
    return lines


def unread_lines(read, lang="en"):
    """A line for each order with `UNREAD_S` seconds and more outside the
    warm standing idles `fan_by_steps()` reads: the fan was not looked for
    there by that rule."""
    cs = lang == "cs"
    lines = []
    for got in read:
        for ((t0, t1), _, _), gone in zip(got["fans"], got.get("unread", ())):
            if gone >= UNREAD_S:
                lines.append((
                    f"  POZOR: {number(gone, 0, lang)} s ze {number(t1 - t0, 0, lang)} s střídání není "
                    f"teplý volnoběh na místě (olej a voda od 85 °C, klimatizace vypnutá): větrák tam "
                    f"{RULES['steps'][3]} nehledá" if cs else
                    f"  NOTE: {number(gone, 0, lang)} s of the order's {number(t1 - t0, 0, lang)} are no "
                    f"warm standing idle (the oil and the coolant at 85 °C and over, the A/C off): "
                    f"{RULES['steps'][2]} does not look for the fan there"))
    return lines


def first_lines(read, lang="en"):
    """What the capture has of each order's beginning, and the pairs read
    (the audit's A022.2)."""
    cs = lang == "cs"
    f = lambda v: number(v, 1, lang)  # noqa: E731
    lines = []
    for got in read:
        for first in got["first"]:
            n = first["pairs"] - len(first["unread"])
            said = (f"přečteno {n} z {first['pairs']} párů" if cs else
                    f"{n} of {first['pairs']} pairs read")
            if first["unread"]:
                said += (", nepřečteny bloky " if cs else ", not read: blocks ") + ", ".join(
                    f"{k}-{k + 1}" for k in first["unread"])
            if first["first"]:
                lines.append((f"  prvních {first['first']} bloků střídání v záznamu není; {said}" if cs else
                              f"  the order's first {first['first']} blocks are not in the capture; {said}"))
            elif first["length"] is None or first["length"] - first["seen"] < FIRST_GONE_S:
                lines.append(f"  {said}")
            else:
                gone = first["length"] - first["seen"]
                lines.append((f"  první blok zachycen {f(first['seen'])} s z {f(first['length'])} "
                              f"({f(gone)} s před začátkem záznamu: předání portu); {said}" if cs else
                              f"  the first block seen for {f(first['seen'])} s of {f(first['length'])} "
                              f"({f(gone)} s of it before the capture: the port changing hands); {said}"))
    return lines


def band_judged(diff, pairs=BAND_PAIRS, least=BAND_LEAST):
    """(the verdict, the size) of one band by its IdleHealth: "few", "B",
    "A", "alike" or "open", exactly one; for B and A the size against
    `least` points -- "over" (the whole 95 % interval beyond it), "under"
    (the whole of it short of it) or "unsized" -- else None."""
    if "health" not in diff:
        return "few", None
    _, _, d, se, n = diff["health"]
    if n < pairs or se is None:
        return "few", None
    half = student(0.95, n - 1) * se
    if half > least:
        return "few", None
    if abs(d) > half:
        size = ("over" if abs(d) - half >= least else
                "under" if abs(d) + half < least else "unsized")
        return ("B" if d < 0 else "A"), size
    if abs(d) + student(0.90, n - 1) * se <= least:
        return "alike", None
    return "open", None


def band_words(diff, lang="en"):
    """`band_judged()` in words."""
    verdict, size = band_judged(diff)
    f = f"{BAND_LEAST:g}"
    if lang == "cs":
        sizes = {"over": f", a to o {f} bodů a víc", "under": f", ale o méně než {f} bodů",
                 "unsized": f"; jestli o {f} bodů, z toho neplyne"}
        return {"few": f"MÁLO (chce {BAND_PAIRS} párů a ± {f} bodů)",
                "B": "B KLIDNĚJŠÍ" + sizes.get(size, ""), "A": "A KLIDNĚJŠÍ" + sizes.get(size, ""),
                "alike": f"STEJNÉ (do {f} bodů)", "open": "NEROZHODNUTO"}[verdict]
    sizes = {"over": f", and by {f} points and more", "under": f", but by less than {f} points",
             "unsized": f"; whether by {f} points it does not say"}
    return {"few": f"NOT ENOUGH (wants {BAND_PAIRS} pairs and ± {f} points)",
            "B": "B CALMER" + sizes.get(size, ""), "A": "A CALMER" + sizes.get(size, ""),
            "alike": f"ALIKE (within {f} points)", "open": "OPEN"}[verdict]


def intake_lines(pairs, edges, lang="en"):
    """`by_intake()` in lines: a band, its pairs, IdleHealth and the steps,
    and the band's own verdict."""
    cs = lang == "cs"
    f = lambda v, n=1, signed=False: number(v, n, lang, signed)  # noqa: E731
    lines = []
    for lo, hi, diff in by_intake(pairs, edges):
        band = ((f"pod {hi:g} °C" if cs else f"under {hi:g} °C") if lo is None else
                (f"od {lo:g} °C" if cs else f"{lo:g} °C and over") if hi is None else
                (f"{lo:g} až {hi:g} °C" if cs else f"{lo:g} to {hi:g} °C"))
        parts = []
        for key, name in (("health", "IdleHealth"), ("steps", "kroky" if cs else "the steps")):
            a, b, d, se, n = diff[key]
            reach = "" if se is None else f" ± {f(student(0.95, n - 1) * se, 1 if key == 'health' else 2)}"
            digits = 1 if key == "health" else 2
            parts.append(f"{name} {f(a, digits)} -> {f(b, digits)} (B - A {f(d, digits, True)}{reach})")
        n = diff["steps"][4]
        count = (f"{n} {'pár' if n == 1 else 'páry' if n < 5 else 'párů'}" if cs else
                 f"{n} pair{'' if n == 1 else 's'}")
        over = astride(pairs, edges, lo, hi)
        if over:
            count += (f" ({over} z nich s blokem za hranicí pásma)" if cs else
                      f" ({over} of them with a block beyond the band's edge)")
        lines.append(f"    {band}: {count}, " + ", ".join(parts) + f" -- {band_words(diff, lang)}")
    if not lines:
        return []
    return [("  podle teploty sání (průměr páru, ± 95 %):" if cs else
             "  by the intake air (a pair's own mean, ± 95 %):")] + lines + [
        "  celé střídání, všechny teploty dohromady:" if cs else
        "  the whole order, every intake air together:"]


def tooth_held(teeth, lang="en"):
    """The first block's spark held to the formula: (True, the STOP line)
    where the spark with the last tooth in it is not the formula's, (False,
    the line that it is), None with too little fired to say."""
    cs = lang == "cs"
    halves = by_half(teeth, True)
    if min(n for *_, n in halves) < PART:
        return None
    line = halves_line(halves, lang, lambda k, g: f"{number(g[1], 1, lang, True)}°")
    apart = abs(halves[0][1] - halves[1][1])
    if apart >= SPARK_APART or max(abs(g[1]) for g in halves) >= SPARK_APART:
        return True, (f"STOP: předstih se zubem není, jaký má být (proti vzorci válce {line}). "
                      f"Sešlápnout plyn: střídání tím samo skončí; pak volnoběh na 0." if cs else
                      f"STOP: the spark with the last tooth in it is not the formula's (cylinders "
                      f"{line} later). Press the accelerator: the order ends by itself; then the "
                      f"idle to 0.")
    return False, (f"  předstih se zubem proti vzorci (+ = později): válce {line} — v pořádku"
                   if cs else
                   f"  the spark with the last tooth against its formula (+ = later): cylinders "
                   f"{line} -- as it should be")


#: The figures `brief()` gives the live page.
BRIEF = ("steps", "health", "falls8", "falls10")


def brief(path, drop=DROP_S, least=LEAST, lang="en"):
    """An order as the live page shows it while it runs (`livepage.py`, the
    order's box; `--json`): {names: A's and B's setting in words, pairs,
    rows: [{key, name, digits, a, b, d, reach}] of `BRIEF` -- B less A and its 95 %
    --, verdict: "B", "A", "none", "more" or "stop", last: the report's last
    line, or the STOP line}; None with no order of two settings in the
    capture, or with orders of more than one two."""
    read = orders_read(path, drop)
    two = {s for s, _, _ in read["seen"] if s[1] is not None}
    if len(two) != 1:
        return None
    names = [m59try.words(s) for s in next(iter(two))]
    diff = differences(read["pairs"])
    rows = []
    for key, en, czech, digits in FIGURES:
        if key in BRIEF and key in diff:
            a, b, d, se, n = diff[key]
            rows.append({"key": key, "name": czech if lang == "cs" else en, "digits": digits,
                         "a": round(a, digits), "b": round(b, digits), "d": round(d, digits),
                         "reach": None if se is None else round(student(0.95, n - 1) * se, digits)})
    whole = [(blocks, s) for _, blocks, s in read["seen"] if blocks > 1]
    pair_min = 2 * sum(s for _, s in whole) / sum(b for b, _ in whole) / 60 if whole else 2.0
    held = tooth_held(read["teeth"], lang)
    stop = held is not None and held[0]
    return {"names": names, "pairs": len(read["pairs"]), "rows": rows,
            "verdict": "stop" if stop else judged(diff, least)[0],
            "last": held[1] if stop else last_line(diff, least, pair_min, names, lang,
                                                   air_of(read["pairs"]))}


def report(paths, drop=DROP_S, least=LEAST, each=False, lang="en", out=sys.stdout, intake=()):
    """Prints the table and the verdict; the verdict's word, "stop" where
    the spark with the last tooth in it is not the formula's, or None with
    no order in the captures. `intake`: the edges of the intake air's bands,
    degC, the pairs read by. The fan's seconds by `FAN_RULE`, the other
    rule's reading beside."""
    pairs, orders, teeth, read = [], [], [], []
    for path in paths:
        read.append(orders_read(path, drop))
        got, seen, fired = (read[-1][k] for k in ("pairs", "seen", "teeth"))
        teeth += fired
        name = os.path.basename(path)
        for (a, b), blocks, seconds in seen:
            who = f"A {m59try.words(a)}" + ("" if b is None else f" against B {m59try.words(b)}")
            print(f"{name}: {who}, {blocks} blocks seen, {seconds / 60:.1f} min", file=out)
        pairs += got
        orders += seen
    if not orders:
        print("no order of two settings in the capture" if lang != "cs" else
              "v záznamu není žádné střídání dvou nastavení", file=out)
        return None
    two = {s for s, _, _ in orders if s[1] is not None}
    if len(two) > 1:
        raise SystemExit("the captures' orders are not of the same two settings: "
                         + ", ".join(f"{m59try.words(a)} / {m59try.words(b)}" for a, b in sorted(two)))
    names = [m59try.words(s) for s in next(iter(two))] if two else ["?", "?"]
    cs = lang == "cs"
    held = tooth_held(teeth, lang)
    if held is not None:
        print(held[1], file=out)
        if held[0]:
            return "stop"
    for line in first_lines(read, lang) + unread_lines(read, lang):
        print(line, file=out)
    if each:
        for p in pairs:
            a, b = p["got"]["steps"]
            print(f"  blocks {p['blocks'][0]:2d} (A), {p['blocks'][1]:2d} (B): steps {a:.2f} -> {b:.2f} "
                  f"({100 * (b / a - 1):+.1f} %), IdleHealth {p['got']['health'][0]:.1f} -> "
                  f"{p['got']['health'][1]:.1f}, the fan on in {100 * p['fan']:.0f} %", file=out)
        for got in read:
            for _, by_supply, by_steps in got["fans"]:
                for t0, t1, who in sorted([(x, y, RULES["supply"][2]) for x, y in by_supply]
                                          + [(x, y, RULES["steps"][2]) for x, y in by_steps]):
                    print(f"  the fan {t0:7.1f} to {t1:7.1f} s by {who}", file=out)
    diff = differences(pairs)
    if diff:
        print(f"  {'':34s}{'A':>9s}{'B':>9s}{'B - A':>9s}{'± 95 %':>9s}{'%':>8s}", file=out)
    for key, en, czech, digits in FIGURES:
        if key not in diff:
            continue
        a, b, d, se, n = diff[key]
        reach = "" if se is None else number(student(0.95, n - 1) * se, digits, lang)
        share = "" if key in PLAIN or a <= 0 else number(100 * d / a, 1, lang)
        print(f"  {czech if cs else en:34s}{number(a, digits, lang):>9s}{number(b, digits, lang):>9s}"
              f"{number(d, digits, lang):>9s}{reach:>9s}{share:>8s}", file=out)
        if key == "misf" and no_yardstick(next(iter(two)), lang):
            print(f"    ({no_yardstick(next(iter(two)), lang)})", file=out)
        if key == "lambda" and richer(next(iter(two)), d, lang):
            print(f"    ({richer(next(iter(two)), d, lang)})", file=out)
    bands = intake_lines(pairs, intake, lang) if intake else []
    extra = beside_lines(read, pairs, intake, least, lang)
    mine = RULES[read[0]["rule"]][2 + cs]
    # the bands, the other rule beside them, then the line that heads the verdict
    for line in bands[:-1] + extra + ([
            f"  celé střídání, všechny teploty dohromady, větrák podle {mine}:" if cs else
            f"  the whole order, every intake air together, the fan by {mine}:"] if bands else [
            f"  celé střídání, větrák podle {mine}:" if cs else
            f"  the whole order, the fan by {mine}:"] if extra else []):
        print(line, file=out)
    whole = [(blocks, s) for _, blocks, s in orders if blocks > 1]
    pair_min = 2 * sum(s for _, s in whole) / sum(b for b, _ in whole) / 60 if whole else 2.0
    print(last_line(diff, least, pair_min, names, lang, air_of(pairs)), file=out)
    return judged(diff, least)[0]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("captures", nargs="+", help="_z1 captures, one still being written too")
    ap.add_argument("--drop", type=float, default=DROP_S, metavar="S",
                    help="seconds of each block left out behind the change (default %(default).0f)")
    ap.add_argument("--least", type=float, default=LEAST, metavar="PCT",
                    help="the steps' difference that would be worth having (default %(default).0f %%)")
    ap.add_argument("--wheel", action="store_true",
                    help="the wheel's two constants as the capture's standing idles show them: "
                         "exit 0 right, 1 not right, 2 not enough heard")
    ap.add_argument("--pairs", action="store_true", help="every pair of blocks as well")
    ap.add_argument("--intake", type=float, nargs="+", default=(), metavar="C",
                    help="the pairs by the intake air as well, in bands with these edges, degC")
    ap.add_argument("--lang", choices=("en", "cs"), default="en")
    ap.add_argument("--json", action="store_true",
                    help="the first capture's order as the live page shows it (`brief()`), "
                         "as JSON; null with none")
    a = ap.parse_args(argv)
    # The last line's minus is U+2212, which a Windows console or file in
    # cp1250 has not: the Czech report died on it at the car (25/12/2026).
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.wheel:
        return max(wheel(path, a.lang, sys.stdout) for path in a.captures)
    if a.json:
        import json
        print(json.dumps(brief(a.captures[0], a.drop, a.least, a.lang), ensure_ascii=False))
        return 0
    return 0 if report(a.captures, a.drop, a.least, a.pairs, a.lang,
                       sys.stdout, a.intake) not in (None, "stop") else 1


if __name__ == "__main__":
    sys.exit(main())
