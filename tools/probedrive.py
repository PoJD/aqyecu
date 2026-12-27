#!/usr/bin/env python3
"""The mixture by cylinder off the idle -- the front probe through a drive.

docs/proposals.md's F8, written 23/12/2026; what it read is
docs/engine-health/refuted.md D21, *The mixture by cylinder off the idle*.

`probecyl.py` reads a standing idle alone: its phase of the engine's cycle
is the camshaft's mark's, which only a standing run has. **0x6B3 carries
the ECU's own cylinder counter** (b7), and so does 0x6B0's page 0: some
fifty readings a second of where in the cycle the engine is, each good to
a quarter. `Turning` integrates 0x280's engine speed and holds it to
their mean over two seconds, so the phase stays true through a whole
drive. Then the ripple is added up **with its sign over minutes**, where
the first try of 22/12 took the size of two-second pieces and found the
noise: 5 to 15 mV at 1,500-2,600 rpm, good to about 1 mV in a cell of a
minute, 0.1 to 1.5 at the frequency beside it.

What it prints
--------------

* **by engine speed and load**: the ripple, its error, the same at 0.8 of
  the cycle's frequency (the check: noise alone), and what the maps feed
  -- how many steps of 1/128 the recipe gives 3 and 4 over 1 and 2 there;
  **on a capture with 0x6B5 (an image ending in `-tel9`) each cylinder's
  factor as the injection took it**, so a numbered set or a cell of the
  tuning moved over CAN is read for what it fed;
* **the model**, on all the cells together: ripple = T x (g x bytes + own)
  with T the way to the probe -- a volume of gas (its share of a cycle
  falls as one over the load), a fixed time, the probe's own lag
  (`LAGS`, not told apart from the size by the data: three are run) and a
  power of the load for the mixing. It gives **the engine's own part**,
  what each contrast has beside the maps', in steps; its error is the
  jackknife over the captures, or over eighths of one. **The spread over
  the three lags is part of the answer**;
* **the check that it reads the cylinders and not a coincidence**: the
  angle of a step fed, carried back to the idle by the same T, against
  `probecyl.GAIN`'s, which was fitted on the idle's bytes and on nothing
  here. 0 is agreement; 180 would be the other cylinder of each pair.

What it does not say
--------------------

The two contrasts inside the pairs alone, 1 less 4 and 2 less 3; **the
pair 1 and 4 against 2 and 3 is the second harmonic's and is not read**.
The recipes so far feed 3 and 4 alike and 1 and 2 alike off the idle, so
both contrasts' bytes always moved together, and **the model takes one gain
for the two. The search over CAN of 23-24/12/2026 moved them apart and read
1.55 mV a step for 1 less 4 and 2.01 for 2 less 3 (`tunestep.PAIR`): the own
part this tool gives for 1 less 4, about a step, is too small -- it is three
to four** (refuted.md D21, *Found by driving, and what it corrects*). Closed loop only (the probe between `PROBE_V`): nothing of full
throttle, where the probe stands on its plateau.

    python probedrive.py FILE... [--recipe NAME] [--no-model]

Standard library only.
"""
from __future__ import annotations

import argparse
import bisect
import cmath
import collections
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "ecu"))
import canlog  # noqa: E402
import cylfuel  # noqa: E402
import ecuframe  # noqa: E402
import m59img  # noqa: E402
import m59tel  # noqa: E402
import probecyl  # noqa: E402

