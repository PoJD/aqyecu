"""Offline C14 sequence. Run from pinned aqyecu with Python 3.10+ and -IB."""
from collections import Counter
import csv
from datetime import datetime, timedelta
from hashlib import sha1
import json
from pathlib import Path
import sys

work = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(work / 'scripts'))
from P01 import PLAN, FRAME, marker, HEADER, PERIOD

# D02 full warm grid bounds (ms), imported as fixed analysis windows.
grid = [(756699, 1476699), (52, 630052), (50, 660050),
        (51, 690051), (58, 1230058), (51, 600051)]
# ba48157 H/plan.md:1176-1193
expected = ['d3- d2+ d1= d4= weak3+', 'd1+ d4- d3= d2=',
            'd1+ d4+ d3- d2- weak3+ weak23n+ weak14n-',
            'd1+ d3- d2+ d4= weak3+ deepest- misf_ecu+',
            'd1= d3= d4= d2= weak3=']


def ledger():
    with open('docs/engine-health/predictions.csv', newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['change'].startswith('c14-')]
    assert len(rows) == 43
    for n, tests in enumerate(expected, 110):
        group = [r for r in rows if int(r['cap']) == n]
        assert all(r['base'] == '109' for r in group)
        assert sorted(r['key']+r['expect'] for r in group) == sorted(
            (tests + ' rpm= fuel_lh= air=').split())
        yield Counter(r['outcome'] for r in group)


def scan(n, item, lo, hi, history):
    path = Path(item['path'])
    blob = sha1(f'blob {path.stat().st_size}\0'.encode())
    rpm, temp, image, gaps = [], [], [], []
    channels = {'intake': [], 'oil': [], 'add': [], 'mul': []}
    t = 0
    prev = None
    with path.open('rb') as f:
        head = next(f)
        blob.update(head)
        assert head.startswith(HEADER)
        host = datetime.fromisoformat(head[len(HEADER):].decode().strip())
        epoch = int(round(host.timestamp()*1000))
        for line in f:
            blob.update(line)
            m = FRAME.fullmatch(line)
            stamp = int(m[3], 16)
            assert stamp < PERIOD
            if prev is not None:
                dt = (stamp-prev) % PERIOD
                if dt > 100:
                    gaps.append([t, t+dt])
                t += dt
            prev = stamp
            tag = m[1]
            if tag == b'6B2':
                s = marker(m[2], t, PLAN[n])
                assert s['release'] == 6 and not s['rejected']
                if s['matches_temp']:
                    assert not image and s['matches_four'] and s['number'] == n-108
                    temp.append(t)
                else:
                    assert n == 114 and s['source'] == 'IMAGE' and s['number'] == 0
                    assert s['four'] == (129, 134, 138, 127)
                    image.append(t)
            elif tag == b'280':
                rpm.append((t, int.from_bytes(bytes.fromhex(m[2][4:8].decode()), 'little')/4))
            elif tag in (b'6B0', b'6B1', b'420'):
                d = bytes.fromhex(m[2].decode())
                if tag == b'6B0' and d[0] % 4 == 1:
                    channels['add'].append((t, (d[6]+128) % 256-128))
                    channels['mul'].append((t, d[7]-128))
                if tag == b'6B1' and d[0] % 8 == 1:
                    channels['intake'].append((t, d[4]//2*1.5-48))
                if tag == b'420' and d[3] != 255:
                    channels['oil'].append((t, d[3]-60))
    assert blob.hexdigest() == item['blob']
    start = next(u for u, r in rpm if r)
    end = next(u for u, r in reversed(rpm) if r)
    assert start <= lo < hi <= end and all(r for u, r in rpm if start <= u <= end)
    assert not image or end < image[0]
    history.extend((epoch+a, epoch+b, r) for (a, _), (b, r) in zip(rpm, rpm[1:])
                   if b-a < 500)
    support = high = 0
    for a, b, r in history:
        ms = max(0, min(b, epoch+lo) - max(a, epoch+lo-900000))
        support += ms
        if r > 4000:
            high += ms

    def edges(values):
        x = [v for u, v in values if lo <= u < hi]
        return [len(x), x[0], x[-1], min(x), max(x)]

    def overlap(a, b):
        return max(0, min(hi, b)-max(lo, a))

    pairs = [overlap(a, b) for a, b in zip(temp, temp[1:]) if b-a <= 240]
    return dict(cap=n, span=t, gaps=gaps, rpm=[start, end], pre=sum(a < start for a in temp),
                peak=max(r for _, r in rpm), warm_peak=max(r for u, r in rpm if lo <= u < hi),
                temp=[len(temp), *temp[:2], temp[-1]], image=len(image),
                add_changes=[[u, b] for (v, a), (u, b) in zip(channels["add"], channels["add"][1:])
                             if lo <= v < u < hi and a != b],
                warm_status=sum(lo <= u < hi for u in temp), paired_ms=sum(pairs),
                lookback_ms=support, high_ms=high,
                **{k: edges(v) for k, v in channels.items()}), host


def main():
    captures = json.loads((work/'MANIFEST.json').read_text())['captures']
    outcomes = [None, *ledger()]
    last = None
    history = []
    for n, (lo, hi), counts in zip(PLAN, grid, outcomes, strict=True):
        row, host = scan(n, captures[str(n)], lo, hi, history)
        if last:
            row['transition_ms'] = (host-last)//timedelta(milliseconds=1)+row['temp'][1]
        last = host + timedelta(milliseconds=row['temp'][-1])
        print(json.dumps(dict(**row, ledger=counts)))


if __name__ == '__main__':
    main()
