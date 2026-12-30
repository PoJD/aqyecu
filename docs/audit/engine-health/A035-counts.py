#!/usr/bin/env python3
"""A035. Read-only R19 decision and cam telemetry checks from the project root.

Run with python3 -IB. Without an image this only exercises the page reader.
Supply the private original for the two instruction-block comparisons.
--gate and --cam add the slow public emulator experiments. --owner-desk uses
the owner's side file instead, if available. No verdict is issued or stored.
"""

import argparse
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("ecu").resolve()))
sys.path.insert(1, str(Path("tools").resolve()))
import ecuframe
import m59bus
import m59ecu
import m59img
import m59tel as t
import m59try
import m96cpu
import m96dis
import preflash


R19 = "5588b504565bbcd9f2665c449305631e222876d92d0dae2a041614e2e3cba582"


def sample(i):
    """At 5,000 rpm exactly 80 judgements every 480 ms, one decision per slot.

    Four positive decisions per 80 judgements gives one per twenty. Start
    near wrap so both the word and two of the slot bytes turn over.
    """
    slot = i % 4
    n = 65500 + 80*i
    raw = bytes((0xB0, (108-78) << 2 | slot, (250+i) & 255, 0, 0,
                 n & 255, (n >> 8) & 255, 177))
    d = m59bus.decode(m59bus.REST, raw)
    assert d["knock_cylinder"] == (1, 3, 4, 2)[slot]
    return ecuframe.Row(i*0.48, 0, 11, d)


def reader():
    rows = [sample(i) for i in range(8)]
    for count in (4, 8):
        print(f"\n{count} frames, {80*(count-1)} global judgements, "
              f"{4*(count-1)} actual decisions, one in twenty")
        print("matched slot exposure", 80*(count-4), "judgements and", 4*(count-4), "decisions")
        ecuframe.report_own_counts(rows[:count])


def cpu_for(image, start):
    offset = start // 0x4000 * 0x4000
    bus = m96cpu.Flat(image[offset:offset+0x4000], at=0xC000)
    cpu = m96cpu.Cpu(bus)
    cpu.reset()
    return cpu


def run_blocks(orig, img):
    # Compare selected branch points and all working bytes against the original.
    # The next instruction at F829 reloads FD. The following comparison or SUBB
    # sets the flags again. VT may remain latched, so this is a data/control test.
    cpus = [cpu_for(im, m59try.KNOCK_HOOK) for im in (orig, img)]
    tally = Counter()
    for slot, score, raw, old, nj, enabled in product(
            range(4), (0, 98, 99, 100, 255), (0, 178, 179, 180, 255),
            (0, 127, 255), (0, 127, 255, 65535), (False, True)):
        arm = "off" if not enabled else "reference" if score > 99 else "absolute" if raw > 179 else "quiet"
        tally[arm] += 1
        outputs = []
        for cpu in cpus:
            mem = cpu.m
            mem[0xE0] = 2*slot
            mem[0xF5], mem[0xF1], mem[0xFA] = score, 99, raw
            mem[0x88], mem[0x93] = int(enabled) << 7, 0
            mem[0xFC], mem[0xFD] = slot, 33
            mem[0xD296], mem[0xCDCE+2*slot] = 179, 99
            lo, hi = t.K_CELLS
            mem[lo:hi] = bytes([old]) * (hi-lo)
            cpu.ww(t.K_JUDGED, nj)
            cpu.pc, cpu.psw = 0xF809, 0
            cpu.run(stop=(0xF865, 0xF83B), limit=50)
            outputs.append((cpu.pc, bytes(mem[0xE0:0x100])))
        assert outputs[0] == outputs[1]
        assert bool(mem[0xFC] & 128) == (arm in ("reference", "absolute"))
        expected = bytearray([old]) * (hi-lo)
        if arm in ("reference", "absolute"):
            expected[t.K_COUNTS-lo+2*slot+int(arm == "absolute")] = (old+1) & 255
        expected[-2:] = ((nj+enabled) & 65535).to_bytes(2, "little")
        assert mem[lo:hi] == expected
    print("Decision branch checks", dict(tally))

    cpus = [cpu_for(im, m59try.PUT_HOOK) for im in (orig, img)]
    cases = 0
    for slot, value, old, entered in product(range(4), (0, 1, 20, 255), (0, 127, 255), (False, True)):
        states = []
        for cpu in cpus:
            mem = cpu.m
            mem[0xFE:0x100] = bytes((slot, 0))
            mem[0xFC:0xFE] = bytes((2*slot, 0))
            mem[0xF2], mem[0xFB] = value, 32 * entered
            mem[0xF4:0xF6] = bytes((65, 81))
            mem[lo:hi] = bytes([old]) * (hi-lo)
            cpu.ww(m96cpu.SP, 0xD400)
            cpu.pc, cpu.psw = m96dis.logical(m59try.PUT_HOOK), 0
            cpu.run(stop=(m96dis.logical(0x2195A),), limit=32)
            states.append((cpu.sp, bytes(mem[0xF0:0x100]), bytes(mem[0xCDEE:0xCE06])))
        assert states[0] == states[1]
        assert mem[0xCDEF+2*slot] == value
        expected = bytearray([old]) * (hi-lo)
        if entered and value:
            expected[t.K_PUT-lo+slot] = (old+1) & 255
        assert mem[lo:hi] == expected
        cases += 1
    print("Stored-retard checks", cases)


