"""A037.3, pinned observations at d569179d. Run from aqyecu root, with sibling canfuel.
All requests go to test_ecutune.Port. The script asserts the reported counterexamples.
"""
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
assert r["sha256"] == "811ec009d4d0d31a7f4ffa85c5c368a47a1ed132795b51b80aac830b861cd6a6"
gate = data("preflash")[r["sha256"]]
assert gate["recipe"] == r["recipe"] and gate["before"] == rel["20"]["sha256"]
assert gate["passed"] and gate["format"] == 21 and len(gate["checks"]) == 80
assert all(c["run"] and c["passed"] for c in gate["checks"])
# Hash canonical JSON of the previous public registries at 65e545ca.
for name, addition, digest in (
    ("tel_releases", "21", "f97ed8aff3403e4383e477bf4621f7fba3616c56470bdb09335d3e98b4adffdc"),
    ("tel9_code", "11", "903d9af5296407dee25a4f1375c84a9912981500ce0277eef4d76f588be02ad6"),
    ("tune_recipes", r["recipe"], "cf2c1c92410afb1c4fcc2f35e93469b081e72debc5913cea3ffaae7a087ef35c")):
    previous = data(name)
    del previous[addition]
    assert hashlib.sha256(json.dumps(previous, sort_keys=True).encode()).hexdigest() == digest
built, frozen = bus.image_code(), im.tel9_code(11)
assert len(built) == 10304 and all(frozen[k] == v for k, v in built.items())
assert frozen.keys() - built.keys() == set(range(im.FUELSEL_CALL_AT, im.FUELSEL_CALL_AT + 3))
print("R21 recorded format 21, 80/80 run and passed. 10304 assembled byte pairs match.")
old, new = (im.RECIPES[rel[n]["recipe"]] for n in ("20", "21"))
assert new["tune"]["code"] == 11 and new["fuelsave"] == 21
assert old["cells"] | {0xA1F0: (12, 6), 0xA1F1: (14, 6)} == new["cells"]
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


# The same parse and session paths as main, on the project's synthetic USBtin.
p = fake.Port({"fuel 1 high": 1}, kind=tune.TEMP, release=20)
for release, code in ((None, 0), (21, 1)):
    rc, msg = fake.run(p, confirm=False, expect=ecutune.parse_cells("pace=1", release), release=release)
    assert rc == code and not p.sent
    if release is None:
        assert "fuel 1 high +1" in msg and "\nAS EXPECTED" in msg
print("A037.3a R20 fuel 1 high +1 satisfies unpinned pace=1. Explicit R21 fails. No sends.")


class Switch(fake.Port):
    def write(self, data):
        self.release = 20  # force an inconsistent responder at the send boundary
        super().write(data)


p = Switch(release=21)
rc, msg = fake.run(p, ("cell", 12, 1), release=21)
assert rc == 0 and "after:  release 20" in msg and "ACCEPTED:" in msg and "fuel 1 high +1" in msg
print("A037.3b R21 pace +1 accepted with R20 fuel +1 after a simulated source switch.")
for cell, val in ((15, 1), (18, 1), (21, 1), (12, -1), (12, 3)):
    p = fake.Port(release=21)
    assert fake.run(p, ("cell", cell, val), release=21)[0] == 2 and not p.sent


def status(x, release):
    x.t += .02
    payload = tel.state6(im.own_idle(release), tel.SRC_IMAGE, release, 0, True)
    x.st.feed(canlog.Frame(round(x.t*1000), 0x6B2, bytes(payload)), x.t)


for old, new in ((20, 21), (21, 20), (11, 21)):
    x = TheTuning()
    x.setUp()
    status(x, old)
    a, c, d, b = im.own_idle(old)
    x.put(bus.REST, page=9, own1=a, own2=b, own3=c, own4=d)
    rec = tune.record({12: 2}, tune.TEMP, old, number=7)
    for page in (7, 8):
        x.put(bus.REST, page=page, **{f"tune{i}": v for i, v in enumerate(rec)})
    x.engine(5880, 140)
    assert x.shown()["fuel_step"][0] == (0 if old == 21 else 2)
    status(x, new)
    current = x.shown()
    assert not current["lost"] and x.st.tune["release"] == old
    assert current["record"].get("pace") == (2 if new == 21 else None)
    assert current["record"]["fuel"][0][2] == (0 if new == 21 else 2)
    assert current["fuel_step"][0] == (0 if old == 21 else 2)
    assert x.st.snapshot(x.t)["four"]["own"] == [a, b, c, d]
print("A037.3c R20/21 in both directions and R11 to R21 retain earlier tuning or page 9.")

# Inspect the actual predicate on synthetic reads. No board or private inputs.
src = Path("ecu/preflash.py").read_text(encoding="utf-8").split("def top(", 1)[1].split("TOP_LOADS =", 1)[0]
assert "not any(want[slot] in v for v in read.values())" in src
slot, want, read = 1, (0, 2, 0, 0), {0: {2}, 1: {0}, 2: {0}, 3: {0}}
assert any(want[slot] in v for v in read.values()) and want[slot] not in read[slot]
print("A037.3d top() read predicate accepts the expected value in the wrong slot.")
