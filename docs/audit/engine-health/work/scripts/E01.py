"""Public R6 source audit. Run from snapshot with a path to the release root."""
import collections
import hashlib
import itertools
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise RuntimeError("Run without -O")
sys.dont_write_bytecode = True
snapshot = "012cae494f1f0b22707f13d6df393759e899edf5"
assert subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == snapshot
release = Path(sys.argv[1]).resolve() / "ecu"
sources = {
    "m59img.py": "21971dfef9a93eeef75b768bbdd7afe0b2c56f44",
    "cylfuel.py": "f5c8683296f9843d2aa64fef5d5fb17cdfd72e16",
    "m59tel.py": "fa0235d408ac57de047a8fe198896e21910b9719",
    "sparkmap.py": "db74cbec30b215882d3228506e228d133eacdc0c",
    "m96asm.py": "e7d7df0e91538fd97b2b26d6e44cc85f119ba745",
    "m96dis.py": "1087e87ad0d588b0aee2a0e0472a17cd9c4ef733",
    "cyl_recipes.json": "4fcc022e5cc522aa6d6887d3fdb38421f72c3a6f",
    "spark_recipes.json": "a24e70bc340b50ae286866642f27693b9cea17e5",
}
later = {"cylfuel.py": "82298a18eec701f0204a60533106013adb5608de",
         "m59tel.py": "1c2228b70e807e905dabcbf24405586a29408931"}


def blob(path):
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


for file, expected in sources.items():
    assert blob(release / file) == expected, file
    assert blob(Path("ecu") / file) == later.get(file, expected), file

sys.path.insert(0, str(release))
import m59img as im
import cylfuel as cyl
import m59tel as tel
import sparkmap
import m96dis as dis

name3 = "cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7"
name6 = "cylb-adv8-swing6-throttle-gate-wot4-air-tel8"
r3, r6 = (im.RECIPES[k] for k in (name3, name6))
for key in ("base", "rows", "idle", "remap", "cells"):
    assert r3[key] == r6[key]
assert (r6["base"], r6["rows"], r6["idle"]) == (-8, {}, None)
assert im.CYL_MASK not in r6["cells"]
assert set(r6["cells"]).isdisjoint(range(im.FUEL_MAP_DATA, im.FUEL_MAP_DATA + 48))
print("main/air", len(sparkmap.cells_of(name6)), len(sparkmap.air_cells_of(name6)))
print("remap", r6["remap"])
for key, value in sorted(r6["cells"].items()):
    print(f"{key:05X}", *value)


def ranges(keys):
    for _, group in itertools.groupby(enumerate(sorted(keys)), lambda p: p[1] - p[0]):
        run = [k for _, k in group]
        yield f"{run[0]:05X}-{run[-1]:05X}"


# Independently reconstruct the expected axes from the stated grid. Supply
# only the calibration prefix needed to exercise the map serializer.
def axis(reg, points):
    return bytes([reg, len(points)] + [b - a for a, b in zip(points, (*points[1:], 256))])


def fuel(rec):
    prefix = bytearray([255]) * im.SUM_ADDR
    head = axis(164, (20, 25, 37, 50, 75, 100)) + axis(166, (36, 43, 50, 60, 70, 90, 110, 130))
    prefix[im.FUEL_MAP:im.FUEL_MAP_DATA] = head
    data = im.cylfuel_bytes(prefix, rec["cylfuel"], save=rec["fuelsave"], trim=rec["trim"])
    for i, c in enumerate((1, 3, 4, 2)):
        p = im.CYL_FUEL_PTRS + i * 2
        a = data[p] + 256 * data[p + 1]
        assert a == im.CYL_FUEL_MAPS[c] and (p | a) % 2 == 0
    meta = bytes(data[a] for a in range(0x6cc8, 0x6cce) if a in data)
    print("release", rec["fuelsave"], "data", meta.hex(), *ranges(data))
    return data


f3, f6 = fuel(r3), fuel(r6)
# Resolve expected overrides separately from final region disjointness.
base = {**im.TELEMETRY4_CODE, **im.CYL_FUEL_CODE}
assert len(base) == len(im.TELEMETRY4_CODE) + len(im.CYL_FUEL_CODE)
for rec, overlay in [(r3, im.TELEMETRY7_CODE), (r6, im.TELEMETRY8_CODE)]:
    common = base.keys() & overlay.keys()
    assert all(base[k][0] == overlay[k][0] for k in common)
    assert {**base, **overlay} == rec["code"]
    print("override", len(common), *ranges(common))
print("cells", *ranges(r6["cells"]))

# Verify the final code including dispatch hooks, loop substitution and
# patch boundaries. Decode only actual blocks, never erased gaps.
code = {}
counts = collections.Counter()


