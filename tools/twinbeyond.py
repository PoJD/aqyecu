#!/usr/bin/env python3
"""The twin's engine past the warm idle, held to the car's own dabs at the
pedal (`docs/proposals.md`'s F14, 28/12/2026; `ecu/README.md`, *The engine
past the warm idle*).

    python tools/twinbeyond.py dabs CAPTURE... [--each]      # every standing dab: the car, the engine as it is, as fitted
    python tools/twinbeyond.py program CAPTURE --image IMAGE    # an image's whole program through them, on the fitted engine
    python tools/twinbeyond.py fit CAPTURE... [--hold NN ...] [--write]   # its three figures off the idle, fitted

The engine of `ecu/m59loop.py` -- the one the idle's twin and the desk's
whole program stand on -- is fitted to the warm idle: its friction's slope
by the engine speed is assumed, and its burn's work is a line through the
idle's charge. **A dab at the pedal with the car standing** (the stand
after a write is five of them: `docs/engine-health/plan.md`, *After every
write*) takes it to 2,000 rpm and to four times the charge and back, with
nothing on the crank but itself. On a `-tel9` capture the ECU's frames
have the air through the meter and the spark every 10 ms: **the engine is
given those two and left to turn**, no program on it, and its speed is set
beside the car's.

`dabs`: each one found -- the car standing, the coolant at 80 degC and
over, the plate opened for a tenth of a second and more, a peak between
1,200 and 2,600 rpm -- with the car's peak and its speed one and two
seconds behind it, the engine's as `m59loop.CAR` has it and as fitted, and
the error through the dab (rms, from 1.5 s before to 6 s behind).

`fit`: three figures, by the error over all dabs given -- **the friction's
slope** (Nm a rpm over 780, `fric_slope`: assumed 0.012), and the burn's
work **under and over the idle's charge** as shares of the line's slope
(`under`, `over`; 1 and 1 are the line). `--hold NN`: those captures'
dabs left out of the fit and scored apart. `--write`: into
`docs/engine-health/twin-beyond.json`, which `Beyond`, the engine with
them and with the manifold at its own 5.5 litres (the idle's engine has 11,
for its slow swing: at a dab that starves the cylinders), reads; `m59loop.idle(image, engine=twinbeyond.Beyond)` is the desk's
whole program on it.

`program`: the image's whole program on that engine (`ecu/m59loop.py`),
the plate and the air of the dab put on it; once with the air it asks for
behind the dab, once with no less than the plate held open on the car
(`held_air()`, written by `fit`: this throttle body lets the plate down
with the engine speed, whatever the idle regulator asks). The owner's
image and side file, read only.

**What it does not have**: in `dabs` and `fit` the fuel (every burn at
lambda 1); in `program` the burn's work by the mixture away from the idle
is general knowledge (`GENERAL`), not this car's. A cold engine, the A/C,
anything in gear: nowhere. The warm idle itself is `m59loop.CAR`'s
and is not touched: a figure of the idle is asked of `idletwin.py`, never
of this one."""
from __future__ import annotations

import argparse
import bisect
import json
import math
import os
import statistics
import sys
from collections import namedtuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))

import busframes  # noqa: E402
import canlog  # noqa: E402
import ecuframe  # noqa: E402
import m59loop  # noqa: E402
import m59tel  # noqa: E402

TABLE = os.path.join(HERE, "..", "docs", "engine-health", "twin-beyond.json")
IDLE_MG = 107.0                         # the idle's charge, mg a stroke: where the work's line is the idle's own
IDLE_RPM = 780.0
WARM_C, STANDING_KMH = 80.0, 1.0
OPEN, SHUT = 14, 10                     # the plate's counts (`B9`): a dab begins over the one, ends under the other
BEFORE_S, AFTER_S = 1.5, 6.0
MANIFOLD_M3 = 5.5e-3                    # what the manifold holds: the idle's engine has twice it, for its slow swing (`CAR`)
HELD_FROM = 900                         # rpm from which the throttle body holds the plate open behind a dab
PEAK = (1200.0, 2600.0)                 # rpm: under it no dab, over it the overrun's cut may come in the fall
AS_FITTED = dict(fric_slope=m59loop.CAR["fric_slope"], under=1.0, over=1.0)

