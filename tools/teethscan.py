#!/usr/bin/env python3
"""A relative compression from the overrun's fuel cut: the crank's teeth by cylinder.

With the fuel cut nothing burns. Into its compression's dead centre a cylinder
slows the crank, behind it the air it squeezed gives most of that back; one that
loses charge past a valve or its rings gives back less, and leaves the dead
centre slower than its partner does. An image from release 19 on reads that from
the ECU's own tooth times (`ecu/README.md`, *The crank's teeth on the fuel cut*):
for every segment on the cut at 1,280 to 2,559 rpm the time of the 54 degCA
from 18 behind the dead centre less the 54 up to 18 before it, added up by
cylinder and sent on 0x6B6's page 12, one pair of cylinders a frame. The ECU
reads none before the cut has stood 0.3 s, nor at any other time: it adds
only while its own flag of the cut stands (the fuel comes back at some
1,320 rpm warm).

    python tools/teethscan.py CAPTURE... [--each]

**Only 3 against 2 and 1 against 4**: each pair passes its dead centres on the
same teeth a revolution apart, so the wheel's own error and the gap leave their
difference whole. One pair against the other is the wheel's two halves and is
not read. The fall of the speed through an overrun is in both of a pair alike:
their sums are read from the same frame.

    the figure    the first of the pair less the second, the mean of a segment: us, and as rpm of
                  the engine's speed (the time lost behind the dead centre over the nine teeth'
                  own, times the speed) -- `lab/compress.py`'s net figure, on four stamps a
                  segment where that has thirty (`compress.py ecu`: some four fifths of its
                  reach at 1,600 rpm)
    its error     from the frames' own scatter, each weighed by its segments
    the verdict   a cylinder is called the weaker only where the figure stands five errors off
                  nought and keeps its sign in each third of the capture's frames; under
                  `ENOUGH` segments a cylinder it is NOT ENOUGH YET. **NO DIFFERENCE RESOLVED
                  rules out only what five errors would have shown** (the audit's A035.4: a
                  cylinder two bars down gave none at 348 segments from 2,500 to 1,900 rpm in
                  `lab/compress.py`'s model), and is printed with that size and the speeds read

What it wants is overrun in gear with the pedal let go, from some 2,500 rpm down
to where the fuel comes back, the engine warm: `lab/compress.py ecu` has a
cylinder a bar down found in about a minute of it at 1,600 rpm, and one two
bars down in some twenty seconds.
Reads a capture still being written; sends nothing.
"""

import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ecu"))
import ecuframe  # noqa: E402
import m59bus    # noqa: E402

PAIRS = m59bus.TEETH_PAIRS           # (1, 4), (3, 2): the page's two pairs, the first named first
LOW, HIGH = 1280, 2560               # rpm: where the ECU adds (`m59tel.TE_LOW`, `TE_HIGH`)
BANDS = ((1280, 1600), (1600, 2000), (2000, 2560))
TEETH = 9                            # a side of the dead centre (`m59tel.TEETH_SIDE`)
GAP = 6.0                            # s between two frames of a pair, the most read as one step
MOST = 63                            # segments a cylinder in one step: each figure is under 512 us, the sum a signed word
ENOUGH = 300                         # segments a cylinder before a verdict
ERRORS = 5.0
OVERRUN_GAP, OVERRUN_LEAST = 3.0, 40    # s without a step ends an overrun; the segments one is judged on


def _signed(v):
    return (v + 0x8000 & 0xFFFF) - 0x8000


