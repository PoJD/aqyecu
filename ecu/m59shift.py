#!/usr/bin/env python3
"""An upshift at the desk at every moment of a second: when the ECU takes
the throttle model's load in the air mass meter's place at the lift, and
how long it keeps it (`docs/proposals.md`'s F21, 28/12/2026; README, *An
upshift at every moment*).

    python3 ecu/m59shift.py ORIGINAL [IMAGE...] [--factor reset learnt]
            [--from 6000 --to 4600 --lift 0.4 --moments 100 --jobs 4] [--each]

Read-only, the desk's alone: the images are the owner's and in no
repository, and the desk's side file has to lie beside ORIGINAL
(`desk_extras.json`, or where `M59_DESK_EXTRAS` says), as for the gate.

**The upshift** is the gate's (`preflash.upshift`): full throttle at
`--from` rpm, the plate shut for `--lift` seconds while the engine falls
10 rpm every 10 ms, full throttle again at `--to` for 0.9 s -- the meter
reading the car's own loads (`preflash.FULL`), the throttle body's two
faults of the bare board held off. It is begun at each of `--moments`
moments, 10 ms apart: where the lift falls in the ECU's passes is what
decides.

**What takes the model's load** (read 28/12/2026; the original's code, in
every image). The load every map reads is the model's (`CA9A`, `0x0DF99`)
while `D0CC` bit 1 stands, and in this calibration one thing alone sets
it (`0x18766`): **`C524` bit 4, the air mass meter's own diagnosis**
(`0x1AD9D`-`0x1AECF`, about every 115 ms). That holds the meter's air
(`CD6E`, or its filtered value where that is lower) under a ceiling by
engine speed and throttle angle (the map at `0x096CE`, x 32) and over a
floor; **the first pass that finds it outside sets bit 4 at once**, and
twenty passes inside take it back -- 2.3 s. (A fault is filed only after
twenty passes outside.) The other way to bit 1, a meter collapsing at a
wide throttle (`D0CC` bits 0 and 2), wants a load over `D0CD`, which
stands at 254: never.

**At the desk's lift the plate and the air step in the same 10 ms**, and
a pass of the diagnosis that falls where the plate is already read shut
and the air not yet finds the full-throttle air over a shut plate's
ceiling: the model's load for the 2.3 s behind it, the reopening in them.
The window is some 2 ms of the diagnosis's 115.

**How far the model's load then stands under the meter's** is the
altitude factor's (`--factor`). The model is its map x the intake air's
term x the factor `C00C`, which the ECU learns at a part throttle (25-80
deg, 2,120-4,000 rpm) until model and meter agree there:

- `reset`: `C00D` 115 (0.898), what every write and every loss of the
  kept RAM leaves -- the desk's to 28/12/2026, which held the learnt
  factor in the cap's copy (`C00F`) alone; the car's for the first three
  to eleven minutes of the drive behind a write;
- `learnt`: `C00D` 124 (0.97), where the car's stands once learnt (122 to
  128 at the end of every drive of `94`-`146`, the median 125) -- **the
  desk's meter and model brought together as the car's are**;
- a number: `C00D` itself.

By image and factor: the gap at `--to` (the meter's load less the
model's), the moments at which the model's load stood in the meter's
place at the end of the 0.9 s -- by the guard's own bit, `D0CC` bit 1 --,
the load then, how long behind them it stayed, and the longest the load
stood cut to an old cap (the gate's own figure); and, said only where
there is one, a moment that ended with the guard clear and the load under
the others'. `--each`: every such moment, with which side of the diagnosis
found it. The original stands first: an image is judged beside it."""
from __future__ import annotations

import argparse
import os
import sys
from collections import namedtuple
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59ecu  # noqa: E402
import preflash as p  # noqa: E402

GUARD, MODEL = 0xD0CC, 0xCA98                     # bit 1: the model's load in the meter's place; the model's load, a word
METER = 0xC524                                    # the meter's diagnosis: bit 4 its verdict, bit 1 too low, bit 2 too high
FACTOR, CAP_FACTOR = 0xC00D, 0xC00F               # the altitude factor's high byte, and the cap's copy of it
FAULTS = (0xC0F4, 0x48)                           # the bare board's two (P1579, P1565), held off
FACTORS = {"reset": 115, "learnt": 124}
AFTER_S = 0.9                                     # full throttle behind the lift, as the gate's
LONG_S = 3.0                                      # and this much more where the guard still has the load

