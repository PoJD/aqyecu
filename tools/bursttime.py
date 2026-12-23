#!/usr/bin/env python3
"""The period of the ECU's own burst by engine speed -- what its main
loop's pass costs, read off the bus.

0x280 opens the burst the ECU sends from its 10 ms pass. An image that
adds work to that pass (ecu/README.md, *The idle's bytes trimmed by the
ECU*, *What a pass costs*) is held to this: the mean period, its 99th
percentile and how many bursts in a thousand come 13 ms and more after
the one before, by engine speed, capture by capture -- to set beside the
captures on the images before it (the factory's code: `66`, `75`).

**A 0x280 the adapter missed reads here as a period of two passes**, and it
misses about 6 % of them (canfuel's `busload.py --catch`): most of the
bursts of 17 ms and more, and a mean of about 10.6 ms, are the adapter's and
not the ECU's, on every image alike. Only a difference between captures
says anything of the pass.

    python tools/bursttime.py FILE...
    python tools/bursttime.py --steps FILE      # a ...-tel8 capture

`--steps`: on a capture whose 0x6B2 changes its four with the engine
running (a trimming image's steps, each with a record written in the
same pass), the longest of the burst's periods within `NEAR_S` of each
change, beside the same figure at as many moments of the same standing
idle with no change.

Read only. Standard library only."""
import argparse
import bisect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import canlog  # noqa: E402
import ecuframe  # noqa: E402

BURST_ID = 0x280
#: engine speed, rpm: stopped, the idle, and up through the pulls
BANDS = ((0, 1), (600, 1000), (1000, 2500), (2500, 4000), (4000, 5200), (5200, 7000))
LATE_MS = 13            # a burst this long after the one before: a pass late or left out
GAP_MS = 200            # longer: the ECU off, or the capture cut
MIN_N = 500
NEAR_S = 0.05


def periods(frames):
    """[(t in seconds from the first frame, rpm, ms since the burst
    before)] of every 0x280 that follows one within `GAP_MS`."""
    out, last = [], None
    t0 = frames[0].ts_ms if frames and frames[0].ts_ms is not None else None
    for f in frames:
        if f.can_id != BURST_ID or len(f.data) < 4 or f.ts_ms is None:
            continue
        if last is not None and 0 < f.ts_ms - last < GAP_MS:
            out.append(((f.ts_ms - t0) / 1000.0, (f.data[2] | f.data[3] << 8) / 4.0,
                        f.ts_ms - last))
        last = f.ts_ms
    return out


def by_band(rows, bands=BANDS):
    """{band: (n, mean ms, the 99th percentile, the longest, late a
    thousand)} of `periods()`'s rows, a band with `MIN_N` and more."""
    out = {}
    for lo, hi in bands:
        v = sorted(ms for _, rpm, ms in rows if lo <= rpm < hi)
        if len(v) < MIN_N:
            continue
        n = len(v)
        out[(lo, hi)] = (n, sum(v) / n, v[n * 99 // 100], v[-1],
                         1000.0 * sum(1 for x in v if x >= LATE_MS) / n)
    return out


def longest_near(rows, times, near=NEAR_S):
    """For each of `times`, the longest period of a burst within `near`
    seconds of it (None where no burst is)."""
    ts = [t for t, _, _ in rows]
    out = []
    for t in times:
        i, j = bisect.bisect_left(ts, t - near), bisect.bisect_right(ts, t + near)
        out.append(max((rows[k][2] for k in range(i, j)), default=None))
    return out


def report(path, out=sys.stdout):
    rows = periods(canlog.parse_file(path))
    print(f"{os.path.basename(path)}: the burst's period (0x{BURST_ID:03X}), "
          f"{len(rows)} of them", file=out)
    for (lo, hi), (n, mean, p99, top, late) in by_band(rows).items():
        print(f"  {lo:5d}-{hi:<5d} rpm  n {n:7d}  mean {mean:6.3f} ms  p99 {p99:3d}  "
              f"longest {top:3d}  {LATE_MS} ms and more: {late:6.1f} a 1000", file=out)
    return rows


def report_steps(path, out=sys.stdout):
    """`--steps`: the bursts round each change of 0x6B2's four with the
    engine running. Returns False when the capture holds none."""
    frames = canlog.parse_file(path)
    rows = periods(frames)
    s = ecuframe.selection(path, frames)
    steps = [t for t, _, _ in (s or {}).get("steps", [])]
    if not steps:
        print(f"{os.path.basename(path)}: no change of 0x6B2's four with the engine "
              "running (a trimming image's capture, a step made in it)", file=out)
        return False
    near = [v for v in longest_near(rows, steps) if v is not None]
    # as many moments of the same idle, half way between two changes
    idle = [(a + b) / 2.0 for a, b in zip(steps, steps[1:]) if b - a > 4 * NEAR_S]
    calm = [v for v in longest_near(rows, idle) if v is not None]

    def line(what, v):
        v = sorted(v)
        return (f"  {what:34s} n {len(v):4d}  median {v[len(v) // 2]:3d} ms  "
                f"longest {v[-1]:3d} ms  {LATE_MS} ms and more: "
                f"{sum(1 for x in v if x >= LATE_MS)}") if v else f"  {what}: none"
    print(f"{os.path.basename(path)}: the longest period of a burst within "
          f"{1000 * NEAR_S:.0f} ms of each change of the four ({len(steps)} changes)",
          file=out)
    print(line("round a change (a record written)", near), file=out)
    print(line("half way between two changes", calm), file=out)
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("captures", nargs="+", metavar="FILE")
    ap.add_argument("--steps", action="store_true",
                    help="the bursts round each change of 0x6B2's four with the "
                         "engine running (a ...-tel8 capture)")
    a = ap.parse_args(argv)
    ok = True
    for path in a.captures:
        report(path)
        if a.steps:
            ok &= report_steps(path)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
