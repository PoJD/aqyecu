#!/usr/bin/env python3
"""A035. Read-only image, grid, coil, timing and speed replays for R19 build 3.

From the project root run python3 -IB with the original as the first argument.
The default checks the bytes, the stored record and an integer grid. Additional
experiments run only in simulated RAM. They create no image or gate report.
"""
from bisect import bisect_right
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("ecu").resolve()))
import m59bus
import m59img as im
import m59tune as tune
import preflash as pf
import sparkmap

KEPT = [0] * tune.CELLS
KEPT[1:4] = [-2, -1, -1]
KEPT[14] = KEPT[17] = -2
FINAL = "5588b504565bbcd9f2665c449305631e222876d92d0dae2a041614e2e3cba582"
OLD = "b45f7c414c3bcd46d2f6077bb7c04fc27dbf575d17a7d6bf537cb50cc52f53c7"
RELS = json.loads(Path("ecu/tel_releases.json").read_text())


def build(original, release):
    r = RELS[str(release)]
    rom = bytes(im.shaped(original, r["recipe"])[0])
    assert hashlib.sha256(rom).hexdigest() == r["sha256"] == (FINAL if release == 19 else OLD)
    image = pf.Image(rom, original)
    image.recipe = r["recipe"]
    return image


def cells(axis, value):
    """Lower index and the two integer weights. Clamp at both ends."""
    x = min(axis[-1], max(value, axis[0]))
    i = min(len(axis) - 2, bisect_right(axis, x) - 1)
    return i, (axis[i+1] - x, x - axis[i])


def lookup(rows, rpm, load):
    i, r = cells(sparkmap.RPM, rpm)
    j, a = cells(sparkmap.LOAD, load)
    return sum(rows[i+u][j+v] * r[u] * a[v]
               for u in (0, 1) for v in (0, 1)) // (sum(r) * sum(a))


