#!/usr/bin/env python3
"""The drive in half seconds: every capture with the ECU's own frames as
rows in gear, with what the ECU said of each cylinder beside them.

Step 7 of docs/proposals.md's F15 (*the owner*, 28/12/2026: the network
taken off the idle, so that questions like C69's can be asked of it --
docs/engine-health/plan.md, *Release 16*, C72). Steps 1 to 6 read
the `...-tel9` captures alone (`tables.py`: a row a pass, `117` on). A pull
at full throttle is a few seconds, and what C69 asks of it is by cylinder:
so this table goes back to the first capture with the ECU's frame and the
engine running, `90`, and reads the older frames through `ecuframe.py` as
the tools do.

**A row is half a second in one gear**, the clutch closed and the brake
let go through the second round it (`road.py`'s rule), by the adapter's
clock:

    capture   its number
    t         s, the row's start
    gear      2 to 5, by the engine speed a km/h
    v, a      m/s and m/s2: the road speed and its slope over the second
    ar        m/s2 by the engine speed's slope over the same second, in that gear
    rpm       the engine speed, its mean
    throttle  0x280's throttle byte, the lowest in the row (217-218 on the floor)
    wide      s the pedal had been on the floor at the row's start; 0 where it was not through all of it
    cut       the share of the row on the overrun's fuel cut
    said      0x280's torque byte, its mean (the ECU's own torque)
    air       g/s (the meter's own from `117`; register 4E's before)
    load      `A6`, the load the maps read
    plate     degrees
    spark     degrees before the dead centre, the last cylinder's (003.4)
    spark_all the same before the cylinder's own knock retard
    tune      the tuning's step in it, degCA (`...-tel9`; 0 before)
    own1-4    each cylinder's own spark step acting at the row's middle, degCA, + earlier (release 16 on: the
              tuning's record and the ECU's own rule, `m59tune.cyl_step()`; 0 before) -- **`spark` carries the
              last cylinder's, `spark_all` none of it**: the two then part by that step as by a knock retard
    intake, coolant, oil   degC (the oil the cluster's, 0x420)
    lam, loop the front lambda controller, %, and the share of the row its loop was closed
    altitude  the altitude factor
    rough1-4  the ECU's roughness of each cylinder, the mean of the evaluations the row saw (NaN: none)
    seen1-4   how many it saw
    retard1-4 the knock control's retard, degCA, the mean
    knock1-4  the knocks counted in the row (`ecuframe.knocks()`: a stored retard put back is none)
    level1-4  the knock sensor's level on the cylinder's own burns (026; `CDB4`), the mean
    factor1-4 the fuel factor the injection took, 128 = 1.0 (`...-tel9`'s 0x6B5; NaN before)

**Nothing is smoothed and nothing filled in**; a column a capture's frames
do not carry is NaN (`90` and `91` send the first frame alone: no air, no
plate, no spark, no intake air).

**What each image fed each cylinder at full throttle** is `fuel()`: from
`117` the factor is on the bus; before, it is the image's maps, which the
recipes hold (`FED`).

    python lab/pulls.py [CAPTURE...]      # the rows of each, full throttle by engine speed
    python lab/pulls.py --fuel            # what each cylinder was fed at full throttle, capture by capture

Reads the fixtures through tools/ecuframe.py; `numpy` alone. A capture's
table is kept in `tables.directory()` and never committed."""
import argparse
import bisect
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(ROOT, "tools"))
sys.path.insert(2, os.path.join(ROOT, "ecu"))
import road  # noqa: E402
import tables  # noqa: E402

#: The first capture with the ECU's own frame and the engine running, and
#: the first of a `...-tel9` image.
FIRST, TEL9 = 90, 117
#: The pedal on the floor: 0x280's throttle byte, as `knockbus.PULL_THROTTLE`.
FLOOR = 205
#: A pull is read from this long after the pedal reached the floor: the
#: tip-in's own retard and the torque's build-up are over (`knockbus.HOLD_FRAMES`).
HOLD_S = 1.0
ROW_S, SLOPE_S = road.ROW_S, road.SLOPE_S
#: How far the engine speed a km/h may stand off its gear's for the clutch
#: to be taken as closed. `road.CLOSED`'s 1.5 % each way loses the pulls in
#: 2nd and 3rd: the road speed on the bus trails the car by some 0.2 s, and
#: at full throttle `144` reads 78.0 to 78.5 rpm a km/h in 2nd for 76.2 and
#: 50.0 to 50.5 in 3rd for 49.55. The gears are a quarter apart.
CLOSED = (-0.02, 0.045)
#: The kept tables' layout: a table kept under another one is made again.
LAYOUT = 6
CYLINDERS = (1, 2, 3, 4)
#: A cylinder's place in the firing order, 1-3-4-2: the knock sensor's level is sent by it.
PLACE = {1: 0, 3: 1, 4: 2, 2: 3}
COLUMNS = (("capture", "t", "gear", "v", "a", "ar", "rpm", "throttle", "wide", "cut", "said", "air", "load", "plate",
            "spark", "spark_all", "tune", "intake", "coolant", "oil", "lam", "loop", "altitude")
           + tuple(f"{k}{c}" for k in ("rough", "seen", "retard", "knock", "level", "factor", "own")
                   for c in CYLINDERS))
