#!/usr/bin/env python3
"""020 through the pulls -- the knock control's retard counted as events.

**It counts by 020's field, not by cylinder.** The ECU keeps the four
retards in the order the cylinders fire and block 020 shows them in that
order (ecu/README.md, *Knock control*): by the code, fields 1 to 4 are
cylinders 1, 3, 4 and 2 (`FIELD_CYLINDER`). That is read in the image and
rests on which knock sensor hears which pair of cylinders; nothing on the
car has checked it, and the documents written before 17/12/2026 call
field n "cylinder n".

docs/engine-health/refuted.md D21, *By events*; ecu/README.md, *Knock
control*. Written 17/12/2026, after `gate`'s 020 had been read by the
share of samples that show a retard and the owner would not have it: the
car had pulled to the top with nothing heard.

**Why events** (the code, ecu/README.md): the knock control answers one
detected knock with one step on that field's cylinder -- 3.0 degCA from 5,000
rpm, 4.5 at 2,520-5,000 -- and gives it back 0.75 degCA at a time, one
step about every two seconds. A single knock therefore shows in the four
to six samples after it, and "retarding in 18 of 20 samples" may be three
knocks. A rise of a cylinder's retard between two samples is the event;
the samples after it are its decay.

Over every pair of successive 020 samples no more than `MAX_GAP_S` apart:

* a **rise**: a field's retard higher in the later sample by
  `RISE_DEG` or more. It is **steady** with the later sample at full
  throttle, **tip-in** when that sample is within `TIPIN_S` of the pull's
  first, and **at the lift** when only the earlier one was at full
  throttle (said, and left out of the rate);
* **added**: the rises summed, degCA -- a rise of 6.0 is two knocks inside
  one sample interval, or a value the control had stored for that region
  of speed and load and put back on entering it; the log cannot say which;
* **a 10 s**: rises to ten seconds of full throttle in the band, the
  seconds being the band's full-throttle samples times the log's median
  sample interval;
* **pulls**: unbroken runs of full-throttle samples -- an upshift, the
  throttle shut for one sample, ends one and starts the next.

**Full throttle** is 003's throttle angle at `THROTTLE_DEG` or more in the
sample of 003 nearest in time. A log without 003 falls back on the load
field (014.2 or 006.2) at `LOAD_PCT` or more, and says so: that field
reads 99.5 % through a pull with the load on its cap and 79-84 % on the
fitted throttle model (refuted.md C46), so the fall-back suits the logs
before 16/12/2026 only.

The bands' edges follow the spark map's rows, not round figures: the map
climbs about 7 degCA between its rows at 5,600 and 6,200 rpm, and the
first knock of a pull carried to the top falls on that climb, from about
5,950 rpm.

What it does not know: the intake air's temperature (006.3 where the log
has it is printed), the fuel, and whether a rise is a knock or a noise the
sensor took for one.

**The whole map, `--cells`** (the owner, 17/12/2026 night: no knock
anywhere, the whole range of engine speed). Every pair of 020 samples
goes to a cell of engine speed by load, the load being the spark map's
own `A6` from 003's air (`AIR_A6`): the seconds spent there, and the
rises, each told apart by what the samples around it show --

* **a knock**: the control was awake about the sample before (`A6` at
  `GATE_A6` or over in every sample of 003 within `LOW_S` of it) and the
  next sample still holds the retard to within one 0.75 degCA step
  (`KEEP_DEG`) -- the slow give-back of a detected knock. A rise with no
  next sample, or with the load gone under the gate about the next one
  (the lift), counts here;
* **put back**: gone, or down by more than a step, by the next sample.
  The control keeps a retard for each region of speed and load and puts
  it into the cylinder at once on entering the region, then lets it go
  on a faster count (ecu/README.md, *Knock control*): a value put back,
  not a knock heard now;
* **re-entry**: the load stood under the gate about the sample before,
  where 020 shows 0 whatever the cylinder still holds -- the throttle
  opening after a gear change or an overrun. A knock on the tip-in
  itself hides here.

A rise is counted in the cell of the sample that shows it.

**A capture in place of a log** (20/12/2026; plan.md, *The tools off
VCDS's logs*): a file that is not a `.csv` is read from the ECU's frames
(`read_capture()`) on a grid of `CAPTURE_STEP_S`, VCDS's own pace for
020 alone -- 020's four fields from 0x6B0's retards in the same order,
full throttle by 0x6B1's plate, 003.4's spark from `...-tel4`, 006.3's
intake air, and under `--cells` the ECU's own `A6` (0x6B0's page 0) in
place of 003's air times `AIR_A6`. On `91` (`--cells`) 13 knocks, 5 on
field 2 and 8 on field 4, where `ecuframe.py --knocks` reads 5 and 7 and
one value put back: the grid sees the frame's every 0.3 s.

    python knockscan.py test/fixtures/vcds/vcds-gate-014-003-020.csv
    python knockscan.py --events LOG...        # every rise with its speed and spark
    python knockscan.py --cells LOG...         # seconds and knocks by speed and load
    python knockscan.py --cells test/fixtures/91_wot3tel2b_z1.txt   # from the frames
"""
from __future__ import annotations

