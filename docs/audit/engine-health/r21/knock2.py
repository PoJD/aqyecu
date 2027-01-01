"""A037 round 2 at 49efcd2b. Run from repository root with python3 -B.
Public saved summaries and synthetic entry/return events only.
"""
import json
import sys
from itertools import permutations
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ecu = Path("ecu")
sys.path.insert(0, str(ecu.resolve()))
import preflash as p

old = "816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62"
new = "44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0"
reg = json.loads((ecu / "tel_releases.json").read_text())
assert [reg[i]["sha256"] for i in ("20", "21")] == [old, new]
assert "unless its level is over the ECU's outright one" in reg["21"]["why"]
gate = json.loads((ecu / "preflash.json").read_text())[new]
assert gate["before"] == old and gate["recipe"] == reg["21"]["recipe"]
assert p.AGES == {"just started": 400, "established": 1100} and p.t.FIRING == (1, 3, 4, 2)


def evidence(prefix):
    row, = [c for c in gate["checks"] if c["check"].startswith(prefix)]
    assert row["passed"] and row["run"]
    return row["evidence"]


for rpm, knocks, previous, current in (
        (2200, [27]*4, 15, 7), (2700, [32, 30, 31, 31], 18, 7),
        (3030, [35, 36, 34, 34], 18, 18), (3400, [40, 41, 39, 33], 18, 18)):
    rows = evidence(f"how far one cylinder alone is held back at {rpm:,} rpm")
    assert len(rows) == 4
    for name, peak in (("the image before", previous), ("the image", current)):
        for flag, age in enumerate(("just started", "established")):
            r, = [x for x in rows if (x["of"], x["start"]) == (name, age)]
            assert r["most"] == [peak]*4 and r["knocks"] == knocks and r["others"] == 0
            assert r["stroke"] == [0, 3, 1, 2] and r["A4"] == [[rpm//40]*2]*4
            assert r["plate"] == [[187, 187]]*4 and r["flag"] == [[flag]]*4
    print(rpm, knocks, previous*.75, "->", current*.75, "deg at both ages")

hum = evidence("cylinder 2's sound")
assert len(hum) == 7
for r, (label, rpm, _, _, age, _) in zip(hum, p.HUMS):
    full = label.startswith("full")
    assert r["at"] == f"{label} at {rpm:,} rpm" and r["A4"] == [rpm//40]*2
    assert r["plate"] == [187 if full else 62]*2 and r["flag"] == [int(full and age >= 1000)]
    assert all(len(r[k]) == 4 and min(r[k]) >= n for k, n in (("under", 1), ("within", 3), ("over", 1)))
    want = r["within"].copy()
    if not full and rpm//40 <= 75:
        want[1] = 0
    assert r["decided"] == want
print("C2 quarter-band", [(r["decided"][1], r["within"][1]) for r in hum])


# Preserve the two round-1 assignments. Fix the original independently at identity.
identity = (0, 1, 2, 3)
image = SimpleNamespace(img=bytearray(0x40000), orig=object())
image.img[p.m59img.RETARD_AT + 3] = 6


def check(mapping=identity, n=8, peak=7, spill=0, original=identity):
    class Board:
        bank, time, tick, resets = 3, 0, 0, []
        cpu = SimpleNamespace(reg=lambda a: a)

        def __init__(self, img, _):
            self.m, self.analog, self.stock = bytearray(65536), {}, img is image.orig

        def hold(self, addr, value):
            self.m[addr] = value

        def drive(self, speed):
            self.m[0xA4] = int(speed)

        def crank(self, rpm):
            pass

        def run(self, dt, stop=None):
            if p.KNOCK in self.analog and callable(self.analog[p.KNOCK]):
                for place in identity:
                    self.m[p.y.PLACE] = place
                    if self.analog[p.KNOCK](self) == 600:
                        break
                else:
                    raise AssertionError("no stimulus")
                slot = (original if self.stock else mapping)[place]
                self.m[p.RETARD[slot]] = peak
                self.m[p.RETARD[(slot+1) % 4]] = spill if not self.stock else 0
                if stop:
                    self.m[0xE0], self.m[0xFC], self.m[0xB9] = slot*2, 128, 187
                    self.m[0x88] = int(p.word(self, p.SINCE) >= 1000)
                    self.tick += 1
                    self.time += dt if self.tick == 2*n+1 else .005  # last entry has no return
                    return stop[(self.tick-1) % 2]
            self.time += dt

    with patch.object(p, "engine", Board):
        return p.room(image, None, (2200, 3))


assert [m for m in permutations(identity) if check(m)[0]] == [identity]
assert check()[2]["evidence"][0]["knocks"] == [8]*4
assert not any(check(n=n)[0] for n in range(8))
assert not check((0,)*4)[0] and not check(spill=1)[0]
assert not check(peak=6)[0] and check(peak=8)[0] and not check(peak=9)[0]
try:
    check(original=(0,)*4)
except p.OffThePoint:
    pass
else:
    raise AssertionError("non-permutation original accepted")
print("room: 1/24 assignments passes; 0-7 plus unfinished entry, fixed, spill and bad peaks fail")
