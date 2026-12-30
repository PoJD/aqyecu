#!/usr/bin/env python3
"""The ECU at the desk driven by a recording: a stretch of a captured drive
put on the board every 10 ms, and the ECU's answer held to what the car's
ECU sent at that moment (`docs/proposals.md`'s F11, 28/12/2026; README, *The
ECU at the desk driven by a recording*).

    python3 ecu/m59replay.py IMAGE CAPTURE --from S --to S [--lead 3]
            [--phases N] [--slow N --jobs 4] [--each] [--csv OUT]

Read-only, the desk's alone. IMAGE is the owner's build (the image that
drove the capture, to see how true the desk is; another, to run a new image
through an old drive), the desk's side file beside it or where
`M59_DESK_EXTRAS` says, as for the gate. CAPTURE is a `_z1` capture of a
`...-tel9` image: its 0x6B4 carries the ECU's own air, plate, spark, front
probe and lambda controller every 10 ms.

**What is put on the board**, each 10 ms of the stretch, from the car's own
frames: the engine speed (0x280), the road speed (0x1A0), the throttle
plate and the two probes as the voltages at which this ECU reads the
cells the car's sent (`B9`, `C816`, `C817`; found on the desk before the stretch,
`calibrated()`), **the throttle body's idle switch** as the bus shows it
(0x280's throttle byte at its floor, `closedflag.py`: the released pedal is
the switch's to the ECU, not the plate's), the intake air (`9A`), and the
air mass meter's voltage, by
the meter's own curve, trimmed so that the ECU's own air (`CD6E`) reads the
recording's. **What the car had learnt** is held where the frames say it:
the altitude factor (`C00D`, and the cap's copy) and the two lambda
adaptations. `--lead` seconds of the recording before `--from` are run
first and not read; before them the ECU stands twelve seconds at the
stretch's first moment, the lambda controller held where the car's stood,
for its own times behind a start to run out. The coolant is warm; the desk
hears no knock. **The desk's plate stops at 202** for the car's 207 wide
open: further the desk's sensor is out of the range its own stop allows.

**What is read**: the desk's own frames, decoded as the car's are
(`busframes.py`), each set beside the car's nearest in time -- **the
inputs** (air, plate, front probe: how well the recording stands on the
board) and **the answers**: the load the maps read and the cap on it
(0x6B6's page 0), the spark of 0x6B4 and the lambda controller. By cell:
the pairs, the mean difference, the mean of its size and the largest with
its second. And whether the throttle model's load stood in the meter's
place (`D0CC` bit 1; README, *An upshift at every moment*).

`--phases N`: the stretch run N times, each begun a different part of the
air mass meter's diagnosis's 115 ms later, so that the car's own lift falls
everywhere in the ECU's passes; at how many the model's load was taken.

Between two frames the crank's speed, the plate and the air go on a line:
in steps the speed is a misfire to the ECU and the plate ahead of the air
its meter's diagnosis. A fault the desk files in the stretch is named, and
the answers behind it are a faulted ECU's.

**What it does not say**: what the engine would have done with another
image's answer -- the recording's air and speed are the old image's. The
car's knock control is not the desk's: the spark is the desk's without a
retard, the car's with its own (said beside it).

`--slow N`: **a lift in the stretch at N moments of the ECU's slow loop**
(`docs/proposals.md`'s F27, 28/12/2026). Whether the front lambda loop is
closed is the slow loop's verdict, and a turn of it is 0.7 to 1.2 s at
full throttle from 4,500 rpm: a loop closed in a lift stays so a whole
turn, and the controller runs lean on a probe still rich from the
enrichment (S32; README, *The lambda controller*, *Who closes the loop*).
So one replay says one moment's answer. The stretch is run N times, each
begun another part of `SLOW_S` later, and for each: how long behind the
idle switch the loop closed, the controller as the plate opens wide again,
how long behind the plate the loop opened and the controller's lowest
value in between -- the car's own first, then the desk's range and at how
many moments the carry reached the pull: **the controller at -10 % and
under for 0.3 s and more behind the plate, its own seconds**
(`tipinscan.py`'s LEAN; to 28/12/2026 evening the loop called closed that
long with the controller that low at any moment of it, which on an image
that holds the controller at nought from the full-load flag on counts a
loop left closed over nothing -- said beside it still). The loop is read
from the cells, so the original image answers too. `--jobs` runs at once.

**The desk's seconds are laid on the recording's clock by the stretch's
own start** (the audit's A027.5; `replay()`).

How true it is on `146`, at part load and through an upshift: README."""
from __future__ import annotations

