#!/usr/bin/env python3
"""Every release of the pedal with the car moving: how hard the driveline's play
is met, and what the engine does once the clutch lets it go (S33,
docs/engine-health/open.md; was docs/proposals.md F32, *the owner*, 1/1/2027).

    python tools/liftscan.py CAPTURE... [--each] [--jobs N]

**A release** is the ECU's closed-throttle flag turning on (0x280's throttle byte
at its floor, `closedflag.py`'s rule) after `CLEAR_S` clear of it, at `SLOW` km/h
and `LEAST_RPM` and over, and standing `HELD_S` and more. From the bus alone:

**in gear** (the engine speed a km/h is the gear's again 1.2 to 1.5 s on; no brake)
    crossing    when the ECU's net torque, 0x280's b1 less b6, goes through nought
    push        its mean in the quarter second behind that: what drives the engine
                across the play. **The dashpot's pace sets it**, and the kick goes with it
    kick        how far the engine falls under the gear's own speed within 0.8 s and
                swings back in the 0.3 s behind: the jerk, in rpm of the crank
    half        when half of the car's deceleration is there, over all of a gear's together
    cut         when the fuel is shut off (b1 at nought)
  The figures are read at a light pedal (`LIGHT_NM` of net torque before, `LIGHT_RPM`),
  where the releases of different drives are alike.

**into the clutch** (the engine leaves the gear's speed by `OPEN` within 1.5 s)
    open        when it does, behind the flag
    met         the fall under the gear's speed before that: the jerk the clutch came too late for
    flare       how far the engine rises in the first 0.6 s, `hang` how far it has fallen at 0.8 s
  and, off `revmatch.py`, the engine over the new gear's speed as the clutch closes in an upshift.

**By the dashpot's pace where the image has one** (release 21 on, `docs/engine-health/plan.md`):
each release under the step of `pace` that stood in the tuning's record then, so three rounds of
one drive are read beside each other; a step's kick over step nought's with its error, **on the
releases the plan asks for** (`PLAN_GEARS`, `PLAN_RPM`, `PLAN_S`), and on all at a light pedal beside it.
It measures; it sends nothing. Reads a capture still being written. Standard library only.
"""

import argparse
import bisect
import concurrent.futures
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import busframes  # noqa: E402
import canlog  # noqa: E402
import closedflag  # noqa: E402
import ecuframe  # noqa: E402
import revmatch  # noqa: E402
import tipinscan  # noqa: E402

NM = 1.06                     # 0x280's torque bytes, Nm a count
STEP_S = 0.01                 # the grid a release is read on
BACK_S, ON_S = 1.0, 3.0       # the grid's reach before the flag and behind it
CLEAR_S, HELD_S = 1.0, 0.8
SLOW, LEAST_RPM = 20.0, 1300.0
NEAR = 0.06                   # a gear is named within this of its ratio
IN_GEAR, BACK = 0.07, 0.015   # and kept where the kick stays within the first and the speed is back within
#                               the second 1.2 to 1.5 s on, **in the mean of those 0.3 s**, each moment within twice it:
#                               a hard kick still rings by 1.6 % then, and with every moment held to the second the hardest
#                               were called the clutch's (two of `169`, the clutch left alone by the owner's word; 2/1/2027)
OPEN = 0.04                   # of the engine speed: the clutch has let it go
LIGHT_NM, LIGHT_RPM = 60.0, (1800.0, 3200.0)
LONG_S = 1.2                  # in gear: the pedal stays released this long
WHOLE_S = 0.12                # the longest step between two frames of a release that is read
HALF_OF = 10                  # releases of a gear before the deceleration is read
PACE = "pace"
GEARS = (3, 4, 5)
PLAN_GEARS, PLAN_RPM, PLAN_S = (3, 4), (2000.0, 2800.0), 1.5     # the releases the three rounds are driven for
#                               (docs/engine-health/plan.md, *Next*): **a pace is judged on these alone** (the audit's
#                               A037.2a: three releases in 5th, off the plan, turned x 0.95 into x 0.64)
SPEED_S = 1.5 + revmatch.LAG_S                  # the road speed and the brake (0x1A0) are read this far behind the flag
FRESH_S = 4.0                 # a pace is known where a whole record (every half second) says it this near on both sides.
#                               **Records lost or damaged between the two are bridged, on purpose** (A037.2c, round 1): the ECU takes a
#                               step only with the car standing (`m59tune.py`), so none changes in a drive between two records that
#                               say the same; on `168` the whole ones came up to 5.2 s apart. Further than this: not known.
SEEN_S = 2.2                  # a pedal let go for less may end before the fuel's cut: its missing cut says nothing of when it would come


