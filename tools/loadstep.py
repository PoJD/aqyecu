#!/usr/bin/env python3
"""What a load switched on does to the warm idle: the radiator fan's cycles
found on the bus, and the scatter, the deep falls and IdleHealth with it off
and on.

Written 24/12/2026 for `docs/engine-health/evidence.md` S1, *The electrical
load*, and `docs/proposals.md` A8. At a warm standing idle the electric
radiator fan comes on by itself for about 20 s every 75 to 140 s, and the
engine runs calmer while it does: the stroke-to-stroke scatter falls at once
to 0.83 of itself (`BEFORE_REPAIR`: 186 cycles of the 26 captures of `94` to
`132` that hold one), and is back within a second of its going off. Whatever
is behind it, it is the same engine a few seconds apart, so the ratio needs no
earlier capture to be read against. **Run it after a repair of the ribbed
belt's drive** (the tensioner, a pulley, the belt, the alternator): a ratio of
1 says that the load no longer changes anything, one near `BEFORE_REPAIR` that
the repair did not touch what does this.

**The cycles** are found from what every capture carries -- the torque the
ECU asks for (0x280 b7), the injection time (0x288 b6) and the fuel counter
(0x480), which step up while the fan runs, and the dip of the engine speed
as it comes on -- and from the ECU's supply and its load A6 where the image
sends them (0x6B0/0x6B1, or a `-tel9` image's 0x6B6; `ecuframe.py`). The
coolant is **not used to find one**: a cycle is kept when the coolant then
says the same, over `HOT_C` at its top and falling `COOLED_K` after it.

**What is read** (one value of 0x280's speed a half turn, one stroke; the
stroke count is `cylscan.py`'s):

* **the scatter**: the standard deviation of each stroke's speed less its
  forecast from the four strokes before it and its cylinder's own mean --
  what the engine did that its past did not say. The forecast is fitted once
  to the whole stretch, the same for both states;
* **the falls**: strokes more than 8 and more than 10 rpm under the
  forecast, per thousand;
* **IdleHealth** on `idledips.py`'s scale: 50 times the mean step from one
  value to the next less its dead band. The converter's own number rounds
  down as it goes and stands about 5 higher.

**Off** is `BEFORE_S` before the switch-on and `AFTER_S` after the
switch-off, **on** the time between without its first `ON_SKIP_S` and its last
`ON_END_S` seconds. The error is the spread over the cycles (one capture) or
over the captures (`BY_CAPTURE` and more of them) drawn again and again, and
never under what the count of strokes alone gives. **The control** beside it
is the time after against the time before, the load off in both: a ratio
away from 1 there says that the capture is not to be trusted. **The fuel a
stroke** (0x480's counter) says that the load was there: about 3 to 4 % more
with the fan on.

**A cure shows in two figures**: the ratio at 1 *and* the scatter with the
fan off come down to what it was with it on: 2.45 to 2.88 rpm off and 2.04 to
2.39 on (`BEFORE_OFF`, `BEFORE_ON`) over the 16 captures with five cycles and
more, about ten minutes, among those 26 (`94`, `97` to `101`, `107` to `115`,
`130`). The ratio at 1 with the scatter still high would say that the calm
under load is gone, not the roughness.

⚠ **Only in the everyday state.** With another sizeable load on, the fan
seems to do nothing more: 0.99 +- 0.06 on `53` (the rear window's heater,
blower 3 or 4; the fan alone there 0.85 +- 0.03) and 1.03 +- 0.04 on the four
cycles of `85`'s last stop whose fuel says that the loads were on (the fifth,
without them: 0.74; few cycles, two captures). Such a stop looks like a cure
in both figures and nothing here tells the two apart: after a repair the same
loads are to be on as before it, and the part of a capture with others is
left off with `--until`.

    python tools/loadstep.py CAPTURE...             the fan, capture by capture and together
    python tools/loadstep.py CAPTURE... --cycles    every cycle as well, and the steps found
                                that are not the fan's: a load by hand is among them
    python tools/loadstep.py CAPTURE --until 5270   without the end of it, where other loads were on
    python tools/loadstep.py CAPTURE --on 3085.5-3127 --on 3271-3319
                                a load switched by hand, by the capture's seconds (these are
                                the rear window's heater on `53`)
    python tools/loadstep.py CAPTURE... --ac        the A/C compressor's switchings, from the bus

**A load by hand** may be as short as ten seconds, the longest a steering is to
be held near its stop (`docs/proposals.md` A8). Five such holds are read to
about +-0.04: of the fan's own runs on six captures the first ten seconds
alone, five at a time, gave 0.85 +- 0.04, and ten seconds with nothing on
0.98 +- 0.04. One that has the fan in it, or no quiet half minute on either
side, is not read, and the tool says so.

What it does not do: it does not say **why** the load calms the engine, it
names no part, and it does not tell the fan from another load of its size
switched on for the fan's length (the coolant would have to agree). A drive,
a cold engine, the A/C on (but with `--ac`) and an injector pulled
(`cylscan.KNOWN_CUTS`) are not read. With `--on` and `--ac` the fan's own
cycles are cut out of both sides; the A/C runs the fan with it, so its ratio
is of the two together. The compressor lifts the speed to some 1,000 rpm as
it comes on and it takes about 25 s to settle, so the A/C is read over its
last `AC_LAST_S` seconds alone, from `AC_SETTLE_S` after its coming on or the
car's stopping.

Read only. Standard library only."""
from __future__ import annotations

