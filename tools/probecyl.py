#!/usr/bin/env python3
"""The mixture by cylinder -- the front probe read against the engine's cycle.

docs/engine-health/open.md S1, *The mixture by cylinder, from the front
probe*. Written 21/12/2026 for the owner's request to read the four stops
of the `...-tel6` night (`98`-`101`) again on what the ECU's own frame
gives at its rate. Kept as a tool for the reason cylscan.py gives for
itself: a reading made by a scratch script cannot be made again.

What it reads
-------------

The ECU's own frame 0x6B0 (ecu/m59tel.py) carries the front probe as the
ECU reads it, once in 40 ms -- about four samples in one cycle of the
engine at the idle (150 ms). The probe sits where the four cylinders'
exhaust has come together, and each cylinder's gas passes it in its turn:
**a cylinder richer than the others shows as a ripple of the probe's
voltage once a cycle**. Nothing of that is in a mean, and VCDS's 033 at
three samples a second could not show it.

`ripple()` takes it out by differences. Two frames 40 ms apart differ by
the lambda loop's slow swing, which does not know the crank, and by the
ripple, which does: the difference is fitted to the first harmonic of the
cycle's phase at the two frames (least squares, two unknowns). The phase
is cylscan.py's stroke count named by the camshaft's mark: 0 at the 0x280
frame that brings cylinder 1's stroke, a quarter for each next in the
firing order. The answer is a complex number, volts: its size the
ripple's, its angle where in the cycle the probe reads richest.

With the cylinders 1, 3, 4, 2 a quarter of a cycle apart, the first
harmonic of what they send is (x1 - x4) + i (x2 - x3): **two contrasts,
each inside a pair that fires a revolution apart**. What the pairs differ
by against each other is the second harmonic's, which the probe is too
slow for (3 mV, and the first one's distortion): not read.

`GAIN` turns the ripple into steps of the fuel factor (1/128, 0.78 %):
**measured, not assumed** -- the idle's four bytes are known on every
stop of an image with a map for each cylinder, and seven stops on five
sets of them (`CALIBRATED_ON`) are fitted as ripple = GAIN x (what the
bytes say + what the engine adds). `fit()` is that fit; `--fit` prints
it with each stop left out in turn. Its residual is 11 % of the size and
5 degrees: a contrast is good to about a step and a half, and the sign of
a large one is not in doubt. `free_fit()` is the same with each contrast
given a gain and an angle of its own -- no quarter of a cycle assumed
between the pairs -- and gives the engine's own part as -3.7 / -2.4
steps for `fit()`'s -4.1 / -1.3: the same answer by another road.

Three checks, each printed:

* **the rear probe** read the same way shows 1 mV where the front shows
  20 to 70: the ripple is the gas ahead of the converter, not the wiring;
* **two stops on the same bytes agree** (`97` and `98`; `94` and `99`,
  two images that give the same two contrasts) -- the table;
* **the gas's time** (`--dips`): a weak stroke shows at the front probe
  as a lean dip 0.36 to 0.44 s after its 0x280 frame, and `GAIN`'s angle
  -- fitted on the fuel bytes alone -- puts a cylinder's gas 0.42 s
  after it (0.27 or 0.57 with a whole cycle less or more): two roads to
  one number, as near as the frame's 40 ms -- a quarter of a cycle --
  can say.

What it does not say
--------------------

A weak stroke reads lean (`--dips`), so a cylinder that burns badly is
shown a little leaner than it is fed: under a step on the stops so far.
The probe's own gain moves from stop to stop (the 11 %; two stops on the
same bytes stood 10 mV apart), so **two sets of bytes a step or two apart
are not told from each other**: `GAIN` rests on the factory's split
(`100`) against the fed sets, and without that stop the fit gives 6.0 mV
a step and the engine's own part two steps elsewhere. Each stop's first
five minutes read some 8 degrees off the rest (the exhaust still hot from
the drive); the table keeps whole stops. Warm, standing, closed loop only.

    python probecyl.py FILE...                    each warm named stop
    python probecyl.py FILE --windows 5           and in pieces of 5 minutes
                                                  (beside each the same two
                                                  contrasts in the strokes'
                                                  work, cylscan.deviation)
    python probecyl.py FILE --bytes 1=130 3=128 4=130 2=128
    python probecyl.py FILE --dips                the probe after weak strokes
    python probecyl.py FILE... --write            the stops into the table
    python probecyl.py --fit                      GAIN from the table

The idle's bytes come from `--bytes`, else from the fuel factor's table
(docs/engine-health/cylinder-fuel.csv, `ecu/cylfuel.py stops`) by the
capture's number, else from the ECU's own status 0x6B2 where the run is
settled (`status_bytes`; a `...-tel5`, `...-tel6` or `...-tel7` capture); with none
the contrasts are printed as the probe has them, nothing is said of what
the engine adds, and `--write` writes nothing for that capture (the
audit's A015.4). `aftercapture.py` runs it after every capture with
0x6B0 (`probe`; with `--write`, the table).

Standard library only.
"""
from __future__ import annotations

