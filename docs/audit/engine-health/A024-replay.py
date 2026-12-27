"""A024. Run at aqyecu 92d3e6f, canfuel bc510a3 alongside.
Run from the root with Python 3.11+. Synthetic receiver inputs only.
The optional original runs the build and A023 machine-code checks.
An optional second argument compares a local copy of the superseded build.
"""
from pathlib import Path
import runpy
import sys
import hashlib
import json

sys.dont_write_bytecode = True
a = runpy.run_path("docs/audit/engine-health/A023-replay.py")
fl, t, lp = a["fl"], a["t"], a["lp"]
# A023 provides the shared fixture imports and the independent boundary tests.
centre = a["centre"]  # memory order
new = "3c219aa27503281a3564a8085e6b4c0798d42be705212c21774a5a7f6db47c3e"


def first():
    cells = dict(own1=129, own2=127, own3=138, own4=130, scan=(t.SCAN_TABLE[0] + 12) & 255, trial_now=49)
    for src, four, later, code in [
            (t.SRC_IMAGE, centre, False, 0), (t.SRC_SAVED, centre, False, 1),
            (t.SRC_IMAGE, (130, 138, 130, 126), False, 1),
            (t.SRC_IMAGE, (130, 138, 130, 126), True, 0),
            (t.SRC_SAVED, centre, True, 1)]:
        cap = fl.capture(cells=cells, release=14, four=four, source=src)
        result = fl.look(cap, *(["--later"] if later else []), release=14)
        print(t.SOURCES[src], a["normal"](four), later, result[1].splitlines()[-1])
        assert result[0] == code


def faults():
    x = lp.TheFaultsTile()
    x.state()
    for _ in range(2):
        x.record(0, 1, 0x1240, 7)
        x.slot(0, x.SLOT, 1, 1)
    assert x.shown()[0]["freeze"]["rpm"] == 998
    # Same index and count. The code arrives first, entry number in part 2.
    for j in range(3):
        x.page(faults=1, fault_i=0, fault_part=j, fault_code=0x0304, fault_state=65,
               fault_count=1, fault_obd=1, fault_entry=0x15)
        row = x.shown()[0]
        print("part", j, row["code"], row["freeze_state"], row["freeze"])
        assert row["code"] == "P0304"
        if j < 2:
            assert row["freeze"]["rpm"] == 998  # residual finding at this revision
        else:
            assert row["freeze"] is None
    for i in range(8):
        c = i % 4
        x.page(faults=1, fault_i=0, fault_part=3, slot=0, chunk=c, slots=1, thrown=0,
               slot_bytes=x.OTHER[c*5:c*5+5])
        row = x.shown()[0]
        if i < 7:
            assert row["freeze"] is None
    assert row["freeze"]["rpm"] == 840 and not row["freeze"]["confirmed"]
    print("B complete", row)
    x.page(faults=0, fault_i=255, cleared=1)
    assert not x.shown() and x.st.freezer.state() == "empty"
    print("clear", x.st.freezer.slots())


def image(path):
    mi, pf = a["mi"], a["pf"]
    orig = Path(path).read_bytes()
    assert hashlib.sha256(orig).hexdigest() == mi.ORIGINAL_SHA256
    reg = json.loads(Path("ecu/tel_releases.json").read_text())
    images = []
    for r in ("13", "14"):
        entry = reg[r]
        im = bytes(mi.shaped(orig, entry["recipe"])[0])
        digest = hashlib.sha256(im).hexdigest()
        assert digest == entry["sha256"]
        result = pf.Image(im, orig)
        result.recipe = entry["recipe"]
        assert pf.places(result, None, None)[0]
        assert pf.refusal(digest) is None
        print(r, digest)
        images.append(im)
    assert digest == new and pf.refusal(a["SHA"]) is not None
    before, after = images
    if len(sys.argv) > 2:
        old = Path(sys.argv[2]).read_bytes()
        assert hashlib.sha256(old).hexdigest() == a["SHA"]
        edits = [(i, u, v) for i, (u, v) in enumerate(zip(old, after)) if u != v]
        print("Old build to new", [(hex(i), u, v) for i, u, v in edits])
        assert len(edits) == 7 and sum(v-u for i, u, v in edits) == 0
    a["spark"](before, after)

    def delta(img, load):
        return pf.looked_up(img, mi.IDLE_TABLE, 115, load)
    changes = [.75*(delta(after, u)-delta(before, u)) for u in range(256)]
    assert (min(changes), max(changes), changes[30]) == (-.75, .75, .75)
    with t.tel9(), t.target():
        a["boundary"](after)
        a["writer"](after)


if __name__ == "__main__":
    first()
    faults()
    if len(sys.argv) > 1:
        image(sys.argv[1])
