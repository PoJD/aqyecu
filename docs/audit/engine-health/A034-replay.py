#!/usr/bin/env python3
"""A034. Independent replay of the three Z1 logs and the saved torque fits.

Run from the root with python3 -I. The default uses the standard library.
The optional --live check also needs the project's canfuel checkout.
All clocks are integer milliseconds from the first stamped frame.
"""

import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
import json
from math import tanh
from pathlib import Path


FIXTURES = Path("test/fixtures")
FILES = {162: "162_tel9r18spark15_z1.txt", 163: "163_tel9r18idle2_z1.txt",
         164: "164_tel9r18spark3_z1.txt"}
RATIO = {2: 76.2, 3: 49.55, 4: 37.7, 5: 30.66}  # lab/road.py
IAT = 15.0


def frames(capture, ids):
    previous = None
    clock = 0
    with (FIXTURES / FILES[capture]).open("rb") as stream:
        for i, line in enumerate(stream, 1):
            if line.startswith(b"#") or not line.strip():
                continue
            line = line.rstrip()
            if line[:1] != b"t" or len(line) != 9 + 2 * int(line[4:5], 16):
                raise ValueError((capture, i))
            stamp = int(line[-4:], 16)
            if previous is not None:
                clock += (stamp - previous) % 60001  # USBtin, including tick 60000
            previous = stamp
            if line[1:4] in ids:
                yield clock, line[1:4], bytes.fromhex(line[5:-4].decode("ascii"))


def word(d, i):
    return d[i] + 256 * d[i + 1]