import argparse
import bisect
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canlog    # noqa: E402
import cylscan   # noqa: E402
import ecuframe  # noqa: E402
import idledips  # noqa: E402

#: The scatter's ratio on/off before any repair made for it, by this tool, and
#: its error over captures: 186 cycles of `94`, `97` to `101`, `103`, `107` to
#: `115`, `120` to `122`, `124`, `126` to `130` and `132`.
BEFORE_REPAIR = (0.834, 0.005)
#: The scatter with the fan off and with it on, rpm: the lowest and the highest
#: of those with five cycles and more, 16 (`94`, `97` to `101`, `107` to `115`,
#: `130`).
BEFORE_OFF, BEFORE_ON = (2.45, 2.88), (2.04, 2.39)

#: A warm idle: the oil and the coolant at least this, degC.
WARM_C = 85.0
#: A stretch shorter than this holds no cycle with its two sides, s.
MIN_STRETCH_S = 60.0

#: Step of the grid the cycles are looked for on, s.
GRID_S = 0.25
#: What the fan adds to each channel, its unit: 0x280 b7 in bits, 0x288 b6 in
#: bits, the fuel counter in ul/s, the ECU's load A6 in bits, the supply in V
#: (it falls), measured on `98`.
UNIT = {"b7": 2.1, "inj": 1.6, "fuel": 9.5, "load": 1.05, "supply": -0.115}
#: How much each channel weighs for the switch-off.
OFF_WEIGHT = {"b7": 1.0, "inj": 0.7, "fuel": 0.7, "load": 1.0, "supply": 3.0}
#: The usual dip of the speed as the fan comes on, rpm, and the least taken.
DIP_RPM, MIN_DIP_RPM = 13.0, 5.0
#: A switch-on: the step in the channels (a fan is 1) and the dip together.
MIN_JOINT, MIN_STEP = 1.15, 0.45
#: Two switch-ons are at least this far apart, s.
APART_S = 25.0
#: How long the fan runs, s, and how long after the switch-on its end is
#: looked for.
FAN_S = (12.0, 33.0)
LOOK_S = (8.0, 45.0)
#: The coolant of a true cycle: its top, and its fall after, degC and K.
HOT_C, COOLED_K = 98.0, 1.4

#: The time read, s: with the load on, off its start and off its end ...
ON_SKIP_S, ON_END_S = 4.0, 1.0
#: ... before the switch-on (from, to), and after the switch-off (from, to).
BEFORE_S, AFTER_S = (32.0, 2.0), (22.0, 52.0)
#: No time before is read this soon after the last switch-off, s.
CLEAR_S = 18.0
#: The least of each, s.
MIN_ON_S, MIN_OFF_S = 8.0, 10.0
#: ... and of a load switched by hand (`--on`): the steering is not held at its
#: stop for longer than ten seconds, of which five are read.
MIN_HAND_S = 4.0
#: A step found and a switching asked for are the same one within this, s.
SAME_S = 3.0
#: The A/C: how long the speed takes to settle after it comes on (or after the
#: car stops with it on), and how much of its end is read, s.
AC_SETTLE_S, AC_LAST_S = 25.0, 60.0

#: Strokes the forecast looks back, and the residual (robust standard
#: deviations) past which a stroke does not steer the fit.
LAGS, CLIP = 4, 6.0
#: The depths the falls are counted at, rpm.
FALLS = (8.0, 10.0)
#: From this many captures on the error is their spread, not the cycles'.
BY_CAPTURE = 5
DRAWS = 400


# --- reading ----------------------------------------------------------------