import argparse
import bisect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cutscan  # noqa: E402

#: Band edges, rpm (the last band is open).
BANDS = (3000, 4700, 5300, 5900)
#: 003.3 at the floor reads 89-90 deg; plan.md's reading of the corner
#: took 80 deg or more.
THROTTLE_DEG = 80.0
#: The fall-back without 003: the load field, per cent.
LOAD_PCT = 75.0
#: One step of the control is 0.75 degCA; VCDS prints 0.7.
RISE_DEG = 0.7
MAX_GAP_S = 2.0
NEAR_S = 1.5
TIPIN_S = 1.5
#: The cylinder of 020's fields 1 to 4 by the code (ecu/README.md, *Knock
#: control*): the slots run in firing order from cylinder 1. Printed
#: beside the fields, never used to count.
FIELD_CYLINDER = (1, 3, 4, 2)
#: 020's fields, 0 to 3, in the order of their cylinders 1, 2, 3, 4: how a
#: report prints them (the maintainer, 22/12/2026). What is counted and
#: returned stays by the field.
SHOWN = tuple(FIELD_CYLINDER.index(c) for c in (1, 2, 3, 4))
FIELDS_SHOWN = " ".join(str(f + 1) for f in SHOWN)
#: 003's air to the spark map's load: A6 = AIR_A6 x g/s / rpm x 1000.
#: 003's air is the ECU's own load times the engine speed (ecu/README.md,
#: *The load field*); `loadaxis.py --air` fits 7.79 and 8.12 on `alt1` and
#: `loop1`, and `gate`'s pulls give 8.06-8.21 against the load the spark
#: map shows them at (140 / 137 / 132 / 121 by band). **At full throttle
#: it reads about 6 under the ECU's own `A6`** (`91`, the frame 0x6B0's
#: page 0: 6.3, quartiles 5.6 and 7.1; ecu/README.md, *What 003.4 is, by
#: the code*) -- near enough for the cells here, 20 apart; the columns of
#: the spark map a pull runs on are the frame's (ecu/sparkmap.py,
#: `FULL_LOAD`).
AIR_A6 = 8.0
#: The knock control works only above this load (ecu/README.md).
GATE_A6 = 50.0
#: A knock's retard comes back one 0.75 degCA step in 2.1-2.5 s; a value
#: put back on entering a region is gone faster.
KEEP_DEG = 0.8
#: 003's samples this near a 020 sample say whether the load stood under
#: the gate about then.
LOW_S = 1.0
#: --cells: band edges of engine speed (rpm) and of load (A6); the first
#: band of each is everything under its first edge. From 3,800 rpm the
#: edges stand halfway between the spark map's rows (4,000 / 4,600 /
#: 5,000 / 5,600 / 6,200), so each band is one row's own stretch.
CELL_RPM = (1400, 2000, 2600, 3200, 3800, 4300, 4800, 5300, 5900)
CELL_A6 = (50, 70, 90, 110, 130)
KINDS = ("knock", "put back", "re-entry")
#: A capture is read on this grid, VCDS's own pace for 020 alone, so that
#: a rise, a held step and a value put back are told as in a log.
CAPTURE_STEP_S = 0.3
#: Groups whose first field is engine speed.
RPM_GROUPS = ("003", "014", "006", "001", "004")
LOAD_GROUPS = ("014", "006")


