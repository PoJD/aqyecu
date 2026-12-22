"""Stationary evidence only. From pinned aqyecu run python3 -IB /path/to/work/scripts/R01.py.

All times are elapsed ms. span gives count, first, last and maximum spacing.
runs gives value, count, first and last. status values are CRC remainder,
version, release, source, four, lock/reject mask and request number.
Intervals over 240 ms give duration, start and end. No gap interpolation.
"""
from collections import Counter, defaultdict
from hashlib import sha1
from itertools import groupby, pairwise
from pathlib import Path
import json
import re
import statistics

captures = json.loads((Path(__file__).resolve().parents[1] / 'MANIFEST.json').read_text())['captures']
target = (128, 138, 134, 128)


def read(n):
    spec = captures[str(n)]
    path = Path(spec['path'])
    digest = sha1(f'blob {path.stat().st_size}\0'.encode())
    data = defaultdict(list)
    t = 0
    prev = None
    ids = Counter()
    with path.open('rb') as f:
        header = next(f)
        assert header.startswith(b'# host clock at the first frame:')
        digest.update(header)
        for line in f:
            digest.update(line)
            m = re.fullmatch(rb't([0-7][A-F0-9]{2})8([A-F0-9]{16})([A-F0-9]{4})\n', line)
            k, d, stamp = m[1].decode(), bytes.fromhex(m[2].decode()), int(m[3], 16)
            assert stamp <= 60000
            if prev is not None:
                dt = (stamp - prev) % 60001
                t += dt
                if dt > 100:
                    data['bus_break'].append((t, dt))
            prev = stamp
            ids[k] += 1
            if k == '280':
                data['pedal'].append((t, d[5]))
                data['rpm'].append((t, int.from_bytes(d[2:4], 'little') / 4))
            elif k == '1A0' and d[1] & 0x43 == 0x40:
                data['speed_word'].append((t, int.from_bytes(d[2:4], 'little')))
            elif k == '480':
                data['MIL'].append((t, int(bool(d[1] & 8))))
            elif k == '420' and d[3] != 255:
                data['oil_C'].append((t, d[3]-60))
            elif k == '6B2':
                crc = 0
                for b in d:
                    crc ^= b
                    for _ in range(8):
                        crc = (crc << 1 ^ (7 if crc & 128 else 0)) & 255
                data['status'].append((t, (crc, d[0] >> 4, d[1], d[0] & 3,
                                           tuple(d[2:6]), d[0] & 12, d[6])))
            elif k == '6B1':
                p = d[0] % 8
                if p == 5:
                    data['fault_count_index'].append((t, (d[1], d[2])))
                elif p == 2:
                    data['misf_sum'].append((t, int.from_bytes(d[5:7], 'little')))
                elif p == 1:
                    data['idle_set'].append((t, d[5]*10))
            elif k == '6B0' and d[0] % 4 == 0:
                data['counting'].append((t, d[5] < 128))
            elif k == '6B0' and d[0] % 4 == 3:
                data['misf_max'].append((t, max(d[1:5])))
    assert digest.hexdigest() == spec['blob']
    return data, ids, t


def span(rows):
    if not rows:
        return None
    return [len(rows), rows[0][0], rows[-1][0],
            max((b[0]-a[0] for a, b in pairwise(rows)), default=None)]


def runs(rows):
    out = []
    for value, group in groupby(rows, key=lambda x: x[1]):
        block = list(group)
        out.append([value, *span(block)[:3]])
    return out


def audit(n):
    data, ids, end = read(n)
    rpm, s = data['rpm'], data['status']
    start = next(t for t, r in rpm if r)
    last_high = max((u for u, v in rpm if v >= 1200), default=-1)
    below = next(t for t, r in rpm if t > last_high and r > 0)
    # This tail is an observational screen on these captures only.
    assert all(r > 0 for t, r in rpm if t >= start)
    out = dict(file=n, counts=ids, end_ms=end, rpm_positive=runs([(t, bool(r)) for t, r in rpm]),
               status=runs(s), mil=runs(data['MIL']))
    for name, rows in data.items():
        if name != 'status':
            vals = [v for _, v in rows]
            out[name] = [*span(rows), min(vals), max(vals)]
    gaps = [(b-a, a, b) for (a, _), (b, _) in pairwise(s) if b-a > 240]
    out['gaps_over_240ms'] = [len(gaps), max(gaps, default=None)]
    out['over_240ms_intervals'] = gaps
    out['over_240ms_after_start'] = sum(a >= start for dt, a, b in gaps)
    out['breaks_end_duration'] = data['bus_break']
    reset = max([0] + [t for t, dt in data['bus_break'] if t < start])
    out['before_after_break'] = span([(t, v) for t, v in s if reset <= t < start])
    out['status_errors'] = Counter()
    for t, (crc, version, release, source, four, flags, number) in s:
        for key, bad in dict(invalid=crc or version != 6, release=release != 6,
                             fallback=source == 3, nonimage=source != 0,
                             nonB=four != target, rejected=flags & 8).items():
            if bad:
                out['status_errors'][key] += 1
    for phase, lo, hi in [('before', 0, start), ('positive_phase', start, end+1),
                          ('under1200_tail', below, rpm[-1][0]+1)]:
        rr = [(t, r) for t, r in rpm if lo <= t < hi]
        ss = [(t, v) for t, v in s if lo <= t < hi]
        if not rr:
            continue
        vals = [r for t, r in rr]
        counting = [v for t, v in data['counting'] if lo <= t < hi]
        pedal = [v for t, v in data['pedal'] if lo <= t < hi]
        edges = [lo] + [t for t, v in ss] + [hi-1]
        out[phase] = dict(
            rpm=span(rr), status=span(ss), pedal=[min(pedal), max(pedal)],
            counting=[sum(counting), len(counting)],
            maximum_interval=max((b-a, a, b) for a, b in pairwise(edges)),
            rpm_min_median_max=[min(vals), statistics.median(vals), max(vals)],
            first_max=next(t for t, r in rr if r == max(vals)))
    return out


for number in (104, 105, 106):
    print(json.dumps(audit(number)))
