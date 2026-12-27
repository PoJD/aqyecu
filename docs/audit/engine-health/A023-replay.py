"""Read-only R14 checks. Run with Python 3.11+ from PoJD/aqyecu at 23529c1.
Check out PoJD/canfuel at bc510a3 beside aqyecu. Pass the original as the
optional first argument. Add --logs for the fixture check. No devices or network.
Assertions describe the observed revision including known failures.
"""
from pathlib import Path
import copy
import hashlib
import json
import sys
from unittest.mock import patch
from collections import Counter
sys.dont_write_bytecode = True
root = Path.cwd()
sys.path[:0] = [str(root/d) for d in ('ecu', 'tools')]
import m59bus as b, m59tel as t, m59try as y, m59tune as tune, m59img as mi
import preflash as pf, sparkmap as sm
import ecuframe as ec, test_firstlook as fl, test_livepage as lp
import canlog
from types import SimpleNamespace
SHA = 'afbe1daeef39fb92a4085e9efed5431d83ddd78bc600055b0c5789c60b4a0d85'
centre = (129, 138, 130, 127)  # memory order


def normal(f):
    return tuple(f[i] for i in [0, 3, 1, 2])


def boot(im):
    e = t.Ecu6(im, {**t.DESK_CELLS, 0xCDFB: 0})
    e.burst()
    e.crank = True
    e.burst()
    e.run(burst=1)
    return e


def field(e, x):
    return e.kam[x-t.KAM[0]]


def four(e):
    return tuple(e.status()[2:6])


def step(e, w=(0,)*4, req=None, new=True, **kw):
    n = (field(e, t.T_LAST) >> 3) + int(new)
    e.run(burst=3, cells={**y.IDLE, **t.trim_cells(n, w, **kw)}, frame=req)