#: What an image's maps fed each cylinder from 4,000 rpm at a load of 110
#: and over, before the factor was on the bus (128 = 1.0; cylinders 1 / 2 /
#: 3 / 4): `90` to `115` ran fuel34b's rows there -- the factory's map on 3
#: and 4, 1.0 on 1 and 2 (ecu/cyl_recipes.json: every recipe to release 8
#: keeps them) --, release 9 (`116`) the same 132 on all four.
FED = {range(90, 116): (128, 128, 132, 132), range(116, 117): (132, 132, 132, 132)}
#: The engine speed the fuel maps' last row stands at: it holds for everything above.
TOP_ROW = 4000


def _series(rows, name, scale):
    return ([r.t for r in rows if name in r.fields],
            [scale(name, r.fields[name]) for r in rows if name in r.fields])


class _Held:
    """A cell's samples, [(t, value)]: its mean over a stretch, the last
    one heard where the stretch holds none and that is fresh enough."""

    def __init__(self, t, v, old=1.5):
        self.t, self.v, self.old = np.asarray(t, dtype=np.float64), np.asarray(v, dtype=np.float64), old

    def mean(self, t0, t1):
        a, b = np.searchsorted(self.t, t0), np.searchsorted(self.t, t1)
        if b > a:
            return float(self.v[a:b].mean())
        if a and t0 - self.t[a - 1] <= self.old:
            return float(self.v[a - 1])
        return float("nan")

    def low(self, t0, t1):
        a, b = np.searchsorted(self.t, t0), np.searchsorted(self.t, t1)
        return float(self.v[a:b].min()) if b > a else float("nan")

    def count(self, t0, t1):
        return int(np.searchsorted(self.t, t1) - np.searchsorted(self.t, t0))


