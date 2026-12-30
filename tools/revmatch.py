#!/usr/bin/env python3
"""How well the shifts of a drive were made, from the bus alone (*the owner*,
30/12/2026; the audit's A034 study of rev matching): at every change of gear the
engine speed as the clutch came back, set against the speed the new gear wants
at the car's road speed then.

    python tools/revmatch.py CAPTURE... [--each] [--lang cs]

No gear and no clutch is on the bus. **A gear is the engine speed a km/h**
(`RATIOS`, the captures' own medians, gears 2 to 5), held for half a second
within `LOCKED` of it; **a shift is the stretch between two such gears**, to
`GAP_S` long. Inside it the engine is free, and what is read is

    the miss      the engine speed less what the new gear wants, `BEFORE_S` before the
                  two lock -- a figure taken once they have locked would be nought by
                  itself --, with its range over the moments around it (`RANGE_S`);
                  under nought the clutch had to pull the engine up, over it to hold it
                  back. The road speed is taken `LAG_S` later than the engine's (its
                  frame lags; `lab/dyno.py`'s fit)
    the blip      whether the accelerator was touched in the stretch (0x280's throttle
                  byte over its floor), and how far the engine rose
    the time      the stretch's length, lock to lock

A downshift within `CLEAN` rpm is CLEAN, within `FAIR` FAIR, else LOW (the clutch
pulled the engine up: no blip, or too small) or HIGH. Upshifts are read the same
way and summed in a line. Shifts into and out of 1st, at a standstill and under
`SLOW` km/h are left out. It measures; it sends nothing and nothing in the car
acts on it. Reads a capture still being written.
"""

import argparse
import bisect
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tipinscan  # noqa: E402

RATIOS = {2: 76.2, 3: 49.55, 4: 37.7, 5: 30.66}     # rpm a km/h (`lab/road.py`)
LOCKED = 0.03                        # of the gear's ratio
HOLD_S = 0.5                         # a gear is one held this long
GAP_S = 4.0                          # a shift's longest stretch
SLOW = 15.0                          # km/h
LAG_S = 0.11                         # the road speed's frame behind the engine's
BEFORE_S = 0.25                      # where the miss is read, before the lock
RANGE_S = (0.40, 0.15)               # and the moments its range is taken over
CLEAN, FAIR = 150.0, 400.0           # rpm
WHOLE_S = 0.12                       # the longest step between two frames round a shift that is graded
BLIP = 8                             # counts of the throttle byte over its floor

WORDS = {"en": {"CLEAN": "CLEAN", "FAIR": "FAIR", "LOW": "LOW", "HIGH": "HIGH"},
         "cs": {"CLEAN": "ČISTĚ", "FAIR": "UJDE", "LOW": "MÁLO PLYNU", "HIGH": "MOC PLYNU"}}


def gear_at(rpm, kmh):
    """The gear the two stand locked in, or 0."""
    if kmh < SLOW or rpm < 700.0:
        return 0
    for g, r in RATIOS.items():
        if abs(rpm / kmh / r - 1.0) <= LOCKED:
            return g
    return 0