class Track:
    """The page's frames as they come, for a capture read whole and for the
    live page alike: `speed()` every engine speed heard, `frame()` every
    field set of 0x6B6; `rows` every step from one frame of a pair to the
    next in which both of its cylinders gained segments -- (t, pair, the
    segments of the first and of the second, each one's mean figure a
    segment in us, the engine speed)."""

    def __init__(self):
        self.rows, self.last, self.speeds = [], {}, []
        self.frames, self.cut, self.at, self.dropped = 0, None, None, 0

    def speed(self, t, rpm):
        self.speeds.append((t, rpm))
        if len(self.speeds) > 4096:                       # some forty seconds of them
            del self.speeds[:2048]

    def frame(self, t, f):
        if "teeth_pair" not in f:
            return
        self.frames, self.cut, self.at = self.frames + 1, bool(f.get("teeth_cut")), t
        p = f["teeth_pair"]
        now = (t, f["teeth_first"], f["teeth_second"], f["teeth_first_n"], f["teeth_second_n"])
        was, self.last[p] = self.last.get(p), now
        if was is None or not 0 < now[0] - was[0] <= GAP:
            return
        na, nb = (now[3] - was[3]) & 0xFF, (now[4] - was[4]) & 0xFF
        if not na or not nb:
            return
        heard = [v for at, v in self.speeds if was[0] <= at <= now[0]]
        speeds = [v for v in heard if LOW <= v < HIGH]
        if not speeds:
            return
        # a step is read only where it can be one (the audit's A035.6): no more segments than the engine
        # turned in it -- a count that fell back to nought reads as 176 otherwise --, and no more than
        # `MOST` of them, past which the sums' difference, a signed word, could be another turn of it
        if max(na, nb) > min(MOST, (now[0] - was[0]) * max(heard) / 120.0 + 2):
            self.dropped += 1
            return
        self.rows.append((now[0], p, na, nb, _signed(now[1] - was[1]) / na, _signed(now[2] - was[2]) / nb,
                          sum(speeds) / len(speeds)))

    def read(self):
        """What a page shows of it: for each pair its two cylinders, the
        figure (us and rpm), its error, the segments and the verdict."""
        out = []
        for p, (a, b) in enumerate(PAIRS):
            fig = figure([r for r in self.rows if r[1] == p])
            out.append({"first": a, "second": b, "us": fig and round(fig[0], 2), "rpm": fig and round(fig[1], 3),
                        "err": fig and fig[2] is not None and round(fig[2], 3) or None,
                        "n": [fig[4], fig[5]] if fig else [0, 0], "verdict": judge(fig)})
        return out


def steps(second, bursts, track=None):
    """Every step of a capture read whole (`Track.rows`)."""
    track, k = track or Track(), 0
    for r in second:
        while k < len(bursts) and bursts[k][0] <= r.t:
            track.speed(*bursts[k][:2])
            k += 1
        track.frame(r.t, r.fields)
    return track.rows


def as_rpm(us, rpm):
    """A figure of a segment, us, as rpm of the engine's speed."""
    return us * rpm * rpm / (TEETH * 1e6)


