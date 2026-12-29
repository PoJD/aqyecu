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

It counts, leaving out the key's own bursts -- the first --skip seconds of
frames (default 3: a key-on wakes the bus with a burst of its own), the
same after every silence of the bus (a gap over SILENCE_S: the key off and
on again within the capture), and the KEYOFF_S before one (the key going
off; as `livepage.py` judges them) -- which it only counts apart, as `key`;
and a tester's session the same way, as `tester`: VCDS opens it on 0x200,
the unit answers on 0x200 + its address and the two go on over a channel
they agree (0x300-0x7FF), identifiers the bus's own units never send --
every frame not the bus's own within TESTER_S of the last such frame:

  * malformed lines -- not `t`, three hex digits of identifier, a length
    0-8, that many bytes and an optional four-digit timestamp;
  * `r`, `R` and `T` lines -- remote and extended frames, which no unit on
    this bus sends;
  * a line the same as the one before it, timestamp and all;
  * frames whose identifier is not among the bus's own (BUS_IDS).

CLEAN (exit 0) when every count is nil; DAMAGED (exit 1) otherwise, with the
first few lines of each kind and what to check: the USBtin's GND lead to the
MFD's connector B, else the laptop off its charger. A capture's key-off at
its end shows a burst the same way and is left out with it.

    python tools/framecheck.py FILTERED --against UNFILTERED

*Is anything missing with a filter set in the adapter?* (*the owner*,
29/12/2026, before `usbtin_capture.py --filter kept` is taken on a drive;
docs/engine-health/plan.md, *F2*): two captures of a minute at one standing
idle, the same loads on, one behind the other. Every identifier a fixture
keeps (KEEPS) that the unfiltered one holds has to be in the filtered one,
and as often a second, SHARE of it at the least -- but the odometer's 0x520,
which has only to be there: it says the kilometres and nothing else.
WHOLE (exit 0), MISSING (1) with the identifiers, and 1 as well where either
capture is damaged.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canlog  # noqa: E402

BUS_IDS = frozenset({
    "050", "0C2", "1A0", "280", "288", "320", "420", "480", "488", "4A0",
    "520", "5A0", "5D0", "5D8",
    "200",                 # the tester: VCDS opening a session (canfuel's can-decoding.md)
    "6B0", "6B1", "6B2",   # the ECU's own frames, on the images that send them
    "6B3",                 # the front probe at every conversion (`...-tel7`)
    "6B4", "6B5", "6B6",   # the frames made anew (`...-tel9`, with 0x6B2)
})
# What a fixture keeps (CLAUDE.md, *After every captured session*).
KEEPS = ("1A0", "280", "288", "320", "420", "480", "520", "6B0", "6B1", "6B2", "6B3", "6B4", "6B5", "6B6")
SELDOM = ("520",)     # enough that it comes: the odometer
SHARE = 0.95          # of the unfiltered capture's frames a second
FRAME = re.compile(r"^t([0-9A-F]{3})([0-8])")
STAMP_WRAP = canlog.TIMESTAMP_WRAP_MS   # one clock with the decoder's (the audit's D01.1)
SILENCE_S = 1.0   # a gap between two frames that is the bus stopped: the key
KEYOFF_S = 3.0    # a frame this soon before a silence is the key's, going off
TESTER_S = 10.0   # a tester's session: its channel this long after its last frame


def _times(lines, skip):
    """Each line's time on the bus (gaps of 5 s and more left out) and
    whether it falls in a key's burst: the first `skip` seconds, `skip`
    after a silence, KEYOFF_S before one."""
    times, wakes, offs = [], [0.0], []
    elapsed, last = 0.0, None
    for line in lines:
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
                silent = d > SILENCE_S * 1000     # the bus stopped: the key
                if silent:
                    offs.append(elapsed)
                if d < 5000:          # a gap that long is not the bus running
                    elapsed += d / 1000.0
                if silent:
                    wakes.append(elapsed)
            last = stamp
        times.append(elapsed)
    keys = []
    for t in times:
        keys.append(any(w <= t < w + skip for w in wakes)
                    or any(o - KEYOFF_S <= t <= o for o in offs))
    return times, keys


def _stamp(line, m):
    if m:
        n = 5 + 2 * int(m.group(2))
        if len(line) == n + 4:
            try:
                return int(line[n:], 16)
            except ValueError:
                return None
    return None


