#!/usr/bin/env python3
"""The whole range of a drive in one reading, from the ECU's own frames.

    python tools/enginemap.py CAPTURE... [--counts]

Written 28/12/2026 (`docs/proposals.md`'s F9, in the plan as a step of its
own): the reading of 22/12 (`docs/engine-health/refuted.md` D21, *The whole
range on the frame*; `evidence.md` S3, *Off the idle on the frame*) was made
with scratch scripts that were not kept. This is those, one tool, run by
`aftercapture.py` with every capture, so that a drive is read over its whole
range and not at its warm stop alone. A capture with the ECU's frames (0x6B0
and 0x6B1, or a `...-tel9` image's 0x6B4 to 0x6B6); everything **warm**
(the coolant at `misfthreshold.WARM_C` and over), by engine speed and the
load `A6`, cylinders 1, 2, 3, 4:

* **the seconds** spent in each cell;
* **the roughness with the fuel cut** -- nothing burning, so what the four
  read is the crank wheel's two halves: 1 and 4 over nought, 2 and 3 under,
  the pair's term (1 + 4 - 2 - 3) / 4 growing with the engine speed, and
  nothing inside the pairs (the ECU stores a segment's time uncorrected on
  the cut: `ecu/README.md`, *Where the wheel's correction enters*);
* **the roughness under load**, the fuel on: 1 less 4 and 3 less 2, which
  the wheel cannot make (each pair is on the same teeth), and a stroke's
  scatter -- half the span from the 16th to the 84th of a hundred, the
  four's mean;
* **every misfire the ECU counted with the car moving**, and what the pedal,
  the fuel and the gear were doing: within `LIFT_S` of the pedal's release
  (the closed-throttle flag's turn, `closedflag.py`), the engine drawn down
  under `DRAWN_RPM` in gear, a light pedal, or none of them; `--counts`
  lists each;
* **the lambda controller** on the loop, its mean by cell, and how much of
  a cell's time the loop was closed; **the front probe at full throttle**
  by engine speed, beside 032 as the capture began and ended;
* **the knock sensor's four levels** by engine speed (026's slots are
  cylinders 1, 3, 4, 2 by the ECU's code; printed 1, 2, 3, 4);
* **the spark by the pedal**: the advance with the pedal released (the
  flag set, the fuel on) and at each load with it open.

`series()` is three of its figures for `changecheck.py` (`map_...`): the
two contrasts at `A6` 40-90 and 2,000-3,500 rpm, and the lift's counts an
hour of driving.

Nothing here judges: a cell under `EVALS_MIN` evaluations a cylinder, or
`CELL_S` seconds, is left empty.
"""

import argparse
import bisect
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ecu"))
import canlog  # noqa: E402
import closedflag  # noqa: E402
import ecuframe  # noqa: E402
import m59tel  # noqa: E402
import misfthreshold  # noqa: E402
import tipinscan  # noqa: E402

CYLS = (1, 2, 3, 4)
RPM_EDGES = (1200, 1600, 2000, 2500, 3000, 3500, 4000, 4500, 5000, 5600, 7000)
LOAD_EDGES = (0, 20, 40, 90, 130, 256)
UNDER_LOAD = 2                # the first load band read as "under load": A6 40 and over
EVALS_MIN = 20                # evaluations a cylinder for a cell's roughness
CELL_S = 5.0                  # seconds for any other figure of a cell
GAP_S = 0.1                   # a frame's time counts for no more than this
STALE_S = 1.5                 # a slow cell's value holds this long
CUT_SETTLED_S = 0.5           # the fuel cut this long before an evaluation counts as on it
LIFT_S = 1.2                  # a count this soon after the pedal's release is the lift's
DRAWN_RPM = 950.0             # the engine drawn down to under this in gear
FULL_THROTTLE = tipinscan.PULL_THROTTLE
FULL_SETTLED_S = 0.5
#: 026's slots by cylinder: the ECU's code has them 1, 3, 4, 2.
KNOCK_SLOT = {1: 0, 3: 1, 4: 2, 2: 3}
#: `series()`: the contrasts' cell.
SERIES_RPM = (2000, 3500)
SERIES_LOAD = (40, 90)