import argparse
import bisect
import cmath
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "ecu"))
import canlog  # noqa: E402
import cylscan  # noqa: E402
import ecuframe  # noqa: E402
import m59tel  # noqa: E402

#: The ripple of one step of the fuel factor (1/128) inside a pair, in
#: volts, as a complex number: `fit()` on `CALIBRATED_ON`'s stops, whole.
#: Its angle is the gas's time from a cylinder's 0x280 frame to the probe.
GAIN = cmath.rect(4.5e-3, math.radians(66.0))
#: The stops `GAIN` was fitted on (capture, the idle's bytes 1, 3, 4, 2).
CALIBRATED_ON = ((91, (128, 134, 134, 128)), (94, (128, 134, 134, 128)),
                 (97, (130, 136, 134, 128)), (98, (130, 136, 134, 128)),
                 (99, (128, 136, 134, 130)), (100, (130, 128, 130, 128)),
                 (101, (128, 138, 134, 128)))
#: Two of the probe's frames this far apart are a pair (40 ms a page).
PAIR_S = (0.030, 0.050)
#: The stroke times are a mean over this many strokes (a 0x280 frame
#: comes every 10 ms, a stroke takes 37).
SMOOTH_STROKES = 9
#: A stop shorter than this is not read.
MIN_STOP_S = 240.0
#: One step of the fuel factor in per cent.
STEP_PCT = 100.0 / 128
#: `dips()`: the window after a stroke's frame, its step, and how deep an
#: ordinary stroke may be.
DIP_SPAN_S = (-0.2, 1.0)
DIP_STEP_S = 0.04
ORDINARY_RPM = 4.0
#: `dips()`: weak strokes a set needs (the loop's swing, 0.3 V, over their
#: root is the noise: 100 leave 30 mV under a dip of 80 to 130).
DIP_MIN = 100

TABLE = os.path.join(HERE, "..", "docs", "engine-health", "probe-cylinders.csv")
FUEL_TABLE = os.path.join(HERE, "..", "docs", "engine-health", "cylinder-fuel.csv")
FIELDS = ("cap", "t0", "min", "from_min", "to_min", "f1", "f3", "f4", "f2",
          "mv", "deg", "se_mv", "pairs", "rear_mv")


# --- the cycle's phase ------------------------------------------------------

class Phase:
    """The engine cycle's phase, in cycles, at any time inside a named
    run: 0 at the 0x280 frame that brings cylinder 1's stroke, a quarter
    on at cylinder 3's, a half at 4's, three quarters at 2's."""

    def __init__(self, run):
        n = len(run.T)
        h = SMOOTH_STROKES // 2
        acc = [0.0]
        for t in run.T:
            acc.append(acc[-1] + t)
        self.T = [(acc[i + h + 1] - acc[i - h]) / SMOOTH_STROKES
                  if h <= i < n - h else run.T[i] for i in range(n)]
        # cylscan.Run.cyl(): index slot2 is cylinder 2's, the next 1's
        self.first = run.slot2 + 1

    def at(self, t):
        i = bisect.bisect_right(self.T, t) - 1
        if i < 0 or i + 1 >= len(self.T):
            return None
        span = self.T[i + 1] - self.T[i]
        if span <= 0.0:
            return None
        return (i - self.first + (t - self.T[i]) / span) / 4.0


