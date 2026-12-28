#!/usr/bin/env python3
"""The knock control's retard through the pulls, from the bus alone.

Written 18/12/2026 at the owner's request: could the converter show an
approximation of VCDS block 020 without VCDS? (canfuel's
docs/firmware/frames.md, *The knock control's retard through a pull*.) A first look the same day read the *mean* of
0x280's b4 - b1 through a pull, found half a bit, and declined it. Frame by
frame it is not half a bit.

**What the two bytes are** (read in the ECU's code, ecu/README.md, *The
torque bytes of 0x280*): both are the same torque map's value times an
efficiency of the spark, a curve on how far the spark stands after the
ECU's own optimum. **b4 takes the map's spark with the four cylinders'
mean knock retard, b1 the spark the cylinder now being computed is really
given** -- its own retard, among other terms. A frame carries whichever
cylinder was computed last, so **a retard on one cylinder is on about one
frame in four, at its full size**, and the frames between read nothing,
or a bit or two the other way:

    b4 - b1:   0 0 0 5 0 0 3 0 0 0 5 0 ...   one cylinder at 4.5 degCA

The mean of that is the half bit. The size is the torque that cylinder
loses by the ECU's own curve: on the images of 17/12/2026 about **one bit a
degree at 4,700-5,900 rpm** (3.0 degCA reads 3, 4.5 reads 5), less where
the map's spark stands at the ECU's optimum (the top of `gate-wot`: 3 to
5 degCA read 2 or nothing, the curve being flat there and cut off at the
optimum).

**What is counted.** Over every 0x280 frame of a pull -- the throttle byte
at `PULL_THROTTLE` or more, from `HOLD_FRAMES` after it got there (the
tip-in has a retard of its own), b4 - b1 between `D_MIN` and `D_MAX` (the
rev limiter and a gear change put 40 and more on it) --

* a **spike**: a frame whose difference stands `SPIKE` bits or more over
  both its neighbours'. One cylinder's retard, by construction: a
  difference every cylinder shares (the map's own spark against the
  ECU's reference at some engine speeds, a rounding between the two bytes
  that comes in runs) is on neighbouring frames alike and is no spike;
* a **leaky count** of them, as the converter keeps it: `GAIN` up at
  a spike, one down at every frame, never over `CEIL`. A single retarded
  cylinder spikes on 15-25 % of the frames and the count climbs; the stray
  spikes of a rounding run (under 5 %) leak away. **A retard is present**
  with the count at `PRESENT` or more;
* the pull's **retard**: the largest spike seen while one was present, in
  bits -- about degCA in the middle of the range, an under-reading at the
  top;
* its **knocks**: every time a retard became present, and every time the
  spike grew by `STEP` bits or more while one was (a second knock on the
  same cylinder). A second cylinder knocking beside the first only makes
  spikes more often, and is not counted: **the count is a floor**.

**Against 020** (`--vcds`): on the three captured drives of 17-18/12/2026
(`86`, `87`, `88`: 46 pulls beside a 020 log) every pull 020 shows 1.5
degCA or more in but one has a knock here (12 of 13), and none of the 33
pulls where 020 reads zero throughout has. The one missed is 3.0 degCA at
6,250 rpm on `gate-wot`, where the map stood at the optimum. **On the
original calibration the bus is blind above about 5,900 rpm** (`49`,
`55`: three cylinders at 3-4.5 degCA and b1 is b4 in every frame; 6 of
`55`'s 11 pulls with a retard found, the five missed all knocking at the
top only) -- *reasoned*, not read: its spark up there stands before the
ECU's optimum, where the efficiency is cut off at its top; about 5,000
rpm its retards show as here. What the bus has that 020 has not: a retard
that came and went between two samples of a three-group log (0.9 s
apart).

What it cannot say: which cylinder (no byte names one, and at these
speeds the camshaft's mark does not reach); degrees, other than by the
rule of thumb above; anything outside a pull.

**A spark of a cylinder's own** (release 16 on, `ecu/README.md`, *A spark
of each cylinder's own*; `own_steps()`): b1 carries the computed cylinder's
own step as it carries its retard, b4 does not. With a cylinder stepped
earlier its frames stand *under* the others', and a frame of another
cylinder between two of them reads as a spike; with one stepped later its
own frames do. **Where the tuning's record has such a cell off nought the
report says so first, and the spikes and knocks at full load from 3,000 rpm
are then no measure of the knock control**: `ecuframe.py --knocks`, the
frame's four retards, is the reading there. With the four at nought -- the
image as written -- nothing of this rule changes.

**The converter keeps this rule from its firmware 3.0** (18/12/2026;
canfuel's docs/firmware/frames.md, *The knock control's retard through a
pull*): the largest spike of the last pull and of the drive on 0x605
(`PullRetard`, `DrvRetard`, in bits, 14 at most), the drive's knocks on
0x606 and the previous drive's on 0x607 (`DrvKnocks`, `PrvKnocks`) --
every event of `scan()`, the short pulls' included. canfuel's
`idledips.KnockTrack` is the oracle its C is held against;
test_knockbus.py holds that oracle against `scan()` on this corpus, so a
constant changed here is changed there, and in canfuel's src/config.h.

    python tools/knockbus.py FILE...                 every pull: the retard, the knocks
    python tools/knockbus.py FILE --vcds LOG...      the same beside 020, pull by pull
    python tools/knockbus.py FILE --vcds LOG --offset S
                                                     LOG's time + S is the capture's (the
                                                     fixtures' README gives it); else it
                                                     is fitted on engine speed
    python tools/knockbus.py FILE --frames T0 T1     the frames themselves, by half seconds
    python tools/knockbus.py FILE... --gears         every knock with its gear and how long
                                                     the plate had been open, and the seconds
                                                     and knocks by the spark map's row and gear

**By gear** (`--gears`, 19/12/2026, the owner's question: the retard comes
in 4th and 5th, where the engine stays longer, seldom in 3rd, never in
2nd -- at which engine speed?). The gear is road speed over engine speed
(`tipinscan.GEAR_EDGES`); the seconds are the frames `scan()` reads -- full
throttle from `HOLD_FRAMES` on -- by the stretch each row of the spark map
is judged on (`GEAR_BANDS`: the rows at 4,600, 5,000 and 5,600 rpm on
4,300-4,800, 4,800-5,300 and 5,300-5,900 rpm; refuted.md D21). A long hold in
5th gives a row tens of seconds at one engine speed, a pull in 3rd two.
`ecuframe.py --knocks` reads the same from the ECU's own frame, by
cylinder, on a capture that has it.
"""
from __future__ import annotations

