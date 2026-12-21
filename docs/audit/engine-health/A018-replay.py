"""Offline only. From PoJD/aqyecu at b94f470, with canfuel alongside,
python3 -B docs/audit/engine-health/A018-replay.py /path/to/private-original.bin
Reproduces observations on release 6. No ECU I/O or image files written.
"""
import sys, copy, hashlib
from pathlib import Path
sys.path.insert(0, 'ecu')
import m59tel as t, cylfuel as cf, m96dis as d
import m59img as im, json
if not __debug__:
    raise RuntimeError('Run without -O')

# Confirm the image identity and account for every changed byte.
original = Path(sys.argv[1]).read_bytes()
manifest = json.loads(Path('ecu/tel_releases.json').read_text())
b, prev = [bytes(im.shaped(original, manifest[k]['recipe'])[0]) for k in ('6', '3')]
assert hashlib.sha256(prev).hexdigest() == manifest['3']['sha256']
B = (128, 138, 134, 128)
assert hashlib.sha256(b).hexdigest() == '5a8fdb09de692d6ccf32e1e256406f857f5af3a4b7ab4b8f9cb8f047fb7830f8'
assert sum((sum(b[i:j]) for i, j in [(512, 1024), (1280, 6912), (7168, 7936), (8224, 48896), (49152, 245760)])) & 65535 == int.from_bytes(b[48896:48898], 'big') == 43016
diff = {i for i, (l, r) in enumerate(zip(prev, b)) if l != r}
print('changed from 3, original', len(diff), sum((x != y for x, y in zip(original, b))))
for start, end, n in [(27848, 27854, 6), (37598, 37614, 16), (48668, 48684, 16), (48384, 48641, 23), (130652, 130760, 5), (141568, 143340, 1520), (143556, 143559, 1), (143616, 144798, 1182)]:
    sub = diff.intersection(range(start, end))
    assert len(sub) == n, (start, len(sub))
    diff -= sub
assert not diff
for start, end in [(141568, 143340), (143616, 144798)]:
    ins = d.disasm(b, start, end)
    assert ins[-1].off + ins[-1].size == end
    for x in ins:
        if x.op in (163, 195, 139, 103, 107) and b[x.off + 1] == 1:
            assert b[x.off + 2] % 2 == 0
    print(len(ins), 'insns', sum(('C77' in x.text for x in ins)), 'work refs')

def stat(e):
    return t.status6(e.status())

def start():
    e = t.Ecu6(b)
    e.burst()
    e.crank = True
    e.burst()
    e.run()
    assert stat(e) == dict(source='IMAGE', release=6, whole=True, locked=True, rejected=False, number=0, four=B)
    return e

def step(e, i, **kw):
    e.run(burst=i % 16, cells=t.trim_cells(i, (0, 256, -256, 0), **kw))

def restart(e):
    e.boot()
    e.burst()
    return stat(e)

# A016 regression checks on the rebuilt release.
e = start()
for i in range(1, 288):
    step(e, i)