class Held:
    """A cell's samples [(t, value)], the last at or before a time; None
    where there is none or it is older than `stale`."""

    def __init__(self, samples, stale=STALE_S):
        self.t = [t for t, _ in samples]
        self.v = [v for _, v in samples]
        self.stale = stale

    def at(self, t):
        i = bisect.bisect_right(self.t, t) - 1
        if i < 0 or t - self.t[i] > self.stale:
            return None
        return self.v[i]


def band(v, edges):
    """The index of `v`'s band between `edges`, None outside them."""
    if v < edges[0] or v >= edges[-1]:
        return None
    return bisect.bisect_right(edges, v) - 1


def label(i, edges):
    return f"{edges[i]}-{edges[i + 1]}" if i + 2 < len(edges) else f"{edges[i]}+"


def gear(rpm, kmh):
    """1 to 5 by the road speed a thousand revolutions, None standing."""
    if kmh < closedflag.MOVING_KMH or rpm < 500:
        return None
    return 1 + bisect.bisect_right(tipinscan.GEAR_EDGES, kmh / (rpm / 1000.0))


def _spread(xs):
    xs = sorted(xs)
    return (xs[int(0.84 * (len(xs) - 1))] - xs[int(0.16 * (len(xs) - 1))]) / 2.0


def _mean(xs):
    return sum(xs) / len(xs)


class Drive:
    """A capture on one clock: the bus's frames, the ECU's cells, the
    coolant; `None` from `read()` where it has no frame of the ECU's."""

    def __init__(self, bus, rows, second, clt):
        self.bus, self.rows, self.second = bus, rows, second
        self.t = [r[0] for r in bus]
        self.floor = closedflag.floor_of(bus)
        self.load = Held(ecuframe.series(rows, "load"))
        self.clt = Held(clt, stale=60.0)
        if any("loop" in r.fields for r in rows[:2000]):
            loop = [(r.t, r.fields["loop"]) for r in rows if "loop" in r.fields]
        else:
            loop = [(r.t, r.fields["loop_front"] >> 2 & 1) for r in second
                    if "loop_front" in r.fields]
        self.loop = Held(loop, stale=3.0)
        self.closings = [t for t, _, closed in closedflag.flips(bus, self.floor)[1] if closed]

    def frame(self, t):
        """The 0x280 frame at or before `t`, None before the first."""
        i = bisect.bisect_right(self.t, t) - 1
        return self.bus[i] if i >= 0 and t - self.t[i] <= GAP_S * 5 else None

    def warm(self, t):
        c = self.clt.at(t)
        return c is not None and c >= misfthreshold.WARM_C

    def cut_for(self, t):
        """Seconds the fuel had been cut at `t` (0x280's b1 at 0), 0.0 with
        the fuel on."""
        i = bisect.bisect_right(self.t, t) - 1
        if i < 0 or self.bus[i][3] != 0 or self.bus[i][1] <= closedflag.CUT_RPM:
            return 0.0
        j = i
        while j > 0 and self.bus[j - 1][3] == 0 and self.t[i] - self.t[j - 1] < 30.0:
            j -= 1
        return t - self.t[j]

    def full_for(self, t):
        """Seconds the pedal had been at full throttle at `t`."""
        i = bisect.bisect_right(self.t, t) - 1
        if i < 0 or self.bus[i][2] < FULL_THROTTLE:
            return 0.0
        j = i
        while j > 0 and self.bus[j - 1][2] >= FULL_THROTTLE and self.t[i] - self.t[j - 1] < 60.0:
            j -= 1
        return t - self.t[j]


def drive(path, frames, rows=None, second=None):
    """The `Drive` of a capture's parsed `frames` (and `ecuframe.read_both()`'s
    rows of them, where the caller has them); None without the ECU's frames."""
    if rows is None:
        rows, _, second = ecuframe.read_both(path, frames)
    if not any("load" in r.fields for r in rows):
        return None
    return Drive(tipinscan.read(path, frames), rows, second,
                 misfthreshold.coolant(frames, frames[0].ts_ms))


def read(path):
    return drive(path, canlog.parse_file(path))


def seconds(d):
    """({(rpm band, load band): warm seconds with the engine there}, warm
    seconds running, warm seconds moving)."""
    cells = collections.Counter()
    running = moving = 0.0
    for a, b in zip(d.bus, d.bus[1:]):
        dt = min(b[0] - a[0], GAP_S)
        if a[1] <= closedflag.RUNNING_RPM or not d.warm(a[0]):
            continue
        running += dt
        if a[7] >= closedflag.MOVING_KMH:
            moving += dt
        i, a6 = band(a[1], RPM_EDGES), d.load.at(a[0])
        if i is not None and a6 is not None:
            cells[i, band(a6, LOAD_EDGES)] += dt
    return cells, running, moving


