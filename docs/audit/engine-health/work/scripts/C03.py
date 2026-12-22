"""Offline C14 scope and drift checks. Run with python3 -IB from pinned aqyecu."""
import cmath
import csv
from itertools import pairwise
import json
from math import degrees, radians
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from C02 import score, bins, aggregate, C, PLAN, GRID, CAP, marker, read, cylscan
from probecyl import Phase, ripple

GAIN = cmath.rect(4.5, radians(66))  # historical mV/step


def signals(n):
    front, statuses = [], []
    t, prev = 0, None
    with open(CAP[str(n)]['path'], 'rb') as f:
        next(f)
        for line in f:
            stamp = int(line[21:25], 16)
            if prev is not None:
                t += (stamp-prev) % 60001
            prev = stamp
            if line[1:4] == b'6B0' and int(line[5:7], 16) % 4 == 2:
                front.append((t/1000, .005*(int(line[19:21], 16)-38)))
            if line[1:4] == b'6B2':
                s = marker(line[5:21], t, PLAN[n])
                statuses.append((t/1000, s['matches_temp'] and s['matches_four']))
    return front, statuses


def rises(rows):
    assert all(y[c]-x[c] <= 1 for x, y in pairwise(rows) for c in C)
    return [sum(y[c] > x[c] for x, y in pairwise(rows)) for c in C]


def polar(z):
    return [abs(z), degrees(cmath.phase(z))]


def xy(z):
    return [z.real, z.imag]


def audit(n, ledger):
    grid = bins(n, ledger)
    rpm, gate, cells, _ = read(n)
    front, status = signals(n)
    run, = [r for r in cylscan.idle_runs({'e': rpm})
            if abs(r.T[1]*1000-GRID[n][0]) < .001]
    a, b = run.T[1], run.T[-1]
    # Replicate register interval per cylfuel.py:558–585 and held_spans.
    lo = max(a, status[0][0])
    hi = min([t for t, ok in status if not ok and a < t < b] + [b])
    held = [t for t, ok in status if ok and t <= hi]
    assert held[0] <= lo and max(y-x for x, y in pairwise(held+[hi])) <= 5
    span = (1, len(run)) if (a, b) == (lo, hi) else run.span(lo, hi)
    d = cylscan.deviation(run, *span)
    weak, sizes = cylscan.weak(run, *span)
    independent = score(run, range(*span))
    assert all(abs(d[c]-independent['d'][c-1]) < 1e-8 for c in C)
    assert min(sizes.values()) == int(ledger['n'])
    assert all(abs(d[c]-float(ledger[f'd{c}'])) <= .0051 and
               weak[c] == int(ledger[f'w{c}']) for c in C)

    def group(i, j):
        g = aggregate([grid[k] for k in range(i, j+1)])
        g['per_min'] = sum(g['ecu'])*2/g['bins']
        g['per_1000'] = sum(g['ecu'])*1000/sum(g['size'])
        return g

    phase = Phase(run)
    probe = {}
    for key, x, y in [('whole', a, b), ('settled', a+120, b),
                      ('after5', a+300, b), ('common', a+120, a+600)] + [
                          (str(k), a+120*k, a+120*(k+1)) for k in range(1, 5)]:
        r, _, count = ripple(phase, front, x, y)
        probe[key] = dict(pairs=count, mv_deg=polar(1000*r), steps=xy(1000*r/GAIN))
    def max_dev(k):
        pieces = [probe[str(i)]['steps'] for i in range(1, k+1)]
        return max(abs(v-fmean(axis)) for axis in zip(*pieces) for v in axis)

    common = group(5, 20)
    early, late = group(5, 12), group(13, 20)
    cell_stop = [p for p in cells if lo <= p[0]/1000 < hi]
    flags = [act and band for t, act, band, _ in gate if lo <= t/1000 < hi]
    print(json.dumps(dict(cap=n, stability=[max_dev(2), max_dev(4)],
          first=cells[0][1:], capture=rises(cells),
          held_s=[lo, hi], held_cells=rises(cell_stop), held_samples=len(cell_stop),
          gate=[sum(flags), len(flags)], d=d, weak=weak, sizes=sizes,
          grid=group(1, len(grid)), common=common, early=early, late=late,
          half_shift=[v-u for u, v in zip(early['d'], late['d'])], probe=probe)))
    return grid[5]['epoch'], probe


def main():
    with open('docs/engine-health/cylinder-fuel.csv', newline='') as f:
        ledger = {int(r['cap']): r for r in csv.DictReader(f) if r['cap'] in set(map(str, GRID))}
    runs = {n: audit(n, ledger[n]) for n in GRID}
    for key in ('whole', 'settled', 'after5', 'common'):
        z = {n: complex(*p[key]['steps']) for n, (_, p) in runs.items()}
        for name, fraction in [('first', 0), ('mean', .5), ('last', 1), ('linear', None)]:
            v = {}
            for n in range(110, 114):
                f = fraction if fraction is not None else (
                    (runs[n][0]-runs[109][0])/(runs[114][0]-runs[109][0]))
                v[n] = z[n] - z[109] - f*(z[114]-z[109])
            print(json.dumps(dict(scope=key, ref=name, B_shift=xy(z[114]-z[109]),
                  steps={n: xy(x) for n, x in v.items()},
                  mv_deg={n: polar(x*GAIN) for n, x in v.items()},
                  separation=degrees(cmath.phase(v[110]/v[111])))))


if __name__ == '__main__':
    main()
