#!/usr/bin/env python3
"""A first network on the car: the air by the plate, the engine speed and
the intake air.

Step 2 of docs/proposals.md's F15 (*the owner*, 25/12/2026). What comes
through the throttle in a steady state is the plainest thing an engine
does that no line describes: it rises with the plate until the engine
cannot draw more, and where that is goes with the engine speed. The air
mass meter says the truth 100 times a second (0x6B4), so there is something
to learn from and something to be held to.

**What is learnt from**: the rows of `tables.py` where the engine has stood
still for the air to have settled (`steady()`: the plate within 0.5 degrees
and the speed within 3 % over the last forty passes), every tenth of them.
At a standstill the car idles for most of a recording, so the rows are
*balanced* -- no more than 150 from a cell of plate and engine speed -- or
a model would learn the idle and little else.

**What is asked**: the air in g/s, given the plate (degrees), the engine
speed and the intake air (degC). Every model here is fitted to the
*logarithm* of the air, so that a miss counts in per cent: the air runs
from 2.5 g/s at the idle to 80 at full throttle, and an error counted in
grams would not see the idle at all.

**The models**, all from the same rows:

* a *line*: a weighted sum of the three inputs -- the plainest regression;
* a *quadratic*: the same with their squares and products, ten terms --
  the regression one writes by hand;
* a *map*: cells of plate and engine speed with the mean of the rows in
  each, an empty cell taking its nearest neighbour's -- the ECU's own way;
* the *map with the intake air*: the same cells and one number more, the
  slope of the logarithm by the intake air, fitted with them -- the ECU's
  own way too (a map and a correction), and **the rival that has the
  network's three inputs** (the audit's A019.1: a map of two inputs beside
  a network of three does not say what the network's shape is worth);
* the *map read between its points*: the same breakpoints read as the ECU
  reads a map of its own -- a value at each and the line between them --
  with the same slope by the intake air (`MapLines`; **named after the new
  captures' score was read**, and so no part of `held.py`'s rule A1);
* the *network* of `net.py`: three inputs, eight neurons, one answer, 41
  weights.

**What they are held to**: four whole captures none of them saw (`TEST`):
`129` with its full-throttle pulls, release 11's drive `132`, and both of
release 12's, `134` and `135`. Never rows drawn out of the captures learnt
from (`tables.py` says why).

**Outside what it was shown a network says anything**: the inputs are held
to the range of the rows learnt from before it is asked (`Air.predict()`),
and `Air.inside()` says which rows had to be.

    python lab/airnet.py fit [--starts 6] [--write]    # learn, score every model; --write: lab/air-net.json
    python lab/airnet.py score                         # the kept network on the test's captures again
    python lab/airnet.py rows                          # every capture's rows through each filter, and who gave any
    python lab/airnet.py held [CAPTURE...] [--starts 6]   # the kept network and its rivals capture by capture
    python lab/airnet.py held [CAPTURE...] --lines        # beside the map read between its points alone
    python lab/airnet.py ask --plate 12 --rpm 2500 [--intake 20]
    python lab/airnet.py curve --rpm 2500 [--intake 20]   # the air by the plate there: the network and the map

`fit` and `score` read the captures (`tables.py` keeps their tables);
`ask` and `curve` need the kept network alone."""
import argparse
import json
import math
import os
import sys
import time

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import net as netlib  # noqa: E402
import tables  # noqa: E402

KEPT = os.path.join(HERE, "air-net.json")
INPUTS = ("plate", "rpm", "intake")
#: The captures no model learns from.
TEST = (129, 132, 134, 135)
#: `steady()`: the passes the engine has to have stood still for, and how still.
WINDOW = 40
PLATE_STILL = 0.5
RPM_STILL = 0.03
RPM_RUNNING = 600.0
MOST_LOST = 3
EVERY = 10
#: `balanced()`: rows a cell, and the cells -- a degree of plate to 20, five
#: beyond, 250 rpm.
CELL_ROWS = 150
#: The network: its layers, its passes through the rows, its step.
SIZES = (3, 8, 1)
PASSES = 600
RATE = 0.003
BATCH = 128
#: The test's rows by the plate, degrees: (name, from, under).
REGIONS = (("idle", 0.0, 4.0), ("part throttle", 4.0, 40.0), ("open", 40.0, 999.0), ("all", 0.0, 999.0))
#: `held()`: under this many rows a cell is shown and decides nothing.
SPARSE = 100
#: `held()`'s larger network, the one a start is compared with.
LARGER = (3, 16, 16, 1)
#: `Map`'s edges.
MAP_PLATE = np.array([0, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 65, 80, 91.0])
MAP_RPM = np.array([600, 900, 1200, 1500, 1800, 2100, 2400, 2700, 3000, 3500, 4000, 4500, 5000,
                    5500, 6500.0])


