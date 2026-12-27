#!/usr/bin/env python3
"""The closed-throttle flag while the car moves: how often it turns, and
the spark each side of it -- and the fuel cuts it brings at a held pedal.

Written 22/12/2026 for `docs/engine-health/refuted.md` D19 (S12), *the owner's*
jerk at a light held pedal, and for the image that answers it
(`ecu/README.md`, *The closed throttle's flag, and the spark it
switches*, *The table brought to the main map*): the ECU's closed-throttle
flag is the throttle body's idle switch read straight, with no time and no
hysteresis off the idle, and while it is set the spark comes from the
released-pedal table and not from the main map -- 11 to 15 degCA apart in
the factory's calibration. A pedal held where the lever just rests on the
idle actuator turns the switch on and off, and each turn stepped the
spark.

**The flag on the bus**: 0x280's throttle byte (b5) stands at its floor
whenever the flag is set, whatever the plate's angle, and follows the
plate when it is clear. The floor is the capture's own -- the byte it
stands on most at a standing idle (35 on this throttle body, 38 on the one
before); the flag is read as set at the floor and one count over it.

For each capture, **moving** (`MOVING_KMH` and over, the engine over
`MOVING_RPM`):

* **the flips**: every turn of the flag, and a minute;
* **the chatter**: a flip with two more within `CHATTER_S` either side;
  **an episode** is chatter with no gap of `EPISODE_GAP_S` in it -- what
  a pedal held at the switch gives, and what a plain release or a plain
  reopening does not;
* **the spark each side** (a capture with 0x6B0 and 0x6B1): for every
  flip, 0x6B1's spark last before it and first after it (a sample every
  80 ms; each within `SIDE_S`, no other flip between, the one after
  `LAG_S` and more behind the flip -- the byte is a firing behind the
  flag), the flag clear less the flag set -- **the step the turn itself makes**, before the
  load has moved -- its median by engine speed and by the load `A6`
  (0x6B0's, at the flip), and over the cells the image moves
  (`CELLS_RPM`, `CELLS_LOAD`);
* **the ECU's misfire counts with the car moving** (0x6B0's counters,
  `misfthreshold.rises()`), and how many of them came within
  `AFTER_FLIP_S` after a flip (evidence.md S3, *The same 64 against the
  closed throttle's flag*);
* **the fuel cuts, and those at a held pedal** (a capture with 0x6B0):
  with the flag set 1.2 s (1.0 in 4th, 0.8 in 5th) over about 1,830 rpm
  the ECU shuts every injector, whatever the load (`ecu/README.md`,
  *The overrun's fuel cut*), and 0x280's torque byte b1 reads 0 while it
  does. A pedal let go leaves the load `A6` at 6 to 21; **a cut over
  `HELD_LOAD` is at a pedal still held**, the flag set by the lever just
  resting on the idle actuator -- the driver feels the engine go
  (refuted.md D19);
* **the ECU's misfire counts at a steady open pedal and a light load**
  (a capture with 0x6B0): the flag clear for `STEADY_S` and more, `A6`
  in `LIGHT_LOAD`, `LIGHT_RPM` and over -- the seconds of it and the
  counts by cylinder, where cylinder 4 pays for the fuel taken from it
  (refuted.md D21, *Release 12's drive*). **One selection, kept here** (the
  audit's K03.2, 27/12/2026: two scratch scripts had given `136` 15 and
  16); `--flips` lists every count with its engine speed, load and the
  seconds the flag had been clear.

    python tools/closedflag.py FILE...           a block a capture, and the captures together
    python tools/closedflag.py FILE... --flips   every flip in an episode too: time, speed, load, the spark each side; and every fuel cut

Read only. Standard library only."""
from __future__ import annotations

import argparse
import bisect
import collections
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))
import canlog  # noqa: E402
import ecuframe  # noqa: E402
import m59tel  # noqa: E402
import misfthreshold  # noqa: E402
import tipinscan  # noqa: E402