def read(path, frames=None):
    """`cylscan.read()`'s data and the channels the cycles are found by:
    {"b7", "inj", "fuel_ul", "load", "supply", "clt"}, each [(t, value)]; t
    in seconds from the capture's first frame."""
    if frames is None:
        frames = canlog.parse_file(path)
    data = cylscan.read(path, frames)
    t0 = frames[0].ts_ms
    b7, inj, clt = [], [], []
    for f in frames:
        if f.can_id == 0x280 and len(f.data) >= 8:
            b7.append(((f.ts_ms - t0) / 1000.0, f.data[7]))
        elif f.can_id == 0x288 and len(f.data) >= 7:
            t = (f.ts_ms - t0) / 1000.0
            inj.append((t, f.data[6]))
            clt.append((t, f.data[1] * 0.75 - 48.0))
    fuel, total, last = [], 0, None
    for t, v in data["fuel"]:
        if last is not None:
            total += (v - last) & 0x7FFF
        last = v
        fuel.append((t, total))
    rows, _, second = ecuframe.read_both(path, frames)
    data.update(b7=b7, inj=inj, clt=clt, fuel_ul=fuel,
                load=[(r.t, r.fields["load"]) for r in rows if "load" in r.fields],
                supply=[(r.t, r.fields["supply"] * 0.07) for r in second
                        if "supply" in r.fields])
    return data