# --- the rows ----------------------------------------------------------------

def steady(table):
    """The rows at whose end the plate and the engine speed have stood
    still for `WINDOW` passes, in a run with no more than `MOST_LOST`
    passes missing in a row, the engine running, every input known."""
    found = []
    for a, b in tables.runs(table, most=MOST_LOST):
        if b - a < WINDOW:
            continue
        plate = table["plate"][a:b].astype(np.float64)
        rpm = table["rpm"][a:b].astype(np.float64)
        known = ~np.isnan(rpm)
        if known.sum() < 2:
            continue
        # a pass whose 0x280 was lost takes its neighbours' speed for the test of stillness only
        filled = np.interp(np.arange(b - a), np.flatnonzero(known), rpm[known])
        p, r = sliding_window_view(plate, WINDOW), sliding_window_view(filled, WINDOW)
        still = (p.max(1) - p.min(1) <= PLATE_STILL) & (r.max(1) - r.min(1) <= RPM_STILL * r.mean(1))
        found.append(a + WINDOW - 1 + np.flatnonzero(still))
    rows = np.concatenate(found) if found else np.zeros(0, dtype=int)
    ok = ~np.isnan(table["rpm"][rows]) & ~np.isnan(table["intake"][rows])
    ok &= table["rpm"][rows] >= RPM_RUNNING
    return rows[ok]


def rows_of(captures, where=None):
    """(the inputs, the air, the capture's number) of every `EVERY`th
    steady row of the captures named."""
    X, y, c = [], [], []
    for n in captures:
        table = tables.table_of(str(n), where)
        if not len(table["t"]):
            continue
        rows = steady(table)[::EVERY]
        X.append(np.column_stack([table[name][rows] for name in INPUTS]))
        y.append(table["air"][rows])
        c.append(np.full(len(rows), n))
    if not X:
        return np.zeros((0, len(INPUTS))), np.zeros((0, 1)), np.zeros(0, dtype=int)
    return (np.concatenate(X).astype(np.float64), np.concatenate(y).astype(np.float64).reshape(-1, 1),
            np.concatenate(c))


def drawn(X, most=CELL_ROWS, seed=0):
    """The rows `balanced()` keeps, by their number: no more than `most`
    from a cell of plate and engine speed, drawn by chance."""
    rng = np.random.default_rng(seed)
    plate = np.where(X[:, 0] < 20, np.floor(X[:, 0]), 20 + np.floor((X[:, 0] - 20) / 5))
    cell = (plate * 100 + np.floor(X[:, 1] / 250)).astype(int)
    keep = []
    for k in np.unique(cell):
        i = np.flatnonzero(cell == k)
        keep.append(i if len(i) <= most else rng.choice(i, most, replace=False))
    return np.sort(np.concatenate(keep)) if keep else np.zeros(0, dtype=int)


def balanced(X, y, most=CELL_ROWS, seed=0):
    """No more than `most` rows from a cell of plate and engine speed, drawn
    by chance: the idle is nine rows of ten in a recording."""
    keep = drawn(X, most, seed)
    return X[keep], y[keep]


def candidates():
    """The captures a fit may learn from: every one of the releases with
    the frames that is not the test's. **Not all of them give a row**: on
    four the engine never ran (`117`, `118`, `131`, `133`)."""
    return [n for ns in tables.RELEASES.values() for n in ns if n not in TEST]


