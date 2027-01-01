"""Public, offline. Run at d569179d from the repository root with Python 3."""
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

R21 = "811ec009d4d0d31a7f4ffa85c5c368a47a1ed132795b51b80aac830b861cd6a6"
R20 = "816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62"
records = json.loads((ecu / "preflash.json").read_text())
saved = records[R21]
assert saved["before"] == R20 and saved["format"] == 21 and saved["passed"]
assert len(saved["checks"]) == 80 and all(c["run"] and c["passed"] for c in saved["checks"])
for c in saved["checks"]:
    if c["check"].startswith(("how far one cylinder", "cylinder 2's sound")):
        print("Saved only:", c["words"])

# Only public code blocks and table bytes. Never open an image or invoke the full ECU.
blocks = json.loads((ecu / "tel9_code.json").read_text())


def fixture(version, sha):
    rec = m.RECIPES[records[sha]["recipe"]]
    assert rec["tune"]["code"] == version
    data = bytearray([255]) * 0x40000
    for start in (0xF817, 0xFD80):
        part = bytes.fromhex(blocks[str(version)][f"{start:05X}"]["is"])
        data[start:start + len(part)] = part
        assert part == bytes(rec["code"][i][1] for i in range(start, start + len(part)))
    print("v", version, "0xFD80 bytes", len(part))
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


def trial(flash, slot, a4, flag, base, level, whole):
    # Force rollover in both counts and ring, check the exact slot and stored threshold.
    cells = {0x88: 0xFE | flag, 0xA4: a4, 0xF1: base, 0xF5: level, 0xFA: whole,
             0xFC: 0x35, 0xD296: 179, 0xD617: 255, 0xC6FE: 255, 0xC6FF: 255,
             **dict.fromkeys(range(0xC6F2, 0xC6FA), 255)}
    cpu, _ = y._run(flash, 3, 0xF817, (0xF829,), cells, ((0xE0, 2 * slot),))
    special = flash is now and slot == 3 and not flag and 50 <= a4 <= 75 and level > base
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


rows = [(trial(prev, *x), trial(now, *x)) for x in cases()]
print("Paired trials", len(rows), "relative to none", rows.count((0, None)),
      "relative to absolute", rows.count((0, 1)))

# These are tests of the two acceptance predicates, not simulated ECU results.
image = SimpleNamespace(img=now, own={0xFD80: True})
assert p.hums(image)


class Events:
    def __init__(self, slot=0, extra=0, wrong=False):
        self.slot, self.extra, self.wrong = slot, extra, wrong
        self.bank, self.time, self.resets, self.analog = 3, 0.0, [], {}
        self.m = bytearray(65536)
        self.cpu = SimpleNamespace(reg=lambda a: a)
        self.turn = 0

    def drive(self, speed):
        self.rpm = int(40 * speed)

    def crank(self, rpm):
        pass

    def hold(self, a, v):
        self.m[a] = v

    def run(self, dt, stop=None):
        if stop is None:
            self.time += dt
            if dt == 0.05:
                self.m[p.RETARD[self.slot]] = (7 if self.rpm < 3000 else 18) + self.extra
            return
        if self.turn >= 8:
            self.time += dt
            return
        # Just four completed comparisons, no decisions from slots 1 or 2.
        self.time += 0.01
        s = 3 if self.turn < 4 else 0
        self.m[0x88] = self.analog[p.PLATE] == p.OPEN
        self.m[0xA4], self.m[0xE0] = self.rpm // 40, s * 2
        self.m[0xF5], self.m[0xF1], self.m[0xFA], self.m[0xD296] = 33, 32, 100, 179
        hit = s == 0 or self.rpm == 3400 or self.m[0x88]
        self.m[0xFC] = 128 * (bool(hit) != self.wrong) if self.turn % 2 else 0
        self.turn += 1
        return stop[(self.turn - 1) % 2]


def accepts(check, **kwargs):
    with patch.object(p, "engine", side_effect=lambda *args: Events(**kwargs)):
        passed, words, info = check(image, None, None)
        assert not info.get("not_run")
        return passed


room_slots = [i for i in range(4) if accepts(p.room, slot=i)]
assert room_slots == [0, 1, 2, 3] and not accepts(p.room, extra=2)
assert accepts(p.hum) and not accepts(p.hum, wrong=True)
print("room accepts lone response in slots", room_slots, "and rejects +2 steps")
print("hum accepts only slots 3 and 0, two comparisons each per profile, rejects inverted decisions")
