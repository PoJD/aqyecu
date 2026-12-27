"""Offline tail counts only. Times in P01 elapsed ms, anchored to the sole bus gap."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
import sys

path = Path('test/fixtures/114_tel8r6c14b6_z1.txt')
digest = sha256()
previous = None
counts = Counter()
last = {}
gaps = Counter()
brake = None
samples = []
states = Counter()
with (Path(sys.argv[1]) if len(sys.argv) == 2 else path).open('rb') as f:
    if len(sys.argv) == 1:
        for _ in range(329999):
            next(f)
    for line, raw in enumerate(f, 330000):
        digest.update(raw)
        assert re.fullmatch(rb't[0-7][A-F0-9]{2}8[A-F0-9]{20}\n', raw)
        stamp = int(raw[-5:-1], 16)
        dt = (stamp - previous) % 60001 if previous is not None else 0
        previous = stamp
        if dt > 100:
            assert dt == 2294 and not counts
            print('first after gap', line)
            t = 632110
        elif counts:
            t += dt
        else:
            continue
        key = raw[1:4].decode()
        data = bytes.fromhex(raw[5:21].decode())
        counts[key] += 1
        gaps[key] = max(gaps[key], t-last.get(key, t))
        last[key] = t
        if key == '280':
            assert not any(data[2:4])
        if key == '6B2':
            states[tuple(data[:7])] += 1
        if key == '1A0':
            value = bool(data[1] & 8)
            if value != brake:
                samples.append([value, t, t, 1])
                brake = value
            else:
                samples[-1][2] = t
                samples[-1][3] += 1
assert digest.hexdigest() == '444d361189672529b312b34b554b00b115fbdecee31929c1a964c5b90e688ffd'
assert t == 706894 and counts['280'] == 6801 and counts['6B2'] == 449
print('frame counts', counts, 'max intervals ms', gaps)
print('status counts', states)
print('brake runs (level, first ms, last ms, frames)', samples)