def counts(captures, where=None, learnt=True):
    """{capture: {rows, steady, every (the `EVERY`th of them), balanced (of
    those, what the balancing kept; None for a capture not learnt from),
    idle, part throttle, open (the kept rows by the plate)}}: what each
    capture gives through each filter (the audit's A019.1)."""
    out, X, c = {}, [], []
    for n in captures:
        table = tables.table_of(str(n), where)
        rows = steady(table) if len(table["t"]) else np.zeros(0, dtype=int)
        every = rows[::EVERY]
        out[int(n)] = {"rows": int(len(table["t"])), "steady": int(len(rows)), "every": int(len(every))}
        X.append(np.column_stack([table[name][every] for name in INPUTS]).astype(np.float64).reshape(-1, len(INPUTS)))
        c.append(np.full(len(every), n))
    X, c = np.concatenate(X), np.concatenate(c)
    keep = drawn(X) if learnt else np.arange(len(X))
    for n, got in out.items():
        mine = X[keep][c[keep] == n]
        got["balanced"] = int(len(mine)) if learnt else None
        for name, low, high in REGIONS[:-1]:
            got[name] = int(((mine[:, 0] >= low) & (mine[:, 0] < high)).sum())
    return out


def counted(by, out=sys.stdout, learnt=True):
    """`counts()` as a table."""
    kept = "balanced" if learnt else "every"
    print(f"{'capture':>8s}{'rows':>10s}{'steady':>10s}{'every ' + str(EVERY) + 'th':>12s}"
          + (f"{'balanced':>10s}" if learnt else "") + "".join(f"{name:>15s}" for name, _, _ in REGIONS[:-1]), file=out)
    for n, g in by.items():
        print(f"{n:>8d}{g['rows']:>10,d}{g['steady']:>10,d}{g['every']:>12,d}"
              + (f"{g['balanced']:>10,d}" if learnt else "") + "".join(f"{g[name]:>15,d}" for name, _, _ in REGIONS[:-1])
              + ("" if g[kept] else "   the engine never ran: no row"), file=out)
    total = lambda k: sum(g[k] for g in by.values())                         # noqa: E731
    print(f"{'all':>8s}{total('rows'):>10,d}{total('steady'):>10,d}{total('every'):>12,d}"
          + (f"{total('balanced'):>10,d}" if learnt else "") + "".join(f"{total(name):>15,d}" for name, _, _ in REGIONS[:-1]),
          file=out)


# --- the models: each fitted to the logarithm of the air, each asked in g/s -----

class Line:
    name = "a line"

    def terms(self, X):
        return np.column_stack([X, np.ones(len(X))])

    def __init__(self, X, y):
        self.w = np.linalg.lstsq(self.terms(X), np.log(y), rcond=None)[0]
        self.numbers = self.w.size

    def predict(self, X):
        return np.exp(self.terms(X) @ self.w)


class Quadratic(Line):
    name = "a quadratic"

    def terms(self, X):
        p, r, t = X[:, 0] / 50, X[:, 1] / 3000, X[:, 2] / 30
        return np.column_stack([np.ones(len(X)), p, r, t, p * p, r * r, t * t, p * r, p * t, r * t])


class Map:
    name = "a map"

    def _cell(self, X):
        i = np.clip(np.searchsorted(MAP_PLATE, X[:, 0], "right") - 1, 0, len(MAP_PLATE) - 2)
        j = np.clip(np.searchsorted(MAP_RPM, X[:, 1], "right") - 1, 0, len(MAP_RPM) - 2)
        return i, j

    def __init__(self, X, y):
        shape = (len(MAP_PLATE) - 1, len(MAP_RPM) - 1)
        total, self.rows = np.zeros(shape), np.zeros(shape)
        np.add.at(total, self._cell(X), np.log(y[:, 0]))
        np.add.at(self.rows, self._cell(X), 1)
        self.cells = np.where(self.rows > 0, total / np.maximum(self.rows, 1), np.nan)
        fi, fj = np.nonzero(self.rows > 0)
        for a, b in zip(*np.nonzero(self.rows == 0)):
            k = np.argmin((fi - a) ** 2 + (fj - b) ** 2)
            self.cells[a, b] = self.cells[fi[k], fj[k]]
        self.numbers = int((self.rows > 0).sum())

    def predict(self, X):
        return np.exp(self.cells[self._cell(X)]).reshape(-1, 1)


