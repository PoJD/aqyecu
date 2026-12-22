"""C14 descriptive contrasts. Run from pinned aqyecu, python3 -IB, stdout JSONL."""
from bisect import bisect_right
import csv
from datetime import datetime
import json
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from P01 import PLAN, HEADER, marker
from D03 import read, GRID, CAP, cylscan

C = range(1, 5)
ORDER = (1, 3, 4, 2)


def environment(n):
    """Second pass on the same D03 blob. Retain samples only for the grid."""
    a, count = GRID[n]
    b = a + 30000*count
    env = [dict(oil=[], intake=[], add=[]) for _ in range(count)]
    ts = []
    t = 0
    prev = None
    with open(CAP[str(n)]['path'], 'rb') as f:
        head = next(f)
        assert head.startswith(HEADER)
        epoch = datetime.fromisoformat(head[len(HEADER):].decode().strip()).timestamp()
        for line in f:
            stamp = int(line[21:25], 16)
            if prev is not None:
                t += (stamp-prev) % 60001
            prev = stamp
            if line[1:4] == b'6B2':
                s = marker(line[5:21], t, PLAN[n])
                if t >= b and not s['matches_temp']:
                    break
                assert s['matches_temp'] and s['matches_four'] and not s['rejected']
                assert s['number'] == n-108 and s['release'] == 6
                ts.append(t)
                if t >= b:
                    break
            if not a <= t < b:
                continue
            row = env[(t-a)//30000]
            k = line[1:4]
            if k in (b'420', b'6B0', b'6B1'):
                d = bytes.fromhex(line[5:21].decode())
                if k == b'420' and d[3] != 255:
                    row['oil'].append(d[3]-60)
                if k == b'6B1' and d[0] % 8 == 1:
                    row['intake'].append(d[4]//2*1.5-48)
                if k == b'6B0' and d[0] % 4 == 1:
                    row['add'].append((d[6]+128) % 256-128)
    assert ts[-1] >= b and ts[1] < a+30000
    return ts, epoch+a/1000, [{k: fmean(v) for k, v in e.items()} for e in env]


def score(run, indices):
    """Invert the cyclic response by substitution, including noncontiguous samples."""
    size, weak, step = [0]*4, [0]*4, [0.]*4
    for i in indices:
        assert not run.cut[i] and run.E[i] is not None
        c = run.cyl(i)-1
        size[c] += 1
        weak[c] += run.E[i] <= -12
        step[c] += run.S[i]
    assert min(size) >= 25
    p = [step[c-1]/size[c-1] for c in ORDER]
    alt = .00217*fmean(run.R[i] for i in indices)
    z = [v-fmean(p)+(-1)**k*alt for k, v in enumerate(p)]
    x = [0.]*4
    for _ in range(32):
        x = [(z[k]-.23*x[(k+1)%4])/.77 for k in range(4)]
    return dict(d=[100*x[ORDER.index(c)]/34 for c in C], weak=weak, size=size)


def bins(n, row):
    rpm, gate, cells, _ = read(n)
    ts, epoch, env = environment(n)
    a, count = GRID[n]
    b = a+30000*count
    run, = [r for r in cylscan.idle_runs({'e': rpm}) if abs(r.T[1]*1000-a) < .001]
    assert run.named and run.T[-1]*1000 >= b
    assert tuple(int(row[f'f{c}']) for c in ORDER) == PLAN[n]
    assert all(active and band for t, active, band, _ in gate if a <= t < b)
    rises = [[0]*4 for _ in env]
    prev = None
    for t, *values in cells:
        if a <= t < b:
            if prev:
                for j in range(4):
                    rises[(t-a)//30000][j] += values[j] > prev[j]
            prev = values

    def supported(i):
        j = bisect_right(ts, 1000*run.T[i])
        return 0 < j < len(ts) and ts[j]-ts[j-1] <= 240

    data = {}
    t = run.T[1]
    for k, e in enumerate(env, 1):
        left, t = t, t+30
        span = run.span(left, t)
        idx = range(*span)
        full = score(run, idx)
        short = score(run, [i for i in idx if supported(i)])
        tool = cylscan.deviation(run, *span)
        assert all(abs(tool[c]-full['d'][c-1]) < 1e-8 for c in C)
        data[k] = dict(**e, epoch=epoch+30*k-15, full=full, short=short,
                       ecu=rises[k-1], joined=ts[1] <= a+30000*(k-1))
    return data


def aggregate(rows, key='full'):
    if not rows:
        return None
    def totals(field):
        return list(map(sum, zip(*(r[key][field] for r in rows))))
    size, weak = totals('size'), totals('weak')
    out = dict(bins=len(rows), size=size, weak=weak,
               d=list(map(fmean, zip(*(r[key]['d'] for r in rows)))),
               w=[1000*x/y for x, y in zip(weak, size)])
    if key == 'full':
        ecu = list(map(sum, zip(*(r['ecu'] for r in rows))))
        out.update(ecu=ecu, rate=[1000*x/y for x, y in zip(ecu, size)])
    return out


def delta(x, b):
    return {f: [u-v for u, v in zip(x[f], b[f])] for f in ('d', 'w', 'rate') if f in x}


def close(x, y, temp=1.5, trim=1):
    return (abs(x['oil']-y['oil']) <= 3 and abs(x['intake']-y['intake']) <= temp
            and abs(x['add']-y['add']) <= trim)


def emit(**row):
    print(json.dumps(row))


def main():
    with open('docs/engine-health/cylinder-fuel.csv', newline='') as f:
        ids = set(map(str, GRID))
        ledger = {int(r['cap']): r for r in csv.DictReader(f) if r['cap'] in ids}
    runs = {n: bins(n, ledger[n]) for n in GRID}
    common = set.intersection(*(set(r) for r in runs.values()))
    joined = {k for k in common if all(r[k]['joined'] for r in runs.values())}
    primary = {k for k in joined if k > 4}
    assert joined == set(range(2, 21)) and primary == set(range(5, 21))
    for n, run in runs.items():
        emit(cap=n, primary_env={k: [[i, run[i][k]] for i in sorted(primary)]
                                  for k in ('oil', 'intake', 'add')},
             all_grid=aggregate(run.values()), register_n=int(ledger[n]['n']),
             unjoined=[k for k, x in run.items() if not x['joined']],
             early=aggregate([run[k] for k in sorted(joined-primary)]),
             tail=aggregate([v for k, v in run.items() if k > 20]),
             first=aggregate([run[1]]))
    for name, ks, key in [('primary', primary, 'full'), ('early_included', joined, 'full'),
                          ('last_half', set(range(11, 21)), 'full'), ('paired', primary, 'short')]:
        values = {n: aggregate([r[k] for k in sorted(ks)], key) for n, r in runs.items()}
        for n, v in values.items():
            w = ((runs[n][5]['epoch']-runs[109][5]['epoch']) /
                 (runs[114][5]['epoch']-runs[109][5]['epoch']))
            interp = {f: [(1-w)*a+w*b for a, b in zip(values[109][f], values[114][f])]
                      for f in ('d', 'w', 'rate') if f in v}
            emit(cap=n, case=name, estimate=v, vs109=delta(v, values[109]),
                 vs114=delta(v, values[114]), weight=w, drift_adjusted=delta(v, interp))
    for n in range(110, 115):
        for ref in (109, 114):
            if n == ref:
                continue
            ok = sorted(k for k in primary if close(runs[n][k], runs[ref][k]))
            out = dict(relaxed=[k for k in sorted(primary)
                                if close(runs[n][k], runs[ref][k], 3, 2)],
                       intake_only=[k for k in sorted(primary)
                                    if close(runs[n][k], runs[ref][k], 1.5, float('inf'))])
            for field, ks in [('matched', ok), ('unmatched', sorted(primary-set(ok)))]:
                x, y = [aggregate([runs[r][k] for k in ks]) for r in (n, ref)]
                out[field] = dict(indices=ks, target=x, reference=y,
                                  contrast=delta(x, y) if ks else None)
            emit(cap=n, reference=ref, **out)


if __name__ == '__main__':
    main()
