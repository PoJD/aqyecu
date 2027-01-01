"""A037 round one at 2b594a8f. Run from repo root. Synthetic inputs only.
Optional argv[1] is a local extract of the registered build's ecu/ directory.
Exit zero confirms the observations, including the missing gate record.
"""
from types import SimpleNamespace
from unittest.mock import patch
import hashlib
import itertools
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path[:0] = ["tools", "ecu"]
import canlog
import ecutune
import livepage
import m59bus as bus
import m59img as im
import m59tel as tel
import m59tune as tune
import test_ecutune as fake
from test_livepage import TheTuning


def data(name):
    return json.loads(Path("ecu", name + ".json").read_text(encoding="utf-8"))


rel = data("tel_releases")
r = rel["21"]
assert r["commit"] == "495c7f5c33d31b18b10380dace504193f1462ad2"
assert r["sha256"] == "44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0"
assert r["sha256"] not in data("preflash")
assert not any(g["recipe"] == r["recipe"] for g in data("preflash").values())
recipe = data("tune_recipes")[r["recipe"]]
assert recipe["from"] == rel["20"]["recipe"]
print("R21 no matching saved verdict at this pin")
if len(sys.argv) > 1:
    root = Path(sys.argv[1])
    prior = json.loads((root / "tune_recipes.json").read_text(encoding="utf-8"))[r["recipe"]]
    assert "cut_wait" not in prior["maps"]
    a, b = im.tel9_code(11, root / "tel9_code.json"), im.tel9_code(11)
    assert a.keys() < b.keys() and len(b) - len(a) == 2
    assert sum(a[k] != b[k] for k in a) == 148
    print("A037.3e registered build lacks cut_wait, code 11 differs at 148 addresses plus two new")
# Hash canonical JSON of the previous public registries at 65e545ca.
for name, addition, digest in (
    ("tel_releases", "21", "f97ed8aff3403e4383e477bf4621f7fba3616c56470bdb09335d3e98b4adffdc"),
    ("tel9_code", "11", "903d9af5296407dee25a4f1375c84a9912981500ce0277eef4d76f588be02ad6"),
    ("tune_recipes", r["recipe"], "cf2c1c92410afb1c4fcc2f35e93469b081e72debc5913cea3ffaae7a087ef35c")):
    previous = data(name)
    del previous[addition]
    assert hashlib.sha256(json.dumps(previous, sort_keys=True).encode()).hexdigest() == digest
built, frozen = bus.image_code(), im.tel9_code(11)
assert len(built) == 10306 and all(frozen[k] == v for k, v in built.items())
assert frozen.keys() - built.keys() == set(range(im.FUELSEL_CALL_AT, im.FUELSEL_CALL_AT + 3))
print("10306 assembled byte pairs match.")
old, new = (im.RECIPES[rel[n]["recipe"]] for n in ("20", "21"))
assert new["tune"]["code"] == 11 and new["fuelsave"] == 21
waits = {at: (60 if at < 0xAE0B else 50, 40)
         for at in (0xAE01, 0xAE02, 0xAE06, 0xAE07, 0xAE0B, 0xAE0C)}
assert im.cut_wait_cells(recipe["maps"]["cut_wait"]) == waits
assert old["cells"] | waits | {0xA1F0: (12, 6), 0xA1F1: (14, 6)} == new["cells"]
assert im.own_tune(20) == im.own_tune(21) == (1, tuple(-2 if i in (14, 17) else 0 for i in range(22)))
assert im.own_idle(20) == im.own_idle(21) == (129, 138, 130, 127)
assert livepage.own_four(r["recipe"]) == [129, 127, 138, 130]
count = 0
for c, i, j in itertools.product(range(1, 5), range(6), range(8)):
    rpm, load = im.CYL_FUEL_RPM[i], im.CYL_FUEL_LOAD[j]
    delta = new["cylfuel"][c][i][j] - old["cylfuel"][c][i][j]
    target = {36: 3, 43: 3, 50: 1}.get(load, 0) if c == 4 and rpm in (2000, 3000, 4000) else 0
    assert delta == target
    count += bool(delta)
assert count == 9
print("C90: 9/192 fuel bytes changed. Idle and own set unchanged.")


def step(v, speed, load, fell, release):
    # All tested speeds are above the end of the speed ramp.
    weight = max(0, min(load - 110, 28)) * 128 // 28
    n = (abs(v) * weight + 64) // 128
    if v >= 0:
        return 0 if fell else n
    extra = speed >= 147 and load >= 110 and (release == 21 or n > 0)
    return -n - 2 * extra


n = 0
with tel.tel9(), tel.target():
    d = tune.Desk()
    d.ecu.burst()
    d.ecu.crank = True
    start = tune.TUNE - tel.KAM[0]
    for v, fell in itertools.product((-8, -2, -1, 0, 1, 7), (False, True)):
        cells = [v if i == 17 else 0 for i in range(22)]
        d.ecu.kam[start:start + tune.SIZE] = tune.record(cells, tune.TEMP, d.release, fell=fell)
        for speed, load in itertools.product((146, 147, 148), (109, 110, 111, 116, 117, 137, 138, 139)):
            for release in (20, 21):
                want = step(v, speed, load, fell, release)
                assert tune.cyl_step(cells, 3, speed, load, fell, release) == want
            got, wrote = d.cyl(speed, load, {0xCDF7 + 2*k: 0 for k in range(4)}, burst=n % 15 + 1)
            assert wrote == 4 and got == (0, (-want) & 255, 0, 0), (v, speed, load, fell, got)
            n += 1