class MapIntake(Map):
    """The map and one number more: the logarithm's slope by the intake
    air, fitted with the cells (each cell's rows less their own means, one
    slope for all of them). The network's three inputs in the ECU's own
    shape."""
    name = "a map with the intake air"

    def __init__(self, X, y):
        Map.__init__(self, X, y)
        i, j = self._cell(X)
        shape = self.rows.shape
        mean_t = np.zeros(shape)
        np.add.at(mean_t, (i, j), X[:, 2])
        mean_t = mean_t / np.maximum(self.rows, 1)
        dt, dy = X[:, 2] - mean_t[i, j], np.log(y[:, 0]) - self.cells[i, j]
        self.slope = float((dt * dy).sum() / max((dt * dt).sum(), 1e-12))
        self.at = np.where(self.rows > 0, mean_t, np.nan)
        fi, fj = np.nonzero(self.rows > 0)
        for a, b in zip(*np.nonzero(self.rows == 0)):
            k = np.argmin((fi - a) ** 2 + (fj - b) ** 2)
            self.at[a, b] = self.at[fi[k], fj[k]]
        self.numbers += 1

    def predict(self, X):
        i, j = self._cell(X)
        return np.exp(self.cells[i, j] + self.slope * (X[:, 2] - self.at[i, j])).reshape(-1, 1)


class MapLines(Map):
    """A map read as the ECU reads one of its own: a value at each breakpoint
    and the line between them along both axes, and one slope of the logarithm
    by the intake air -- fitted to the rows by least squares, neighbouring
    points tied a little (`TIE`), so that a point no row reaches takes its
    neighbours'.

    **Read after the score** (the audit's A019.1, 27/12/2026): `held.py`'s
    rule A1 named the map of cells, written before the new captures were
    read; this rival was thought of when their score was in, and is the next
    round's (`later_rivals()`)."""
    name = "a map read between points"
    #: The weight of a difference between two neighbouring points beside a row's miss.
    TIE = 1e-3

    def _basis(self, X):
        p = np.clip(X[:, 0], MAP_PLATE[0], MAP_PLATE[-1])
        r = np.clip(X[:, 1], MAP_RPM[0], MAP_RPM[-1])
        i, j = self._cell(X)
        u = (p - MAP_PLATE[i]) / (MAP_PLATE[i + 1] - MAP_PLATE[i])
        v = (r - MAP_RPM[j]) / (MAP_RPM[j + 1] - MAP_RPM[j])
        A = np.zeros((len(X), len(MAP_PLATE) * len(MAP_RPM) + 1))
        rows = np.arange(len(X))
        for di, wu in ((0, 1 - u), (1, u)):
            for dj, wv in ((0, 1 - v), (1, v)):
                np.add.at(A, (rows, (i + di) * len(MAP_RPM) + (j + dj)), wu * wv)
        A[:, -1] = X[:, 2] - self.at
        return A

    def __init__(self, X, y):
        self.at = float(X[:, 2].mean())
        A = self._basis(X)
        n, across = A.shape[1], len(MAP_RPM)
        ties = []
        for a in range(len(MAP_PLATE)):
            for b in range(across):
                for other in ((a + 1) * across + b if a + 1 < len(MAP_PLATE) else None,
                              a * across + b + 1 if b + 1 < across else None):
                    if other is not None:
                        tie = np.zeros(n)
                        tie[a * across + b], tie[other] = 1.0, -1.0
                        ties.append(tie)
        ties = np.array(ties) * math.sqrt(self.TIE)
        self.points = np.linalg.lstsq(np.vstack([A, ties]), np.concatenate([np.log(y[:, 0]), np.zeros(len(ties))]),
                                      rcond=None)[0]
        self.slope = float(self.points[-1])
        self.numbers = int((A[:, :-1].sum(0) > 0).sum()) + 1

    def predict(self, X):
        return np.exp(self._basis(np.atleast_2d(X)) @ self.points).reshape(-1, 1)


