#!/usr/bin/env python3
"""The catalytic converter from the bus: the rear probe against the front one.

Written 28/12/2026, the day the engine's memory held **P0422** (the main
converter's efficiency under its threshold) behind `146`, whose fault page
was empty to its last frame. The ECU's own test (VCDS 046; `ecu/README.md`,
*The converter's diagnosis*) sets the rear probe's swing against the swing a
worn converter would let through, reckoned from the front controller and
the air; neither figure is on the bus. What is: **both probes**, the
controller, and the readiness byte whose bit says whether the test has run.
A converter that stores oxygen leaves the rear probe still while the front
one swings; one that has gone out -- cold, or worn -- lets the rear probe
follow the front.

    python tools/catscan.py CAPTURE...

For each capture (one with the ECU's frames: 0x6B0 and 0x6B1, or a
`...-tel9` image's):

* **Readiness** (VCDS 100.1): the byte at the start, each test's bit as it
  closed, what is still open at the end. A write or a clearing opens five
  (`6D`); the converter's is bit 0.
* **The two probes in windows of 4 s on the lambda loop**, at an idle
  (700-900 rpm, the load under 40) and at a part load (1,500-4,000 rpm, the
  load 25-110, the engine speed and the load inside those through the whole
  window): the rear probe's swing (its 95th less its 5th percentile), the
  front's, the first over the second, and the rear probe's mean.
* **Every idle of three minutes and more**: when the rear probe began to
  follow the front (`FOLLOWS_V` and half the front's swing, for 20 s on
  end) -- the converter gone out -- and how much of the idle after that it
  did.
* **The driving after an idle that ended so**: the seconds until the rear
  probe has stood quiet (`QUIET_V`) for 20 s on the loop, or the full
  throttle or the next idle that came first.

* **The ECU's own test, trip by trip** (a trip: the engine running): when
  it reported -- bit 7 of the test states' byte the frames carry (`C126`,
  the frame's `evap_state`), set once a trip whether readiness was open or
  not --, and the seconds the engine had spent by then **inside the test's
  window**, as the code has it (`ecu/README.md`, *The converter's
  diagnosis*): 1,720 to 3,200 rpm, the load between two curves on the
  engine speed (some 36-40 to 76-84), on the lambda loop. The test wants
  about two minutes there (2,475 samples): on the fifteen trips of `94` to
  `144` in which it reported it had had 132 to 224 s, on those in which it
  did not 126 s at most. And **what the rear probe did inside that
  window**, in pieces of 4 s, before the first long idle of the trip and
  behind each one: the samples the test was taking.

    python tools/catscan.py CAPTURE --now

One line for the car, on a capture still being written: whether the test
has reported in the trip that is running, and the seconds in its window so
far. **A long idle waits for it** (`docs/engine-health/plan.md`, *The
converter's test before a long idle*); at the car `standready.py` says the
same with the oil and band 1, the three a drive's first stand waits for.

* **The test's own figures, release 16 on** (0x6B6's page 10, `ecu/frames.md`;
  `docs/proposals.md`'s C70 done): by trip the count of its evaluations
  (`C8F6`, from 25 to 2,500), the amplitude figure it is judged on (`C8C4`,
  VCDS 046.3, a 256th a count) at the report and at the trip's end beside
  its limit in driving, 0.45; the converter's modelled temperature (`D0AC`,
  the test wants 352 degC and over) and the seconds the running bit stood
  (`C8FC` bit 7). **These are the ECU's own, no reckoning of the tool's**:
  with them the seconds in the window are only a check.

`series()` is the same as a row of figures for `changecheck.py` (its
`cat_...` keys; `aftercapture.py` runs this tool and `changecheck.py add`
with every capture, 28/12/2026).

Before release 16 nothing here is the ECU's verdict: the tool says when the
converter in the car lets the mixture's swing through, and whether the test
was taking its samples then; the converter's modelled temperature, which
the test also wants over 352 degC, is on no frame there. A capture without
the loop's flag (before `117`) is read as on the loop. Read only.
"""

import argparse
import bisect
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ecuframe  # noqa: E402
import readiness as tests  # noqa: E402
from ecuframe import m59tel  # noqa: E402

WINDOW_S = 4.0
FRONT_LEAST, REAR_LEAST = 40, 12        # samples a window needs of each probe
IDLE = (700, 900, 0, 40)                # rpm from, to; the load (A6) from, to
LOAD = (1500, 4000, 25, 110)
FULL_A6 = 120                           # a window that reaches it is full throttle
FOLLOWS_V, FOLLOWS_OF_FRONT = 0.30, 0.5
QUIET_V = 0.15
RUN = 5                                 # windows on end: 20 s
STOP_S, GAP_S = 180.0, 12.0