def read(path):
    """(`tipinscan.read()`'s rows, [(t, b6)], [(t, brake)], [(t, step of the pace)])."""
    frames = canlog.parse_file(path)
    rows = tipinscan.read(path, frames)
    t0 = frames[0].ts_ms
    loss, brake = [], []
    for f in frames:
        if f.can_id == 0x280 and len(f.data) >= 8:
            loss.append(f.data[6])
        elif f.can_id == 0x1A0 and len(f.data) >= 4:
            brake.append(((f.ts_ms - t0) / 1000.0, bool(f.data[1] & 8)))
    return rows, loss, brake, paces(path, frames)


def paces(path, frames):
    """[(t, step)] of the dashpot's pace, **every whole record's**; [] on an image without one."""
    if not any(f.can_id == busframes.REST for f in frames):
        return []
    release = next((s["release"] for _, s in reversed(ecuframe.fuel_status(path, frames)) if s.get("whole")), None)
    if release is None:
        return []
    names = busframes.m59tune.cell_names(release)
    if PACE not in names:
        return []
    k = names.index(PACE)
    return [(t, r["cells"][k]) for t, r in busframes.tuning_records(ecuframe.read_both(path, frames)[2], release)
            if r["whole"]]


def span(a, b):
    """From `a` to `b` in seconds to the millisecond the capture's clock has: 8.03 - 6.53 is
    1.4999999999999991 of floats, and a rule's bound is not to hang on where in the capture it
    lies (the audit's A037.2e)."""
    return round(b - a, 3)


def pace_at(pace, t):
    """The step that stood at `t`: what the records before and behind it both
    say, each within `FRESH_S`; None where one is missing, they part, or the
    step is none of the image's (`m59tune.PACE_MOST`; the code takes it as
    the most, and no tool asks for one). The audit's A037.2c."""
    k = bisect.bisect_right(pace, (t, math.inf))
    if not 0 < k < len(pace) or span(pace[k - 1][0], t) > FRESH_S or span(t, pace[k][0]) > FRESH_S:
        return None
    step = pace[k][1]
    return step if step == pace[k - 1][1] and 0 <= step <= busframes.m59tune.PACE_MOST else None


def _smooth(v, n=5):
    h = n // 2
    return [sum(v[max(0, i - h):i + h + 1]) / len(v[max(0, i - h):i + h + 1]) for i in range(len(v))]