# --- the ripple -------------------------------------------------------------

def ripple(phase, samples, t0=None, t1=None):
    """(the first harmonic of [(t, volts)] against the cycle, volts as a
    complex number; its standard error, volts; pairs of frames used) over
    t0..t1 -- the reading is Re(ripple x e^(2 pi i phase)); (None, None,
    n) with too few pairs."""
    scc = scs = sss = scy = ssy = syy = 0.0
    n = 0
    two_pi = 2.0 * math.pi
    for (ta, va), (tb, vb) in zip(samples, samples[1:]):
        if not PAIR_S[0] < tb - ta < PAIR_S[1]:
            continue
        if (t0 is not None and ta < t0) or (t1 is not None and tb >= t1):
            continue
        pa, pb = phase.at(ta), phase.at(tb)
        if pa is None or pb is None:
            continue
        c = math.cos(two_pi * pb) - math.cos(two_pi * pa)
        s = math.sin(two_pi * pb) - math.sin(two_pi * pa)
        y = vb - va
        scc += c * c
        scs += c * s
        sss += s * s
        scy += c * y
        ssy += s * y
        syy += y * y
        n += 1
    det = scc * sss - scs * scs
    if n < 200 or det <= 0.0:
        return None, None, n
    a = (scy * sss - ssy * scs) / det
    b = (ssy * scc - scy * scs) / det
    left = max(syy - a * scy - b * ssy, 0.0) / (n - 2)
    se = math.sqrt(left * (scc + sss) / (2.0 * det))
    return complex(a, -b), se, n


def from_bytes(four):
    """What the idle's four bytes (cylinders 1, 3, 4, 2) say of the two
    contrasts, steps: (1 less 4) + i (2 less 3)."""
    b1, b3, b4, b2 = four
    return complex(b1 - b4, b2 - b3)


def contrasts(r, gain=None):
    """A ripple in steps of the fuel factor: (1 less 4) + i (2 less 3),
    the richer cylinder's side positive."""
    return r / (GAIN if gain is None else gain)


# --- GAIN -------------------------------------------------------------------

