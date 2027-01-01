"""A037 round 1. Run from repository root with Python 3 -B at 2b594a8f.
Only public constants, frozen hooks, CPU interpreter and synthetic gate inputs.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.dont_write_bytecode = True
ecu = Path("ecu")
sys.path.insert(0, str(ecu.resolve()))
import m59img as m
import m59try as y
import preflash as p


R21 = "44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0"
R20 = "816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62"
releases = json.loads((ecu / "tel_releases.json").read_text())
records = json.loads((ecu / "preflash.json").read_text())
assert R20 in records and R21 not in records
print("Gate records", len(records), "R20 present, new R21 absent")

# Only public code blocks and table bytes. Never open an image or invoke the full ECU.
blocks = json.loads((ecu / "tel9_code.json").read_text())


def fixture(version, sha):
    release = releases[str(version + 10)]
    assert release["sha256"] == sha
    rec = m.RECIPES[release["recipe"]]
    assert rec["tune"]["code"] == version
    data = bytearray([255]) * 0x40000
    for start in (0xF817, 0xFD80):
        part = bytes.fromhex(blocks[str(version)][f"{start:05X}"]["is"])
        data[start:start + len(part)] = part
        assert part == bytes(rec["code"][i][1] for i in range(start, start + len(part)))
    print("v", version, "0xFD80 bytes", len(part))
    assert len(part) == {10: 124, 11: 175}[version]
    if version == 11:
        assert part == y.build_knock()[1]
    data[0xA1ED:0xA1F7] = bytes([6, 7, 8, 12, 14, 14, 13, 8, 6, 6])
    for a, (old, new) in rec["cells"].items():
        if 0xA1ED <= a < 0xA1F7:
            assert old == data[a]
            data[a] = new
    return bytes(data)


prev, now = fixture(10, R20), fixture(11, R21)
assert [(hex(i), prev[i], now[i]) for i in range(0xA1ED, 0xA1F7) if prev[i] != now[i]] == [
    ("0xa1f0", 12, 6), ("0xa1f1", 14, 6)]
assert y.t.FIRING == (1, 3, 4, 2)


def trial(flash, slot, a4, flag, base, level, whole, plate):
    # Force rollover in both counts and ring, check the exact slot and stored threshold.
    cells = {0xB9: plate, 0x88: 0xFE | flag, 0xA4: a4, 0xF1: base, 0xF5: level, 0xFA: whole,
             0xFC: 0x35, 0xD296: 179, 0xD617: 255, 0xC6FE: 255, 0xC6FF: 255,
             **dict.fromkeys(range(0xC6F2, 0xC6FA), 255)}
    cpu, _ = y._run(flash, 3, 0xF817, (0xF829,), cells, ((0xE0, 2 * slot),))
    special = flash is now and slot == 3 and plate < 120 and 50 <= a4 <= 75 and level > base
    effective = min(255, base * 5 // 4) if special else base
    cause = 0 if level > effective else 1 if whole > 179 else None
    hit = cause is not None
    assert cpu.rb(0xFC) == 0x35 + 128 * hit and cpu.rb(0xFA) == (level if hit or special else whole)
    assert cpu.rw(0xE0) == 2 * slot and cpu.sp == cpu.STACK and cpu.rw(0xC6FE) == 0
    assert all(cpu.rb(0xC6F2 + i) == (0 if hit and i == slot * 2 + cause else 255) for i in range(8))
    assert cpu.rb(0xD617) == (0 if hit else 255)
    if hit:
        assert [cpu.rb(a) for a in (0xD619, 0xD629, 0xD639)] == [slot, level, effective]
    return cause


def cases():
    for slot in range(4):
        for a4 in range(256):
            for flag in (0, 1):
                yield slot, a4, flag, 32, 40, 179
    for base in range(256):
        threshold = base * 5 // 4
        for level in sorted({base, min(255, base + 1), min(255, threshold), min(255, threshold + 1)}):
            for whole in (179, 180):
                for a4 in (49, 50, 75, 76):
                    yield 3, a4, 0, base, level, whole



# Retain the round-zero sweep and repeat on both sides of the plate boundary.
rows = [(trial(prev, *x, plate), trial(now, *x, plate)) for x in cases() for plate in (119, 120)]
print("Paired trials", len(rows), "relative to none", rows.count((0, None)),
      "relative to absolute", rows.count((0, 1)))
for plate in range(256):
    for flag in (0, 1):
        for whole in (179, 180):
            got = trial(now, 3, 75, flag, 32, 40, whole, plate)
            assert got == (0 if plate >= 120 else 1 if whole > 179 else None)
print("All plate bytes, both flags, FA 179/180 at A4 75, F1/F5 32/40 passed")


# Predicate controls only. Use the actual stimulus callback to identify place.
image = SimpleNamespace(img=now, orig=prev, own={y.KNOCK: True, p.tune.CODE: True,
                                               p.tune.CODE + 1: True}, sends=True, release=21)
assert p.hums(image)


class Board:
    def __init__(self, *_):
        self.m, self.analog, self.time, self.resets = bytearray(65536), {}, 0, []

    def drive(self, speed):
        self.rpm = round(speed * 40)

    def hold(self, addr, value):
        self.m[addr] = value

    def crank(self, rpm):
        pass

    def run(self, dt):
        self.time += dt


def room(mapping, extra=0, spill=False):
    def events(e, seconds):
        def loud(i):
            e.m[y.PLACE] = i
            return e.analog[p.KNOCK](e) == 600
        slot, = [mapping[i] for i in range(4) if loud(i)]
        retard = [0] * 4
        retard[slot] = (7 if e.rpm < 3000 else 18) + extra
        retard[(slot + 1) % 4] = int(spill)
        return [(slot, 50, 32, 0, e.rpm // 40, 187, 1, 179, True, tuple(retard))]
    with patch.object(p, "engine", Board), patch.object(p, "sounded", events):
        return p.room(image, None, None)[0]


identity = (0, 1, 2, 3)
assert not any(room((k,) * 4) for k in identity)
assert not room(identity, extra=2) and not room(identity, spill=True)
assert room(identity) and room((1, 0, 2, 3))
print("room rejects fixed slot, excess and spill. Accepts one decision per stimulus with either mapping")


def hum(slots, levels, wrong=False):
    def events(e, seconds):
        full = e.analog[p.PLATE] == p.OPEN
        flag = int(full and p.word(e, p.SINCE) >= 1000)
        for k in slots:
            for v in levels:
                held = k == 3 and not full and e.rpm != 3400
                hit = v > (40 if held else 32)
                yield (k, v, 32, 0, e.rpm // 40, 187 if full else 62, flag, 179, hit != wrong, (0,) * 4)
    with patch.object(p, "engine", Board), patch.object(p, "sounded", lambda *a: list(events(*a))):
        return p.hum(image, None, None)[0]


levels = (30, 33, 36, 40, 41)
assert hum(identity, levels) and not hum(identity, levels, True)
assert not hum((3, 0), levels) and not hum((3, 0), (33, 33))
for i in range(len(levels)):
    assert not hum(identity, levels[:i] + levels[i+1:])
print("hum accepts complete profiles, rejects sparse, inverted and missing under/within/over support")

# Exact recipe delta, then test only the timing predicate, holding valid cell falls fixed.
def waits(release):
    cells = m.RECIPES[releases[release]["recipe"]]["cells"]
    return {i: pair for i, pair in cells.items() if 0xADF4 <= i < 0xADF4 + 30}


assert waits("20") == {}
assert waits("21") == {0xADF4 + g * 5 + k: (old, 40)
                       for g, old in [(2, 60), (3, 60), (4, 50)] for k in (3, 4)}
assert p.LET_GO == (11, 37) and p.CUT_BY == 2 and len(p.PACE_RUNS) == 13


def timed(seconds, rpm_test=2050):
    def release(img, rpm, pace, duration=2.3, gear=4):
        e = Board()
        e.m[0xA4] = rpm // 40
        cells = [50000]
        for _ in range(10):
            cells.append(cells[-1] - ((cells[-1] - 128) * y.pace_share(pace, rpm // 40) >> 8))
        return cells, seconds if rpm == rpm_test and pace == 2 else 1.5, e
    with patch.object(p, "own_cells", return_value={}), patch.object(p, "let_go", release):
        return p.dashpot(image, None, None)[0]


assert timed(2.0) and not timed(2.005) and not timed(2.13) and not timed(None)
assert timed(None, 1600)
print("Six warm wait changes. Synthetic 2050 rpm accepts 2.000, rejects 2.005/2.13/none. 1600 exempt")