#: The ECU's own test (ecu/README.md, *The converter's diagnosis*): the
#: engine speed it wants, and the two curves on the engine speed the load
#: (A6) has to stand between (slots 0x00BC and 0x00BA of the original).
TEST_RPM = (1720, 3200)
TEST_AT = (640, 1200, 1600, 2000, 2520)
TEST_OVER = (40, 40, 36, 36, 40)
TEST_UNDER = (56, 76, 76, 84, 80)
DONE = 0x80                             # `evap_state` (C126) bit 7: reported in this trip
#: 0x6B6's page 10 (release 16 on): the mean's limit in driving (`015E[FC]`), the count the
#: verdict waits for (`0164[FC]`), the model's temperature the test wants, the running bit
OWN_LIMIT, OWN_COUNT, OWN_TEMP_C, OWN_RUNNING = 115, 2500, 352, 0x80
TRIP_GAP_S, TRIP_LEAST_S = 5.0, 120.0
RUNNING_RPM = 400
SAMPLE_GAP_S = 1.5                      # a hole in the load's samples ends a stretch

BITS = tuple(t[0] for t in tests.TESTS)   # each test by its bit (readiness.py)

Window = collections.namedtuple(
    "Window", "t rpm_lo rpm_hi a6_lo a6_hi loop a6_top rear rear_swing front_swing")


def _q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def _swing(xs):
    return _q(xs, 0.95) - _q(xs, 0.05)


def _binned(series):
    out = {}
    for t, v in series:
        out.setdefault(int(t / WINDOW_S), []).append(v)
    return out


def windows(rows, bursts):
    """Every window of `WINDOW_S` with both probes in it, in time."""
    scale = m59tel.SCALE

    def ser(name, scaled=True):
        return [(r.t, scale[name][1](r.fields[name]) if scaled else r.fields[name])
                for r in rows if name in r.fields]

    rear, front = _binned(ser("rear")), _binned(ser("front"))
    load, loop = _binned(ser("load", False)), _binned(ser("loop", False))
    rpm = _binned(bursts)
    out = []
    for k in sorted(rear):
        a, b, n, l = rear[k], front.get(k, ()), rpm.get(k), load.get(k)
        if len(a) < REAR_LEAST or len(b) < FRONT_LEAST or not n or not l:
            continue
        out.append(Window(k * WINDOW_S, min(n), max(n), min(l), max(l),
                          all(loop.get(k, (1,))), max(l),
                          sum(a) / len(a), _swing(a), _swing(b)))
    return out


def kind(w):
    """"idle", "load" or None: where a window stands, on the loop."""
    if not w.loop:
        return None
    for name, (r0, r1, a0, a1) in (("idle", IDLE), ("load", LOAD)):
        if r0 <= w.rpm_lo and w.rpm_hi < r1 and a0 <= w.a6_lo and w.a6_hi < a1:
            return name
    return None


def follows(w):
    return w.rear_swing >= FOLLOWS_V and w.rear_swing >= FOLLOWS_OF_FRONT * w.front_swing


def figures(ws, which):
    """(windows, the rear swing's median, the front's, the ratio's, the rear
    probe's mean) over the windows of one kind; None under five."""
    got = [w for w in ws if kind(w) == which]
    if len(got) < 5:
        return None
    ratio = [w.rear_swing / w.front_swing for w in got if w.front_swing > 0.3]
    return (len(got), _q([w.rear_swing for w in got], 0.5),
            _q([w.front_swing for w in got], 0.5),
            _q(ratio, 0.5) if ratio else None,
            sum(w.rear for w in got) / len(got))


def _first_run(ws, test):
    """The first of `RUN` windows on end, each next to the last, that pass."""
    run = []
    for w in ws:
        if test(w) and (not run or w.t - run[-1].t <= WINDOW_S):
            run.append(w)
        elif test(w):
            run = [w]
        else:
            run = []
        if len(run) == RUN:
            return run[0]
    return None