def build(path, frames=None):
    """{column: array}, a row half a second in gear; empty for a capture
    without the ECU's frames."""
    import busframes
    import canlog
    import ecuframe
    import m59tel
    import m59tune
    if frames is None:
        frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs can be read for this")
    number = tables.number(path)
    rows, _, second = ecuframe.read_both(path, frames)
    empty = {k: np.zeros(0, dtype=np.float32) for k in COLUMNS}
    if not rows:
        return empty
    t0 = frames[0].ts_ms
    burst, roadv, body, oil = [], [], [], []
    for f in frames:
        d, t = f.data, (f.ts_ms - t0) / 1000.0
        if f.can_id == 0x280 and len(d) >= 8:
            burst.append((t, (d[2] | d[3] << 8) / 4.0, d[5], d[7], d[1] == 0))
        elif f.can_id == 0x1A0 and len(d) >= 4:
            roadv.append((t, (d[2] | d[3] << 8) * 0.005, bool(d[1] & 0x08)))
        elif f.can_id == 0x288 and len(d) >= 3 and d[1] != 0xFF:
            body.append((t, d[1] * 0.75 - 48.0))
        elif f.can_id == 0x420 and len(d) >= 4 and d[3] != 0xFF:
            oil.append((t, canlog.oil_c(d[3])))
    release = next((s["release"] for _, s in reversed(ecuframe.fuel_status(path, frames)) if s.get("whole")), None)
    stood = []                                      # [(t, the 22 cells, the guard fell)]: release 16 on
    if release is not None and release >= m59tune.CYL_FROM:
        stood = [(t, r["cells"], r["fell"]) for t, r in busframes.tunings(second, release) if r["whole"]]
    stood_t = [s[0] for s in stood]
    del frames
    if len(burst) < 100 or len(roadv) < 100:
        return empty
    burst, roadv = np.array(burst), np.array(roadv)
    bt, vt = burst[:, 0], roadv[:, 0]
    kmh_at_burst = np.interp(bt, vt, roadv[:, 1])
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(kmh_at_burst > 1, burst[:, 1] / kmh_at_burst, 0.0)
    gear = np.zeros(len(bt), dtype=int)
    for k, r in road.RATIOS.items():
        gear[(ratio / r - 1 > CLOSED[0]) & (ratio / r - 1 < CLOSED[1])] = k
    # the seconds the pedal has been on the floor, at every 0x280
    wide = np.zeros(len(bt))
    since = None
    for i in range(len(bt)):
        if burst[i, 2] >= FLOOR and (i == 0 or bt[i] - bt[i - 1] < 0.5):
            since = bt[i] if since is None else since
            wide[i] = bt[i] - since
        else:
            since = None
            wide[i] = -1.0
    cells = {"rpm": _Held(bt, burst[:, 1]), "throttle": _Held(bt, burst[:, 2]), "said": _Held(bt, burst[:, 3]),
             "cut": _Held(bt, burst[:, 4]), "coolant": _Held(*zip(*body)) if body else _Held([], []),
             "oil": _Held(*zip(*oil), old=5.0) if oil else _Held([], [])}
    for name in ("load", "lambda", "altitude", "loop"):
        cells[name] = _Held(*_series(rows, name, m59tel.scaled if name != "loop" else lambda _, v: float(v)))
    for name in ("air", "plate", "spark", "spark_all", "intake"):
        cells[name] = _Held(*_series(second, name, m59tel.scaled2))
    cells["tune"] = _Held(*_series(second, "spark_tune", lambda _, v: 0.75 * (v - 256 if v > 127 else v)))
    for c in CYLINDERS:
        cells[f"retard{c}"] = _Held(*_series(rows, f"retard{c}", m59tel.scaled))
        cells[f"factor{c}"] = _Held(*_series(second, f"factor{c}", lambda _, v: float(v)))
        cells[f"level{c}"] = _Held(*_series(second, f"knock_s{PLACE[c]}", m59tel.scaled2))
    rough, _ = ecuframe.evaluations(rows)
    knocks = {c: [] for c in CYLINDERS}
    for t, c, _, kind in ecuframe.knocks(rows):
        if kind == "knock":
            knocks[c].append(t)
    for c in CYLINDERS:
        cells[f"rough{c}"] = _Held([t for t, _ in rough[c]], [v for _, v in rough[c]], old=0.0)
    brake_t = vt[roadv[:, 2] > 0]
    out = {k: [] for k in COLUMNS}
    lead = (SLOPE_S - ROW_S) / 2
    for e in np.arange(bt[0] + lead, bt[-1] - SLOPE_S, ROW_S):
        a, b = np.searchsorted(bt, e), np.searchsorted(bt, e + ROW_S)
        wa, wb = np.searchsorted(bt, e - lead), np.searchsorted(bt, e + ROW_S + lead)
        if b - a < 20 or wb - wa < 40:
            continue                                # the adapter caught too little of it
        k = gear[a]
        if k == 0 or np.any(gear[wa:wb] != k):
            continue
        va, vb = np.searchsorted(vt, e - lead), np.searchsorted(vt, e + ROW_S + lead)
        if vb - va < 10 or roadv[va:vb, 1].min() < road.SLOWEST:
            continue
        i = np.searchsorted(brake_t, e - lead)
        if i < len(brake_t) and brake_t[i] < e + ROW_S + lead:
            continue
        x = vt[va:vb] - vt[va:vb].mean()
        slope = float((x * roadv[va:vb, 1]).sum() / (x * x).sum()) / 3.6
        x = bt[wa:wb] - bt[wa:wb].mean()
        turning = float((x * burst[wa:wb, 1]).sum() / (x * x).sum()) / road.RATIOS[k] / 3.6
        t1 = e + ROW_S
        out["capture"].append(number)
        out["t"].append(e)
        out["gear"].append(k)
        out["v"].append(float(roadv[np.searchsorted(vt, e):np.searchsorted(vt, t1), 1].mean()) / 3.6)
        out["a"].append(slope)
        out["ar"].append(turning)
        out["wide"].append(max(float(wide[a]), 0.0) if wide[a:b].min() >= 0 else 0.0)
        for name in ("rpm", "said", "cut", "coolant", "oil", "air", "load", "plate", "spark", "spark_all", "intake",
                     "altitude", "loop"):
            out[name].append(cells[name].mean(e, t1))
        out["throttle"].append(cells["throttle"].low(e, t1))
        out["lam"].append(cells["lambda"].mean(e, t1))
        tune = cells["tune"].mean(e, t1)
        out["tune"].append(0.0 if np.isnan(tune) and number < TEL9 else tune)
        now = stood[max(bisect.bisect_right(stood_t, (e + t1) / 2) - 1, 0)] if stood else None
        for c in CYLINDERS:
            own = 0.0
            if now is not None and not np.isnan(out["load"][-1]):
                own = 0.75 * m59tune.cyl_step(now[1], c, int(out["rpm"][-1] / m59tune.RPM), int(out["load"][-1]),
                                              now[2], release)
            out[f"own{c}"].append(own)
            out[f"rough{c}"].append(cells[f"rough{c}"].mean(e, t1))
            out[f"seen{c}"].append(cells[f"rough{c}"].count(e, t1))
            out[f"retard{c}"].append(cells[f"retard{c}"].mean(e, t1))
            out[f"knock{c}"].append(bisect.bisect_left(knocks[c], t1) - bisect.bisect_left(knocks[c], e))
            out[f"factor{c}"].append(cells[f"factor{c}"].mean(e, t1))
            out[f"level{c}"].append(cells[f"level{c}"].mean(e, t1))
    return {k: np.array(v, dtype=np.float64 if k == "t" else np.float32) for k, v in out.items()}


