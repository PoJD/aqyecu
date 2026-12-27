"""Public R6 offline restart checks. Run with python3 -IB from pinned aqyecu."""
import sys
import unittest
from pathlib import Path
from collections import Counter

if not __debug__:
    raise RuntimeError("Run without -O")
sys.path.insert(0, str(Path.cwd() / "ecu"))
import test_m59tel as tests
import m59tel as t

B = (128, 138, 134, 128)
S = (130, 136, 134, 128)
T = (128, 131, 133, 128)  # manual case from Tel8 unit test
L = (128, 139, 133, 128)
M = (128, 140, 132, 128)
image = ("IMAGE", B)
saved = ("SAVED", S)
counts = Counter()


def check(e, want):
    st = t.status6(e.status())
    assert st["whole"] and st["release"] == 6 and not st["rejected"], st
    assert (st["source"], st["four"]) == want, (st, want)


def record(generation, kind, four):
    data = bytes([0x6A, 0x8C, 0x0F, generation, kind, *four])
    # Polynomial long division, independently of the project byte routine.
    value = int.from_bytes(data, "big") << 8
    while value.bit_length() > 8:
        value ^= 0x107 << (value.bit_length() - 9)
    return data + bytes([value])


def boot(kam, expected):
    e = t.Ecu6(code, maps, kam)
    e.burst()
    check(e, expected)
    return e


def prefixes(e, before, previous, after, offset, raw, category):
    writes = e.kam_writes()
    addresses = [a - 0xC700 for a, _ in writes]
    slot = [a for a in addresses if a < 32]
    assert slot == [offset + x for x in (*range(10), 0)]
    seal = len(addresses) - addresses[::-1].index(offset)
    assert e.kam[offset:offset+10] == raw
    partial = bytearray(before)
    for n in range(len(writes) + 1):
        boot(partial, previous if n < seal else after)
        counts[category, "old" if n < seal else "new"] += 1
        if n < len(writes):
            a, v = writes[n]
            partial[a - 0xC700] = v
    assert partial == e.kam


def manual():
    for initial, previous, offset, gen in (
        (empty, image, 0, 1),
        (record(1, 1, S) + empty[10:], saved, 16, 2),
        (record(254, 2, B) + bytes(6) + record(255, 1, S) + empty[26:], saved, 0, 1),
    ):
        for op, data, kind, after in (
            (t.OP_SAVE, T, 1, ("SAVED", T)),
            (t.OP_RESTORE, None, 2, image),
        ):
            e = boot(initial, previous)
            e.request(t.request6(t.OP_SET, L, 1))
            check(e, ("TEMP", L))
            boot(e.kam, previous)
            before = bytes(e.kam)
            e.request(t.request6(op, data, 2))
            check(e, after)
            prefixes(e, before, previous, after, offset, record(gen, kind, after[1]), t.OPS[op])


def learned():
    e = boot(empty, image)
    e.crank = True
    e.burst()
    e.run()
    for i in range(1, 801):
        before = bytes(e.kam)
        e.run(burst=i % 16, cells=t.trim_cells(i, (0, 256, -256, 0)))
        if i in (288, 544):
            prior, current, offset, gen = (B, L, 0, 1) if i == 288 else (L, M, 16, 2)
            prefixes(e, before, ("IMAGE", prior), ("IMAGE", current), offset,
                     record(gen, 2, current), "step")
        if i in (287, 288, 544, 800):
            expected = ("IMAGE", B if i < 288 else L if i < 544 else M)
            check(e, expected)
            boot(e.kam, expected)
    e.boot()
    e.burst()
    check(e, ("IMAGE", M))
    for _ in range(200):
        e.burst()
    before = bytes(e.kam)
    e.request(t.request6(t.OP_RESTORE, None, 1))
    check(e, image)
    prefixes(e, before, ("IMAGE", M), image, 0, record(3, 2, B), "RESTORE")


if __name__ == "__main__":
    names = unittest.defaultTestLoader.getTestCaseNames(tests.Tel8)
    suite = unittest.TestSuite(tests.Tel8(n) for n in names if "readme" not in n)
    assert unittest.TextTestRunner().run(suite).wasSuccessful()
    with t.tel8():
        code = t.place(second=True, data=bytes.fromhex("8C 0F 06 00 1E 00"))
        maps = t.desk_maps()
        for addr, b in zip(t.DESK_MAPS.values(), B):
            maps[addr + t.MAP_IDLE] = b
        empty = bytes(128)
        manual()
        learned()
        print(counts, sum(counts.values()))