def correction(rpm, a6):
    # R18 retained common row. Interpolate in sixteenths, then weight by load.
    i, w = cells((65, 75, 100, 115, 125, 140, 155), rpm // 40)
    row = (0, 0, -2, -1, -1, 0, 0)
    q = 16 * (row[i] * w[0] + row[i+1] * w[1]) // sum(w)
    return (q * min(28, max(0, a6 - 110)) // 28 + 8) // 16


def grid(old, new):
    x, y = [sparkmap.grid(image.img) for image in (old, new)]

    def delta(rpm, a6):
        return lookup(y, rpm, a6) - lookup(x, rpm, a6) - correction(rpm, a6)

    nodes = [(r, a) for r in sparkmap.RPM for a in sparkmap.LOAD]
    changed = sum(lookup(x, *pt) != lookup(y, *pt) for pt in nodes)
    assert changed == 27 and all(delta(*pt) == 0 for pt in nodes)
    g = {(r, a): delta(r, a) for r in range(3000, 6201, 40) for a in range(110, 151)}
    counts = Counter(g.values())
    higher = sum(d > 0 and 5000 <= r <= 5400 for (r, a), d in g.items())
    print("changed nodes", changed, "common-row residual", counts, "earlier 5000-5400", higher)
    assert counts == {-1: 198, 0: 2883, 1: 240} and higher == 37
    assert counts == tune.fold_between(x, y, KEPT, range(3000, 6201, 40), range(110, 151))
    for pt in ((4000, 147), (4080, 152), (4120, 148), (4320, 151),
               (5000, 129), (5280, 146), (5320, 145), (4600, 147)):
        print("rpm A6 delta", *pt, delta(*pt))


def inspect(old, new):
    gate = json.loads(Path("ecu/preflash.json").read_text(encoding="utf-8"))[FINAL]
    assert gate["recipe"] == new.recipe and gate["before"] == OLD and gate["changes"] == ["maps"]
    assert gate["format"] == 17 and gate["passed"] and len(gate["checks"]) == 75
    assert all(c["run"] and c["passed"] for c in gate["checks"])
    assert [c["check"] for c in gate["checks"]] == [name for name, _, _ in pf.CHECKS]
    for image in (old, new):
        result = pf.places(image, None, None)
        assert result[0], result
        print("release", image.release, hashlib.sha256(image.img).hexdigest(), result[1])
    assert result[2]["flash"] == gate["budget"]["flash"]
    assert im.idle_air_of(old.img) == im.idle_air_of(new.img) == 0x7800
    assert pf.own_cells(new) == {14: -2, 17: -2}
    source = m59bus.image_code()
    frozen = im.tel9_code(9)
    call = set(range(im.FUELSEL_CALL_AT, im.FUELSEL_CALL_AT + len(im.FUELSEL_CALL)))
    assert set(frozen) - set(source) == call
    assert all(frozen.get(k) == v for k, v in source.items())
    assert all((new.orig[k], new.img[k]) == v for k, v in frozen.items())
    print("assembled positions", len(source), "plus wrapper call", len(call))
    a, b = [im.RECIPES[i.recipe] for i in (old, new)]
    assert {k for k in set(a) | set(b) if a.get(k) != b.get(k)} == {"cells", "code", "tune", "fuelsave"}
    other = lambda r: {k: v for k, v in r["cells"].items()
                       if not im.SPARK_MAP_DATA <= k < im.SPARK_MAP_DATA + 256}
    assert other(a) == other(b)
    print("bank 9 positions", [sum(k // 16384 == 9 for k in im.tel9_code(n)) for n in (8, 9)])
    rows = gate["budget"]["passes"]
    held = [p for p in rows if "held" in p["load"]]
    overhead = [round(p["now"] - p["was"], 2) for p in held]
    print("stored passes", len(rows), "held", len(held), "ms over stock", min(overhead), max(overhead))
    print("narrowest", min(rows, key=lambda p: p["may"] - p["now"]))
    assert all(p["now"] <= p["may"] for p in rows)
    grid(old, new)


def configured(image):
    # The only injected state is the known December 29 R18 tuning record.
    # This is simulated RAM. There are no CAN requests to a real device.
    boot = pf.engine(image.img)
    ram = bytearray(boot.ram())
    if image.release == 18:
        off = tune.KEPT_AT - pf.m59ecu.RAM[0]
        ram[off:off+tune.SIZE] = tune.record(KEPT, kind=tune.KEPT, release=18, base=1)
    e = pf.on_maps(image.img, own=True, kept=ram)
    rec = pf.record(e, image)
    want = KEPT[:] if image.release == 18 else [0] * tune.CELLS
    want[14] = want[17] = -2
    assert rec["whole"] and list(rec["cells"]) == want and rec["set"] == 1, rec
    assert not rec["fell"] and not e.resets
    return e


def coils(image, short):
    e = configured(image)
    print("boot", image.release, pf.record(e, image), flush=True)
    for rpm, load in ((4000, 140), (4080, 143), (4120, 140), (4320, 144),
                      (5000, 124), (5280, 138), (5320, 138), (4600, 140)):
        e.load, e.analog[pf.PLATE] = load, pf.OPEN
        e.drive(rpm / 40)
        e.crank(pf.centred(rpm))
        e.run((1.50 if rpm == 4000 else 0.6) if short else 2.5)
        e.coils.clear()
        e.fuel = [[], [], [], []]
        trace = Counter()
        for _ in range(32 if short else 60):
            e.run(.01)
            trace[(e.m[0xA4] * 40, e.m[0xA6], e.m[0x9A],
                   int.from_bytes(e.m[tune.APPLIED:tune.APPLIED+1], "little", signed=True),
                   e.m[0x7E], tuple(e.m[pf.CYL_SPARK:pf.CYL_SPARK+4]),
                   tuple(e.m[a] for a in pf.RETARD), pf.tables(e.m))] += 1
        spark = pf.sparks_of(e, 0)
        samples = [sum(int((a + 60) % 720 // 180) == c for _, a in spark) for c in range(4)]
        rec = pf.record(e, image)
        assert not e.resets and rec["whole"] and not rec["fell"]
        print(image.release, "input", rpm, load, "samples", trace.most_common(3),
              "coil means", [round(x, 3) for x in pf.by_turn(e.coils)], "counts", samples,
              "pulses", [len(p) for p in e.fuel], flush=True)



def counted(original, old, new, delay):
    """Native single check without an observer. Delay both pulses, keep the same end."""
    from unittest.mock import patch
    a, b, c, d, z = pf.KNOCKS
    name = next(n for n, f, arg in pf.CHECKS if f is pf.counted)
    levels = ((a[0], a[1] + delay/1000), b, c, d, (z[0], z[1] - delay/1000))
    with patch.object(pf, "KNOCKS", levels):
        result = pf.one((name, new.img, original, (old.img, ("maps",)), pf.settle(new.img), new.recipe))
    print("delay in ms", delay, result[:3])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("--coils", type=int, choices=(18, 19))
    parser.add_argument("--short", action="store_true", help="short dwell on each step")
    parser.add_argument("--delay-ms", type=int, choices=(0, 120, 480), help="native counted test with a delay")
    parser.add_argument("--timing", action="store_true")
    parser.add_argument("--speed", action="store_true")
    parser.add_argument("--owner-desk", action="store_true", help="load the owner's configuration")
    args = parser.parse_args()
    original = args.original.read_bytes()
    if hashlib.sha256(original).hexdigest() != im.ORIGINAL_SHA256:
        parser.error("this is not the reviewed original")
    if args.owner_desk:
        if not pf.m59ecu.extras(beside=str(args.original)):
            parser.error("owner configuration unavailable")
    elif pf.m59ecu.extras():
        parser.error("configuration active, use --owner-desk or the public defaults")
    print("Owner configuration active", bool(pf.m59ecu.extras()))
    pf._original = original
    old, new = build(original, 18), build(original, 19)
    inspect(old, new)
    if args.coils:
        coils(old if args.coils == 18 else new, args.short)
    if args.delay_ms is not None:
        counted(original, old, new, args.delay_ms)
    if args.timing:
        print(pf.in_time_held(new, None, (6150, 3)))
    if args.speed:
        print(pf.slowed(new, None, None))


if __name__ == "__main__":
    main()