class Air:
    """The network, asked in g/s: the inputs held to what it was shown."""
    name = "the network"

    def __init__(self, net, low, high):
        self.net, self.low, self.high = net, np.asarray(low, float), np.asarray(high, float)
        self.numbers = net.weights()

    @classmethod
    def learnt(cls, X, y, seed=0, passes=PASSES, sizes=SIZES):
        net = netlib.Net(sizes, seed=seed)
        net.fit_scales(X, np.log(y))
        netlib.train(net, X, np.log(y), passes=passes, batch=BATCH, rate=RATE, seed=seed)
        return cls(net, X.min(0), X.max(0))

    def inside(self, X):
        """Which rows stand inside what the network was shown, input by input."""
        X = np.atleast_2d(X)
        return np.all((X >= self.low) & (X <= self.high), axis=1)

    def predict(self, X):
        return np.exp(self.net.predict(np.clip(np.atleast_2d(X), self.low, self.high)))

    @classmethod
    def kept(cls, path=KEPT):
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        return cls(netlib.Net.from_json(d["net"]), d["seen"]["low"], d["seen"]["high"])


# --- the score ---------------------------------------------------------------

def score(model, X, y):
    """{region: (rows, the miss in g/s rms, the median miss in per cent)}."""
    out = {}
    for name, low, high in REGIONS:
        m = (X[:, 0] >= low) & (X[:, 0] < high)
        if not m.any():
            continue
        miss = model.predict(X[m]) - y[m]
        out[name] = (int(m.sum()), round(float(np.sqrt(np.mean(miss ** 2))), 3),
                     round(float(np.median(np.abs(miss) / y[m]) * 100), 2))
    return out


