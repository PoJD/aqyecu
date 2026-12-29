"""Read-only image and timing cross-check at 154af1ea.
python3 -I docs/audit/engine-health/A029-replay.py ORIGINAL [--timing]
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("ecu").resolve()))
import m59img as im
import m59tune as tune
import preflash as pf


def verify(original):
    assert len(original) == 262144 and sha256(original).hexdigest() == im.ORIGINAL_SHA256
    releases = json.loads(Path("ecu/tel_releases.json").read_text())
    gate = json.loads(Path("ecu/preflash.json").read_text())
    images = {}
    ranges = [(0x200, 0x400), (0x500, 0x1b00), (0x1c00, 0x1f00),
              (0x2020, 0xbf00), (0xc000, 0x3c000)]
    for n in range(14, 19):
        rec = releases[str(n)]
        image = images[n] = im.shaped(original, rec["recipe"])[0]
        digest = sha256(image).hexdigest()
        assert len(image) == len(original) and digest == rec["sha256"]
        assert (sum(image) - sum(original)) % 65536 == 0
        total = sum(sum(image[a:b]) for a, b in ranges) % 65536
        assert total == int.from_bytes(image[0xbf00:0xbf02], "big") == 0xa808
        v = gate[digest]
        assert v["passed"] and v["recipe"] == rec["recipe"]
        assert v["before"] == releases[str(n - 1)]["sha256"]
        assert all(c["passed"] for c in v["checks"])
        if n >= 17:
            assert v["format"] == pf.FORMAT == 14 and len(v["checks"]) == 68
            assert [c["check"] for c in v["checks"]] == [name for name, _, _ in pf.CHECKS]
            held = [x for x in v["budget"]["passes"] if "a retard held" in x["load"]]
            assert len(held) == (8 if n == 18 else 0)
            for name, fn, arg in pf.CHECKS:
                if fn in (pf.fallen, pf.pulsed, pf.in_time_held):
                    words = next(c["words"] for c in v["checks"] if c["check"] == name)
                    assert words.startswith("the image has no") == (n == 17)
        print(n, digest, "stored format", v["format"], "rows", len(v["checks"]))
    assert digest == "b45f7c414c3bcd46d2f6077bb7c04fc27dbf575d17a7d6bf537cb50cc52f53c7"
    for base, expected, spark in [(original, 9836, None), (images[15], 3487, 24), (images[17], 1300, 0)]:
        delta = [i for i, (a, b) in enumerate(zip(base, image)) if a != b]
        moved = sum(0xb750 <= i < 0xb850 for i in delta)
        print("bytes changed", len(delta), "main spark", moved)
        assert len(delta) == expected and (spark is None or moved == spark)
    assert sum(0xc40e <= i < 0xc40e + 54 for i in delta) == 54
    assert im.idle_air_of(image) == 0x7800
    checks, rows = tune.image_checks(original, rec["recipe"])
    print(len(checks), "image checks,", len(rows), "grid points")
    assert len(checks) == 9 and all(ok for _, ok in checks) and len(rows) == 99
    return image


def measure(original, image, rpm, slot, held, selected, delay):
    pf._original = original
    e = pf.engine(original if selected is None else image, 1000)
    if selected == 0:
        pf.ask(e, tune.request(tune.OP_LOAD, pf.number(e), 0))
    if delay:
        e.run(delay)
    e.drive(rpm / 40)
    e.analog[pf.PLATE] = pf.OPEN
    for r in list(range(1500, rpm, 750)) + [rpm]:
        e.load = pf.full(r)
        e.crank(r)
        e.run(.1)
    e.hold(pf.RETARDS[slot], held)
    e.run(.4)
    start = e.time
    e.run(2.)
    if selected is not None:
        rec = pf.record(e, pf.Image(image, original))
        assert rec["set"] == selected and rec["fell"] == bool(selected)
    assert not e.resets and 0 < pf.passes(e, start) < 20
    return pf.passes(e, start), e.m[0xa6]


CASES = [(None, 0), (1, 0), (0, .25), (None, .25), (1, .25)]
POINTS = [(rpm, slot, retard) for rpm in (6150, 5250)
          for slot in ((1, 0, 2, 3) if rpm == 6150 else (1,)) for retard in (20, 8)]


def report(results):
    print("rpm slot counts A6 (factory, 1, 0, delayed factory, delayed 1) "
          "mean periods ms | deltas ms (gate 1, gate 0, matched 1, matched 0)")
    deltas = []
    for point in POINTS:
        values = [results[point + case] for case in CASES]
        (base, own, zero, delayed, delayed_own), loads = zip(*values)
        row = own - base, zero - base, delayed_own - delayed, zero - delayed
        print(*point, loads, *(f"{v:.6f}" for v, _ in values), "|", *(f"{v:.6f}" for v in row))
        deltas.extend(row)
    print("largest mean increase, ms", max(deltas), "over allowance", sum(d > pf.PASS_LIMIT for d in deltas))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("--timing", action="store_true", help="50 full public emulator ramps")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    if not __debug__ or os.environ.get("M59_DESK_EXTRAS"):
        sys.exit("Enable assertions and run without a side file")
    original = args.original.read_bytes()
    image = verify(original)
    if args.timing:
        with ProcessPoolExecutor(args.jobs) as pool:
            jobs = {p + c: pool.submit(measure, original, image, *p, *c)
                    for p in POINTS for c in CASES}
            report({k: job.result() for k, job in jobs.items()})