def releases(rows, loss, brake=None, pace=()):
    """Every release as a dict (the module's words for its figures); `gear` 0
    where the speed is no gear's, `kind` "gear", "clutch" or None. One with
    frames missing in it is left out: 0x280's, **and 0x1A0's**, `brake`'s own
    times, where the road speed or the brake would be the last ones heard (the
    audit's A037.2b); `brake` None: the speed's frames not looked at."""
    t = [r[0] for r in rows]
    floor = closedflag.floor_of(rows) + closedflag.FLOOR_OVER
    bt = [b[0] for b in brake or ()]
    out, opened = [], None
    for i in range(1, len(rows)):
        shut, was = rows[i][2] <= floor, rows[i - 1][2] <= floor
        if was and not shut:
            opened = t[i]
        if not (shut and not was):
            continue
        at = t[i]
        if opened is None or span(opened, at) < CLEAR_S or rows[i][7] < SLOW or rows[i][1] < LEAST_RPM:
            continue
        begin, end = span(BACK_S, at), round(at + ON_S, 3)
        lo, hi = bisect.bisect_left(t, begin), bisect.bisect_right(t, end)
        if span(t[hi - 1], end) > 0.1 or span(begin, t[lo]) > 0.1:
            continue
        if max(span(a, b) for a, b in zip(t[lo:hi], t[lo + 1:hi])) > WHOLE_S:
            continue
        if brake is not None:
            last = round(at + SPEED_S, 3)
            edges = [begin, *bt[bisect.bisect_left(bt, begin):bisect.bisect_right(bt, last)], last]
            if max(span(x, y) for x, y in zip(edges, edges[1:])) > WHOLE_S:
                continue
        again = next((t[k] for k in range(i, hi) if rows[k][2] > floor), end)
        if span(at, again) < HELD_S:
            continue
        n0 = round(BACK_S / STEP_S)
        grid = [at + (k - n0) * STEP_S for k in range(n0 + round(ON_S / STEP_S))]
        idx = [min(max(bisect.bisect_right(t, g) - 1, 0), len(t) - 1) for g in grid]

        def line(col):                                   # between two frames, straight
            v = []
            for g, k in zip(grid, idx):
                m = min(k + 1, len(t) - 1)
                f = (g - t[k]) / (t[m] - t[k]) if t[m] > t[k] else 0.0
                v.append(rows[k][col] + (rows[m][col] - rows[k][col]) * min(max(f, 0.0), 1.0))
            return v
        rpm = line(1)
        kmh = line(7)
        late = round(revmatch.LAG_S / STEP_S)
        kmh = kmh[late:] + kmh[-1:] * late
        net = [(rows[k][3] - loss[k]) * NM for k in idx]
        b1 = [rows[k][3] for k in idx]
        ratio = statistics.median(rpm[k] / max(kmh[k], 1.0) for k in range(n0 - 80, n0 - 10))
        gear = min(revmatch.RATIOS, key=lambda g: abs(revmatch.RATIOS[g] - ratio))
        if abs(ratio / revmatch.RATIOS[gear] - 1.0) > NEAR:
            gear = 0
        off = _smooth([r - ratio * v for r, v in zip(rpm, kmh)])
        braked = any(b for _, b in (brake or ())[bisect.bisect_left(bt, at - 0.1):bisect.bisect_right(bt, at + 1.5)])
        r = {"t": at, "rpm": rpm[n0], "kmh": kmh[n0], "gear": gear, "held": span(at, again), "brake": braked,
             "before": sum(net[n0 - 30:n0 - 5]) / 25, "pace": pace_at(pace, at), "kind": None}
        if gear and not braked:
            away = [off[n0 + k] / (ratio * max(kmh[n0 + k], 1.0)) for k in range(150)]
            stays = (max(map(abs, away[:120])) <= IN_GEAR and max(map(abs, away[120:])) <= 2 * BACK
                     and abs(statistics.fmean(away[120:])) <= BACK)
            leaves = next((k for k in range(150) if abs(off[n0 + k]) > OPEN * rpm[n0]), None)
            if stays and r["held"] >= LONG_S:
                _in_gear(r, n0, off, net, b1, kmh)
            elif leaves is not None:
                low = off[n0:n0 + max(leaves - 5, 1)]
                r.update(kind="clutch", open=leaves * STEP_S, met=max(0.0, -min(low)),
                         flare=max(rpm[n0:n0 + 60]) - rpm[n0], hang=rpm[n0 + 80] - rpm[n0])
        out.append(r)
    return out


def _in_gear(r, n0, off, net, b1, kmh):
    seg = off[n0 + 10:n0 + 80]
    k = seg.index(min(seg))
    r.update(kind="gear", kick=max(off[n0 + 10 + k:n0 + 40 + k]) - seg[k], dip=-seg[k], crossing=None, push=None)
    ns = _smooth(net, 7)
    z = next((k for k in range(n0 - 20, n0 + 200) if ns[k] < 0), None)
    if z is not None:
        r["crossing"] = (z - n0) * STEP_S
        r["push"] = -sum(net[z:z + 25]) / 25
    r["cut"] = next((k * STEP_S for k in range(round(r["held"] / STEP_S)) if n0 + k < len(b1) and b1[n0 + k] == 0), None)
    r["speed"] = [v / 3.6 for v in kmh]


def half(got):
    """When half the car's deceleration is there, seconds behind the flag, over
    the releases `got` together (one alone is under the speed's own step; its frame's lag taken off)."""
    n0 = round(BACK_S / STEP_S)
    v = [sum(r["speed"][k] for r in got) / len(got) for k in range(n0 + 130)]
    a = {k: (v[k + 10] - v[k - 10]) / (20 * STEP_S) for k in range(10, len(v) - 10)}
    a0 = sum(a[k] for k in range(n0 - 50, n0 - 10)) / 40
    a1 = sum(a[k] for k in range(n0 + 80, n0 + 110)) / 30
    if abs(a1 - a0) < 1e-6:                        # no deceleration: no half of it (A037.2d)
        return None, a1
    return next((((k - n0) * STEP_S) for k in range(n0, n0 + 110) if (a[k] - a0) / (a1 - a0) > 0.5), None), a1