import argparse
import bisect
import multiprocessing
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "tools"))
import m59ecu  # noqa: E402
import preflash as p  # noqa: E402
import busframes  # noqa: E402
import canlog  # noqa: E402
import closedflag  # noqa: E402
import ecuframe  # noqa: E402

STEP_S = 0.01
PLATE_CELL, FRONT_CELL, REAR_CELL, AIR_CELL = 0xB9, 0xC816, 0xC817, 0xCD6E
REAR = (0, 5)                           # the rear probe's channel
FACTOR, CAP_FACTOR = 0xC00D, 0xC00F
#: The tenths of a second since the start: from a hundred seconds on the ECU takes full load at once at any
#: engine speed (README, *Who closes the loop, and when*), and a warm recording is always that far.
RUN_FOR, OLD_ENOUGH = 0xCD56, 1000
ADAPT = {"adapt_add": 0xC829, "adapt_mul": 0xC825}
GUARD, METER = 0xD0CC, 0xC524
FAST_CELLS = ("maf", "plate", "front", "spark", "lambda")   # 0x6B4's, every 10 ms; the others are 0x6B6's pages
SWITCH, SWITCH_AT = 0xE028, {True: 0x00, False: 0x80}    # the throttle body's idle switch: bit 7, 0 closed
CRANK_S = 0.002                         # the crank's speed, the plate and the air are set anew this often
SETTLE_S = 12.0                         # behind the desk's start, before the recording's first moment
PLATE_LEAST = 38                        # the plate's reading: under some 35 the desk's sensor is out of its range
FAULTS = (0xC0F4, 0x48)                 # the bare board's two (P1579, P1565), held off
LOOP = 0xC804                           # the front loop's states: bit 2 closed
WIDE = 150                              # the plate's count from which a pull is said to have begun again
SLOW_S = 1.25                           # the slow loop's longest turn at the desk (README, *The car's pace*), s
DIAGNOSIS_S = 0.115                     # the air mass meter's diagnosis, a pass
#: The cells set beside each other: (name, the car's field, the unit a count, what it is, an answer or an input).
CELLS = (("air", "maf", 1.0, "the meter's air, CD6E", False),
         ("plate", "plate", 1.0, "the throttle plate, B9", False),
         ("front probe", "front", 1.0, "the front probe, C816", False),
         ("rear probe", "rear", 1.0, "the rear probe, C817", False),
         ("intake air", "intake", 1.0, "the intake air, 9A", False),
         ("load", "load_word", 0.01, "the load the maps read", True),
         ("cap", "cap", 0.01, "the cap on the load", True),
         ("spark", "spark", -0.75, "the spark of 0x6B4, deg earlier", True),   # the byte counts down from 96
         ("lambda", "lambda", 100 / 32768, "the lambda controller, %", True))


def recording(path, t0, t1):
    """The stretch as the board wants it: ([{t, rpm, kmh, maf, plate, front}]
    every 0x6B4 from `t0` to `t1`, the car's rows by kind {name: [(t,
    value)]}, what it had learnt {altitude, adapt_add, adapt_mul, intake})."""
    frames = canlog.parse_file(path)
    rows, bursts, second = ecuframe.read_both(path, frames)
    start = frames[0].ts_ms
    speed = [((f.ts_ms - start) / 1000.0, (f.data[2] | f.data[3] << 8) * 0.005)
             for f in frames if f.can_id == 0x1A0 and len(f.data) >= 4]
    bt, st = [t for t, _ in bursts], [t for t, _ in speed]

    def at(ts, series, t):
        i = min(max(bisect.bisect(ts, t) - 1, 0), len(series) - 1)
        return series[i][1]

    def between(ts, series, t):
        """The series at `t`, on the line between its two neighbours."""
        i = min(max(bisect.bisect(ts, t) - 1, 0), len(series) - 2)
        (t0_, v0), (t1_, v1) = series[i], series[i + 1]
        return v0 + (v1 - v0) * min(max((t - t0_) / max(t1_ - t0_, 1e-6), 0), 1)
    fast, car, learnt, intake, rear = {}, {}, {}, [], []
    for r in rows + second:
        if r.page == busframes.FAST and t0 <= r.t <= t1:
            fast.setdefault(r.t, {}).update(r.fields)
        for k, v in r.fields.items():
            if k in ("altitude", "adapt_add", "adapt_mul", "intake") and r.t <= t0:
                learnt[k] = v                        # as the stretch began
            if k == "intake":
                intake.append((r.t, v))
            if k == "rear":
                rear.append((r.t, v))
            if t0 <= r.t <= t1 and isinstance(v, (int, float)) and not isinstance(v, bool):
                car.setdefault(k, []).append((r.t, v))
    it, rt = [t for t, _ in intake], [t for t, _ in rear]
    flagged, floor = closedflag.flag_rows(path, frames)
    switch = [(r[0], r[2] <= floor + closedflag.FLOOR_OVER) for r in flagged]
    wt = [t for t, _ in switch]
    board = [dict(t=t, rpm=between(bt, bursts, t), kmh=at(st, speed, t) if speed else 0.0,
                  maf=f["maf"], plate=f["plate"], front=f["front"], ctl=f.get("lambda", 32768),
                  intake=at(it, intake, t) if intake else None, closed=at(wt, switch, t) if switch else False,
                  rear=at(rt, rear, t) if rear else None)
             for t, f in sorted(fast.items()) if all(k in f for k in ("maf", "plate", "front"))]
    return board, car, learnt


