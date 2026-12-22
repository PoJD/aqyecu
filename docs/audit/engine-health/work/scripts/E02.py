"""Offline R6 trim checks. From the pinned root run python3 -IB /.../E02.py."""
from copy import deepcopy
from itertools import permutations, product
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path.cwd() / 'ecu'))
import m59tel as t
import cylfuel as cf

B = (128, 138, 134, 128)
order = (1, 3, 4, 2)
zero = (0,) * 4
offset = 0xC770 - t.KAM[0]


def count(w):
    signed = int.from_bytes((w & 65535).to_bytes(2, 'little'), 'little', signed=True)
    return 128 + max(-127, min(127, signed // 16))


def legal(v):
    return sum(v) == 528 and all(124 <= x <= 140 and abs(x - b) <= 4
                                 for x, b in zip(v, B))


def reference(sums, v):
    i, j = sums.index(max(sums)), sums.index(min(sums))
    after = tuple(x + (k == i) - (k == j) for k, x in enumerate(v))
    if (sums[i] - sums[j]) * 10 >= 3 * 16 * 256 and legal(after):
        return (i, j), after
    return None, v


def arithmetic():
    for w in range(65536):
        assert t.trim_count(w) == count(w)
    valid = moves = tested = 0
    for v in product(range(124, 141), repeat=4):
        assert t.trim_near(v, B) == legal(v)
        if not legal(v):
            continue
        valid += 1
        for i, j in permutations(range(4), 2):
            for d in (1228, 1229, 1230, 65024):
                sums = [256 + d // 2] * 4
                sums[i], sums[j] = 256 + d, 256
                move, _ = reference(sums, v)
                assert t.trim_move(sums, v, B) == move
                tested += 1
                moves += move is not None
    assert not t.trim_near((128, 131, 133, 128), B)
    print('words 65536 tuples', 17**4, 'legal', valid, 'decisions', tested, 'steps', moves)


def status(raw):
    s = t.status6(raw)
    assert s['whole'] and s['release'] == 6 and s['source'] == 'IMAGE'
    return tuple(s['four'])


def sample(e, words=zero, **gates):
    e.batch += 1
    e.run(burst=3, cells=t.trim_cells(e.batch, words, **gates))
    e.writes.clear()
    return struct.unpack_from('<4HBxB', e.kam, offset)


def desk():
    maps = t.desk_maps()
    for addr, b in zip(t.DESK_MAPS.values(), B):
        maps[addr + t.MAP_IDLE] = b
    flash = t.place(second=True, data=bytes.fromhex('8C 0F 06 00 1E 00'))
    e = t.Ecu6(flash, maps)
    e.burst()
    e.crank = True
    e.burst()
    e.run(burst=1)
    e.batch = 0
    assert status(e.status()) == B
    for i in range(1, 33):
        assert sample(e) == (*zero, 0, i)
    for rpm, speed, coolant in product((29, 30, 31), (0, 1), (0, 255)):
        ok = rpm <= 30 and speed == 0
        assert sample(deepcopy(e), rpm=rpm, speed=speed, coolant=coolant) == (
            (128, 128, 128, 128, 1, 32) if ok else (*zero, 0, 0))
    return e


def window(e, seq):
    v = status(e.status())
    sums = [0] * 4
    for n, words in enumerate(seq, 1):
        sums = [x + count(y) for x, y in zip(sums, words)]
        assert sample(e, words) == (*sums, n % 256, 32)
        move, expected = reference(sums, v) if n == 256 else (None, v)
        assert status(e.status()) == expected
    assert n == 256
    return move


def sweep(start):
    # Odd multiplier permutes all 16-bit words across four slots.
    e = deepcopy(start)
    steps = 0
    for base in range(0, 65536, 1024):
        seq = [tuple((i * 40503) % 65536 for i in range(k, k + 4))
               for k in range(base, base + 1024, 4)]
        steps += window(e, seq) is not None
    print('interpreter words 65536 windows 64 steps', steps)


def boundaries(start):
    for d in (1228, 1229, 1230):
        seq = [(0, 80 if k < d - 1024 else 64, 0, 0) for k in range(256)]
        assert window(deepcopy(start), seq) == ((1, 0) if d >= 1229 else None)
    vectors = [(32767, -32768, 0, 16), (-32768, 0, 16, 32767),
               (0, 256, 256, 0), (-2033, -2032, 2031, 2032)]
    for v in vectors:
        window(deepcopy(start), [v] * 256)
    for words, steps in [((0, 256, -256, 0), 2), ((256, 0, 0, -256), 4)]:
        e = deepcopy(start)
        for k in range(steps + 1):
            assert bool(window(e, [words] * 256)) == (k < steps)
    print('gates 12 boundary windows 15')
    for words in ((0, 79, 0, 0), (0, 64, -1, 0)):
        evals = [(n, c, w / 256) for n in range(256) for c, w in zip(order, words)]
        track = cf.trim_replay(evals, dict(zip(order, B)), dict.fromkeys(order, 0))
        sim = window(deepcopy(start), [words] * 256)
        assert bool(sim) != (len(track) > 1)
        print(words, 'replay steps', len(track) - 1, 'interpreter indices', sim)


def faults(start):
    e = deepcopy(start)
    for i in range(1, 256):
        assert sample(e) == (*([128 * i] * 4), i, 32)
    changed = []
    for bit in range(-1, 64):
        x = deepcopy(e)
        if bit >= 0:
            x.kam[offset + bit // 8] ^= 1 << (bit % 8)
        sums = sample(x)[:4]
        expected = [32640] * 4
        if bit >= 0:
            expected[bit // 16] ^= 1 << (bit % 16)
        assert sums == tuple((v + 128) % 65536 for v in expected)
        after = status(x.status())
        assert reference(sums, B)[1] == after
        assert status(t._boot_state(x.flash, x.kam, x.extra)[0]) == after
        if after != B:
            changed.append(bit)
        if bit in (-1, 27, 31):
            print('bit', bit, 'sums', sums, 'live and reboot', after)
    assert changed == [16 * i + k for i in range(4) for k in range(11, 16)]
    print('changed and retained', len(changed), 'of 64')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    arithmetic()
    with t.tel8():
        settled = desk()
        sweep(settled)
        boundaries(settled)
        faults(settled)
