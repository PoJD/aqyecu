"""A035.1. Observe the last limit write before each knock decision, offline.

Run python3 -IB docs/audit/engine-health/A035-limit.py ORIGINAL at the project
root. Optionally add --owner-desk and/or --delay-ms 120 or 480. The two
runs use the project's paired test inputs. No gate record or image is saved.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path("ecu").resolve()))
import m59ecu
import m59img
import m59try
import preflash as pf


LIMIT = 0xD2B7


def observe(image, verify):
    """Use existing stop points. Route writes on the limit's page through the bus."""
    init, store, run = m59ecu.Ecu.__init__, m59ecu.Ecu.wb, m59ecu.Ecu.run
    writes, decisions = [], []

    def watch(e, *args, **kwargs):
        init(e, *args, **kwargs)
        e.wslow = bytearray(e.wslow)
        e.wslow[LIMIT >> 8] = 1

    def write(e, addr, value):
        store(e, addr, value)
        if addr == LIMIT:
            inputs = None
            # At 119B4 the original code stores the upper limit. The emulator
            # has advanced the PC to the following instruction by this call.
            if (e.bank, e.cpu.pc) == (4, 0xD9B9):
                base = 0xCE10 if e.m[0x88] & 2 else 0xCDEE
                cells = list(e.m[base:base + 8:2])
                term = e.m[e.cpu.reg(0xFA)]
                inputs = (f"{base:04X}", cells, term)
                if sum(cells) // 4 != e.m[0xD2B9] or min(255, e.m[0xD2B9] + term) != value:
                    raise ValueError(f"limit inputs at store time need review: {inputs}")
            writes.append((e.time, e.bank, e.cpu.pc, e.m[LIMIT], e.m[0xD2B9], inputs))

    def advance(e, *args, **kwargs):
        pc = run(e, *args, **kwargs)
        if pc == pf.KNOCK_BACK and e.bank == 3 and pc in kwargs.get("stop", ()):
            if not writes or writes[-1][3] != e.m[LIMIT]:
                raise ValueError("the last observed write does not explain the limit")
            decisions.append((e.time, len(writes) - 1, e.m[0xD2B2]))
        return pc

    with patch.object(m59ecu.Ecu, "__init__", watch), patch.object(m59ecu.Ecu, "wb", write), \
            patch.object(m59ecu.Ecu, "run", advance):
        judged, put, trace, e = pf._knocked(image)
    if e.resets or len(decisions) != len(judged) or len(trace) != len(judged):
        raise ValueError("unexpected reset or incomplete decision trace")
    if verify:
        j0, p0, t0, other = pf._knocked(image)
        if ((judged, put, trace) != (j0, p0, t0)
                or any(getattr(e, k) != getattr(other, k)
                       for k in ("steady", "resets", "coils", "sent", "m"))
                or (e.cpu.states, e.cpu.instructions) != (other.cpu.states, other.cpu.instructions)):
            raise ValueError("observer changes the replay")
        print("observer cross-check passed")
    n, nc = e.steady
    coils = [(t, a) for t, a in pf.sparks_of(e, 0) if e.begun < t <= e.coils[nc - 1][0]]
    print("decisions, positives, restores, steady decisions, sparks",
          len(judged), sum(k for _, k in judged), len(put), n, len(coils))
    return judged, trace[:n], coils, e.begun, decisions, writes


def detail(pair, k):
    for name, (judged, trace, _, start, decisions, writes) in zip(("R19", "control"), pair):
        now, j, step = decisions[k]
        print(f"{name} decision {k} at {1000*(now-start):.3f} ms",
              "slot and bit", judged[k], "step", step, "retards", list(trace[k]))
        for at, bank, pc, value, avg, inputs in writes[j:j+2]:
            print(f"  {1000*(at-start):.3f} ms  {bank}:{pc:04X} (next PC)  D2B7={value}  D2B9={avg}", inputs)


def compare(pair):
    (ja, a, ca, *_), (jb, b, cb, *_) = pair
    print("same decision sequence", ja == jb)
    print("steady length differences, decisions and sparks", len(a) - len(b), len(ca) - len(cb))
    if not a or not b or not ca or not cb:
        raise ValueError("no usable steady interval")
    different = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
    print("different steady retard vectors", len(different), "of", min(len(a), len(b)))
    if different:
        k = different[0]
        print("first difference (zero based)", k, list(a[k]), list(b[k]))
        detail(pair, max(0, k - 1))
    errors = [abs((x[1] - y[1] + 360) % 720 - 360) for x, y in zip(ca, cb)]
    print("paired by index, above", pf.SPARK_LIMIT, "deg",
          sum(v > pf.SPARK_LIMIT for v in errors), "of", len(errors), "max", round(max(errors), 4))
    for label, src, dst in (("R19 to control", ca, cb), ("control to R19", cb, ca)):
        missing = [i for i, (t, a) in enumerate(src)
                   if not any(abs(t-u) <= pf.SPARK_TURN and abs((a-b+360) % 720 - 360) <= pf.SPARK_LIMIT
                              for u, b in dst[i % 4::4])]
        print(label, "without same-slot match", len(missing), "first", missing[:1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("--owner-desk", action="store_true")
    parser.add_argument("--verify-observer", action="store_true",
                        help="also replay both runs without observing writes")
    parser.add_argument("--delay-ms", type=int, choices=(0, 120, 480), default=0)
    args = parser.parse_args()
    if args.owner_desk:
        if not m59ecu.extras(beside=str(args.original)):
            parser.error("owner configuration unavailable")
    elif m59ecu.extras():
        parser.error("owner configuration active, select --owner-desk or use the public defaults")
    original = args.original.read_bytes()
    if hashlib.sha256(original).hexdigest() != m59img.ORIGINAL_SHA256:
        parser.error("unrecognized original")
    release = json.loads(Path("ecu/tel_releases.json").read_text(encoding="utf-8"))["19"]
    img = bytes(m59img.shaped(original, release["recipe"])[0])
    digest = hashlib.sha256(img).hexdigest()
    if digest != release["sha256"]:
        parser.error("rebuilt R19 differs from the manifest")
    bare = bytearray(img)
    for at, old in ((m59try.KNOCK_HOOK, m59try.KNOCK_OLD), (m59try.PUT_HOOK, m59try.PUT_OLD)):
        if bare[at:at+len(old)] == old:
            parser.error("expected both counting hooks")
        bare[at:at+len(old)] = old
    a, b, c, d, z = pf.KNOCKS
    delay = args.delay_ms / 1000
    levels = ((a[0], a[1] + delay), b, c, d, (z[0], z[1] - delay))
    print("R19", digest, "owner desk", bool(m59ecu.extras()), "delay ms", args.delay_ms, flush=True)
    with patch.object(pf, "_original", original), patch.object(pf, "KNOCKS", levels):
        compare([observe(data, args.verify_observer) for data in (img, bytes(bare))])


if __name__ == "__main__":
    main()
