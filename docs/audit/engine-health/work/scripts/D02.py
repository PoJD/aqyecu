"""Offline R6 boundary audit. Run from pinned aqyecu with sibling canfuel."""
from collections import Counter
import csv
import datetime
import hashlib
import json
from pathlib import Path
import re
import sys

root = Path.cwd()
sys.path[:0] = [str(root.parent/'canfuel/tools'), str(root/'tools')]
import canlog
import idledips  # load the pinned sibling before swellscan adds aqyecu/tools
import swellscan
import ecuframe

fixtures = Path('test/fixtures')
stored = json.loads((fixtures/'summary.json').read_text())['fixtures']
index = (fixtures/'README.md').read_text().splitlines()
work = Path(__file__).absolute().parents[1]
manifest = json.loads((work/'MANIFEST.json').read_text())
with open('docs/engine-health/captures.csv', newline='') as f:
    register = list(csv.DictReader(f))

limits = {'280': 15, '6B0': 99, '6B1': 99, '6B2': 240, '6B3': 60}


def windows(path, oil, ac, speeds, data):
    # Compare project stop grid with independent sensor means and high-rpm time.
    cap = swellscan.Capture(str(path), canlog.parse_file(str(path)), unnamed=True)
    stats = Counter()
    spans = []
    for run, rows in swellscan.stops(cap):
        for i, row in enumerate(rows):
            lo = round(1000 * run.T[1]) + i * 30000
            hi = lo + 30000
            if row is None:
                stats['unread'] += 1
                continue
            o = [v for t, v in oil if lo <= t < hi]
            a = [v for t, v in ac if lo <= t < hi]
            if not o or sum(o) < 90 * len(o):
                stats['oil'] += 1
            elif not a or sum(a)*20 >= len(a):
                stats['ac'] += 1
            else:
                stats['warm'] += 1
                if spans and spans[-1][1] == lo:
                    spans[-1][1] = hi
                else:
                    spans.append([lo, hi])
    data.update(grid=stats, warm=spans)
    if spans:
        start = max(spans, key=lambda x: x[1]-x[0])[0]
        data['high_ms'] = sum(t-u for (u, _), (t, r) in zip(speeds, speeds[1:])
                              if start-900000 <= t < start and r > 4000 and t-u < 500)