def calibrated(e, channel, cell, points=24, least=0):
    """The reading at which the ECU's `cell` stands at a value: the channel
    stepped over its ten bits from `least`, the cell read behind each;
    returns a function of the cell's value."""
    was, table = e.analog.get(channel), []
    for k in range(points + 1):
        a = round(least + (1023 - least) * k / points)
        e.analog[channel] = a
        e.run(0.12)
        table.append((e.m[cell], a))
    e.analog[channel] = was
    table.sort()
    cells = [c for c, _ in table]

    def reading(value):
        i = min(max(bisect.bisect_right(cells, value) - 1, 0), len(table) - 2)
        (c0, a0), (c1, a1) = table[i], table[i + 1]
        if c1 == c0:
            return a0
        return min(max(round(a0 + (a1 - a0) * min(max((value - c0) / (c1 - c0), 0), 1)), 0), 1023)
    return reading


def meter_of(img):
    """The air mass meter's reading at an air in `CD6E`'s units, by the
    meter's own curve (`preflash.meter`: the curve's units are twice it)."""
    reads = p.meter(img)
    return lambda maf: reads(2 * maf / p.AIR_OF_LOAD / 1000.0, 1000.0)


def desk(img, board, learnt, settle_s=SETTLE_S):
    """The ECU warm at the stretch's first moment and `settle_s` behind its
    start, what the car had learnt held, its two channels calibrated: (the
    Ecu, {name: reading of a cell's value})."""
    first = board[0]
    e = p.engine(img, max(first["rpm"], 900))
    e.hold(FAULTS[0], low=FAULTS[1])
    if "altitude" in learnt:
        e.hold(FACTOR, learnt["altitude"])
        e.hold(CAP_FACTOR, min(max(learnt["altitude"], 64), 154))
    for name, cell in ADAPT.items():
        if name in learnt:
            e.hold(cell, int(learnt[name]) & 0xFF)       # the additive one is a signed byte
    e.run(1.0)
    e.m[RUN_FOR], e.m[RUN_FOR + 1] = OLD_ENOUGH & 0xFF, OLD_ENOUGH >> 8
    was = e.save()                                   # the sweeps file faults of their own: taken back
    reads = {"plate": calibrated(e, p.PLATE, PLATE_CELL, least=PLATE_LEAST),
             "front": calibrated(e, p.FRONT, FRONT_CELL), "rear": calibrated(e, REAR, REAR_CELL)}
    e.back(was)
    if first["intake"] is not None:
        e.analog[p.INTAKE] = intake_reading(first["intake"])
    # the ECU's own times behind a start (the lambda loop's some ten seconds) run out at the first moment's
    # inputs, the controller held where the car's stood: a probe that stands still would run it to its end
    meter = meter_of(img)
    e.rpm = max(first["rpm"], 1)
    e.drive(first["kmh"])
    e.analog[p.PLATE], e.analog[p.FRONT] = reads["plate"](first["plate"]), reads["front"](first["front"])
    e.analog[p.AIR] = meter(first["maf"])
    e.pins[SWITCH] = SWITCH_AT[first["closed"]]
    if first["rear"] is not None:
        e.analog[REAR] = reads["rear"](first["rear"])
    e.hold(p.LAMBDA, first["ctl"] & 0xFF)
    e.hold(p.LAMBDA + 1, first["ctl"] >> 8)
    e.run(settle_s)
    e.held.pop(p.LAMBDA), e.held.pop(p.LAMBDA + 1)
    return e, reads