def boundary(im):
    a = y.parse("tooth48")
    default = y.parse("tooth48+early30")
    plus = (256, 0, 0, -256)
    minus = tuple(-x for x in plus)
    for name, args, mode in [('STAND', (y.OP_STAND, 2, a), a), ('RESTORE', (y.OP_RESTORE, 2), default),
                           ('TRY', (y.OP_TRY, 2, a, default, 9, 64), 128 + a)]:
        e = boot(im)
        if name == 'RESTORE':
            step(e, req=tune.request(y.OP_STAND, 1, a), new=False)
        for i in range(32):
            step(e)
        counts = Counter()
        for n in range(64):
            assert field(e, t.T_N) == 4*n and four(e) == centre
            for new in [False, True]:
                u = copy.deepcopy(e)
                step(u, minus, tune.request(*args), new)
                assert u.can[y.NOW] == mode and four(u) == centre and field(u, t.T_N) == 0
                counts[field(u, t.T_SETTLE)] += 1
            if n < 63:
                step(e, plus)
        print(name, '128/128 unchanged, window empty. Settle:', dict(counts))
    u = copy.deepcopy(e)
    step(u, minus)
    assert four(u) != centre
    print('Control with 63 old, 1 opposite, no mode change:', normal(four(u)))
    for i in range(100):
        step(e, speed=40)
    for i in range(32):
        step(e, minus)
    print('After 100 ineligible + 32 settling, count byte', field(e, t.T_N))
    step(e, minus)
    print('Next opposite sample', normal(four(e)))
    e = boot(im)
    for i in range(32):
        step(e)
    totals = Counter()
    for n in range(1, 64):
        step(e)
        if n not in (1, 2, 4, 8, 16, 32, 63):
            continue
        for bit in range(80):
            u = copy.deepcopy(e)
            if bit < 72:
                u.kam[t.T_SUMS-t.KAM[0] + bit//8] ^= 1 << (bit % 8)
            else:
                u.can[t.T_CHECK] ^= 1 << (bit % 8)
            step(u)
            assert four(u) == centre and field(u, t.T_N) == 4
            totals[u.can[t.T_THROWN]] += 1
        print('Count', n, 'cumulative thrown per case', dict(totals))
    assert totals == {0:6, 1:554}


def maps(orig):
    reg = json.loads(Path('ecu/tel_releases.json').read_text())
    gate = json.loads(Path('ecu/preflash.json').read_text())
    images = []
    assert hashlib.sha256(orig).hexdigest() == mi.ORIGINAL_SHA256
    for i in ('11', '12', '13', '14'):
        spec = reg[i]
        im = bytes(mi.shaped(orig, spec['recipe'])[0])
        assert hashlib.sha256(im).hexdigest() == spec['sha256']
        image = pf.Image(im, orig)
        image.recipe = spec['recipe']
        result = pf.places(image, None, None)
        assert result[0]
        record = gate[spec['sha256']]
        assert pf.refusal(spec['sha256']) is None and len(record['checks']) == len(pf.CHECKS) == 59
        assert record['recipe'] == spec['recipe'] and result[2]['flash'] == record['budget']['flash']
        print(i, result[1])
        images.append(im)
    old, im = images[-2:]
    assert reg['14']['sha256'] == SHA and gate[SHA]['before'] == reg['13']['sha256']
    v = gate[SHA]
    print('Stored only:', len(v['checks']), v['passed'], v['format'])
    print('13-14 delta', sum(a != b for a, b in zip(old, im)), 'RESTORE', hex(pf.restore_at(old)), hex(pf.restore_at(im)))
    print('Warm curve', mi.warm_curve(old), mi.warm_curve(im))
    for fn, axis in [(sm.grid, sm.RPM), (sm.closed_grid, sm.CLOSED_RPM)]:
        loads = sm.LOAD if fn == sm.grid else sm.closed_load(im)
        if fn == sm.closed_grid:
            print('Closed values below compare column indices. Axis changed.')
        print([(r, l, y-x) for r, row1, row2 in zip(axis, fn(old), fn(im)) for l, x, y in zip(loads, row1, row2) if x != y])
    assert sm.air_grid(old) == sm.air_grid(im)
    assert mi.own_idle(14) == centre
    print('Slot-eligible entries', sum(bool(im[0x775b + i] & 2) for i in range(t.CODES_N)))
    spark(old, im)
    return im


def writer(im):
    """Run the original table writer inside R14 and pass its ten slots to the sender."""
    import m59ecu
    ecu = m59ecu.Ecu(im, company=False)
    ecu.power()
    cpu, ram = ecu.cpu, ecu.m
    ram[0x18:0x1a] = (0x01e0).to_bytes(2, 'little')

    def call(pc):
        cpu.pc = pc
        cpu.push(0x7000)
        assert cpu.run(stop=[0x7000], limit=2500) == 0x7000
    locs = (0xc884, 0xc994, 0xcd6e, 0xcd6f, 0xd26e, 0xc803, 0xc825, 0xc913, 0xc935, 0xca8c, 0xca8d, 0xd279)
    found = []
    for i in range(t.CODES_N):
        call(0x2ff4)
        ram[0xe0], ram[0xe1], ram[0xe5] = i, 0, 1
        call(0x3137)
        if ram[t.FREEZE_N]:
            found.append(i)
    print('Writer filed', len(found), 'of', t.CODES_N)
    assert found == [i for i in range(t.CODES_N) if im[0x775b + i] & 2]
    call(0x2ff4)
    indices = [4, 5, 6, 7, 60, 18, 19, 20, 21, 22]
    slots = []
    for j, i in enumerate(indices):
        for k, a in enumerate(locs):
            ram[a] = 50 + 13*j + k
        ram[0xe0], ram[0xe1], ram[0xe5] = i, 0, 1
        call(0x3137)
        slot = bytes([i, 1] + [ram[a] for a in locs[:9]] + [im[0x775b + i]] + [ram[a] for a in locs[9:]] + [j])
        assert ram[t.FREEZE + 16*j:t.FREEZE + 16*(j + 1)] == slot
        slots.append(slot)
    # Isolated pass hook, synthetic pending records, no board or complete engine.
    e = boot(im)
    recs = [(i, 0x41, 1, 1) for i in indices]
    mem = {**t.fault_cells(recs, table=lambda i: im[t.CODES + i*5:t.CODES + i*5 + 5]), **t.freeze_cells(slots, thrown=7)}
    rows = []
    for n in range(140):
        mem[t.SHOWN] = rows[-1].raw[2] if rows else 255
        mem[b.TURN] = b.FAULT_PAGE - 1
        e.run(burst=(3 + 4*n) % 16, cells=mem)
        raw = b._bytes(e, b.REST)
        assert b._asked(e, b.REST) and raw[0] >> 4 == b.FAULT_PAGE
        _, page, _, f = ec.busframes.fields_of(b.REST, raw)
        rows.append(SimpleNamespace(page=page, fields=f, t=n * 0.36, raw=raw))
    assert ec.freeze_frames(rows) == (dict(enumerate(slots)), 10, 7)
    assert [r.raw[2] for r in rows[:70]] == [i + 64*p for i in range(10) for p in range(3)] + list(range(192, 232))
    print('R14 frame sender and decoder agree on 10/10 stable slots')
    # Positive record count, zero slots, nonzero discarded-window counter.
    recs = [(0x6a, 0x41, 1, 1)]
    assert not im[0x775b + 0x6a] & 2
    mem = {**t.fault_cells(recs, table=lambda i: im[t.CODES + i*5:t.CODES + i*5 + 5]),
         **t.freeze_cells([], thrown=7)}
    readings = []
    for n in range(6):
        mem[t.SHOWN] = readings[-1].raw[2] if readings else 255
        mem[b.TURN] = b.FAULT_PAGE - 1
        e.run(burst=(3 + 4*n) % 16, cells=mem)
        raw = b._bytes(e, b.REST)
        assert b._asked(e, b.REST)
        _, page, _, f = ec.busframes.fields_of(b.REST, raw)
        readings.append(SimpleNamespace(page=page, fields=f, t=n * 0.36, raw=raw))
    print('One record, zero slots, thrown=7', ec.freeze_frames(readings))
    assert ec.freeze_frames(readings) == ({}, None, None)
    for records, held in [(1, 1), (3, 3), (10, 10)]:
        print('Nominal cycle and two cycles [s]', records, held, round(.36*(3*records + 4*held), 2), round(.72*(3*records + 4*held), 2))


def spark(old, im):
    for rpm in (3000, 4000, 4600, 5000):
        def change(at):
            return .75*(pf.looked_up(im, at, rpm//40, 30)-pf.looked_up(old, at, rpm//40, 30))
        warm = .75*(mi.warm_at(im, 144)-mi.warm_at(old, 144))
        print('A6 30, rpm, main and closed deltas, closed with IAT 60 C', rpm,
              change(mi.SPARK_MAP), change(mi.IDLE_TABLE), change(mi.IDLE_TABLE) + warm)
    for image in (old, im):
        a, c, v, l = sm.grid(image), sm.closed_grid(image), sm.curve(image), sm.closed_load(image)
        print('Closed loads', l)
        def delta(r, u):
            return sm.closed_step(a, c, v, r, u, l)
        print('Main minus closed before air and coolant', [(r, u, delta(r, u)) for r, u in
              [(2000, 22), (2000, 24), (3000, 26), (4000, 30), (4600, 30), (5000, 30)]])
        grid = [delta(r, u) for r in range(1800, 4001, 40) for u in range(26, 41)]
        print('A6 26 to 40', len(grid), min(grid), max(grid))
        air, best = sm.air_grid(image), sm.best_grid(image)
        margin = [sm.after_best(a, air, best, r, u, temp)*.75 for r in range(1800, 4001, 40)
                for u in range(21, 40) for temp in (0, 10, 20, 40, 60)]
        print('Model margin to best, minimum in', len(margin), 'points', min(margin))


def main():
    if '--logs' in sys.argv:
        sys.argv.remove('--logs')
        observed()
    if len(sys.argv) > 1:
        im = maps(Path(sys.argv[1]).read_bytes())
        with t.tel9(), t.target():
            boundary(im)
            writer(im)


def first():
    cells = dict(own1=129, own2=127, own3=138, own4=130, scan=(t.SCAN_TABLE[0] + 12) & 255, trial_now=49)

    def fixed(k, thrown):
        f = dict(faults=1, fault_i=0, fault_part=(k//36) % 3, fault_code=0x0327,
               fault_state=65, fault_count=1, fault_obd=1, fault_entry=0x6a)
        return bytes([(b.FAULT_PAGE << 4) | (k & 15)]) + t.encode2(5, f)[1:]
    for src, f, fn, thr in [(t.SRC_IMAGE, centre, fl.fault_page, 0),
            (t.SRC_IMAGE, centre, fl.fault_page, 1),
            (t.SRC_SAVED, centre, fl.fault_page, 0),
            (t.SRC_IMAGE, (130, 138, 130, 126), fl.fault_page, 0),
            (t.SRC_IMAGE, centre, fixed, 0)]:
        with patch.object(fl, 'status', return_value=t.state6(f, src, 14)), patch.object(fl, 'fault_page', fn):
            code, txt, why = fl.look(fl.capture(cells=cells, release=14, thrown=thr), release=14)
        print('First look', t.SOURCES[src], normal(f), fn.__name__, thr, txt.splitlines()[-1])
        print(*[s.strip() for s in txt.splitlines() if 'fault page' in s or 'thrown' in s or '0x6B2 the four' in s])
        assert code == int(thr != 0)


def freezes():
    # Simulate an empty page and a replacement in an occupied slot.
    # Run the same bytes through the CLI decoder and the live State.

    def emit(**fields):
        ms = 360*(len(rows) + 1)
        data = bytes([(b.FAULT_PAGE << 4) | 3]) + t.encode2(5, fields)[1:]
        _, page, _, f = ec.busframes.fields_of(b.REST, data)
        rows.append(SimpleNamespace(page=page, fields=f, t=ms/1000))
        state.feed(canlog.Frame(ms, b.REST, data), ms/1000)

    def reset():
        rows.clear()
        st = lp.livepage.State()
        st.feed(canlog.Frame(0, 0x6B2, t.state6(centre, t.SRC_IMAGE, 14)), 0.)
        return st

    def cycle(slot, only=(0, 1, 2, 3)):
        for j in (0, 1, 2):
            emit(faults=1, fault_i=0, fault_part=j, fault_code=0x1240 if slot[0] == 7 else 0x0304,
                 fault_state=65, fault_count=1, fault_obd=1, fault_entry=slot[0])
        for c in only:
            emit(faults=1, fault_i=0, fault_part=3, slot=0, chunk=c, slots=1, slot_bytes=slot[c*5:c*5 + 5])
    rows = []
    state = reset()
    A, B = lp.TheFaultsTile.SLOT, lp.TheFaultsTile.OTHER
    cycle(A)
    cycle(A)
    assert ec.freeze_frames(rows)[0] == {0:A}
    for _ in range(2):
        emit(faults=0, fault_i=255, cleared=1)
    print('After empty, CLI', ec.fault_memory(rows), ec.freeze_frames(rows), 'live', state.freeze())
    assert ec.fault_memory(rows)[0] == 0 and ec.freeze_frames(rows)[0] == {0:A} and not state.freeze()[0]
    state = reset()
    cycle(A)
    cycle(A)
    cycle(B)
    cycle(B, (0, 1))
    M = ec.freeze_frames(rows)[0][0]
    shown = state.snapshot(rows[-1].t)['records'][0]
    print('Mid replacement, A / B / reported rpm', *[ec.freeze_figures(q)['rpm'] for q in (A, B, M)], shown)
    assert M == B[:10] + A[10:] and M not in (A, B) and shown['freeze_state'] == 'read'
    for c in (2, 3):
        emit(faults=1, fault_i=0, fault_part=3, slot=0, chunk=c, slots=1, slot_bytes=B[c*5:c*5 + 5])
    assert ec.freeze_frames(rows)[0] == {0:B}
    print('Complete replacement correct')


def observed():
    import closedflag as cf
    import statistics
    for num in (140, 138, 137, 136):
        name = next(Path('test/fixtures').glob(f'{num}_*.txt'))
        z = cf.read(str(name))
        a = [(t, r, u, p-q) for t, r, u, q, p in z['sides'] if u is not None and r >= 1800]
        print(num, len(a))
        for lo, hi in [(22, 26), (26, 41), (41, 48)]:
            for bot, top in [(1800, 4001), (4001, 4600), (4600, 7000)]:
                s = [p for _, r, u, p in a if bot <= r < top and lo <= u < hi]
                print(lo, hi, bot, top, len(s), sum(abs(p) > 4 for p in s), statistics.median(s) if s else '-')


if __name__ == "__main__":
    first()
    freezes()
    main()