def roughness(d):
    """({rpm band: {cylinder: [roughness]}} with the fuel cut, {(rpm band,
    load band): {cylinder: [roughness]}} with it on), warm, the car
    moving; the ECU's unit."""
    rough, _ = ecuframe.evaluations(d.rows)
    cut = collections.defaultdict(lambda: {c: [] for c in CYLS})
    on = collections.defaultdict(lambda: {c: [] for c in CYLS})
    for c in CYLS:
        for t, v in rough[c]:
            f = d.frame(t)
            if f is None or f[7] < closedflag.MOVING_KMH or not d.warm(t):
                continue
            i = band(f[1], RPM_EDGES)
            if i is None:
                continue
            since = d.cut_for(t)
            if since >= CUT_SETTLED_S:
                cut[i][c].append(v)
            elif since == 0.0:
                a6 = d.load.at(t)
                j = band(a6, LOAD_EDGES) if a6 is not None else None
                if j is not None and j >= UNDER_LOAD:
                    on[i, j][c].append(v)
    return cut, on


def contrasts(cell):
    """(evaluations of the cylinder with fewest, the four's means, the
    pair's term, 1 less 4, 3 less 2, a stroke's scatter), None under
    `EVALS_MIN`."""
    n = min(len(cell[c]) for c in CYLS)
    if n < EVALS_MIN:
        return None
    m = {c: _mean(cell[c]) for c in CYLS}
    return (n, m, (m[1] + m[4] - m[2] - m[3]) / 4.0, m[1] - m[4], m[3] - m[2],
            _mean([_spread(cell[c]) for c in CYLS]))


def pooled(on, rpm=SERIES_RPM, load=SERIES_LOAD):
    """The cells of `roughness()`'s second inside one stretch, as one."""
    out = {c: [] for c in CYLS}
    for (i, j), cell in on.items():
        if (rpm[0] <= RPM_EDGES[i] and RPM_EDGES[i + 1] <= rpm[1]
                and load[0] <= LOAD_EDGES[j] and LOAD_EDGES[j + 1] <= load[1]):
            for c in CYLS:
                out[c] += cell[c]
    return out


Count = collections.namedtuple("Count", "t cyl rpm load gear pedal fuel what")


def counts(d):
    """Every misfire the ECU counted with the car moving, warm or not."""
    out = []
    for t, c in misfthreshold.rises(d.rows):
        f = d.frame(t)
        if f is None or f[7] < closedflag.MOVING_KMH:
            continue
        pedal = f[2] - d.floor
        k = bisect.bisect_right(d.closings, t) - 1
        if k >= 0 and t - d.closings[k] <= LIFT_S:
            what = "lift"
        elif f[1] < DRAWN_RPM:
            what = "drawn down"
        elif pedal > closedflag.FLOOR_OVER:
            what = "light pedal"
        else:
            what = "other"
        out.append(Count(t, c, f[1], d.load.at(t), gear(f[1], f[7]), pedal,
                         "cut" if f[3] == 0 else "on", what))
    return out


def controller(d):
    """({(rpm band, load band): [the controller's %] on the loop}, {cell:
    (samples on the loop, samples)}, {rpm band: [front probe V at full
    throttle]})."""
    lam = collections.defaultdict(list)
    share = collections.defaultdict(lambda: [0, 0])
    full = collections.defaultdict(list)
    front = Held([(t, m59tel.scaled("front", v)) for t, v in ecuframe.series(d.rows, "front")],
                 stale=0.3)
    for t, raw in ecuframe.series(d.rows, "lambda"):
        f = d.frame(t)
        if f is None or f[1] <= closedflag.RUNNING_RPM or not d.warm(t):
            continue
        i, a6, loop = band(f[1], RPM_EDGES), d.load.at(t), d.loop.at(t)
        if i is None or a6 is None or loop is None:
            continue
        key = (i, band(a6, LOAD_EDGES))
        share[key][1] += 1
        if loop:
            share[key][0] += 1
            lam[key].append(m59tel.scaled("lambda", raw))
        if d.full_for(t) >= FULL_SETTLED_S:
            v = front.at(t)
            if v is not None:
                full[i].append(v)
    return lam, share, full