def intake_reading(cell):
    """The intake air's reading for the cell the car sent (`9A`, 0.75 degC a
    count from -48), between the points of `preflash.INTAKE_AT`: the ECU
    filters the sensor too slowly for a sweep."""
    deg = cell * 0.75 - 48
    at = sorted(p.INTAKE_AT)
    i = min(max(bisect.bisect_right(at, deg) - 1, 0), len(at) - 2)
    a, b = at[i], at[i + 1]
    return round(p.INTAKE_AT[a] + (p.INTAKE_AT[b] - p.INTAKE_AT[a]) * min(max((deg - a) / (b - a), 0), 1))


def replay(e, reads, meter, board, lead_s, wait=0.0, start=None):
    """The board driven through `board`; returns (the desk's time at the
    stretch's start, the seconds the model's load stood in the meter's
    place behind it, what the meter's diagnosis had found then). `start`:
    the stretch's start on the recording's clock; without it the first
    moment of the board and `lead_s` behind it. **The two are not the
    same**: the board begins at the first 0x6B4 caught at or behind the
    lead's start, up to a frame or two late (the audit's A027.5: on `146`
    at 2,755.020 s for 2,755.000, and everything the desk did was laid 20
    ms early on the recording's clock)."""
    gain, air = 1.0, {"v": meter(board[0]["maf"])}
    e.analog[p.AIR] = lambda _e: air["v"]

    def put(s):
        e.rpm = max(s["rpm"], 1)
        e.drive(s["kmh"])
        e.analog[p.PLATE] = reads["plate"](s["plate"])
        e.analog[p.FRONT] = reads["front"](s["front"])
        e.pins[SWITCH] = SWITCH_AT[s["closed"]]
        if s["rear"] is not None:
            e.analog[REAR] = reads["rear"](s["rear"])
        if s["intake"] is not None:
            e.analog[p.INTAKE] = intake_reading(s["intake"])
        air["v"] = meter(s["maf"] * gain)
    put(board[0])
    e.run(0.5 + wait)
    zero = e.time - board[0]["t"]                    # the desk's time less the recording's, kept to the end
    since, took, why = zero + (board[0]["t"] + lead_s if start is None else start), 0.0, ""
    for s, nxt in zip(board, board[1:] + [None]):
        put(s)
        was = e.time
        end = zero + (nxt["t"] if nxt else s["t"] + STEP_S)
        while e.time < end - 1e-5:                   # the crank, the plate and the air on the line to the next
            e.run(min(CRANK_S, end - e.time))        # moment's: a step of the speed between two frames is a
            if nxt:                                  # misfire to the ECU (P1300), a step of the plate ahead of
                part = min((e.time - was) / max(end - was, 1e-6), 1)     # the air its meter's diagnosis
                e.rpm = max(s["rpm"] + (nxt["rpm"] - s["rpm"]) * part, 1)
                e.analog[p.PLATE] = reads["plate"](s["plate"] + (nxt["plate"] - s["plate"]) * part)
                air["v"] = meter((s["maf"] + (nxt["maf"] - s["maf"]) * part) * gain)
        got = e.m[AIR_CELL] | e.m[AIR_CELL + 1] << 8
        if got > 50 and s["maf"] > 50 and abs(got - s["maf"]) < 0.2 * s["maf"]:
            gain = min(max(gain * (s["maf"] / got) ** 0.1, 0.8), 1.25)   # the ECU's own term on the reading, trimmed out
        if e.time >= since and e.m[GUARD] & 2:
            took += e.time - was
            why = why or {2: "low", 4: "high"}.get(e.m[METER] & 6, "?")
    return since, took, why


def loop_of(e, every=0.005):
    """The front lambda loop from now on, polled from the cells (an image
    without our frames has it as well): a list that fills with (the desk's
    time, closed, the controller in per cent)."""
    out = []

    def look():
        ctl = e.m[p.LAMBDA] | e.m[p.LAMBDA + 1] << 8
        out.append((e.time, bool(e.m[LOOP] & 4), ctl * 100 / 32768 - 100))
        e.later(int(every * 1e6), look)
    look()
    return out


