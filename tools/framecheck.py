#!/usr/bin/env python3
"""Is a capture damaged by the adapter? -- the check after a capture's first minute.

With the laptop on its charger and the USBtin's ground not connected, about
a line in a thousand came out of the adapter malformed or twice, with
identifiers this bus does not carry (20/12/2026; docs/engine-health/plan.md,
*The charger and the USBtin*). The ground lead cured it. This check is run
on every capture once its first minute is in, on the file still being
written, so that a lead forgotten shows at once and not in the cloud's
reading:

    python tools/framecheck.py CAPTURE [--skip S] [--seconds S]

It counts, after the first --skip seconds of frames (default 3: a key-on
wakes the bus with a burst of its own):

  * malformed lines -- not `t`, three hex digits of identifier, a length
    0-8, that many bytes and an optional four-digit timestamp;
  * `r`, `R` and `T` lines -- remote and extended frames, which no unit on
    this bus sends;
  * a line the same as the one before it, timestamp and all;
  * frames whose identifier is not among the bus's own (BUS_IDS).

CLEAN (exit 0) when every count is nil; DAMAGED (exit 1) otherwise, with the
first few lines of each kind and what to check: the USBtin's GND lead to the
MFD's connector B, else the laptop off its charger. A capture's key-off at
its end can show a burst the same way: the check is meant for the first
minutes, the engine or at least the ignition on throughout.
"""
import argparse
import re
import sys

BUS_IDS = frozenset({
    "050", "0C2", "1A0", "280", "288", "320", "420", "480", "488", "4A0",
    "520", "5A0", "5D0", "5D8",
    "200",                 # the tester: VCDS opening a session (canfuel's can-decoding.md)
    "6B0", "6B1", "6B2",   # the ECU's own frames, on the images that send them
    "6B3",                 # the front probe at every conversion (`...-tel7`)
})
FRAME = re.compile(r"^t([0-9A-F]{3})([0-8])")
STAMP_WRAP = 60000


def check(lines, skip=3.0, seconds=None):
    """Counts and examples over the frame lines of a capture."""
    out = {"frames": 0, "malformed": [], "rRT": [], "twice": [], "odd": [],
           "odd_ids": set(), "span": 0.0}
    t0 = last = None
    elapsed = 0.0
    prev = None
    for line in lines:
        line = line.rstrip("\r\n")
        if not line or line.startswith("#"):
            continue
        m = FRAME.match(line)
        stamp = None
        if m:
            n = 5 + 2 * int(m.group(2))
            if len(line) == n + 4:
                try:
                    stamp = int(line[n:], 16)
                except ValueError:
                    stamp = None
        if stamp is not None:
            if last is not None:
                d = stamp - last
                if d < 0:
                    d += STAMP_WRAP
                if d < 5000:          # a gap that long is not the bus running
                    elapsed += d / 1000.0
            last = stamp
            if t0 is None:
                t0 = 0.0
        if elapsed < skip:
            prev = line
            continue
        if seconds is not None and elapsed > skip + seconds:
            break
        out["frames"] += 1
        out["span"] = elapsed
        if line[:1] in "rRT":
            out["rRT"].append(line)
        elif not m or len(line) not in (5 + 2 * int(m.group(2)),
                                        9 + 2 * int(m.group(2))) \
                or not re.fullmatch(r"[0-9A-F]*", line[5:]):
            out["malformed"].append(line)
        else:
            if line == prev:
                out["twice"].append(line)
            if m.group(1) not in BUS_IDS:
                out["odd"].append(line)
                out["odd_ids"].add(m.group(1))
        prev = line
    return out


def damaged(r):
    return bool(r["malformed"] or r["rRT"] or r["twice"] or r["odd"])


def report(path, r):
    v = "DAMAGED" if damaged(r) else "CLEAN"
    print(f"{path}: {v} -- {r['frames']:,} frames over {r['span']:.0f} s: "
          f"malformed {len(r['malformed'])}, r/R/T {len(r['rRT'])}, "
          f"twice {len(r['twice'])}, identifiers not on this bus "
          f"{len(r['odd_ids'])} ({len(r['odd'])} frames)")
    if not damaged(r):
        return
    for kind in ("malformed", "rRT", "twice", "odd"):
        for line in r[kind][:3]:
            print(f"   {kind:9s} {line}")
    print("Check the USBtin's GND lead to the MFD's connector B; else the "
          "laptop off its charger (docs/engine-health/plan.md, *The charger "
          "and the USBtin*).")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("capture", nargs="+")
    ap.add_argument("--skip", type=float, default=3.0,
                    help="seconds of frames left out at the start (default 3)")
    ap.add_argument("--seconds", type=float,
                    help="read only this many seconds after --skip")
    a = ap.parse_args(argv)
    bad = False
    for p in a.capture:
        with open(p, encoding="latin-1") as f:
            r = check(f, a.skip, a.seconds)
        report(p, r)
        bad |= damaged(r)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
