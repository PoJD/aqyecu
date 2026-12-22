"""Offline R02. From pinned aqyecu: python3 -IB /path/to/work/scripts/R02.py

Elapsed integer ms in file order. Runs are [value, first, last, samples,
largest internal gap]. No interpolation. Same-value runs span missing
samples unless explicitly split. Counts refer to retained observations.
Statuses give source index, lock, four (1/3/4/2) and request. physical
ignores source and lock. gate adds both. live uses the page's lambda
proxy instead of the loop bit and omits lock. Steps report last old,
first new, settled observed changes through new, nearest 256 multiple
as a window index, and new minus estimated boundary (two methods).
This is a fixed-fixture screen, not an ECU or browser simulation.
"""
from collections import Counter
from hashlib import sha1
from pathlib import Path
import bisect
import json
import struct

MANIFEST = json.loads((Path(__file__).resolve().parents[1] / 'MANIFEST.json').read_text())
B = (128, 138, 134, 128)


def frames(number):
    spec = MANIFEST['captures'][str(number)]
    path = Path(spec['path'])
    digest = sha1(f'blob {path.stat().st_size}\0'.encode())
    prev = None
    t = 0
    with path.open('rb') as f:
        digest.update(next(f))
        for line in f:
            digest.update(line)
            stamp = int(line[-5:-1], 16)
            t += (stamp - prev) % 60001 if prev is not None else 0
            prev = stamp
            yield t, line[1:4], bytes.fromhex(line[5:21].decode())
    assert digest.hexdigest() == spec['blob']


def record(rows, t, value, limit=None):
    if not rows or rows[-1][0] != value or (limit and t - rows[-1][2] > limit):
        rows.append([value, t, t, 1, 0])
    else:
        r = rows[-1]
        r[4] = max(r[4], t - r[2])
        r[2] = t
        r[3] += 1


