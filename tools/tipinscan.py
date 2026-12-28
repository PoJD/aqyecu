#!/usr/bin/env python3
"""The pedal floored again after a lift: how fast the ECU's torque comes back.

Written 18/12/2026 for `docs/engine-health/refuted.md` D20 (S32, S12 until 23/12), *the owner's*
hesitation after an upshift with the pedal floored again ("the engine does
not want to go for a second or two", in 4th and 5th too). It is the scan
`refuted.md` D18 was first read with, kept.

**A reopening**: 0x280's throttle byte under `LIFT` within `LOOKBACK_S`
before it reaches `PULL_THROTTLE`, then held there `HOLD_S` on end (a pull,
not a blip). For each one:

* **its level**: the median of 0x280's b7 -- the ECU's indicated torque,
  from the load it reckons -- `LEVEL_S` after the plate opened; a level
  under `LEVEL_MIN` is not a pull (a crawl, a cold engine) and is left out;
* **to 95 %**: the seconds until b7 holds 95 % of that level for `RUN`
  frames running -- the hesitation, if any;
* **missing**: the share of the first second's torque under the level;
* **the gear**, by km/h per 1,000 rpm two seconds in (2nd 12.8, 3rd
  19.9, 4th 26.4, 5th 32.5 on this car; `GEAR_EDGES` halfway between),
  the engine speed as the plate opened;
* **the traction control's request** anywhere in the pull (0x1A0 b0 bit 0);
* **b4 - b1**, the knock control's retard, its mean over the first second
  (`knockbus.py` says what it is);
* **the speed gained** in the first second and in the second.

**The lambda loop at the reopening** (28/12/2026, on a capture of a
`-tel9` image, whose 0x6B4 carries the loop's flag): b7 is the torque the ECU reckons from the air, and says
nothing of the fuel. In a lift of under a second from a pull the loop
closes with the front probe still rich from the enrichment, the controller
runs lean at its 25 % a second, and where the plate opens before the loop
does the pull begins on the controller's value -- `146`, 4th to 5th at
5,700 rpm: −25 % for 1.1 s into the pull, a quarter of the fuel short, the
rear probe at 0.03 V, and the hesitation *the owner* felt with b7 back in
0.07 s. So each reopening gets **the controller's lowest value while the
loop stayed closed into the pull, and for how long**; **LEAN** is the
controller at `LEAN_PCT` or under for `LEAN_S` and more of that time
(`evidence.md` S32, reopened for it 28/12/2026: *The controller carried
into the pull*). **The seconds are the controller's own, not the loop's**
(28/12/2026 evening, with the audit's A027.5): release 16 holds the
controller at nought from the full-load flag on, whatever the loop is
called, and a loop closed 0.3 s into the pull with the controller low for
its first hundredths alone is no fuel missing -- on every image before it
the two are the same seconds.

**Slow** is half a second or more to 95 %. On file (D18): in 3rd to 5th
from 4,000 rpm, 36 of 130 before the throttle model's fit (16/12), 2 of
33 since; the traction control in 3 of 413, all in 2nd.

    python tools/tipinscan.py FILE...            every reopening, a line each, and a summary
    python tools/tipinscan.py FILE --slow        the slow ones only
"""
from __future__ import annotations

import argparse
import bisect
import os
import statistics
import sys

import canlog

PULL_THROTTLE = 205
LIFT = 80
LOOKBACK_S = 4.0
HOLD_S = 2.3
LEVEL_S = (1.5, 2.5)
LEVEL_MIN = 100
RUN = 5
SLOW_S = 0.5
FIRST_S = 1.0
#: km/h per 1,000 rpm between 1st and 2nd, 2nd and 3rd ... 4th and 5th.
GEAR_EDGES = (10.0, 16.3, 23.15, 29.45)
#: The controller this low for this long of the loop's closed time into the pull: LEAN.
LEAN_S, LEAN_PCT = 0.3, -10.0
LOOP_S = 3.0
#: The summary's selection, where the hesitation was felt: 3rd gear and
#: up, the engine at this speed or over as the plate opened.
TOP_GEAR_FROM = 3
TOP_RPM = 4000.0


