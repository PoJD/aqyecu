"""Offline R6 check. Run from pinned aqyecu with pinned canfuel alongside.
python3 -IB /absolute/path/to/work/scripts/D01.py > /tmp/D01.jsonl
"""
from collections import Counter, defaultdict
from hashlib import sha1
from pathlib import Path
import json
import re
import struct
import sys

ROOT = Path.cwd()
WORK = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'canfuel/tools'), str(ROOT / 'tools')]
import canlog
import ecuframe as ef
import framecheck

manifest = json.loads((WORK / 'MANIFEST.json').read_text())
IDs = (0x280, 0x6B0, 0x6B1, 0x6B2, 0x6B3)
line_re = re.compile(rb't([0-7][A-F0-9]{2})8([A-F0-9]{16})([A-F0-9]{4})\n')
# Byte 1 onwards. Construct independent unpacking formats from the wire map
# (m59tel.py 433-541), including signed h and b, never using project tables.
A = [
    ('hhBBB', 'rough1 rough3 flags load pass'),
    ('hhBbB', 'rough4 rough2 altitude adapt_add adapt_mul'),
    ('4BHB', 'retard1 retard3 retard4 retard2 lambda front'),
    ('4BHB', 'misf1 misf3 misf4 misf2 lambda rear')]
fast = ('HH3B', 'air load_raw plate spark spark_all')
B = [
    fast, ('H5B', 'cap supply intake idle_set idle_c5 idle_c4'),
    ('HHHb', 'idle_reg idle_learnt misf_sum rear_term'),
    ('7B', 'knock_s0 knock_s1 knock_s2 knock_s3 loop_front loop_rear run_lo'),
    fast, None, ('BbH3B', 'evap_duty evap_lambda evap_flow evap_state ready ready4'),
    ('4BHB', 'heat_front heat_front_on heat_rear heat_rear_on since run_hi')]


def fault(d):
    i = d[2]
    if i == 255:
        return dict(faults=d[1], fault_i=i, fault_part=0, cleared=d[3])
    part, index = divmod(i, 64)
    out = dict(faults=d[1], fault_i=index, fault_part=part)
    if part == 0:
        out.update(fault_code=int.from_bytes(d[3:5], 'big'),
                   fault_state=d[5], fault_obd=d[6], fault_count=d[7])
    elif part == 1:
        out.update(first_a=d[3], first_b=d[4],
                   first_time=int.from_bytes(d[5:7], 'little'), present=d[7])
    elif part == 2:
        out.update(last_a=d[3], last_b=d[4],
                   last_time=int.from_bytes(d[5:7], 'little'), fault_entry=d[7])
    return out