def _f(x):
    try:
        return float(x.replace(",", "."))
    except (ValueError, AttributeError):
        return None


def _series(group, idx):
    return [(t, _f(f[idx])) for t, f in group
            if len(f) > idx and _f(f[idx]) is not None]


def _interp(series, t):
    """The series at t, linear between its neighbours, None beyond NEAR_S."""
    if not series:
        return None
    ts = [a for a, _ in series]
    i = bisect.bisect_left(ts, t)
    if i == 0 or i == len(series):
        j = 0 if i == 0 else len(series) - 1
        return series[j][1] if abs(series[j][0] - t) <= NEAR_S else None
    (t0, v0), (t1, v1) = series[i - 1], series[i]
    if t1 - t0 > 2 * NEAR_S:
        return None
    return v0 if t1 == t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)


def _nearest(series, t):
    if not series:
        return None
    ts = [a for a, _ in series]
    i = bisect.bisect_left(ts, t)
    best = min((j for j in (i - 1, i) if 0 <= j < len(series)),
               key=lambda j: abs(series[j][0] - t))
    return series[best][1] if abs(series[best][0] - t) <= NEAR_S else None


def read_capture(path, step=CAPTURE_STEP_S):
    """[(t, rpm, A6 or None, the plate's deg or None, the spark or None,
    the intake air or None, [020's fields 1..4])] every `step` seconds of
    a capture with the ECU's frames: 0x6B0's four retards in 020's order
    (cylinders 1, 3, 4, 2) and its `A6`, 0x6B1's plate, spark (003.4 from
    `...-tel4` on, by what the recording is: `ecuframe.spark_as_vcds()`)
    and intake air (006.3)."""
    import ecuframe
    m59tel = ecuframe.m59tel
    tel3 = not ecuframe.spark_as_vcds(path)
    out = []
    for t, rpm, f in ecuframe.sampled(path, step):
        if not all(f"retard{c}" in f for c in FIELD_CYLINDER):
            continue
        r = [m59tel.scaled(f"retard{c}", f[f"retard{c}"]) for c in FIELD_CYLINDER]
        two = {k: m59tel.scaled2(k, f[k]) for k in ("plate", "spark", "intake")
               if k in f}
        if tel3:
            two.pop("spark", None)
        out.append((t, rpm, f.get("load"), two.get("plate"), two.get("spark"),
                    two.get("intake"), r))
    if not out:
        raise SystemExit(f"{path}: no 0x6B0 with an engine speed beside it "
                         "(an image whose recipe ends in -tel2 or later)")
    return out