def lift_of(board, t0=float("-inf")):
    """(the second the idle switch closes, the second the plate is wide open
    again) of the first lift behind `t0`, None where the stretch has none."""
    shut = next((b["t"] for a, b in zip(board, board[1:]) if b["t"] >= t0 and b["closed"] and not a["closed"]), None)
    if shut is None:
        return None
    wide = next((s["t"] for s in board if s["t"] > shut and s["plate"] >= WIDE), None)
    return None if wide is None else (shut, wide)


def carry(seen, shut, wide):
    """What the lift did to the loop, of `seen` [(t, closed, the controller
    %)] on the recording's clock: (seconds from the switch to the loop's
    closing, seconds from the plate to its opening, the controller at the
    plate, its lowest behind it), None for what did not come."""
    closes = next((t for t, c, _ in seen if t >= shut and c), None)
    if closes is None:
        return None, None, 0.0, 0.0
    end = next((t for t, c, _ in seen if t >= max(wide, closes) and not c), None)
    at = [v for t, _, v in seen if closes <= t <= wide]
    behind = [v for t, c, v in seen if t >= wide and c and (end is None or t < end)]
    return (closes - shut, None if end is None else end - wide, at[-1] if at else 0.0, min(behind, default=0.0))


#: carried into the pull: the controller this low for this long behind the plate -- **its own
#: seconds, not the loop's** (`tipinscan.LEAN_S`, `LEAN_PCT`; 28/12/2026 evening: an image that
#: holds the controller at nought from the full-load flag on leaves the loop called closed for
#: tenths of a second with nothing carried)
CARRY_S, CARRY_PCT = 0.3, -10.0


def lean_for(seen, wide, under=-5.0):
    """The seconds behind the plate's opening in which the controller of
    `seen` stands at `under` per cent or lower, the loop closed or not:
    what the pull's fuel is short by, however the loop is called."""
    behind = [(t, v) for t, _, v in seen if t >= wide]
    return sum(b[0] - a[0] for a, b in zip(behind, behind[1:]) if a[1] <= under)


def said(got):
    closes, opens, plate, low = got
    if closes is None:
        return "the loop not closed in the lift"
    return (f"the loop closed {closes:.2f} s behind the switch, the controller {plate:+.1f} % as the plate opens, open again "
            + ("not within the stretch" if opens is None else f"{opens:.2f} s behind it" if opens > 0 else "before it")
            + f", the lowest in the pull {low:+.1f} %")


_RUN = {}


def _slow_run(wait):
    """One run of the stretch, `wait` seconds of the slow loop later."""
    r = _RUN
    e = r["e"]
    e.back(r["was"])
    seen = loop_of(e)
    since, _, _ = replay(e, r["reads"], r["meter"], r["board"], r["lead"], wait, r["t0"])
    return wait, [(t - since + r["t0"], c, v) for t, c, v in seen]


def slow_phases(e, reads, meter, was, board, lead, t0, moments, jobs=4):
    """The stretch at `moments` moments of the slow loop's longest turn:
    [(the wait, `loop_of()` on the recording's clock)]."""
    _RUN.update(e=e, reads=reads, meter=meter, was=was, board=board, lead=lead, t0=t0)
    waits = [SLOW_S * k / moments for k in range(moments)]
    if jobs <= 1:
        return [_slow_run(w) for w in waits]
    with multiprocessing.get_context("fork").Pool(jobs) as pool:
        return pool.map(_slow_run, waits, chunksize=1)


def memory(e):
    """{the test's number: its record's place} of everything in the desk's
    fault memory, the bare board's own too."""
    end = min(p.word(e, p.t.FAULTS_END), p.t.FAULTS_END)
    return {e.m[a]: a for a in range(p.t.FAULTS, end, 16)}


def answers(e, since):
    """The desk's own frames from `since`, as the car's are read: {a cell's
    field: [(the desk's seconds from `since`, value)]}."""
    out, rpm = {}, None
    for t, ident, data in e.sent:
        if ident == 0x280 and len(data) >= 4:
            rpm = (data[2] | data[3] << 8) / 4.0
        if t < since or ident not in busframes.IDS:
            continue
        got = busframes.fields_of(ident, data, rpm)
        if got is None:
            continue
        for fields in got[2:]:
            for k, v in fields.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    out.setdefault(k, []).append((t - since, v))
    return out


