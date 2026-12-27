"""Public offline checks from manifest aqyecu. No private image or live inputs."""
import cmath
import csv
import math
import hashlib
from itertools import islice
import sys
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / 'ecu'))
import m59tel as t
from m96asm import Cpu

B = (128, 138, 134, 128)


def rows(name):
    with open('docs/engine-health/' + name + '.csv', newline='') as f:
        out = [r for r in csv.DictReader(f) if 109 <= int(r['cap']) <= 114]
    assert [int(r['cap']) for r in out] == list(range(109, 115))
    return {int(r['cap']): r for r in out}


def registers():
    work = rows('cylinder-fuel')
    probe = rows('probe-cylinders')
    z = {}
    for n, r in probe.items():
        assert all(r[k] == work[n][k] for k in ('t0', 'min', 'f1', 'f3', 'f4', 'f2'))
        z[n] = cmath.rect(float(r['mv']), math.radians(float(r['deg'])))
    for ref in (109, 114):
        for cap in (110, 111, 113):
            diff = [round(float(work[cap][k])-float(work[ref][k]), 2)
                    for k in ('d1', 'd2', 'd3', 'd4')]
            print(cap, 'minus', ref, diff)
    for i in (0, .5, 1):
        base = (1-i)*z[109]+i*z[114]
        v = (z[110]-base)/(z[111]-base)
        print('B fraction', i, 'angle', round(math.degrees(cmath.phase(v)), 2))


def split():
    path = Path('test/fixtures/114_tel8r6c14b6_z1.txt')
    digest = hashlib.sha256()
    statuses = []
    tick = prev = 0
    with (Path(sys.argv[1]) if len(sys.argv) > 1 else path).open('rb') as f:
        for raw in islice(f, 0 if len(sys.argv) > 1 else 329999, None):
            digest.update(raw)
            stamp = int(raw[21:25], 16)
            tick += (stamp-prev) % 60001
            prev = stamp
            if raw.startswith(b't6B28'):
                s = t.status6(bytes.fromhex(raw[5:21].decode()))
                assert s['whole'] and s['release'] == 6
                statuses.append((tick, s['source'], s['four']))
    assert digest.hexdigest() == '444d361189672529b312b34b554b00b115fbdecee31929c1a964c5b90e688ffd'
    changes = [i for i in range(1, len(statuses)) if statuses[i][1:] != statuses[i-1][1:]]
    i, = changes
    assert statuses[0][1:] == ('TEMP', B)
    assert statuses[i][1:] == ('IMAGE', (129, 134, 138, 127))
    print('114 tail TEMP, IMAGE, separation ms', i, len(statuses)-i,
          statuses[i][0]-statuses[i-1][0])


def wrapper(raw, speed=20):
    # Execute just the public wrapper for C3. Stop at map dispatch or RET.
    pc = t.m96dis.logical(t.WRAP)
    code = t.build_wrap()[1]
    memory = bytearray(65536)
    memory[pc:pc+len(code)] = code
    memory[t.ST_FLAGS:t.ST_FLAGS+8] = raw
    memory[t.X_REG], memory[t.INDEX] = speed, 1
    cpu = Cpu(memory)
    cpu._push(0)
    cpu.run(pc, {0, t.LOOKUP})
    return 'map' if cpu.pc == t.LOOKUP else cpu.rb(t.R1D)


def status(e):
    s = t.status6(e.status())
    assert s['whole'] and s['release'] == 6 and s['source'] == 'IMAGE'
    return s['four']


def desk():
    maps = t.desk_maps()
    for a, v in zip(t.DESK_MAPS.values(), B):
        maps[a+t.MAP_IDLE] = v
    flash = t.place(second=True, data=bytes.fromhex('8C 0F 06 00 1E 00'))
    e = t.Ecu6(flash, maps)
    e.burst()
    e.crank = True
    e.burst()
    e.run()
    assert status(e) == B and wrapper(e.status()) == 138
    for lost in (False, True):
        x = deepcopy(e)
        x.can[t.ST_BYTES+1] ^= 8
        if lost:
            for j in range(9, 16):
                x.can[59392 + 16*j] = 85
        assert not t.status6(x.status())['whole']
        assert wrapper(x.status()) == 130 and wrapper(x.status(), 37) == 'map'
        for burst in (3, 8):
            x.run(burst=burst)
            s = t.status6(x.status())
            print('lost', lost, 'burst', burst, s['whole'], s['source'], wrapper(x.status()))
            recovered = lost or burst == 8
            assert s['whole'] == recovered
            assert wrapper(x.status()) == ('map' if recovered else 130)
            assert s['source'] == ('FALLBACK' if recovered else 'IMAGE')
    for i in range(1, 288):
        e.run(burst=i % 16, cells=t.trim_cells(i, (0,)*4))
        e.writes.clear()
    assert e.kam[112:121] == bytes.fromhex('807f'*4 + 'ff')
    changed = []
    for bit in range(-1, 64):
        x = deepcopy(e)
        if bit >= 0:
            x.kam[112+bit//8] ^= 1 << (bit%8)
        assert status(x) == B
        x.run(burst=0, cells=t.trim_cells(288, (0,)*4))
        y = t.Ecu6(flash, maps, bytes(x.kam))
        y.burst()
        assert status(x) == status(y)
        if status(y) != B:
            changed.append(bit)
        if bit in (-1, 26, 27):
            print('bit', bit, status(y))
    print('retained changes', len(changed))
    assert changed == [b for b in range(64) if b%16 >= 11]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    registers()
    split()
    with t.tel8():
        desk()
