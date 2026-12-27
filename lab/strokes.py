#!/usr/bin/env python3
"""Every warm standing half turn as a row, with what the ECU said round it.

Step 5 of docs/proposals.md's F15, its table. Steps 2 to 4 learnt the
engine's *mean*: the air, the speed, the work of a burn. The idle's grade is
not a mean: `IdleHealth`, the weak strokes, the falls and the ECU's own
roughness and misfires are **the scatter of one burn and the next**, and a
model of the mean idles smooth. What a network can learn of that scatter is
how it goes with a burn's conditions -- and for that every burn has to
stand in a row with its conditions beside it.

**A row is a half turn of the crank at a warm standing idle**, as the idle's
twin measures a capture (`tools/idletwin.py`'s `stretches()`: the oil at
90 degC and over, the A/C off, no injector cut, 700 to 900 rpm, a stretch of
a minute and more, its first three seconds left out), named by the
camshaft's mark (`cylscan.py`). Beside it, as the ECU's frames of a
`...-tel9` image last said at the half turn's end (ecu/frames.md):

    capture, stop   the capture's number; which of its stretches
    t               s from the capture's first frame
    since           s from the stretch's begin
    cyl             the cylinder whose half turn it is, 1 to 4
    rpm             the half turn's speed
    step            ... less the half turn's before, rpm
    off             ... less what the twelve before it foretell, the four
                    levelled: "what no forecast has" (`idletwin.foretold()`)
    air             g/s, the meter's mean over the half turn
    charge          mg a burn: that air over the half turn's time
    spark           deg before the dead centre, the last cylinder's
    lam             %, the front lambda controller
    front           V, the front probe
    plate           deg
    load            `A6`
    intake, coolant, oil    degC
    supply          V
    factor          the fuel factor this cylinder's injection took, 128 = 1.0
    factor1..4      ... each cylinder's
    rough1..4       the ECU's own roughness of each cylinder, in the units of
                    its misfire threshold, as last evaluated
    misf1..4        the ECU's misfires counted on each, the low byte
    idle_reg        g/s, the idle air regulator
    evap_duty       %, the tank's venting valve
    evap_flow       g/s, the venting's flow
    adapt_add, adapt_mul    the lambda adaptations, raw
    setting         the idle's setting in force (release 12: bits 1-0 the
                    last tooth's gain, 2 the curves halved, 5-3 the
                    injection's teeth; release 13: 6 the front probe's
                    threshold as a setting), 0 to release 11
    order           1 while an order of two settings runs

Nothing is smoothed and nothing filled in: what was not heard within its
own pace is NaN. A stretch's rows follow each other, so what a burn's
neighbours had is a shift along the stretch (`lagged()`).

    python lab/strokes.py CAPTURE...  [--tables DIR]     # what each holds
    python lab/strokes.py all                            # every capture of `tables.RELEASES`

A table is kept beside the passes' (`LAB_TABLES`) and never committed."""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tables  # noqa: E402

sys.path.insert(1, os.path.join(tables.ROOT, "tools"))
sys.path.insert(2, os.path.join(tables.ROOT, "ecu"))
import canlog  # noqa: E402
import idletwin  # noqa: E402
import m59bus  # noqa: E402
import weakcontext  # noqa: E402

#: The kept tables' layout: a table kept under another one is made again.
LAYOUT = 2
#: The idle's setting in 0x6B6's `trial_now`: seven bits (the seventh release
#: 13's, the front probe's threshold as a setting); the eighth says an order
#: of two settings runs. To layout 1 the mask had six, and `142`'s second
#: setting, 117 (`rich550`), read as 53 -- release 12's curves halved.
SETTING = 0x7F
#: 0x6B6's pages read, and how old a value of each may be, s.
PAGES = {0: (("load",), 0.1),
         1: (("intake", "supply", "adapt_add", "adapt_mul"), 1.0),
         2: (("idle_reg",), 1.0),
         4: (("evap_duty", "evap_flow"), 1.0),
         9: (("trial_now",), 1.0)}
#: How old 0x6B4's and a cylinder's 0x6B5 may be, s.
FAST_S, CYL_S = 0.03, 0.2
EACH = tuple(f"{name}{c}" for name in ("factor", "rough", "misf") for c in (1, 2, 3, 4))
COLUMNS = ("capture", "stop", "t", "since", "cyl", "rpm", "step", "off", "air", "charge", "spark", "lam", "front",
           "plate", "load", "intake", "coolant", "oil", "supply", "factor") + EACH + (
           "idle_reg", "evap_duty", "evap_flow", "adapt_add", "adapt_mul", "setting", "order")


