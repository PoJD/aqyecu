#!/usr/bin/env python3
"""A034. Offline only. Read the owner's original, reconstruct R18 in memory.

Use python3 -IB from the repository root. No serial port, disk image output,
owner side file or converter. The full ECU runs with synthetic inputs.
"""

import argparse
import bisect
from collections import Counter
from functools import lru_cache
import hashlib
import math
import os
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("ecu").resolve()))
import m59ecu
import m59img
import m59tune
import sparkmap

RECIPE = ("cylh-adv8-swing6-jump8-throttle-gate-wot8-air2-target2-closed-cut-"
          "cap-tooth-early-vent-warm-light-hold-each3-idleair-tel9")
R18 = "b45f7c414c3bcd46d2f6077bb7c04fc27dbf575d17a7d6bf537cb50cc52f53c7"
FLAT = (128,) * 4
OBS = (129, 131, 132, 132)
CASES = [(30, FLAT), (30, (132,) * 4), (30, OBS), (30, OBS[::-1]), (34, FLAT)]


def run_case(image, orig, load, factors):
    # Sensor conventions and MAF inverse from preflash.meter and engine.
    curve = [v - 1600 for v in struct.unpack_from("<256H", orig, 0x7D1C)]

    def air(e):
        flow = 0.00337 * e.rpm * load
        j = min(254, max(0, bisect.bisect_right(curve, flow) - 1))
        part = (flow - curve[j]) / max(1, curve[j + 1] - curve[j])
        return max(0, min(1023, int(4 * (j + part) + 2)))

    warm = {0: air, (4, 5): 100, (0, 2): 400, (0, 4): 870, (0, 1): 100, 7: 60}
    e = m59ecu.Ecu(image, analog=warm)
    e.power()
    e.run(0.5)
    e.key()
    e.crank(800)
    e.run(1.2)
    for slot, c in enumerate((1, 3, 4, 2)):
        e.hold(0x048A + slot, factors[c - 1])
    # Keep the 16 cycle bins aligned to the same simulated clock across cases.
    e.run(0.6)
    before = e.cpu.rw(0x0404), e.cpu.rw(0xCE24), e.cpu.rw(0xCE28)
    e.run(2.4)
    after = e.cpu.rw(0x0404), e.cpu.rw(0xCE24), e.cpu.rw(0xCE28)
    if e.resets or [e.m[0x048A + j] for j in (0, 3, 1, 2)] != list(factors):
        raise ValueError("reset or lost factor hold")
    trace = [(t, int.from_bytes(b[2:4], "little") & 32767)
             for t, ident, b in e.sent if ident == 0x480]
    bins = {}
    rejected = []
    for k in range(16):
        lo, hi = 2.3 + k * 0.15, 2.3 + (k + 1) * 0.15
        pulses = sorted((c, w) for t, c, w, _ in e.opened if lo <= t < hi)
        first = [v for t, v in trace if t < lo][-1]
        readings = [first] + [v for t, v in trace if lo <= t < hi]
        deltas = [(b-a) & 32767 for a, b in zip(readings, readings[1:]) if b != a]
        ids = [c for c, _ in pulses]
        if ids != [1, 2, 3, 4] or len(deltas) != 4:
            rejected.append((k, ids, len(deltas)))
        else:
            bins[k] = [w for c, w in pulses], sum(deltas)
    print(f"load {load}, factors {factors}, (0404, CE24, CE28) {before} -> {after}, "
          f"rejected (bin, cylinders, changes) {rejected}", flush=True)
    return bins


def compare_fuel(image, orig, cases):
    runs = [run_case(image, orig, *case) for case in cases]
    common = sorted(set.intersection(*(set(bins) for bins in runs)))
    if not common:
        raise ValueError("no matched cycles")
    print("complete cycles in common", common)
    totals = []
    for case, bins in zip(cases, runs):
        widths = [sum(bins[k][0][i] for k in common) for i in range(4)]
        fuel = sum(bins[k][1] for k in common)
        totals.append((sum(widths), fuel))
        print(case, "pulse counts", widths, "sum", sum(widths), "0x480 delta", fuel)
    a, b = totals[:2]
    print(f"uniform factor change, pulse sum {100*(b[0]/a[0]-1):+.3f}%, "
          f"counter {b[1]-a[1]:+d} counts", flush=True)