def stops(ws):
    """[(t0, t1, out_at, share)]: every idle of `STOP_S` and more -- runs of
    idle windows no more than `GAP_S` apart; `out_at` the second the rear
    probe began to follow the front, None where it never did; `share` how
    much of the idle's windows from there on followed."""
    runs, cur = [], []
    for w in ws:
        if kind(w) != "idle":
            continue
        if cur and w.t - cur[-1].t > GAP_S + WINDOW_S:
            runs.append(cur)
            cur = []
        cur.append(w)
    if cur:
        runs.append(cur)
    out = []
    for run in runs:
        t0, t1 = run[0].t, run[-1].t + WINDOW_S
        if t1 - t0 < STOP_S:
            continue
        first = _first_run(run, follows)
        if first is None:
            out.append((t0, t1, None, 0.0))
            continue
        after = [w for w in run if w.t >= first.t]
        out.append((t0, t1, first.t, sum(map(follows, after)) / len(after)))
    return out


def back(ws, t1, until):
    """After an idle ended at `t1`: (seconds until the rear probe stood
    quiet on the loop for `RUN` windows on end, what came first) -- the
    seconds None where "full throttle" or "the next idle" or "the capture's
    end" came before it, the second of which is then given instead."""
    after = [w for w in ws if t1 <= w.t < until]
    quiet = _first_run([w for w in after if w.loop],
                       lambda w: w.rear_swing < QUIET_V)
    full = next((w for w in after if w.a6_top >= FULL_A6), None)
    if quiet and (full is None or quiet.t < full.t):
        return quiet.t - t1, None
    if full:
        return None, ("full throttle", full.t)
    return None, ("the next idle" if after and until < float("inf") else
                  "the capture's end", after[-1].t + WINDOW_S if after else t1)


def readiness(second):
    """[(t, byte)] at the first frame that carries it and at each change
    (`readiness.changes()`)."""
    return tests.changes(second)


def _curve(values, rpm):
    if rpm <= TEST_AT[0]:
        return values[0]
    for a, b, x, y in zip(TEST_AT, TEST_AT[1:], values, values[1:]):
        if rpm <= b:
            return x + (y - x) * (rpm - a) / (b - a)
    return values[-1]


def in_test(rpm, a6):
    """Whether the ECU's test would take a sample at this engine speed and
    load (the loop, the modelled temperature and the steadiness apart)."""
    return (TEST_RPM[0] <= rpm < TEST_RPM[1]
            and _curve(TEST_OVER, rpm) < a6 < _curve(TEST_UNDER, rpm))


def trips(bursts):
    """[(t0, t1)]: the engine running, `TRIP_LEAST_S` and more."""
    out = []
    for t, n in bursts:
        if n <= RUNNING_RPM:
            continue
        if out and t - out[-1][1] <= TRIP_GAP_S:
            out[-1][1] = t
        else:
            out.append([t, t])
    return [(a, b) for a, b in out if b - a >= TRIP_LEAST_S]


def reported(cells, t0, t1):
    """What the test states' byte says of the trip t0..t1: ("done", t) --
    bit 7 set at t --, ("before", None) -- set from the trip's first frame,
    the capture begun after it --, ("open", None), or (None, None) on a
    capture that does not carry the byte."""
    got = [(r.t, r.fields["evap_state"]) for r in cells
           if "evap_state" in r.fields and t0 - 1 <= r.t <= t1 + 1]
    if not got:
        return None, None
    if got[0][1] & DONE:
        return "before", None
    at = next((t for t, v in got if v & DONE), None)
    return ("done", at) if at is not None else ("open", None)


def temp_c(raw):
    """The converter's modelled temperature (`D0AC`), degC."""
    return 4 * raw - 48


def own(second, t0, t1, at=None):
    """The test's own figures of the trip t0..t1 from 0x6B6's page 10
    (release 16 on): {"count": (first, last), "mean": the amplitude figure
    at the trip's end, "at": (count, mean) at the report `at` or None,
    "temp": (least, most) degC, "hot": the seconds the model stood at
    `OWN_TEMP_C` and over, "running": the seconds the running bit stood,
    "limit"}; None where the capture has no such page in the trip."""
    got = [(r.t, r.fields) for r in second or () if "cat_count" in r.fields and t0 - 1 <= r.t <= t1 + 1]
    if len(got) < 2:
        return None
    lasting = lambda test: sum(b[0] - a[0] for a, b in zip(got, got[1:])  # noqa: E731
                               if test(a[1]) and b[0] - a[0] < 5.0)
    then = next((f for t, f in got if at is not None and t >= at), None)
    temps = [temp_c(f["cat_temp"]) for _, f in got]
    return {"count": (got[0][1]["cat_count"], got[-1][1]["cat_count"]),
            "mean": got[-1][1]["cat_mean"] / 256,
            "at": None if then is None else (then["cat_count"], then["cat_mean"] / 256),
            "temp": (min(temps), max(temps)),
            "hot": lasting(lambda f: temp_c(f["cat_temp"]) >= OWN_TEMP_C),
            "running": lasting(lambda f: f["cat_state"] & OWN_RUNNING),
            "limit": OWN_LIMIT / 256}


