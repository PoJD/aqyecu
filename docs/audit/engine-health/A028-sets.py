"""A028 follow-up on 11a12acf. Run from the repository root with Python 3 -I
and the private original as argument. Public emulator only. No file writes.
"""
import os
from pathlib import Path
import runpy
import sys

sys.dont_write_bytecode = True
audit = runpy.run_path(str(Path(__file__).with_name("A028-replay.py")))
pf, tune = audit["pf"], audit["tune"]


def measure(image, selected, held):
    e = pf.engine(image, 1000)
    if selected is not None:
        pf.ask(e, tune.request(tune.OP_LOAD, pf.number(e), selected))
    e.run(.25)

    def verify():
        record = tune.read(bytes(e.m[tune.TUNE:tune.TUNE + tune.SIZE]), 17)
        assert record["whole"] and record["set"] == selected and not record["refused"]
        values = [record["cells"][tune.cell_of("cyl", c)] for c in range(1, 5)]
        assert values == ([3, -2, -1, 2] if selected else [0]*4)
        return record["fell"]

    if selected is not None:
        verify()
    rpm = 6150
    e.drive(rpm / 40)
    e.analog[pf.PLATE] = pf.OPEN
    for r in list(range(1500, rpm, 750)) + [rpm]:
        e.load = pf.full(r)
        e.crank(r)
        e.run(.1)
    if held:
        e.hold(0xcdf9, tune.GUARD)
    e.run(.4)
    start = e.time
    e.run(2.)
    terms = bytes(e.m[tune.CYL_TERM:tune.CYL_TERM + 4])
    assert not e.resets and e.m[0xa6] == 130
    if selected is not None:
        assert verify() == bool(selected and held)
        if selected == 0:
            assert terms == bytes(4)
    ms = pf.passes(e, start)
    assert 0 < ms < 20
    print("set, held, ms, final terms", selected, held, ms, terms.hex(), flush=True)
    return ms


if __name__ == "__main__":
    if not __debug__ or os.environ.get("M59_DESK_EXTRAS") or len(sys.argv) != 2:
        sys.exit(__doc__)
    original = Path(sys.argv[1]).read_bytes()
    image = audit["build"](original)
    for held in (False, True):
        base = measure(original, None, held)
        for selected in (0, 1):
            delta = measure(image, selected, held) - base
            print("increase (ms)", delta, flush=True)
            assert (delta > pf.PASS_LIMIT) == held