def figure(rows):
    """(mean us, mean rpm, its error, the thirds' means in rpm, the segments
    of the first and of the second) of a pair's steps, or None for none."""
    if not rows:
        return None
    w = [min(r[2], r[3]) for r in rows]
    v = [as_rpm(r[4] - r[5], r[6]) for r in rows]
    total = sum(w)
    mean = sum(a * b for a, b in zip(w, v)) / total
    us = sum(a * (r[4] - r[5]) for a, r in zip(w, rows)) / total
    err = None
    if len(rows) >= 6:
        var = sum(a * (b - mean) ** 2 for a, b in zip(w, v)) / total
        err = math.sqrt(var / (len(rows) - 1))
    n = len(rows)
    thirds = []
    for i in range(3):
        part = range(i * n // 3, (i + 1) * n // 3)
        ws = sum(w[k] for k in part)
        thirds.append(sum(w[k] * v[k] for k in part) / ws if ws else None)
    return us, mean, err, thirds, sum(r[2] for r in rows), sum(r[3] for r in rows)


def by_overrun(rows):
    """Whether a pair's figure stands still: (the overruns with `OVERRUN_LEAST`
    segments and more, chi2 of their figures about the capture's own, a
    segment's scatter in rpm) or None under three of them -- what the engine
    speed's bands make of the figure taken out first. About as large as the
    number of overruns: one figure all through; three times it: a charge
    lost in some of them and not in others."""
    if len(rows) < 6:
        return None
    base = {band: figure([r for r in rows if band[0] <= r[6] < band[1]]) for band in BANDS}
    off = []
    for r in rows:
        own = next((base[b] for b in BANDS if b[0] <= r[6] < b[1]), None)
        off.append((r[0], min(r[2], r[3]), as_rpm(r[4] - r[5], r[6]) - (own[1] if own else 0.0)))
    free = len(off) - sum(1 for v in base.values() if v)
    if free < 3:
        return None
    var = sum(w * d * d for _, w, d in off) / free               # a segment's
    runs = [[off[0]]]
    for a, b in zip(off, off[1:]):
        if b[0] - a[0] > OVERRUN_GAP:
            runs.append([])
        runs[-1].append(b)
    chi2, n = 0.0, 0
    for run in runs:
        w = sum(x[1] for x in run)
        if w >= OVERRUN_LEAST and var > 0:
            chi2 += (sum(x[1] * x[2] for x in run) / w) ** 2 * w / var
            n += 1
    return (n, chi2, math.sqrt(var)) if n >= 3 else None


def judge(fig):
    """'first', 'second' (the weaker of the pair), 'none' or 'not enough'."""
    if not fig or fig[2] is None or min(fig[4], fig[5]) < ENOUGH:
        return "not enough"
    us, mean, err, thirds = fig[:4]
    # the sign kept in each third: one that stands at nought has no sign, for either cylinder (A035.6)
    if err <= 0 or abs(mean) < ERRORS * err or any(x is None or x * mean <= 0 for x in thirds):
        return "none"
    return "first" if mean > 0 else "second"


def report(path, out=sys.stdout, each=False):
    """Prints the capture's reading; True where it has the page."""
    _, bursts, second = ecuframe.read_both(path)
    track = Track()
    got, dropped = steps(second, bursts, track), track.dropped
    frames = sum(1 for r in second if "teeth_pair" in r.fields)
    print(f"{os.path.basename(path)}: the crank's teeth on the overrun's fuel cut (0x6B6's page 12, "
          f"{frames} frames)", file=out)
    if not frames:
        print("  no such page: an image before release 19", file=out)
        return False
    if not got:
        print("  no segment added: no overrun with the fuel cut at 1,280 to 2,559 rpm", file=out)
        return True
    for p, (a, b) in enumerate(PAIRS):
        rows = [r for r in got if r[1] == p]
        fig = figure(rows)
        if not fig:
            print(f"  cylinder {a} less {b}: no segments", file=out)
            continue
        us, mean, err, thirds, na, nb = fig
        seconds = (na + nb) / 2 * 120 / (sum(r[6] for r in rows) / len(rows))
        print(f"  cylinder {a} less {b}: {us:+.2f} us a segment, {mean:+.3f} rpm"
              + (f" +- {err:.3f}" if err is not None else "")
              + f"  ({na} and {nb} segments, some {seconds:.0f} s of the cut; thirds "
              + " / ".join("--" if x is None else f"{x:+.2f}" for x in thirds) + ")", file=out)
        for lo, hi in BANDS:
            part = figure([r for r in rows if lo <= r[6] < hi])
            if part:
                print(f"      {lo:,}-{hi - 1:,} rpm: {part[0]:+.2f} us, {part[1]:+.3f} rpm"
                      + (f" +- {part[2]:.3f}" if part[2] is not None else "")
                      + f"  ({part[4]} and {part[5]} segments)", file=out)
        still = by_overrun(rows)
        if still:
            print(f"      overrun by overrun: chi2 {still[1]:.0f} of {still[0]}, a segment's scatter {still[2]:.2f} rpm "
                  + ("-- NOT THE SAME IN EACH" if still[1] > still[0] + 4 * math.sqrt(2 * still[0])
                     else "-- the same in each"), file=out)
        verdict = judge(fig)
        print("      " + {
            "not enough": f"NOT ENOUGH YET: {ENOUGH} segments a cylinder are wanted",
            "none": (f"NO DIFFERENCE RESOLVED: under {ERRORS:.0f} errors off nought, or the sign not kept -- "
                     + (f"one under {ERRORS * err:.2f} rpm is not ruled out" if err else "no error yet")
                     + f", at {min(r[6] for r in rows):,.0f}-{max(r[6] for r in rows):,.0f} rpm"),
            "first": f"CYLINDER {a} GIVES BACK LESS than {b}: it leaves its dead centre slower",
            "second": f"CYLINDER {b} GIVES BACK LESS than {a}: it leaves its dead centre slower"}[verdict]
              + (" (the two unlike; of what -- a valve, the rings, the charge -- it does not say)"
                 if verdict in ("first", "second") else ""), file=out)
        if each:
            for r in rows:
                print(f"        {r[0]:8.1f} s  {r[6]:5.0f} rpm  {r[2]:3d} and {r[3]:3d} segments  "
                      f"{r[4]:+8.2f} and {r[5]:+8.2f} us", file=out)
    if dropped:
        print(f"  {dropped} steps not read: more segments than the engine turned or than {MOST} a cylinder "
              "(pages lost, or the counts begun anew)", file=out)
    print("  (one pair against the other is not read: that is the wheel's two halves)", file=out)
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", nargs="+")
    ap.add_argument("--each", action="store_true", help="every step between two frames of a pair")
    a = ap.parse_args(argv)
    for path in a.capture:
        report(path, each=a.each)
    return 0


if __name__ == "__main__":
    sys.exit(main())