MOVING_KMH = 3.0
MOVING_RPM = 900.0
RUNNING_RPM = 300.0
STANDING_KMH = 0.1
FLOOR_OVER = 1            # the flag reads set at the floor and one count over
CHATTER_S = 0.75
CHATTER_FLIPS = 3         # the flip itself and two more inside CHATTER_S either side
EPISODE_GAP_S = 1.5
SIDE_S = 0.25
LAG_S = 0.03              # the spark byte is a firing behind the flag
GAP_S = 0.1               # a frame's time counts for no more than this
RPM_BANDS = (900, 1300, 1550, 2050, 2700, 3300, 4300)
LOAD_BANDS = (0, 22, 26, 30, 36, 44, 256)
CELLS_RPM = (1550, 4300)  # where the image's nine cells carry the table
CELLS_LOAD = (26, 48)
AFTER_FLIP_S = 0.6        # a count this soon after a flip follows it
CUT_RPM = 1100.0          # over the speed the fuel comes back at, less a margin
HELD_LOAD = 22            # A6 at a cut over this: the pedal is held
STEADY_S = 1.0            # the flag clear this long: a steady open pedal
LIGHT_LOAD = (22, 48)     # A6 from the first to under the second: a light load
LIGHT_RPM = 1800.0        # and the engine at this speed or over


def floor_of(rows):
    """The flag's floor: the throttle byte the capture stands on most
    with the engine running and the car at rest -- the idle, the flag
    set; a capture with no such frame, the least byte with the engine
    running (before the start the byte reads 0 on some captures)."""
    running = [r[2] for r in rows if r[1] > RUNNING_RPM]
    idle = collections.Counter(r[2] for r in rows
                               if r[1] > RUNNING_RPM and r[7] < STANDING_KMH)
    if idle:
        return idle.most_common(1)[0][0]
    return min(running, default=0)


def flag_rows(path, frames=None):
    """(rows, floor): `tipinscan.read()`'s rows and the flag's floor."""
    rows = tipinscan.read(path, frames)
    return rows, floor_of(rows)


def flips(rows, floor):
    """(moving seconds, [(t, rpm, closing)]) -- every turn of the flag
    with the car moving; `closing`: the flag turned on."""
    out, moving, last_t, prev = [], 0.0, None, None
    for r in rows:
        t, rpm, thr, kmh = r[0], r[1], r[2], r[7]
        on_road = kmh >= MOVING_KMH and rpm > MOVING_RPM
        if last_t is not None and on_road:
            moving += min(t - last_t, GAP_S)
        last_t = t
        closed = thr <= floor + FLOOR_OVER
        if prev is not None and closed != prev and on_road:
            out.append((t, rpm, closed))
        prev = closed
    return moving, out


def episodes(times):
    """([index of every flip in chatter], the number of episodes)."""
    chat = [i for i, t in enumerate(times)
            if (bisect.bisect_right(times, t + CHATTER_S)
                - bisect.bisect_left(times, t - CHATTER_S)) >= CHATTER_FLIPS]
    count, last = 0, None
    for i in chat:
        if last is None or times[i] - last >= EPISODE_GAP_S:
            count += 1
        last = times[i]
    return chat, count


def sides(rows, floor, turns, tel, second):
    """[(t, rpm, load, the spark with the flag set, with it clear)] for
    every flip that has 0x6B1's spark on both sides: the last sample
    before it and the first `LAG_S` and more after it (the byte is a
    firing behind the flag), each within `SIDE_S` and with no other flip
    between it and the flip, nor `LAG_S` before the first -- the step of
    the turn itself, not of what the load does after a release. The load is 0x6B0's last at the flip,
    None without one."""
    load = [(r.t, r.fields["load"]) for r in tel
            if "load" in r.fields]
    load_t = [t for t, _ in load]
    spark = [(r.t, m59tel.scaled2("spark_all", r.fields["spark_all"]))
             for r in second if "spark_all" in r.fields]
    spark_t = [t for t, _ in spark]
    # every turn of the flag, moving or not: a sample is of one side only
    # while no turn lies between it and the flip
    every, prev = [], None
    for r in rows:
        closed = r[2] <= floor + FLOOR_OVER
        if prev is not None and closed != prev:
            every.append(r[0])
        prev = closed
    out = []
    for t, rpm, closing in turns:
        i = bisect.bisect_left(spark_t, t) - 1         # the last before the flip
        j = bisect.bisect_left(spark_t, t + LAG_S)     # the first the turn has reached
        k = bisect.bisect_left(every, t)
        if i < 0 or j >= len(spark) or k >= len(every) or every[k] != t:
            continue
        before, after = spark[i], spark[j]
        if (t - before[0] > SIDE_S or after[0] - t > SIDE_S
                or (k > 0 and every[k - 1] > before[0] - LAG_S)
                or (k + 1 < len(every) and every[k + 1] <= after[0])):
            continue
        shut, clear = (after[1], before[1]) if closing else (before[1], after[1])
        n = bisect.bisect_right(load_t, t) - 1
        out.append((t, rpm, load[n][1] if n >= 0 and t - load_t[n] < 1.0 else None,
                    shut, clear))
    return out


