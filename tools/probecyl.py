#!/usr/bin/env python3
"""The mixture by cylinder -- the front probe read against the engine's cycle.

docs/engine-health/evidence.md S1, *The mixture by cylinder, from the front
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
by against each other is the second harmonic's: 2-3 mV, and the first
one's distortion (*The ring*, below): not read.

`GAIN` turns the ripple into steps of the fuel factor (1/128, 0.78 %):
**measured, not assumed** -- the idle's four bytes are known on every
stop of an image with a map for each cylinder, and fifteen stops on
eight sets of them (`CALIBRATED_ON`) are fitted as ripple = GAIN x (what
the bytes say + what the engine adds). `fit()` is that fit; `--fit`
prints it with each stop left out in turn. Its residual is 14 % of the
size and 7 degrees (one stop, `111`, a third short): a contrast is good
to about a step and a half, and the sign of a large one is not in doubt.
`free_fit()` is the same with each contrast given a gain and an angle of
its own -- no quarter of a cycle assumed between the pairs -- and gives
the engine's own part as -4.5 / +0.2 steps for `fit()`'s -4.7 / -1.3:
4 richer than 1 either way, 2 and 3 not told apart. **The quarter of a
cycle is an assumption the car does not keep to the letter**: one
contrast moved at a time on one evening (C14, `109` to `114`) stood 59
degrees apart, all the stops 72 (evidence.md S1, *One contrast at a time*).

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

The ring
--------

A capture from an image that sends 0x6B3 (a recipe ending in `-tel7` or `-tel8`,
`102` on) carries the front probe at every one of the ECU's conversions,
10 ms apart -- 15 samples a cycle at the idle, each dated by the A/D
scan's place (`ecuframe.probe_ring()`). Read 21/12/2026, the day of its
first captures (docs/proposals.md's F7; evidence.md S1, *The probe at every
conversion*), and printed beside page 2's reading wherever a stop has it:

* `cycle_rows()` takes the mean over the one cycle about each sample off
  it -- the lambda loop's swing gone, the cycle's harmonics left whole --
  and `harmonics()` fits the first four. The ring is dated by page 2's
  frame of the same burst, so `GAIN` holds for it: **the same ripple at
  half the error**, and the calibration stays on page 2, which every
  capture has;
* `by_level()` reads the same by the probe's level (the cycle's mean):
  on its two plateaux the ripple is a quarter of a tenth of a volt, in
  its turn most of the probe's swing -- **a stop's figure in millivolts
  is mostly how long the probe stood in its turn**. `ripple(level=TURN)`
  is page 2's own reading of the turn, for the stops without the ring:
  nearer from stop to stop on one set of bytes, but not straight in the
  steps (the factory's split reads half the fed sets' there, a third
  whole), so it calibrates nothing;
* `bend()` sets the second harmonic against the first: at twice the
  first's angle below the threshold and against it above, it is the
  probe's bent curve and no pair against the other -- which would stand
  at one angle on both sides. That is what the ring showed;
* `--dips` reads the ring in bins of 10 ms where it has a hundred weak
  strokes to read.

What it does not say
--------------------

A weak stroke reads lean (`--dips`), so a cylinder that burns badly is
shown a little leaner than it is fed: under a step on the stops so far.
The probe's own gain moves from stop to stop (the 14 %; two stops on the
same bytes stood 10 mV apart), so **two sets of bytes a step or two apart
are not told from each other**. No one stop holds the fit since C14's
evening: any left out moves `GAIN` by 6 % and 2 degrees at most, the
engine's own part by six tenths of a step. Each stop's first
five minutes read some 8 degrees off the rest (the exhaust still hot from
the drive); the table keeps whole stops. Warm, standing, closed loop only.

    python probecyl.py FILE...                    each warm named stop
    python probecyl.py FILE --windows 5           and in pieces of 5 minutes
                                                  (beside each the same two
                                                  contrasts in the strokes'
                                                  work, cylscan.deviation)
    python probecyl.py FILE --bytes 1=130 2=128 3=128 4=130
    python probecyl.py FILE --dips                the probe after weak strokes
                                                  (at 10 ms on the ring)
    python probecyl.py FILE --cold                the cold standing stops
                                                  too (never written)
    python probecyl.py FILE... --write            the stops into the table
    python probecyl.py --fit                      GAIN from the table

The idle's bytes come from `--bytes`, else from the fuel factor's table
(docs/engine-health/cylinder-fuel.csv, `ecu/cylfuel.py stops`) by the
capture's number, else from the ECU's own status 0x6B2 where the run is
settled (`status_bytes`; a `...-tel5`, `...-tel6`, `...-tel7` or `...-tel8` capture); with none
the contrasts are printed as the probe has them, nothing is said of what
the engine adds, and `--write` writes nothing for that capture (the
audit's A015.4). **The table's bytes are a stretch's own** (the audit's
A017.3; `held_bytes()`): each row of it holds from its `t0` for its
`min`, and a stop -- or a piece under `--windows` -- takes the four that
hold from its first second to its last. On an image that changes them
with the engine running (`...-tel8`: a step of the trim, a SET) a stop
can hold two sets: its pieces are then each read on their own four, **a
piece or a whole stop with more than one set in it, or with its bytes
known for part of it alone, is read by the probe alone** (no "less the
bytes"), and such a stop is no row of the table (`--write` leaves it out
and says so), so `--fit` never takes it for one setting.
`aftercapture.py` runs it after every capture with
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
GAIN = cmath.rect(4.03e-3, math.radians(63.9))
#: The stops `GAIN` was fitted on (capture, the idle's bytes 1, 3, 4, 2).
CALIBRATED_ON = ((91, (128, 134, 134, 128)), (94, (128, 134, 134, 128)),
                 (97, (130, 136, 134, 128)), (98, (130, 136, 134, 128)),
                 (99, (128, 136, 134, 130)), (100, (130, 128, 130, 128)),
                 (101, (128, 138, 134, 128)), (103, (128, 138, 134, 128)),
                 (107, (128, 138, 134, 128)), (109, (128, 138, 134, 128)),
                 (110, (128, 134, 134, 132)), (111, (132, 138, 130, 128)),
                 (112, (132, 134, 138, 124)), (113, (130, 128, 130, 128)),
                 (114, (128, 138, 134, 128)))
#: Two of the probe's frames this far apart are a pair (40 ms a page).
PAIR_S = (0.030, 0.050)
#: The stroke times are a mean over this many strokes (a 0x280 frame
#: comes every 10 ms, a stroke takes 37).
SMOOTH_STROKES = 9
#: A stop shorter than this is not read.
MIN_STOP_S = 240.0
#: The ring (0x6B3): the harmonics of the cycle fitted, and the fewest
#: samples a fit takes.
ORDERS = (1, 2, 3, 4)
RING_MIN = 300
#: The probe in its turn, volts: `ripple()`'s `level` for page 2, the mean
#: of the four frames about a pair -- the two middle thirds of the turn,
#: wide enough for a fifth of a stop's pairs.
TURN = (0.26, 0.51)
#: The ring by the probe's level, volts of the cycle's mean: under the
#: first the lean plateau, over the last the rich one, between them the
#: probe's turn in three -- the switching threshold (0.435 V) in the
#: middle one.
LEVELS = (0.185, 0.335, 0.485, 0.610)
#: One step of the fuel factor in per cent.
STEP_PCT = 100.0 / 128
#: `dips()`: the window after a stroke's frame, its step, and how deep an
#: ordinary stroke may be.
DIP_SPAN_S = (-0.2, 1.0)
DIP_STEP_S = 0.04
DIP_RING_S = 0.01
ORDINARY_RPM = 4.0
#: `dips()`: weak strokes a set needs (the loop's swing, 0.3 V, over their
#: root is the noise: 100 leave 30 mV under a dip of 80 to 130).
DIP_MIN = 100
#: `held_bytes()`: the fuel factor's table gives a row's length in tenths
#: of a minute, so a row's end is good to this many seconds.
COVER_SLACK_S = 6.0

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

    def when(self, p):
        """`at()` turned round: the time at which the phase is p cycles;
        None outside the run."""
        x = p * 4.0 + self.first
        i = math.floor(x)
        if i < 0 or i + 1 >= len(self.T):
            return None
        return self.T[i] + (x - i) * (self.T[i + 1] - self.T[i])


# --- the ripple -------------------------------------------------------------

def ripple(phase, samples, t0=None, t1=None, level=None):
    """(the first harmonic of [(t, volts)] against the cycle, volts as a
    complex number; its standard error, volts; pairs of frames used) over
    t0..t1 -- the reading is Re(ripple x e^(2 pi i phase)); (None, None,
    n) with too few pairs. **With `level`, (lo, hi) volts, only the pairs
    about which the probe stood there**: the mean of the four frames
    about the pair -- one before it, one after, each 40 ms on, a cycle
    and a fifteenth -- in lo..hi (`TURN`: the probe in its turn; what
    the ring reads at every sample, `by_level()`)."""
    scc = scs = sss = scy = ssy = syy = 0.0
    n = 0
    two_pi = 2.0 * math.pi
    for i in range(len(samples) - 1):
        (ta, va), (tb, vb) = samples[i], samples[i + 1]
        if not PAIR_S[0] < tb - ta < PAIR_S[1]:
            continue
        if (t0 is not None and ta < t0) or (t1 is not None and tb >= t1):
            continue
        if level is not None:
            if i < 1 or i + 2 >= len(samples):
                continue
            (t_, v_), (tc, vc) = samples[i - 1], samples[i + 2]
            if not (PAIR_S[0] < ta - t_ < PAIR_S[1] and PAIR_S[0] < tc - tb < PAIR_S[1]):
                continue
            if not level[0] <= (v_ + va + vb + vc) / 4.0 < level[1]:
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


# --- the ring: the probe at every conversion --------------------------------

def cycle_rows(phase, ring, t0=None, t1=None):
    """[(the cycle's phase, the probe less its mean over the one cycle
    about the sample, that mean -- volts)] for every sample of `ring`
    ([(pass, t, volts, age)], `read_all()`'s) within t0..t1 whose cycle is
    whole: no pass missing from half a cycle before the sample to half a
    cycle after it.

    The mean over exactly one cycle holds none of the cycle's harmonics
    and nearly all of the lambda loop's swing, so what is left is the
    ripple and its noise, at every sample -- no pair of frames is needed
    as `ripple()` needs one, and the mean says **where on its curve the
    probe stood** (`LEVELS`)."""
    ts = [r[1] for r in ring]
    area = [0.0]                    # the integral of the series, sample to sample
    for a, b in zip(ring, ring[1:]):
        area.append(area[-1] + 0.5 * (a[2] + b[2]) * (b[1] - a[1]))

    def upto(x, i):
        """The integral to time x, which lies between samples i and i + 1."""
        (_, ta, va, _), (_, tb, vb, _) = ring[i], ring[i + 1]
        v = va + (vb - va) * (x - ta) / (tb - ta)
        return area[i] + 0.5 * (va + v) * (x - ta)

    out = []
    for _, t, v, _ in ring:
        if (t0 is not None and t < t0) or (t1 is not None and t >= t1):
            continue
        p = phase.at(t)
        if p is None:
            continue
        a, b = phase.when(p - 0.5), phase.when(p + 0.5)
        if a is None or b is None:
            continue
        ia, ib = bisect.bisect_right(ts, a) - 1, bisect.bisect_left(ts, b)
        if ia < 0 or ib >= len(ring) or ib <= ia:
            continue
        if ring[ib][0] - ring[ia][0] != ib - ia:      # a pass missing in the cycle
            continue
        mean = (upto(b, ib - 1) - upto(a, ia)) / (b - a)
        out.append((p, v - mean, mean))
    return out


def harmonics(rows, lo=None, hi=None):
    """({order: the harmonic, volts as a complex number}, the standard
    error of one, the samples) of `cycle_rows()`'s rows whose cycle's
    mean lies in lo..hi volts -- least squares on `ORDERS`, the reading
    Re(harmonic x e^(2 pi i order phase)); ({}, None, n) with under
    `RING_MIN` samples. Order 1 is `ripple()`'s own quantity."""
    two_pi = 2.0 * math.pi
    m = 2 * len(ORDERS)
    mat = [[0.0] * m for _ in range(m)]
    vec = [0.0] * m
    syy = 0.0
    n = 0
    for p, y, mean in rows:
        if (lo is not None and mean < lo) or (hi is not None and mean >= hi):
            continue
        basis = []
        for k in ORDERS:
            basis.append(math.cos(two_pi * k * p))
            basis.append(math.sin(two_pi * k * p))
        for i, bi in enumerate(basis):
            vec[i] += bi * y
            row = mat[i]
            for j, bj in enumerate(basis):
                row[j] += bi * bj
        syy += y * y
        n += 1
    if n < RING_MIN:
        return {}, None, n
    try:
        x = _solve(mat, vec)
    except ValueError:
        return {}, None, n
    left = max(syy - sum(a * b for a, b in zip(x, vec)), 0.0) / (n - m)
    return ({k: complex(x[2 * i], -x[2 * i + 1]) for i, k in enumerate(ORDERS)},
            math.sqrt(2.0 * left / n), n)


def by_level(rows):
    """[(lo, hi, the share of the samples, harmonics, se)] of
    `cycle_rows()`'s rows in the bands of `LEVELS` by the cycle's mean:
    the lean plateau, the three thirds of the probe's turn, the rich
    plateau. A band with too few samples has no harmonics."""
    edges = (None,) + LEVELS + (None,)
    out = []
    for lo, hi in zip(edges, edges[1:]):
        h, se, n = harmonics(rows, lo, hi)
        out.append((lo, hi, n / len(rows) if rows else 0.0, h, se))
    return out


def bend(h):
    """Degrees by which the second harmonic's angle stands off twice the
    first's, -180..180: **about 0 where the probe's curve bends upward
    and about 180 where it bends down, if the second is the first one's
    distortion** (a sine through a curve gives its square, at twice the
    angle, with the sign of the bend); a pair fed richer than the other
    would give the same angle on both sides."""
    d = math.degrees(cmath.phase(h[2]) - 2.0 * cmath.phase(h[1]))
    return (d + 180.0) % 360.0 - 180.0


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

def dips(run, samples, depth=cylscan.WEAK_RPM, step=DIP_STEP_S):
    """{cylinder, and 0 for the four pooled: (weak strokes, [(seconds
    after the stroke's 0x280 frame, the front probe after a weak stroke
    less after an ordinary one, volts)])} -- the lean dip a weak stroke
    leaves at the probe, and when, in bins of `step` (page 2's 40 ms;
    `DIP_RING_S` for the ring's samples). The lambda loop's swing is in
    every sample and only averages out: a set of under `DIP_MIN` weak
    strokes is left out."""
    ts = [t for t, _ in samples]
    steps = int(round((DIP_SPAN_S[1] - DIP_SPAN_S[0]) / step)) + 1

    def mean_after(times):
        acc, cnt = [0.0] * steps, [0] * steps
        for t in times:
            a = bisect.bisect_left(ts, t + DIP_SPAN_S[0])
            b = bisect.bisect_right(ts, t + DIP_SPAN_S[1])
            for k in range(a, b):
                i = int(round((ts[k] - t - DIP_SPAN_S[0]) / step))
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
        out[cyl] = (len(weak[cyl]), [(DIP_SPAN_S[0] + k * step, a - b)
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


def fuel_spans(cap, table=FUEL_TABLE):
    """The fuel factor's table for capture `cap` as stretches of time:
    [(from s, to s, the idle's bytes 1, 3, 4, 2)], one a row, in order --
    a row holds from its `t0` for its `min` minutes. [] without the
    capture or the table."""
    if cap is None or not os.path.exists(table):
        return []
    out = []
    with open(table, newline="") as fh:
        for row in csv.DictReader(fh):
            if int(row["cap"]) != cap:
                continue
            s = float(row["t0"])
            out.append((s, s + 60.0 * float(row["min"]),
                        tuple(int(row[k]) for k in ("f1", "f3", "f4", "f2"))))
    return sorted(out)


def held_bytes(spans, a, b):
    """(the four that `spans` (`fuel_spans()`) hold from a to b, None) --
    **one set of bytes through the whole of it, or none** (the audit's
    A017.3: a stop was given the bytes of the row that began nearest its
    start, and on an image that changes them with the engine running a
    stop of two sets, and its second half, read as the first set's).
    (None, None) where no row reaches into a..b: the table says nothing
    of it. (None, why) where rows do and one four cannot be named: rows
    of more than one set in it, or rows for part of it alone (what
    `cylfuel.py stops` leaves out -- a stretch under four minutes on one
    four, the time before the first status). The rows' ends are the
    table's, a tenth of a minute: `COVER_SLACK_S` is allowed at each end
    and at each joint, and a row that reaches in by no more counts for
    nothing."""
    slack = min(COVER_SLACK_S, 0.25 * (b - a))
    near = sorted((s, e, f) for s, e, f in spans if min(e, b) - max(s, a) > slack)
    if not near:
        return None, None
    if len({f for _, _, f in near}) > 1:
        return None, "more than one set of bytes in it"
    at = a
    for s, e, _ in near:
        if s - at > slack:
            break
        at = max(at, e)
    if b - at > slack:
        return None, "its bytes known for part of it alone"
    return near[0][2], None


def table_bytes(cap, a, b, table=FUEL_TABLE):
    """`held_bytes()` of capture `cap` from a to b seconds by the fuel
    factor's table: (the idle's bytes 1, 3, 4, 2, None), (None, None)
    with nothing there, (None, why) with no one set."""
    return held_bytes(fuel_spans(cap, table), a, b)


def other_bytes(path, a, b, four):
    """Whether 0x6B2 says other four than `four` (1, 3, 4, 2) anywhere from
    a to b seconds: the times of the whole format 6 statuses that do. The
    table cannot say it of a few seconds -- its rows' ends are good to
    `COVER_SLACK_S`, and `cylfuel.py stops` leaves a short stretch out --
    and a stop with another set in it for six seconds read as held
    throughout (the audit's E08.1)."""
    key = os.path.abspath(path)
    if key not in _STATUS:
        _STATUS.clear()
        _STATUS[key] = [(t, tuple(s["four"])) for t, s in ecuframe.fuel_status(path)
                        if s["version"] == 6 and s["whole"]] if os.path.isfile(path) else []
    return [t for t, f in _STATUS[key] if a <= t <= b and f != tuple(four)]


_STATUS = {}


def status_bytes(path):
    """The idle's bytes 1, 3, 4, 2 the ECU says it ran from the start on,
    by 0x6B2 (`ecuframe.selection()`): on `...-tel6` the four of a settled
    run whatever their source (the image's own included), on `...-tel5`
    a request's while used; None where the run is not settled or the
    capture has no 0x6B2 -- **and on a trimming image (`...-tel8`) once
    the four have moved with the engine running** (`steps`): no one set
    is the capture's then, and a stop is read by the probe alone unless
    the factor's table holds its bytes."""
    s = ecuframe.selection(path)
    if not s or not s["settled"] or s.get("steps"):
        return None
    if s.get("version") == 6 and s["source"] in ("IMAGE", "TEMP", "SAVED"):
        return tuple(s["bytes"])
    return tuple(s["used"]) if s["used"] else None


def read_all(path, cold=False):
    """(the warm named standing runs of `MIN_STOP_S` and more -- with
    `cold` the cold ones too --, the front
    probe [(t, volts)] of 0x6B0's page 2, the rear probe the same, the
    ring) of a capture with 0x6B0. **The ring** is the front probe at
    every conversion, 0x6B3 (`ecuframe.probe_ring()`; a recipe ending in
    `-tel7`): [(the pass's number, t, volts, the probe's age at the pass
    in ms)], [] on a capture without the frame. **Its samples are dated
    as page 2's are, by the frame of the pass and not at the conversion**
    some milliseconds before it (`_after_page2()`), so that `GAIN`'s
    angle -- fitted on page 2 -- holds for both; a pass whose number
    does not follow is dropped (a torn frame's)."""
    frames = canlog.parse_file(path)
    data = cylscan.read(path, frames)
    rows, _, _ = ecuframe.read_both(path, frames)
    front, rear = (one_in_four([r for r in rows if name in r.fields], name) for name in ("front", "rear"))
    runs = [run for run in cylscan.idle_runs(data)
            if run.named and run.T[-1] - run.T[1] >= MIN_STOP_S
            and (cold or (cylscan.oil_at(data["oil"], run.T[1]) or 0.0)
                 >= cylscan.WARM_OIL_C)]
    probe = ecuframe.read_probe(path, frames)
    late = _after_page2(probe, [r for r in rows if "front" in r.fields])
    ring = []
    for n, t, raw, age in ecuframe.probe_ring(probe)[0]:
        if not ring or (n > ring[-1][0] and t - late > ring[-1][1]):
            ring.append((n, t - late, m59tel.scaled("front", raw), age))
    _RING.clear()
    _RING[os.path.abspath(path)] = ring
    return runs, front, rear, ring


def one_in_four(rows, name):
    """[(t, volts)] of a probe as 0x6B0's page 2 has it, a pass in four, 40 ms
    apart -- what `ripple()`'s pairs (`PAIR_S`) are made of. On a `-tel9` image
    the probe comes with every pass, 10 ms apart: **until 29/12/2026 the pairs
    there were only those the adapter's losses had left 40 ms apart by chance**,
    a few hundred for some 33,000 a stop, and none on a filtered capture, its losses too
    sparse (`157`: "no warm named stop"). The frame's own counter picks the pass."""
    gaps = sorted(b.t - a.t for a, b in zip(rows, rows[1:]))
    if gaps and gaps[len(gaps) // 2] < PAIR_S[0]:
        rows = [r for r in rows if r.counter % 4 == 0]
    return [(r.t, m59tel.scaled(name, r.fields[name])) for r in rows]


#: The ring of the capture `read_all()` read last, by its path: `read()`
#: keeps its three results, and `ring_of()` finds the fourth without the
#: capture being parsed again.
_RING = {}


def ring_of(path):
    """The ring of a capture (`read_all()`'s fourth): the one just read,
    else read now; [] for a path that is no file."""
    key = os.path.abspath(path)
    if key in _RING:
        return _RING[key]
    return read_all(path)[3] if os.path.isfile(path) else []


def _after_page2(probe, page2):
    """Seconds by which 0x6B3 stands behind the 0x6B0 page 2 of its own
    burst on the bus, the median: the ECU asks for it later in the same
    pass (a millisecond on `102` and `103`), and the ring is dated by
    page 2's frame so that the two are one reading. 0.0 with no pair."""
    times = [r.t for r in page2]
    gaps = []
    for r in probe:
        i = bisect.bisect_left(times, r.t - 0.005)
        for q in page2[i:i + 2]:
            if q.counter == r.counter & 15 and abs(q.t - r.t) < 0.005:
                gaps.append(r.t - q.t)
                break
    gaps.sort()
    return gaps[len(gaps) // 2] if gaps else 0.0


def read(path, cold=False):
    """`read_all()` without the ring: (runs, front, rear)."""
    return read_all(path, cold)[:3]


def stop_rows(path, minutes=None, four=None, cold=False):
    """One dict a stop -- and, with `minutes`, one a piece of it -- of a
    capture: `FIELDS`, the ripple as `r`, the bytes' part as `x` (None
    with no bytes known). **Each row takes the bytes held through its own
    stretch** (the audit's A017.3): `four` if given, else the fuel
    factor's table from the row's first second to its last
    (`table_bytes()`), else -- where the table says nothing of it -- the
    one four 0x6B2 gives the capture (`status_bytes()`); a row the table
    holds more than one set for, or holds for part alone, or in which
    0x6B2 says other four (`other_bytes()`), has no bytes
    (`x` None, `f1`-`f2` empty) and says why in `why`, so the pieces of a
    stop the bytes changed in are each read on their own and the stop's
    whole row on none. **`whole` marks the stop's own row alone**, never
    a piece that happens to span it (a window as long as the stop or
    longer is no piece; the audit's A015.4), and `minutes` must be a
    positive, finite length. On a capture with 0x6B3 each row holds the
    ring's reading too (`ring`: the harmonics, their standard error, the
    samples, the probe's age at the pass as its quartiles, and for the
    whole stop `by_level()`'s bands); `cold` reads the cold stops too."""
    if minutes is not None and not (math.isfinite(minutes) and minutes > 0):
        raise ValueError(f"a window of {minutes} minutes: a positive length is wanted")
    runs, front, rear = read(path, cold)
    ring = ring_of(path)
    cap = number(path)
    out = []
    status = []                                  # 0x6B2's four, read once if wanted
    for run in runs:
        phase = Phase(run)
        t0, t1 = run.T[1], run.T[-1]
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
            if four:
                f, why = four, None
            else:
                f, why = table_bytes(cap, a, b)
                if f is not None and other_bytes(path, a, b, f):
                    f, why = None, "more than one set of bytes in it (0x6B2)"
            if f is None and why is None:         # the table silent: the capture's one four
                if not status:
                    status.append(status_bytes(path))
                f = status[0]
            rr, _, _ = ripple(phase, rear, a, b)
            turn, turn_se, turn_n = ripple(phase, front, a, b, level=TURN)
            level = cylscan.deviation(run, *run.span(a, b))
            row = dict(cap=cap if cap is not None else os.path.basename(path),
                       t0=round(t0), min=round((t1 - t0) / 60.0, 1),
                       from_min=round((a - t0) / 60.0, 1), to_min=round((b - t0) / 60.0, 1),
                       mv=round(abs(r) * 1000.0, 2),
                       deg=round(math.degrees(cmath.phase(r)), 1),
                       se_mv=round(se * 1000.0, 2), pairs=n,
                       rear_mv=round(abs(rr) * 1000.0, 2) if rr is not None else "",
                       r=r, x=from_bytes(f) if f else None, why=why, whole=i == 0,
                       # the same two contrasts in the strokes' work, points
                       work=complex(level[1] - level[4], level[2] - level[3])
                       if level else None, ring=None,
                       # the same in the probe's turn alone: (ripple, se,
                       # the share of the pairs), None with too few
                       turn=(turn, turn_se, turn_n / n) if turn is not None else None)
            for k, v in zip(("f1", "f3", "f4", "f2"), f or ("",) * 4):
                row[k] = v
            if ring:
                rows = cycle_rows(phase, ring, a, b)
                h, hse, hn = harmonics(rows)
                if h:
                    row["ring"] = dict(
                        h=h, se=hse, n=hn,
                        # the whole stop alone is read by the probe's level
                        levels=by_level(rows) if i == 0 else None,
                        age=ages_of(ring, a, b))
            out.append(row)
    return out


def ages_of(ring, a, b):
    """The probe's age at its quarters from second a to b of the ring; None
    where the capture does not say it (release 10 sends no scan's place; 11 and on
    every 0.36 s, 0x6B6's page 9)."""
    at = [t for _, t, _, _ in ring]
    ages = sorted(g for _, _, _, g in ring[bisect.bisect_left(at, a):bisect.bisect_left(at, b)]
                  if g is not None)
    return (ages[len(ages) // 4], ages[3 * len(ages) // 4]) if ages else None


def table_rows(table=TABLE):
    """The table's rows as `fit()` takes them: [(cap, from_min, what the
    bytes say, the ripple)] for the whole stops."""
    out = []
    with open(table, newline="") as fh:
        for row in csv.DictReader(fh):
            if float(row["from_min"]) != 0.0 or float(row["to_min"]) != float(row["min"]):
                continue
            if not all(row[k] for k in ("f1", "f3", "f4", "f2")):
                continue                # no one set of bytes: nothing to fit on
            x = from_bytes(tuple(int(row[k]) for k in ("f1", "f3", "f4", "f2")))
            r = cmath.rect(float(row["mv"]) / 1000.0, math.radians(float(row["deg"])))
            out.append((int(row["cap"]), float(row["from_min"]), x, r))
    return out


def write_table(rows, table=TABLE):
    """The whole stops of `rows` into the table, each capture's replaced.
    **Only complete records replace** (the audit's A015.4): a whole stop
    whose bytes are not known, or two whole rows of one stop, raise
    ValueError and nothing is written -- the table's rows for that
    capture are never dropped for none. **A whole stop held on more than
    one set of bytes is no row** (`why`; the audit's A017.3: the table
    is what `GAIN` is fitted on, a stop a set): it is left out, the
    capture's other stops are written, and a row the table held for it
    goes with the capture's old rows. Returns the rows written."""
    whole = [r for r in rows if r["whole"] and not r.get("why")]
    left = {str(r["cap"]) for r in rows if r["whole"] and r.get("why")}
    unknown = sorted({str(r["cap"]) for r in whole if r["x"] is None})
    if unknown:
        raise ValueError(f"no bytes known for a stop of {', '.join(unknown)}: "
                         "nothing written (--bytes, or the fuel factor's table)")
    keys = [(str(r["cap"]), int(r["t0"])) for r in whole]
    if len(keys) != len(set(keys)):
        raise ValueError("two whole rows for one stop: nothing written")
    kept = []
    caps = {str(r["cap"]) for r in whole} | left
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


def report(path, minutes=None, four=None, out=sys.stdout, cold=False):
    rows = stop_rows(path, minutes, four, cold)
    name = os.path.basename(path)
    print(f"{name}: the front probe against the engine's cycle; steps of the "
          f"fuel factor ({STEP_PCT:.2f} %), the richer cylinder's side +", file=out)
    if not rows:
        print(f"    no {'' if cold else 'warm '}named stop of four minutes with the "
              "ECU's frame", file=out)
        return rows
    stop = None                                   # the whole row's four: a piece says its own
    for row in rows:
        x = contrasts(row["r"])
        four = tuple(row[k] for k in ("f1", "f3", "f4", "f2"))
        named = "bytes 1=%s 2=%s 3=%s 4=%s" % tuple(
            row[f"f{c}"] for c in cylscan.SHOWN)
        if row["whole"]:
            stop = four
            bytes_ = (named if row["x"] is not None else
                      f"no one set of bytes for the whole stop ({row['why']}): "
                      "read by the probe alone, and no row of the table"
                      + ("" if minutes else "; --windows reads its pieces")
                      if row.get("why") else "bytes not known")
            print(f"  {row['t0']:6d} s  {row['min']:5.1f} min  {bytes_}", file=out)
            head = "      whole    "
        else:
            head = f"    {row['from_min']:4.0f}-{row['to_min']:<4.0f} min"
        line = (f"{head} {row['mv']:5.1f} mV at {row['deg']:+6.1f} deg "
                f"(se {row['se_mv']:.1f}; rear {row['rear_mv']} mV) | by the probe "
                f"{_pair(x)}")
        if row["x"] is not None:
            if four != stop:                      # the bytes changed in the stop
                line += f" | on {named}"
            line += f" | less the bytes {_pair(x - row['x'])}"
        elif row.get("why") and not row["whole"]:
            line += f" | no one set of bytes ({row['why']})"
        if row["work"] is not None:
            line += f" | the strokes' work, points {_pair(row['work'])}"
        ring = row["ring"]
        if ring and not row["whole"]:
            line += f" | the ring {_polar(ring['h'][1])} (se {ring['se'] * 1000.0:.1f})"
        print(line, file=out)
        if row["whole"] and row.get("turn"):
            turn, turn_se, share = row["turn"]
            print(f"      in the probe's turn (the four frames about a pair at "
                  f"{TURN[0]:.2f}-{TURN[1]:.2f} V, {100.0 * share:.0f} % of the pairs): "
                  f"{_polar(turn)} (se {turn_se * 1000.0:.1f})", file=out)
        if ring and row["whole"]:
            _report_ring(row, out)
    return rows


def _polar(z):
    return f"{abs(z) * 1000.0:5.1f} mV at {math.degrees(cmath.phase(z)):+6.1f} deg"


def _report_ring(row, out):
    """The whole stop on the ring: its first harmonic beside page 2's,
    the higher ones, and the two by the probe's level."""
    ring = row["ring"]
    h = ring["h"]
    x = contrasts(h[1])
    age = ring["age"]
    old = ("" if age is None else
           f", the probe {age[0]}-{age[1]} ms old at the pass" if age[0] != age[1]
           else f", the probe {age[0]} ms old at the pass")
    line = (f"      the ring  {_polar(h[1])} (se {ring['se'] * 1000.0:.1f}; "
            f"{ring['n']} samples at every conversion{old}) | by the probe {_pair(x)}")
    if row["x"] is not None:
        line += f" | less the bytes {_pair(x - row['x'])}"
    print(line, file=out)
    print("        the cycle's harmonics 2, 3, 4: "
          + ", ".join(f"{abs(h[k]) * 1000.0:.1f} mV at {math.degrees(cmath.phase(h[k])):+.0f}"
                      for k in ORDERS[1:]), file=out)
    print("        by the probe's level (the mean over the cycle about each sample):",
          file=out)
    for lo, hi, share, hh, se in ring["levels"]:
        band = (f"under {hi:.3f} V" if lo is None else f"over {lo:.3f} V" if hi is None
                else f"{lo:.3f}-{hi:.3f} V")
        line = f"          {band:>15}  {100.0 * share:4.1f} % of the samples"
        if hh:
            line += (f"   1st {_polar(hh[1])} (se {se * 1000.0:.1f})   2nd "
                     f"{abs(hh[2]) * 1000.0:5.1f} mV, {bend(hh):+4.0f} deg off twice "
                     f"the 1st's angle")
        print(line, file=out)
    below = [(hh, s_) for lo, hi, s_, hh, _ in ring["levels"]
             if hh and hi is not None and hi <= LEVELS[1]]
    above = [(hh, s_) for lo, hi, s_, hh, _ in ring["levels"]
             if hh and lo is not None and lo >= LEVELS[2]]
    if below and above:
        print("        the 2nd harmonic: 0 deg off where the probe's curve bends up, "
              "180 where it bends down, is the 1st one's distortion and no pair "
              "against the other", file=out)


def report_dips(path, out=sys.stdout):
    runs, front, _, ring = read_all(path)
    step, every = DIP_STEP_S, 2
    if ring:                        # the probe at every conversion: 10 ms
        front, step, every = [(t, v) for _, t, v, _ in ring], DIP_RING_S, 4
    print(f"{os.path.basename(path)}: the front probe after a weak stroke less after "
          "an ordinary one, mV, by the time from the stroke's 0x280 frame"
          + (f" -- at every conversion (0x6B3), {step * 1000.0:.0f} ms a bin"
             if ring else ""), file=out)
    lag = -math.degrees(cmath.phase(GAIN)) / 360.0 % 1.0
    for run in runs:
        rpm = sum(run.R) / len(run.R)
        cycle = 120.0 / rpm
        print(f"  {run.T[1]:6.0f} s  {(run.T[-1] - run.T[1]) / 60.0:5.1f} min; GAIN's "
              f"angle puts a cylinder's gas {lag:.2f} of a cycle after its frame: "
              f"{', '.join(f'{(lag + k) * cycle:.2f}' for k in (1, 2, 3))} s", file=out)
        found = dips(run, front, step=step)
        if not found:
            weak = sum(1 for i in range(1, len(run))
                       if run.E[i] is not None and run.E[i] <= -cylscan.WEAK_RPM)
            print(f"    {weak} weak strokes, under {DIP_MIN}: not read", file=out)
        for cyl, (n, series) in sorted(found.items()):
            v, t = dip_of(series)
            who = f"cylinder {cyl}" if cyl else "the four pooled"
            shown = "  ".join(f"{t:+.2f}:{v * 1000.0:+4.0f}" for t, v in series[::every])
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
        raise SystemExit("--bytes wants 1=V 2=V 3=V 4=V")
    return tuple(four[c] for c in cylscan.FIRING_ORDER)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", metavar="FILE", help="_z1 captures with 0x6B0")
    ap.add_argument("--windows", type=float, metavar="MIN",
                    help="each stop in pieces of MIN minutes too")
    ap.add_argument("--bytes", nargs=4, metavar="C=V",
                    help="the idle's four bytes, 1=V 2=V 3=V 4=V (else the fuel "
                         "factor's table by the capture's number and each stretch's "
                         "own time, else 0x6B2)")
    ap.add_argument("--dips", action="store_true",
                    help="the probe after each cylinder's weak strokes")
    ap.add_argument("--cold", action="store_true",
                    help="the cold standing stops too (never written to the table)")
    ap.add_argument("--write", action="store_true",
                    help="the whole stops into docs/engine-health/probe-cylinders.csv "
                         "(a stop held on more than one set of bytes is left out)")
    ap.add_argument("--fit", action="store_true",
                    help="GAIN and the engine's own part from the table")
    args = ap.parse_args(argv)
    if not args.files and not args.fit:
        ap.error("a capture, or --fit")
    if args.cold and args.write:
        ap.error("--cold reads; the table holds warm stops alone")
    four = _bytes_arg(args.bytes) if args.bytes else None
    for path in args.files:
        if args.dips:
            report_dips(path)
            continue
        if args.windows is not None and not (math.isfinite(args.windows) and args.windows > 0):
            ap.error("--windows wants a positive number of minutes")
        rows = report(path, args.windows, four, cold=args.cold)
        if args.write:
            try:
                n = write_table(rows)
            except ValueError as e:
                print(f"    NOT WRITTEN: {e}")
                continue
            left = sum(1 for r in rows if r["whole"] and r.get("why"))
            print(f"    {n} stop(s) written to {os.path.relpath(TABLE)}"
                  + (f"; {left} left out, no one set of bytes through the stop "
                     "(the table and --fit hold a stop on one set)" if left else ""))
    if args.fit:
        report_fit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
