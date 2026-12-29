"""Public R18 speed-fade sweep for C79 at 4d2d606. No firmware or vehicle output.

From the repository root, python3 -I docs/audit/engine-health/A030-speed.py ORIGINAL
Two clocks start when the lower A4 is first observed, by polling every
50 microseconds and at the first spark hook or ignition read respectively.
Neither clock starts at the input step. Both give lower bounds on elapsed
time since A4 changed.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("ecu").resolve()))
import m59img as im
import m59tune as tune
import m96dis
import preflash as pf


def sweep(image):
    cells = im.own_tune(18)[1]
    e = pf.on_maps(image, own=True)
    rd, hook = pf.CYL_READ + 5, m96dis.logical(tune.SPARK_HOOK)
    cases = []
    for rpm in (3280, 3760, 3800):
        e.load, e.analog[pf.PLATE] = pf.full(rpm), pf.OPEN
        e.drive(rpm / 40)
        e.crank(pf.centred(rpm))
        e.run(.7)
        was = e.save()
        for phase in range(16):
            e.back(was)
            e.run(.08 + phase * .0031)
            start = e.time
            e.crank(pf.centred(rpm - 40))
            sample, first, excess = None, None, []
            while e.time < start + .08:
                duration = .00005 if sample is None else start + .081 - e.time
                at = e.run(duration, stop=(rd, hook))
                speed, load = e.m[0xa4], e.m[0xa6]
                if sample is None and speed < rpm // 40:
                    sample = e.time
                if first is None and at in (rd, hook) and speed < rpm // 40:
                    first = e.time
                if at == rd and e.bank == 3 and first is not None:
                    slot = e.m[e.cpu.reg(0xe0)]
                    term = e.m[e.cpu.reg(0xf0)]
                    due = tune.cyl_bytes(cells, speed, min(255, load + tune.CYL_SLACK))[slot]
                    delta = pf._steps_earlier(term) - pf._steps_earlier(due)
                    if delta > 0:
                        excess.append((round(1000 * (e.time - sample), 3),
                                       round(1000 * (e.time - first), 3), slot, delta))
            assert first is not None and not e.resets
            cases.append(excess)
            print(rpm, phase, "excess (ms from sample, ms from hook/read, slot, steps)", excess)
    longest = [max(row[i] for case in cases for row in case) for i in (0, 1)]
    most = max(n for case in cases for _, _, _, n in case)
    reads = max(map(len, cases))
    print("Cases, affected, max steps, max reads per case, max observed ms",
          len(cases), sum(map(bool, cases)), most, reads, longest)
    assert len(cases) == 48 and most == 1 and reads == 2 and longest[0] > 25 and 24.68 < longest[1] < 24.70


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    args = parser.parse_args()
    if not __debug__ or os.environ.get("M59_DESK_EXTRAS"):
        parser.error("Use assertions and the public model without a side file")
    original = args.original.read_bytes()
    assert sha256(original).hexdigest() == im.ORIGINAL_SHA256
    rec = json.loads(Path("ecu/tel_releases.json").read_text())["18"]
    image = im.shaped(original, rec["recipe"])[0]
    assert sha256(image).hexdigest() == rec["sha256"] == (
        "b45f7c414c3bcd46d2f6077bb7c04fc27dbf575d17a7d6bf537cb50cc52f53c7")
    sweep(image)