def read(path):
    """(samples, how, interval): every 020 sample that has an engine speed,
    as (t, rpm, full throttle, 003's advance or None, 006's intake air or
    None, [retard 1..4]); how full throttle was told; the median interval.
    A capture (not a `.csv`) is read from the ECU's frames
    (`read_capture()`), full throttle by 0x6B1's plate."""
    if not path.lower().endswith(".csv"):
        caps = read_capture(path)
        if all(c[3] is None for c in caps):
            raise SystemExit(f"{path}: no 0x6B1 to tell full throttle by "
                             "(an image whose recipe ends in -tel3, -tel4, -tel5, -tel6, -tel7 or -tel8)")
        out = [(t, n, a is not None and a >= THROTTLE_DEG, sp, ia, r)
               for t, n, _, a, sp, ia, r in caps if a is not None]
        return (out, f"0x6B1's plate at {THROTTLE_DEG:.0f} deg or more",
                CAPTURE_STEP_S)
    v = cutscan.read_vcds(path)
    if "020" not in v:
        raise SystemExit(f"{path}: no group 020")
    rpm = sorted(x for g in RPM_GROUPS if g in v for x in _series(v[g], 0))
    throttle = _series(v["003"], 2) if "003" in v else []
    advance = _series(v["003"], 3) if "003" in v else []
    load = next((_series(v[g], 1) for g in LOAD_GROUPS if g in v), [])
    air = _series(v["006"], 2) if "006" in v else []
    if throttle:
        how = f"003's throttle at {THROTTLE_DEG:.0f} deg or more"
    elif load:
        how = (f"no 003: the load field at {LOAD_PCT:.0f} % or more "
               "(the logs before 16/12/2026 only)")
    else:
        raise SystemExit(f"{path}: neither 003 nor a load field beside 020")
    out = []
    for t, f in v["020"]:
        r = [_f(x) for x in f[:4]]
        n = _interp(rpm, t)
        if len(r) < 4 or None in r or n is None:
            continue
        if throttle:
            a = _nearest(throttle, t)
            full = a is not None and a >= THROTTLE_DEG
        else:
            a = _nearest(load, t)
            full = a is not None and a >= LOAD_PCT
        out.append((t, n, full, _nearest(advance, t), _nearest(air, t), r))
    gaps = sorted(b[0] - a[0] for a, b in zip(out, out[1:]))
    return out, how, (gaps[len(gaps) // 2] if gaps else 0.0)


def band_of(rpm, bands=BANDS):
    """The index of rpm's band, None under the first edge."""
    i = bisect.bisect_right(bands, rpm) - 1
    return i if i >= 0 else None


def scan(samples, interval, bands=BANDS):
    """(rows, events): rows[band] = dict(s, pulls, rises[4], tipin[4],
    lift[4], added[4], with_rise[4], largest[4], air); events = [(t, rpm,
    020's field 1..4, rise, retard after, advance, kind, band)]."""
    rows = [dict(n=0, pulls=set(), rises=[0] * 4, tipin=[0] * 4,
                 lift=[0] * 4, added=[0.0] * 4,
                 with_rise=[set() for _ in range(4)], largest=[0.0] * 4,
                 air=[]) for _ in bands]
    events = []
    pull, start = 0, None
    prev = None
    for s in samples:
        t, rpm, full, adv, air, r = s
        if full:
            if prev is None or not prev[2] or t - prev[0] > MAX_GAP_S:
                pull += 1
                start = t
            b = band_of(rpm, bands)
            if b is not None:
                row = rows[b]
                row["n"] += 1
                row["pulls"].add(pull)
                if air is not None:
                    row["air"].append(air)
                for c in range(4):
                    row["largest"][c] = max(row["largest"][c], r[c])
        if prev is not None and t - prev[0] <= MAX_GAP_S and (full or prev[2]):
            where = rpm if full else prev[1]
            b = band_of(where, bands)
            for c in range(4):
                d = r[c] - prev[5][c]
                if d < RISE_DEG or b is None:
                    continue
                if not full:
                    kind = "lift"
                elif t - start <= TIPIN_S:
                    kind = "tip-in"
                else:
                    kind = "steady"
                events.append((t, where, c + 1, d, r[c], adv, kind, b))
                row = rows[b]
                if kind == "lift":
                    row["lift"][c] += 1
                    continue
                row["rises"][c] += 1
                row["added"][c] += d
                row["with_rise"][c].add(pull)
                if kind == "tip-in":
                    row["tipin"][c] += 1
        prev = s
    for row in rows:
        row["s"] = row["n"] * interval
    return rows, events


def _label(i, bands):
    lo = bands[i]
    return f"{lo:,}-{bands[i + 1]:,}" if i + 1 < len(bands) else f"{lo:,} and over"


def report(name, how, rows, events, bands=BANDS, show=False, out=sys.stdout):
    print(f"{name}: full throttle is {how}", file=out)
    print(f"  by cylinder 1 2 3 4 -- 020's fields {FIELDS_SHOWN} "
          "by the code's reading, not checked on the car", file=out)
    print(f"  {'rpm':15s} {'s':>4s} {'pulls':>5s} | {'rises 1 2 3 4':15s} "
          f"| {'of them tip-in':14s} | {'a 10 s':19s} | {'degCA added':19s} "
          f"| {'pulls with a rise':17s} | largest retard", file=out)
    for i, row in enumerate(rows):
        if not row["n"]:
            continue
        s = row["s"]
        row = {**row, **{k: [row[k][f] for f in SHOWN] for k in
                         ("rises", "tipin", "added", "with_rise", "largest", "lift")}}
        rate = [10.0 * x / s if s else 0.0 for x in row["rises"]]
        air = (f" | intake air {min(row['air']):.0f}-{max(row['air']):.0f} C"
               if row["air"] else "")
        lift = (f" | at the lift {' '.join(str(x) for x in row['lift'])}"
                if any(row["lift"]) else "")
        print(f"  {_label(i, bands):15s} {s:4.0f} {len(row['pulls']):5d} | "
              + " ".join(f"{x:3d}" for x in row["rises"]) + " | "
              + " ".join(f"{x:3d}" for x in row["tipin"]) + "| "
              + " ".join(f"{x:4.1f}" for x in rate) + " | "
              + " ".join(f"{x:4.1f}" for x in row["added"]) + " | "
              + " ".join(f"{len(x):3d}" for x in row["with_rise"]) + "   | "
              + " ".join(f"{x:4.1f}" for x in row["largest"]) + air + lift,
              file=out)
    if show:
        for t, rpm, fld, d, after, adv, kind, _ in events:
            spark = "" if adv is None else f", 003.4 {adv:.1f} deg"
            print(f"    {t:8.1f} s  {rpm:5.0f} rpm  cylinder {FIELD_CYLINDER[fld - 1]} "
                  f"(field {fld})  +{d:.1f} "
                  f"to {after:.1f} degCA  {kind}{spark}", file=out)


def pool(parts, bands=BANDS):
    """One set of rows from several logs' rows; pulls are kept apart by log."""
    rows = [dict(n=0, s=0.0, pulls=set(), rises=[0] * 4, tipin=[0] * 4,
                 lift=[0] * 4, added=[0.0] * 4,
                 with_rise=[set() for _ in range(4)], largest=[0.0] * 4,
                 air=[]) for _ in bands]
    for k, part in enumerate(parts):
        for row, src in zip(rows, part):
            row["n"] += src["n"]
            row["s"] += src["s"]
            row["pulls"] |= {(k, p) for p in src["pulls"]}
            row["air"] += src["air"]
            for c in range(4):
                row["rises"][c] += src["rises"][c]
                row["tipin"][c] += src["tipin"][c]
                row["lift"][c] += src["lift"][c]
                row["added"][c] += src["added"][c]
                row["with_rise"][c] |= {(k, p) for p in src["with_rise"][c]}
                row["largest"][c] = max(row["largest"][c], src["largest"][c])
    return rows


def read_load(path):
    """[(t, rpm, A6, [retard 1..4], lowest A6)]: every 020 sample that has
    an engine speed and 003's air beside it. A6 is that of 003's sample
    nearest in time; the lowest is over 003's samples within `LOW_S` of
    the 020 sample -- the groups are read in turn, about a second apart,
    and a throttle shut between two of them shows in only one. A capture
    (not a `.csv`) gives the ECU's own `A6`, 0x6B0's page 0, in place of
    003's air times `AIR_A6`."""
    if not path.lower().endswith(".csv"):
        caps = [c for c in read_capture(path) if c[2] is not None]
        ts = [c[0] for c in caps]
        out = []
        for t, n, a, _, _, _, r in caps:
            near = caps[bisect.bisect_left(ts, t - LOW_S):
                        bisect.bisect_right(ts, t + LOW_S)]
            out.append((t, n, a, r, min(c[2] for c in near)))
        return out
    v = cutscan.read_vcds(path)
    if "020" not in v or "003" not in v:
        raise SystemExit(f"{path}: --cells needs 020 beside 003")
    rpm = sorted(x for g in RPM_GROUPS if g in v for x in _series(v[g], 0))
    load = [(t, AIR_A6 * a / n * 1000.0)
            for (t, n), (_, a) in zip(_series(v["003"], 0), _series(v["003"], 1))
            if n >= 300]
    ts = [t for t, _ in load]
    out = []
    for t, f in v["020"]:
        r = [_f(x) for x in f[:4]]
        n = _interp(rpm, t)
        a = _nearest(load, t)
        if len(r) < 4 or None in r or n is None or a is None:
            continue
        near = load[bisect.bisect_left(ts, t - LOW_S):
                    bisect.bisect_right(ts, t + LOW_S)]
        out.append((t, n, a, r, min([x for _, x in near] + [a])))
    return out


def _cell(rpm, a6):
    return (bisect.bisect_right(CELL_RPM, rpm), bisect.bisect_right(CELL_A6, a6))


def cells(samples):
    """(seconds, rises, events): seconds[cell] spent there; rises[kind][cell]
    = [n by field 1..4], kind one of `KINDS`; events = [(t, rpm, A6, field,
    rise, retard after, the next sample's or None, kind)]. A cell is
    (index into CELL_RPM, index into CELL_A6), 0 under the first edge."""
    seconds = {}
    rises = {k: {} for k in KINDS}
    events = []
    for i in range(1, len(samples)):
        p, q = samples[i - 1], samples[i]
        dt = q[0] - p[0]
        if dt > MAX_GAP_S:
            continue
        here = _cell(q[1], q[2])
        seconds[here] = seconds.get(here, 0.0) + dt
        nxt = samples[i + 1] if i + 1 < len(samples) else None
        if nxt is not None and (nxt[0] - q[0] > MAX_GAP_S or nxt[4] < GATE_A6):
            nxt = None
        for c in range(4):
            d = q[3][c] - p[3][c]
            if d < RISE_DEG:
                continue
            if p[4] < GATE_A6:
                kind = "re-entry"
            elif nxt is not None and nxt[3][c] < q[3][c] - KEEP_DEG:
                kind = "put back"
            else:
                kind = "knock"
            rises[kind].setdefault(here, [0] * 4)[c] += 1
            events.append((q[0], q[1], q[2], c + 1, d, q[3][c],
                           None if nxt is None else nxt[3][c], kind))
    return seconds, rises, events


def pool_cells(parts):
    """One (seconds, rises) from several logs' (seconds, rises, events)."""
    seconds = {}
    rises = {k: {} for k in KINDS}
    for sec, ris, _ in parts:
        for cell, s in sec.items():
            seconds[cell] = seconds.get(cell, 0.0) + s
        for k in KINDS:
            for cell, n in ris[k].items():
                tot = rises[k].setdefault(cell, [0] * 4)
                for c in range(4):
                    tot[c] += n[c]
    return seconds, rises


def _edges(edges, i, unit=""):
    if i == 0:
        return f"under {edges[0]:,}{unit}"
    if i == len(edges):
        return f"{edges[-1]:,}{unit} and over"
    return f"{edges[i - 1]:,}-{edges[i]:,}{unit}"


def report_cells(name, seconds, rises, events=(), out=sys.stdout, frame=False):
    """`frame`: read from a capture's frames (`read_capture()`)."""
    total = sum(seconds.values())
    what = ("of the ECU's frames, 020's fields from 0x6B0" if frame
            else "of 020 beside 003")
    print(f"{name}: {total / 60:.1f} min {what} -- seconds in each "
          "cell, then the knocks by cylinder 1/2/3/4", file=out)
    a6 = ("A6 the ECU's own, 0x6B0's page 0" if frame else
          f"A6 = {AIR_A6:g} x 003's g/s / rpm x 1000")
    print(f"  (020's fields {FIELDS_SHOWN} are cylinders 1 2 3 4"
          f" by the code's reading, not checked on the car; {a6}"
          f"; the control is deaf under A6 {GATE_A6:g})", file=out)
    w = 17
    print("  " + f"{'rpm / A6':17s}"
          + "".join(f"{_edges(CELL_A6, j):{w}s}"
                    for j in range(len(CELL_A6) + 1)), file=out)
    for i in range(len(CELL_RPM) + 1):
        line = f"{_edges(CELL_RPM, i):17s}"
        for j in range(len(CELL_A6) + 1):
            s = seconds.get((i, j), 0.0)
            n = rises["knock"].get((i, j))
            cell = f"{s:5.0f}" if s else "    -"
            if n:
                cell += " " + "/".join(str(n[f]) for f in SHOWN)
            line += f"{cell:{w}s}"
        print("  " + line.rstrip(), file=out)
    for k in KINDS:
        tot = [sum(n[f] for n in rises[k].values()) for f in SHOWN]
        print(f"  {k:9s} " + " ".join(f"{x:3d}" for x in tot), file=out)
    for t, rpm, a6, fld, d, after, nxt, kind in events:
        then = "the log ends or the load is gone" if nxt is None else f"then {nxt:.1f}"
        print(f"    {t:8.1f} s  {rpm:5.0f} rpm  A6 {a6:3.0f}  "
              f"cylinder {FIELD_CYLINDER[fld - 1]} (field {fld})  "
              f"+{d:.1f} to {after:.1f} degCA, {then}  {kind}", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="VCDS group 020 through the pulls: the knock control's "
                    "retard counted as rises, by 020's field and engine speed.")
    ap.add_argument("logs", nargs="+", help="VCDS logs holding group 020, "
                    "or captures with the ECU's frames (0x6B0 and 0x6B1)")
    ap.add_argument("--events", action="store_true",
                    help="list every rise: its time in the log, engine "
                         "speed, 020's field, size and 003's advance")
    ap.add_argument("--bands", type=int, nargs="+", default=list(BANDS),
                    metavar="RPM", help="band edges, rpm (default: "
                    + " ".join(str(b) for b in BANDS) + ")")
    ap.add_argument("--cells", action="store_true",
                    help="the whole map: seconds and knocks by engine speed "
                         "and load (A6 from 003's air), a knock told from a "
                         "stored retard put back; with --events every rise")
    args = ap.parse_args(argv)
    if args.cells:
        parts = [cells(read_load(path)) for path in args.logs]
        for path, (sec, ris, events) in zip(args.logs, parts):
            report_cells(os.path.basename(path), sec, ris,
                         events if args.events else (),
                         frame=not path.lower().endswith(".csv"))
        if len(parts) > 1:
            report_cells(f"all {len(parts)} logs", *pool_cells(parts),
                         frame=not any(p.lower().endswith(".csv")
                                       for p in args.logs))
        return 0
    bands = tuple(sorted(args.bands))
    parts = []
    for path in args.logs:
        samples, how, interval = read(path)
        rows, events = scan(samples, interval, bands)
        parts.append(rows)
        report(os.path.basename(path), how, rows, events, bands, args.events)
    if len(parts) > 1:
        report(f"all {len(parts)} logs", "as each log says", pool(parts, bands),
               [], bands)
    return 0


if __name__ == "__main__":
    sys.exit(main())