def cam_edge(img):
    """Cold RAM, an 820 rpm idle, a moved simulated edge and then no edge."""
    e = preflash.engine(img, 0, wait=1.65)
    phases = []

    def samples(label):
        batch = [(time, m59bus.decode(ident, d)) for time, ident, d in e.sent
                 if ident == m59bus.REST and d[0] >> 4 == 11]
        rows = [ecuframe.Row(time, d["counter"], 11, d) for time, d in batch]
        print(label, "edge samples", dict(Counter(d["cam_edge"] for tm, d in batch)),
              "learnt", [d["cam_ref"] for tm, d in batch], "C0F8.1 at end", (e.m[0xC0F8] >> 1) & 1,
              "A9 at end", hex(e.m[0xA9]), "resets", e.resets)
        phases.extend(rows)
        e.sent.clear()

    samples("power")
    e.key()
    e.crank(820)
    e.run(3.0)
    samples("normal")
    e.CAM += 5
    e.run(2.0)
    samples("moved")
    e.CAM = 125  # outside the model's 0..119 half teeth, thus no more edges
    e.run(1.5)
    samples("edge missing, first half")
    e.run(1.5)
    samples("edge missing, second half")
    ecuframe.report_own_counts(phases)


def gate(orig, img, recipe, previous):
    """Call preflash.one and inspect its two unchanged runs in both directions."""
    from unittest.mock import patch
    kept = preflash.settle(img)
    observations = []
    actual = preflash._knocked
    actual_run = m59ecu.Ecu.run
    states = []

    def observe_run(e, *args, **kwargs):
        at = actual_run(e, *args, **kwargs)
        if (at == preflash.KNOCK_BACK and e.bank == 3
                and preflash.KNOCK_BACK in kwargs.get("stop", ())):
            states[-1].append((round(e.time, 6), e.m[0xA4], e.m[0xA6],
                               e.m[0xD2B2], e.m[0xD2B7], e.m[0xD2B8]))
        return at

    def observe(*args, **kwargs):
        states.append([])
        result = actual(*args, **kwargs)
        judged, put, trace, e = result
        nj, nc = e.steady
        events = [(u, a) for u, a in preflash.sparks_of(e, 0)
                  if e.begun < u <= e.coils[nc - 1][0]]
        print("decisions, positive, recalls, steady decisions, sparks, resets",
              len(judged), sum(k for s, k in judged), len(put), nj, len(events), e.resets)
        print("spark start/end and maximum spacing (ms)",
              events[0], events[-1],
              round(1000 * max(q[0] - p[0] for p, q in zip(events, events[1:])), 4))
        print("steady interval (s)", e.begun, e.coils[nc - 1][0])
        print("counts by slot, restores, judged",
              [(e.m[a] - e.first[a]) & 255 for a in range(t.K_COUNTS, t.K_JUDGED)],
              (e.cpu.rw(t.K_JUDGED) - e.first[t.K_JUDGED] -
               256 * e.first[t.K_JUDGED + 1]) & 65535)
        observations.append((events, judged, trace[:nj]))
        return result

    name = next(n for n, f, arg in preflash.CHECKS if f is preflash.counted)
    with patch.object(preflash, "_knocked", observe), patch.object(m59ecu.Ecu, "run", observe_run):
        outcome = preflash.one((name, img, orig, (previous, ("maps",)), kept, recipe))
    print("gate", outcome[:3])
    (a, ja, ta), (b, jb, tb) = observations
    changes = [(i, list(x), list(y)) for i, (x, y) in enumerate(zip(ta, tb)) if x != y]
    print("same decisions", ja == jb, "steady retard differences", len(changes),
          "first and last", changes[:1], changes[-1:])

    if len(states[0]) == len(ja) and len(states[1]) == len(jb):
        print("selected decisions, zero based, time, A4, A6, D2B2, D2B7, D2B8, pre-update retards")
        for i in (100, 282, 283, 284, 285, 288, 497):
            if i < min(len(ta), len(tb)):
                print(i, ja[i], states[0][i], list(ta[i]), jb[i], states[1][i], list(tb[i]))

    def distance(p, q):
        return abs((p[1] - q[1] + 360) % 720 - 360)

    differences = [distance(p, q) for p, q in zip(a, b)]
    offset = max(abs(p[0] - q[0]) for p, q in zip(a, b))
    print("same-index mismatches, maximum degrees, maximum time offset in ms",
          sum(d > preflash.SPARK_LIMIT for d in differences), max(differences), 1000*offset)
    for x, y in ((a, b), (b, a)):
        unmatched = [i for i, p in enumerate(x)
                     if not any(distance(p, y[k]) <= preflash.SPARK_LIMIT
                                for k in range(i % 4, len(y), 4)
                                if abs(y[k][0] - p[0]) <= preflash.SPARK_TURN)]
        print("unmatched at gate tolerance", len(unmatched), "first/last", unmatched[:1], unmatched[-1:])
        if unmatched:
            i = unmatched[0]
            print("first pair", i, x[i], y[i])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", nargs="?", type=Path)
    parser.add_argument("--cam", action="store_true", help="replay a missing cam edge")
    parser.add_argument("--gate", action="store_true", help="inspect the counted test on both runs")
    parser.add_argument("--owner-desk", action="store_true", help="use the owner's private desk")
    args = parser.parse_args()
    if args.original is None and (args.cam or args.gate or args.owner_desk):
        parser.error("these options need the original image")
    reader()
    if args.original is None:
        return
    if args.owner_desk:
        if not m59ecu.extras(beside=str(args.original)):
            parser.error("no owner configuration available")
    elif m59ecu.extras():
        parser.error("owner configuration active, select --owner-desk or use the public defaults")
    print("Owner configuration active", bool(m59ecu.extras()))
    orig = args.original.read_bytes()
    if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        parser.error("original does not match the reviewed AQY")
    releases = json.loads(Path("ecu/tel_releases.json").read_text(encoding="utf-8"))

    def build(number):
        entry = releases[str(number)]
        image = bytes(m59img.shaped(orig, entry["recipe"])[0])
        if hashlib.sha256(image).hexdigest() != entry["sha256"]:
            raise ValueError(f"release {number} differs from its manifest")
        return image

    img = build(19)
    if hashlib.sha256(img).hexdigest() != R19:
        parser.error("expected the third R19 build")
    print("Rebuilt", R19)
    run_blocks(orig, img)
    if args.cam:
        cam_edge(img)
    if args.gate:
        gate(orig, img, releases["19"]["recipe"], build(18))


if __name__ == "__main__":
    main()