Dab = namedtuple("Dab", "capture t0 t1 rows")   # rows: (t, the car's rpm, air g/s, spark deg BTDC, plate)


def fitted_all(path=TABLE):
    """The table as last written, {} without one."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def fitted(path=TABLE):
    """The three figures as last written, or the engine's own."""
    try:
        with open(path, encoding="utf-8") as f:
            return {**AS_FITTED, **json.load(f)["figures"]}
    except (OSError, KeyError, ValueError):
        return dict(AS_FITTED)


#: The work of a full charge by its richness (1 / lambda), 1 at lambda 1:
#: general engine knowledge, not this car's.
GENERAL = ((0.60, 0.0), (0.70, 0.60), (0.80, 0.80), (0.90, 0.92), (1.0, 1.0), (1.10, 1.03), (1.25, 1.0),
           (1.50, 0.90), (1.80, 0.75), (2.10, 0.0))


def general(x):
    for (x0, y0), (x1, y1) in zip(GENERAL, GENERAL[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return 0.0


class Beyond(m59loop.Engine):
    """`m59loop.Engine` with the three figures off the idle and the
    manifold at its own volume: the same friction and work at the idle's
    charge and speed, not the same idle -- its swing is `CAR`'s to ask."""

    def __init__(self, seed=1, burns=None, under=None, over=None, **p):
        f = fitted()
        self.under = f["under"] if under is None else under
        self.over = f["over"] if over is None else over
        p.setdefault("fric_slope", f["fric_slope"])
        p.setdefault("vman", MANIFOLD_M3)
        self.now = IDLE_MG
        super().__init__(seed, burns, **p)

    def best(self, m):
        c = self.c
        return c["work"] * ((IDLE_MG - c["m0"]) + (self.over if m > IDLE_MG else self.under) * (m - IDLE_MG))

    def rich(self, x):
        """The work by the richness: the idle's own law at the idle's
        charge, which gives no burn outside 0.75 to 1.35; a general one
        (`GENERAL`) from half as much charge again, and between them a
        share of each. The idle's law is a poor burn's at a late spark: at
        a dab's charge the enrichment would put every burn out by it."""
        share = min(max((self.now - IDLE_MG) / (IDLE_MG / 2), 0.0), 1.0)
        return (1 - share) * super().rich(x) + share * general(x)

    def fire(self, c, now, ecu):
        self.now = self.charge[c]
        super().fire(c, now, ecu)


def at(ts, series, t):
    return series[min(max(bisect.bisect(ts, t) - 1, 0), len(series) - 1)][1]


def read(path):
    """A capture's standing dabs: [Dab]."""
    frames = canlog.parse_file(path)
    rows, bursts, second = ecuframe.read_both(path, frames)
    start = frames[0].ts_ms
    kmh = [((f.ts_ms - start) / 1000.0, (f.data[2] | f.data[3] << 8) * 0.005)
           for f in frames if f.can_id == 0x1A0 and len(f.data) >= 4]
    cool = [((f.ts_ms - start) / 1000.0, f.data[1] * 0.75 - 48)
            for f in frames if f.can_id == 0x288 and len(f.data) >= 2]
    fast = {}
    for r in rows + second:
        if r.page == busframes.FAST:
            fast.setdefault(r.t, {}).update(r.fields)
    fs = sorted((t, f) for t, f in fast.items() if all(k in f for k in ("maf", "plate", "spark")))
    if not (fs and bursts and kmh and cool):
        return []
    ft, kt, ct, bt = ([t for t, _ in s] for s in (fs, kmh, cool, bursts))
    name = os.path.basename(path).split("_")[0]
    out, i = [], 0
    while i < len(fs):
        t, f = fs[i]
        if f["plate"] < OPEN:
            i += 1
            continue
        j = i
        while j < len(fs) - 1 and fs[j][1]["plate"] >= SHUT:
            j += 1
        t0, t1 = t, fs[j][0]
        a, b = bisect.bisect_left(ft, t0 - BEFORE_S), bisect.bisect_right(ft, t1 + AFTER_S)
        seg = [(tt, at(bt, bursts, tt), m59tel.scaled2("air", ff["maf"]), m59tel.scaled2("spark", ff["spark"]),
                ff["plate"]) for tt, ff in fs[a:b]]
        peak = max(r[1] for r in seg)
        again = any(r[4] >= OPEN for r in seg if r[0] > t1 + 0.3)          # another dab inside the fall
        if (t1 - t0 >= 0.1 and seg[-1][0] - seg[0][0] > BEFORE_S + AFTER_S - 0.5 and PEAK[0] <= peak <= PEAK[1]
                and not again and all(at(kt, kmh, r[0]) < STANDING_KMH for r in seg[::10])
                and at(ct, cool, t0) >= WARM_C and min(r[1] for r in seg) > 500):
            out.append(Dab(name, t0, t1, seg))
        i = bisect.bisect_right(ft, t1 + AFTER_S)
    return out


class _NoFuel:
    fuel = [[], [], [], []]


def turn(dab, cls=m59loop.Engine, **figures):
    """The engine given the dab's air and spark and left to turn: [(t,
    rpm)] every half turn."""
    e = cls(1, **figures)
    e.quiet, e.free, e.gain = True, True, None
    rows = dab.rows
    ts = [r[0] for r in rows]
    rpm0 = statistics.fmean(r[1] for r in rows[:20])
    e.w = rpm0 * math.pi / 30
    e.flow = statistics.fmean(r[2] for r in rows[:20])
    e.p = e.level(e.flow, rpm0)
    e.trap, e.charge = [e.p] * 4, [e.drawn(e.p)] * 4
    t, n, k, out, last = ts[0], 0, 0, [], len(ts) - 1
    while t < ts[-1]:
        while k < last and ts[k + 1] <= t:
            k += 1
        e.flow, e.sparked = rows[k][2], [rows[k][3]] * 4
        t += e.step(n, t, _NoFuel) / 1e6
        n = (n + 1) % 240
        if n % 60 == 0:
            out.append((t, e.w * 30 / math.pi))
    return out


def beside(dab, twin):
    """(the car's peak, the twin's, the car's speed 1 s and 2 s behind its
    peak, the twin's then, the rms of the twin less the car, the mean)."""
    rows, tt = dab.rows, [t for t, _ in twin]
    peak = max(rows, key=lambda r: r[1])
    ts = [r[0] for r in rows]
    car_at = lambda t: rows[min(max(bisect.bisect(ts, t) - 1, 0), len(rows) - 1)][1]    # noqa: E731
    err = [at(tt, twin, r[0]) - r[1] for r in rows if r[0] >= tt[0]]
    return (peak[1], max(v for _, v in twin), car_at(peak[0] + 1), car_at(peak[0] + 2),
            at(tt, twin, peak[0] + 1), at(tt, twin, peak[0] + 2),
            math.sqrt(statistics.fmean(x * x for x in err)), statistics.fmean(err))


def held_air(dabs):
    """What the plate still lets through behind a dab, g/s by the engine
    speed: the median air of the falls, the pedal let go for 0.3 s and
    more, in bands of 200 rpm from 900: [(rpm, g/s)]."""
    got = {}
    for d in dabs:
        for t, rpm, air, _, _ in d.rows:
            if t > d.t1 + 0.3 and rpm >= HELD_FROM:
                got.setdefault(int((rpm - HELD_FROM) // 200), []).append(air)
    return [(HELD_FROM + 200 * k + 100, round(statistics.median(v), 2)) for k, v in sorted(got.items()) if len(v) >= 20]


def on_line(table, x):
    if x <= table[0][0]:
        return table[0][1]
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return table[-1][1]


def program(path, dab, held=True, seconds=6.0, seed=1):
    """An image's whole program on `Beyond` through `dab`: its idle first,
    then the plate as recorded and the air the dab let in over the idle's;
    with the pedal let go the air is the program's own, no less than
    `held_air()` while the engine turns over 900 rpm. ([(t from the dab's
    start, rpm)], the loop)."""
    import preflash
    table = fitted_all().get("held") if held else None
    loop = m59loop.idle(m59loop.owned(path), seed=seed, engine=Beyond)
    e = loop.engine
    loop.run(14.0)                                   # the stabiliser and the lambda loop on
    ts = [r[0] for r in dab.rows]
    base = statistics.fmean(r[2] for r in dab.rows if r[0] < dab.t0 - 0.2)
    zero = loop.time + 0.1 - dab.t0
    open_s = dab.t1 - dab.t0
    out = []

    def row():
        return dab.rows[min(max(bisect.bisect(ts, loop.time - zero) - 1, 0), len(ts) - 1)]

    def put():
        b = row()[4]
        loop.analog[preflash.PLATE] = preflash.SHUT if b < SHUT else max(38, min(1023, 4 * (212 - b)))
        t = loop.time - zero - dab.t0
        rpm = e.w * 30 / math.pi
        if 0 <= t < open_s:
            loop.surplus = max(row()[2] - base, 0.0)
        else:
            loop.surplus = 0.0
            if table and t >= open_s and rpm > HELD_FROM:
                e.flow = max(e.flow, on_line(table, rpm))
        out.append((t, rpm))
        loop.later(1000, put)
    put()
    loop.run(0.1 + open_s + seconds)
    return out, loop


def error(dabs, **figures):
    """The rms of the engine's speed less the car's over `dabs`, rpm."""
    sq = n = 0
    for d in dabs:
        tw = turn(d, Beyond, **figures)
        tt = [t for t, _ in tw]
        for r in d.rows[::3]:
            if r[0] >= tt[0]:
                sq += (at(tt, tw, r[0]) - r[1]) ** 2
                n += 1
    return math.sqrt(sq / max(n, 1))


STEPS = dict(fric_slope=(0.004, 0.0, 0.03), under=(0.2, 0.0, 1.5), over=(0.1, 0.3, 1.5))   # the first step, the bounds


def fit(dabs, start=None, out=None):
    """The three figures at the least error over `dabs`, one at a time,
    the step halved twice: ({figures}, the error)."""
    now = dict(start or AS_FITTED)
    best = error(dabs, **now)
    for shrink in (1.0, 0.5, 0.25):
        moved = True
        while moved:
            moved = False
            for key, (step, low, high) in STEPS.items():
                for sign in (1, -1):
                    while True:
                        new = {**now, key: min(max(now[key] + sign * step * shrink, low), high)}
                        if new[key] == now[key]:
                            break
                        got = error(dabs, **new)
                        if got >= best - 0.05:
                            break
                        now, best, moved = new, got, True
                        if out:
                            out(f"  {key} {now[key]:.4f}: {best:.1f} rpm")
    return now, best


def report(dabs, figures, each=False, out=print):
    """The engine as it is and with `figures` beside the car, by capture
    and in all."""
    rows = []
    for d in dabs:
        as_is, new = beside(d, turn(d)), beside(d, turn(d, Beyond, **figures))
        rows.append((d, as_is, new))
        if each:
            out(f"  {d.capture} {d.t0:7.1f} s, the plate open {d.t1 - d.t0:.2f} s: the car to {as_is[0]:.0f} rpm, "
                f"{as_is[2]:.0f} and {as_is[3]:.0f} one and two seconds on; the engine as it is {as_is[1]:.0f}, "
                f"{as_is[4]:.0f}, {as_is[5]:.0f} (rms {as_is[6]:.0f}); as fitted {new[1]:.0f}, {new[4]:.0f}, "
                f"{new[5]:.0f} (rms {new[6]:.0f})")
    for name in sorted({d.capture for d in dabs}) + ["all"]:
        mine = [r for r in rows if name in ("all", r[0].capture)]
        line = []
        for k in (1, 2):
            peak = statistics.fmean(r[k][1] - r[k][0] for r in mine)
            one = statistics.fmean(r[k][4] - r[k][2] for r in mine)
            two = statistics.fmean(r[k][5] - r[k][3] for r in mine)
            rms = math.sqrt(statistics.fmean(r[k][6] ** 2 for r in mine))
            line.append(f"the peak {peak:+.0f} rpm, a second on {one:+.0f}, two {two:+.0f}, rms {rms:.0f}")
        out(f"{name:>4s}: {len(mine):2d} dabs; the engine as it is: {line[0]}; as fitted: {line[1]}")
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("dabs", "fit", "program"))
    ap.add_argument("captures", nargs="+")
    ap.add_argument("--image", help="program: the owner's build, the desk's side file beside it")
    ap.add_argument("--each", action="store_true", help="every dab in a line")
    ap.add_argument("--hold", nargs="*", default=[], metavar="NN", help="fit: these captures' dabs left out and scored apart")
    ap.add_argument("--write", action="store_true", help="fit: the figures into docs/engine-health/twin-beyond.json")
    a = ap.parse_args(argv)
    dabs = [d for path in a.captures for d in read(path)]
    if not dabs:
        print("no standing dab at the pedal on a warm engine in these captures (a -tel9 capture is wanted)")
        return 2
    if a.what == "program":
        if not a.image:
            ap.error("program wants --image")
        for d in dabs:
            for held in (False, True):
                got, loop = program(a.image, d, held)
                gt, rows = [t for t, _ in got], [(r[0] - d.t0, r[1]) for r in d.rows if d.t0 <= r[0]]
                err = [at(gt, got, t) - v for t, v in rows if t <= gt[-1]]
                fall = [v for t, v in got if t > d.t1 - d.t0 + 0.8]
                print(f"  {d.capture} {d.t0:7.1f} s, {'the air held by the plate' if held else 'the air the program asks'}: "
                      f"the car to {max(v for _, v in rows):.0f} rpm and no lower than "
                      f"{min(v for t, v in rows if t > d.t1 - d.t0 + 0.8):.0f} behind it, the program to "
                      f"{max(v for _, v in got):.0f} and {min(fall):.0f}; rms {math.sqrt(statistics.fmean(x * x for x in err)):.0f} rpm"
                      + (f"; {len(loop.resets)} RESETS" if loop.resets else ""))
        return 0
    if a.what == "dabs":
        report(dabs, fitted(), a.each)
        return 0
    use = [d for d in dabs if d.capture not in a.hold]
    held = [d for d in dabs if d.capture in a.hold]
    print(f"{len(use)} dabs to fit on, {len(held)} held out; the engine as it is: {error(use, **AS_FITTED):.1f} rpm")
    figures, err = fit(use, out=print)
    print("fitted: " + ", ".join(f"{k} {v:.4f}" for k, v in figures.items()) + f": {err:.1f} rpm")
    if held:
        print(f"held out ({', '.join(a.hold)}): the engine as it is {error(held, **AS_FITTED):.1f} rpm, "
              f"as fitted {error(held, **figures):.1f}")
        report(held, figures, a.each)
    if a.write:
        with open(TABLE, "w", encoding="utf-8") as f:
            json.dump(dict(figures={k: round(v, 4) for k, v in figures.items()}, held=held_air(use), rms=round(err, 1),
                           dabs=len(use),
                           captures=sorted({d.capture for d in use}),
                           what="tools/twinbeyond.py fit: the engine of ecu/m59loop.py off the warm idle"), f, indent=1)
            f.write("\n")
        print(f"written: {os.path.relpath(TABLE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
