#!/usr/bin/env python3
"""The engine's air against the air learnt from it, ten captures at a time.

*The owner*, 30/12/2026: the learnt engine's second standing use, **run
with every tenth capture as a part of the reading after a drive**
(`tools/aftercapture.py`'s step `air`). `airnet.py`'s network says how much
air this engine drew in December 2026 at a plate, an engine speed and an
intake air; a car that ages, a meter that drifts, a filter that fills or a
throttle body that dirties draws another.

    python lab/health.py due 170 [--write]       # the tens to 170 not read yet, read and judged; nothing to do: says so
    python lab/health.py read 151 152 ... [--write]
    python lab/health.py table                   # what is kept, ten by ten
    python lab/health.py base                    # the yardstick made (once, for one network): lab/health-base.json

**Like with like.** The network misses by its own shape, a per cent here and
ten where it was shown little (20 to 40 degrees over 3,800 rpm), so its miss
is never read as it is: the plate and the engine speed are cut into cells
(`PLATES`, 400 rpm), and a capture's median miss in a cell is read against
the median of the base's captures' in the same cell. The base is `119` to
`150`; a cell wants `CAPTURES` of them. Warm rows alone, the air settled
(`airnet.steady()`), the intake air inside what the network was shown.

**Three figures a capture**, per cent of air more or less than then: at the
**idle** (the plate under 4 degrees), at a **light** plate (4 to 20) and
**open** (from 20). A capture has a voice in one with 100 rows there.

**The rule** (written 30/12/2026; every capture to `166` had been looked at
by another cut, none by this one):

    H1  a ten's figure is the median of its captures' with a voice, three at least; else it says nothing
    H2  it HOLDS within `MOVED` per cent of the base, else it has MOVED: told the owner with the drive's reading
    H3  the three moved one way by about as much: the meter, the pipe between it and the throttle, or the
        day's pressure, which no frame carries (3 % is a change of weather); the idle alone: the throttle
        body's dirt or its adaptation; open alone, less: the filter, the exhaust, the meter's upper end

**What it does not see**: air let in behind the throttle. The plate passes at a
light load what it always does, so the meter reads the same; that shows in
the fuel the engine needs (`enginemap.py`, `changecheck.py`'s
`map_need_idle` and `map_need_part`). And it opens no symptom: a MOVED ten is
set beside those and `wot_b7`, and is his to decide.

Kept: `docs/engine-health/air-trend.csv`, a row a capture. `numpy` alone;
half a minute a capture not read before."""
import argparse
import csv
import datetime
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import airnet  # noqa: E402
import tables  # noqa: E402

BASE = os.path.join(HERE, "health-base.json")
KEPT = os.path.join(tables.ROOT, "docs", "engine-health", "air-trend.csv")
BASE_OF = range(119, 151)
FIRST_TEN = 160                 # the first ten behind the base, by its last capture
PLATES, RPM_CELL = (0.0, 4.0, 7.0, 10.0, 15.0, 20.0, 30.0, 40.0, 70.0, 95.0), 400
REGIONS = {"idle": (0.0, 4.0), "light": (4.0, 20.0), "open": (20.0, 95.0)}
WARM_C, IDLE_RPM = 80.0, 1000.0
ROWS, CAPTURES, VOICE = 20, 4, 100
MOVED, VOICES = 2.0, 3
#: A cell's rows count up to this many: one long climb is one voice.
MOST = 300
FIELDS = ("cap", "read", *(f"{r}{x}" for r in REGIONS for x in ("", "_rows")))


def cells(capture, air, where=None):
    """{(the plate's cell, the speed's): (rows, the median miss, %)} of a capture."""
    t = tables.table_of(str(capture), where)
    if not len(t["t"]):
        return {}
    r = airnet.steady(t)[::airnet.EVERY]
    if not len(r):
        return {}
    X = np.column_stack([t[k][r] for k in airnet.INPUTS]).astype(np.float64)
    ok = (t["coolant"][r] > WARM_C) & (X[:, 2] >= air.low[2]) & (X[:, 2] <= air.high[2]) & (X[:, 1] <= air.high[1])
    ok &= (X[:, 0] >= PLATES[1]) | (X[:, 1] < IDLE_RPM)
    return cut(X[ok], 100 * np.log(t["air"][r][ok] / air.predict(X[ok])[:, 0])) if ok.any() else {}