assert e.kam[120] == 255
for bit in range(64):
    r = copy.deepcopy(e)
    r.can[t.DATA4 + bit // 8] ^= 1 << bit % 8
    step(r, 288)
    r.run(burst=8)
    assert stat(r)['whole'] and stat(r)['source'] == 'FALLBACK' and (stat(r)['four'] == B) and (restart(r)['four'] == B)
print('single bits 64/64 OK')
for i in range(288, 801):
    step(e, i)
    if i in (288, 544, 800):
        print(i, stat(e), e.n)
assert restart(e)['four'] == (128, 140, 132, 128)
for running in (False, True):
    for dlc in range(9):
        r = start() if running else t.Ecu6(b)
        if not running:
            r.burst()
        f = t.request6(t.OP_SET, (130, 136, 134, 128), 2)
        c = {t.CFG_3: dlc << 4, t.X_REG: 20, t.SPEED: 0}
        (r.run if running else r.burst)(cells=c, frame=f)
        assert (stat(r)['source'] == 'TEMP') == (dlc == 8)
for speed, rpm, accepted in [(0, 30, True), (1, 30, False), (0, 31, False)]:
    r = start()
    r.run(cells={t.X_REG: rpm, t.SPEED: speed}, frame=t.request6(t.OP_SET, B, 2))
    assert (stat(r)['source'] == 'TEMP') == accepted
print('DLC and speed/rpm OK')

# A017.1  Check the bank 7 consumer after the bank 8 recovery path.
for mode in ('reset alone', 'bit alone', 'both', 'both learned'):
    r = start()
    if mode == 'both learned':
        for i in range(1, 289):
            step(r, i)
    prior = stat(r)['four']
    old_records = r.kam[:32]
    if mode != 'reset alone':
        r.can[t.ST_BYTES + 1] ^= 8
    if mode != 'bit alone':
        for j in range(9, 16):
            r.can[59392 + 16 * j] = 85
    if mode.startswith('both'):
        # The consumer itself still has no CRC gate before the next pass.
        assert cf.run_site(b, 20, 30, state=r.status())[1] == (prior[1] ^ 8)
    r.writes = []
    for i in range(1, 1025):
        r.run(burst=i % 16, cells=t.trim_cells(i // 15, (0, 256, -256, 0)))
        if mode.startswith('both'):
            assert stat(r)['whole'] and stat(r)['source'] == 'FALLBACK'
            assert cf.run_site(b, 20, 30, state=r.status()) == B
        if i in (8, 1024):
            print(mode, i, stat(r), 'valid', bool(r.can[t.CTL0_4] & 128), 'send requests', sum((a == t.CTL1_4 and v == 230 for a, v in r.writes)), 'idle', cf.run_site(b, 20, 30, state=r.status()), '1480', cf.run_site(b, 37, 30, state=r.status()))
    assert stat(r)['whole'] and r.can[t.CTL0_4] & 128
    assert sum(a == t.CTL1_4 and v == 230 for a,v in r.writes)==64
    assert cf.run_site(b,20,30,state=r.status())==B
    assert stat(r)['source']==('IMAGE' if mode=='reset alone' else 'FALLBACK')
    assert old_records == r.kam[:32]
    assert restart(r)['four'] == prior
    print('next boot', stat(r))

# A017.2  Supply continuous RPM but stop the fuel status stream.
sys.path.insert(0, 'tools')
import ecuframe as ef
from test_ecuframe import Frame, burst
for end in (840, 1320):
    frames = [Frame(ms, t.CAN_ID3, t.state6(B, release=6, locked=ms > 1000)) for ms in (680, 840, 1160, 1320) if ms <= end]
    frames.extend((burst(ms) for ms in range(1000, 301001, 10)))
    frames.sort(key=lambda f: f.ts_ms)
    seen = ef.fuel_status('synthetic', frames)
    s = ef.selection('synthetic', frames)
    assert not s['settled'] and s['used'] is None and not any(z==300 for a,z,v in ef.held_spans(seen,1,300))
    print('last status ms', end, 'after', s['after'], 'settled', s['settled'], 'used', s['used'], 'held', [(a, z, v['four']) for a, z, v in ef.held_spans(seen, 1, 300)])

# A017.3  A ten-minute stop with two five-minute sets in the factor table.
import tempfile
from unittest.mock import patch
import probecyl as pc
from test_probecyl import run, probe
r = run(strokes=16000)
front = probe(r, 0.04 + 0.02j, 595)
with tempfile.TemporaryDirectory() as temp:
    table = Path(temp) / 'two.csv'
    # Original A017 fixture starts at t=10 and changes at t=300.
    # Also align the change with the actual window boundary at t=310.
    for offset, expected in [(0, ['', '', '']), (10, ['', 138, 139])]:
        table.write_text(f'cap,t0,min,f1,f3,f4,f2\n104,{offset},5,128,138,134,128\n104,{300+offset},5,128,139,133,128\n')
        tb = pc.table_bytes
        with patch.object(pc, 'read', return_value=([r], front, [])), patch.object(pc, 'ring_of', return_value=[]), patch.object(pc, 'table_bytes', side_effect=lambda c, a, b: tb(c, a, b, table)):
            rows = pc.stop_rows('104_fake_z1.txt', minutes=5)
            assert [z['f3'] for z in rows] == expected
            print('change at', 300+offset, [(z['from_min'], z['to_min'], z['f3'], z['why']) for z in rows])

# Cross every one-bit status error with loss of the CAN objects.
for case in ('factory', 'learned', 'saved', 'temp'):
    e = t.Ecu6(b)
    e.burst()
    if case in ('saved', 'temp'):
        e.request(t.request6(t.OP_SAVE if case == 'saved' else t.OP_SET, (130,136,132,130), 2))
    e.crank = True
    e.burst()
    e.run()
    if case == 'learned':
        for i in range(1,289):
            step(e,i)
    prior = stat(e)
    print(case, prior)
    assert prior['four'] == {'factory': B, 'learned': (128,139,133,128)}.get(case, (130,136,132,130))
    for bit in range(-1,64):
        r = copy.deepcopy(e)
        if bit >= 0:
            r.can[t.DATA4 + bit//8] ^= 1 << (bit%8)
        for j in range(9,16):
            r.can[0xe800+16*j] = 0x55
        r.run(burst=bit%16, cells=t.trim_cells(1,(0,256,-256,0)))
        v = stat(r)
        assert v['whole'] and v['locked'] and r.can[t.CTL0_4] & 128, (case, bit, v)
        assert v['source'] == ('FALLBACK' if bit>=0 else prior['source']), (case, bit, v)
        assert cf.run_site(b,20,30,state=r.status()) == (B if bit>=0 else prior['four'])
        r.run(burst=8)
        assert r.sent() and r.kam[:32]==e.kam[:32]
        assert restart(r)['four'] == (B if case=='temp' else prior['four'])
    print(case, '64 faults + control passed')