def shifts(rows):
    """Every shift of `tipinscan.read()`'s rows: dicts with t (the lock), from,
    to, kmh, want, miss, low, high, blip, rose, took, grade -- **grade None,
    and nothing else measured, for one with frames missing round it**."""
    if not rows:
        return []
    t = [r[0] for r in rows]
    floor = min(r[2] for r in rows)

    def kmh(at):                                           # the road speed, its lag taken off
        return rows[min(len(rows) - 1, bisect.bisect_left(t, at + LAG_S))][7]

    runs, start, gear = [], 0, None                        # [first row, last row, gear] of each gear held
    for i, r in enumerate(rows):
        g = gear_at(r[1], kmh(r[0]))
        if g != gear:
            if gear and t[i - 1] - t[start] >= HOLD_S:
                runs.append((start, i - 1, gear))
            start, gear = i, g
    if gear and t[-1] - t[start] >= HOLD_S:
        runs.append((start, len(rows) - 1, gear))
    out = []
    for (_, a, g0), (b, _, g1) in zip(runs, runs[1:]):
        if g0 == g1 or not 0.1 <= t[b] - t[a] <= GAP_S:
            continue
        lock = t[b]
        # frames missing round the shift: no grade (the audit's A035.11 -- with the readings before the lock
        # gone the nearest one left was the lock's own, and a shift 528 rpm low read as clean)
        lo, hi = bisect.bisect_left(t, t[a] - HOLD_S), bisect.bisect_right(t, lock + HOLD_S)
        if max(q - p for p, q in zip(t[lo:hi], t[lo + 1:hi])) > WHOLE_S:
            out.append({"t": lock, "from": g0, "to": g1, "grade": None})
            continue

        def miss(before):
            i = bisect.bisect_left(t, lock - before)
            return rows[i][1] - kmh(t[i]) * RATIOS[g1] if t[a] < t[i] < lock else None
        at = miss(min(BEFORE_S, 0.6 * (lock - t[a])))
        if at is None:
            continue
        around = [m for m in (miss(x / 100.0) for x in range(int(RANGE_S[1] * 100), int(RANGE_S[0] * 100) + 1, 5))
                  if m is not None] or [at]
        gap = rows[a:b + 1]
        grade = "CLEAN" if abs(at) <= CLEAN else "FAIR" if abs(at) <= FAIR else "LOW" if at < 0 else "HIGH"
        out.append({"t": lock, "from": g0, "to": g1, "kmh": kmh(lock), "want": kmh(lock) * RATIOS[g1],
                    "miss": at, "low": min(around), "high": max(around),
                    "blip": max(r[2] for r in gap) - floor >= BLIP,
                    "rose": max(r[1] for r in gap) - min(r[1] for r in gap[:max(1, len(gap) // 2)]),
                    "took": lock - t[a], "grade": grade})
    return out


def report(path, out=sys.stdout, each=False, lang="en"):
    w = WORDS[lang]
    every = shifts(tipinscan.read(path))
    got = [s for s in every if s["grade"]]
    down = [s for s in got if s["to"] < s["from"]]
    up = [s for s in got if s["to"] > s["from"]]
    print(f"{os.path.basename(path)}: the shifts, the engine speed as the clutch came back against what the new "
          f"gear wanted ({len(down)} down, {len(up)} up; gears 2 to 5, from {SLOW:.0f} km/h)", file=out)
    if down:
        n = {k: sum(1 for s in down if s["grade"] == k) for k in w}
        print("  down: " + ", ".join(f"{n[k]} {w[k]}" for k in w if n[k])
              + f"; the miss's median {statistics.median(s['miss'] for s in down):+.0f} rpm, "
              f"{sum(1 for s in down if s['blip'])} of {len(down)} with the accelerator touched; "
              f"{statistics.median(s['took'] for s in down):.1f} s a shift", file=out)
        for s in down:
            print(f"    {s['t']:7.1f} s  {s['from']} > {s['to']}  {s['kmh']:5.1f} km/h  wants {s['want']:5.0f} rpm  "
                  f"{s['miss']:+5.0f} ({s['low']:+.0f} to {s['high']:+.0f})  "
                  f"{'blip' if s['blip'] else 'none'} {s['rose']:+5.0f}  {s['took']:.1f} s  {w[s['grade']]}", file=out)
    if up:
        print(f"  up: the miss's median {statistics.median(s['miss'] for s in up):+.0f} rpm "
              f"(over nought: the clutch back before the engine had fallen), within {CLEAN:.0f} rpm "
              f"{sum(1 for s in up if abs(s['miss']) <= CLEAN)} of {len(up)}; "
              f"{statistics.median(s['took'] for s in up):.1f} s a shift", file=out)
        if each:
            for s in up:
                print(f"    {s['t']:7.1f} s  {s['from']} > {s['to']}  {s['kmh']:5.1f} km/h  wants {s['want']:5.0f} rpm  "
                      f"{s['miss']:+5.0f} ({s['low']:+.0f} to {s['high']:+.0f})  {s['took']:.1f} s", file=out)
    if len(every) > len(got):
        print(f"  {len(every) - len(got)} shifts not graded: frames missing round them (at "
              + ", ".join(f"{s['t']:.0f}" for s in every if not s["grade"]) + " s)", file=out)
    return got


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", nargs="+")
    ap.add_argument("--each", action="store_true", help="every upshift too")
    ap.add_argument("--lang", choices=("en", "cs"), default="en", help="the grades' words")
    a = ap.parse_args(argv)
    for path in a.capture:
        report(path, each=a.each, lang=a.lang)
    return 0


if __name__ == "__main__":
    sys.exit(main())