def audit(num, previous):
    item = manifest['captures'][num]
    path = Path(item['path'])
    meta = stored[path.name]
    facts = meta['facts']
    size = path.stat().st_size
    sha = hashlib.sha256()
    blob = hashlib.sha1(f'blob {size}\0'.encode())
    counts, checks = Counter(), Counter()
    longest, last, first = {}, {}, {}
    bus, oil, ac, speeds, runs = [], [], [], [], []
    statuses = []
    elapsed = 0
    prev = None
    with path.open('rb') as f:
        line = next(f)
        sha.update(line)
        blob.update(line)
        anchor = datetime.datetime.fromisoformat(line.decode().split()[-1])
        for line in f:
            sha.update(line)
            blob.update(line)
            assert re.fullmatch(rb't[0-7][A-F0-9]{2}8[A-F0-9]{20}\n', line)
            tag = line[1:4].decode()
            raw = bytes.fromhex(line[5:21].decode())
            stamp = int(line[21:25], 16)
            assert stamp <= 60000
            if prev is None:
                origin = stamp
            else:
                dt = (stamp-prev) % 60001
                assert stamp >= prev or dt <= 100
                if dt > 100:
                    bus.append([elapsed, elapsed+dt])
                if dt == 0:
                    checks['ties'] += 1
                checks['bus_max'] = max(dt, checks['bus_max'])
                elapsed += dt
            prev = stamp
            counts[tag] += 1
            first.setdefault(tag, elapsed)
            if tag in last:
                old, prior = last[tag]
                delta = elapsed-old
                if not delta:
                    checks['same_id_stamp'] += 1
                    if raw == prior:
                        checks['duplicates'] += 1
                if tag in limits:
                    if delta > limits[tag]:
                        checks[tag+'_long'] += 1
                    if tag not in longest or longest[tag][0] < delta:
                        longest[tag] = [delta, old, elapsed]
                    if tag in ('6B0','6B1') and delta < 100:
                        step = (raw[0]-prior[0]) % 16
                        checks[tag+'_skips'] += max(step-1, 0)
                        if not step:
                            checks[tag+'_repeat'] += 1
                        if delta < 10*step-5 and step > 1:
                            checks[tag+'_short'] += 1
            last[tag] = elapsed, raw
            if tag == '6B2':
                statuses.append(elapsed/1000)
            if tag == '280':
                rpm = int.from_bytes(raw[2:4], 'little') / 4
                speeds.append((elapsed, rpm))
                if not runs or runs[-1][0] != bool(rpm):
                    runs.append([bool(rpm), elapsed, elapsed, 0])
                runs[-1][2] = elapsed
                runs[-1][3] += 1
            elif tag == '420' and raw[3] != 255:
                oil.append((elapsed, raw[3]-60))
            elif tag == '288':
                ac.append((elapsed, bool(raw[2] & 8)))
    assert sha.hexdigest() == meta['sha256'] and blob.hexdigest() == item['blob']
    assert size == meta['size']
    assert counts.total() == facts['frames'] == facts['stamped']
    assert facts['ts_sorted'] and facts['last_ts'] == origin+elapsed
    assert facts['ids'] == {k:[v,[8]] for k,v in counts.items()}
    row, = [s for s in index if s.startswith('| `'+path.name+'`')]
    assert f'| {size:,} |' in row and f"0x6B0: {counts['6B0']:,} frames" in row
    reg = [[r[k] for k in ('date','idle_min','stop_min','high_s')]
           for r in register if r['cap'] == num]
    loss = checks['6B0_skips']
    rate = f"{100*loss/(loss+counts['6B0']):.2f}"
    gap = round((anchor-previous).total_seconds()*1000) if previous else None
    lost, quiet, running = ecuframe.status_loss(statuses, [(t/1000, r) for t, r in speeds])
    # Each record is 26 bytes. Compare the body alone, excluding the unique header.
    half, odd = divmod(counts.total(), 2)
    with path.open('rb') as f:
        next(f)
        doubled = not odd and f.read(26*half) == f.read(26*half)
    assert not doubled and not facts['doubled']
    data = dict(running_ms=round(1000*running), lost=len(lost), quiet=len(quiet), cap=num, date=str(anchor.date()), preceding_ms=gap, span=elapsed,
                counts=counts, checks=checks, longest=longest, bus=bus, rpm=runs,
                doubled=facts['doubled'], cuts=facts['coast']['cuts'], reg=reg,
                status=[first['6B2'], last['6B2'][0]], oil_max=max((v for t,v in oil),default=None),
                rate=rate, readme=re.search(r'([0-9.]+) % lost',row)[1])
    windows(path, oil, ac, speeds, data)
    # Check the literal substring probes made by aftercapture.step_register.
    data['presence'] = [f'"{key}"' in (root/'tools'/module).read_text()
                        for key, module in [(path.name, 'test_canlog.py'),
                                            (path.name, 'test_coastscan.py')]]
    data['logs_key'] = f'"{num}": (' in (root/'tools/changecheck.py').read_text()
    for lo, hi in data['warm']:
        assert not any(a < hi and b > lo for a, b in bus)
        within = [round(1000*t) for t in statuses if lo <= round(1000*t) < hi]
        data['warm_status'] = [within[0], within[-1], len(within),
                               sum(b-a > 240 for a, b in zip(within, within[1:]))]
    assert len(data['warm']) <= 1  # specific to these files
    print(json.dumps(data), flush=True)
    return anchor + datetime.timedelta(milliseconds=elapsed)


end = None
for n in range(104,115):
    end = audit(str(n), end)