import argparse
import bisect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canlog  # noqa: E402
import tipinscan  # noqa: E402

#: The pedal on the floor: 0x280's throttle byte (217-218 there), as
#: `drivescan.PULL_THROTTLE`.
PULL_THROTTLE = 205
#: Frames of full throttle before a pull is read, about a second: the
#: tip-in's own retard (ecu/README.md, *Knock control*, the fast part) and
#: the torque's build-up are over.
HOLD_FRAMES = 100
#: b4 - b1 outside these is not the knock control: the rev limiter reads
#: 41-46, a gear change and the traction control 40 to 110.
D_MIN = -8
D_MAX = 30
#: A spike: this many bits over both neighbours. The bytes' own rounding
#: is two bits at full throttle, and comes in runs.
SPIKE = 2
#: The leaky count: up at a spike, one down a frame, its ceiling, and the
#: level a retard is present from (three spikes close together).
GAIN = 8
CEIL = 64
PRESENT = 24
#: A spike this much larger than the retard now held is another knock.
STEP = 2
#: A pull is reported with this many frames read.
PULL_MIN_FRAMES = 100

#: `--vcds`: 020's samples this long before a pull's first read frame and
#: after its last are the pull's (a sample every 0.9 s on three groups).
BEFORE_S = 0.5
AFTER_S = 1.0
#: `--vcds`: what counts as a retard on 020 (two 0.75 degCA steps).
SHOWN_DEG = 1.4

