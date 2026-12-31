#!/usr/bin/env python3
"""A036. P0016 at 850f945. Offline only. From the repository root run

python3 -IB docs/audit/engine-health/A036-belt.py [ORIGINAL [--desk]]

Without an original, run the assembled hook up to the two factory calls
and test the page code separately with synthetic fault records.
With it, also exercise real filing, healing and full memory in the R20 build.
--desk adds a slower pin-to-page simulation with a retained-RAM restart.
No disk image, car access, gate verdict or claim of mechanical diagnosis.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path("ecu").resolve()))
import m59bus
import m59ecu
import m59img
import m59tel as t
import m59try
import preflash as pf

SHA = "816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62"
FILE, HEAL, END = 0x33A0, 0x3601, 0xCF5B


def rig(rom, used=0):
    """Isolate one bank 7 call. Interrupts and peripherals do not advance."""
    e = m59ecu.Ecu(rom, company=False)
    e.power()
    e.wb(0xE040, 0x37)
    m = e.m
    m[0x18:0x1A] = (0xDFFE).to_bytes(2, "little")
    m[0xC30E:0xC310] = (0xC12E + 16 * used).to_bytes(2, "little")
    for n in range(used):  # synthetic occupied slots, no 0x56
        a = 0xC12E + n * 16
        m[a:a+3] = bytes((n, 0x51, 0x51))
    return e


def look(e, edge, rpm=20, turns=85, faults=0, flags=0, real=False):
    m, c = e.m, e.cpu
    m[0xC4F2], m[0xA4], m[0xA9], m[0xC0F8], m[0x88] = edge, rpm, turns, faults, flags
    c.pc, c.due = 0xCF54, 1 << 50
    pc = c.run(stop={FILE, HEAL, END}, limit=400)
    result = None
    if pc != END:
        assert m[0xE0:0xE2] == b"\x56\x00"
        result = m[0xE5] if pc == FILE else 0
        if not real:
            m[0xC0F9] = (m[0xC0F9] & 254) | int(pc == FILE)
            c.pc = c.pop()
        assert c.run(stop={END}, limit=5000) == END
    assert e.bank == 7 and c.sp == 0xDFFE
    return result


def boundary(rom):
    e = rig(rom)
    for edge in range(256):
        kind = 2 if edge < 94 else 1 if edge > 119 else None
        assert [look(e, edge) for _ in range(26)] == [None]*24 + [kind, None]
        assert look(e, 105) == (0 if kind else None)
    for key in ("rpm", "turns", "faults", "flags"):
        for v in range(256):
            allowed = dict(rpm=13 <= v < 75, turns=v in (85, 170),
                           faults=not v & 3, flags=not v & 4)[key]
            m = e.m
            m[0xD616] = 24
            assert look(e, 93, **{key: v}) == (2 if allowed else None)
            assert m[0xD616] == 0
            m[0xC0F9] |= 1
            assert look(e, 105, **{key: v}) == (0 if allowed else None)
            m[0xC0F9] &= 254
    assert [look(e, x) for x in [93, 120]*12 + [120]] == [None]*24 + [1]
    assert look(e, 93) is None and look(e, 105, rpm=75) is None
    assert e.m[0xC0F9] & 1 and look(e, 105) == 0
    print("Hook OK. All 256 bytes per input, one input varied at a time.",
          "Mixed sides request FILE for the 25th side. One eligible normal look requests HEAL.")


def public_pages():
    """Run the message-object code with seeded records, without the factory routines."""
    with t.tel9(), t.target():
        flash = t.place(second=True)
        for base in (0x7460, 0x79EE):
            at = base + 5 * 0x56
            assert flash[at:at+5].hex() == "0016161616"
        for status, word in ((0x51, "present"), (0x11, "sporadic")):
            e = t.Ecu6(flash, t.desk_maps())
            e.burst()
            # One record. Hold the independently sampled D3EB at 155 (105 degCA).
            cells = {**t.freeze_cells(()), t.CAM_EDGE: 155, t.CAM_REF+1: 105,
                     t.FAULTS: 0x56, t.FAULTS+1: status, t.FAULTS+2: 1, t.FAULTS+7: 1,
                     t.FAULTS_END: (t.FAULTS+16) & 255, t.FAULTS_END+1: (t.FAULTS+16) >> 8}
            home, codes = [], []
            for k in range(4 * 4 * m59bus.LAST_PAGE):
                e.burst(cells=cells)
                if not m59bus._asked(e, 0x6B6):
                    continue
                d = m59bus._bytes(e, 0x6B6)
                if d[0] >> 4 == 11:
                    assert 3 * (d[7] % 60) == 105
                    home.append(k)
                elif d[0] >> 4 == 6 and d[2] == 0:
                    assert d[1:] == bytes((1, 0, 0, 0x16, status, 1, 1))
                    assert t.fault_text(m59bus.decode(0x6B6, d)).startswith("P0016, " + word)
                    codes.append((k, d.hex()))
            assert home and any(home[0] < k < home[-1] for k, _ in codes)
            print("Seeded", word, "page 6", codes, "105-degree page 11", home, "(burst indices)")


def records(rom):
    for base in (0x7460, 0x79EE):
        a = base + 5 * 0x56
        assert rom[a:a+5].hex() == "0016161616"
    for entry, pair in [(0x54, (0xD276, 0x9B)), (0x56, (0xA4, 0xA6))]:
        assert tuple(int.from_bytes(rom[a+2*entry:a+2*entry+2], "little")
                     for a in (0x7838, 0x7914)) == pair
    e = rig(rom)
    e.m[0xA6], e.m[0xD276], e.m[0x9B] = 47, 143, 70
    for edge, state, count in [(120, 0x51, 1), (105, 0x11, 1), (93, 0xD2, 2)]:
        for _ in range(26):
            look(e, edge, real=True)
        a = pf.filed(e)[0x56]
        assert e.m[a+1] == state and e.m[a+2] and e.m[a+7:a+10] == bytes((count, 20, 47))
    print("R20 real routines OK. Late, healed, early again. Stored A4/A6, unlike P0321.")
    for used in (29, 30):
        e = rig(rom, used)
        calls = [look(e, 120, real=True) for _ in range(50)]
        assert [i+1 for i, v in enumerate(calls) if v == 1] == ([25] if used == 29 else [25, 50])
        assert (0x56 in pf.filed(e)) == (used == 29)
        assert e.m[0xC0F9] & 1 == (used == 29)
    print("29 occupied slots filed. At 30, two FILE calls but no record or active bit.")


def desk(rom):
    e = pf.engine(rom, 820, kept=pf.settle(rom))
    e.run(2.2)
    assert 0x56 not in pf.filed(e)
    e.CAM = 44
    e.run(2.4)
    assert e.m[pf.filed(e)[0x56]+1] == 0x51
    e.CAM = 38
    e.run(3.1)
    assert e.m[pf.filed(e)[0x56]+1] == 0x11
    pages = [(s, d) for s, i, d in e.sent if i == 0x6B6]
    codes = [s for s, d in pages if d[0] >> 4 == 6 and d[2] < 64
             and d[3:6] == b"\x00\x16\x11"]
    home = [s for s, d in pages if d[0] >> 4 == 11 and s > 6.3 and d[7] % 60 == 35]
    if not m59ecu.extras():
        assert any(home[0] < s < home[-1] for s in codes), (home, codes)
    print("Sporadic P0016 page times", [round(s, 2) for s in codes],
          "and 105-degree pages after recovery", [round(s, 2) for s in home])
    e = pf.engine(rom, 820, kept=e.ram())
    e.run(6.6)
    assert e.m[0xC4F2] == 105 and e.m[pf.filed(e)[0x56]+1] == 0x11
    print("After restart at 105 degrees, sporadic P0016. Lamp bit",
          [d[1] >> 3 & 1 for _, i, d in e.sent if i == 0x480][-1],
          "with other desk faults present. Desk extras", bool(m59ecu.extras()))


def road(path):
    # Raw Z1. Pair the latest 280 with each sample, skipping stale RPM.
    edges, faults, lamp, plan = Counter(), Counter(), Counter(), Counter()
    rpm = t_rpm = start = last_on = None
    wraps = last = 0
    with path.open("rb") as f:
        for line in f:
            if not line.startswith((b"t2808", b"t4808", b"t6B68B", b"t6B686")):
                continue
            raw = int(line[21:25], 16)
            wraps += int(raw < last)
            last, stamp = raw, raw + wraps * 60000
            d = bytes.fromhex(line[5:21].decode())
            if line.startswith(b"t280"):
                rpm, t_rpm = int.from_bytes(d[2:4], "little") / 4, stamp
                if rpm >= 520 and start is None:
                    start = stamp
            elif line.startswith(b"t6B686"):
                faults[d[1], d[2]] += 1
            elif t_rpm is not None and stamp - t_rpm < 100:
                if line.startswith(b"t6B68B") and 500 <= rpm <= 6000:
                    plan[3 * (d[7] % 60)] += 1
                if rpm < 520:
                    continue
                if line.startswith(b"t480"):
                    on = bool(d[1] & 8)
                    lamp[on] += 1
                    if on:
                        last_on = stamp - start
                else:
                    edges["band" if rpm < 3000 else "high", 3 * (d[7] % 60)] += 1
    print(path.name[:3], dict(edges), dict(faults), dict(lamp), last_on,
          "500-6000 rpm", dict(plan))
    assert edges and set(faults) == {(0, 255)} and lamp[False]
    assert all(v in (105, 108) for _, v in edges)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("original", nargs="?", type=Path)
    ap.add_argument("--desk", action="store_true")
    args = ap.parse_args()
    if args.desk and not args.original:
        ap.error("--desk requires ORIGINAL")
    if args.original:
        recipe = json.loads(Path("ecu/tel_releases.json").read_text())["20"]["recipe"]
        image = bytes(m59img.shaped(args.original.read_bytes(), recipe)[0])
        assert hashlib.sha256(image).hexdigest() == SHA
        boundary(image)
        records(image)
        if args.desk:
            desk(image)
    else:
        boundary(m59try._parts())
        print("No original. Simulated FILE/HEAL returns only.")
        public_pages()
    print("Page 11 degrees by RPM band, page 6 (records,index), lamp at >=520 rpm, last ON ms")
    for number in range(165, 169):
        paths = list(Path("test/fixtures").glob(f"{number}_*_z1.txt"))
        if paths:
            road(paths[0])
        else:
            print("Missing fixture", number)