def table_of(capture, kept=None):
    """A capture's rows, made once and kept in `tables.directory()` under
    the capture's name and size."""
    path = capture if os.path.isfile(str(capture)) else tables.find(capture)
    name = f"{os.path.basename(path)[:-4]}-{os.path.getsize(path)}-pulls{LAYOUT}.npz"
    kept = os.path.join(tables.directory(kept), name)
    if not os.path.isfile(kept):
        made = build(path)
        np.savez_compressed(kept + ".tmp.npz", **made)
        os.replace(kept + ".tmp.npz", kept)
    with np.load(kept) as z:
        return {k: z[k] for k in z.files}


def captures(first=FIRST, last=None):
    """The numbers of the fixtures from `first` on, in order."""
    found = []
    for name in sorted(os.listdir(tables.FIXTURES)):
        if name.endswith("_z1.txt") and name.split("_")[0].isdigit():
            n = int(name.split("_")[0])
            if n >= first and (last is None or n <= last):
                found.append(n)
    return sorted(found)


def gather(numbers, kept=None):
    """The rows of several captures as one table."""
    got = [table_of(n, kept) for n in numbers]
    got = [g for g in got if len(g["t"])]
    if not got:
        return {k: np.zeros(0) for k in COLUMNS}
    return {k: np.concatenate([g[k].astype(np.float64) for g in got]) for k in COLUMNS}


def full(table, hold=HOLD_S):
    """Which rows are full throttle read as a pull: the pedal on the floor
    through the row, for `hold` seconds before it, and no fuel cut."""
    return (table["throttle"] >= FLOOR) & (table["wide"] >= hold) & (table["cut"] == 0)


def fuel(table):
    """(n, 4): what each cylinder was fed, 128 = 1.0 -- the factor on the
    bus where the capture carries it, else the image's maps at full
    throttle from `TOP_ROW` (`FED`), NaN under it and off full throttle."""
    out = np.stack([table[f"factor{c}"] for c in CYLINDERS], axis=1).astype(np.float64)
    top = full(table, 0.0) & (table["rpm"] >= TOP_ROW)
    for numbers, fed in FED.items():
        rows = np.isin(table["capture"], list(numbers)) & top
        out[rows] = fed
    return out


def describe(number, table, out=sys.stdout):
    n = len(table["t"])
    wot = full(table)
    print(f"{number}: {n * ROW_S:,.0f} s in gear, {wot.sum() * ROW_S:.0f} s of them a pull at full throttle", file=out,
          end="")
    if not wot.any():
        print(file=out)
        return
    rpm = table["rpm"][wot]
    knocks = [int(table[f"knock{c}"][wot].sum()) for c in CYLINDERS]
    print(f" ({rpm.min():,.0f} to {rpm.max():,.0f} rpm; over 6,100 rpm {np.sum(rpm > 6100) * ROW_S:.1f} s); "
          f"knocks {' / '.join(map(str, knocks))}", file=out)


def report_fuel(numbers, out=sys.stdout):
    print("what each cylinder was fed at full throttle from 4,000 rpm, 128 = 1.0 (cylinders 1 / 2 / 3 / 4)", file=out)
    for n in numbers:
        t = table_of(n)
        rows = full(t) & (t["rpm"] >= TOP_ROW) if len(t["t"]) else np.zeros(0, dtype=bool)
        if not rows.any():
            continue
        fed = fuel({k: v[rows] for k, v in t.items()})
        source = "the bus" if n >= TEL9 else "the maps"
        lo, hi = fed.min(axis=0), fed.max(axis=0)
        print(f"  {n}: {rows.sum() * ROW_S:5.0f} s   "
              + " / ".join(f"{a:.0f}" if a == b else f"{a:.0f}-{b:.0f}" for a, b in zip(lo, hi))
              + f"   ({source})", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("captures", nargs="*", help="a capture's number; none: every one from 90 on")
    ap.add_argument("--fuel", action="store_true", help="what each cylinder was fed at full throttle")
    ap.add_argument("--json", action="store_true", help="the same as a line of JSON a capture")
    args = ap.parse_args(argv)
    numbers = [int(c) for c in args.captures] or captures()
    if args.fuel:
        report_fuel(numbers)
        return 0
    for n in numbers:
        t = table_of(n)
        if args.json:
            wot = full(t) if len(t["t"]) else np.zeros(0, dtype=bool)
            print(json.dumps({"capture": n, "rows": int(len(t["t"])), "full": int(wot.sum())}))
        else:
            describe(n, t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