#: The image in the ECU (release 9); every image that sends 0x6B3 has its
#: rows from 1,480 rpm.
RECIPE = "cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-tel8"
#: From the counter's phase to the mark's (`probecyl.Phase`), degrees:
#: the idle's ripple of `102`, `103`, `107` and `109` read both ways,
#: 160 to 162.
COUNTER_DEG = 161.0
#: The counter's readings each side of a moment that hold the phase.
HOLD_S = 1.0
#: The length of their mean vector: 0.90 for a true phase (a quarter's
#: width), and a window is dropped under this.
HOLD_MIN = 0.80
#: A window, and the fewest samples in it.
WINDOW_S = 0.4
WINDOW_MIN = 25
#: The engine speed within a window, its standard deviation as a share.
STEADY = 0.02
#: The probe's mean over a window, volts: the loop at work, not the
#: overrun's nought nor full throttle's plateau.
PROBE_V = (0.10, 0.75)
RPM_BANDS = (1500, 1900, 2200, 2600, 3000, 3600)
LOAD_BANDS = (30, 40, 50, 60, 75, 95, 130)
#: The check's frequency, of the cycle's.
BESIDE = 0.8
#: A cell of the table wants this many seconds.
CELL_S = 15.0
#: The probe's own lag, seconds: the three the model is run with.
LAGS = (0.0, 0.020, 0.050)
#: The standing idle `probecyl.GAIN` belongs to: cycles a second, A6.
IDLE_AT = (6.65, 30.0)

#: `fed`: the two contrasts by the ECU's own factors, or None (the maps').
Window = collections.namedtuple("Window", "t rpm load sums beside fed", defaults=(None,))


class Turning:
    """The engine cycle's phase, in cycles, at any time of a drive, in
    `probecyl.Phase`'s convention. `bursts` is [(t, rpm)] of 0x280,
    `seen` [(t, the ECU's cylinder counter)], both in order."""

    def __init__(self, bursts, seen):
        self.t, self.area = [], []
        last = None
        for t, rpm in bursts:
            if last is not None and t <= last[0]:
                continue
            self.area.append(0.0 if last is None else self.area[-1]
                             + (rpm + last[1]) / 240.0 * (t - last[0]))
            self.t.append(t)
            last = (t, rpm)
        self.st = [t for t, _ in seen]
        self.sum = [0j]
        for t, c in seen:
            self.sum.append(self.sum[-1] + cmath.exp(
                2j * math.pi * ((c + 0.5) / 4.0 - self._turned(t))))

    def _turned(self, t):
        i = min(max(bisect.bisect_right(self.t, t), 1), len(self.t) - 1)
        a, b = self.t[i - 1], self.t[i]
        return self.area[i - 1] + (self.area[i] - self.area[i - 1]) * (t - a) / (b - a)

    def hold(self, t):
        """(the counter's offset at t in cycles, how well it holds 0-1)."""
        a = bisect.bisect_left(self.st, t - HOLD_S)
        b = bisect.bisect_right(self.st, t + HOLD_S)
        if b <= a:
            return 0.0, 0.0
        z = (self.sum[b] - self.sum[a]) / (b - a)
        return cmath.phase(z) / (2.0 * math.pi), abs(z)

    def phases(self, times):
        """([the phase at each of `times`, one window's], how well it
        holds): one offset for the window, taken at its middle."""
        off, held = self.hold(0.5 * (times[0] + times[-1]))
        off += COUNTER_DEG / 360.0
        return [self._turned(t) + off for t in times], held


def _level(times):
    """An orthonormal cubic over the window: the loop's swing."""
    mid, half = 0.5 * (times[0] + times[-1]), 0.5 * (times[-1] - times[0])
    x = [(t - mid) / half for t in times]
    out = []
    for k in range(4):
        v = [a ** k for a in x]
        for q in out:
            c = sum(a * b for a, b in zip(v, q))
            v = [a - c * b for a, b in zip(v, q)]
        size = math.sqrt(sum(a * a for a in v))
        out.append([a / size for a in v])
    return out


def sums(phases, volts, level, of=1.0):
    """(n, d) of one window: n / d is its ripple, volts, the reading
    Re(ripple x e^(2 pi i phase)); windows add up as the n's over the d's."""
    e = [cmath.exp(-2j * math.pi * of * p) for p in phases]
    y = volts
    for q in level:
        c = sum(a * b for a, b in zip(y, q))
        y = [a - c * b for a, b in zip(y, q)]
        z = sum(a * b for a, b in zip(e, q))
        e = [a - z * b for a, b in zip(e, q)]
    return (2.0 * sum(a * b for a, b in zip(y, e)),
            sum(abs(a) ** 2 for a in e))