def stops(capture):
    """`idletwin.stretches()` with each half turn's time: lists of (t, rpm,
    cylinder)."""
    out = []
    for r in capture.runs:
        part, t0, last = [], None, None
        for i in range(1, len(r) + 1):
            t = r.T[i] if i < len(r) else None
            if (t is not None and 700 < r.R[i] < 900 and not r.cut[i] and (capture.oil.at(t) or 0) >= idletwin.WARM
                    and not capture.ac_between(t - 1, t + 1) and (t0 is None or t - last < 0.12)):
                t0 = t if t0 is None else t0
                if t >= t0 + idletwin.SETTLED_S:
                    part.append((t, r.R[i], r.cyl(i)))
                last = t
            elif t0 is not None:
                if last - t0 - idletwin.SETTLED_S >= idletwin.STAND_S:
                    out.append(part)
                part, t0 = [], None
    return out


def _unit(name, raw):
    return tables._unit(name, raw)


def heard(frames):
    """What the ECU's frames carry, each kind on its own clock: {name:
    (times, values)}."""
    t0 = frames[0].ts_ms
    fast, body, pages, each = [], [], {p: [] for p in PAGES}, {c: [] for c in (1, 2, 3, 4)}
    for f in frames:
        d, t = f.data, (f.ts_ms - t0) / 1000.0
        if f.can_id == m59bus.FAST:
            c = m59bus.decode(f.can_id, d)
            if c is not None:
                fast.append((t, _unit("air", c["maf"]), _unit("plate", c["plate"]), _unit("spark", c["spark"]),
                             _unit("front", c["front"]), _unit("lambda", c["lambda"])))
        elif f.can_id == m59bus.CYL:
            c = m59bus.decode(f.can_id, d)
            if c is not None:
                each[c["cylinder"]].append((t, c["factor"], c["rough"] / 256.0, c["misf"]))
        elif f.can_id == m59bus.REST:
            c = m59bus.decode(f.can_id, d)
            if c is not None and c["page"] in PAGES:
                pages[c["page"]].append((t,) + tuple(c[name] for name in PAGES[c["page"]][0]))
        elif f.can_id == 0x288 and len(d) >= 3 and d[1] != 0xFF:
            body.append((t, d[1] * 0.75 - 48.0))
    as_array = lambda rows, width: np.array(rows, dtype=np.float64).reshape(len(rows), width)       # noqa: E731
    out = {"fast": as_array(fast, 6), "body": as_array(body, 2)}
    out.update({("page", p): as_array(rows, 1 + len(PAGES[p][0])) for p, rows in pages.items()})
    out.update({("cyl", c): as_array(rows, 4) for c, rows in each.items()})
    return out


def _mean(times, values, a, b):
    """The mean of `values` heard in (a, b], each pair; NaN where none was."""
    s = np.concatenate(([0.0], np.cumsum(values)))
    i, j = np.searchsorted(times, a, side="right"), np.searchsorted(times, b, side="right")
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(j > i, (s[j] - s[i]) / np.maximum(j - i, 1), np.nan)


def build(path, frames=None):
    """{column: array}, a row a warm standing half turn; empty for a capture
    with none, or without the frames."""
    if frames is None:
        frames = canlog.parse_file(path)
    capture = weakcontext.Capture(path, frames)
    found = stops(capture)
    h = heard(frames)
    if not found or not len(h["fast"]):
        return {name: np.zeros(0, dtype=np.float32) for name in COLUMNS}
    flat = [idletwin.levelled([v for _, v, _ in s], [c for _, _, c in s]) for s in found]
    weights = np.array(idletwin.foretold(flat)[0])         # weights[j]: of the half turn j + 1 before
    cols = {name: [] for name in COLUMNS}
    held = tables._held
    for k, (s, level) in enumerate(zip(found, flat)):
        t, rpm, cyl = (np.array(x, dtype=np.float64) for x in zip(*s))
        n, level = len(t), np.array(level)
        before = np.concatenate(([t[0] - 30.0 / rpm[0]], t[:-1]))
        off = np.full(n, np.nan)
        order = len(weights)
        if n > order:
            off[order:] = level[order:] - np.convolve(level, weights, "valid")[:-1]
        f = h["fast"]
        last = held(f[:, 0], f[:, 1:], t, FAST_S)
        air = _mean(f[:, 0], f[:, 1], before, t)
        out = dict(capture=np.full(n, tables.number(path)), stop=np.full(n, k), t=t, since=t - t[0], cyl=cyl, rpm=rpm,
                   step=np.concatenate(([np.nan], np.diff(rpm))), off=off, air=air, charge=air * 1e3 * (t - before),
                   plate=last[:, 1], spark=last[:, 2], front=last[:, 3], lam=last[:, 4],
                   oil=np.array([capture.oil.at(x) or np.nan for x in t]))
        out["coolant"] = held(h["body"][:, 0], h["body"][:, 1:], t, tables.OLD_S["0x288"])[:, 0]
        for p, (names, old) in PAGES.items():
            rows = h[("page", p)]
            got = held(rows[:, 0], rows[:, 1:], t, old)
            for j, name in enumerate(names):
                out[name] = got[:, j]
        out["load"] = out["load"] / 100.0
        for name in ("intake", "supply", "idle_reg", "evap_duty", "evap_flow"):
            known = ~np.isnan(out[name])
            out[name][known] = [_unit(name, int(v)) for v in out[name][known]]
        now = out.pop("trial_now")
        out["setting"] = np.where(np.isnan(now), np.nan, np.nan_to_num(now).astype(int) & SETTING)
        out["order"] = np.where(np.isnan(now), np.nan, np.nan_to_num(now).astype(int) >> 7)
        for c in (1, 2, 3, 4):
            rows = h[("cyl", c)]
            got = held(rows[:, 0], rows[:, 1:], t, CYL_S)
            out[f"factor{c}"], out[f"rough{c}"], out[f"misf{c}"] = got.T
        own = np.stack([out[f"factor{c}"] for c in (1, 2, 3, 4)], 1)
        out["factor"] = own[np.arange(n), cyl.astype(int) - 1]
        for name in COLUMNS:
            cols[name].append(out[name])
    return {name: np.concatenate(cols[name]).astype(np.float64 if name == "t" else np.float32) for name in COLUMNS}