def light(got, gear=None):
    """Those in gear at a light pedal, the ones that are compared."""
    return [r for r in got if r["kind"] == "gear" and r["before"] < LIGHT_NM
            and LIGHT_RPM[0] <= r["rpm"] < LIGHT_RPM[1] and (r["gear"] == gear if gear else r["gear"] in GEARS)]


def planned(got):
    """Those of them the plan's three rounds are driven for."""
    return [r for r in light(got) if r["gear"] in PLAN_GEARS and PLAN_RPM[0] <= r["rpm"] <= PLAN_RPM[1]
            and r["held"] >= PLAN_S]


def mean(v):
    """(mean, its error) of two and more."""
    v = [x for x in v if x is not None]
    if len(v) < 2:
        return (v[0] if v else None), None
    return sum(v) / len(v), statistics.stdev(v) / math.sqrt(len(v))


def ratio(new, old, gears=None):
    """A step's kick over today's, each gear against itself and the gears
    weighed by their errors: (ratio, error, releases), or None -- three of a
    gear at each are wanted, and a scatter to weigh them by (A037.2d).
    `gears`: each of them has to have that, or there is no ratio (A037.2a,
    round 1: two lifts in 3rd and three in 4th gave 4th's alone)."""
    num = den = 0.0
    n = 0
    for g in GEARS:
        a, b = [r["kick"] for r in new if r["gear"] == g], [r["kick"] for r in old if r["gear"] == g]
        if len(a) < 3 or len(b) < 3:
            if g in (gears or ()):
                return None
            continue
        (ma, ea), (mb, eb) = mean(a), mean(b)
        if ma <= 0 or mb <= 0 or not ea + eb:
            if g in (gears or ()):
                return None
            continue
        q = ma / mb
        e = q * math.hypot(ea / ma, eb / mb)
        num, den, n = num + q / e ** 2, den + 1 / e ** 2, n + len(a) + len(b)
    return (num / den, den ** -0.5, n) if den else None


def _med(v, form="{:.0f}"):
    v = [x for x in v if x is not None]
    return form.format(statistics.median(v)) if v else "-"


def block(got, out):
    """The lines of one set of releases."""
    for g in GEARS:
        s = light(got, g)
        if not s:
            continue
        k, e = mean([r["kick"] for r in s])
        p, pe = mean([r["push"] for r in s])
        h, a = half(s) if len(s) >= HALF_OF else (None, None)
        print(f"    in gear, {g}: {len(s):3d} at a light pedal  kick {k:4.0f}" + (f" +- {e:.0f}" if e else "")
              + " rpm" + (f"  push {p:.1f}" + (f" +- {pe:.1f}" if pe else "") + " Nm" if p is not None else "")
              + f"  crossing {_med([r['crossing'] for r in s], '{:.2f}')} s"
              + (f"  half the deceleration at {h:.2f} s of {a:+.2f} m/s2" if h is not None else "")
              + _cuts(s), file=out)
    c = [r for r in got if r["kind"] == "clutch" and r["before"] < LIGHT_NM and r["rpm"] < 4000]
    if c:
        print(f"    into the clutch: {len(c)} at a light pedal  open at {_med([r['open'] for r in c], '{:.2f}')} s  "
              f"met before it {_med([r['met'] for r in c])} rpm (over 30 in {sum(r['met'] > 30 for r in c)})  "
              f"flare {_med([r['flare'] for r in c])}  at 0.8 s {_med([r['hang'] for r in c], '{:+.0f}')} rpm", file=out)


def over(rows):
    """The engine over the new gear's speed at the clutch's closing, every upshift: [(t, rpm)]."""
    return [(s["t"], s["miss"]) for s in revmatch.shifts(rows) if s["grade"] and s["to"] > s["from"]]