def own_words(o):
    """`own()`'s figures in a line."""
    said = (f"the test's own figures: the count {o['count'][0]:,} to {o['count'][1]:,} of {OWN_COUNT:,}, "
            f"running for {o['running']:.0f} s; ")
    if o["at"] is not None:
        said += (f"at its report the amplitude figure {o['at'][1]:.2f} of the limit's {o['limit']:.2f}"
                 + (" -- OVER IT" if o["at"][1] > o["limit"] else "") + ", ")
    return said + (f"{o['mean']:.2f} at the trip's end; the converter's modelled temperature "
                   f"{o['temp'][0]:.0f} to {o['temp'][1]:.0f} degC, {OWN_TEMP_C} and over for {o['hot']:.0f} s")


def test_stretches(cells, bursts):
    """[(t0, t1)]: every stretch inside the test's window on the loop."""
    at = [t for t, _ in bursts]
    out, loop = [], 1
    load = None
    for r in cells:
        if "loop" in r.fields:
            loop = r.fields["loop"]
        if "load" not in r.fields:
            continue
        if load is not None and load[2] and r.t - load[0] < SAMPLE_GAP_S:
            if out and load[0] - out[-1][1] < 1e-6:
                out[-1][1] = r.t
            else:
                out.append([load[0], r.t])
        if not at:
            break
        i = min(bisect.bisect_left(at, r.t), len(at) - 1)
        load = (r.t, r.fields["load"], bool(loop) and in_test(bursts[i][1], r.fields["load"]))
    return [(a, b) for a, b in out]


def pieces(stretches, rear, front):
    """[(t, the rear probe's swing, the front's)]: the stretches cut into
    pieces of `WINDOW_S`, each with enough of both probes in it."""
    rt, ft = [t for t, _ in rear], [t for t, _ in front]
    out = []
    for a, b in stretches:
        k = 0
        while a + (k + 1) * WINDOW_S <= b:
            x, y = a + k * WINDOW_S, a + (k + 1) * WINDOW_S
            r = [v for _, v in rear[bisect.bisect_left(rt, x):bisect.bisect_left(rt, y)]]
            f = [v for _, v in front[bisect.bisect_left(ft, x):bisect.bisect_left(ft, y)]]
            if len(r) >= REAR_LEAST and len(f) >= FRONT_LEAST:
                out.append((x, _swing(r), _swing(f)))
            k += 1
    return out


def the_test(rows, second, bursts, idles):
    """One entry a trip: {"trip": (t0, t1), "state", "at", "seconds" -- in
    the window to the report or the trip's end --, "parts": [(label,
    seconds, [pieces])]}, the parts cut at the trip's idles of `STOP_S` and
    more; [] on a capture without the byte."""
    cells = sorted(list(rows) + list(second or ()), key=lambda r: r.t)
    scale = m59tel.SCALE
    rear = [(r.t, scale["rear"][1](r.fields["rear"])) for r in cells if "rear" in r.fields]
    front = [(r.t, scale["front"][1](r.fields["front"])) for r in cells if "front" in r.fields]
    stretches = test_stretches(cells, bursts)
    out = []
    for t0, t1 in trips(bursts):
        state, at = reported(cells, t0, t1)
        if state is None:
            continue
        end = at if at is not None else t1
        mine = [(max(a, t0), min(b, end)) for a, b in stretches if a < end and b > t0]
        cuts = [(a, b) for a, b, _, _ in idles if t0 <= b and a < end]
        edges = [t0] + [x for a, b in cuts for x in (a, b)] + [end]
        parts = []
        for i in range(0, len(edges), 2):
            a, b = edges[i], edges[i + 1]
            here = [(max(x, a), min(y, b)) for x, y in mine if x < b and y > a]
            label = ("before the trip's first long idle" if i == 0 and cuts else
                     "the whole of it" if i == 0 else
                     f"behind the idle of {(cuts[i // 2 - 1][1] - cuts[i // 2 - 1][0]) / 60:.0f} min "
                     f"that ended at {cuts[i // 2 - 1][1]:.0f} s")
            parts.append((label, sum(y - x for x, y in here), pieces(here, rear, front)))
        out.append({"trip": (t0, t1), "state": state, "at": at,
                    "seconds": sum(y - x for x, y in mine), "parts": parts,
                    "own": own(second, t0, t1, at)})
    return out