def cuts(rows, floor, tel):
    """[(t, seconds, the seconds the flag had stood set, rpm, km/h, load)]
    for every fuel cut with the car moving: 0x280's b1 at 0. The load is
    0x6B0's last at the cut's start, None without one."""
    load = [(r.t, r.fields["load"]) for r in tel
            if "load" in r.fields]
    load_t = [t for t, _ in load]
    out, i, n = [], 0, len(rows)
    while i < n:
        t, rpm, _, b1, *_, kmh = rows[i]
        if b1 != 0 or rpm <= CUT_RPM or kmh < MOVING_KMH:
            i += 1
            continue
        end = i
        while end < n - 1 and rows[end][3] == 0:
            end += 1
        first = i
        while first > 0 and rows[first - 1][2] <= floor + FLOOR_OVER:
            first -= 1
        k = bisect.bisect_right(load_t, t) - 1
        out.append((t, rows[end][0] - t, t - rows[first][0], rpm, kmh,
                    load[k][1] if k >= 0 and t - load_t[k] < 1.0 else None))
        i = end + 1
    return out


def held(found):
    """The cuts at a pedal still held: the load over `HELD_LOAD`."""
    return [c for c in found if c[5] is not None and c[5] > HELD_LOAD]


def counts(rows, turns, tel):
    """(the ECU's misfire counts with the car moving, those within
    `AFTER_FLIP_S` after a flip)."""
    times = [r[0] for r in rows]
    flip_t = [t for t, _, _ in turns]
    moving = after = 0
    for t, _ in misfthreshold.rises(tel):
        j = bisect.bisect_right(times, t) - 1
        if j < 0 or rows[j][7] < MOVING_KMH or rows[j][1] <= MOVING_RPM:
            continue
        moving += 1
        k = bisect.bisect_right(flip_t, t) - 1
        after += k >= 0 and t - flip_t[k] <= AFTER_FLIP_S
    return moving, after


def steady(rows, floor, tel):
    """(seconds, [(t, cylinder, rpm, A6, the seconds the flag had been
    clear)]) at a steady open pedal and a light load with the car moving:
    the flag clear for `STEADY_S` and more -- since its last turn, or the
    capture's first frame --, 0x6B0's load `A6` (the last one, no older
    than a second) in `LIGHT_LOAD`, the engine at `LIGHT_RPM` or over. A
    frame's time counts for `GAP_S` at most; a count belongs to the frame
    last before it."""
    load = [(r.t, r.fields["load"]) for r in tel if "load" in r.fields]
    load_t = [t for t, _ in load]
    times = [r[0] for r in rows]
    inside, seconds = [], 0.0
    last, prev = None, None
    for i, r in enumerate(rows):
        closed = r[2] <= floor + FLOOR_OVER
        if closed != prev:
            last, prev = r[0], closed
        k = bisect.bisect_right(load_t, r[0]) - 1
        a6 = load[k][1] if k >= 0 and r[0] - load_t[k] < 1.0 else None
        ok = (not closed and r[0] - last >= STEADY_S and r[7] >= MOVING_KMH
              and r[1] >= LIGHT_RPM and a6 is not None
              and LIGHT_LOAD[0] <= a6 < LIGHT_LOAD[1])
        inside.append((a6, r[0] - last) if ok else None)
        if ok and i:
            seconds += min(r[0] - times[i - 1], GAP_S)
    found = []
    for t, c in misfthreshold.rises(tel):
        j = bisect.bisect_right(times, t) - 1
        if j >= 0 and inside[j]:
            found.append((t, c, rows[j][1], inside[j][0], inside[j][1]))
    return seconds, found