Moment = namedtuple("Moment", "at cut end low took kept stuck why")
Moment.__doc__ = """One upshift: `at` the moment it began, s; `cut` the seconds the load stood on an old cap;
`end` the load (`A6`) at the end of the 0.9 s and `low` its lowest in the last 0.5 s of them; `took` the
seconds behind the reopening the guard had the model's load in; `kept` how long behind the 0.9 s it
still had it (`LONG_S` at the most), `stuck` whether it had it at the end of that; `why` what the meter's
diagnosis had found when the model's load was first seen: "high" (the air over the ceiling for the plate),
"low", "" for neither or never."""


def factor_of(word):
    """`C00D` for "reset", "learnt" or a number."""
    return FACTORS[word] if word in FACTORS else int(word)


def shifts(img, moments, factor=FACTORS["learnt"], rpm_from=6000, rpm_to=4600, lift_s=0.4):
    """([`Moment`] of the upshift begun at each of `moments`, the gap at
    `rpm_to` -- the meter's load less the model's, full throttle held --,
    resets)."""
    e = p.engine(img, 1000)
    e.hold(CAP_FACTOR, FACTORS["learnt"])           # the cap's: the gate's, 0.97
    e.hold(FACTOR, factor)
    e.hold(FAULTS[0], low=FAULTS[1])

    def at(plate, load, rpm):
        e.analog[p.PLATE], e.load, e.rpm = plate, load, rpm

    def guard():
        return e.m[GUARD] >> 1 & 1
    e.drive(150)
    for r in range(1500, rpm_from + 1, 500):
        at(p.OPEN, p.full(r), r)
        e.run(0.1)
    e.run(1.2)
    was, out = e.save(), []
    at(p.OPEN, p.full(rpm_to), rpm_to)
    e.run(1.0)
    gap = (p.word(e, p.METERED) - p.word(e, MODEL)) / 100
    steps, fall = round(lift_s / 0.01), 10
    for moment in moments:
        e.back(was)
        at(p.OPEN, p.full(rpm_from), rpm_from)
        e.run(moment)
        why = ""

        def seen():
            return why or (guard() and {2: "low", 4: "high"}.get(e.m[METER] & 6, "")) or ""
        for k in range(steps):
            at(p.SHUT, 15, rpm_from - fall * k)
            e.run(0.01)
            why = seen()
        cut = took = 0
        loads = []
        for _ in range(round(AFTER_S / 0.01)):
            at(p.OPEN, p.full(rpm_to), rpm_to)
            e.run(0.01)
            cut += e.m[0xA6] >= p.word(e, p.CAP) / 100 - 1.5
            took += guard()
            why = seen()
            loads.append(e.m[0xA6])
        kept = 0
        while guard() and kept < round(LONG_S / 0.01):
            e.run(0.01)
            kept += 1
        out.append(Moment(moment, cut / 100, loads[-1], min(loads[-50:]), took / 100, kept / 100, bool(guard()), why))
    return out, gap, len(p.own_reset(e))


def _part(job):
    path, extras, moments, kw = job
    os.environ[m59ecu.WHERE] = extras
    with open(path, "rb") as f:
        return shifts(f.read(), moments, **kw)


def study(paths, factors, moments=100, jobs=4, **kw):
    """{(path, factor): ([`Moment`], gap, resets)}, the moments spread
    over `jobs` processes."""
    extras = os.environ[m59ecu.WHERE]
    at = [round(i / moments, 4) for i in range(moments)]
    parts = [at[i::jobs] for i in range(jobs) if at[i::jobs]]
    work = [((path, f), (path, extras, part, dict(kw, factor=f)))
            for path in paths for f in factors for part in parts]
    out = {}
    with ProcessPoolExecutor(jobs) as pool:
        for (key, _), (got, gap, resets) in zip(work, pool.map(_part, [w for _, w in work])):
            was = out.setdefault(key, ([], gap, 0))
            out[key] = (sorted(was[0] + got), gap, was[2] + resets)
    return out


def kept_model(got):
    """The moments whose 0.9 s ended on the model's load, **by the guard's
    own bit**: it still had the load at their end (`kept`, `stuck`). (To
    28/12/2026 by the load at the end, more than 3 under the highest of the
    batch -- a batch that ended on the model's load at every moment had
    none, and with the model near the meter neither had one moment: the
    audit's A027.2.)"""
    return [m for m in got if m.kept > 0 or m.stuck]