def cut(X, miss):
    p, n = np.searchsorted(PLATES, X[:, 0], side="right") - 1, (X[:, 1] // RPM_CELL).astype(int)
    out = {}
    for k in sorted(set(zip(p.tolist(), n.tolist()))):
        m = (p == k[0]) & (n == k[1])
        if m.sum() >= ROWS:
            out[k] = (int(m.sum()), float(np.median(miss[m])))
    return out


def yardstick(by_capture):
    """{cell: the median of the captures' medians} where enough have one."""
    seen = {}
    for got in by_capture.values():
        for k, (_, x) in got.items():
            seen.setdefault(k, []).append(x)
    return {k: float(np.median(v)) for k, v in seen.items() if len(v) >= CAPTURES}


def figures(got, base):
    """{region: (rows, per cent off the base) or (rows, None)}."""
    out = {}
    for name, (low, high) in REGIONS.items():
        x = [(min(n, MOST), miss - base[k]) for k, (n, miss) in got.items() if k in base and low <= PLATES[k[0]] < high]
        rows = sum(n for n, _ in x)
        out[name] = (rows, sum(n * d for n, d in x) / rows if rows >= VOICE else None)
    return out


def net_digest(path=airnet.KEPT):
    with open(path, encoding="utf-8") as fh:
        return hashlib.sha256(json.dumps(json.load(fh)["net"], sort_keys=True).encode()).hexdigest()[:16]


def base_kept(path=BASE):
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    if d["net"] != net_digest():
        raise SystemExit("lab/health-base.json is another network's: `health.py base` for this one, and the trend begins anew")
    return {tuple(map(int, k.split(","))): x for k, x in d["cells"].items()}, d


def make_base(where=None, path=BASE, out=sys.stdout):
    air, by = airnet.Air.kept(), {}
    for n in BASE_OF:
        try:
            by[n] = cells(n, air, where)
        except SystemExit:
            continue
    base = yardstick(by)
    spread = {}
    for name in REGIONS:                     # each capture of the base against the rest: what one, and a ten, differs by
        v = []
        for n in by:
            f = figures(by[n], yardstick({k: x for k, x in by.items() if k != n}))[name][1]
            if f is not None:
                v.append(f)
        tens = [float(np.median(v[i:i + 10])) for i in range(0, len(v) - 9, 5)]
        spread[name] = {"captures": len(v), "sd": round(float(np.std(v)), 2), "largest": round(float(np.max(np.abs(v))), 2), "tens": [round(x, 2) for x in tens]}
        print(f"  {name:6s} {spread[name]}", file=out)
    d = {"what": "lab/health.py: the kept network's median miss, %, by plate cell and 400 rpm, over the captures named", "net": net_digest(),
         "captures": [n for n in by if by[n]], "spread": spread, "cells": {f"{a},{b}": round(x, 3) for (a, b), x in sorted(base.items())}}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1)
        fh.write("\n")
    return base


def kept(path=KEPT):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return {int(r["cap"]): r for r in csv.DictReader(fh)}
    except FileNotFoundError:
        return {}


def row_of(capture, f, read=None):
    r = {"cap": capture, "read": read or datetime.date.today().isoformat()}
    for name, (rows, x) in f.items():
        r[name], r[f"{name}_rows"] = "" if x is None else f"{x:.2f}", rows
    return r


def judge(rows):
    """{region: (its verdict, the ten's figure or None, the voices)} of the rows of a ten."""
    out = {}
    for name in REGIONS:
        v = [float(r[name]) for r in rows if r[name] != ""]
        x = float(np.median(v)) if len(v) >= VOICES else None
        out[name] = ("NOT ENOUGH" if x is None else "MOVED" if abs(x) > MOVED else "HOLDS", x, len(v))
    return out


def meaning(told):
    """What a ten that moved could be (H3), in words."""
    moved = {k: x for k, (v, x, _) in told.items() if v == "MOVED"}
    if not moved:
        return ""
    if len({x > 0 for x in moved.values()}) == 1 and len(moved) >= 2:
        return "the meter, the pipe between it and the throttle, or the days' pressure"
    if set(moved) == {"idle"}:
        return "the throttle body's dirt or its adaptation"
    if set(moved) == {"open"} and moved["open"] < 0:
        return "the filter, the exhaust, or the meter's upper end"
    return "no one cause named: set beside the fuel's need and wot_b7"


def told(end, rows, out=sys.stdout):
    got = judge(rows)
    print(f"{end - 9} to {end}: " + "; ".join(f"{k} " + (f"{x:+.1f} % {v}" if x is not None else v) + f" ({n})" for k, (v, x, n) in got.items()), file=out)
    if meaning(got):
        print(f"  could be {meaning(got)} -- told the owner, beside changecheck.py's map_need_idle, map_need_part and wot_b7", file=out)
    return got


def tens(last, have):
    """The ends of the whole tens to `last` with a capture on file and no row yet."""
    on_file = {int(p.split("_")[0]) for p in os.listdir(os.path.join(tables.ROOT, "test", "fixtures")) if p[:3].isdigit() and p.endswith("_z1.txt")}
    return [e for e in range(FIRST_TEN, last // 10 * 10 + 1, 10) if any(n in on_file and n not in have for n in range(e - 9, e + 1))]


def read(captures, where=None, out=sys.stdout):
    air, (base, _) = airnet.Air.kept(), base_kept()
    got = {}
    for n in captures:
        try:
            f = figures(cells(n, air, where), base)
        except SystemExit as no:
            print(f"  {n}: {no}", file=out)
            continue
        got[n] = row_of(n, f)
        print(f"  {n}: " + "; ".join(f"{k} " + ("-" if x is None else f"{x:+.1f} %") + f" ({rows} rows)" for k, (rows, x) in f.items()), file=out)
    return got


def write(rows, path=KEPT):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows[n] for n in sorted(rows))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("due", help="the whole tens to a capture not read yet")
    p.add_argument("capture", type=int)
    p.add_argument("--write", action="store_true")
    p = sub.add_parser("read", help="captures by number")
    p.add_argument("captures", type=int, nargs="+")
    p.add_argument("--write", action="store_true")
    sub.add_parser("base")
    sub.add_parser("table")
    for p in sub.choices.values():
        p.add_argument("--tables")
    a = ap.parse_args(argv)
    if a.cmd == "base":
        make_base(a.tables)
        return 0
    have = kept()
    if a.cmd == "table":
        for e in sorted({(n + 9) // 10 * 10 for n in have}):
            told(e, [have[n] for n in range(e - 9, e + 1) if n in have])
        return 0
    ends = tens(a.capture, have) if a.cmd == "due" else []
    if a.cmd == "due" and not ends:
        print(f"the air is read every tenth capture: the next with {max(a.capture // 10 * 10 + 10, FIRST_TEN)}")
        return 0
    new = read(a.captures if a.cmd == "read" else [n for e in ends for n in range(e - 9, e + 1) if n not in have], a.tables)
    have.update(new)
    for e in ends:
        told(e, [have[n] for n in range(e - 9, e + 1) if n in have])
    if a.write:
        write(have)
    return 0


if __name__ == "__main__":
    sys.exit(main())