def block(start, data):
    end = start + len(data)
    assert code.keys().isdisjoint(range(start, end))
    assert start // 0x4000 == (end - 1) // 0x4000
    code.update(enumerate(data, start))
    insns = dis.disasm(data, 0, len(data))
    assert sum(i.size for i in insns) == len(data)
    assert all(not i.text.startswith("??") for i in insns)
    counts["insns"] += len(insns)
    for i in insns:
        p = i.off + (i.op == 0xfe)
        op = data[p]
        if not (dis._ALU.get(op & 0xfc, (None, None, 0))[2] == 2 or
                op in (0xc0, 0xc2, 0xc3, 0xc8, 0xc9, 0xca, 0xcb, 0xcc, 0xce, 0xcf)):
            continue
        if op & 3 == 3:
            spec = data[p + 1]
            counts["long" if spec & 1 else "short"] += 1
            counts["base" if spec & 0xfe else "absolute"] += 1
            if spec & 0xfe:
                print(f"indexed {start+i.off:05X}", i.text)
            assert data[p + 2] % 2 == 0, (start, i)
        elif op & 3 == 2:
            counts["indirect"] += 1
    print(f"{start:05X}-{end-1:05X}", len(data), len(insns))


with tel.tel8():
    sel, raw = tel.build_sel()
    first = tel.build(True)
    running = tel.build_pass(True)
    for at, (assembler, data) in [
            (tel.PATCH, first), (tel.PATCH2, tel.build2()),
            (tel.CLEAR_PATCH, tel.build_clear()), (tel.PASS_PATCH, running),
            (tel.PASS_PATCH2, tel.build_pass2()), (tel.TRAMP, tel.build_tramp()),
            (tel.WRAP, tel.build_wrap()), (tel.SEL, (sel, raw)),
            (tel.RING, tel.build_ring(sel.labels["run"])), (tel.TRIM, tel.build_trim(sel))]:
        assert dis.logical(at) == assembler.org
        block(at, data)
    for hooks in (tel.hooks(first[0]), tel.pass_hook(running[0]), tel.run_hook(sel)):
        for at, (old, new) in hooks.items():
            assert bytes(r6["code"][at+i][0] for i in range(len(old))) == old
            block(at, new)
    loop = bytearray(cyl.patch())
    j = tel.CYL_CALL - im.CYL_FUEL_AT
    old, new = tel.wrap_call()
    assert loop[j:j+3] == old
    loop[j:j+3] = new
    block(im.CYL_FUEL_AT, loop)
assert code == {a: new for a, (_, new) in r6["code"].items()}
print("code", len(code), "nonidentity", sum(o != n for o, n in r6["code"].values()), counts)

# Use the larger allowlist envelopes for both idle tables and remap twins.
regions = [set(code), set(f6), set(r6["cells"]), set(range(*im.BALANCE))]
regions += [set(range(a, a + n*m)) for _, a, n, m, _ in im.IGN_TABLES]
regions += [set(range(a, a + 256)) for a in im.THROTTLE_MODELS.values()]
allowed = set.union(*regions)
assert sum(map(len, regions)) == len(allowed) and allowed == im.shaped_cells(name6)
for end in (0x2000, 0x2020):
    coverage = [(0x200, 0x400), (0x500, 0x1b00), (0x1c00, 0x1f00),
                (end, 0xbf00), (0xc000, 0x3c000)]
    assert all(any(lo <= k < hi for lo, hi in coverage) for k in allowed)
print("allowlist", len(allowed), "below BF00", sum(k < 0xbf00 for k in allowed))

# Unchanged inputs cancel. Newly occupied offsets require erased bytes.
def projected(rec, fuel_data):
    return {**fuel_data, **{a: new for a, (_, new) in rec["code"].items()}}


old, new = projected(r3, f3), projected(r6, f6)
assert old.keys() <= new.keys()
assert f6.keys() - f3.keys() == set(range(0x6ccb, 0x6cce))
print("fuel/metadata changes", *ranges(k for k in f6 if f3.get(k, 255) != f6[k]))
print("R3-R6 outside balance", sum(old.get(a, 255) != b for a, b in new.items()))
assert all(r6["code"][k][0] == 255 for k in new.keys() - old.keys() - f6.keys())
changed = {a for a in new if old.get(a, 255) != new[a]}
for lo, hi in [(0x6cc8, 0x6cce), (0x92cc, 0x930e), (0xbe0a, 0xbe4c),
               (0x1fe5c, 0x1fec8), (0x22900, 0x22fec), (0x23000, 0x230c7), (0x23100, 0x2359e)]:
    part = changed.intersection(range(lo, hi))
    print(f"R3-R6 {lo:05X}-{hi-1:05X}", len(part))
    changed -= part
assert not changed
delta = sum(new[a] - old.get(a, 255) for a in new)
# _balance takes away this many units modulo 65536. For two take
# amounts, compare the affected suffix of the shorter filled prefix.
def balance_count(a, b):
    lo, hi = sorted((a, b))
    return (hi + 254) // 255 - lo // 255 if hi > lo else 0


cases = {balance_count(i, (i + delta) % 65536) for i in range(65536)}
print("delta", delta, "balance count possibilities", sorted(cases))
assert 23 in cases