def adaptation(d):
    """((additive %, multiplicative %) first, the same last), None each
    where the frames carry none."""
    add = [m59tel.scaled("adapt_add", v) for _, v in ecuframe.series(d.rows, "adapt_add")]
    mul = [m59tel.scaled("adapt_mul", v) for _, v in ecuframe.series(d.rows, "adapt_mul")]
    if not add or not mul:
        return None, None
    return (add[0], mul[0]), (add[-1], mul[-1])


def knock_levels(d):
    """{rpm band: {cylinder: [the knock sensor's level, V]}}, warm."""
    out = collections.defaultdict(lambda: {c: [] for c in CYLS})
    for r in d.second:
        for c in CYLS:
            v = r.fields.get(f"knock_s{KNOCK_SLOT[c]}")
            if v is None:
                continue
            f = d.frame(r.t)
            if f is None or not d.warm(r.t):
                continue
            i = band(f[1], RPM_EDGES)
            if i is not None:
                out[i][c].append(m59tel.scaled2(f"knock_s{KNOCK_SLOT[c]}", v))
    return out


def spark(d):
    """({rpm band: [advance, deg BTDC] with the pedal released and the fuel
    on}, {(rpm band, load band): [advance] with it open}), warm, moving."""
    shut = collections.defaultdict(list)
    open_ = collections.defaultdict(list)
    for r in d.second:
        v = r.fields.get("spark")
        if v is None:
            continue
        f = d.frame(r.t)
        if f is None or f[7] < closedflag.MOVING_KMH or not d.warm(r.t) or f[3] == 0:
            continue
        i = band(f[1], RPM_EDGES)
        if i is None:
            continue
        deg = m59tel.scaled2("spark", v)
        if f[2] <= d.floor + closedflag.FLOOR_OVER:
            shut[i].append(deg)
        else:
            a6 = d.load.at(r.t)
            if a6 is not None:
                open_[i, band(a6, LOAD_EDGES)].append(deg)
    return shut, open_


def series(d):
    """`changecheck.py`'s three (`map_...`); a key left out where the
    drive cannot give it: `d14`, `d32` -- 1 less 4 and 3 less 2 at
    `SERIES_LOAD` and `SERIES_RPM`, the ECU's unit; `lift_h` -- the counts
    within `LIFT_S` of the pedal's release, an hour with the car moving
    (from ten minutes of it)."""
    out = {}
    got = contrasts(pooled(roughness(d)[1]))
    if got is not None:
        out["d14"], out["d32"] = got[3], got[4]
    moving = closedflag.flips(d.bus, d.floor)[0]
    if moving >= 600.0:
        out["lift_h"] = sum(c.what == "lift" for c in counts(d)) * 3600.0 / moving
    return out


def _row(name, cells, width=7):
    return f"    {name:>10}" + "".join(f"{c:>{width}}" for c in cells)


def _num(xs, fmt, least=1):
    return format(_mean(xs), fmt) if len(xs) >= least else ""


