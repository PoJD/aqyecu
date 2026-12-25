#!/usr/bin/env python3
"""The tables as series: a row for every pass, none missing.

Step 3 of docs/proposals.md's F15. A network with a memory is called pass
after pass and carries what it remembers from one call to the next; it
cannot be called over a hole. The adapter loses a pass in five on a drive
(`tables.py`), nearly always one or two at a time. So a table is cut into
**series**: stretches with the engine running and no more than `MOST`
passes lost in a row, and in each **every pass has its row** --

* a row that was heard is the table's;
* a row that was lost is filled: what moves smoothly (`FILLED`) on the line
  between its heard neighbours, a state (`STEPPED`) as last heard;
* `heard` says which is which, `rpm_heard` and `air_heard` the same for the
  two a model is asked for: **a filled row is fed, never scored.**

A series adds what the model of an engine needs to know of the driveline:

    closed    1 while the engine speed is the road's: the road speed over
              the engine speed within `BAND` of a gear's own (`GEARS`) for
              `HELD` passes and more. Else 0 -- standing, the clutch down,
              out of gear, the clutch slipping: the speed is the engine's own
    gear      1 to 5 while closed, else 0

    python lab/series.py CAPTURE...     # each capture's series: how many, how long, how much filled"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tables  # noqa: E402

PASS_S = tables.PASS_S
#: Passes lost in a row a series still bridges: 90 ms. On the drives 93 %
#: and more of the rows stand in series of six seconds and longer with it
#: (*measured* 25/12, `117`-`135`); with 3 it is 65 to 86 %.
MOST = 8
#: A series shorter than this many passes is left out.
SHORTEST = 600
#: Under this the engine is not running (stopped, or on the starter).
RUNNING = 500.0
#: km/h at 1,000 rpm in each gear, 1st to 5th (*measured* on `117`-`135`:
#: the middle of each cluster of the road speed over the engine speed).
GEARS = (7.42, 13.03, 20.15, 26.56, 32.61)
#: How far from a gear's own the ratio may stand and the driveline still be
#: closed (92 % of the moving rows are inside it), under what road speed
#: nothing is said, and for how many passes it has to hold.
BAND, SLOWEST, HELD = 0.04, 5.0, 30
FILLED = ("rpm", "air", "plate", "spark", "front", "lam", "rear", "load", "cap", "intake", "supply",
          "altitude", "coolant", "kmh")
STEPPED = ("loop", "ac", "cut", "cyl", "throttle", "torque")


def _whole(table, a, b):
    """Rows `a` to `b` of a table on every pass between them."""
    lost = table["lost"][a:b].astype(np.int64)
    lost[0] = 0
    at = np.cumsum(lost + 1) - 1                # the pass of each heard row
    grid = np.arange(int(at[-1]) + 1)
    s = {"t": np.interp(grid, at, table["t"][a:b]), "heard": np.zeros(len(grid), dtype=bool)}
    s["heard"][at] = True
    for name in FILLED + STEPPED:
        v = table[name][a:b].astype(np.float64)
        known = ~np.isnan(v)
        if name in ("rpm", "air"):
            s[name + "_heard"] = np.zeros(len(grid), dtype=bool)
            s[name + "_heard"][at[known]] = True
        if not known.any():
            s[name] = np.full(len(grid), np.nan)
        elif name in FILLED:
            s[name] = np.interp(grid, at[known], v[known])
        else:
            last = np.maximum(np.searchsorted(at[known], grid, side="right") - 1, 0)
            s[name] = v[known][last]
    return s


def _stretches(flag, least):
    """[(first, one past the last)] of each stretch of `flag` at least
    `least` long."""
    edges = np.flatnonzero(np.diff(np.concatenate(([0], flag.astype(np.int8), [0]))))
    return [(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2]) if b - a >= least]


def driveline(rpm, kmh):
    """(closed, gear) for each pass, by the road speed over the engine
    speed."""
    ratio = kmh / np.maximum(rpm, 1.0) * 1000.0
    gears = np.array(GEARS)
    nearest = np.argmin(np.abs(ratio[:, None] - gears[None, :]), axis=1)
    inside = (kmh >= SLOWEST) & (np.abs(ratio / gears[nearest] - 1.0) < BAND)
    closed, gear = np.zeros(len(rpm), dtype=bool), np.zeros(len(rpm))
    for g in range(len(gears)):
        for a, b in _stretches(inside & (nearest == g), HELD):
            closed[a:b], gear[a:b] = True, g + 1
    return closed, gear


def series(table, most=MOST, shortest=SHORTEST):
    """A table's series, each {column: array} with a row a pass."""
    out = []
    if not len(table["t"]):
        return out
    for a, b in tables.runs(table, most):
        if b - a < 2:
            continue
        whole = _whole(table, a, b)
        if np.isnan(whole["rpm"]).all():
            continue
        for c, d in _stretches(whole["rpm"] >= RUNNING, shortest):
            s = {name: v[c:d] for name, v in whole.items()}
            s["closed"], s["gear"] = driveline(s["rpm"], np.nan_to_num(s["kmh"]))
            out.append(s)
    return out


def of(capture, tables_dir=None, **how):
    """A capture's series, from its kept table."""
    return series(tables.table_of(capture, tables_dir), **how)


def describe(name, table, out=sys.stdout):
    got = series(table)
    rows = sum(len(s["t"]) for s in got)
    print(f"{name}: {len(table['t']):,} rows heard", file=out, end="")
    if not rows:
        print(", no series", file=out)
        return
    heard = sum(int(s["heard"].sum()) for s in got)
    closed = sum(int(s["closed"].sum()) for s in got)
    moving = sum(int((np.nan_to_num(s["kmh"]) >= SLOWEST).sum()) for s in got)
    print(f"; {len(got)} series, {rows:,} passes ({rows * PASS_S / 60:.1f} min), the longest "
          f"{max(len(s['t']) for s in got) * PASS_S:.0f} s; {100 * (1 - heard / rows):.1f} % of the passes filled; "
          f"{100 * heard / max(len(table['t']), 1):.0f} % of the table's rows in them; "
          f"the driveline closed on {100 * closed / rows:.0f} % of the passes"
          + (f", {100 * closed / moving:.0f} % of the moving ones" if moving else ""), file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("captures", nargs="+", help="a capture's file, or its number in test/fixtures")
    ap.add_argument("--tables", help="where the tables are kept (LAB_TABLES, else a temporary directory)")
    args = ap.parse_args(argv)
    for capture in args.captures:
        path = capture if os.path.isfile(capture) else tables.find(capture)
        describe(os.path.basename(path), tables.table_of(path, args.tables))
    return 0


if __name__ == "__main__":
    sys.exit(main())
