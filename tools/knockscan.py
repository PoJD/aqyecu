#!/usr/bin/env python3
"""020 through the pulls -- the knock control's retard counted as events.

**It counts by 020's field, not by cylinder.** The ECU keeps the four
retards in the order the cylinders fire and block 020 shows them in that
order (ecu/README.md, *Knock control*): by the code, fields 1 to 4 are
cylinders 1, 3, 4 and 2 (`FIELD_CYLINDER`). That is read in the image and
rests on which knock sensor hears which pair of cylinders; nothing on the
car has checked it, and the documents written before 17/12/2026 call
field n "cylinder n".

docs/engine-health/open.md S4, *By events*; ecu/README.md, *Knock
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
fitted throttle model (open.md H23), so the fall-back suits the logs
before 16/12/2026 only.

The bands' edges follow the spark map's rows, not round figures: the map
climbs about 7 degCA between its rows at 5,600 and 6,200 rpm, and the
first knock of a pull carried to the top falls on that climb, from about
5,950 rpm.

What it does not know: the intake air's temperature (006.3 where the log
has it is printed), the fuel, and whether a rise is a knock or a noise the
sensor took for one.

    python knockscan.py test/fixtures/vcds/vcds-gate-014-003-020.csv
    python knockscan.py --events LOG...        # every rise with its speed and spark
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


def read(path):
    """(samples, how, interval): every 020 sample that has an engine speed,
    as (t, rpm, full throttle, 003's advance or None, 006's intake air or
    None, [retard 1..4]); how full throttle was told; the median interval."""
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
    print("  by 020's field 1 2 3 4 -- cylinders "
          + " ".join(str(c) for c in FIELD_CYLINDER)
          + " by the code's reading, not checked on the car", file=out)
    print(f"  {'rpm':15s} {'s':>4s} {'pulls':>5s} | {'rises 1 2 3 4':15s} "
          f"| {'of them tip-in':14s} | {'a 10 s':19s} | {'degCA added':19s} "
          f"| {'pulls with a rise':17s} | largest retard", file=out)
    for i, row in enumerate(rows):
        if not row["n"]:
            continue
        s = row["s"]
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
            print(f"    {t:8.1f} s  {rpm:5.0f} rpm  field {fld}  +{d:.1f} "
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


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="VCDS group 020 through the pulls: the knock control's "
                    "retard counted as rises, by 020's field and engine speed.")
    ap.add_argument("logs", nargs="+", help="VCDS logs holding group 020")
    ap.add_argument("--events", action="store_true",
                    help="list every rise: its time in the log, engine "
                         "speed, 020's field, size and 003's advance")
    ap.add_argument("--bands", type=int, nargs="+", default=list(BANDS),
                    metavar="RPM", help="band edges, rpm (default: "
                    + " ".join(str(b) for b in BANDS) + ")")
    args = ap.parse_args(argv)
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
