"""Read-only reproduction of A028 on PoJD/aqyecu ec23e3c6.
From that root run python3 -I docs/audit/engine-health/A028-replay.py ORIGINAL
No vehicle, adapter, firmware output or desk side file. Assertions document this build.
"""
import argparse
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("ecu").resolve()))
import m59img as im
import m59tel as tel
import m59tune as tune
import preflash as pf

HASH = {16: "133934aa83c4f9aba529064257309a22c955e20a3e0ae9a473f8a713377e4428",
        17: "0c3e085885ab08f37901c7b56571900ec44a97bcc78959522d1f60112c2a3b32"}
FULL = bytes.fromhex("fd01fe02")
ZERO = bytes(4)


def build(orig):
    assert sha256(orig).hexdigest() == im.ORIGINAL_SHA256
    releases = json.loads(Path("ecu/tel_releases.json").read_text())
    gate = json.loads(Path("ecu/preflash.json").read_text())
    images = []
    for n, digest in HASH.items():
        rec = releases[str(n)]
        image = im.shaped(orig, rec["recipe"])[0]
        assert len(image) == 262144 and sha256(image).hexdigest() == digest == rec["sha256"]
        assert (sum(image) - sum(orig)) % 65536 == 0
        chunks = [(0x200, 0x400), (0x500, 0x1b00), (0x1c00, 0x1f00),
                  (0x2020, 0xbf00), (0xc000, 0x3c000)]
        total = sum(sum(image[a:b]) for a, b in chunks) % 65536
        assert total == int.from_bytes(image[0xbf00:0xbf02], "big") == 0xa808
        v = gate[digest]
        assert v["passed"] and v["format"] == 13 and len(v["checks"]) == 62
        assert all(c["passed"] for c in v["checks"])
        print(n, digest, "stored 62/62")
        images.append(image)
    assert v["before"] == HASH[16]
    a, b = images
    delta = {i for i in range(len(b)) if a[i] != b[i]}
    spark = {i for i in delta if 0xb750 <= i < 0xb850}
    expected = {im.spark_cell(r, l) for r in (3600, 3800, 4000, 5000)
                for l in (130, 140, 150, 160, 180) if (r, l) != (3600, 130)}
    assert len(delta) == 1679 and spark == expected and all(b[i]-a[i] == 1 for i in spark)
    for c in v["checks"]:
        if "spark map's moved cells" in c["check"]:
            print(c["words"])
    checks, rows = tune.image_checks(orig, rec["recipe"])
    assert all(ok for _, ok in checks) and len(rows) == 99
    print(len(checks), "image checks,", len(rows), "grid points")
    return b


def desk(img):
    d = tune.Desk(flash=img)
    d.release = 17
    d.ecu.extra = {**tel.DESK_CELLS, 0xCDFB: 0}
    d.ecu.boot()
    d.ecu.burst()
    d.ecu.crank = True
    r = d.read()
    assert r["whole"] and r["set"] == 1 and r["kind"] == "DEFAULT"
    assert [r["cells"][tune.cell_of("cyl", i)] for i in range(1, 5)] == [3, -2, -1, 2]
    return d