#: The first minutes of a long idle `series()` reads for the rear probe's
#: following: a fixed stretch, so that a longer idle does not read worse.
IDLE_FIRST_S = 600.0


def series(rows, bursts, second):
    """What a capture gives `changecheck.py`'s rows (`cat_...`), so that a
    converter going is a trend before the ECU says so; a key left out where
    the capture cannot give it.

    * `load_v`, `load_of`: the rear probe's swing at a part load, V, and
      over the front's (`figures()`);
    * `idle10`: of the first `IDLE_FIRST_S` of every idle of `STOP_S` and
      more, the share of the windows in which the rear probe follows the
      front, per cent; `out_min`: the minutes into such an idle at which it
      began to, the earliest of the capture's (none where it never did).
      **Only an idle the capture's own driving came to is in them** -- one
      with a window at a part load before it: a stand begun before the
      capture (`112` to `114`, half an hour into one), a start in the
      middle of an evening's idling (`108`) or a cold start's idle (`96`:
      the rear probe not yet answering) says nothing of how long a lit
      converter holds;
    * `back_s`: driven off such an idle that ended so, the seconds until
      the rear probe stood quiet again, the longest of those the drive let
      be seen;
    * `test_min`, `test_s`: the ECU's own test as it reported, in the first
      trip in which it did -- the minutes into the trip, and the seconds
      the engine had had in the test's window by then;
    * `test_v`, `test_follow`: the rear probe inside that window, to the
      report or the trip's end, every trip's pieces of `WINDOW_S` together:
      its swing's median, V, and the share of the pieces with `FOLLOWS_V`
      and more, per cent."""
    out = {}
    ws = windows(rows, bursts)
    if not ws:
        return out
    f = figures(ws, "load")
    if f is not None:
        out["load_v"] = f[1]
        if f[3] is not None:
            out["load_of"] = f[3]
    found = stops(ws)
    driven = min((w.t for w in ws if kind(w) == "load"), default=None)
    whole = [s for s in found if driven is not None and driven < s[0]]
    first = [w for t0, t1, _, _ in whole for w in ws
             if t0 <= w.t < min(t1, t0 + IDLE_FIRST_S) and kind(w) == "idle"]
    if first:
        out["idle10"] = 100.0 * sum(map(follows, first)) / len(first)
    went = [(at - t0) / 60.0 for t0, _, at, _ in whole if at is not None]
    if went:
        out["out_min"] = min(went)
    quiet = []
    for i, (t0, t1, at, _) in enumerate(found):
        last = [w for w in ws if t1 - RUN * WINDOW_S <= w.t < t1 and kind(w) == "idle"]
        if (found[i] not in whole or at is None or not last
                or sum(map(follows, last)) * 2 < len(last)):
            continue
        seconds, _ = back(ws, t1, found[i + 1][0] if i + 1 < len(found) else float("inf"))
        if seconds is not None:
            quiet.append(seconds)
    if quiet:
        out["back_s"] = max(quiet)
    tested = the_test(rows, second, bursts, found)
    done = next((e for e in tested if e["state"] == "done"), None)
    if done is not None:
        out["test_min"] = (done["at"] - done["trip"][0]) / 60.0
        out["test_s"] = done["seconds"]
    swing = [r for e in tested if e["state"] != "before"
             for _, _, got in e["parts"] for _, r, _ in got]
    if len(swing) >= 5:
        out["test_v"] = _q(swing, 0.5)
        out["test_follow"] = 100.0 * sum(r >= FOLLOWS_V for r in swing) / len(swing)
    return out


def _test_line(e):
    t0, t1 = e["trip"]
    if e["state"] == "before":
        return "reported before the capture's first frame of it"
    if e["state"] == "done":
        return (f"reported at {e['at']:.0f} s, {(e['at'] - t0) / 60:.1f} min in, "
                f"{e['seconds']:.0f} s in its window by then")
    return f"NOT reported; {e['seconds']:.0f} s in its window"