def by_cylinder(found):
    """`steady()`'s counts as (cylinder 1's, 2's, 3's, 4's)."""
    return tuple(sum(c == n for _, c, *_ in found) for n in (1, 2, 3, 4))


def band(v, edges):
    for a, b in zip(edges, edges[1:]):
        if a <= v < b:
            return a, b
    return None


def in_cells(rpm, load):
    return (load is not None and CELLS_RPM[0] <= rpm < CELLS_RPM[1]
            and CELLS_LOAD[0] <= load < CELLS_LOAD[1])


def read(path):
    """One capture's figures as a dict: `floor`, `moving_min`, `flips`,
    `chatter`, `episodes`, and with both frames `sides` and `counts`."""
    frames = canlog.parse_file(path)
    rows, floor = flag_rows(path, frames)
    moving, turns = flips(rows, floor)
    chat, count = episodes([t for t, _, _ in turns])
    out = {"name": os.path.basename(path), "floor": floor,
           "moving_min": moving / 60.0, "flips": len(turns),
           "chatter": len(chat), "episodes": count, "turns": turns,
           "in_chatter": set(chat), "sides": None, "counts": None,
           "cuts": None, "steady": None}
    if any(f.can_id in (m59tel.CAN_ID2, ecuframe.busframes.FAST) for f in frames):
        tel, _, second = ecuframe.read_both(path, frames)
        out["sides"] = sides(rows, floor, turns, tel, second)
        out["counts"] = counts(rows, turns, tel)
        out["cuts"] = cuts(rows, floor, tel)
        out["steady"] = steady(rows, floor, tel)
    return out


def step_lines(found, out):
    """The step by engine speed, by load, and over the image's cells."""
    def line(label, part):
        if not part:
            return
        step = [clear - shut for _, _, _, shut, clear in part]
        print(f"    {label:<22} {len(part):5d}   {statistics.median(s for _, _, _, s, _ in part):6.2f}"
              f"   {statistics.median(c for _, _, _, _, c in part):6.2f}"
              f"   {statistics.median(step):+6.2f}"
              f"   {sum(abs(s) >= 6.0 for s in step) / len(step):5.0%}", file=out)

    print("    the spark each side of a flip, degBTDC (0x6B1), and the step the "
          "turn makes -- the flag clear less the flag set:", file=out)
    print("                           flips      set    clear     step   "
          "6 deg and over", file=out)
    for a, b in zip(RPM_BANDS, RPM_BANDS[1:]):
        line(f"{a:,}-{b:,} rpm", [s for s in found if band(s[1], RPM_BANDS) == (a, b)])
    for a, b in zip(LOAD_BANDS, LOAD_BANDS[1:]):
        label = f"A6 {a}-{b}" if b < 256 else f"A6 {a} and over"
        line(label if a else f"A6 under {b}",
             [s for s in found if s[2] is not None and band(s[2], LOAD_BANDS) == (a, b)])
    line("the cells moved", [s for s in found if in_cells(s[1], s[2])])


def cut_line(found, minutes, out):
    at = held(found)
    print(f"    the fuel cut with the car moving: {len(found)} times, {len(at)} of them "
          f"at a held pedal (A6 over {HELD_LOAD}; {len(at) / minutes:.2f} a minute)",
          file=out)


def steady_line(seconds, found, out):
    n = by_cylinder(found)
    rate = f"; cylinder 4 {60.0 * n[3] / seconds:.2f} a minute" if seconds >= 60.0 else ""
    print(f"    a steady open pedal at a light load (the flag clear {STEADY_S:g} s and more, "
          f"A6 {LIGHT_LOAD[0]}-{LIGHT_LOAD[1]}, {LIGHT_RPM:,.0f} rpm and over): {seconds:.0f} s, "
          f"the ECU's misfire counts on 1 / 2 / 3 / 4 {n[0]} / {n[1]} / {n[2]} / {n[3]}{rate}",
          file=out)