def audit(n):
    statuses, reach, reach_short, rpm_runs, band_runs = [], [], [], [], []
    counts, ids, ages = Counter(), Counter(), Counter()
    gate_runs, live_runs, changes, breaks = [], [], [], []
    status = rpm = speed = closed = word = batch = None
    band = counting = False
    t0 = prev = 0
    stamps = {}
    settle = 32
    gates, loops, count_runs, advancing, mod_times = [], [], [], [], []
    live_times, pairs = [], {}
    live_batch, live_at = None, None
    live_settle = 32
    live_made = 0
    first_window = None
    pending = None
    for t, k, d in frames(n):
        ids[k.decode()] += 1
        if t - prev > 100:
            breaks.append((prev, t))
            status = rpm = speed = closed = word = batch = None
            stamps.clear()
            pending = None
            settle = 32
        prev = t
        if k == b'280':
            rpm = int.from_bytes(d[2:4], 'little') / 4
            stamps['rpm'] = t
            record(rpm_runs, t, 'high' if rpm > 1200 else 'run' if rpm else 'zero', 100)
        elif k == b'1A0' and d[1] & 67 == 64:
            speed = int.from_bytes(d[2:4], 'little')
            stamps['speed'] = t
        elif k == b'6B1' and d[0] % 8 == 3:
            closed = bool(d[5] & 4)
            stamps['loop'] = t
            record(loops, t, closed)
        elif k == b'6B2':
            crc = 0
            for b in d:
                crc ^= b
                for _ in range(8):
                    crc = (crc << 1 ^ (7 if crc & 128 else 0)) & 255
            assert not crc and d[0] >> 4 == d[1] == 6 and not d[0] & 8
            four = tuple(d[2:6])
            assert sum(four) == sum(B) and max(abs(x-y) for x,y in zip(four, B)) <= 4
            status = (d[0] & 3, bool(d[0] & 4), four, d[6])
            stamps['status'] = t
            record(statuses, t, status, 1000)
            record(reach, t, four[1] == 134, 1000)
            record(reach_short, t, four[1] == 134, 240)
        elif k == b'6B0' and d[0] % 4 >= 2:
            word = bool(d[5] or d[6])
            counts['lambda_words'] += 1
            counts['nonzero_words'] += word
        elif k == b'6B0' and d[0] % 4 == 1 and pending:
            j, a, words = pending
            if t - a < 60:
                pairs[j] = words + struct.unpack_from('<hh', d, 1)
            pending = None
        elif k == b'6B0' and d[0] % 4 == 0:
            counts['page0'] += 1
            b = d[5] >> 3 & 7
            band, counting = bool(d[5] & 64), d[5] < 128
            record(band_runs, t, band, 1000)
            record(count_runs, t, counting, 1000)
            base = bool(speed is not None and speed < 200 and rpm is not None
                        and rpm <= 1200 and band and counting)
            own = bool(status and status[0] == 0)
            live = bool(base and own and word)
            physical = bool(base and rpm and closed)
            gate = bool(physical and own and status[1])
            record(gates, t, physical, 1000)
            record(gate_runs, t, gate, 1000)
            record(live_runs, t, live, 1000)
            counts['gate_pages'] += gate
            counts['live_pages'] += live
            counts['physical_pages'] += physical
            if batch is not None and b != batch:
                step = (b-batch) % 8
                pending = None
                if live:
                    live_times.append(t)
                counts['changed'] += 1
                counts['long_changed'] += t-t0 >= 100
                counts['physical_changed'] += physical
                counts['live_changed'] += live
                if gate:
                    advancing.append(t)
                    counts['gate_changed'] += 1
                    counts['gate_long'] += t-t0 >= 100
                    counts['gate_steps'] += step
                    counts['gate_multi'] += step > 1
                    counts['gate_multi_long'] += step > 1 and t-t0 >= 100
                    for name, ts in stamps.items():
                        ages[name] = max(ages[name], t-ts)
                    counts['recent'] += (t-stamps['status'] <= 240 and t-stamps['loop'] <= 240
                                         and t-stamps['rpm'] <= 100 and t-stamps['speed'] <= 100)
                    if settle:
                        settle -= 1
                        counts['settling'] += 1
                    else:
                        counts['used'] += 1
                        changes.append(t)
                        mod_times.extend([t]*step)
                        pending = len(changes), t, struct.unpack_from('<hh', d, 1)
                else:
                    settle = 32
            batch, t0 = b, t
        # Initial livepage window, before the first observed step.
        if k == b'6B0' and first_window is None:
            holds = (status and status[0] == 0 and band and counting and word
                     and speed is not None and speed < 200 and rpm is not None and rpm <= 1200)
            if not holds:
                live_settle = 32
                if d[0] % 4 == 0:
                    live_batch, live_at = batch, t
            elif d[0] % 4 == 0 and batch != live_batch:
                delta = ((batch-live_batch) % 8 if live_at is not None and t-live_at < 100
                         else 1)
                live_batch, live_at = batch, t
                if live_settle:
                    live_settle = max(0, live_settle-delta)
                else:
                    live_made += delta
                    if live_made >= 256:
                        first_window = t

    longest = max((r for r in reach_short if r[0]), key=lambda r:r[2]-r[1], default=None)
    out = dict(n=n, ids=ids, end=t, breaks=breaks, counts=counts, max_age=ages,
               statuses=statuses, gate=gate_runs, live=live_runs, band=band_runs,
               physical=gates, loops=loops, counting=count_runs,
               rpm=rpm_runs, reach=reach, longest_recent_reach=longest, first_live_window=first_window)
    if changes:
        out.update(first_gate_change=advancing[0], live_288=live_times[287],
                   gate_288=advancing[287], paired=len(pairs))
        steps = []
        for a, b in zip(statuses, statuses[1:]):
            if a[0][2] == b[0][2]:
                continue
            assert sorted(x-y for x, y in zip(a[0][2], b[0][2])) == [-1,0,0,1]
            j = bisect.bisect_right(changes, b[1])
            w = round(j/256)
            # Diagnostic only. Anchor a trailing window at the first new
            # status. Its actual decision may precede the timestamp.
            sample = [pairs[i] for i in range(j-255, j+1) if i in pairs]
            means = [sum(max(-127, min(127, v//16)) for v in column)
                           / len(column) / 16 for column in zip(*sample)]
            expected = list(a[0][2])
            expected[means.index(max(means))] += 1
            expected[means.index(min(means))] -= 1
            steps.append(dict(old=a[2], new=b[1], used=j, nearest_window=w,
                              delta_ms=b[1]-changes[w*256-1],
                              mod_delta_ms=b[1]-mod_times[w*256-1],
                              paired=len(sample), means=[round(x, 3) for x in means],
                              order_match=tuple(expected)==b[0][2]))
        out.update(steps=steps, first_used=changes[0], last_used=changes[-1])
    return out


for number in (107, 108):
    print(json.dumps(audit(number)))