def report(got, ups, out=sys.stdout):
    """`got` the releases, `ups` [(pace, rpm)] of the upshifts: by the pace's
    step where there is one, and the steps against nought."""
    steps = sorted({r["pace"] for r in got}, key=lambda s: -1 if s is None else s)
    for s in steps:
        part = [r for r in got if r["pace"] == s]
        if steps != [None]:
            print("  the pace not known" if s is None else f"  the pace at step {s}"
                  + (", the factory's" if s == 0 else ""), file=out)
        block(part, out)
        u = [m for p, m in ups if p == s]
        if u:
            print(f"    upshifts: {len(u)}, the engine {statistics.median(u):+.0f} rpm over the new gear as the clutch "
                  f"closes (the middle half {_quart(u)})", file=out)
    base = [r for r in got if r["pace"] == 0]
    for s in steps:
        if s and base:
            part = [r for r in got if r["pace"] == s]
            by = lambda rows: " / ".join(str(sum(r["gear"] == g for r in rows)) for g in PLAN_GEARS)  # noqa: E731
            new, old = planned(part), planned(base)
            print(f"  step {s} against the factory's pace, **the plan's releases** ({PLAN_GEARS[0]}rd and "
                  f"{PLAN_GEARS[1]}th, {PLAN_RPM[0]:,.0f} to {PLAN_RPM[1]:,.0f} rpm, {PLAN_S:g} s and more: {by(new)} at "
                  f"{s}, {by(old)} at 0), what the pace is judged on: " + _times(ratio(new, old, PLAN_GEARS), "in each of the two gears"), file=out)
            print("    every release at a light pedal, for the record: " + _times(ratio(light(part), light(base))), file=out)


def _cuts(s):
    """The fuel's cut in those releases: its median and its latest, of how
    many -- and how many were let go too briefly to show one, or longer and had none."""
    seen = [r["cut"] for r in s if r["cut"] is not None]
    short = sum(r["cut"] is None and r["held"] < SEEN_S for r in s)
    none = len(s) - len(seen) - short
    return (f"  cut at {_med(seen, '{:.2f}')} s ({len(seen)}" + (f", the latest {max(seen):.2f}" if seen else "")
            + (f"; {short} let go under {SEEN_S:g} s without one, which says nothing" if short else "")
            + (f"; {none} longer and none" if none else "") + ")")


def _times(q, where="of a gear"):
    return (f"the kick x {q[0]:.2f} +- {q[1]:.2f} ({q[2]} releases)" if q else
            f"not enough yet (three releases {where} at each pace, and a scatter to weigh them by)")


def _quart(v):
    if len(v) < 4:
        return f"{min(v):+.0f} to {max(v):+.0f}"
    q = statistics.quantiles(v, n=4)
    return f"{q[0]:+.0f} to {q[2]:+.0f}"


def scan(path):
    """(a capture's releases, its upshifts as [(the pace then, rpm)])."""
    rows, loss, brake, pace = read(path)
    return releases(rows, loss, brake, pace), [(pace_at(pace, t), m) for t, m in over(rows)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", nargs="+")
    ap.add_argument("--each", action="store_true", help="every release on a line")
    ap.add_argument("--jobs", type=int, default=1, help="captures read at a time")
    a = ap.parse_args(argv)
    every, ups = [], []
    if a.jobs > 1 and len(a.capture) > 1:
        with concurrent.futures.ProcessPoolExecutor(a.jobs) as pool:
            read_all = list(pool.map(scan, a.capture))
    else:
        read_all = map(scan, a.capture)
    for path, (got, u) in zip(a.capture, read_all):
        print(f"{os.path.basename(path)}: {len(got)} releases of the pedal, "
              f"{sum(r['kind'] == 'gear' for r in got)} in gear, {sum(r['kind'] == 'clutch' for r in got)} into the clutch")
        report(got, u)
        if a.each:
            for r in got:
                print(f"    {r['t']:8.1f} s  {r['gear'] or '-'}  {r['rpm']:5.0f} rpm  {r['before']:+4.0f} Nm  "
                      + (f"in gear  kick {r['kick']:4.0f}  push {r['push'] or 0:5.1f} Nm" if r["kind"] == "gear" else
                         f"clutch at {r['open']:.2f} s  met {r['met']:3.0f}  flare {r['flare']:3.0f}  at 0.8 s {r['hang']:+.0f}"
                         if r["kind"] == "clutch" else "brake" if r["brake"] else "neither")
                      + (f"  pace {r['pace']}" if r["pace"] is not None else ""))
        every += got
        ups += u
    if len(a.capture) > 1:
        print(f"the {len(a.capture)} together: {len(every)} releases")
        report(every, ups)
    return 0


if __name__ == "__main__":
    sys.exit(main())