def read(path, frames=None):
    """[(t, rpm, throttle, b1, b4, b7, traction, km/h)] for every 0x280
    frame, the latest 0x1A0 beside it; t in seconds from the first frame."""
    if frames is None:
        frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs "
                         "can be read for this")
    t0 = frames[0].ts_ms
    rows, traction, kmh = [], 0, 0.0
    for f in frames:
        if f.can_id == 0x1A0 and len(f.data) >= 4:
            traction = f.data[0] & 1
            kmh = (f.data[2] | f.data[3] << 8) * 0.005
        elif f.can_id == 0x280 and len(f.data) >= 8:
            rows.append(((f.ts_ms - t0) / 1000.0,
                         (f.data[2] | f.data[3] << 8) / 4.0, f.data[5],
                         f.data[1], f.data[4], f.data[7], traction, kmh))
    return rows


def _at(seg, t, x, col):
    vals = [r[col] for r in seg if abs(r[0] - t - x) < 0.04]
    return statistics.mean(vals) if vals else None


def scan(rows):
    """Every reopening as a dict: t, rpm, gear, ratio, level, t95, missing,
    dmean, traction, gain1, gain2."""
    out = []
    n = len(rows)
    for i in range(1, n):
        if not (rows[i][2] >= PULL_THROTTLE > rows[i - 1][2]):
            continue
        t = rows[i][0]
        j, lifted = i - 1, False
        while j >= 0 and rows[j][0] > t - LOOKBACK_S:
            if rows[j][2] < LIFT:
                lifted = True
                break
            j -= 1
        if not lifted:
            continue
        seg, m = [], i
        while m < n and rows[m][0] < t + LEVEL_S[1] + 0.1 \
                and rows[m][2] >= PULL_THROTTLE:
            seg.append(rows[m])
            m += 1
        if not seg or seg[-1][0] - t < HOLD_S:
            continue
        level = statistics.median(
            r[5] for r in seg if LEVEL_S[0] <= r[0] - t < LEVEL_S[1])
        if level < LEVEL_MIN:
            continue
        t95 = None
        for q in range(len(seg) - RUN):
            if all(r[5] >= 0.95 * level for r in seg[q:q + RUN]):
                t95 = seg[q][0] - t
                break
        first = [r for r in seg if r[0] - t < FIRST_S]
        v0, v1, v2 = (_at(seg, t, x, 7) for x in (0.05, 1.0, 2.0))
        r2 = _at(seg, t, 2.0, 1)
        ratio = v2 / r2 * 1000.0 if v2 and r2 else 0.0
        out.append({
            "t": t, "rpm": rows[i][1], "ratio": ratio,
            "gear": 1 + bisect.bisect_right(GEAR_EDGES, ratio),
            "level": level, "t95": t95,
            "missing": 1.0 - statistics.mean(min(r[5], level)
                                             for r in first) / level,
            "dmean": statistics.mean(r[4] - r[3] for r in first),
            "traction": any(r[6] for r in seg),
            "gain1": (v1 - v0) if v1 is not None and v0 is not None else None,
            "gain2": (v2 - v1) if v2 is not None and v1 is not None else None,
        })
    return out


def into_the_pull(t, lam, loop):
    """(seconds the loop stayed closed from `t` on, the controller's lowest
    value in them) from [(t, %)] and [(t, 0 or 1)]; (0.0, None) where the
    loop was open as the plate opened, (None, None) with nothing to read."""
    k = bisect.bisect_left(loop, (t,))
    if k >= len(loop) or loop[k][0] > t + 0.2:
        return None, None
    if not loop[k][1]:
        return 0.0, None
    end = next((x for x, v in loop[k:] if not v or x >= t + LOOP_S), t + LOOP_S)
    held = [v for x, v in lam[bisect.bisect_left(lam, (t,)):bisect.bisect_left(lam, (end,))]]
    return min(end, t + LOOP_S) - t, min(held) if held else None