def floor(X, y):
    """What no model of these inputs can go under at the idle: the spread of
    the air among rows that are the same to all three -- one count of the
    plate, 20 rpm and 3 degC -- in per cent, the median of the cells with
    thirty rows and more."""
    idle = X[:, 0] < REGIONS[0][2]
    cells = {}
    for x, air in zip(X[idle], y[idle][:, 0]):
        cells.setdefault((round(x[0], 2), int(x[1] // 20), int(x[2] // 3)), []).append(air)
    spread = [np.std(v) / np.mean(v) for v in cells.values() if len(v) >= 30]
    return round(100 * float(np.median(spread)), 2) if spread else None


def learn(where=None, starts=1, out=sys.stdout):
    train = candidates()
    by = counts(train, where)
    gave = [n for n in train if by[n]["balanced"]]
    Xa, ya, _ = rows_of(train, where)
    Xt, yt, _ = rows_of(TEST, where)
    Xb, yb = balanced(Xa, ya)
    print(f"learnt from {len(Xb):,} rows of {len(gave)} captures ({len(Xa):,} steady ones, balanced; "
          f"{', '.join(str(n) for n in train if n not in gave) or 'none'} of the {len(train)} gave no row), "
          f"held to {len(Xt):,} of {', '.join(map(str, TEST))}\n", file=out)
    counted(by, out)
    models = [Line(Xb, yb), Quadratic(Xb, yb), Map(Xb, yb), MapIntake(Xb, yb)]
    began = time.time()
    air = Air.learnt(Xb, yb)
    took = time.time() - began
    models.append(air)
    scores = {m.name: score(m, Xt, yt) for m in models}
    print(f"\n{'':26s}{'numbers':>8s}" + "".join(f"{name:>22s}" for name, _, _ in REGIONS), file=out)
    print(f"{'':34s}" + "".join(f"{'g/s rms   median %':>22s}" for _ in REGIONS), file=out)
    for m in models:
        cells = "".join(f"{s[1]:>12.2f}{s[2]:>9.1f} " for s in scores[m.name].values())
        print(f"{m.name:26s}{m.numbers:>8d}{cells}", file=out)
    print("rows".ljust(34) + "".join(f"{s[0]:>21,d} " for s in scores[air.name].values()), file=out)
    outside = ~air.inside(Xt)
    low, high = air.low, air.high
    print(f"\nthe network: {took:.1f} s to learn. It was shown the plate {low[0]:.1f} to {high[0]:.1f} deg, "
          f"{low[1]:.0f} to {high[1]:.0f} rpm, the intake air {low[2]:.1f} to {high[2]:.1f} degC; "
          f"{outside.sum():,} of the test's rows stand outside that and were asked at its edge", file=out)
    under = floor(Xt, yt)
    print(f"at the idle rows alike to all three inputs differ by {under} % among themselves: "
          f"no model of these inputs goes under that", file=out)
    spread = []
    for seed in range(1, starts):
        spread.append(score(Air.learnt(Xb, yb, seed=seed), Xt, yt)["all"][2])
    if spread:
        every = [scores[air.name]["all"][2]] + spread
        print(f"{starts} starts from other random weights, the median miss over all: "
              f"{min(every):.1f} to {max(every):.1f} %", file=out)
    facts = {"learnt_from": gave, "no_rows": [n for n in train if n not in gave], "tested_on": list(TEST),
             "rows": {"learnt": len(Xb), "steady": len(Xa), "tested": len(Xt), "by_capture": by,
                      "tested_by_capture": counts(TEST, where, learnt=False)},
             "idle_floor_pct": under,
             "starts_pct": [scores[air.name]["all"][2]] + spread,
             "score": {name: {region: {"rows": s[0], "rms_gs": s[1], "median_pct": s[2]}
                              for region, s in by_region.items()} for name, by_region in scores.items()}}
    return air, facts


# --- capture by capture (the audit's A019.1) --------------------------------------

def missed(model, X, y):
    """Each row's miss in per cent of the air."""
    return np.abs(model.predict(X) - y)[:, 0] / y[:, 0] * 100.0


def cell(miss):
    """(rows, the median miss in per cent, its 90th percentile)."""
    if not len(miss):
        return [0, None, None]
    return [int(len(miss)), round(float(np.median(miss)), 2), round(float(np.percentile(miss, 90)), 2)]


def rivals(where=None):
    """The rivals fitted to the rows learnt from, the kept network last; and
    those rows."""
    Xa, ya, _ = rows_of(candidates(), where)
    Xb, yb = balanced(Xa, ya)
    return [Quadratic(Xb, yb), Map(Xb, yb), MapIntake(Xb, yb), Air.kept()], (Xb, yb)


def later_rivals(where=None):
    """A rival named after `held.py`'s score was read -- the map read between
    its points -- fitted to the rows learnt from, the kept network last; and
    those rows. No part of rule A1."""
    Xa, ya, _ = rows_of(candidates(), where)
    Xb, yb = balanced(Xa, ya)
    return [MapLines(Xb, yb), Air.kept()], (Xb, yb)


def held(captures, where=None, starts=0, out=sys.stdout, models=None, rows=None):
    """The kept network and its rivals on each of `captures` by itself.

    {"by_capture": {capture: {region: {"inside" | "outside" | "both": {model: `cell()`}}}},
     "equal": {region: {model: the mean of the captures' medians, each capture one voice}},
     "lower_on": {region: {rival: [captures on which the network's median is the lower, captures counted]}},
     "pooled": {region: {model: `cell()` of every capture's rows together}},
     "starts": {"small": [...], "larger": [...]}}    # with `starts`: the equal-voiced miss over all, start by start

    *inside* and *outside* are by what the rows learnt from span, input by
    input (`Air.inside()`): outside, the network is asked at its edge and a
    map at its nearest cell. A cell of a capture under `SPARSE` rows is
    shown and has no voice in "equal" and "lower_on"."""
    if models is None:
        models, rows = rivals(where)
    air = models[-1]
    by, pool = {}, {name: {m.name: [] for m in models} for name, _, _ in REGIONS}
    got = {}
    for n in captures:
        X, y, _ = rows_of([n], where)
        got[n] = (X, y)
        inside = air.inside(X) if len(X) else np.zeros(0, dtype=bool)
        miss = {m.name: missed(m, X, y) if len(X) else np.zeros(0) for m in models}
        by[int(n)] = {}
        for name, low, high in REGIONS:
            m = (X[:, 0] >= low) & (X[:, 0] < high)
            by[int(n)][name] = {support: {k: cell(v[m & which]) for k, v in miss.items()}
                                for support, which in (("inside", inside), ("outside", ~inside), ("both", m))}
            for k, v in miss.items():
                pool[name][k].append(v[m])
    equal, lower = {}, {}
    for name, _, _ in REGIONS:
        counted_in = [n for n in by if by[n][name]["both"][air.name][0] >= SPARSE]
        equal[name] = {m.name: (round(float(np.mean([by[n][name]["both"][m.name][1] for n in counted_in])), 2)
                                if counted_in else None) for m in models}
        lower[name] = {m.name: [int(sum(by[n][name]["both"][air.name][1] < by[n][name]["both"][m.name][1]
                                        for n in counted_in)), len(counted_in)] for m in models[:-1]}
    pooled = {name: {k: cell(np.concatenate(v) if v else np.zeros(0)) for k, v in each.items()} for name, each in pool.items()}
    found = {"captures": [int(n) for n in captures], "by_capture": by, "equal": equal, "lower_on": lower, "pooled": pooled}
    show = lambda c: "        -      " if c[1] is None else f"{c[1]:6.1f} {c[2]:6.1f}  "                   # noqa: E731
    print("the median miss and its 90th percentile, % of the air; inside and outside what the rows learnt from span "
          f"(the plate {air.low[0]:.1f} to {air.high[0]:.1f} deg, {air.low[1]:.0f} to {air.high[1]:.0f} rpm, the intake air "
          f"{air.low[2]:.0f} to {air.high[2]:.0f} degC)", file=out)
    head = f"{'':34s}{'rows':>8s}  " + "".join(f"{m.name:>27s}" for m in models)
    for n in by:
        print(f"\n{n}: {len(got[n][0]):,} rows\n{head}", file=out)
        for name, _, _ in REGIONS[:-1]:
            for support in ("inside", "outside"):
                c = by[n][name][support]
                if not c[air.name][0]:
                    continue
                print(f"  {name + ', ' + support:32s}{c[air.name][0]:>8,d}  " + "".join(f"{show(c[m.name]):>27s}" for m in models)
                      + ("   sparse" if c[air.name][0] < SPARSE else ""), file=out)
        c = by[n]["all"]["both"]
        print(f"  {'all':32s}{c[air.name][0]:>8,d}  " + "".join(f"{show(c[m.name]):>27s}" for m in models), file=out)
    print(f"\nevery capture one voice (the mean of the captures' medians; a capture with under {SPARSE} rows of a "
          f"region has none there), and the captures on which the network's median is the lower\n"
          f"{'':34s}{'captures':>8s}  " + "".join(f"{m.name:>27s}" for m in models), file=out)
    for name, _, _ in REGIONS:
        n_in = lower[name][models[0].name][1]
        cells = "".join(f"{(f'{equal[name][m.name]:6.1f}' if equal[name][m.name] is not None else '     -') + (f' ({lower[name][m.name][0]} of {n_in})' if m is not air else ''):>27s}"
                        for m in models)
        print(f"  {name:32s}{n_in:>8d}  {cells}", file=out)
    print(f"\nall the captures' rows together\n{'':34s}{'rows':>8s}  " + "".join(f"{m.name:>27s}" for m in models), file=out)
    for name, _, _ in REGIONS:
        c = pooled[name]
        print(f"  {name:32s}{c[air.name][0]:>8,d}  " + "".join(f"{show(c[m.name]):>27s}" for m in models), file=out)
    if starts:
        Xb, yb = rows

        def voice(model):
            meds = [float(np.median(missed(model, *got[n]))) for n in by if len(got[n][0]) >= SPARSE]
            return round(float(np.mean(meds)), 2)

        found["starts"] = {"kept": voice(air),
                           "small": [voice(Air.learnt(Xb, yb, seed=k)) for k in range(starts)],
                           "larger": [voice(Air.learnt(Xb, yb, seed=k, sizes=LARGER)) for k in range(starts)]}
        st = found["starts"]
        weights = lambda sizes: sum(a * b + b for a, b in zip(sizes[:-1], sizes[1:]))            # noqa: E731
        print(f"\n{starts} starts from other random weights, every capture one voice over all its rows, %:\n"
              f"  {'-'.join(map(str, SIZES))} ({weights(SIZES)} weights)   {min(st['small']):.2f} to {max(st['small']):.2f}, "
              f"the mean {np.mean(st['small']):.2f} (the kept one {st['kept']:.2f})\n"
              f"  {'-'.join(map(str, LARGER))} ({weights(LARGER)} weights)   {min(st['larger']):.2f} to {max(st['larger']):.2f}, "
              f"the mean {np.mean(st['larger']):.2f}", file=out)
    return found


def write(air, facts, path=KEPT):
    seen = {"low": [round(float(v), 3) for v in air.low], "high": [round(float(v), 3) for v in air.high]}
    air.net.save(path, what="the air in g/s by the plate (deg), the engine speed (rpm) and the intake "
                 "air (degC): exp of the network's answer; lab/airnet.py",
                 inputs=list(INPUTS), seen=seen, **facts)


def curve(air, rpm, intake, model=None, out=sys.stdout):
    print(f"the air at {rpm:.0f} rpm, intake air {intake:.0f} degC, g/s", file=out)
    for plate in (1.5, 2, 3, 4, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 65, 80, 90):
        x = np.array([[plate, rpm, intake]])
        line = f"  plate {plate:5.1f}   the network {air.predict(x)[0, 0]:6.2f}"
        if model is not None:
            line += f"   the map {model.predict(x)[0, 0]:6.2f}"
        print(line + ("" if air.inside(x)[0] else "   outside what it was shown"), file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fit", help="learn from the captures and score every model on the test's")
    f.add_argument("--starts", type=int, default=1, help="how many random starts of the network to score")
    f.add_argument("--write", action="store_true", help="keep the network and its score in lab/air-net.json")
    f.add_argument("--tables", help="where the tables are kept (tables.py)")
    s = sub.add_parser("score", help="the kept network on the test's captures")
    s.add_argument("--tables")
    s = sub.add_parser("rows", help="every capture's rows through each filter")
    s.add_argument("--tables")
    s = sub.add_parser("held", help="the kept network and its rivals, capture by capture")
    s.add_argument("captures", nargs="*", type=int, default=list(TEST))
    s.add_argument("--starts", type=int, default=0, help="starts of the network and of a larger one, to set against each other")
    s.add_argument("--lines", action="store_true", help="beside the map read between its points alone (named after held.py's score)")
    s.add_argument("--tables")
    for name in ("ask", "curve"):
        a = sub.add_parser(name)
        if name == "ask":
            a.add_argument("--plate", type=float, required=True, help="degrees")
        a.add_argument("--rpm", type=float, required=True)
        a.add_argument("--intake", type=float, default=20.0, help="degC")
    args = ap.parse_args(argv)
    if args.cmd == "fit":
        air, facts = learn(args.tables, args.starts)
        if args.write:
            write(air, facts)
            print(f"kept in {os.path.relpath(KEPT)}")
        return 0
    if args.cmd == "rows":
        print("the captures learnt from")
        counted(counts(candidates(), args.tables))
        print("\nthe captures held to")
        counted(counts(TEST, args.tables, learnt=False), learnt=False)
        return 0
    if args.cmd == "held":
        if args.lines:
            models, rows = later_rivals(args.tables)
            print(f"{models[0].name}: {models[0].numbers} numbers, {100 * models[0].slope:+.2f} % of the air a degC of intake air\n")
            held(args.captures, args.tables, 0, models=models, rows=rows)
        else:
            held(args.captures, args.tables, args.starts)
        return 0
    air = Air.kept()
    if args.cmd == "score":
        Xt, yt, _ = rows_of(TEST, args.tables)
        for region, s in score(air, Xt, yt).items():
            print(f"{region:14s} {s[0]:>7,d} rows   {s[1]:5.2f} g/s rms   {s[2]:4.1f} % median")
    elif args.cmd == "ask":
        x = np.array([[args.plate, args.rpm, args.intake]])
        print(f"{air.predict(x)[0, 0]:.2f} g/s" + ("" if air.inside(x)[0] else "   (outside what it was shown)"))
    else:
        curve(air, args.rpm, args.intake)
    return 0


if __name__ == "__main__":
    sys.exit(main())