def beside(car, mine, t0, near=0.03):
    """[(name, what, an answer, pairs, the mean difference, the mean of its
    size, the largest and its second)] of `CELLS`, the desk's less the
    car's, each of the car's values with the desk's nearest in time."""
    out = []
    for name, field, unit, what, answer in CELLS:
        theirs, ours = car.get(field, []), mine.get(field, [])
        ts = [t for t, _ in ours]
        diff = []
        for t, v in theirs:
            i = bisect.bisect(ts, t - t0)
            best = min((j for j in (i - 1, i) if 0 <= j < len(ours)), key=lambda j: abs(ts[j] - (t - t0)), default=None)
            if best is not None and abs(ts[best] - (t - t0)) <= (near if field in FAST_CELLS else 20 * near):
                diff.append(((ours[best][1] - v) * unit, t))
        if diff:
            worst = max(diff, key=lambda d: abs(d[0]))
            out.append((name, what, answer, len(diff), statistics.fmean(d for d, _ in diff),
                        statistics.fmean(abs(d) for d, _ in diff), worst[0], worst[1]))
        else:
            out.append((name, what, answer, 0, None, None, None, None))
    return out


def report(rows, out=sys.stdout):
    for answer, head in ((False, "the inputs, the desk's cell less the car's:"), (True, "the answers, the desk's less the car's:")):
        print(head, file=out)
        for name, what, ans, n, mean, size, worst, at in rows:
            if ans != answer:
                continue
            if not n:
                print(f"  {name:12s} {what}: no pairs", file=out)
                continue
            print(f"  {name:12s} {what}: {n} pairs, the mean {mean:+.2f}, its size {size:.2f}, the largest "
                  f"{worst:+.2f} at {at:.2f} s", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("image", help="the owner's build, the desk's side file beside it")
    ap.add_argument("capture", help="a _z1 capture of a ...-tel9 image")
    ap.add_argument("--from", dest="t0", type=float, required=True, metavar="S")
    ap.add_argument("--to", dest="t1", type=float, required=True, metavar="S")
    ap.add_argument("--lead", type=float, default=3.0, metavar="S",
                    help="seconds of the recording run before --from and not read (default %(default)s)")
    ap.add_argument("--settle", type=float, default=SETTLE_S, metavar="S",
                    help="the desk's seconds at the first moment before the recording (default %(default)s)")
    ap.add_argument("--phases", type=int, default=1, metavar="N",
                    help="the stretch N times, each begun a different part of 115 ms later")
    ap.add_argument("--each", action="store_true", help="with --phases: every run in a line")
    ap.add_argument("--slow", type=int, default=0, metavar="N",
                    help="a stretch with a lift in it at N moments of the slow loop's longest turn: when the lambda loop "
                         "closes and opens, and where the controller goes")
    ap.add_argument("--jobs", type=int, default=4, metavar="N", help="with --slow: runs at once (default %(default)s)")
    ap.add_argument("--csv", metavar="OUT", help="the load, the spark and the controller of both, by time")
    a = ap.parse_args(argv)
    if not m59ecu.extras(beside=a.image):
        raise SystemExit(f"no {m59ecu.EXTRAS} beside the image, nor where {m59ecu.WHERE} says: the desk's side file "
                         "is the owner's, as the images are (README, *The gate before a write*)")
    with open(a.image, "rb") as f:
        img = f.read()
    board, car, learnt = recording(a.capture, a.t0 - a.lead, a.t1)
    if len(board) < 50:
        raise SystemExit(f"{a.capture}: no 0x6B4 every 10 ms between {a.t0 - a.lead:.1f} and {a.t1:.1f} s "
                         "(a capture of a ...-tel9 image is wanted)")
    car = {k: [(t, v) for t, v in vs if t >= a.t0] for k, vs in car.items()}
    e, reads = desk(img, board, learnt, a.settle)
    meter, was = meter_of(img), e.save()
    print(f"{os.path.basename(a.capture)}, {a.t0:.1f} to {a.t1:.1f} s on {os.path.basename(a.image)}: "
          f"{len(board)} moments of the board, {board[0]['rpm']:.0f} to {max(s['rpm'] for s in board):.0f} rpm, "
          f"the altitude factor {learnt.get('altitude', '?')}")
    if a.slow:
        lift = lift_of(board, a.t0)
        if lift is None:
            raise SystemExit("no lift in the stretch: the idle switch closing and the plate wide open again behind it")
        theirs = [(t, bool(v)) for t, v in car.get("loop", [])]
        lam = dict(car.get("lambda", []))
        got = carry([(t, c, lam.get(t, 32768) * 100 / 32768 - 100) for t, c in theirs], *lift)
        print(f"the lift: the switch closed at {lift[0]:.2f} s, the plate wide open at {lift[1]:.2f}")
        print(f"  the car: {said(got)}")
        runs = slow_phases(e, reads, meter, was, board, a.lead, a.t0, a.slow, a.jobs)
        mine = [carry(seen, *lift) for _, seen in runs]
        short = sorted(lean_for(seen, lift[1]) for _, seen in runs)
        for k, g in enumerate(mine):
            if a.each:
                print(f"  begun {SLOW_S * k / a.slow:.2f} s later: {said(g)}")
        for name, i, unit in (("the loop's closing behind the switch", 0, "s"), ("its opening behind the plate", 1, "s"),
                              ("the controller as the plate opens", 2, "%"), ("its lowest in the pull", 3, "%")):
            v = sorted(g[i] for g in mine if g[i] is not None)
            print(f"  the desk, {name}: " + (f"{v[0]:+.2f} to {v[-1]:+.2f} {unit}, the middle {statistics.median(v):+.2f}"
                                             if v else "never"))
        print(f"  the desk, the controller at -5 % and under behind the plate, the loop closed or not: "
              f"{short[0]:.2f} to {short[-1]:.2f} s, at {sum(s > 0 for s in short)} of {len(short)} moments")
        deep = [lean_for(seen, lift[1], CARRY_PCT) for _, seen in runs]
        called = sum(1 for g in mine if g[1] is not None and g[1] >= CARRY_S and g[3] <= CARRY_PCT)
        print(f"  carried into the pull (the controller at {CARRY_PCT:.0f} % and under for {CARRY_S} s and more behind "
              f"the plate): {sum(d >= CARRY_S for d in deep)} of {len(mine)} moments, {max(deep):.2f} s at the most; "
              f"the loop called closed {CARRY_S} s and more with the controller that low at its start: {called}; "
              f"the loop not closed in the lift: {sum(g[0] is None for g in mine)}")
        return 0
    taken, known = [], set(memory(e))
    for k in range(a.phases):
        e.back(was)
        wait = DIAGNOSIS_S * k / a.phases
        since, took, why = replay(e, reads, meter, board, a.lead, wait, a.t0)
        taken.append((wait, took, why))
        if k == 0:
            mine = answers(e, since)
            report(beside(car, mine, a.t0))
            retard = [v * 0.75 for k2, vs in car.items() if k2.startswith("retard") for _, v in vs]
            if retard:
                print(f"  (the car's knock control stood {statistics.fmean(retard):.1f} deg back on the average in "
                      "the stretch; the desk hears no knock)")
            new = {n: at for n, at in memory(e).items() if n not in known}
            print("  the desk filed no fault of its own in the stretch" if not new else
                  "  FILED BY THE DESK in the stretch, and the answers behind it are a faulted ECU's: "
                  + "; ".join(p.in_words(e, at) for at in new.values()))
            if a.csv:
                with open(a.csv, "w", encoding="utf-8") as f:
                    f.write("who,cell,t,value\n")
                    for who, got, off in (("car", car, 0.0), ("desk", mine, a.t0)):
                        for name, field, unit, *_ in CELLS:
                            f.writelines(f"{who},{name},{t + off:.3f},{v * unit:.3f}\n" for t, v in got.get(field, []))
        if a.each or a.phases == 1:
            print(f"  begun {1000 * wait:3.0f} ms later: the model's load in the meter's place for {took:.2f} s"
                  + (f" (the meter's diagnosis: {why})" if took else ""))
    if a.phases > 1:
        got = [t for t in taken if t[1] > 0]
        print(f"the stretch begun at {a.phases} moments of the diagnosis's {1000 * DIAGNOSIS_S:.0f} ms: the model's load "
              f"in the meter's place at {len(got)} of them"
              + (f", for {max(t[1] for t in got):.2f} s at the most" if got else ""))
    resets = p.own_reset(e)
    if resets:
        print(f"RESETS {len(resets)}")
    return 1 if resets else 0


if __name__ == "__main__":
    sys.exit(main())
