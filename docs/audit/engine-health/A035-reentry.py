"""Replay R19's compiled tooth measurement, without writing an image or a verdict.

From the repository root, run python3 -IB docs/audit/engine-health/A035-reentry.py ORIGINAL
Add --require-fixed to exit 1 if any case fails the measurement checks.
The out-of-band speed byte and unavailable pointer are isolated input tests.
The ring stays uniform throughout. This is not a full engine simulation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path("ecu").resolve()))
import m59img
import m59tel as t
import m59tune as tune


GAPS = (224, 225, 226, 255, 256, 257, 480, 481, 482, 511, 512, 513)
PERIODS = (15000, 19365, 21300)  # microseconds per half turn
LAST = 44                         # last pass before the interruption


def probe(image, period, gap, mode):
    cells = {t.LATCH + 1: 0x38, t.OURS: t.OURS_KEY, t.X_REG: 750_000 // period, t.Y_REG: 14}
    cpu = t._Banked(t._data6(image, cells), image)
    # At 19,365 and 21,300 us, leave segment 24 partly sampled after pass 44.
    origin = 2500 if period == 15000 else 24 * period + 11000 - LAST * 10000

    def call(name):
        cpu._push(0xAAAA)
        cpu.run(tune.ENTRY[name], {0xAAAA})

    def step(i, state="valid"):
        segment, n = divmod((origin + i * 10000) * 30 // period, 30)
        cpu.m[t.CUT[0]] = int(state != "off") << t.CUT[1]
        cpu.m[t.X_REG] = {"low": t.TE_LOW - 1, "high": t.TE_HIGH}.get(state, 750_000 // period)
        cpu.m[0x3E] = segment % 4
        cpu.ww(t.TEETH_NEXT, t.TEETH_RING + (0 if state == "mark" else 2 * n))
        cpu.ww(t.TEETH_MARK, segment * period & 65535)
        for j in (9, 15, 24):
            stamp = (segment - int(n < j)) * period + round(j * period / 30)
            cpu.ww(t.TEETH_RING + 2 * (j - 1), stamp & 65535)
        call("step")
        counts = bytes(cpu.m[t.TE_SEEN:t.TE_SEEN + 4])
        net = tuple(int.from_bytes(cpu.m[k:k + 2], "little", signed=True)
                    for k in range(t.TE_NET, t.TE_NET + 8, 2))
        return counts, net

    call("boot")
    for i in range(LAST + 1):
        before, net = step(i)
        if any(net):
            raise ValueError(f"nonzero baseline at pass {i}: {net}")
    if not any(before):
        raise ValueError("no measurements before interruption")
    faults = set()
    for i in range(LAST + 1, LAST + gap + 1):
        if step(i, mode) != (before, net):
            faults.add("counted-during-gap")
    first = bad_net = None
    for n in range(1, 45):
        counts, result = step(LAST + gap + n)
        if n == 1:
            wait = cpu.m[t.TE_WAIT] if hasattr(t, "TE_WAIT") else "-"
        if counts != before and first is None:
            first = n
        if any(result) and bad_net is None:
            bad_net = result
            faults.add("nonzero")
    if first is None:
        faults.add("no-return")
    elif mode == "off" and first <= t.TE_SETTLE:
        faults.add("early")
    print(period, mode, gap, wait, first, bad_net or result, ",".join(sorted(faults)) or "ok")
    return not faults


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("--require-fixed", action="store_true")
    args = parser.parse_args()
    original = args.original.read_bytes()
    if hashlib.sha256(original).hexdigest() != m59img.ORIGINAL_SHA256:
        parser.error("original does not match the project")
    release = json.loads(Path("ecu/tel_releases.json").read_text(encoding="utf-8"))["19"]
    image = m59img.shaped(original, release["recipe"])[0]
    digest = hashlib.sha256(image).hexdigest()
    if digest != release["sha256"]:
        parser.error("rebuilt R19 differs from the manifest")
    print("R19", digest)
    print("period_us mode gap wait_on_return first_increment first_nonzero_or_final_net_us status")
    with t.tel9():
        runs = [probe(image, period, gap, mode) for period in PERIODS
                for mode in ("off", "low", "high", "mark") for gap in GAPS]
    print(f"{runs.count(False)} of {len(runs)} cases failed")
    return int(args.require_fixed and not all(runs))


if __name__ == "__main__":
    sys.exit(main())