#: `--gears`: the stretches of engine speed the spark map's rows are read
#: on at full throttle (refuted.md D21: the row at 4,600 rpm on 4,300-4,800,
#: at 5,000 on 4,800-5,300, at 5,600 on 5,300-5,900), and the gears shown.
GEAR_BANDS = (3000, 4300, 4800, 5300, 5900)
GEARS = (2, 3, 4, 5)


def read(path, frames=None):
    """[(t, rpm, throttle byte, b1, b4)] for every 0x280 frame of a `_z1`
    capture, t in seconds from its first frame (`cylscan.read()`'s clock)."""
    if frames is None:
        frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs "
                         "can be read for this")
    t0 = frames[0].ts_ms
    return [((f.ts_ms - t0) / 1000.0, (f.data[2] | f.data[3] << 8) / 4.0,
             f.data[5], f.data[1], f.data[4])
            for f in frames if f.can_id == 0x280 and len(f.data) >= 8]


class Pull:
    """One stretch of full throttle, from its first read frame."""

    def __init__(self, t0, rpm):
        self.t0 = self.t1 = t0
        self.rpm0 = self.top = rpm
        self.frames = self.spikes = 0
        self.retard = self.knocks = 0

    def as_tuple(self):
        return (round(self.t0, 2), round(self.t1, 2), self.frames,
                self.spikes, self.retard, self.knocks)


def scan(rows, shortest=PULL_MIN_FRAMES):
    """(pulls, events) over `read()`'s rows, one pass, as the converter
    runs it: events = [(t, rpm, 'onset' or 'step', bits)]. A pull with
    fewer than `shortest` frames read is left out of the pulls; its knocks
    stay among the events, as they do in the converter's count."""
    pulls, events = [], []
    held = count = held_bits = n_hist = 0
    d1 = d2 = 0
    pull = None
    for t, rpm, throttle, b1, b4 in rows:
        if throttle < PULL_THROTTLE:
            held = count = held_bits = n_hist = 0
            pull = None
            continue
        if held < HOLD_FRAMES:
            held += 1
            continue
        if pull is None:
            pull = Pull(t, rpm)
            pulls.append(pull)
        pull.t1 = t
        pull.top = max(pull.top, rpm)
        d = b4 - b1
        if not D_MIN <= d <= D_MAX:
            n_hist = 0
            continue
        pull.frames += 1
        if n_hist == 2:
            s = d1 - max(d2, d)
            if s >= SPIKE:
                pull.spikes += 1
                count = min(count + GAIN, CEIL)
                if count >= PRESENT:
                    kind = None
                    if held_bits == 0:
                        kind = "onset"
                    elif s >= held_bits + STEP:
                        kind = "step"
                    if kind:
                        held_bits = s
                        pull.knocks += 1
                        events.append((t, rpm, kind, s))
                    pull.retard = max(pull.retard, s)
        d2, d1 = d1, d
        n_hist = min(n_hist + 1, 2)
        if count:
            count -= 1
            if not count:
                held_bits = 0
    return [p for p in pulls if p.frames >= shortest], events


# --- against 020 --------------------------------------------------------------

def offset_of(samples, rows):
    """Seconds to add to a 020 log's time to get the capture's, by engine
    speed: `cutscan.align()`'s half seconds, then to 0.05 s about it."""
    import cutscan
    cap = [(r[0], r[1]) for r in rows[::5]]
    vr = [(s[0], s[1]) for s in samples]
    coarse = cutscan.align(vr, cap)
    ts = [t for t, _ in cap]
    rs = [r for _, r in cap]

    def err(off):
        e = n = 0
        for t, r in vr:
            i = bisect.bisect_right(ts, t + off) - 1
            if 0 <= i < len(rs):
                e += abs(rs[i] - r)
                n += 1
        return e / n if n else float("inf")

    return min((coarse + k * 0.05 for k in range(-20, 21)), key=err)


