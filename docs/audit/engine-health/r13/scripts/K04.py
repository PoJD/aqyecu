"""Offline challenges. Use the same readers and inputs as K02 and K03."""
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product
from statistics import mean
from sys import argv

import abtest
import busframes
import canlog
import ecuframe as e
import knockbus as kb
import tipinscan as tip


def challenge(path):
    frames = canlog.parse_file(path)
    rows, _, second = e.read_both(path, frames)
    centres = busframes.own_four(second)
    print(path, centres)
    centre, = centres
    own = tuple(centre[i] for i in (0, 2, 3, 1))
    statuses = [s for _, s in e.fuel_status(path, frames) if s["whole"]]
    rel, = set(s["release"] for s in statuses)
    actual = {tuple(s["bytes"]) for s in statuses}
    print(rel, Counter(s["source"] for s in statuses), len(actual))
    reach = {12: 4, 13: 6}[rel]
    legal = {f for f in product(*(range(max(124, x-reach), min(140, x+reach)+1)
                                  for x in own)) if sum(f) == 528}

    def code(f):
        return tuple(max(-4, min(4, x-y)) for x, y in zip(f, own))
    mult = Counter(map(code, legal))
    print("outside", len(actual-legal), "ambiguous", sum(mult[code(f)] > 1 for f in actual),
          "distinct codes", len(set(map(code, actual))), "max possible", max(mult.values()))
    print("settings", sorted(set((s["runs"], s["setting"]) for _, s in busframes.trials(second, heard=True))))
    if "drive" not in path:
        ps, _, _ = abtest.pairs_of(path, frames=frames)
        for reverse in [False, True]:
            vals = [p["got"]["steps"] for p in ps if "steps" in p["got"]
                    and (p["blocks"][0] > p["blocks"][1]) == reverse]
            a, b = zip(*vals)
            print("B first", reverse, len(vals), "step %", round(100*(mean(b)/mean(a)-1), 3))
        return
    drive = kb.Drive(tip.read(path, frames))
    air = e.series(second, "intake")
    times = [t for t, _ in air]
    hits = Counter(bisect_left(drive.t, t) for t, _, _, kind in e.knocks(rows) if kind == "knock")
    held = pull = 0
    seconds, rises = Counter(), Counter()
    cells = defaultdict(Counter)
    for i, r in enumerate(drive.rows[1:], 1):
        held = held+1 if r[2] >= kb.PULL_THROTTLE else 0
        pull += held == 1
        dt = r[0]-drive.t[i-1]
        if held <= kb.HOLD_FRAMES or not 0 < dt <= .1 or not 5300 <= r[1] < 5900:
            continue
        j = min(bisect_left(times, r[0]), len(times)-1)
        if e.m59tel.scaled2("intake", air[j][1]) >= 12:
            continue
        seconds[pull] += dt
        rises[pull] += hits[i]
        cell = (kb.gear_of(r[1], r[7]), int(drive.since[i]//5), int(r[5]//5))
        cells[cell]["s"] += dt
        cells[cell]["n"] += hits[i]
    print("cold upper pulls", [(p, round(s, 3), rises[p]) for p, s in seconds.items()])
    return cells


drives = [d for path in argv[1:] if (d := challenge(path)) is not None]
if len(drives) == 2:
    common = set(drives[0]) & set(drives[1])
    for d in drives:
        print("common gear, elapsed 5s, b7 5 counts", len(common),
              sum(d[k]["n"] for k in common), round(sum(d[k]["s"] for k in common), 3))