def low_end(got):
    """The moments that ended on the meter's load -- the guard clear --
    more than 3 under the highest of those: a load nothing here explains.
    The load's comparison, kept as a second look beside the guard's bit."""
    clear = [m for m in got if not (m.kept > 0 or m.stuck)]
    top = max((m.end for m in clear), default=0)
    return [m for m in clear if m.end < top - 3]


def line(name, factor, got, gap, resets):
    """An image at a factor in a line."""
    taken = kept_model(got)
    stuck = [m for m in taken if m.stuck]
    words = (f"{name:<10s} C00D {factor:3d} ({factor / 128:.2f}), the model {gap:4.1f} under the meter: ")
    if not taken:
        words += f"the model's load in the meter's place at none of {len(got)} moments"
    else:
        words += (f"the model's load in the meter's place at {len(taken)} of {len(got)} moments "
                  f"({', '.join(f'{m.at:.2f}' for m in taken[:12])}{' ...' if len(taken) > 12 else ''} s), "
                  f"the load {min(m.end for m in taken)} for {max(x.end for x in got)} at the end, "
                  + (f"at {len(stuck)} of them still {LONG_S:.0f} s on" if stuck else
                     f"the meter's again within {max(m.kept for m in taken):.2f} s more"))
    low = low_end(got)
    if low:
        words += (f"; THE GUARD CLEAR AND THE LOAD {min(m.end for m in low)} AT THE END at {len(low)} "
                  f"({', '.join(f'{m.at:.2f}' for m in low[:12])} s)")
    words += f"; cut to an old cap {max(m.cut for m in got):.2f} s at the most"
    return words + (f"; RESETS {resets}" if resets else "")


def each(got):
    words = {"high": "the meter's diagnosis: the air over the ceiling for the plate",
             "low": "the meter's diagnosis: the air under its floor", "": "the meter's diagnosis silent"}
    for m in kept_model(got):
        yield (f"    {m.at:.2f} s ({words[m.why]}): the model's load for {m.took:.2f} s of the 0.9, the load "
               f"{m.end} at their end, "
               + (f"still its {LONG_S:.0f} s on" if m.stuck else f"the meter's again {m.kept:.2f} s on"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("original", help="the owner's original image, the desk's side file beside it")
    ap.add_argument("images", nargs="*", help="images to set beside it")
    ap.add_argument("--factor", nargs="+", default=["reset", "learnt"], metavar="F",
                    help="the altitude factor the model is held at: reset (C00D 115), learnt (124) or a number")
    ap.add_argument("--from", dest="rpm_from", type=int, default=6000, metavar="RPM")
    ap.add_argument("--to", dest="rpm_to", type=int, default=4600, metavar="RPM")
    ap.add_argument("--lift", dest="lift_s", type=float, default=0.4, metavar="S")
    ap.add_argument("--moments", type=int, default=100, help="how many, spread over a second (default %(default)s)")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--each", action="store_true", help="every moment that ended on the model's load, and why")
    a = ap.parse_args(argv)
    if not m59ecu.extras(beside=a.original):
        raise SystemExit(f"no {m59ecu.EXTRAS} beside the original, nor where {m59ecu.WHERE} says: the desk's side "
                         "file is the owner's, as the images are (README, *The gate before a write*)")
    factors = [factor_of(f) for f in a.factor]
    paths = [a.original] + a.images
    got = study(paths, factors, a.moments, a.jobs, rpm_from=a.rpm_from, rpm_to=a.rpm_to, lift_s=a.lift_s)
    print(f"an upshift, full throttle at {a.rpm_from:,} rpm, the plate shut {a.lift_s:.2f} s, full throttle at "
          f"{a.rpm_to:,} rpm (the meter's load {p.full(a.rpm_to):.0f} before the ECU's own term), begun at "
          f"{a.moments} moments of a second")
    for f in factors:
        for path in paths:
            name = "original" if path == a.original else os.path.splitext(os.path.basename(path))[0]
            print(line(name, f, *got[path, f]))
            if a.each:
                for words in each(got[path, f][0]):
                    print(words)
    return 0


if __name__ == "__main__":
    sys.exit(main())
