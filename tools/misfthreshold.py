#!/usr/bin/env python3
"""The roughness at which the ECU counts a misfire, from its own frame.

Asked by the owner at the car, 21/12/2026 (`docs/proposals.md`, was F4):
do the ECU's misfire counts follow the roughness it sends, and is there a
value of roughness above which it counts one? The frame 0x6B0 carries
both (`ecu/m59tel.py`, `LAYOUT`): each cylinder's last roughness (202,
signed, 256 to one unit of the threshold map; pages 0 and 1, every 40
ms), the batch that steps with every evaluation of the four (page 0's
status, once in 720 deg), the load A6 and whether detection is counting
at all (014.4), and the four counts (page 3).

**What the code says** (`ecu/README.md`, *Misfire detection*): a
cylinder is counted when its roughness passes the map of slot `0x009A`
on engine speed and load (at 800 rpm 4 / 5 / 9 / 18 ... at A6 24 / 36 /
52 / 68 ...), plus the coolant's term (nothing warm), never under the
coarse curve while the crank wheel's band is unlearnt, and only with
detection counting (the load gate, the speed window). This tool reads
the same from the other side: every evaluation the adapter caught, each
cylinder's roughness in whole units (the high byte, what the code
compares), and whether a count of that cylinder followed it.

**How a count is matched**: the counts arrive on page 3, 40 ms apart; a
rise of one between two of them is given to the evaluation of that
cylinder with the largest roughness from `BEFORE_S` before the rise was
seen to `AFTER_S` after it (the evaluation's page 0 may come after the
count's page 3). A rise with no evaluation in that window is *unmatched*
(the adapter lost the frame); a count given to a low evaluation is
most likely one whose own evaluation the adapter lost (on `100` two of
100). A count window's end clears the counts
(1,000 crank revolutions, `CC02`): a fall is a new window, its value the
rises since.

    python misfthreshold.py FILE...        warm and cold (the coolant at
                                           `WARM_C`), by engine speed and
                                           load, pooled
    python misfthreshold.py FILE... --each and each capture on its own

Reads a capture with 0x6B0 (a recipe ending in -tel2 or later); one
capture at a time in memory. Standard library only.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "ecu")]

import canlog  # noqa: E402
import ecuframe  # noqa: E402
import m59tel  # noqa: E402

CYLS = (1, 3, 4, 2)
#: A count seen on page 3 at t is given to an evaluation first seen on
#: page 0 between t - BEFORE_S and t + AFTER_S.
BEFORE_S = 0.16
AFTER_S = 0.05
#: Engine speed bands, rpm: the idle and above.
RPM_BANDS = (1100, 2000, 3500)
#: Load bands, A6.
LOAD_STEP = 8
#: The units shown, the roughness's high byte; lower and higher pooled.
UNIT_LOW, UNIT_HIGH = 2, 12


#: The engine warm from this coolant temperature, deg C: the threshold's
#: coolant term is nothing there (`ecu/README.md`, *Misfire detection*:
#: 55, 33, 17, 6, 2, 0 ... along its axis).
WARM_C = 80.0

Evaluation = collections.namedtuple("Evaluation", "t rough load counting band rpm warm")


def rpm_band(rpm):
    lo = 0
    for hi in RPM_BANDS:
        if rpm < hi:
            return f"{lo}-{hi}"
        lo = hi
    return f"{lo}+"


def coolant(frames, t0_ms):
    """[(t, deg C)] of 0x288's b1 (`replay`'s rule: 0xFF not known)."""
    out = []
    for f in frames:
        if f.can_id == 0x288 and len(f.data) >= 2 and f.data[1] != 0xFF:
            out.append(((f.ts_ms - t0_ms) / 1000.0, f.data[1] * 0.75 - 48.0))
    return out


def evaluations(rows, bursts, clt=()):
    """[Evaluation] in time order: one for each step of page 0's batch, its
    roughness by cylinder in whole units (floor of the signed word / 256,
    what the code compares) -- 1 and 3 from that page, 4 and 2 from the
    page 1 frame after it (10 ms on, the same evaluation unless the batch
    turned between). On a `...-tel9` capture by `ecuframe`'s
    `evaluations_by_batch()`."""
    if ecuframe.busframes.is_new(rows):
        return _evaluations9(rows, bursts, clt)
    p1 = [r for r in rows if r.page == 1]
    p1t = [r.t for r in p1]
    bt = [b[0] for b in bursts]
    ct = [c[0] for c in clt]
    out, last = [], None
    for r in rows:
        if r.page != 0:
            continue
        f = r.fields
        if last is not None and f["batch"] == last:
            continue
        last = f["batch"]
        rough = {1: f["rough1"], 3: f["rough3"]}
        i = bisect.bisect_left(p1t, r.t)
        if i < len(p1) and p1[i].t - r.t < 0.03:
            rough[4], rough[2] = p1[i].fields["rough4"], p1[i].fields["rough2"]
        j = bisect.bisect_right(bt, r.t) - 1
        rpm = bursts[j][1] if j >= 0 else 0
        k = bisect.bisect_right(ct, r.t) - 1
        warm = k >= 0 and clt[k][1] >= WARM_C
        out.append(Evaluation(r.t, {c: int(v // 256) for c, v in rough.items()},
                              f["load"], f["counting"], f["band1"], rpm, warm))
    return out


def _evaluations9(rows, bursts, clt):
    """`evaluations()` of a `...-tel9` capture: the load, whether detection
    counts and band 1 as the frames last said at the evaluation's first."""
    bt = [b[0] for b in bursts]
    ct = [c[0] for c in clt]
    held = {k: ecuframe.series(rows, k) for k in ("load", "counting", "band1")}
    times = {k: [t for t, _ in v] for k, v in held.items()}
    out = []
    for t, _, rough, _ in ecuframe.evaluations_by_batch(rows):
        now = {}
        for k, v in held.items():
            i = bisect.bisect_right(times[k], t) - 1
            now[k] = v[i][1] if i >= 0 else None
        if None in now.values():
            continue
        j = bisect.bisect_right(bt, t) - 1
        k = bisect.bisect_right(ct, t) - 1
        out.append(Evaluation(t, {c: int(v // 256) for c, (_, v) in rough.items()},
                              now["load"], now["counting"], now["band1"],
                              bursts[j][1] if j >= 0 else 0,
                              k >= 0 and clt[k][1] >= WARM_C))
    return out


def rises(rows):
    """[(t, cylinder)]: every count the ECU added, at the frame that first
    showed it; a fall is a new count window (the value since)."""
    out, prev = [], {}
    for r in rows:
        for c in CYLS:
            b = r.fields.get(f"misf{c}")
            if b is None:
                continue
            if c in prev:
                a = prev[c]
                out += [(r.t, c)] * (b - a if b >= a else b)
            prev[c] = b
    return out


def match(evals, counts):
    """({(evaluation index, cylinder)} counted, unmatched rises)."""
    et = [e.t for e in evals]
    counted, unmatched = set(), 0
    for t, c in counts:
        lo = bisect.bisect_left(et, t - BEFORE_S)
        hi = bisect.bisect_right(et, t + AFTER_S)
        cands = [(evals[i].rough[c], i) for i in range(lo, hi)
                 if c in evals[i].rough and (i, c) not in counted]
        if not cands:
            unmatched += 1
            continue
        counted.add((max(cands)[1], c))
    return counted, unmatched


def tally(evals, counted, table=None):
    """{(rpm band, load band, unit): [evaluations, counted]} of the
    evaluations made while counting; and {unit: n} of those made while
    detection was not counting."""
    table = table if table is not None else collections.defaultdict(lambda: [0, 0])
    off = collections.Counter()
    for i, e in enumerate(evals):
        for c, u in e.rough.items():
            u = min(max(u, UNIT_LOW - 1), UNIT_HIGH)
            if not e.counting:
                off[u] += 1
                continue
            k = ("warm" if e.warm else "cold", rpm_band(e.rpm),
                 e.load // LOAD_STEP * LOAD_STEP, u)
            table[k][0] += 1
            table[k][1] += (i, c) in counted
    return table, off


def threshold(cells):
    """The lowest unit counted half the time or more, with every unit
    below it counted under a tenth of the time; None where the cells do
    not show one. `cells` {unit: [n, counted]}."""
    for u in sorted(cells):
        n, k = cells[u]
        if n >= 3 and k / n >= 0.5:
            below = [cells[v] for v in cells if v < u]
            if all(b[1] <= 0.1 * b[0] for b in below):
                return u
            return None
    return None


def read(path):
    frames = canlog.parse_file(path)
    rows, bursts, _ = ecuframe.read_both(path, frames)
    if not any("load" in r.fields for r in rows):
        return None
    t0 = frames[0].ts_ms
    clt = coolant(frames, t0)
    del frames
    evals = evaluations(rows, bursts, clt)
    counts = rises(rows)
    counted, unmatched = match(evals, counts)
    return evals, counts, counted, unmatched


def report(table, off, out=sys.stdout, title="pooled"):
    print(f"  {title}: evaluations while counting, by engine speed and load (A6); "
          f"each unit 'counted / caught'", file=out)
    groups = collections.defaultdict(dict)
    for (w, rb, lb, u), v in table.items():
        groups[(w, rb, lb)][u] = v
    units = range(UNIT_LOW, UNIT_HIGH + 1)
    print("    engine rpm        A6      " + " ".join(
        f"{('<=' if u == UNIT_LOW - 1 else '') + str(u) + ('+' if u == UNIT_HIGH else ''):>9}"
        for u in units) + "   threshold", file=out)
    def key(k):
        return (k[0] != "warm", int(k[1].split("-")[0].rstrip("+")), k[2])
    for g in sorted(groups, key=key):
        cells = groups[g]
        if sum(v[0] for u, v in cells.items() if u >= UNIT_LOW) < 5:
            continue
        th = threshold({u: v for u, v in cells.items() if u >= UNIT_LOW})
        line = " ".join(f"{cells[u][1]:>4}/{cells[u][0]:<4}" if u in cells else f"{'':>9}"
                        for u in units)
        print(f"    {g[0]:<6} {g[1]:<10} {g[2]:>3}-{g[2] + LOAD_STEP - 1:<3} {line}   "
              f"{th if th is not None else '-'}", file=out)
    hi = sum(n for u, n in off.items() if u >= 4)
    print(f"    not counting (014.4 off): {sum(off.values())} cylinder evaluations, "
          f"{hi} of them at 4 units or more -- none counted by the code", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+", metavar="FILE")
    ap.add_argument("--each", action="store_true", help="each capture on its own too")
    a = ap.parse_args(argv)
    pooled = collections.defaultdict(lambda: [0, 0])
    pooled_off = collections.Counter()
    for path in a.files:
        got = read(path)
        name = os.path.basename(path)
        if got is None:
            print(f"{name}: no 0x6B0 -- nothing to read")
            continue
        evals, counts, counted, unmatched = got
        by = collections.Counter(c for _, c in counts)
        print(f"{name}: {len(evals)} evaluations caught, {len(counts)} counts "
              f"(1 {by[1]}, 3 {by[3]}, 4 {by[4]}, 2 {by[2]}), "
              f"{len(counts) - unmatched} matched, {unmatched} with no evaluation caught")
        table, off = tally(evals, counted)
        for k, v in table.items():
            pooled[k][0] += v[0]
            pooled[k][1] += v[1]
        pooled_off.update(off)
        if a.each:
            report(table, off, title=name)
        del evals, counts, counted
    report(pooled, pooled_off)
    return 0


if __name__ == "__main__":
    sys.exit(main())
