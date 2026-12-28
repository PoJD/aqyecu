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

Nothing here is the ECU's verdict: the tool says when the converter in the
car lets the mixture's swing through, which is what the test would then be
measuring. Read only.
"""

import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ecuframe  # noqa: E402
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

BITS = ("the converter's", "the heated converter's", "the tank's venting's",
        "the secondary air's", "the A/C's", "the probes'",
        "the probes' heaters'", "the exhaust recirculation's")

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
    """[(t, byte)] at the first frame that carries it and at each change."""
    out = []
    for r in second:
        v = r.fields.get("ready")
        if v is not None and (not out or out[-1][1] != v):
            out.append((r.t, v))
    return out


def report(path, out=sys.stdout):
    rows, bursts, second = ecuframe.read_both(path)
    name = os.path.basename(path)
    ready = readiness(second)
    if not ready:
        print(f"{name}: readiness not carried", file=out)
    else:
        closed = [f"{BITS[b]} at {t:.0f} s" for (t, v), (_, w) in zip(ready[1:], ready)
                  for b in range(8) if w >> b & 1 and not v >> b & 1]
        still = [BITS[b] for b in range(8) if ready[-1][1] >> b & 1]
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


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("capture", nargs="+")
    args = p.parse_args(argv)
    for path in args.capture:
        report(path)


if __name__ == "__main__":
    main()
