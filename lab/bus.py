#!/usr/bin/env python3
"""Every `_z1` capture from the car's own four frames alone -- the drive in
half seconds and how the engine was used.

The audit's A034 studies (`docs/audit/engine-health/A034-studies.md`; *the
owner*, 30/12/2026: the shift points, a slipping clutch, the releases beside
each other on the road, the recorded use). `pulls.py` begins at `90`, the
first capture with the ECU's own frame; the car's own frames -- 0x280 (the
engine speed, the throttle, the ECU's torque), 0x1A0 (the road speed, the
brake), 0x288 (the coolant) and 0x420 (the oil) -- are in every capture from
the first, on the original calibration and the 2018 remap as on release 18.
What needs nothing else is read here, the same way on all of them.

**A row** is `pulls.py`'s half second in one gear, the brake let go, made the
same way (`CLOSED`, `FLOOR`, the slopes over a second), with two columns of
its own:

    ratio     the engine speed a km/h over the row, as a share of the gear's own (0 = the gear's):
              what the clutch, the tyres and the road speed's lag leave between the two
    oil       degC (0x420; NaN where the engine's off or the byte is 0xFF)

**The use** (`use()`) is by the adapter's clock over the stretches in which
0x280 came without a gap: seconds by engine speed, road speed, the ECU's
torque, coolant and oil, and every start with what it began at and how long
the oil took.

    python lab/bus.py [CAPTURE...]      # each capture's rows and seconds; with none, every `_z1` fixture

A capture's table is kept in `tables.directory()`, never committed. `numpy`
alone; the frames through canfuel's `canlog.py`."""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import pulls  # noqa: E402
import road  # noqa: E402
import tables  # noqa: E402

LAYOUT = 4
LOOSE = 0.15                         # of a gear's ratio: to here over it a clutch slipping, past it another gear
COLUMNS = ("capture", "t", "gear", "v", "a", "ar", "rpm", "throttle", "wide", "cut", "said", "coolant", "oil", "ratio")
GAP_S = 0.5                      # 0x280 comes every 10 ms: a silence this long ends a stretch
RUNNING = 300.0                  # rpm over which the engine runs
#: The bins of the use: their lower edges.
BINS = {"rpm": (0, 300, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000, 5500, 6000),
        "kmh": (0, 1, 30, 50, 70, 90, 110, 130, 150),
        "said": (0, 20, 40, 60, 80, 100, 120, 140, 160),          # the ECU's torque byte: some 1.06 Nm a bit
        "coolant": (-20, 0, 20, 40, 60, 80, 90, 100, 110),
        "oil": (-20, 0, 20, 40, 60, 80, 90, 100, 110, 120)}


def fixtures():
    """{number: path} of every capture with the adapter's own time."""
    out = {}
    for p in sorted(glob.glob(os.path.join(tables.FIXTURES, "*_z1.txt"))):
        try:
            out[tables.number(p)] = p
        except Exception:                                 # a name without a number
            continue
    return out


def _held(times, values, at):
    i = np.clip(np.searchsorted(times, at, side="right") - 1, 0, len(times) - 1)
    return values[i]