def own_fed(factors, t0, t1):
    """The two contrasts between t0 and t1 by the ECU's own factors
    ({cylinder: [(t, byte)]}, each one's mean): as `fed()`, or None unless
    all four came."""
    mean = {}
    for c in (1, 2, 3, 4):
        of = factors.get(c, [])
        got = [v for _, v in of[bisect.bisect_left(of, (t0,)):bisect.bisect_right(of, (t1, 256))]]
        if not got:
            return None
        mean[c] = sum(got) / len(got)
    return complex(mean[1] - mean[4], mean[2] - mean[3])


def windows(turning, samples, bursts, loads, factors=None):
    """[Window] of `samples` ([(t, volts)]): whole, steady, the loop at
    work and the phase held; `loads` is [(t, A6)], `factors` `own_fed()`'s."""
    bt = [t for t, _ in bursts]
    lt = [t for t, _ in loads]
    out = []
    i = 0
    while i < len(samples):
        slot = math.floor(samples[i][0] / WINDOW_S)
        j = i
        while j < len(samples) and math.floor(samples[j][0] / WINDOW_S) == slot:
            j += 1
        piece, i = samples[i:j], j
        if len(piece) < WINDOW_MIN:
            continue
        ts, vs = [p[0] for p in piece], [p[1] for p in piece]
        if not PROBE_V[0] < sum(vs) / len(vs) < PROBE_V[1]:
            continue
        rs = [r for _, r in bursts[bisect.bisect_left(bt, ts[0]):
                                   bisect.bisect_right(bt, ts[-1])]]
        ls = [x for _, x in loads[bisect.bisect_left(lt, ts[0]):
                                  bisect.bisect_right(lt, ts[-1])]]
        if len(rs) < 10 or not ls:
            continue
        rpm = sum(rs) / len(rs)
        if (not RPM_BANDS[0] <= rpm < RPM_BANDS[-1]
                or math.sqrt(sum((r - rpm) ** 2 for r in rs) / len(rs)) > STEADY * rpm):
            continue
        load = sum(ls) / len(ls)
        if not LOAD_BANDS[0] <= load < LOAD_BANDS[-1]:
            continue
        ph, held = turning.phases(ts)
        if held < HOLD_MIN:
            continue
        level = _level(ts)
        x = own_fed(factors, ts[0], ts[-1]) if factors else None
        if factors and x is None:
            continue
        out.append(Window(ts[0], rpm, load, sums(ph, vs, level),
                          sums(ph, vs, level, BESIDE), x))
    return out


def read(path, frames=None, both=None):
    """The windows of a `_z1` capture with 0x6B3 or 0x6B4; [] without.
    `frames`, `both`: `canlog.parse_file()`'s and `ecuframe.read_both()`'s,
    where the caller has them already."""
    if frames is None:
        frames = canlog.parse_file(path)
    probe = ecuframe.read_probe(path, frames)
    if not probe:
        return []
    rows, bursts, second = both or ecuframe.read_both(path, frames)
    page0 = [r for r in rows if "load" in r.fields]
    cyls = [r for r in rows if "cyl" in r.fields]
    seen = sorted([(r.t, r.cyl) for r in probe]
                  + [(r.t, r.fields["cyl"]) for r in cyls if len(probe[0].six) > 1])
    samples = [(t, m59tel.scaled("front", v))
               for _, t, v, _ in ecuframe.probe_ring(probe)[0]]
    factors = {c: [(r.t, r.fields[f"factor{c}"]) for r in second if f"factor{c}" in r.fields]
               for c in (1, 2, 3, 4)}
    return windows(Turning(bursts, seen), samples, bursts,
                   [(r.t, r.fields["load"]) for r in page0],
                   factors if any(factors.values()) else None)


def pooled(pairs):
    """(the ripple of windows' (n, d) together, its standard error)."""
    d = sum(p[1] for p in pairs)
    h = sum(p[0] for p in pairs) / d
    return h, math.sqrt(sum(abs(n - h * w) ** 2 for n, w in pairs)) / d