def rises(capture):
    """Use raw per-cylinder steps. Apply the project's retrospective rules.

    This is a comparison on intact logs. A missing lookback should stay
    unknown in a new reader even though the reference allows it.
    """
    retard = [[] for _ in range(4)]
    loads, lt, rt, engine = [], [], [], []
    for t, ident, d in frames(capture, (b"280", b"6B5", b"6B6")):
        if ident == b"280":
            rt.append(t)
            engine.append((word(d, 2) / 4, d[5]))
        elif ident == b"6B5":
            retard[d[0] & 3].append((t, d[4]))
        elif d[0] >> 4 == 0:
            loads.append(min(255, word(d, 1) // 100))
            lt.append(t)
    events = []
    for c, s in enumerate(retard, 1):
        for i, (t, value) in enumerate(s):
            if not i or value <= s[i-1][1]:
                continue
            t0, prev = s[i-1]
            step = value - prev
            history = loads[bisect_left(lt, t - 400):bisect_right(lt, t)]
            if not history:
                raise ValueError(("missing load at rise", capture, t))
            sizes = (4, 6, 8, 12) if t - t0 >= 120 else (4, 6)
            new = step <= 6 if prev else step in sizes and min(history) >= 50
            for j in range(i + 1, len(s)):
                when, after = s[j]
                if when >= t + 1000:
                    break
                if after != value:
                    if after == value - 1:
                        new = False
                    break
            rpm, plate = engine[bisect_left(rt, t)]
            label = ("full" if plate >= 205 else "part") if new else "restore"
            events.append((t, c, prev, value, rpm, plate, label))
    print(f"\n{capture} raw retard rises, first 0x280 at or after each event")
    for t, c, prev, value, rpm, plate, label in sorted(events):
        print(f"{t/1000:9.3f} C{c} {prev:2d} -> {value:2d} steps, "
              f"{rpm:7.2f} rpm, b5 {plate:3d}, {label}")
    totals = [tuple(sum(col == c and (tag == kind or kind == "all")
                        for _, col, *rest, tag in events) for c in range(1, 5))
              for kind in ("all", "full", "part", "restore")]
    print("rises, likely full, likely part, likely restore", totals)
    return totals


@dataclass
class Row:
    time: int
    rpm: float
    plate: int
    factors: tuple
    fuel: int | None = None
    phase: int | None = None


def idle_rows():
    fac = [0] * 4
    row = None
    for t, ident, d in frames(163, (b"280", b"480", b"6B4", b"6B5")):
        if ident == b"280":
            if row is not None:
                yield row
            row = Row(t, word(d, 2) / 4, d[5], tuple(fac))
        elif ident == b"6B5":
            fac[d[0] & 3] = d[7]
            if row is not None:
                row.factors = tuple(fac)
        elif row is not None:
            if ident == b"480":
                row.fuel = word(d, 2) & 32767
            else:
                row.phase = (d[0] >> 4) & 3
    if row is not None:
        yield row


def idle():
    """Count complete 0,1,2,3 sequences. Do not equate phase with cylinder."""
    groups = defaultdict(list)
    rows = list(idle_rows())
    selected = []
    since = 0
    for p, r in zip(rows, rows[1:]):
        if (abs(r.rpm - 800) > 50 or r.plate != 35 or r.time - p.time > 16
                or None in (p.phase, p.fuel, r.phase, r.fuel)
                or p.factors != r.factors or not all(124 <= f <= 140 for f in r.factors)):
            selected = []
            since = r.time
            continue
        change = (r.fuel - p.fuel) & 32767
        if not change or r.time - since < 150:
            continue
        if not 7 <= change <= 14:
            selected = []
            continue
        if selected and (not 24 <= r.time - selected[-1][0] <= 51 or r.phase != len(selected)):
            selected = []
        if r.phase == 0 or selected:
            selected.append((r.time, change))
        if len(selected) == 4:
            groups[r.factors].append(selected)
            selected = []
    print("\n163 idle, factors C1..4, means by counter phase 0..3, max/min - 1")
    for fac, seq in sorted(groups.items(), key=lambda p: -len(p[1])):
        means = [sum(x[k][1] for x in seq) / len(seq) for k in range(4)]
        print(f"{fac} {len(seq)} sequences, {seq[0][0][0]/1000:.3f} to "
              f"{seq[-1][-1][0]/1000:.3f} s, {[round(v,5) for v in means]}, "
              f"spread {100*(max(means)/min(means)-1):.4f}% vs "
              f"{100*(max(fac)/min(fac)-1):.4f}% in the factors")
    return groups


def gears():
    data = json.loads(Path("lab/pull-net.json").read_text(encoding="utf-8"))
    q, net = data["curve"], data["net"]
    knots = q["knots"]

    def curve(rpm):
        j = bisect_right(knots, rpm) - 1
        a = (rpm - knots[j]) / (knots[j+1] - knots[j])
        return (q["w"][j] * (1-a) + q["w"][j+1] * a
                + q["w"][-1] * (IAT - q["intake0"]))

    def network(rpm):
        x = [(min(hi, max(lo, v)) - mean) / sd
             for v, lo, hi, mean, sd in zip((rpm, IAT), net["low"], net["high"],
                                             net["x_mean"], net["x_spread"])]
        for layer, (weights, bias) in enumerate(zip(net["W"], net["b"])):
            x = [b + sum(a*v for a, v in zip(row, x)) for row, b in zip(weights, bias)]
            if layer == 0:
                x = [tanh(v) for v in x]
        return x[0] * net["y_spread"][0] + net["y_mean"][0]

    print(f"\nSame-speed force comparison at intake {IAT:g} C")
    for gear in (2, 3, 4):
        ratio = RATIO[gear+1] / RATIO[gear]
        for torque in (curve, network):
            def gain(n):
                return ratio * torque(n * ratio) / torque(n) - 1

            # Comparisons entirely within both models' speed ranges.
            a, b = 4500, 6350
            edges = [n for n in range(a, b, 5) if gain(n) <= 0 < gain(n+5)]
            if len(edges) != 1:
                raise ValueError((gear, torque.__name__, edges))
            lo, hi = edges[0], edges[0] + 5
            for _ in range(22):
                mid = (lo + hi) / 2
                if gain(mid) > 0:
                    hi = mid
                else:
                    lo = mid
            print(f"{gear} -> {gear+1} {torque.__name__:7s} crossing {hi:.2f} rpm, "
                  f"5200 -> {5200*ratio:.1f} {gain(5200):+.2%}, "
                  f"5800 -> {5800*ratio:.1f} {gain(5800):+.2%}")
    print(f"4 -> 3 at 60 km/h, {60*RATIO[4]:.0f} -> {60*RATIO[3]:.0f} rpm")


def live_counts(capture):
    """Run the actual live page state on all frames without starting a server."""
    import sys

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path("tools").resolve()))
    import livepage
    import canlog

    state = livepage.State()
    prev, t = None, 0
    with (FIXTURES / FILES[capture]).open(encoding="ascii") as stream:
        for line in stream:
            f = canlog.parse_line(line)
            if f is None:
                continue
            if prev is not None:
                t += (f.ts_ms - prev) % 60001
            prev = f.ts_ms
            state.feed(f, t / 1000)
    counts = tuple(state.snapshot(t / 1000)["knocks_drive"])
    print("livepage.State", capture, state.frames, "frames, knocks_drive", counts)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="also check livepage.State with canfuel")
    args = parser.parse_args()
    for capture in (162, 164):
        totals = rises(capture)
        if args.live and live_counts(capture) != totals[0]:
            raise ValueError(f"{capture} live count has changed from the raw rise count")
    idle()
    gears()


if __name__ == "__main__":
    main()