def build(path):
    """({column: array}, the use) of one capture."""
    import canlog
    frames = canlog.parse_file(path)
    empty = {k: np.zeros(0, dtype=np.float32) for k in COLUMNS}
    if not frames or frames[0].ts_ms is None:
        return empty, None
    number, t0 = tables.number(path), frames[0].ts_ms
    burst, roadv, cool, oil = [], [], [], []
    for f in frames:
        d, t = f.data, (f.ts_ms - t0) / 1000.0
        if f.can_id == 0x280 and len(d) >= 8:
            burst.append((t, (d[2] | d[3] << 8) / 4.0, d[5], d[7], d[1] == 0))
        elif f.can_id == 0x1A0 and len(d) >= 4:
            roadv.append((t, (d[2] | d[3] << 8) * 0.005, bool(d[1] & 0x08)))
        elif f.can_id == 0x288 and len(d) >= 3 and d[1] != 0xFF:
            cool.append((t, d[1] * 0.75 - 48.0))
        elif f.can_id == 0x420 and len(d) >= 4 and canlog.oil_c(d[3]) is not None:
            oil.append((t, canlog.oil_c(d[3])))
    del frames
    if len(burst) < 100:
        return empty, None
    burst = np.array(burst)
    roadv = np.array(roadv) if len(roadv) >= 100 else np.zeros((0, 3))
    cool = np.array(cool) if cool else np.zeros((0, 2))
    oil = np.array(oil) if oil else np.zeros((0, 2))
    used = use(burst, roadv, cool, oil)
    if not len(roadv):
        return empty, used
    bt, vt = burst[:, 0], roadv[:, 0]
    kmh_at_burst = np.interp(bt, vt, roadv[:, 1])
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(kmh_at_burst > 1, burst[:, 1] / kmh_at_burst, 0.0)
    gear = np.zeros(len(bt), dtype=int)
    for k, r in road.RATIOS.items():
        gear[(ratio / r - 1 > pulls.CLOSED[0]) & (ratio / r - 1 < pulls.CLOSED[1])] = k
    wide, since = np.zeros(len(bt)), None
    for i in range(len(bt)):
        if burst[i, 2] >= pulls.FLOOR and (i == 0 or bt[i] - bt[i - 1] < GAP_S):
            since = bt[i] if since is None else since
            wide[i] = bt[i] - since
        else:
            since, wide[i] = None, -1.0
    # full throttle with the engine over a gear's speed by more than a locked gear reads and under `LOOSE`: what a
    # clutch that slips would look like, and what the rows below leave out (the audit's A035.9)
    dt = np.diff(bt, append=bt[-1])
    dt[(dt > GAP_S) | (dt < 0)] = 0.0
    over = np.zeros(len(bt), dtype=bool)
    for r in road.RATIOS.values():
        over |= (ratio / r - 1 >= pulls.CLOSED[1]) & (ratio / r - 1 < LOOSE)
    hard = (wide >= pulls.HOLD_S) & (kmh_at_burst >= road.SLOWEST)
    used["full"] = float(dt[hard].sum())
    used["loose"] = float(dt[hard & over & (gear == 0)].sum())
    brake_t = vt[roadv[:, 2] > 0]
    out = {k: [] for k in COLUMNS}
    lead = (pulls.SLOPE_S - pulls.ROW_S) / 2
    for e in np.arange(bt[0] + lead, bt[-1] - pulls.SLOPE_S, pulls.ROW_S):
        a, b = np.searchsorted(bt, e), np.searchsorted(bt, e + pulls.ROW_S)
        wa, wb = np.searchsorted(bt, e - lead), np.searchsorted(bt, e + pulls.ROW_S + lead)
        if b - a < 20 or wb - wa < 40:
            continue
        k = gear[a]
        if k == 0 or np.any(gear[wa:wb] != k):
            continue
        va, vb = np.searchsorted(vt, e - lead), np.searchsorted(vt, e + pulls.ROW_S + lead)
        if vb - va < 10 or roadv[va:vb, 1].min() < road.SLOWEST:
            continue
        i = np.searchsorted(brake_t, e - lead)
        if i < len(brake_t) and brake_t[i] < e + pulls.ROW_S + lead:
            continue
        x = vt[va:vb] - vt[va:vb].mean()
        slope = float((x * roadv[va:vb, 1]).sum() / (x * x).sum()) / 3.6
        x = bt[wa:wb] - bt[wa:wb].mean()
        turning = float((x * burst[wa:wb, 1]).sum() / (x * x).sum()) / road.RATIOS[k] / 3.6
        out["capture"].append(number)
        out["t"].append(e)
        out["gear"].append(k)
        out["v"].append(float(kmh_at_burst[a:b].mean()) / 3.6)
        out["a"].append(slope)
        out["ar"].append(turning)
        out["rpm"].append(float(burst[a:b, 1].mean()))
        out["throttle"].append(float(burst[a:b, 2].min()))
        out["wide"].append(max(float(wide[a]), 0.0) if wide[a:b].min() >= 0 else 0.0)
        out["cut"].append(float(burst[a:b, 4].mean()))
        out["said"].append(float(burst[a:b, 3].mean()))
        out["coolant"].append(float(_held(cool[:, 0], cool[:, 1], e)) if len(cool) and cool[0, 0] <= e else np.nan)
        out["oil"].append(float(_held(oil[:, 0], oil[:, 1], e)) if len(oil) and oil[0, 0] <= e else np.nan)
        out["ratio"].append(float(ratio[a:b].mean()) / road.RATIOS[k] - 1)
    return {k: np.array(v, dtype=np.float64 if k == "t" else np.float32) for k, v in out.items()}, used


