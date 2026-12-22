"""Offline R03. Run at pinned aqyecu root, pinned canfuel alongside."""
from bisect import bisect_left
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean
import sys

root = Path.cwd()
sys.path[:0] = [str(root.parent / 'canfuel/tools'), str(root / 'tools')]
import canlog
import idledips  # load sibling before aqyecu inserts its tools
import cylscan
import swellscan

work = Path(__file__).resolve().parents[1]
specs = json.loads((work / 'MANIFEST.json').read_text())['captures']
with open('docs/engine-health/captures.csv', newline='') as f:
    register = {int(r['cap']): r for r in csv.DictReader(f)}


def read(n):
    spec = specs[str(n)]
    path = Path(spec['path'])
    blob = hashlib.sha1(f'blob {path.stat().st_size}\0'.encode())
    prev = None
    t = 0
    frames, statuses, gate, air, loop, gaps = [], [], [], [], [], []
    with path.open('rb') as f:
        blob.update(next(f))
        for line in f:
            blob.update(line)
            assert len(line) == 26 and line[4] == 56
            stamp = int(line[21:25], 16)
            dt = (stamp-prev) % 60001 if prev is not None else 0
            prev = stamp
            if dt > 100:
                gaps.append((t, t+dt))
            t += dt
            k = int(line[1:4], 16)
            if frames and k not in (0x280, 0x288, 0x1A0, 0x420, 0x480, 0x6B0, 0x6B1, 0x6B2):
                continue
            d = bytes.fromhex(line[5:21].decode())
            if k == 0x6B2:
                crc = 0
                for b in d:
                    crc ^= b
                    for _ in range(8):
                        crc = (crc << 1 ^ (7 if crc & 128 else 0)) & 255
                assert not crc and d[0] >> 4 == 6
                statuses.append((t, (d[1], d[0] & 15, *d[2:6])))
            if k == 0x6B0 and d[0] % 4 == 0:
                gate.append((t, d[5] >> 6, d[6]))
            if k == 0x6B1 and d[0] % 8 == 1:
                air.append((t, 1.5*((d[4] >> 1)-32)))
            if k == 0x6B1 and d[0] % 8 == 3:
                loop.append((t, bool(d[5] & 4)))
            if not frames or k < 0x6B0:
                frames.append(canlog.Frame(t, k, d))
    assert blob.hexdigest() == spec['blob']
    cap = swellscan.Capture(str(path), frames, unnamed=True)
    windows = []
    counts = Counter()
    for run, rows in swellscan.stops(cap):
        for i, r in enumerate(rows):
            if r is None or not r['named']:
                counts['unread'] += 1
                continue
            if not (r['oil'] >= 90 and r['ac'] < .05):
                counts['thermal_ac'] += 1
                continue
            lo = round(1000*run.T[1]) + i*30000
            hi = lo+30000
            assert not any(a < hi and b > lo for a,b in gaps)

            def inside(data):
                return data[bisect_left(data, (lo,)):bisect_left(data, (hi,))]

            s, g, a, l = map(inside, (statuses, gate, air, loop))
            assert g and a and l and (s or n == 97)
            _, denom = cylscan.weak(run, *run.span(r['t'], r['t']+30))
            times = [lo] + [t for t,_ in s] + [hi]
            windows.append(dict(lo=lo, age=i, oil=r['oil'], cool=r['cool'], rpm=r['rpm'],
                                air=mean(x for _,x in a), load=mean(x for _,_,x in g),
                                d3=r['d3'], contrast=r['d2']-r['d3'], high=r['high'],
                                weak=r['w3'], denom=denom[3], statuses=len(s),
                                states=sorted(set(x for _,x in s)),
                                gap=max(y-x for x,y in zip(times,times[1:])),
                                inactive=sum(x != 1 for _,x,_ in g),
                                opened=sum(not x for _,x in l)))
    if n != 97:
        for r in windows:
            assert all(x[0] == (2 if n <= 101 else 3 if n <= 103 else 6)
                       and x[1] in (4, 5, 6) for x in r['states'])
    assert len(windows) == (2*float(register[n]['idle_min']) if n in register else 0)
    main = longest(windows) if windows else []
    drift = [round(mean(r['contrast'] for r in main[i:i+10]), 3)
             for i in (10, 40) if len(main) >= i+10]
    print(json.dumps(dict(n=n, excluded=counts, windows=windows, drift=drift,
                          bins=len(windows), main=len(main),
                          main_d3=round(mean(r['d3'] for r in main), 3) if main else None),
                     allow_nan=False), flush=True)
    return windows


def longest(rows):
    runs = []
    for r in rows:
        if not runs or runs[-1][-1]['lo'] + 30000 != r['lo']:
            runs.append([])
        runs[-1].append(r)
    return max(runs, key=len)


def compare(data, ids, air=5, load=3):
    """Match by zero-based 30 s run index, excluding entry and any mixed bin."""
    limits = dict(oil=3, cool=4, air=air, rpm=15, load=load)
    runs = [longest(data[n]) for n in ids]
    matched = []
    for group in zip(*runs):
        if not group[0]['age']:
            continue
        assert len({r['age'] for r in group}) == 1
        if any(r['inactive'] or r['opened'] or len(r['states']) != 1 for r in group):
            continue
        if len({tuple(r['states'][0][2:]) for r in group}) != 1:
            continue
        if any(max(r[k] for r in group)-min(r[k] for r in group) > v
               for k, v in limits.items()):
            continue
        matched.append(group)
    results = {}
    for n, rows in zip(ids, zip(*matched)):
        avg = {k: round(mean(r[k] for r in rows), 3) for k in (*limits, 'd3', 'contrast')}
        results[n] = dict(avg=avg, weak=sum(r['weak'] for r in rows),
                          denom=sum(r['denom'] for r in rows),
                          reports=sum(r['statuses'] for r in rows),
                          gap=max(r['gap'] for r in rows),
                          dense=sum(r['gap'] <= 240 for r in rows),
                          high=round(longest(data[n])[0]['high'], 1))
    print(json.dumps(dict(ids=ids, limits=limits, bins=[g[0]['age'] for g in matched],
                          results=results)))


def comparisons(data):
    ids = (101,103,107)
    compare(data, ids)
    compare(data, ids, load=2)
    compare(data, ids, air=3)
    compare(data, (103,107), air=3, load=2)
    compare(data, (101,103,109))
    compare(data, (101,103,114))
    compare(data, (100,113))


if __name__ == '__main__':
    data = {n: read(n) for n in [*range(97, 110), 113, 114]}
    comparisons(data)