def now(path, out=sys.stdout):
    """One line of the trip that is running, for the car."""
    rows, bursts, second = ecuframe.read_both(path)
    found = the_test(rows, second, bursts, ())
    name = os.path.basename(path)
    if not found:
        print(f"{name}: the converter's test not carried, or no trip of "
              f"{TRIP_LEAST_S:.0f} s yet", file=out)
        return
    o = found[-1].get("own")
    print(f"{name}: the converter's test {_test_line(found[-1])}"
          + ("" if o is None else f"; the ECU's own count {o['count'][1]:,} of {OWN_COUNT:,}, the amplitude "
             f"figure {o['mean']:.2f} (limit {o['limit']:.2f}), the model's temperature {o['temp'][1]:.0f} degC")
          + ("" if found[-1]["state"] != "open" else
             " -- a long idle waits for it"), file=out)


def report(path, out=sys.stdout):
    rows, bursts, second = ecuframe.read_both(path)
    name = os.path.basename(path)
    ready = readiness(second)
    if not ready:
        print(f"{name}: readiness not carried", file=out)
    else:
        closed = [f"{BITS[b]} at {t:.0f} s" for t, b, shut in tests.closings(ready) if shut]
        still = [BITS[b] for b in tests.left(ready[-1][1])]
        print(f"{name}: readiness {ready[0][1]:02X} at the start; closed: "
              f"{', '.join(closed) or 'none'}; open at the end: "
              f"{', '.join(still) or 'none'}", file=out)
    ws = windows(rows, bursts)
    if not ws:
        print("  no window with both probes in it", file=out)
        return
    for label, which in (("at an idle", "idle"), ("at a part load", "load")):
        f = figures(ws, which)
        if f is None:
            print(f"  {label:15s} under five windows", file=out)
            continue
        n, rear, front, ratio, mean = f
        print(f"  {label:15s} {n:4d} windows: the rear probe's swing {rear:.3f} V, "
              f"the front's {front:.3f} V"
              + (f", {ratio:.2f} of it" if ratio is not None else "")
              + f"; the rear probe's mean {mean:.3f} V", file=out)
    found = stops(ws)
    if found:
        print(f"  idles of {STOP_S / 60:.0f} min and more:", file=out)
    for i, (t0, t1, at, share) in enumerate(found):
        line = f"    {t0:6.0f}-{t1:6.0f} s  {(t1 - t0) / 60:4.1f} min  "
        if at is None:
            print(line + "the rear probe quiet throughout", file=out)
            continue
        print(line + f"the rear probe follows the front from {(at - t0) / 60:.1f} min in "
              f"({100 * share:.0f} % of the windows from there)", file=out)
        last = [w for w in ws if t1 - 5 * WINDOW_S <= w.t < t1 and kind(w) == "idle"]
        if not last or sum(map(follows, last)) * 2 < len(last):
            continue
        until = found[i + 1][0] if i + 1 < len(found) else float("inf")
        seconds, first = back(ws, t1, until)
        if seconds is not None:
            print(f"           driven off: quiet again after {seconds:.0f} s", file=out)
        elif first[1] - t1 < RUN * WINDOW_S:
            print(f"           {first[0]} follows at once", file=out)
        else:
            print(f"           driven off: not quiet before {first[0]} at {first[1]:.0f} s "
                  f"({first[1] - t1:.0f} s on)", file=out)
    tested = the_test(rows, second, bursts, found)
    if tested:
        print("  the ECU's own test, trip by trip (its window: "
              f"{TEST_RPM[0]:,}-{TEST_RPM[1]:,} rpm at a middle load, on the loop):", file=out)
    for e in tested:
        t0, t1 = e["trip"]
        print(f"    {t0:6.0f}-{t1:6.0f} s  {_test_line(e)}", file=out)
        if e.get("own"):
            print(f"           {own_words(e['own'])}", file=out)
        if e["state"] == "before":
            continue
        for label, seconds, got in e["parts"]:
            if seconds < 1:
                continue
            line = f"           {label}: {seconds:.0f} s in the window"
            if got:
                swing = [r for _, r, _ in got]
                line += (f"; in {len(got)} pieces of {WINDOW_S:.0f} s the rear probe's swing "
                         f"{_q(swing, 0.5):.2f} V (the front's "
                         f"{_q([f for _, _, f in got], 0.5):.2f} V), {FOLLOWS_V:.2f} V and "
                         f"more in {100 * sum(r >= FOLLOWS_V for r in swing) / len(got):.0f} %")
            print(line, file=out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("capture", nargs="+")
    p.add_argument("--now", action="store_true",
                   help="one line: whether the converter's test has reported in the "
                        "trip that is running (a capture still being written too)")
    args = p.parse_args(argv)
    for path in args.capture:
        (now if args.now else report)(path)


if __name__ == "__main__":
    main()