def use(burst, roadv, cool, oil):
    """How the engine was used in one capture, by the adapter's clock: the seconds heard and running, the seconds in
    each bin, and every start. A second counts only inside a stretch of 0x280 without a gap."""
    bt, rpm, said = burst[:, 0], burst[:, 1], burst[:, 3]
    dt = np.diff(bt, append=bt[-1])
    dt[dt > GAP_S] = 0.0
    dt[dt < 0] = 0.0
    run = rpm > RUNNING
    out = {"heard": float(dt.sum()), "running": float(dt[run].sum()), "bins": {}, "starts": []}
    kmh = np.interp(bt, roadv[:, 0], roadv[:, 1]) if len(roadv) else np.full(len(bt), np.nan)
    c = _held(cool[:, 0], cool[:, 1], bt) if len(cool) else np.full(len(bt), np.nan)
    o = _held(oil[:, 0], oil[:, 1], bt) if len(oil) else np.full(len(bt), np.nan)
    if len(cool):
        c = np.where(bt < cool[0, 0], np.nan, c)
    if len(oil):
        o = np.where(bt < oil[0, 0], np.nan, o)
    for name, v in (("rpm", rpm), ("kmh", kmh), ("said", said), ("coolant", c), ("oil", o)):
        edges = np.array(BINS[name], dtype=float)
        ok = run & ~np.isnan(v)
        idx = np.clip(np.searchsorted(edges, v[ok], side="right") - 1, 0, len(edges) - 1)
        out["bins"][name] = [float(x) for x in np.bincount(idx, weights=dt[ok], minlength=len(edges))]
        out["bins"][name + "_unknown"] = float(dt[run & np.isnan(v)].sum())
    # the oil cold, over every second the engine ran with the oil heard -- begun in the capture or before it (the
    # audit's A035.10: summed over the starts heard, a capture begun on a running engine gave nothing)
    cold = run & (o < 60.0)
    out["cold"] = float(dt[cold].sum())
    out["loaded_cold"] = float(dt[cold & ((rpm > 3000) | (said > 110))].sum())
    # the starts: the engine found running after it stood, or after a silence
    starts = np.flatnonzero(run & ~np.roll(run, 1))
    if run[0]:
        starts = starts[starts != 0]                      # a capture begun on a running engine saw no start
    for i in starts:
        j = i + int(np.argmax(~run[i:])) if (~run[i:]).any() else len(bt)
        seg = slice(i, j)
        t = np.cumsum(dt[seg])
        row = {"at": float(bt[i]), "ran": float(dt[seg].sum()),
               "coolant": None if np.isnan(c[i]) else float(c[i]), "oil": None if np.isnan(o[i]) else float(o[i])}
        for name, v, goal in (("coolant_80", c[seg], 80.0), ("oil_80", o[seg], 80.0)):
            hit = np.flatnonzero(v >= goal)
            row[name] = float(t[hit[0]]) if len(hit) and not np.isnan(v[0]) and v[0] < goal else None
        cold = o[seg] < 60.0
        row["loaded_cold"] = float(dt[seg][cold & ((rpm[seg] > 3000) | (said[seg] > 110))].sum())
        row["cold"] = float(dt[seg][cold].sum())
        out["starts"].append(row)
    return out


def table_of(number, kept=None):
    """A capture's rows and its use, made once and kept in `tables.directory()`."""
    path = fixtures()[number]
    kept = tables.directory(kept)
    os.makedirs(kept, exist_ok=True)
    npz, js = os.path.join(kept, f"bus-{number}-{LAYOUT}.npz"), os.path.join(kept, f"bus-{number}-{LAYOUT}.json")
    if os.path.exists(npz) and os.path.exists(js) and os.path.getmtime(npz) >= os.path.getmtime(path):
        with np.load(npz) as z:
            return {k: z[k] for k in COLUMNS}, json.load(open(js))
    t, used = build(path)
    np.savez_compressed(npz, **t)
    with open(js, "w") as f:
        json.dump(used, f)
    return t, used


def gather(numbers=None, kept=None):
    """The rows of `numbers` (every `_z1` fixture) as one table, and {number: use}."""
    numbers = sorted(fixtures()) if numbers is None else numbers
    parts, used = [], {}
    for n in numbers:
        t, u = table_of(n, kept)
        parts.append(t)
        used[n] = u
    return {k: np.concatenate([p[k] for p in parts]) if parts else np.zeros(0) for k in COLUMNS}, used


def full(t, hold=pulls.HOLD_S):
    return (t["throttle"] >= pulls.FLOOR) & (t["wide"] >= hold) & (t["cut"] == 0)


def main(argv=None):
    numbers = [int(a) for a in (sys.argv[1:] if argv is None else argv)] or sorted(fixtures())
    for n in numbers:
        t, u = table_of(n)
        m = full(t) if len(t["t"]) else np.zeros(0, dtype=bool)
        print("%d: %s s heard, %s running; %d s in gear, %d s of them a pull at full throttle; %d starts"
              % (n, "-" if not u else "%.0f" % u["heard"], "-" if not u else "%.0f" % u["running"],
                 len(t["t"]) * pulls.ROW_S, m.sum() * pulls.ROW_S, len(u["starts"]) if u else 0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