print("C89:", n, "synthetic R21 desk passes, R20 and R21 arithmetic agree with separate rule.")


import preflash as gate

for heard, pin, name, rc in ((20, None, "pace", 1), (20, 21, "pace", 1),
                             (20, 20, "fuel 1 high", 0), (21, None, "pace", 0),
                             (20, None, "fuel 1 part", 0)):
    p = fake.Port({"fuel 1 part" if name.endswith("part") else "fuel 1 high": 1},
                  kind=tune.TEMP, release=heard)
    result, msg = fake.run(p, confirm=False, expect=ecutune.parse_cells(name + "=1", pin), release=pin)
    assert result == rc and not p.sent
    assert ("NOT AS EXPECTED" if rc else "\nAS EXPECTED") in msg
print("A037.3a name and pin controls passed, no sends")


class Switch(fake.Port):
    def write(self, data):
        self.release = 41 - self.release
        super().write(data)


for rev in (20, 21):
    for responder, rc in ((Switch, 1), (fake.Port, 0)):
        p = responder(release=rev)
        result, msg = fake.run(p, ("cell", 12, 1), release=rev)
        assert result == rc and len(p.sent) == 1
        assert ("ODD:" if rc else "ACCEPTED:") in msg
for cell, val in ((15, 1), (18, 1), (21, 1), (12, -1), (12, 3)):
    p = fake.Port(release=21)
    assert fake.run(p, ("cell", cell, val), release=21)[0] == 2 and not p.sent
print("A037.3b switched replies odd, same-release replies accepted, five bounds refusals")


def status(x, release, corrupt=False):
    x.t += .02
    payload = bytearray(tel.state6(im.own_idle(release), tel.SRC_IMAGE, release, 0, True))
    payload[-1] ^= int(corrupt)
    x.st.feed(canlog.Frame(round(x.t*1000), 0x6B2, bytes(payload)), x.t)


def pages(x, release, *numbers):
    rec = tune.record({12: 2}, tune.TEMP, release, number=7)
    for page in numbers:
        x.put(bus.REST, page=page, **{f"tune{i}": v for i, v in enumerate(rec)})


for old, new in ((20, 21), (21, 20), (11, 21)):
    x = TheTuning()
    x.setUp()
    status(x, old)
    a, c, d, b = im.own_idle(old)
    x.put(bus.REST, page=9, own1=a, own2=b, own3=c, own4=d)
    pages(x, old, 7, 8, 7)
    x.engine(5880, 140)
    status(x, old)
    status(x, new, corrupt=True)
    assert x.shown()["fuel_step"][0] == (0 if old == 21 else 2)
    assert x.st.tune_half is not None and x.st.own == [a, b, c, d]
    status(x, new)
    assert x.shown() is None and x.st.tune_half is None and x.st.own is None
    assert x.st.snapshot(x.t)["four"]["own"] == [129, 127, 138, 130]
    pages(x, new, 8)
    assert x.shown()["record"] is None
    pages(x, new, 7, 8)
    assert x.shown()["record"].get("pace") == (2 if new == 21 else None)
    assert x.shown()["fuel_step"][0] == (0 if new == 21 else 2)
print("A037.3c three transitions cleared, isolated page 8 ignored, fresh pair restored")

want = bytes((0, 2, 0, 0))
options = (None, set(), {0}, {2}, {0, 2})
for row in itertools.product(options, repeat=4):
    reads = {i: v for i, v in enumerate(row) if v is not None}
    assert gate.read_as(reads, want) == (row == ({0}, {2}, {0}, {0}))
print("A037.3d exactly one of 625 read patterns satisfies the predicate")

# Exercise the actual deadline branch with synthetic falls. No cut time is measured here.
image = SimpleNamespace(img=None, orig=None, sends=True, release=21,
                        own={tune.CODE: 1, tune.CODE + 1: 1})
timed = [(rpm, pace, gear) for rpm, pace, gear in gate.PACE_RUNS if rpm >= 1900]
assert len(timed) == 11 and {g for _, _, g in timed} == {2, 3, 4, 5}


def falls(img, rpm, pace, seconds=2.3, gear=4):
    speed = rpm // 40
    share = gate.y.pace_share(pace, speed)
    seq = [0x8000]
    for _ in range(8):
        seq.append(seq[-1] - ((seq[-1] - gate.GOAL) * share >> 8))
    return seq, delay, SimpleNamespace(m={0xA4: speed}, resets=[])


with patch.object(gate, "own_cells", return_value={}), patch.object(gate, "let_go", falls):
    for delay, expected in ((1.73, True), (2.0, True), (2.001, False), (2.13, False), (None, False)):
        ok, message, _ = gate.dashpot(image, None, None)
        assert ok is expected, message
        if not ok:
            assert "fuel's cut" in message
print("Six warm waits and 11 timed cases. Synthetic deadline accepts 2.000, rejects 2.001 or absent.")