def fed(maps, rpm, load):
    """The two contrasts the maps feed there, steps: (1 less 4) + i (2
    less 3)."""
    b = {c: cylfuel.at(maps[c], int(rpm), int(round(load))) for c in (1, 2, 3, 4)}
    return complex(b[1] - b[4], b[2] - b[3])


def fed_in(w, maps):
    """What a window was fed: by the ECU's own factors, else by the maps."""
    return fed(maps, w.rpm, w.load) if w.fed is None else w.fed


# --- the model --------------------------------------------------------------

def way(rpm, load, lag, volume, fixed, power):
    """T: what the way to the probe makes of a ripple."""
    f = rpm / 120.0
    return (cmath.exp(-2j * math.pi * (volume / load + f * fixed))
            / (1.0 + 2j * math.pi * f * lag) * (load / 60.0) ** power)


def cells_of(wins, maps):
    """[(rpm, load, fed, n, d)]: the windows gathered 50 rpm by 2 of A6
    -- the phase of T turns by under 10 degrees across one."""
    acc = {}
    for w in wins:
        n, d = w.sums
        x = fed_in(w, maps)
        key = (int(w.rpm // 50), int(w.load // 2))
        if w.fed is not None:           # a request mid-drive: never averaged away
            key += (round(x.real), round(x.imag))
        c = acc.setdefault(key, [0.0, 0.0, 0j, 0j, 0.0])
        for k, v in enumerate((w.rpm * d, w.load * d, x * d, n, d)):
            c[k] += v
    return [(r / d, l / d, x / d, n, d) for r, l, x, n, d in acc.values()]


def _linear(cells, lag, p):
    """(g, own, the misfit) for one way: least squares on
    n / d = T (g x fed + own)."""
    xx = oo = yy = 0.0
    xo = xy = oy = 0j
    for rpm, load, x, n, d in cells:
        t = way(rpm, load, lag, *p)
        a, y = t * x, n / d
        xx += d * abs(a) ** 2
        oo += d * abs(t) ** 2
        xo += d * a.conjugate() * t
        xy += d * a.conjugate() * y
        oy += d * t.conjugate() * y
        yy += d * abs(y) ** 2
    det = xx * oo - abs(xo) ** 2
    if det <= 1e-9 * xx * oo:
        raise ValueError("the maps feed one contrast all through: the engine's "
                         "own part is not told from it")
    g = (xy * oo - xo * oy) / det
    own = (xx * oy - xo.conjugate() * xy) / det
    return g, own, yy - (g.conjugate() * xy + own.conjugate() * oy).real


def fit(cells, lag, start=None):
    """(g volts a step, the engine's own part in steps, (volume, fixed,
    power), the misfit) -- a grid, then its steps halved."""
    step = [2.0, 0.005, 0.5]
    if start is None:
        grid = [(v, t, a) for v in range(4, 31, 2)
                for t in (-0.01, 0.0, 0.01, 0.02, 0.03) for a in (0.0, 1.0, 2.0)]
        start = min(grid, key=lambda p: _linear(cells, lag, p)[2])
    best, miss = tuple(start), _linear(cells, lag, start)[2]
    while step[0] > 0.05:
        moved = False
        for k in range(3):
            for s in (step[k], -step[k]):
                p = tuple(b + (s if i == k else 0.0) for i, b in enumerate(best))
                m = _linear(cells, lag, p)[2]
                if m < miss:
                    best, miss, moved = p, m, True
        if not moved:
            step = [s / 2.0 for s in step]
    g, own, miss = _linear(cells, lag, best)
    return g, own / g, best, miss


def off_the_idle(g, lag, p):
    """Degrees between a step's angle here, carried to the idle by the
    same way, and `probecyl.GAIN`'s."""
    f, load = IDLE_AT
    there = g * way(f * 120.0, load, lag, *p)
    return math.degrees(cmath.phase(there / probecyl.GAIN))


def jackknife(groups, maps, lag, start):
    """The own part's standard error, (1 less 4, 2 less 3): each of the
    groups of windows left out in turn."""
    got = []
    for k in range(len(groups)):
        rest = [w for i, g in enumerate(groups) if i != k for w in g]
        got.append(fit(cells_of(rest, maps), lag, start)[1])
    n, mean = len(got), sum(got) / len(got)
    return tuple(math.sqrt((n - 1) / n * sum(part(g - mean) ** 2 for g in got))
                 for part in (lambda z: z.real, lambda z: z.imag))


# --- the report -------------------------------------------------------------

def report(taken, recipe=RECIPE, model=True, out=sys.stdout):
    """`taken` is [(name, windows)]."""
    maps = maps_of(recipe)
    wins = [w for _, ws in taken for w in ws]
    for name, ws in taken:
        print(f"{name}: {len(ws) * WINDOW_S:.0f} s steady on the loop at "
              f"{RPM_BANDS[0]}-{RPM_BANDS[-1]} rpm", file=out)
    if not wins:
        return
    print(f"the ripple once an engine cycle, mV at degrees +- error (at "
          f"{BESIDE} of its frequency) -- fed: 4 over 1, by "
          f"{recipe if wins[0].fed is None else 'the factors the ECU sends'}, steps",
          file=out)
    for a, b in zip(RPM_BANDS, RPM_BANDS[1:]):
        for lo, hi in zip(LOAD_BANDS, LOAD_BANDS[1:]):
            cell = [w for w in wins if a <= w.rpm < b and lo <= w.load < hi]
            if len(cell) * WINDOW_S < CELL_S:
                continue
            h, e = pooled([w.sums for w in cell])
            c, _ = pooled([w.beside for w in cell])
            x = sum(fed_in(w, maps) for w in cell) / len(cell)
            print(f"  {a}-{b} rpm, A6 {lo:3d}-{hi:<3d} {len(cell) * WINDOW_S:5.0f} s "
                  f"{1e3 * abs(h):5.1f} at {math.degrees(cmath.phase(h)):4.0f} "
                  f"+-{1e3 * e:.1f}  ({1e3 * abs(c):.1f})  fed {-x.real:.1f}", file=out)
    if not model:
        return
    if len(wins) * WINDOW_S < 300:
        print("  under five minutes: no model", file=out)
        return
    groups = [ws for _, ws in taken if ws]
    if len(groups) < 3:
        groups = [wins[k * len(wins) // 8:(k + 1) * len(wins) // 8] for k in range(8)]
    print("the engine's own part, steps of 1/128 beside what the maps feed "
          "(the richer side positive):", file=out)
    for lag in LAGS:
        try:
            g, own, p, _ = fit(cells_of(wins, maps), lag)
            e14, e23 = jackknife(groups, maps, lag, p)
        except ValueError as e:
            print(f"  {e}", file=out)
            return
        print(f"  the probe's lag {1e3 * lag:2.0f} ms: 1 less 4 {own.real:+.1f} +-{e14:.1f}, "
              f"2 less 3 {own.imag:+.1f} +-{e23:.1f}; the way {p[0]:.1f} / A6 of a cycle "
              f"and {1e3 * p[1]:.0f} ms; a step's angle against the idle's "
              f"{off_the_idle(g, lag, p):+.0f} deg", file=out)


def maps_of(recipe):
    """{cylinder: the six rows of eight} of a recipe with a map for each."""
    r = m59img.RECIPES.get(recipe)
    maps = r.get("cylfuel") if r is not None else None
    if maps is None:
        raise SystemExit(f"{recipe}: no recipe with a map for each cylinder")
    return maps


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+", metavar="FILE", help="_z1 captures with 0x6B3 or 0x6B4")
    ap.add_argument("--recipe", default=RECIPE,
                    help="the image's recipe, for its maps (default: %(default)s, "
                         "whose rows from 1,480 rpm every image to release 10 has; "
                         "not used where the capture carries the ECU's own factors)")
    ap.add_argument("--no-model", action="store_true", help="the cells alone")
    args = ap.parse_args(argv)
    maps_of(args.recipe)
    taken = [(os.path.basename(p), read(p)) for p in args.files]
    report(taken, args.recipe, not args.no_model)
    return 0 if any(ws for _, ws in taken) else 1


if __name__ == "__main__":
    sys.exit(main())