def check(lines, skip=3.0, seconds=None, keys=True, carry=None):
    """Counts and examples over the frame lines of a capture; `keys=False`
    counts the key's bursts with the rest (`livepage.py`, which reads a
    capture piece by piece, judges them itself); `carry`, a dict kept
    between the calls on one capture's pieces, holds a tester's session
    across them."""
    carry = {} if carry is None else carry
    out = {"frames": 0, "malformed": [], "rRT": [], "twice": [], "odd": [],
           "odd_ids": set(), "span": 0.0, "key": [], "tester": []}
    lines = [ln.rstrip("\r\n") for ln in lines]
    lines = [ln for ln in lines if ln and not ln.startswith("#")]
    times, at_key = _times(lines, skip)
    if not keys:
        at_key = [False] * len(lines)
    prev = None
    for line, elapsed, key in zip(lines, times, at_key):
        if elapsed < skip:
            prev = line
            continue
        if seconds is not None and elapsed > skip + seconds:
            break
        m = FRAME.match(line)
        st = _stamp(line, m)
        if st is not None:
            if carry.get("last") is not None and carry.get("left", 0) > 0:
                carry["left"] -= (st - carry["last"]) % STAMP_WRAP
            carry["last"] = st
        if m and m.group(1)[0] == "2" and (m.group(1) == "200" or m.group(1) not in BUS_IDS):  # a tester, the unit it calls
            carry["left"] = TESTER_S * 1000
        out["frames"] += 1
        out["span"] = elapsed
        if line[:1] in "rRT":
            kind = "rRT"
        elif not m or len(line) not in (5 + 2 * int(m.group(2)),
                                        9 + 2 * int(m.group(2))) \
                or not re.fullmatch(r"[0-9A-F]*", line[5:]):
            kind = "malformed"
        elif line == prev:
            kind = "twice"
        elif m.group(1) not in BUS_IDS:
            kind = "odd"
        else:
            kind = None
        if kind == "odd" and carry.get("left", 0) > 0:
            out["tester"].append(line)
            carry["left"] = TESTER_S * 1000
        elif kind and key:
            out["key"].append(line)
        elif kind:
            out[kind].append(line)
            if kind == "odd":
                out["odd_ids"].add(m.group(1))
        prev = line
    return out


def rates(lines, skip=3.0, seconds=None):
    """{identifier: frames a second} of a capture, and its seconds."""
    lines = [ln.rstrip("\r\n") for ln in lines]
    lines = [ln for ln in lines if ln and not ln.startswith("#")]
    times, _ = _times(lines, skip)
    end = min(times[-1] if times else 0.0, skip + seconds if seconds is not None else float("inf"))
    seen = {}
    for line, t in zip(lines, times):
        m = FRAME.match(line)
        if m and skip <= t <= end:
            seen[m.group(1)] = seen.get(m.group(1), 0) + 1
    span = end - skip
    return ({k: n / span for k, n in seen.items()} if span > 0 else {}), max(span, 0.0)


def against(filtered, unfiltered):
    """[(identifier, a second filtered, unfiltered, whole)] of what a
    fixture keeps, by two captures' rates()."""
    return [(k, filtered.get(k, 0.0), unfiltered[k],
             filtered.get(k, 0.0) > 0 if k in SELDOM else filtered.get(k, 0.0) >= SHARE * unfiltered[k])
            for k in KEEPS if unfiltered.get(k)]


def damaged(r):
    return bool(r["malformed"] or r["rRT"] or r["twice"] or r["odd"])


def report(path, r):
    v = "DAMAGED" if damaged(r) else "CLEAN"
    print(f"{path}: {v} -- {r['frames']:,} frames over {r['span']:.0f} s: "
          f"malformed {len(r['malformed'])}, r/R/T {len(r['rRT'])}, "
          f"twice {len(r['twice'])}, identifiers not on this bus "
          f"{len(r['odd_ids'])} ({len(r['odd'])} frames)"
          + (f"; at the key, not counted, {len(r['key'])}" if r["key"] else "")
          + (f"; a tester's session, not counted, {len(r['tester'])}"
             if r["tester"] else ""))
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
    ap.add_argument("--against", metavar="UNFILTERED",
                    help="CAPTURE was recorded with a filter in the adapter: hold it to this one, recorded without")
    a = ap.parse_args(argv)
    if a.against:
        if len(a.capture) != 1:
            ap.error("--against holds one capture to another")
        a.capture.append(a.against)
    bad = False
    for p in a.capture:
        with open(p, encoding="latin-1") as f:
            r = check(f, a.skip, a.seconds)
        report(p, r)
        bad |= damaged(r)
    if a.against:
        got = []
        for p in a.capture:
            with open(p, encoding="latin-1") as f:
                got.append(rates(f, a.skip, a.seconds))
        (new, n_s), (old, o_s) = got
        rows = against(new, old)
        if min(n_s, o_s) < 30 or not rows:
            print(f"NOT ENOUGH: {n_s:.0f} s with the filter, {o_s:.0f} s without; half a minute of each at the least")
            return 1
        print("frames a second, with the filter and without:")
        for k, n, o, ok in rows:
            print(f"   0x{k}  {n:6.1f}  {o:6.1f}  {'' if ok else 'MISSING' if not n else 'FEWER'}".rstrip())
        short = [k for k, _, _, ok in rows if not ok]
        print("MISSING -- " + ", ".join("0x" + k for k in short) + ": the drive is recorded without the filter"
              if short else "WHOLE -- everything a fixture keeps is there, as often as without the filter or more")
        bad |= bool(short)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