def compare_maps(orig, img):
    """C81. Compare project lookups on a grid, holding cylinder terms equal."""
    rows = sparkmap.grid(img)
    cells = [0] * m59tune.CELLS
    cells[1:4] = [-2, -1, -1]
    edits = m59tune.fold_spark(rows, sparkmap.grid(orig), cells)
    trial = [list(row) for row in rows]
    for rpm, changes in edits.items():
        for load, (_, value) in changes.items():
            trial[sparkmap.RPM.index(int(rpm))][sparkmap.LOAD.index(int(load))] = value

    def value(grid, rpm, load):
        return math.floor(sparkmap.lookup(grid, rpm, load) + 1e-9)

    @lru_cache(maxsize=None)
    def test(rpm, a6):
        base = value(rows, rpm, a6)
        dynamic = m59tune.spark_step(cells, rpm // 40, a6)
        baked = value(trial, rpm, a6) - base
        return dynamic, baked

    def sweep(speeds, loads):
        hist = {}
        examples = {}
        for rpm in speeds:
            for a6 in loads:
                live, folded = test(rpm, a6)
                d = folded - live
                hist[d] = hist.get(d, 0) + 1
                examples.setdefault(d, (rpm, a6, live, folded))
        print(f"{sum(hist.values())} points, folded minus runtime in steps {sorted(hist.items())}")
        print("first examples (rpm, A6, runtime, folded)", examples)
        return hist

    print("C81, main map cells affected", sum(map(len, edits.values())))
    sweep(sparkmap.RPM, sparkmap.LOAD)
    sweep(range(3000, 6201, 40), range(110, 151))
    for rpm in (3600, 4000, 4600, 5000):
        print(rpm, [(load, *test(rpm, load)) for load in (110, 120, 124, 130, 138, 140)])

    # Log support, not a reconstruction of A4. One b7 observation per page 0.
    # Require the preceding 0x280, its matching burst and the entire 2 x 3
    # neighbourhood to support the same live AND folded terms.
    import runpy
    replay = runpy.run_path(str(Path(__file__).with_name("A034-replay.py")))
    for drive in (162, 164):
        burst = engine = None
        seen = 0
        counts, examples = Counter(), {}
        near, witness = Counter(), {}
        for t, ident, d in replay["frames"](drive, (b"280", b"6B4", b"6B6")):
            if ident == b"280":
                engine = t, replay["word"](d, 2) / 4, d[5]
                burst = None
            elif ident == b"6B4":
                burst = d[0] & 15
            elif (d[0] < 16 and burst == d[0] and engine and t - engine[0] <= 12
                  and engine[2] >= 205):
                a6 = replay["word"](d, 1) // 100
                rpm = engine[1]
                observed = int.from_bytes(d[7:8], "little", signed=True)
                if not (3800 <= rpm < 5900 and 111 <= a6 <= 149) or observed == 64:
                    continue
                seen += 1
                low = int(rpm // 40) * 40
                n = low + 40 * int(rpm - low >= 20)
                current, candidate = test(n, a6)
                if current == observed:
                    near[candidate-current] += 1
                    witness.setdefault(candidate-current, (t/1000, rpm, a6, observed, candidate))
                pairs = {test(n, v) for n in (low, low + 40) for v in (a6-1, a6, a6+1)}
                if len(pairs) == 1:
                    live, baked = pairs.pop()
                    if live == observed:
                        counts[baked-live] += 1
                        examples.setdefault(baked-live, (t/1000, rpm, a6, observed, baked))
        print(f"{drive} nearest 40 rpm, matching b7 {sorted(near.items())}, examples {witness}")
        print(f"{drive} qualifying pages {seen}, consistent neighbourhoods {sorted(counts.items())}")
        print("first examples (seconds, rpm, A6, b7, folded)", examples)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("--maps-only", action="store_true")
    args = parser.parse_args()
    if os.environ.get("M59_DESK_EXTRAS") or m59ecu.extras():
        raise SystemExit("Use the public emulator defaults for this comparison")
    orig = args.original.read_bytes()
    if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        raise SystemExit("Expected the AQY original used by m59img")
    img = m59img.shaped(orig, RECIPE)[0]
    if hashlib.sha256(img).hexdigest() != R18:
        raise SystemExit("R18 does not match the reviewed release")
    print("R18 matches", R18, flush=True)
    compare_maps(orig, img)
    if not args.maps_only:
        for label, image, cases in (("Stock", orig, CASES[:2]), ("R18", img, CASES)):
            print(label, flush=True)
            compare_fuel(image, orig, cases)


if __name__ == "__main__":
    main()
