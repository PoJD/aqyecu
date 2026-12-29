"""Reproduce the R18 transition checks on 154af1ea. Read-only, no ECU access.

Run from repository root with python3 -I docs/audit/engine-health/A029-spark.py ORIGINAL
The assertions characterize this revision, including the observed delay.
"""
from argparse import ArgumentParser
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

HASH = "b45f7c414c3bcd46d2f6077bb7c04fc27dbf575d17a7d6bf537cb50cc52f53c7"
QUIET = dict.fromkeys(pf.RETARDS, 0)
DEFAULT = bytes.fromhex("fe01fe02")
GUARDED = bytes.fromhex("00010002")


def desk(img):
    d = tune.Desk(flash=img)
    d.release = 18
    d.ecu.extra = {**tel.DESK_CELLS, **QUIET}
    d.ecu.burst()
    d.ecu.crank = True
    assert d.read()["whole"] and d.read()["set"] == 1
    assert tune.cyl_bytes(d.read()["cells"], 125, 140) == DEFAULT
    return d


def controls(img):
    with tel.tel9(), tel.target():
        count = 0
        for slot, phase in product(range(4), range(4)):
            d = desk(img)
            # A scheduled refresh, then a fall at each of the four phases.
            for tick in range(phase or 4):
                _, n = d.cyl(125, 140, QUIET, burst=2 + tick, tick=tick)
                assert n == (0 if tick else 4) and d.ecu.can[tune.LIVE] == 136
            high = {**QUIET, pf.RETARDS[slot]: 8}
            terms, n = d.cyl(125, 105, high, burst=6, tick=phase)
            assert n == 4 and bytes(terms) == bytes(4) and not d.ecu.can[tune.LIVE]
            assert d.read()["fell"] and d.read()["whole"]
            assert bytes(d.cyl(125, 140, QUIET, burst=7, tick=0)[0]) == GUARDED
            count += 1
        print("Pulse coincident with drop, sealed", count)
        d = desk(img)
        assert bytes(d.cyl(125, 140, QUIET, burst=2)[0]) == DEFAULT
        assert bytes(d.cyl(125, 105, QUIET, burst=3, tick=1)[0]) == bytes(4)
        assert d.cyl(125, 105, {**QUIET, pf.RETARDS[1]: 8}, burst=4, tick=2)[1] == 0
        assert not d.read()["fell"] and d.read()["whole"]
        assert bytes(d.cyl(125, 140, QUIET, burst=5)[0]) == DEFAULT
        print("Pulse after removal, no latch")
        d.cyl(125, 140, {**QUIET, pf.RETARDS[0]: 8}, burst=6, tick=1)
        idle = {tel.SPEED: 0, tel.X_REG: 20, tel.Y_REG: 40, **QUIET}
        for op, args in ((tune.OP_LOAD, (0,)), (tune.OP_LOAD, (1,)), (tune.OP_KEEP, ())):
            r = d.ask(op, *args, running=True, cells=idle)
            assert r["whole"] and not r["refused"] and r["fell"]
            assert r["set"] == (args[0] if args else 1)
        assert bytes(d.cyl(125, 140, QUIET, burst=7)[0]) == GUARDED
        d.ecu.boot()
        d.ecu.burst()
        r = d.read()
        assert r["whole"] and not r["fell"] and r["kind"] == "KEPT" and r["set"] == 1
        d.ecu.crank = True
        assert bytes(d.cyl(125, 140, QUIET, burst=2)[0]) == DEFAULT
        print("LOAD 0, LOAD 1, KEEP retain latch. Next key retains set and releases latch.")


def speed_fade(img):
    e = pf.on_maps(img, own=True)
    e.load, e.analog[pf.PLATE] = pf.full(3280), pf.OPEN
    e.drive(82)
    e.crank(pf.centred(3280))
    e.run(.7)
    e.run(.0831)
    start = e.time
    e.crank(pf.centred(3240))
    cells = im.own_tune(18)[1]
    stop = pf.CYL_READ + 5
    over = []
    while e.time < start + .08:
        if e.run(start + .081 - e.time, stop=(stop,)) != stop or e.bank != 3:
            continue
        slot, f = e.m[e.cpu.reg(0xe0)], e.cpu.reg(0xf0)
        s, load = e.m[0xa4], e.m[0xa6]
        bound = tune.cyl_bytes(cells, s, min(255, load + tune.CYL_SLACK))
        print("ms, A4, A6, slot, term, bound, tick%4", round((e.time-start)*1000, 3),
              s, load, slot, e.m[f], bound[slot], e.m[tune.TICK] % 4)
        if e.m[f] == 255 and bound[slot] == 0:
            over.append((e.time, slot))
            if slot == 0:
                break
    assert [slot for _, slot in over] == [2, 0] and over[1][0] - over[0][0] > pf.PASS_S
    assert s == 81 and load == 136 and e.m[f:f+2] == b"\xff\xff"
    saved, since = e.save(), len(e.coils)-1
    angles = []
    for clear in (False, True):
        if clear:
            e.back(saved)
            e.m[f:f+2] = bytes(2)  # Only this one sign-extended addend.
        e.run(.05)
        sparks = pf.sparks_of(e, since)
        assert not e.resets and len(sparks) >= 4
        angles.append(sparks[1][1])
        print("Operand cleared", clear, [round(a, 4) for _, a in sparks[:4]])
    print("Paired difference (degrees)", angles[1]-angles[0])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("--routine-only", action="store_true")
    args = p.parse_args()
    if not __debug__ or os.environ.get("M59_DESK_EXTRAS"):
        p.error("Use assertions and the public model without a side file")
    original = args.original.read_bytes()
    assert sha256(original).hexdigest() == im.ORIGINAL_SHA256
    rec = json.loads(Path("ecu/tel_releases.json").read_text())["18"]
    image = im.shaped(original, rec["recipe"])[0]
    assert sha256(image).hexdigest() == rec["sha256"] == HASH
    controls(image)
    if not args.routine_only:
        speed_fade(image)
