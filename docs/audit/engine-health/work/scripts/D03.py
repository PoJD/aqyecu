"""Read only. Run python3 -IB /absolute/path/to/D03.py from pinned aqyecu."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha1
from itertools import pairwise
import json
from pathlib import Path
import sys

ROOT = Path.cwd()
WORK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'canfuel/tools'), str(ROOT / 'tools')]
import canlog, idledips  # preload pinned sibling modules before cylscan adds tools
import cylscan

CAP = json.loads((WORK / 'MANIFEST.json').read_text())['captures']
# D02 warm grid intervals in elapsed ms. Keep partial bins and 114's tail out.
GRID = {109: (756699, 24), 110: (52, 21), 111: (50, 22),
        112: (51, 23), 113: (58, 41), 114: (51, 20)}


def read(n):
    spec = CAP[str(n)]
    path = Path(spec['path'])
    digest = sha1(f'blob {path.stat().st_size}\0'.encode())
    rpm, gate, cells, total = [], [], [], []
    t = speed = 0
    prev = None
    with path.open('rb') as stream:
        digest.update(next(stream))
        for line in stream:
            digest.update(line)
            stamp = int(line[21:25], 16)
            if prev is not None:
                t += (stamp - prev) % 60001
            prev = stamp
            key = line[1:4]
            if key not in (b'280', b'1A0', b'6B0', b'6B1'):
                continue
            d = bytes.fromhex(line[5:21].decode())
            if key == b'280':
                rpm.append((t / 1000, (d[2] + 256*d[3]) / 4, d[5], speed))
            elif key == b'1A0':
                if d[1] & 67 == 64:
                    speed = (d[2] + 256*d[3]) * 5
            elif key == b'6B0':
                if d[0] % 4 == 0:
                    gate.append((t, d[5] < 128, bool(d[5] & 64), d[6]))
                elif d[0] % 4 == 3:
                    cells.append((t, d[1], d[4], d[2], d[3]))
            elif d[0] % 8 == 2:
                total.append((t, d[5] + 256*d[6]))
    assert digest.hexdigest() == spec['blob']
    return rpm, gate, cells, total


def audit(n):
    rpm, gate, cells, total = read(n)
    a, bins = GRID[n]
    b = a + 30000*bins
    runs = cylscan.idle_runs({'e': rpm})
    run, = [r for r in runs if r.T[1] <= a/1000 + .001 and r.T[-1] >= b/1000 - .001]
    assert run.named and abs(run.T[1]*1000-a) < .001
    g, c, w = [[x for x in s if a <= x[0] < b] for s in (gate, cells, total)]
    assert all(active and band for _, active, band, _ in g)
    first = next(t for t, _, band, _ in gate if band)
    # Compare open-left update intervals, never first values, across the
    # whole contiguous block. A 30 s boundary must not reset either counter.
    cr = [(x[0], y[0], i) for x, y in pairwise(c) for i in range(1, 5)
          if y[i] > x[i]]
    wr = [(x[0], y[0]) for x, y in pairwise(w) if y[1] > x[1]]
    assert all(y[i]-x[i] <= 1 and not (0 < y[i] < x[i])
               for x, y in pairwise(c) for i in range(1, 5))
    assert all(y[1]-x[1] == 12 or y[1] in (0, x[1]) for x, y in pairwise(w))
    matches = [[j for j, (u, v) in enumerate(wr) if u < hi and lo < v]
               for lo, hi, _ in cr]
    assert all(len(js) <= 1 for js in matches)
    assert sorted(j for js in matches for j in js) == list(range(len(wr)))
    # Compare arrival bins separately from overlap of sampling brackets.
    split = sum((hi-a)//30000 != (wr[js[0]][1]-a)//30000
                for (_, hi, _), js in zip(cr, matches) if js)
    miss = []
    for (lo, hi, cyl), js in zip(cr, matches):
        if not js:
            miss.append([lo, hi, cyl, max(x for x in w if x[0] <= lo),
                         min(x for x in w if x[0] >= hi)])
    gaps = [[y[0]-x[0] for x, y in pairwise(s)] for s in (g, c, w)]
    clocks = [[x[0] for x in s] for s in (g, c, w)]

    def spacing(ts, t):
        j = bisect_right(ts, t)
        return ts[j]-ts[j-1] if 0 < j < len(ts) else float('inf')

    def vec(events):
        counts = Counter(events)
        return [counts[i] for i in range(1, 5)]

    # Count the reconstructed grid and panel B separately. A filled index
    # has no corresponding 280 speed change at that time.
    changed = {y[0] for x, y in pairwise(rpm) if x[1] != y[1]}
    strokes, filled, panel, active, strict = [], [], [], [], []
    complete = before = 0
    t = run.T[1]
    for _ in range(bins):
        start, t = t, t + 30
        before += first < round(start*1000)
        idx = range(*run.span(start, t))
        assert not any(run.cut[i] or run.E[i] is None for i in idx)
        excluded = {j for i in idx if run.E[i] <= -12 for j in range(i-2, i+3)}
        kept = [run.cyl(i) for i in idx if i not in excluded]
        assert min(vec(kept)) >= 5
        panel.extend(kept)
        full = True
        for i in idx:
            cyl = run.cyl(i)
            strokes.append(cyl)
            if run.T[i] not in changed:
                filled.append(cyl)
            stamp = round(run.T[i]*1000, 6)
            dg, dc, dw = [spacing(ts, stamp) for ts in clocks]
            if dg <= 500:
                active.append(cyl)
            if dg < 100 and dc < 100 and dw < 200:
                strict.append(cyl)
            else:
                full = False
        complete += full

    integrated = sum((min(b, round(y[0]*1000)) - max(a, round(x[0]*1000)))
                     * x[1]/30000 for x, y in pairwise(rpm)
                     if x[0] < b/1000 and y[0] > a/1000)
    print(json.dumps(dict(id=n, bins=bins, prior_band_bins=before,
          first_band_ms=first, strict_bins=complete, integrated=round(integrated, 2),
          strokes=vec(strokes), filled=vec(filled), panel_B=vec(panel),
          active=vec(active), strict=vec(strict), samples=list(map(len, (g,c,w))),
          gate_ms=g[-1][0]-g[0][0], max_ms=list(map(max, gaps)),
          long_gaps=[sum(d >= lim for d in ds) for ds, lim in zip(gaps, (100,100,200))],
          initial=[c[0][1:], w[0][1]], rises=vec(i for _, _, i in cr),
          weighted_rises=len(wr), unmatched=miss, split_bins=split,
          tight_matches=sum(hi-lo < 100 and wr[js[0]][1]-wr[js[0]][0] < 200
                            for (lo, hi, _), js in zip(cr, matches) if js))))


if __name__ == '__main__':
    for number in GRID:
        audit(number)