def _solve(m, v):
    """Gaussian elimination, a small system."""
    n = len(v)
    a = [row[:] + [v[i]] for i, row in enumerate(m)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(a[k][i]))
        if abs(a[p][i]) < 1e-12:
            raise ValueError("the stops do not tell the gain from the engine's own part")
        a[i], a[p] = a[p], a[i]
        for k in range(i + 1, n):
            f = a[k][i] / a[i][i]
            for j in range(i, n + 1):
                a[k][j] -= f * a[i][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (a[i][n] - sum(a[i][j] * x[j] for j in range(i + 1, n))) / a[i][i]
    return x


def _log_residuals(p, rows):
    gain, own = complex(p[0], p[1]), complex(p[2], p[3])
    out = []
    for x, r in rows:
        e = cmath.log(r / (gain * (own + x)))
        out.append(e)
    return [e.real for e in out] + [e.imag for e in out]


def fit(rows):
    """(GAIN, the engine's own part in steps, [(size's residual as a
    share, angle's in degrees)]) from [(what the bytes say, the ripple)]:
    ripple = GAIN x (own + bytes), the size and the angle weighed alike
    (the probe's gain moves from stop to stop, so the residual is taken
    of the logarithm). Needs stops on at least three sets of bytes."""
    if len({x for x, _ in rows}) < 3:
        raise ValueError("stops on at least three sets of bytes are needed")
    # a start: the linear fit r = g x + g own
    sxx = sum(abs(x) ** 2 for x, _ in rows)
    sx = sum(x for x, _ in rows)
    sxr = sum(x.conjugate() * r for x, r in rows)
    sr = sum(r for _, r in rows)
    n = len(rows)
    det = sxx * n - sx.conjugate() * sx
    g = (sxr * n - sx.conjugate() * sr) / det
    c = (sxx * sr - sx * sxr) / det
    p = [g.real, g.imag, (c / g).real, (c / g).imag]
    for _ in range(100):
        res = _log_residuals(p, rows)
        jac = []
        for j in range(4):
            q = p[:]
            h = 1e-7 * max(1.0, abs(p[j]))
            q[j] += h
            jac.append([(b - a) / h for a, b in zip(res, _log_residuals(q, rows))])
        m = [[sum(x * y for x, y in zip(jac[i], jac[j])) for j in range(4)]
             for i in range(4)]
        v = [-sum(x * y for x, y in zip(jac[i], res)) for i in range(4)]
        step = _solve(m, v)
        p = [a + b for a, b in zip(p, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    res = _log_residuals(p, rows)
    return (complex(p[0], p[1]), complex(p[2], p[3]),
            [(res[i], math.degrees(res[n + i])) for i in range(n)])


def free_fit(rows):
    """(the ripple of a step of 1 less 4, of a step of 2 less 3, the
    engine's own part in steps) with **each contrast given a gain and an
    angle of its own** -- `fit()` without its one assumption, that the
    two pairs' gas reaches the probe a quarter of a cycle apart and
    alike. Plain least squares on ripple = e14 b14 + e23 b23 + c; the
    own part is c taken apart on e14 and e23. A check on `fit()`, worse
    held than it: the sets of bytes so far lie nearly on one line."""
    if len({x for x, _ in rows}) < 4:
        raise ValueError("stops on at least four sets of bytes are needed")
    cols = [[x.real for x, _ in rows], [x.imag for x, _ in rows], [1.0] * len(rows)]
    m = [[sum(a * b for a, b in zip(ci, cj)) for cj in cols] for ci in cols]
    re = _solve(m, [sum(a * r.real for a, (_, r) in zip(c, rows)) for c in cols])
    im = _solve(m, [sum(a * r.imag for a, (_, r) in zip(c, rows)) for c in cols])
    e14, e23, c = (complex(a, b) for a, b in zip(re, im))
    own = _solve([[e14.real, e23.real], [e14.imag, e23.imag]], [c.real, c.imag])
    return e14, e23, complex(*own)


# --- the probe after a weak stroke ------------------------------------------

def dips(run, samples, depth=cylscan.WEAK_RPM):
    """{cylinder, and 0 for the four pooled: (weak strokes, [(seconds
    after the stroke's 0x280 frame, the front probe after a weak stroke
    less after an ordinary one, volts)])} -- the lean dip a weak stroke
    leaves at the probe, and when. The lambda loop's swing is in every
    sample and only averages out: a set of under `DIP_MIN` weak strokes
    is left out."""
    ts = [t for t, _ in samples]
    steps = int(round((DIP_SPAN_S[1] - DIP_SPAN_S[0]) / DIP_STEP_S)) + 1

    def mean_after(times):
        acc, cnt = [0.0] * steps, [0] * steps
        for t in times:
            a = bisect.bisect_left(ts, t + DIP_SPAN_S[0])
            b = bisect.bisect_right(ts, t + DIP_SPAN_S[1])
            for k in range(a, b):
                i = int(round((ts[k] - t - DIP_SPAN_S[0]) / DIP_STEP_S))
                if 0 <= i < steps:
                    acc[i] += samples[k][1]
                    cnt[i] += 1
        return [x / c if c else None for x, c in zip(acc, cnt)]

    weak = {c: [] for c in cylscan.FIRING_ORDER}
    plain = {c: [] for c in cylscan.FIRING_ORDER}
    for i in range(1, len(run)):
        if run.E[i] is None:
            continue
        if run.E[i] <= -depth:
            weak[run.cyl(i)].append(run.T[i])
        elif abs(run.E[i]) < ORDINARY_RPM:
            plain[run.cyl(i)].append(run.T[i])
    weak[0] = sorted(t for c in cylscan.FIRING_ORDER for t in weak[c])
    plain[0] = sorted(t for c in cylscan.FIRING_ORDER for t in plain[c])
    out = {}
    for cyl in (0,) + cylscan.FIRING_ORDER:
        if len(weak[cyl]) < DIP_MIN or len(plain[cyl]) < 200:
            continue
        w, p = mean_after(weak[cyl]), mean_after(plain[cyl])
        out[cyl] = (len(weak[cyl]), [(DIP_SPAN_S[0] + k * DIP_STEP_S, a - b)
                                     for k, (a, b) in enumerate(zip(w, p))
                                     if a is not None and b is not None])
    return out


def dip_of(series, span=(0.0, 0.8)):
    """(the deepest value, volts; its time, s) of `dips()`'s series
    within `span` of the stroke's frame."""
    t, v = min(((t, v) for t, v in series if span[0] <= t <= span[1]),
               key=lambda p: p[1])
    return v, t


# --- a capture --------------------------------------------------------------

def number(path):
    """A fixture's number from its name; None for another file."""
    head = os.path.basename(path).split("_", 1)[0]
    return int(head) if head.isdigit() else None


def table_bytes(cap, t0, table=FUEL_TABLE):
    """The idle's bytes 1, 3, 4, 2 of the stop of capture `cap` that
    starts nearest t0, from the fuel factor's table; None without one."""
    if cap is None or not os.path.exists(table):
        return None
    best = None
    with open(table, newline="") as fh:
        for row in csv.DictReader(fh):
            if int(row["cap"]) != cap:
                continue
            d = abs(float(row["t0"]) - t0)
            if best is None or d < best[0]:
                best = (d, tuple(int(row[k]) for k in ("f1", "f3", "f4", "f2")))
    return best[1] if best else None


def status_bytes(path):
    """The idle's bytes 1, 3, 4, 2 the ECU says it ran from the start on,
    by 0x6B2 (`ecuframe.selection()`): on `...-tel6` the four of a settled
    run whatever their source (the image's own included), on `...-tel5`
    a request's while used; None where the run is not settled or the
    capture has no 0x6B2."""
    s = ecuframe.selection(path)
    if not s or not s["settled"]:
        return None
    if s.get("version") == 6 and s["source"] in ("IMAGE", "TEMP", "SAVED"):
        return tuple(s["bytes"])
    return tuple(s["used"]) if s["used"] else None


def read(path):
    """(the warm named standing runs of `MIN_STOP_S` and more, the front
    probe [(t, volts)], the rear probe the same) of a capture with 0x6B0."""
    frames = canlog.parse_file(path)
    data = cylscan.read(path, frames)
    rows, _, _ = ecuframe.read_both(path, frames)
    front = [(r.t, m59tel.scaled("front", r.fields["front"]))
             for r in rows if r.page == 2]
    rear = [(r.t, m59tel.scaled("rear", r.fields["rear"]))
            for r in rows if r.page == 3]
    runs = [run for run in cylscan.idle_runs(data)
            if run.named and run.T[-1] - run.T[1] >= MIN_STOP_S
            and (cylscan._at(data["oil"], run.T[1], 0.0) or 0.0) >= cylscan.WARM_OIL_C]
    return runs, front, rear


def stop_rows(path, minutes=None, four=None):
    """One dict a stop -- and, with `minutes`, one a piece of it -- of a
    capture: `FIELDS`, the ripple as `r`, the bytes' part as `x` (None
    with no bytes known). **`whole` marks the stop's own row alone**, never
    a piece that happens to span it (a window as long as the stop or
    longer is no piece; the audit's A015.4), and `minutes` must be a
    positive, finite length."""
    if minutes is not None and not (math.isfinite(minutes) and minutes > 0):
        raise ValueError(f"a window of {minutes} minutes: a positive length is wanted")
    runs, front, rear = read(path)
    cap = number(path)
    out = []
    status = []                                  # 0x6B2's four, read once if wanted
    for run in runs:
        phase = Phase(run)
        t0, t1 = run.T[1], run.T[-1]
        f = four or table_bytes(cap, t0)
        if f is None:
            if not status:
                status.append(status_bytes(path))
            f = status[0]
        spans = [(t0, t1)]
        if minutes:
            a = t0
            while a + 30.0 * minutes <= t1:       # a last piece of half its length and more
                b = min(a + 60.0 * minutes, t1)
                if (a, b) != (t0, t1):            # the whole stop is not a piece of itself
                    spans.append((a, b))
                a += 60.0 * minutes
        for i, (a, b) in enumerate(spans):
            r, se, n = ripple(phase, front, a, b)
            if r is None:
                continue
            rr, _, _ = ripple(phase, rear, a, b)
            level = cylscan.deviation(run, *run.span(a, b))
            row = dict(cap=cap if cap is not None else os.path.basename(path),
                       t0=round(t0), min=round((t1 - t0) / 60.0, 1),
                       from_min=round((a - t0) / 60.0, 1), to_min=round((b - t0) / 60.0, 1),
                       mv=round(abs(r) * 1000.0, 2),
                       deg=round(math.degrees(cmath.phase(r)), 1),
                       se_mv=round(se * 1000.0, 2), pairs=n,
                       rear_mv=round(abs(rr) * 1000.0, 2) if rr is not None else "",
                       r=r, x=from_bytes(f) if f else None, whole=i == 0,
                       # the same two contrasts in the strokes' work, points
                       work=complex(level[1] - level[4], level[2] - level[3])
                       if level else None)
            for k, v in zip(("f1", "f3", "f4", "f2"), f or ("",) * 4):
                row[k] = v
            out.append(row)
    return out


def table_rows(table=TABLE):
    """The table's rows as `fit()` takes them: [(cap, from_min, what the
    bytes say, the ripple)] for the whole stops."""
    out = []
    with open(table, newline="") as fh:
        for row in csv.DictReader(fh):
            if float(row["from_min"]) != 0.0 or float(row["to_min"]) != float(row["min"]):
                continue
            x = from_bytes(tuple(int(row[k]) for k in ("f1", "f3", "f4", "f2")))
            r = cmath.rect(float(row["mv"]) / 1000.0, math.radians(float(row["deg"])))
            out.append((int(row["cap"]), float(row["from_min"]), x, r))
    return out


def write_table(rows, table=TABLE):
    """The whole stops of `rows` into the table, each capture's replaced.
    **Only complete records replace** (the audit's A015.4): a whole stop
    whose bytes are not known, or two whole rows of one stop, raise
    ValueError and nothing is written -- the table's rows for that
    capture are never dropped for none."""
    whole = [r for r in rows if r["whole"]]
    unknown = sorted({str(r["cap"]) for r in whole if r["x"] is None})
    if unknown:
        raise ValueError(f"no bytes known for a stop of {', '.join(unknown)}: "
                         "nothing written (--bytes, or the fuel factor's table)")
    keys = [(str(r["cap"]), int(r["t0"])) for r in whole]
    if len(keys) != len(set(keys)):
        raise ValueError("two whole rows for one stop: nothing written")
    kept = []
    caps = {str(r["cap"]) for r in whole}
    if os.path.exists(table):
        with open(table, newline="") as fh:
            kept = [r for r in csv.DictReader(fh) if r["cap"] not in caps]
    new = [{k: r[k] for k in FIELDS} for r in whole]
    allrows = sorted(kept + new, key=lambda r: (int(r["cap"]), int(r["t0"])))
    with open(table, "w", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(allrows)
    return len(new)


# --- the reports ------------------------------------------------------------

def _pair(z):
    return f"1 less 4 {z.real:+5.1f}   2 less 3 {z.imag:+5.1f}"


def report(path, minutes=None, four=None, out=sys.stdout):
    rows = stop_rows(path, minutes, four)
    name = os.path.basename(path)
    print(f"{name}: the front probe against the engine's cycle; steps of the "
          f"fuel factor ({STEP_PCT:.2f} %), the richer cylinder's side +", file=out)
    if not rows:
        print("    no warm named stop of four minutes with the ECU's frame", file=out)
        return rows
    for row in rows:
        x = contrasts(row["r"])
        if row["whole"]:
            bytes_ = ("bytes 1=%s 3=%s 4=%s 2=%s" % tuple(row[k] for k in ("f1", "f3", "f4", "f2"))
                      if row["x"] is not None else "bytes not known")
            print(f"  {row['t0']:6d} s  {row['min']:5.1f} min  {bytes_}", file=out)
            head = "      whole    "
        else:
            head = f"    {row['from_min']:4.0f}-{row['to_min']:<4.0f} min"
        line = (f"{head} {row['mv']:5.1f} mV at {row['deg']:+6.1f} deg "
                f"(se {row['se_mv']:.1f}; rear {row['rear_mv']} mV) | by the probe "
                f"{_pair(x)}")
        if row["x"] is not None:
            line += f" | less the bytes {_pair(x - row['x'])}"
        if row["work"] is not None:
            line += f" | the strokes' work, points {_pair(row['work'])}"
        print(line, file=out)
    return rows


def report_dips(path, out=sys.stdout):
    runs, front, _ = read(path)
    print(f"{os.path.basename(path)}: the front probe after a weak stroke less after "
          "an ordinary one, mV, by the time from the stroke's 0x280 frame", file=out)
    lag = -math.degrees(cmath.phase(GAIN)) / 360.0 % 1.0
    for run in runs:
        rpm = sum(run.R) / len(run.R)
        cycle = 120.0 / rpm
        print(f"  {run.T[1]:6.0f} s  {(run.T[-1] - run.T[1]) / 60.0:5.1f} min; GAIN's "
              f"angle puts a cylinder's gas {lag:.2f} of a cycle after its frame: "
              f"{', '.join(f'{(lag + k) * cycle:.2f}' for k in (1, 2, 3))} s", file=out)
        found = dips(run, front)
        if not found:
            print(f"    under {DIP_MIN} weak strokes: not read", file=out)
        for cyl, (n, series) in sorted(found.items()):
            v, t = dip_of(series)
            who = f"cylinder {cyl}" if cyl else "the four pooled"
            shown = "  ".join(f"{t:+.2f}:{v * 1000.0:+4.0f}" for t, v in series[::2])
            print(f"    {who}, {n} weak strokes: deepest {v * 1000.0:+.0f} mV "
                  f"at {t:+.2f} s", file=out)
            print(f"      {shown}", file=out)


def report_fit(table=TABLE, out=sys.stdout):
    rows = table_rows(table)
    data = [(x, r) for _, _, x, r in rows]
    gain, own, res = fit(data)
    print(f"{os.path.basename(table)}: ripple = GAIN x (the engine's own + the bytes), "
          f"{len(rows)} whole stops", file=out)
    print(f"  GAIN {abs(gain) * 1000.0:.2f} mV a step at {math.degrees(cmath.phase(gain)):+.1f} deg; "
          f"the engine's own {_pair(own)} steps", file=out)
    for (cap, _, x, r), (size, deg) in zip(rows, res):
        print(f"    {cap:4d}  bytes {_pair(x)}  ripple {abs(r) * 1000.0:5.1f} mV at "
              f"{math.degrees(cmath.phase(r)):+6.1f}  residual {size * 100.0:+4.0f} % {deg:+5.1f} deg",
              file=out)
    gains = [gain]
    for cap in sorted({c for c, _, _, _ in rows}):
        rest = [(x, r) for c, _, x, r in rows if c != cap]
        try:
            g, o, _ = fit(rest)
        except ValueError:
            continue
        gains.append(g)
        print(f"    without {cap:4d}: GAIN {abs(g) * 1000.0:.2f} at "
              f"{math.degrees(cmath.phase(g)):+.1f}; own {_pair(o)}", file=out)
    # a stop whose bytes are level inside both pairs shows the engine's
    # own part with no bytes to take off: read with every gain above
    for cap, _, x, r in rows:
        if x != 0:
            continue
        zs = [r / g for g in gains]
        print(f"    {cap:4d}, level bytes in both pairs, read with each gain above: "
              f"1 less 4 {min(z.real for z in zs):+.1f} to {max(z.real for z in zs):+.1f}, "
              f"2 less 3 {min(z.imag for z in zs):+.1f} to {max(z.imag for z in zs):+.1f}",
              file=out)
    # the same with no quarter of a cycle assumed between the pairs
    try:
        e14, e23, free = free_fit(data)
    except ValueError:
        return gain, own
    owns = [free]
    for cap in sorted({c for c, _, _, _ in rows}):
        rest = [(x, r) for c, _, x, r in rows if c != cap]
        if all(x != 0 for x, _ in rest) and any(x == 0 for x, _ in data):
            continue                # without its level stop it holds nothing
        try:
            owns.append(free_fit(rest)[2])
        except ValueError:
            continue
    print(f"  each contrast with a gain of its own: 1 less 4 {abs(e14) * 1000.0:.2f} mV at "
          f"{math.degrees(cmath.phase(e14)):+.0f} deg, 2 less 3 {abs(e23) * 1000.0:.2f} mV at "
          f"{math.degrees(cmath.phase(e23)):+.0f} deg ({math.degrees(cmath.phase(e23 / e14)):+.0f} "
          f"apart for the model's +90); the engine's own {_pair(free)}", file=out)
    print(f"    a stop left out in turn: 1 less 4 {min(z.real for z in owns):+.1f} to "
          f"{max(z.real for z in owns):+.1f}, 2 less 3 {min(z.imag for z in owns):+.1f} to "
          f"{max(z.imag for z in owns):+.1f}", file=out)
    return gain, own


def _bytes_arg(items):
    four = {}
    for item in items:
        c, _, v = item.partition("=")
        four[int(c)] = int(v)
    if sorted(four) != [1, 2, 3, 4]:
        raise SystemExit("--bytes wants 1=V 3=V 4=V 2=V")
    return tuple(four[c] for c in cylscan.FIRING_ORDER)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", metavar="FILE", help="_z1 captures with 0x6B0")
    ap.add_argument("--windows", type=float, metavar="MIN",
                    help="each stop in pieces of MIN minutes too")
    ap.add_argument("--bytes", nargs=4, metavar="C=V",
                    help="the idle's four bytes, 1=V 3=V 4=V 2=V (else the fuel "
                         "factor's table by the capture's number, else 0x6B2)")
    ap.add_argument("--dips", action="store_true",
                    help="the probe after each cylinder's weak strokes")
    ap.add_argument("--write", action="store_true",
                    help="the whole stops into docs/engine-health/probe-cylinders.csv")
    ap.add_argument("--fit", action="store_true",
                    help="GAIN and the engine's own part from the table")
    args = ap.parse_args(argv)
    if not args.files and not args.fit:
        ap.error("a capture, or --fit")
    four = _bytes_arg(args.bytes) if args.bytes else None
    for path in args.files:
        if args.dips:
            report_dips(path)
            continue
        if args.windows is not None and not (math.isfinite(args.windows) and args.windows > 0):
            ap.error("--windows wants a positive number of minutes")
        rows = report(path, args.windows, four)
        if args.write:
            try:
                n = write_table(rows)
            except ValueError as e:
                print(f"    NOT WRITTEN: {e}")
                continue
            print(f"    {n} stop(s) written to {os.path.relpath(TABLE)}")
    if args.fit:
        report_fit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