def report(path, show_counts=False, out=sys.stdout):
    name = os.path.basename(path)
    d = read(path)
    if d is None:
        print(f"{name}: no frame of the ECU's; nothing to read", file=out)
        return None
    loads = [label(j, LOAD_EDGES) for j in range(len(LOAD_EDGES) - 1)]
    bands = range(len(RPM_EDGES) - 1)
    cells, running, moving = seconds(d)
    print(f"{name}: warm {running / 60:.1f} min with the engine running, "
          f"{moving / 60:.1f} of them with the car moving; cylinders 1, 2, 3, 4", file=out)
    print("  seconds by engine speed (rpm) and load (A6):", file=out)
    print(_row("", loads), file=out)
    for i in bands:
        got = [cells.get((i, j), 0.0) for j in range(len(loads))]
        if sum(got) >= 1.0:
            print(_row(label(i, RPM_EDGES), [f"{s:.0f}" if s >= 0.5 else "" for s in got]),
                  file=out)

    cut, on = roughness(d)
    print("  the roughness with the fuel cut -- the crank wheel's two halves; the ECU's unit:",
          file=out)
    print(_row("", ("evals", "1", "2", "3", "4", "pair", "1-4", "3-2")), file=out)
    for i in bands:
        got = contrasts(cut[i]) if i in cut else None
        if got:
            n, m, pair, d14, d32, _ = got
            print(_row(label(i, RPM_EDGES), [n] + [f"{m[c]:+.2f}" for c in CYLS]
                       + [f"{pair:+.2f}", f"{d14:+.2f}", f"{d32:+.2f}"]), file=out)
    print("  the roughness under load, the fuel on -- 1 less 4, 3 less 2, a stroke's scatter:",
          file=out)
    under = [j for j in range(UNDER_LOAD, len(loads))]
    print(" " * 14 + "".join(f"{'A6 ' + loads[j]:^28}" for j in under), file=out)
    print(_row("", ("evals", "1-4", "3-2", "scat") * len(under)), file=out)
    for i in bands:
        line = []
        for j in under:
            got = contrasts(on[i, j]) if (i, j) in on else None
            line += ([got[0], f"{got[3]:+.2f}", f"{got[4]:+.2f}", f"{got[5]:.2f}"]
                     if got else [""] * 4)
        if any(line):
            print(_row(label(i, RPM_EDGES), line), file=out)

    found = counts(d)
    by = collections.Counter(c.cyl for c in found)
    what = collections.Counter(c.what for c in found)
    print(f"  the ECU's misfire counts with the car moving: {len(found)}"
          + (f" (1 {by[1]}, 2 {by[2]}, 3 {by[3]}, 4 {by[4]}): "
             f"{what['lift']} within {LIFT_S} s of the pedal's release, "
             f"{what['light pedal']} at a light pedal, "
             f"{what['drawn down']} with the engine drawn down under {DRAWN_RPM:.0f} rpm, "
             f"{what['other']} other" if found else ""), file=out)
    top = max((c.load for c in found if c.load is not None), default=None)
    if top is not None:
        print(f"      the highest load at a count: A6 {top}", file=out)
    if show_counts:
        for c in found:
            print(f"      {c.t:8.1f} s  cyl {c.cyl}  {c.rpm:5.0f} rpm  A6 "
                  f"{'-' if c.load is None else c.load:>3}  gear {c.gear or '-'}  pedal "
                  f"{c.pedal:+4d}  fuel {c.fuel:<3}  {c.what}", file=out)

    lam, share, full = controller(d)
    print("  the lambda controller on the loop, % (and the share of the time on the loop, %):",
          file=out)
    print(_row("", loads, 12), file=out)
    for i in bands:
        line = []
        for j in range(len(loads)):
            a, n = share.get((i, j), (0, 0))
            line.append(f"{_mean(lam[i, j]):+.1f} ({100 * a / n:.0f})"
                        if a >= 20 else (f"({100 * a / n:.0f})" if n >= 20 else ""))
        if any(line):
            print(_row(label(i, RPM_EDGES), line, 12), file=out)
    first, last = adaptation(d)
    if first:
        print(f"  032 as the capture began: {first[0]:+.1f} % additive, {first[1]:+.1f} % "
              f"multiplicative; at its end {last[0]:+.1f} and {last[1]:+.1f}", file=out)
    got = [(label(i, RPM_EDGES), full[i]) for i in bands if len(full.get(i, ())) >= 20]
    if got:
        print("  the front probe at full throttle, V: "
              + ", ".join(f"{k} {_mean(v):.2f}" for k, v in got), file=out)

    levels = knock_levels(d)
    got = [(i, levels[i]) for i in bands if i in levels and min(map(len, levels[i].values())) >= 5]
    if got:
        print("  the knock sensor's level, V:", file=out)
        print(_row("", CYLS), file=out)
        for i, cell in got:
            print(_row(label(i, RPM_EDGES), [f"{_mean(cell[c]):.1f}" for c in CYLS]), file=out)

    shut, open_ = spark(d)
    if shut or open_:
        print("  the spark by the pedal, deg BTDC (released with the fuel on; open, by A6):",
              file=out)
        print(_row("", ["released"] + loads, 9), file=out)
        for i in bands:
            line = [_num(shut.get(i, ()), ".1f", 10)] + [
                _num(open_.get((i, j), ()), ".1f", 10) for j in range(len(loads))]
            if any(line):
                print(_row(label(i, RPM_EDGES), line, 9), file=out)
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("captures", nargs="+", metavar="CAPTURE")
    ap.add_argument("--counts", action="store_true",
                    help="list every count with the car moving")
    a = ap.parse_args(argv)
    for path in a.captures:
        report(path, a.counts)


if __name__ == "__main__":
    main()