def table_of(capture, tables_dir=None):
    """A capture's half turns, made once and kept under its name and size."""
    path = capture if os.path.isfile(str(capture)) else tables.find(capture)
    kept = os.path.join(tables.directory(tables_dir), f"{os.path.basename(path)[:-4]}-{os.path.getsize(path)}-strokes{LAYOUT}.npz")
    if not os.path.isfile(kept):
        np.savez_compressed(kept, **build(path))
    with np.load(kept) as z:
        return {k: z[k] for k in z.files}


def _one(job):
    return job[0], table_of(*job)


def of(captures, tables_dir=None, workers=3):
    """{capture: its table}, made side by side where they are not kept yet."""
    jobs = [(n, tables_dir) for n in captures]
    if workers > 1 and len(jobs) > 1:
        with ProcessPoolExecutor(workers) as pool:
            return dict(pool.map(_one, jobs))
    return dict(map(_one, jobs))


def joined(found):
    """The tables of several captures as one: {column: array}."""
    full = [t for t in found.values() if len(t["t"])]
    return {name: np.concatenate([t[name] for t in full]) for name in COLUMNS}


def lagged(table, name, by):
    """Column `name` as it stood `by` half turns before each row (after it,
    below nought), NaN across the ends of a stretch."""
    v = table[name].astype(np.float64)
    out = np.full(len(v), np.nan)
    key = table["capture"].astype(np.int64) * 1000 + table["stop"].astype(np.int64)
    if by > 0:
        out[by:] = np.where(key[by:] == key[:-by], v[:-by], np.nan)
    elif by < 0:
        out[:by] = np.where(key[:by] == key[-by:], v[-by:], np.nan)
    else:
        out = v
    return out


def describe(number, table, out=sys.stdout):
    n = len(table["t"])
    if not n:
        print(f"{number}: no warm standing half turn", file=out)
        return
    off = table["off"][~np.isnan(table["off"])]
    print(f"{number}: {n:,} half turns in {int(table['stop'].max()) + 1} stretches, {n * 30 / table['rpm'].mean() / 60:.1f} min; "
          f"what no forecast has {off.std():.2f} rpm, {1000 * np.mean(off < -idletwin.WEAK):.1f} a thousand 8 rpm under it, "
          f"{1000 * np.nanmean(table['step'] < -idletwin.FALL):.1f} falls over 10 rpm", file=out)
    for col in COLUMNS[8:]:
        v = table[col].astype(np.float64)
        known = v[~np.isnan(v)]
        if len(known):
            print(f"  {col:10s} {known.min():9.2f} .. {known.max():9.2f}   median {np.median(known):9.2f}"
                  f"   not known {100 * (1 - len(known) / n):5.1f} %", file=out)
        else:
            print(f"  {col:10s} never heard", file=out)


def captures():
    """Every capture of a release with the frames (`tables.RELEASES`, and
    those since)."""
    return [n for ns in list(tables.RELEASES.values()) + list(tables.SINCE.values()) for n in ns]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("captures", nargs="+", help="a capture's number in test/fixtures, or `all`")
    ap.add_argument("--tables", help="where the tables are kept (LAB_TABLES, else a temporary directory)")
    a = ap.parse_args(argv)
    numbers = captures() if a.captures == ["all"] else [int(x) for x in a.captures]
    for number, table in of(numbers, a.tables).items():
        describe(number, table)
    return 0


if __name__ == "__main__":
    sys.exit(main())