def report(caps, show_flips=False, out=sys.stdout):
    pooled = []
    for c in caps:
        print(f"{c['name']}: the closed-throttle flag while moving "
              f"({c['moving_min']:.1f} min; the throttle byte's floor {c['floor']})", file=out)
        if c["moving_min"] <= 0:
            print("    the car did not move", file=out)
            continue
        per = c["moving_min"]
        print(f"    {c['flips']} flips ({c['flips'] / per:.1f} a minute), "
              f"{c['chatter']} of them in chatter, {c['episodes']} episodes "
              f"({c['episodes'] / per:.2f} a minute)", file=out)
        if c["sides"] is None:
            print("    no 0x6B1: the spark each side not read", file=out)
            continue
        step_lines(c["sides"], out)
        print(f"    the ECU's misfire counts with the car moving: {c['counts'][0]}, "
              f"{c['counts'][1]} of them within {AFTER_FLIP_S} s after a flip", file=out)
        cut_line(c["cuts"], per, out)
        if c.get("steady"):
            steady_line(*c["steady"], out)
        pooled += c["sides"]
        if show_flips:
            by_t = {s[0]: s for s in c["sides"]}
            print("    every flip in chatter:      t    rpm   A6      set    clear", file=out)
            for i in sorted(c["in_chatter"]):
                t, rpm, closing = c["turns"][i]
                s = by_t.get(t)
                tail = (f"  {s[2] if s[2] is not None else '-':>3}   {s[3]:6.2f}   {s[4]:6.2f}"
                        if s else "    -        -        -")
                print(f"      {'on ' if closing else 'off'}            {t:8.2f}  {rpm:5.0f}{tail}",
                      file=out)
            print("    every fuel cut:      t      s   flag set    rpm   km/h   A6", file=out)
            for t, long, stood, rpm, kmh, a6 in c["cuts"]:
                print(f"                {t:8.2f}   {long:4.2f}       {stood:4.2f}  {rpm:5.0f}   "
                      f"{kmh:4.0f}  {a6 if a6 is not None else '-':>3}"
                      f"{'   the pedal held' if a6 is not None and a6 > HELD_LOAD else ''}",
                      file=out)
            print("    every count at a steady open pedal and a light load:"
                  "      t   cyl    rpm   A6   flag clear, s", file=out)
            for t, cyl, rpm, a6, stood in (c.get("steady") or (0, []))[1]:
                print(f"                {t:8.2f}     {cyl}  {rpm:5.0f}  {a6:>3}   {stood:7.2f}",
                      file=out)
    if len(caps) > 1 and pooled:
        moving = sum(c["moving_min"] for c in caps)
        print(f"together: {len(caps)} captures, {moving:.0f} min moving, "
              f"{sum(c['flips'] for c in caps)} flips, "
              f"{sum(c['episodes'] for c in caps)} episodes "
              f"({sum(c['episodes'] for c in caps) / moving:.2f} a minute)", file=out)
        step_lines(pooled, out)
        both = [c["counts"] for c in caps if c["counts"]]
        print(f"    the ECU's misfire counts with the car moving: {sum(a for a, _ in both)}, "
              f"{sum(b for _, b in both)} of them within {AFTER_FLIP_S} s after a flip", file=out)
        read_ = [c for c in caps if c["cuts"] is not None]
        cut_line([x for c in read_ for x in c["cuts"]],
                 sum(c["moving_min"] for c in read_), out)
        light = [c["steady"] for c in read_ if c.get("steady")]
        if light:
            steady_line(sum(s for s, _ in light), [x for _, found in light for x in found], out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", metavar="FILE")
    ap.add_argument("--flips", action="store_true",
                    help="every flip in chatter and every fuel cut too")
    a = ap.parse_args(argv)
    report([read(p) for p in a.files], a.flips)
    return 0


if __name__ == "__main__":
    sys.exit(main())