def read_020(log, rows, offset=None):
    """(samples on the capture's clock, rises, offset): `knockscan.read()`'s
    samples moved, and its rises of `SHOWN_DEG` or more outside a lift as
    (t, rpm, field, rise)."""
    import knockscan
    samples, _, interval = knockscan.read(log)
    if offset is None:
        offset = offset_of(samples, rows)
    moved = [(s[0] + offset,) + tuple(s[1:]) for s in samples]
    _, ev = knockscan.scan(moved, interval)
    rises = [(e[0], e[1], e[2], e[3]) for e in ev
             if e[6] != "lift" and e[3] >= SHOWN_DEG]
    return moved, rises, offset


def against(pulls, samples, rises):
    """[(pull, 020's largest retard in it or None with under two samples,
    its rises)] -- every pull with what 020 showed about then."""
    ts = [s[0] for s in samples]
    out = []
    for p in pulls:
        a = bisect.bisect_left(ts, p.t0 - BEFORE_S)
        b = bisect.bisect_right(ts, p.t1 + AFTER_S)
        if b - a < 2:
            out.append((p, None, 0))
            continue
        largest = max(max(s[5]) for s in samples[a:b])
        n = sum(1 for r in rises if p.t0 - BEFORE_S <= r[0] <= p.t1 + AFTER_S)
        out.append((p, largest, n))
    return out


def tally(rows):
    """(pulls 020 shows a retard in, of them with a knock here, pulls 020
    reads zero throughout, of them with a knock here) over `against()`'s."""
    shown = [p for p, largest, _ in rows
             if largest is not None and largest >= SHOWN_DEG]
    clean = [p for p, largest, _ in rows if largest == 0]
    return (len(shown), sum(1 for p in shown if p.knocks),
            len(clean), sum(1 for p in clean if p.knocks))


# --- by gear ------------------------------------------------------------------

def gear_of(rpm, kmh):
    """The gear, by road speed over engine speed (`tipinscan.GEAR_EDGES`);
    0 at a standstill or with the engine stopped."""
    if rpm < 500.0 or kmh < 3.0:
        return 0
    return 1 + bisect.bisect_right(tipinscan.GEAR_EDGES, kmh / rpm * 1000.0)


class Drive:
    """`tipinscan.read()`'s rows -- (t, rpm, throttle, b1, b4, b7, traction,
    km/h), whose first five are `read()`'s -- with, for every frame, how
    long the plate has been open."""

    def __init__(self, rows):
        self.rows = rows
        self.t = [r[0] for r in rows]
        self.since = []
        start = None
        for r in rows:
            if r[2] < PULL_THROTTLE:
                start = None
            elif start is None:
                start = r[0]
            self.since.append(None if start is None else r[0] - start)

    def at(self, t):
        """(rpm, gear, seconds of full throttle up to then -- None off it)
        at the first frame from second `t`."""
        i = min(bisect.bisect_left(self.t, t), len(self.rows) - 1)
        r = self.rows[i]
        return r[1], gear_of(r[1], r[7]), self.since[i]

    def seconds(self, bands=GEAR_BANDS):
        """{(band's first rpm, gear): seconds of full throttle `scan()`
        reads there} -- from `HOLD_FRAMES` after the plate opened."""
        out = {}
        held = 0
        for a, r in zip(self.rows, self.rows[1:]):
            if r[2] < PULL_THROTTLE:
                held = 0
                continue
            held += 1
            if held <= HOLD_FRAMES or r[0] - a[0] > 0.1:
                continue
            b = bisect.bisect_right(bands, r[1]) - 1
            if b >= 0:
                key = (bands[b], gear_of(r[1], r[7]))
                out[key] = out.get(key, 0.0) + r[0] - a[0]
        return out