def fields(k, d):
    p = d[0] % (4 if k == 0x6B0 else 8)
    if p == 5:
        return p, fault(d)
    fmt, names = (A if k == 0x6B0 else B)[p]
    f = dict(zip(names.split(), struct.unpack('<' + fmt, d[1:]), strict=True))
    if 'flags' in f:
        v = f.pop('flags')
        f.update(batch=v // 8 % 8, cyl=v % 4, counting=v < 128, band1=bool(v & 64))
    elif k == 0x6B1:
        if p == 1:
            f['idle_state'] = 4 * (d[6] // 64 % 2) + d[7] % 4 // 2 * 2 + d[6] % 2
        if p == 3:
            f.update(loop1=2 * (d[5] % 2) + d[5] // 4 % 2,
                     loop2=2 * (d[5] // 2 % 2) + d[6] // 2 % 2)
        if p == 7:
            f.update(heat1=d[2] % 2, heat2=d[4] % 2)
    return p, f


def scaled(name, v):
    for prefix, coefficient in [('rough', 1/256), ('retard', .75), ('knock_s', .157)]:
        if name.startswith(prefix):
            return coefficient * v
    if name in ('air', 'evap_flow'):
        w = int(12.5 * v) if name == 'air' else (801 * v) // 16384
        hi, lo = divmod(w, 256)
        return hi * 1421 / 1000 + lo / 182
    if name in ('idle_reg', 'idle_learnt'):
        return round((v - 32768) * .00054, 3)
    if name in ('heat_front', 'heat_rear'):
        return min(255, (v * 1291) // 256) * 255 / 1000
    return {'lambda': (v / 32768 - 1) * 100, 'front': (v-38)/200, 'rear': (v-38)/200,
            'altitude': v/128, 'adapt_add': v*25/32, 'adapt_mul': (v-128)*25/32,
            'pass': ((v+64) % 256-64)*64/1000, 'plate': v*434/1000,
            'spark': 72-v*.75, 'spark_all': 72-v*.75, 'supply': v*7/100,
            'intake': v//2*1.5-48, 'idle_set': v*10, 'rear_term': v*10,
            'evap_duty': v*25/64, 'evap_lambda': v*25/32, 'first_time': v/10,
            'last_time': v/10, 'present': v/2}.get(name, v)


def status(d):
    # Polynomial long division, CRC-8/SMBUS remainder of complete message.
    n = int.from_bytes(d, 'big')
    while n > 255:
        n ^= 0x107 << (n.bit_length() - 9)
    return dict(source=('IMAGE', 'TEMP', 'SAVED', 'FALLBACK')[d[0] % 4],
                locked=bool(d[0] & 4), rejected=bool(d[0] & 8), version=d[0] // 16,
                release=d[1], four=tuple(d[2:6]), bytes=tuple(d[2:6]),
                number=d[6], whole=n == 0)


def compare(sample, counts):
    # same unwrapping as parse_file on each bounded slice
    parsed = list(canlog.iter_frames((r.decode() for _, r in sample), strict=True))
    stamps = canlog.unwrap_timestamps([f.ts_ms for f in parsed])
    frames = [canlog.Frame(t, f.can_id, f.data) for t, f in zip(stamps, parsed, strict=True)]
    first, speed, second = ef.read_both(None, frames)
    rows = dict(zip(IDs, map(iter, [speed, first, second, ef.fuel_status(None, frames),
                                    ef.read_probe(None, frames)])))
    for (t, line), f in zip(sample, frames, strict=True):
        k, d = int(line[1:4], 16), bytes.fromhex(line[5:21].decode())
        sec = (t - sample[0][0]) / 1000
        assert (f.can_id, f.data, f.ts_ms-stamps[0]) == (k, d, t-sample[0][0]), t
        if k not in IDs:
            continue
        r = next(rows[k])
        counts[f'sample_{k:X}'] += 1
        if k == 0x280:
            expected = (sec, struct.unpack_from('<H', d, 2)[0] * .25)
        elif k == 0x6B2:
            expected = (sec, status(d))
            # Negative control on a scratch copy of a status, never an input file.
            invalid = d[:7] + bytes([d[7] ^ 1])
            assert not ef.status_of(invalid)['whole'] and not status(invalid)['whole']
        elif k == 0x6B3:
            expected = (sec, d[0], tuple(d[1:7]), *divmod(d[7], 4))
        else:
            p, raw = fields(k, d)
            counts[f'page_{k:X}_{p}'] += 1
            r.fields.pop('run_time', None)  # cross-frame synthesis outside byte check
            expected = (sec, d[0], p, raw)
            for name, value in raw.items():
                if k == 0x6B0 and name in ('batch', 'band1', 'cyl', 'counting'):
                    continue
                fn = ef.m59tel.scaled if k == 0x6B0 else ef.m59tel.scaled2
                assert abs(scaled(name, value) - fn(name, r.fields[name])) <= 1e-9, (t, name)
                counts['scale_checks'] += 1
        assert expected == r, (t, k, expected, r)
    assert all(next(it, None) is None for it in rows.values())


def audit(n):
    spec = manifest['captures'][str(n)]
    path = Path(spec['path'])
    size = path.stat().st_size
    digest = sha1(f'blob {size}\0'.encode())
    counts, hist, last = Counter(), defaultdict(Counter), {}
    examples = {}
    elapsed = 0
    prev = None
    with path.open('rb') as stream:
        header = next(stream)
        assert header.startswith(b'# host clock at the first frame:')
        digest.update(header)
        total, rem = divmod(size - len(header), 26)
        assert rem == 0
        starts = {i * (total-2000)//4 for i in range(5)}
        sample = []
        for i, line in enumerate(stream):
            digest.update(line)
            m = line_re.fullmatch(line)
            assert m, (n, i)
            stamp = int(m[3], 16)
            assert stamp <= 60000
            if prev is not None:
                delta = (stamp-prev) % 60001
                elapsed += delta
                if stamp < prev:
                    counts['wraps'] += 1
                    examples.setdefault('wrap', [i+2, elapsed, prev, stamp])
                    assert delta <= 100
                if delta >= 5000:
                    counts['excluded_ms'] += delta
            prev = stamp
            if i in starts or sample:
                sample.append((elapsed, line))
                if len(sample) == 2000:
                    compare(sample, counts)
                    sample.clear()
            k = int(m[1], 16)
            if k not in IDs:
                continue
            d = bytes.fromhex(m[2].decode())
            tag = f'{k:X}'
            counts[tag] += 1
            if k in last:
                t, c = last[k]
                dt = elapsed-t
                hist[tag][dt] += 1
                if k in (0x6B0, 0x6B1):
                    step = (d[0] - c) % 16
                    if dt >= 100:
                        counts[tag+'_gaps'] += 1
                    elif not step:
                        counts[tag+'_repeats'] += 1
                    elif step > 1:
                        counts[tag+'_skips'] += step-1
                        if dt < 10 * step - 5:
                            counts[tag+'_short_steps'] += 1
                            counts[tag+'_short_skips'] += step-1
                            examples.setdefault(tag+'_short', [t, elapsed, c, d[0]])
                        examples.setdefault(tag+'_skip', [t, elapsed, c, d[0]])
                elif dt > {0x280: 15, 0x6B2: 240, 0x6B3: 60}[k]:
                    counts[tag+'_long'] += 1
            last[k] = elapsed, d[0]
            if k in (0x6B0, 0x6B1, 0x6B3) and d[0] > 15:
                counts['invalid_counter'] += 1
            if k == 0x6B1 and d[0] % 8 == 5:
                counts['empty' if d[2] == 255 else 'fault'] += 1
                if d[1] > 30 or (d[2] != 255 and (d[2] >= 192 or d[2] % 64 >= d[1])):
                    counts['bad_fault'] += 1
            if k == 0x6B2:
                s = status(d)
                if s['version'] != 6 or not s['whole'] or s['release'] != 6:
                    counts['bad_status'] += 1
                if s['rejected']:
                    counts['rejected'] += 1
    assert digest.hexdigest() == spec['blob'] and not sample and i+1 == total
    counts['frames'] = total
    # Match framecheck._times on short chunks overlapping by one frame.
    with path.open() as stream:
        next(stream)
        prev_line = []
        from itertools import islice
        while chunk := list(islice(stream, 8192)):
            lines = prev_line + [l.rstrip() for l in chunk]
            ts, _ = framecheck._times(lines, 0)
            counts['framecheck_ms'] += round(ts[-1] * 1000)
            prev_line = lines[-1:]
    counts['span_ms'] = elapsed
    assert counts['framecheck_ms'] == elapsed-counts['wraps']-counts['excluded_ms']
    print(json.dumps([n, counts, examples,
                      {k: [v.most_common(1)[0], max(v)] for k, v in hist.items()}]), flush=True)
    return counts, hist


if __name__ == '__main__':
    total, hist = Counter(), defaultdict(Counter)
    for n in range(104, 115):
        c, h = audit(n)
        total.update(c)
        for k, v in h.items():
            hist[k].update(v)
    print(json.dumps([total, {k: [v.most_common(1)[0], max(v)] for k, v in hist.items()}]))