def controls(img):
    # 4 sources x 4 pass phases x 5 speeds x 6 loads. Confirm immediate
    # removal of positive terms and retention of any negative terms.
    count = 0
    with tel.tel9(), tel.target():
        for slot, phase, speed, load in product(range(4), range(4),
                                                (75, 85, 100, 125, 154),
                                                (105, 110, 115, 124, 138, 160)):
            d = desk(img)
            cells = d.read()["cells"]
            high = {a: 8 if j == slot else 0 for j, a in enumerate(pf.RETARDS)}
            terms, n = d.cyl(speed, load, high, burst=2, tick=phase)
            want = tune.cyl_bytes(cells, speed, load, True)
            had = any(v & 128 for v in tune.cyl_bytes(cells, speed, load))
            assert n == 4 and bytes(terms) == want and all(v < 128 for v in terms)
            assert d.read()["whole"] and d.read()["fell"] == had
            count += 1
        print("Threshold controls", count)
        for trigger in (None, 2):
            d = desk(img)
            state = dict.fromkeys(range(tune.CYL_TERM, tune.CYL_TERM + 4), 0)
            rows = []
            for k, load in enumerate((140, 105, 105, 105, 105, 140, 140, 140, 140)):
                at = {a: 8 if k == trigger and j == 1 else 0 for j, a in enumerate(pf.RETARDS)}
                tick = d.ecu.kam[tune.TICK - tel.KAM[0]]
                d.spark(125, load, cells=at)
                cpu = d.ecu.run(burst=k+1, cells={tel.X_REG: 125, tel.Y_REG: load, **at, **state})
                state = {a: cpu.m[a] for a in state}
                rows.append((tick % 4, load, bytes(state.values()).hex(), d.read()["fell"]))
            print("Pulse at", trigger, rows)
            assert [r[0] for r in rows] == [i % 4 for i in range(9)]
            assert not any(r[-1] for r in rows)
            end = 2 if trigger else 4
            assert [r[2] for r in rows] == [FULL.hex()]*end + [ZERO.hex()]*(8-end) + [FULL.hex()]


def falling(img):
    # Change the simulated inputs. No forced A6, TICK, calibration or guard.
    e = pf.on_maps(img, own=True)
    e.load, e.analog[pf.PLATE] = pf.full(4600), pf.OPEN
    e.drive(115)
    e.crank(pf.centred(4600))
    e.run(.7)
    e.run(.08)
    start = e.time
    e.load, e.analog[pf.PLATE] = 17, pf.HALF
    stop = pf.CYL_READ + 5
    while e.time < start + .05:
        if e.run(start + .051 - e.time, stop=(stop,)) == stop and e.bank == 3:
            if e.m[e.cpu.reg(0xe0)] == 0 and e.m[0xa6] <= 110:
                break
    else:
        raise AssertionError("no matching ignition read")
    f = e.cpu.reg(0xf0)
    print("Read ms, A4, A6, F0", (e.time-start)*1000, e.m[0xa4], e.m[0xa6], e.m[f:f+2].hex())
    assert e.m[0xa6] == 105 and e.m[f:f+2] == b"\xfd\xff"
    assert bytes(e.m[tune.CYL_TERM:tune.CYL_TERM+4]) == FULL
    saved, since = e.save(), len(e.coils)-1
    angles = []
    for clear in (False, True):
        if clear:
            e.back(saved)
            e.m[f:f+2] = bytes(2)  # only this sign-extended addend, once
        e.run(.032)
        edges = pf.sparks_of(e, since)
        assert not e.resets and len(edges) >= 4
        angles.append(edges[1][1])
        print("Zero term", clear, [(round((t-start)*1000, 4), round(a, 4)) for t, a in edges[:4]])
    print("Earlier by", angles[1]-angles[0], "deg")
    assert 2.0 < angles[1]-angles[0] < 2.5


def period(image, retard):
    # preflash.in_time, plus a matched sustained-retard stress condition.
    rpm = 6150
    e = pf.engine(image, 1000)
    e.drive(rpm/40)
    e.analog[pf.PLATE] = pf.OPEN
    for r in list(range(1500, rpm, 750)) + [rpm]:
        e.load = pf.full(r)
        e.crank(r)
        e.run(.1)
    if retard is not None:
        e.hold(0xcdf9, retard)
    e.run(.4)
    since = e.time
    e.run(2.)
    assert not e.resets
    return pf.passes(e, since)


def timing(orig, img):
    for held in (None, 8):
        was, now = period(orig, held), period(img, held)
        print("CDF9", held, "ms original, R17, increase", was, now, now-was, flush=True)
        assert (now > was + pf.PASS_LIMIT) == (held == 8)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("--timing", action="store_true", help="also run four two-second timing samples")
    args = p.parse_args()
    if not __debug__:
        p.error("assertions required")
    if os.environ.get("M59_DESK_EXTRAS"):
        p.error("use the public model without a side file for this reproduction")
    original = args.original.read_bytes()
    image = build(original)
    controls(image)
    falling(image)
    if args.timing:
        timing(original, image)