def by_gear(drive, times, bands=GEAR_BANDS):
    """(placed, counts) for knocks at `times`: placed = [(t, rpm, gear,
    seconds into the pull or None)], counts = {(band, gear): [index into
    `times` ...]} of those met at full throttle."""
    placed, counts = [], {}
    for k, t in enumerate(times):
        rpm, gear, since = drive.at(t)
        placed.append((t, rpm, gear, since))
        b = bisect.bisect_right(bands, rpm) - 1
        if since is not None and b >= 0:
            counts.setdefault((bands[b], gear), []).append(k)
    return placed, counts


def band_name(bands, b):
    i = bands.index(b)
    return (f"{b:,}-{bands[i + 1]:,} rpm" if i + 1 < len(bands)
            else f"{b:,} rpm and over")


def report_gears(name, drive, events, bands=GEAR_BANDS, out=sys.stdout):
    placed, counts = by_gear(drive, [e[0] for e in events], bands)
    print(f"{name}: {len(events)} knocks at least, by gear", file=out)
    for (t, rpm, gear, since), (_, _, kind, bits) in zip(placed, events):
        print(f"{t:9.1f} s {rpm:6.0f} rpm  gear {gear}  {kind:5s} {bits:2d} bits"
              f"  {since:5.1f} s into the pull", file=out)
    seconds = drive.seconds(bands)
    print("  full throttle read: seconds, knocks (a 10 s where 40 s or more)",
          file=out)
    for b in bands:
        cells = []
        for g in GEARS:
            s, n = seconds.get((b, g), 0.0), len(counts.get((b, g), ()))
            rate = f" ({n / s * 10:.2f})" if s >= 40.0 else ""
            cells.append(f"{g}: {s:5.1f} s {n}{rate}")
        print(f"  {band_name(bands, b):>20s}   " + "   ".join(cells), file=out)


# --- reports ------------------------------------------------------------------

def own_steps(path, frames=None):
    """{cylinder: its own spark's cell, the furthest from nought it stood}
    of a capture whose image has one (release 16 on); {} for any other, and
    with the four at nought throughout."""
    import busframes
    import ecuframe
    frames = canlog.parse_file(path) if frames is None else frames
    release = next((s["release"] for _, s in reversed(ecuframe.fuel_status(path, frames)) if s.get("whole")), None)
    if release is None or release < busframes.m59tune.CYL_FROM:
        return {}
    out = {}
    for _, r in busframes.tunings(ecuframe.read_both(path, frames)[2], release):
        if r["whole"]:
            for c in (1, 2, 3, 4):
                v = r["cells"][busframes.m59tune.cell_of("cyl", c)]
                if abs(v) > abs(out.get(c, 0)):
                    out[c] = v
    return out


def own_words(steps):
    """The line `report()` opens with where `own_steps()` found any."""
    return ("  A SPARK OF A CYLINDER'S OWN STOOD (" + ", ".join(f"cyl {c} {v:+d}" for c, v in sorted(steps.items()))
            + "): b1 carries it, so the spikes and knocks below are not the knock control's at full load from "
              "3,000 rpm -- read ecuframe.py --knocks")


