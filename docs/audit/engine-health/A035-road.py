#!/usr/bin/env python3
"""A035. Read-only host analysis checks. Run with python3 -IB from the root.

Use the project's canfuel checkout alongside aqyecu. The fixture arguments
are optional. Only in-memory data are changed. No bus or table cache writes.
"""

import argparse
import io
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path("tools").resolve()), str(Path("lab").resolve())]
import aftercapture
import bus
import canlog
import dyno
import revmatch
import tipinscan


def dispatch(path):
    with patch.object(aftercapture, "run") as call, \
            patch.object(aftercapture, "session_logs", return_value=([], {})):
        aftercapture.step_knock(path, None, io.StringIO())
    expected = [aftercapture.tool("revmatch.py"), path]
    print("164 aftercapture revmatch calls", sum(a.args[1] == expected for a in call.call_args_list))


def exposure(num, t):
    ok = bus.full(t) & (t["rpm"] >= dyno.BAND[0]) & (t["rpm"] < dyno.BAND[1])
    seconds = [float((ok & (t["gear"] == g)).sum()) * bus.pulls.ROW_S for g in dyno.GEARS]
    print(num, "image comparison seconds by gear", dyno.GEARS, seconds, "total", sum(seconds))


def grades(rows):
    shifts = revmatch.shifts(rows)
    print("164 intact down, up", sum(x["from"] > x["to"] for x in shifts),
          sum(x["from"] < x["to"] for x in shifts))
    # Hold the gear on each side intact. Remove only pre-lock 0x280 rows.
    at = 324.779
    focus = [r for r in rows if 315 < r[0] < 334]
    for width in (0, 0.270, 0.400):
        keep = [r for r in focus if not at - width < r[0] < at]
        got = [s for s in revmatch.shifts(keep)
               if (s["from"], s["to"]) == (5, 4) and abs(s["t"] - at) < 0.1]
        print(f"164 mask {width:.3f} s, {len(focus) - len(keep)} rows removed",
              [(s["t"], s["grade"], round(s["miss"]), round(s["low"]), round(s["high"]))
               for s in got])


def raised(frame, fraction):
    """Disturb the recorded rpm signal upstream of gear classification."""
    d = frame.data
    if not fraction or frame.can_id != 0x280 or d[5] < 205:
        return frame
    value = round(int.from_bytes(d[2:4], "little") * (1 + fraction))
    return canlog.Frame(frame.ts_ms, frame.can_id, d[:2] + value.to_bytes(2, "little") + d[4:])


def coverage(label, t):
    rows, _ = dyno.slip_rows(t)
    seconds = float(np.sum(bus.full(t) & (t["gear"] == 5))) * bus.pulls.ROW_S
    residual = [(rpm, round(v, 3)) for c, g, rpm, _, v, _ in rows if g == 5]
    print(f"164 {label}, {seconds:.1f} full seconds in fifth, (rpm band, excess %)", residual)


def slip(path, frames):
    # The program itself reads only these four identifiers. Keep original
    # adapter timestamps and give every input the same start time.
    for fraction in (0.0, 0.03, 0.04, 0.05):
        with patch.object(canlog, "parse_file",
                          return_value=[raised(f, fraction) for f in frames]):
            t, _ = bus.build(str(path))
        coverage(f"before selection {fraction:.0%}", t)
        if not fraction:
            exposure(164, t)
            coverage("after selection 4%", dyno.planted(t, 164, 5, share=0.04))


def cold(label, u):
    edges = bus.BINS["oil"]
    bins = u["bins"]
    seconds = sum(bins["oil"][:edges.index(60)])
    by_start = sum(row["cold"] for row in u["starts"])
    print(f"{label} run {u['running']:.3f}, oil unknown {bins['oil_unknown']:.3f}, "
          f"under 60 C from bins {seconds:.3f}, from starts {by_start:.3f} s")
    out = io.StringIO()
    with patch.object(bus, "gather", return_value=({}, {1: u})), \
            patch.object(dyno, "days", return_value=({}, {})):
        dyno.use(out)
    print(out.getvalue().splitlines()[-1].strip())


def controls():
    # A running engine already loaded at the first observation. All 600
    # seconds belong in the cold exposure but there is no observed start.
    b = np.array([[i/100, 3200, 100, 114, 0] for i in range(60001)])
    oil = np.array([[i, 30] for i in range(601)])
    cold("synthetic", bus.use(b, np.empty((0, 3)), oil, oil))

    # Feed the actual shift fit a known curve on both sides of 5,800 rpm.
    n = np.arange(2500, 6501, 25, dtype=float)
    t = dict(rpm=n, road=150 - np.maximum(n - 5000, 0) * 0.065,
             intake=np.full(len(n), 15.0), capture=np.full(len(n), 100),
             t=np.arange(len(n)) * 0.5)
    out = io.StringIO()
    with patch.object(dyno.pull, "rows", return_value=t), \
            patch.object(dyno.pulls, "captures", return_value=[100]):
        found = dyno.shift(draws=4, out=out)
    print("synthetic 4 to 5 at 5800 rpm", f"{found[(4, 5)][4]:+.1%}",
          out.getvalue().splitlines()[-1].strip())

    # A planted +14 Nm effect. The four captures differ by +/-1 Nm within
    # each label. Change only gear coverage for the second fit.
    c = np.repeat([63, 64, 92, 93], 60)
    original = c < 92
    rpm = np.tile(np.linspace(3100, 5500, 60), 4)
    t = dict(capture=c, rpm=rpm, gear=np.where(original, 4, 5),
             air=np.full(len(c), 15.0),
             road=np.where(original, 140., 154.) + np.where(c % 2, 1, -1))
    first, second = dyno.image_of(63), dyno.image_of(92)
    for case in ("separate gears", "same gear"):
        _, _, got = dyno._compare(t, [first, second], first, dyno.BAND, False, io.StringIO())
        print("synthetic +14 Nm", case, f"{got[second][0]:+.2f} Nm", got[second][2])
        t["gear"][:] = 4


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--idle", default="test/fixtures/105_tel8r6idle_z1.txt")
    parser.add_argument("--earlier", default="test/fixtures/162_tel9r18spark15_z1.txt")
    parser.add_argument("--drive", default="test/fixtures/164_tel9r18spark3_z1.txt")
    args = parser.parse_args()
    controls()
    cold("105", bus.build(args.idle)[1])
    exposure(162, bus.build(args.earlier)[0])
    dispatch(args.drive)
    frames = [f for f in canlog.parse_file(args.drive)
              if f.can_id in {0x280, 0x1A0, 0x288, 0x420}]
    grades(tipinscan.read(args.drive, frames))
    slip(args.drive, frames)


if __name__ == "__main__":
    main()
