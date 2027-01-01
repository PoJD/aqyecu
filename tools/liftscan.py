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
one drive are read beside each other; a step's kick over step nought's with its error.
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
#                               the second 1.2 to 1.5 s on (a narrower band would leave the hardest kicks out)
OPEN = 0.04                   # of the engine speed: the clutch has let it go
LIGHT_NM, LIGHT_RPM = 60.0, (1800.0, 3200.0)
LONG_S = 1.2                  # in gear: the pedal stays released this long
WHOLE_S = 0.12                # the longest step between two frames of a release that is read
HALF_OF = 10                  # releases of a gear before the deceleration is read
PACE = "pace"
GEARS = (3, 4, 5)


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
    """[(t, step)] of the dashpot's pace, each change once; [] on an image without one."""
    if not any(f.can_id == busframes.REST for f in frames):
        return []
    release = next((s["release"] for _, s in reversed(ecuframe.fuel_status(path, frames)) if s.get("whole")), None)
    if release is None:
        return []
    names = busframes.m59tune.cell_names(release)
    if PACE not in names:
        return []
    k = names.index(PACE)
    out = []
    for t, r in busframes.tunings(ecuframe.read_both(path, frames)[2], release):
        if r["whole"] and (not out or out[-1][1] != r["cells"][k]):
            out.append((t, r["cells"][k]))
    return out


def _smooth(v, n=5):
    h = n // 2
    return [sum(v[max(0, i - h):i + h + 1]) / len(v[max(0, i - h):i + h + 1]) for i in range(len(v))]


def releases(rows, loss, brake=(), pace=()):
    """Every release as a dict (the module's words for its figures); `gear` 0
    where the speed is no gear's, `kind` "gear", "clutch" or None. One with
    frames missing in it is left out."""
    t = [r[0] for r in rows]
    floor = closedflag.floor_of(rows) + closedflag.FLOOR_OVER
    bt = [b[0] for b in brake]
    out, opened = [], None
    for i in range(1, len(rows)):
        shut, was = rows[i][2] <= floor, rows[i - 1][2] <= floor
        if was and not shut:
            opened = t[i]
        if not (shut and not was):
            continue
        at = t[i]
        if opened is None or at - opened < CLEAR_S or rows[i][7] < SLOW or rows[i][1] < LEAST_RPM:
            continue
        lo, hi = bisect.bisect_left(t, at - BACK_S), bisect.bisect_right(t, at + ON_S)
        if t[hi - 1] < at + ON_S - 0.1 or t[lo] > at - BACK_S + 0.1:
            continue
        if max(b - a for a, b in zip(t[lo:hi], t[lo + 1:hi])) > WHOLE_S:
            continue
        again = next((t[k] for k in range(i, hi) if rows[k][2] > floor), at + ON_S)
        if again - at < HELD_S:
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
        braked = any(b for _, b in brake[bisect.bisect_left(bt, at - 0.1):bisect.bisect_right(bt, at + 1.5)])
        k = bisect.bisect_right([p[0] for p in pace], at) - 1
        r = {"t": at, "rpm": rpm[n0], "kmh": kmh[n0], "gear": gear, "held": again - at, "brake": braked,
             "before": sum(net[n0 - 30:n0 - 5]) / 25, "pace": pace[k][1] if k >= 0 else None, "kind": None}
        if gear and not braked:
            stays = all(abs(off[n0 + k]) <= (IN_GEAR if k < 120 else BACK) * ratio * max(kmh[n0 + k], 1.0)
                        for k in range(150))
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
    return next((((k - n0) * STEP_S) for k in range(n0, n0 + 110) if (a[k] - a0) / (a1 - a0) > 0.5), None), a1


def light(got, gear=None):
    """Those in gear at a light pedal, the ones that are compared."""
    return [r for r in got if r["kind"] == "gear" and r["before"] < LIGHT_NM
            and LIGHT_RPM[0] <= r["rpm"] < LIGHT_RPM[1] and (r["gear"] == gear if gear else r["gear"] in GEARS)]


def mean(v):
    """(mean, its error) of two and more."""
    v = [x for x in v if x is not None]
    if len(v) < 2:
        return (v[0] if v else None), None
    return sum(v) / len(v), statistics.stdev(v) / math.sqrt(len(v))


def ratio(new, old):
    """A step's kick over today's, each gear against itself and the gears
    weighed by their errors: (ratio, error, releases), or None."""
    num = den = 0.0
    n = 0
    for g in GEARS:
        a, b = [r["kick"] for r in new if r["gear"] == g], [r["kick"] for r in old if r["gear"] == g]
        if len(a) < 3 or len(b) < 3:
            continue
        (ma, ea), (mb, eb) = mean(a), mean(b)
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
              + f"  cut at {_med([r['cut'] for r in s], '{:.2f}')} s ({sum(r['cut'] is not None for r in s)})", file=out)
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
    base = light([r for r in got if r["pace"] == 0])
    for s in steps:
        if s and base:
            q = ratio(light([r for r in got if r["pace"] == s]), base)
            print(f"  step {s} against the factory's pace: " + (
                f"the kick x {q[0]:.2f} +- {q[1]:.2f} ({q[2]} releases)" if q else
                "not enough yet (three releases of a gear at each)"), file=out)


def _quart(v):
    if len(v) < 4:
        return f"{min(v):+.0f} to {max(v):+.0f}"
    q = statistics.quantiles(v, n=4)
    return f"{q[0]:+.0f} to {q[2]:+.0f}"


def scan(path):
    """(a capture's releases, its upshifts as [(the pace then, rpm)])."""
    rows, loss, brake, pace = read(path)
    at, u = [p[0] for p in pace], []
    for t, m in over(rows):
        k = bisect.bisect_right(at, t) - 1
        u.append((pace[k][1] if k >= 0 else None, m))
    return releases(rows, loss, brake, pace), u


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