def low_for(t, lam, loop, under=None):
    """The seconds of `into_the_pull()`'s closed time in which the controller
    stood at `under` per cent (`LEAN_PCT`) or lower: each sample to the next,
    the last to the loop's opening."""
    under = LEAN_PCT if under is None else under
    closed, _ = into_the_pull(t, lam, loop)
    if not closed:
        return 0.0
    held = lam[bisect.bisect_left(lam, (t,)):bisect.bisect_left(lam, (t + closed,))]
    return sum(min(b, t + closed) - a for (a, v), b in zip(held, [x for x, _ in held[1:]] + [t + closed])
               if v <= under)


def with_the_loop(path, events, frames):
    """Each reopening's `closed` and `lam` (`into_the_pull()`) and `lean`,
    on a capture with the controller and the loop's flag (0x6B4); False on
    one without."""
    import ecuframe
    try:
        rows = ecuframe.read_both(path, frames)[0]
    except SystemExit:
        return False
    pct = ecuframe.m59tel.SCALE["lambda"][1]
    lam = [(r.t, pct(r.fields["lambda"])) for r in rows if "lambda" in r.fields]
    loop = [(r.t, r.fields["loop"]) for r in rows if "loop" in r.fields]
    if not lam or not loop:
        return False
    for e in events:
        e["closed"], e["lam"] = into_the_pull(e["t"], lam, loop)
        e["low_s"] = low_for(e["t"], lam, loop)
        e["lean"] = e["low_s"] >= LEAN_S
    return True


def slow(e):
    return e["t95"] is not None and e["t95"] >= SLOW_S


def top(e):
    """Where the hesitation was felt: 3rd and up, from 4,000 rpm, no
    traction request."""
    return (e["gear"] >= TOP_GEAR_FROM and e["rpm"] >= TOP_RPM
            and not e["traction"])


def report(name, events, only_slow=False, out=sys.stdout, looped=False):
    print(f"{name}: {len(events)} reopenings", file=out)
    print("        t  gear    rpm  level  to 95 %  missing  b4-b1  "
          "km/h 1st/2nd s  traction" + ("   the loop into the pull" if looped else ""), file=out)
    for e in events:
        if only_slow and not (slow(e) or e.get("lean")):
            continue
        loop = ""
        if looped and e["closed"] is not None:
            loop = "   open" if not e["closed"] else (
                f"   closed {e['closed']:.2f} s" + ("" if e["lam"] is None else f", to {e['lam']:+.1f} %")
                + ("  LEAN" if e["lean"] else ""))
        t95 = "  never" if e["t95"] is None else f"{e['t95']:6.2f}s"
        g = lambda x: "  -" if x is None else f"{x:+4.1f}"  # noqa: E731
        print(f"  {e['t']:7.1f}  {e['gear']:4d}  {e['rpm']:5.0f}  "
              f"{e['level']:5.0f}  {t95}  {100 * e['missing']:5.0f} %  "
              f"{e['dmean']:5.1f}  {g(e['gain1'])} / {g(e['gain2'])}  "
              f"{'yes' if e['traction'] else '':>8}"
              f"{'  SLOW' if slow(e) else ''}{loop}", file=out)
    sel = [e for e in events if top(e)]
    if sel:
        longest = max((e["t95"] or 0.0) for e in sel)
        print(f"  3rd and up from 4,000 rpm: {len(sel)}, slow "
              f"{sum(1 for e in sel if slow(e))}, 15 % or more missing "
              f"{sum(1 for e in sel if e['missing'] >= 0.15)}, the longest "
              f"{longest:.2f} s", file=out)
    if looped:
        up = [e for e in events if e["gear"] >= TOP_GEAR_FROM and not e["traction"]]
        print(f"  3rd and up: {len(up)}, the controller at {LEAN_PCT:.0f} % or under for {LEAN_S} s and more "
              f"of the loop's closed time into the pull (LEAN) in {sum(1 for e in up if e['lean'])}",
              file=out)
    print(f"  the traction control's request in "
          f"{sum(1 for e in events if e['traction'])}", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--slow", action="store_true",
                    help="list only the reopenings half a second or more "
                         "to 95 %%, and those LEAN")
    a = ap.parse_args(argv)
    for path in a.files:
        frames = canlog.parse_file(path)
        events = scan(read(path, frames))
        report(os.path.basename(path), events, a.slow, looped=with_the_loop(path, events, frames))


if __name__ == "__main__":
    main()