def stretches(data, with_ac=False, min_s=MIN_STRETCH_S, until=None):
    """[(i0, i1)] of data["e"]: the car standing, the pedal released, the
    engine warm and at the idle, the A/C off (unless `with_ac`), without a
    break, before `until` and no injector known to be pulled."""
    e = data["e"]
    at_idle = sorted(x[2] for x in e if 700.0 < x[1] < 900.0)
    rest = at_idle[len(at_idle) // 2] if at_idle else 38
    cut = cylscan.KNOWN_CUTS.get(data.get("file"))
    oil, clt, ac = Held(data["oil"]), Held(data["clt"]), Held(data["ac"])
    out, start, last = [], None, None
    for i, (t, rpm, thr, spd) in enumerate(e):
        ok = (cylscan.IDLE_RPM[0] <= rpm <= cylscan.IDLE_RPM[1] and thr <= rest + 1
              and spd <= cylscan.GATE_SPEED_MMH
              and (oil.at(t) or 0.0) >= WARM_C and (clt.at(t) or 0.0) >= WARM_C
              and (with_ac or not ac.at(t)) and (until is None or t < until)
              and not (cut and cut[0][0] - 1.0 < t < cut[0][1] + 1.0))
        if start is not None and (not ok or t - last > cylscan.MAX_GAP_S):
            if last - e[start][0] >= min_s:
                out.append((start, i))
            start = None
        if ok and start is None:
            start = i
        last = t
    if start is not None and last - e[start][0] >= min_s:
        out.append((start, len(e)))
    return out


class Held:
    """The last value of [(t, value)] at a time that only moves on."""

    def __init__(self, pairs):
        self.pairs, self.i = pairs, 0

    def at(self, t):
        p = self.pairs
        while self.i + 1 < len(p) and p[self.i + 1][0] <= t:
            self.i += 1
        return p[self.i][1] if p else None


# --- the fan's cycles -------------------------------------------------------

def gridded(pairs, t0, n):
    """The mean of [(t, value)] in each `GRID_S` from t0 on, `n` of them, an
    empty one filled from the one before (at the start the one after); None
    without a value."""
    s, c = [0.0] * n, [0] * n
    for t, v in pairs[bisect.bisect_left(pairs, (t0,)):]:
        k = int((t - t0) / GRID_S)
        if k >= n:
            break
        s[k] += v
        c[k] += 1
    first = next((k for k in range(n) if c[k]), None)
    if first is None:
        return None
    out, last = [], s[first] / c[first]
    for k in range(n):
        if c[k]:
            last = s[k] / c[k]
        out.append(last)
    return out


def rate(pairs, t0, n):
    """The rise a second of a counter [(t, total)] in each `GRID_S`."""
    ts = [p[0] for p in pairs]
    at = []
    for k in range(n + 1):
        t = t0 + k * GRID_S
        i = bisect.bisect_right(ts, t)
        if i == 0 or i == len(ts):
            at.append(pairs[min(i, len(ts) - 1)][1] if ts else 0.0)
            continue
        (ta, a), (tb, b) = pairs[i - 1], pairs[i]
        at.append(a + (b - a) * (t - ta) / (tb - ta) if tb > ta else b)
    return [(b - a) / GRID_S for a, b in zip(at, at[1:])]


class Means:
    """Means over windows of a list, by its running sum."""

    def __init__(self, x):
        self.sum = [0.0]
        for v in x:
            self.sum.append(self.sum[-1] + v)

    def over(self, a, b):
        return (self.sum[b] - self.sum[a]) / (b - a)


def cells(seconds):
    return int(round(seconds / GRID_S))


def fan_cycles(data, i0, i1):
    """[(on, off, the coolant agrees)] in e[i0:i1], by the module's rule."""
    e = data["e"]
    t0, n = e[i0][0], int((e[i1 - 1][0] - e[i0][0]) / GRID_S)
    if n < cells(45.0):
        return []
    rpm = Means(gridded([x[:2] for x in e[i0:i1]], t0, n))
    ch = {}
    for name in UNIT:
        pairs = data["fuel_ul" if name == "fuel" else name]
        x = None
        if pairs:
            x = rate(pairs, t0, n) if name == "fuel" else gridded(pairs, t0, n)
        if x is not None:
            ch[name] = Means(x)
    # the switch-on: each channel's step, weighed by how quiet it is
    lo, hi, after = cells(10.0), n - cells(11.0), cells(1.0)
    step, weight = [0.0] * n, 0.0
    for name, m in ch.items():
        d = [(m.over(i + after, i + cells(11.0)) - m.over(i - lo, i)) / UNIT[name]
             for i in range(lo, hi)]
        if len(d) < 50:
            continue
        mid = sorted(d)[len(d) // 2]
        sd = max(1.4826 * sorted(abs(v - mid) for v in d)[len(d) // 2], 0.12)
        weight += 1.0 / sd ** 2
        for i, v in enumerate(d):
            step[lo + i] += v / sd ** 2
    found = []
    for i in range(lo, hi):
        s = step[i] / weight if weight else 0.0
        dip = rpm.over(i - cells(8.0), i) - rpm.over(i, i + cells(2.5))
        joint = min(max(s, -1.0), 2.0) + min(max(dip, -10.0), 20.0) / DIP_RPM
        if joint >= MIN_JOINT and s >= MIN_STEP and dip >= MIN_DIP_RPM:
            found.append((joint, i))
    ons = []
    for _, i in sorted(found, reverse=True):
        if all(abs(i - j) >= cells(APART_S) for j in ons):
            ons.append(i)
    out = []
    for i in sorted(ons):
        off = _switch_off(ch, rpm, i, n)
        if off is None:
            continue
        on_s, off_s = t0 + i * GRID_S, t0 + off * GRID_S
        out.append((on_s, off_s, _cooled(data["clt"], on_s, min(on_s + 60.0, e[i1 - 1][0]))
                    and FAN_S[0] <= off_s - on_s <= FAN_S[1]))
    return out


def _switch_off(ch, rpm, i, n):
    """The grid cell the load goes off at after its coming on at cell i: the
    split that sets the channels apart most, with the speed's rise there."""
    best = None
    for j in range(i + cells(LOOK_S[0]), min(i + cells(LOOK_S[1]), n - cells(5.0))):
        lo, a, hi = max(i + cells(3.0), j - cells(10.0)), j + cells(1.0), min(n, j + cells(11.0))
        score = total = 0.0
        if hi - a >= cells(3.0):
            for name, m in ch.items():
                w = OFF_WEIGHT[name]
                score += w * (m.over(lo, j) - m.over(a, hi)) / UNIT[name]
                total += w
        up = (rpm.over(j, j + cells(5.0)) - rpm.over(max(i + cells(3.0), j - cells(6.0)), j)) / 8.0
        v = (score / total if total else 0.0) + 0.7 * min(max(up, -1.0), 1.5)
        if best is None or v > best[0]:
            best = (v, j)
    return best[1] if best else None


def _cooled(clt, on, end):
    """The coolant's side of a cycle: over `HOT_C` within 30 s of the
    switch-on, and `COOLED_K` under its top later on."""
    a, b = bisect.bisect_right(clt, (on, 1e9)), bisect.bisect_left(clt, (end,))
    top = max((v for t, v in clt[a:b] if t < on + 30.0), default=None)
    low = min((v for t, v in clt[a:b] if t > on + 10.0), default=None)
    return top is not None and low is not None and top >= HOT_C and top - low >= COOLED_K


# --- the strokes ------------------------------------------------------------

class Strokes:
    """The strokes of e[i0:i1]: T, R, the cylinder of each, and `surprise`,
    each stroke's speed less its forecast (None where it or one of the
    `LAGS` before it is not known)."""

    def __init__(self, data, i0, i1):
        ev = cylscan.track(data["e"], i0, i1)
        run = cylscan.Run(ev)
        self.T, self.R = run.T, run.R
        self.named = run.name_by_mark(cylscan.frame_ms(data))
        self.cyl = [run.cyl(i) if self.named else 0 for i in range(len(run))]
        seen = {k - ev[0][2] for _, _, k in ev}
        self.known, hidden = [], 0          # a value held for one stroke is a value
        for i in range(len(run)):
            hidden = 0 if i in seen else hidden + 1
            self.known.append(hidden <= 1)
        self.surprise = forecast(self.R, self.known)
        dead = idledips.ROUGH_DEADBAND_RPM
        self.step = [None] + [max(abs(b - a) - dead, 0.0) if b != a else None
                              for a, b in zip(self.R, self.R[1:])]

    def window(self, a, b):
        return bisect.bisect_left(self.T, a), bisect.bisect_left(self.T, b)


def forecast(R, known, lags=LAGS):
    """[R[i] less its forecast]: the mean of its place among the four strokes
    of a cycle, and `lags` strokes before it, each less the mean of its own
    place -- least squares, a stroke past `CLIP` left out of the fit."""
    n = len(R)
    mean = []
    for q in range(4):
        x = [R[i] for i in range(q, n, 4) if known[i]]
        mean.append(sum(x) / len(x) if x else 0.0)
    y = [R[i] - mean[i % 4] for i in range(n)]
    usable, run = [], 0
    for i in range(n):
        run = run + 1 if known[i] else 0
        if run > lags:
            usable.append(i)
    if len(usable) < 50 * lags:
        return [None] * n
    fit, coef = usable, [0.0] * lags
    for _ in range(3):
        A = [[0.0] * lags for _ in range(lags)]
        b = [0.0] * lags
        for i in fit:
            back = y[i - lags:i]
            for p in range(lags):
                v = back[-1 - p]
                b[p] += v * y[i]
                row = A[p]
                for q in range(p, lags):
                    row[q] += v * back[-1 - q]
        for p in range(lags):
            for q in range(p):
                A[p][q] = A[q][p]
        coef = solve(A, b)
        e = [y[i] - sum(c * y[i - 1 - p] for p, c in enumerate(coef)) for i in usable]
        limit = CLIP * 1.4826 * sorted(map(abs, e))[len(e) // 2]
        fit = [i for i, v in zip(usable, e) if abs(v) < limit]
    out = [None] * n
    for i, v in zip(usable, e):
        out[i] = v
    return out


def solve(A, b):
    """A x = b by elimination, the largest pivot first."""
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for k in range(n):
        p = max(range(k, n), key=lambda r: abs(M[r][k]))
        M[k], M[p] = M[p], M[k]
        for r in range(k + 1, n):
            f = M[r][k] / M[k][k]
            for c in range(k, n + 1):
                M[r][c] -= f * M[k][c]
    x = [0.0] * n
    for k in range(n - 1, -1, -1):
        x[k] = (M[k][n] - sum(M[k][c] * x[c] for c in range(k + 1, n))) / M[k][k]
    return x


# --- off and on -------------------------------------------------------------

#: What is summed over a window: strokes, the surprise and its square and
#: fourth power, the falls at each of `FALLS`, the steps' sum and count, then
#: the strokes and the squares by cylinder.
SUMS = 3 + 1 + len(FALLS) + 2 + 8


def sums(strokes, spans):
    """The `SUMS` figures over the spans [(from s, to s)] of a `Strokes`."""
    s = [0.0] * SUMS
    for a, b in spans:
        i0, i1 = strokes.window(a, b)
        for i in range(i0, i1):
            v, st = strokes.surprise[i], strokes.step[i]
            if v is not None:
                s[0] += 1
                s[1] += v
                s[2] += v * v
                s[3] += v ** 4
                for q, depth in enumerate(FALLS):
                    s[4 + q] += v < -depth
                c = strokes.cyl[i]
                if c:
                    s[7 + c] += 1
                    s[11 + c] += v * v
            if st is not None:
                s[6] += st
                s[7] += 1
    return s


def less(span, gone):
    """The span (a, b) without the spans `gone`."""
    out = [span]
    for x, y in gone:
        out = [p for a, b in out for p in ((a, min(b, x)), (max(a, y), b)) if p[1] > p[0]]
    return out


def sides(events, k, t0, t1, gone=(), start=None, least_on=MIN_ON_S):
    """(on, before, after) of event k of `events` [(on, off)] in the stretch
    t0..t1, each a list of spans less `gone`; None where it is too short. The
    load is read from `start` on where one is given."""
    on, off = events[k][:2]
    last = max([y for _, y, *_ in events if y < on - 1.0] + [t0 - 15.0])
    then = min([x for x, *_ in events if x > off + 1.0] + [t1 + 1.5])
    want = ((on + ON_SKIP_S if start is None else start, off - ON_END_S, least_on),
            (max(on - BEFORE_S[0], last + CLEAR_S, t0 + 3.0), on - BEFORE_S[1], MIN_OFF_S),
            (off + AFTER_S[0], min(off + AFTER_S[1], then - 2.0), MIN_OFF_S))
    out = []
    for a, b, least in want:
        spans = less((a, b), gone) if b > a else []
        out.append(spans if sum(y - x for x, y in spans) >= least else None)
    return out


def switchings(pairs, wanted=True):
    """[(on, off)] of a switch [(t, state)]; one still on at the end of the
    capture, or on from its start, is left out."""
    out, since, prev = [], None, None
    for t, v in pairs:
        if v == wanted and prev is not None and prev != wanted:
            since = t
        elif v != wanted and since is not None:
            out.append((since, t))
            since = None
        prev = v
    return out


def itself(found, asked, ac=False):
    """Is this cycle of the finder's (on, off, the coolant agrees) the switching
    asked for, and no fan's? The A/C runs the fan with it and the speed hides
    where it came on: one edge in common says so. A load by hand has to begin
    with it -- one that only ends with it began as something else, the fan as a
    rule -- and to end with it as well where the coolant says that the fan ran."""
    (a, b, fan), (on, off) = found, asked[:2]
    begins, ends = abs(a - on) < SAME_S, abs(b - off) < SAME_S
    if ac:
        return begins or ends or abs(a - off) < SAME_S or abs(b - on) < SAME_S
    return begins and (ends or not fan)


def others(data, until=None):
    """[(on, off)] of the steps found that the coolant does not call the fan's:
    a load switched by hand is among them."""
    return [x[:2] for i0, i1 in stretches(data, until=until)
            for x in fan_cycles(data, i0, i1) if not x[2]]


def cycles(data, given=(), ac=False, until=None):
    """[{"at", "off_at", "on", "before", "after", "volts", "fuel"}] for every
    cycle of the fan in the capture with a side to set it against -- or for the
    times `given` [(on, off)], or the A/C's switchings, the fan's own cycles
    cut out of them: when, the three windows' `sums()`, the supply's step and
    the fuel a stroke (off, on)."""
    by_hand = bool(given) or ac
    if ac:
        given = switchings(data["ac"])
    out = []
    for i0, i1 in stretches(data, with_ac=ac, until=until):
        t0, t1 = data["e"][i0][0], data["e"][i1 - 1][0]
        fan = fan_cycles(data, i0, i1)
        events, gone = fan, ()
        if by_hand:
            # the A/C may have been on before the car stopped
            events = [g for g in given if t0 <= (g[1] if ac else g[0]) and g[1] <= t1]
            gone = [(x[0] - 1.0, x[1] + CLEAR_S) for x in fan
                    if not any(itself(x, g, ac) for g in events)]
        if not (events if by_hand else [x for x in events if x[2]]):
            continue
        strokes = Strokes(data, i0, i1)
        for k, ev in enumerate(events):
            if not by_hand and not ev[2]:
                continue
            start = max(max(ev[0], t0) + AC_SETTLE_S, ev[1] - AC_LAST_S) if ac else None
            on, before, after = sides(events, k, t0, t1, gone, start,
                                      MIN_HAND_S if by_hand else MIN_ON_S)
            if on is None or (before is None and after is None):
                continue
            out.append({"at": ev[0], "off_at": ev[1], "on": sums(strokes, on),
                        "before": sums(strokes, before) if before else None,
                        "after": sums(strokes, after) if after else None,
                        "volts": _volts(data["supply"], on, before or after),
                        "fuel": [_fuel(data["fuel_ul"], strokes, x)
                                 for x in ((before or []) + (after or []), on)]})
    return out


def _volts(supply, on, off):
    """The supply with the load on less off, V; None without it."""
    x = [[v for t, v in supply for a, b in spans if a <= t < b] for spans in (on, off)]
    return sum(x[0]) / len(x[0]) - sum(x[1]) / len(x[1]) if x[0] and x[1] else None


def _fuel(total_ul, strokes, spans):
    """The fuel counter's ul a stroke over the spans; None without it."""
    ul = n = 0.0
    for a, b in spans:
        i, j = (bisect.bisect_left(total_ul, (t,)) for t in (a, b))
        if j - i < 2:
            continue
        i0, i1 = strokes.window(total_ul[i][0], total_ul[j - 1][0])
        ul += total_ul[j - 1][1] - total_ul[i][1]
        n += i1 - i0
    return ul / n if n else None


# --- the figures ------------------------------------------------------------

def total(parts):
    return [sum(x) for x in zip(*parts)] if parts else [0.0] * SUMS


def figures(s):
    """{scatter, falls (each per thousand), idle health, by cylinder} of sums."""
    n = max(s[0], 1.0)
    return {"scatter": (s[2] / n) ** 0.5,
            "falls": [1000.0 * s[4 + q] / n for q in range(len(FALLS))],
            "health": 50.0 * s[6] / max(s[7], 1.0),
            "cyl": [(s[12 + q] / s[8 + q]) ** 0.5 if s[8 + q] else None for q in range(4)]}


KEYS = ("scatter", "fall 0", "fall 1", "health", "cyl 0", "cyl 1", "cyl 2", "cyl 3")


def flat(s):
    f = figures(s)
    return [f["scatter"], *f["falls"], f["health"], *f["cyl"]]


def ratios(rows, num=("on",), den=("before", "after")):
    """[on / off] of the figures, `KEYS`' order, over the cycles `rows`;
    None where there is nothing to divide by."""
    a = flat(total([r[k] for r in rows for k in num if r[k]]))
    b = flat(total([r[k] for r in rows for k in den if r[k]]))
    return [x / y if x is not None and y else None for x, y in zip(a, b)]


def errors(groups, num=("on",), den=("before", "after"), draws=DRAWS):
    """The spread of `ratios()` over the groups of cycles drawn again with
    repeats (`groups`: [[cycle, ...]], a capture or a cycle each)."""
    rng = random.Random(1)
    got = [[] for _ in KEYS]
    if len(groups) > 1:
        for _ in range(draws):
            pick = [r for g in (rng.choice(groups) for _ in groups) for r in g]
            for x, v in zip(got, ratios(pick, num, den)):
                if v is not None:
                    x.append(v)
    out = []
    for x in got:
        m = sum(x) / len(x) if x else 0.0
        out.append((sum((v - m) ** 2 for v in x) / len(x)) ** 0.5 if len(x) > draws // 2 else None)
    # never under what the strokes and the falls counted give by themselves
    rows = [r for g in groups for r in g]
    a, b = (total([r[k] for r in rows for k in keys if r[k]]) for keys in (num, den))
    if a[0] and b[0]:
        out[0] = max(out[0] or 0.0, ratios(rows, num, den)[0] * strokes_error(a, b))
        for q in range(len(FALLS)):
            if b[4 + q]:
                out[1 + q] = max(out[1 + q] or 0.0,
                                 (a[4 + q] + 1.0) ** 0.5 / a[0] / (b[4 + q] / b[0]))
    return out


def strokes_error(on, off):
    """The relative error of the ratio of two standard deviations, by the
    count of the strokes and their kurtosis in two `sums()`."""
    return sum((s[3] / s[0] / (s[2] / s[0]) ** 2 - 1.0) / s[0] / 4.0
               for s in (on, off)) ** 0.5


# --- the report -------------------------------------------------------------

def _pm(v, e, digits=3):
    if v is None:
        return "-"
    return f"{v:.{digits}f}" + (f" +- {e:.{digits}f}" if e is not None else "")


def report(name, groups, out=sys.stdout, what="the fan"):
    """One block: `groups` [[cycle, ...]] together."""
    rows = [r for g in groups for r in g]
    if len(groups) < BY_CAPTURE:
        groups = [[r] for r in rows]
    off = figures(total([r[k] for r in rows for k in ("before", "after") if r[k]]))
    on = figures(total([r["on"] for r in rows]))
    ratio, err = ratios(rows), errors(groups)
    volts = [r["volts"] for r in rows if r["volts"] is not None]
    fuel = [r["fuel"] for r in rows if None not in r["fuel"]]
    length = sum(r["off_at"] - r["at"] for r in rows) / len(rows)
    print(f"{name}: {len(rows)} of {what}, on for {length:.0f} s"
          + (f", the supply {sum(volts) / len(volts):+.2f} V" if volts else ""), file=out)
    print(f"  {'':34s}{'off':>7s}{'on':>7s}   on/off", file=out)
    print(f"  {'scatter of a stroke, rpm':34s}{off['scatter']:7.2f}{on['scatter']:7.2f}   "
          f"{_pm(ratio[0], err[0])}", file=out)
    for q, depth in enumerate(FALLS):
        print(f"  {f'falls over {depth:.0f} rpm, per 1000 strokes':34s}{off['falls'][q]:7.2f}"
              f"{on['falls'][q]:7.2f}   {_pm(ratio[1 + q], err[1 + q], 2)}", file=out)
    print(f"  {'IdleHealth':34s}{off['health']:7.1f}{on['health']:7.1f}   "
          f"{_pm(ratio[3], err[3], 2)}", file=out)
    if fuel:
        a, b = (sum(x) / len(fuel) for x in zip(*fuel))
        print(f"  {'fuel a stroke, ul':34s}{a:7.2f}{b:7.2f}   {b / a:.3f}", file=out)
    if all(v is not None for v in off["cyl"] + on["cyl"]):
        print("  the scatter by cylinder 1 / 2 / 3 / 4, on/off   "
              + " / ".join(f"{v:.2f}" for v in ratio[4:]), file=out)
    both = [r for r in rows if r["before"] and r["after"]]
    if both:
        g = [[r for r in g if r["before"] and r["after"]] for g in groups]
        g = [x for x in g if x]
        c, ce = ratios(both, ("after",), ("before",)), errors(g, ("after",), ("before",))
        print(f"  control, off after against off before: scatter {_pm(c[0], ce[0])}", file=out)
    return ratio[0], err[0], off["scatter"]


def verdict(ratio, err, off=None, out=sys.stdout, fan=True):
    """What the ratio says, against 1 and against the captures before; where it
    is 1, what the scatter with the fan `off` says beside it."""
    if ratio is None or err is None:
        return
    lo, hi = ratio - 2.0 * err, ratio + 2.0 * err
    says = ("the load calms the idle" if hi < 1.0 else
            "the load makes the idle rougher" if lo > 1.0 else
            "no effect of the load seen")
    line = f"{says}: {ratio:.3f}, between {lo:.3f} and {hi:.3f} (1 is no effect"
    if fan:
        ref, ref_e = BEFORE_REPAIR
        d = (ratio - ref) / (err ** 2 + ref_e ** 2) ** 0.5
        line += f"; the captures 94 to 132 gave {ref:.3f}: {d:+.1f} errors from it"
    print(line + ")", file=out)
    if fan and off is not None and lo <= 1.0 <= hi:
        calm = off < (BEFORE_OFF[0] + BEFORE_ON[1]) / 2.0
        print(f"the scatter with the fan off is {off:.2f} rpm (94 to 132: {BEFORE_OFF[0]:.2f} to "
              f"{BEFORE_OFF[1]:.2f}, with it on {BEFORE_ON[0]:.2f} to {BEFORE_ON[1]:.2f}): "
              + ("the roughness is gone, or another load was on" if calm else
                 "as rough as before; the calm under load is gone, not the roughness"), file=out)


def _span(text):
    a, sep, b = text.partition("-")
    try:
        a, b = float(a), float(b)
    except ValueError:
        sep = ""
    if not sep or b <= a:
        raise argparse.ArgumentTypeError(f"{text}: FROM-TO in the capture's seconds")
    return a, b


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("captures", nargs="+", metavar="CAPTURE")
    ap.add_argument("--cycles", action="store_true", help="every cycle: when, how long, its ratio")
    ap.add_argument("--on", action="append", type=_span, default=[], metavar="FROM-TO",
                    help="a load switched on by hand between these seconds of the capture, "
                         "in the fan's place (one capture)")
    ap.add_argument("--until", type=float, metavar="S",
                    help="the capture only to this second: from there other loads were on "
                         "(one capture)")
    ap.add_argument("--ac", action="store_true",
                    help="the A/C compressor's switchings, in the fan's place: its last minute, "
                         "the speed settled, against what follows")
    args = ap.parse_args(argv)
    if args.on and (args.ac or len(args.captures) > 1):
        ap.error("--on is one capture's, and not with --ac")
    if args.until is not None and len(args.captures) > 1:
        ap.error("--until is one capture's")
    what = "the A/C" if args.ac else "the load" if args.on else "the fan"
    groups = []
    for path in args.captures:
        data = read(path)
        got = cycles(data, args.on, args.ac, args.until)
        name = os.path.basename(path)
        if got:
            groups.append(got)
            last = report(name, [got], what=what)
        else:
            print(f"{name}: no switching of {what} at a warm standing idle")
        if args.cycles:
            for r in got:
                v = ratios([r])[0]
                print(f"    {r['at']:7.1f} - {r['off_at']:7.1f} s "
                      f"({r['off_at'] - r['at']:4.1f} s)   scatter on/off {v:.3f}")
            print("    steps the coolant does not call the fan's: "
                  + (", ".join(f"{a:.1f}-{b:.1f}" for a, b in others(data, args.until)) or "none"))
        for a, b in args.on:
            if not any(r["at"] == a for r in got):
                print(f"    {a:.1f}-{b:.1f}: not read -- the fan in it, or nothing quiet beside "
                      "it, or no warm standing idle")
    if len(groups) > 1:
        last = report(f"together, {len(groups)} captures", groups, what=what)
    if groups:
        verdict(*last, fan=not (args.on or args.ac))
    return 0 if groups else 1


if __name__ == "__main__":
    sys.exit(main())