def report(name, pulls, beside=None, out=sys.stdout):
    print(f"{name}: {len(pulls)} pulls read "
          f"({sum(p.knocks for p in pulls)} knocks at least, in "
          f"{sum(1 for p in pulls if p.knocks)} of them)", file=out)
    head = "   from     s    rpm from-top   spikes  retard  knocks"
    print(head + ("   | 020: largest  rises" if beside else ""), file=out)
    for k, p in enumerate(pulls):
        line = (f"{p.t0:8.1f} {p.t1 - p.t0:5.1f}  {p.rpm0:6.0f}-{p.top:<6.0f}"
                f" {p.spikes:6d}  {p.retard:5d}   {p.knocks:5d}")
        if beside:
            _, largest, n = beside[k]
            if largest is None:
                line += "   |      no 020 beside"
            else:
                mark = ""
                if largest >= SHOWN_DEG and not p.knocks:
                    mark = "  missed"
                elif largest == 0 and p.knocks:
                    mark = "  the bus only"
                line += f"   |      {largest:5.1f}  {n:5d}{mark}"
        print(line, file=out)
    if beside:
        shown, found, clean, flagged = tally(beside)
        print(f"  020 shows {SHOWN_DEG:.1f} degCA or more in {shown} pulls: a "
              f"knock here in {found}; 020 at zero throughout in {clean}: a "
              f"knock here in {flagged}", file=out)


def report_frames(rows, t0, t1, out=sys.stdout):
    print("      t    rpm    b4   b4 - b1: value x frames", file=out)
    t = t0
    while t < t1:
        a = bisect.bisect_left(rows, (t,))
        b = bisect.bisect_left(rows, (t + 0.5,))
        if b > a:
            counts = {}
            for r in rows[a:b]:
                counts[r[4] - r[3]] = counts.get(r[4] - r[3], 0) + 1
            cells = "  ".join(f"{d}x{n}" for d, n in sorted(counts.items()))
            print(f"{t:8.1f} {sum(r[1] for r in rows[a:b]) / (b - a):6.0f} "
                  f"{sum(r[4] for r in rows[a:b]) / (b - a):5.0f}   {cells}",
                  file=out)
        t += 0.5


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="The knock control's retard through the pulls, from "
                    "0x280's two inner torques (b4 - b1), frame by frame.")
    ap.add_argument("files", nargs="+", metavar="FILE",
                    help="_z1 captures")
    ap.add_argument("--vcds", nargs="+", metavar="LOG", default=[],
                    help="VCDS logs with group 020 beside the capture (one "
                         "capture then)")
    ap.add_argument("--offset", type=float, nargs="+", metavar="S",
                    help="seconds to add to each LOG's time to get the "
                         "capture's; fitted on engine speed without it")
    ap.add_argument("--frames", type=float, nargs=2, metavar=("T0", "T1"),
                    help="print b4 - b1 by half seconds from T0 to T1")
    ap.add_argument("--gears", action="store_true",
                    help="every knock with its gear and the seconds the "
                         "plate had been open; seconds and knocks by the "
                         "spark map's row and gear")
    args = ap.parse_args(argv)
    if args.vcds and len(args.files) != 1:
        ap.error("--vcds reads one capture")
    if args.offset and len(args.offset) != len(args.vcds):
        ap.error("--offset takes one figure for each LOG")
    for path in args.files:
        name = os.path.basename(path)
        frames = canlog.parse_file(path)
        steps = own_steps(path, frames)         # said first, whatever is asked (the audit's A027.6:
        if steps:                               # `--gears` went on before it)
            print(f"{name}:\n{own_words(steps)}")
        if args.gears:
            del frames
            drive = Drive(tipinscan.read(path))
            report_gears(name, drive, scan([r[:5] for r in drive.rows])[1])
            continue
        rows = read(path, frames)
        del frames
        if args.frames:
            report_frames(rows, *args.frames)
            continue
        pulls, _ = scan(rows)
        beside = None
        if args.vcds:
            samples, rises = [], []
            for k, log in enumerate(args.vcds):
                s, r, off = read_020(
                    log, rows, args.offset[k] if args.offset else None)
                print(f"{os.path.basename(log)}: capture = its time "
                      f"{off:+.2f} s")
                samples += s
                rises += r
            samples.sort()
            beside = against(pulls, samples, sorted(rises))
        report(name, pulls, beside)
    return 0


if __name__ == "__main__":
    sys.exit(main())
