#!/usr/bin/env python3
"""The camshaft's mark on the bus -- which stroke of a standing idle is
cylinder 4's, from the timing of 0x280's frames alone.

Found 17/12/2026 at the owner's question (is anything on the bus that
names the cylinders, now that the strongest stroke no longer does?).
No byte does: every byte of 0x280, 0x288 and 0x480 was set against the
cylinder of the stroke it arrived in, on the stops a cut or VCDS block
202 names, and only engine speed differs by cylinder; nor does any
byte change, nor the fuel counter step, on one cylinder more than on
another. **The frames' own timing does.** The ECU sends 0x280 about
every 10 ms, and once in every 720 degrees of crank it sends late: in
the stroke after the frame that brings cylinder 4's speed, the next two
frames come 0.6 and 0.9 ms later than in the other three strokes, and
the time is given back before cylinder 2's speed arrives. The engine's
own evenness does not enter it: the same stroke is late whichever
cylinder is strong, on the original image, the remap and every image
written since.

What is measured: for every change of 0x280's engine speed (one stroke,
canfuel's docs/firmware/can-decoding.md, *Trap 6*), the time from the
frame that carries the change to the second frame after it (`span`),
left out where it is `LOST_MS` or more (a frame was lost between: the
ECU skips about one in sixteen). The four strokes' mean spans are
compared; the longest is cylinder 4's (`MARK_CYLINDER`), by
`cylscan`'s convention that a stroke is named by the cylinder whose
speed its first frame brings. Named when it stands `NAMED_MS` over the
next (a decision: a tenth of the spread of 512-stroke windows' margins
lies under 0.45 ms and one window in 1,400 was wrong).

Why the ECU does it is *not known* (*reasoned*: work it does once a
camshaft revolution holds its 10 ms task back). It is a property of
this ECU's program, held on every capture from `18` to `87`; an image
that changes the code could move it, which the default report shows as
a disagreement with a cut or with 202.

    python tools/cammark.py FILE...         every standing run: the mark's
                                            cylinders against the run's own
                                            name (a cut, 202, the rule)
    python tools/cammark.py --windows 512 FILE...
                                            how many windows of that many
                                            strokes name the run's cylinders
    python tools/cammark.py --rounds [--shuffled] FILE...
                                            the shape proposed for the
                                            converter (canfuel's
                                            docs/firmware/ideas.md): how many
                                            strokes into a run it is named
"""
from __future__ import annotations

import argparse
import bisect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cylscan  # noqa: E402

#: The stroke whose frames come late is the one opened by this cylinder's
#: speed (measured: 124 standing runs of `18`-`87`, eight of them named by
#: a cut or by 202).
MARK_CYLINDER = 4
#: A span of this many ms or more holds a lost frame and is left out (two
#: frames are about 20 ms; with one lost, about 30).
LOST_MS = 25.0
#: The late stroke has to stand this far over the next for a name (a
#: decision, above).
NAMED_MS = 0.30
#: The frame that carried a stroke's change is looked for this close to
#: the stroke's time (the adapter's clock is whole milliseconds).
SAME_FRAME_MS = 0.6
#: A window or run with fewer spans than this in any slot is not read.
MIN_SPANS = 16


def spans(data, run):
    """[(stroke index, span ms)] for every stroke of `run` whose change
    was seen in a frame of its own and whose span holds no lost frame."""
    ts = data.get("_ts280")
    if ts is None:
        ts = data["_ts280"] = [x[0] * 1000.0 for x in data["e"]]
    out = []
    T = run.T
    for i in range(2, len(T) - 1):
        if run.cut[i]:
            continue
        t = T[i] * 1000.0
        a = bisect.bisect_left(ts, t - SAME_FRAME_MS)
        if a + 2 >= len(ts) or abs(ts[a] - t) > SAME_FRAME_MS:
            continue                    # a held value: no frame of its own
        d = ts[a + 2] - ts[a]
        if d < LOST_MS:
            out.append((i, d))
    return out


def mark(sp):
    """(slot, margin ms, [mean span of each slot]) from `spans()`'s list:
    the stroke index mod 4 whose mean span is the longest and how far it
    stands over the next; (None, 0.0, means) with too few spans."""
    sums, cnt = [0.0] * 4, [0] * 4
    for i, d in sp:
        sums[i % 4] += d
        cnt[i % 4] += 1
    if min(cnt) < MIN_SPANS:
        return None, 0.0, [None] * 4
    means = [s / c for s, c in zip(sums, cnt)]
    order = sorted(range(4), key=lambda q: -means[q])
    return order[0], means[order[0]] - means[order[1]], means


def slot2_of(slot):
    """`Run.slot2` -- the stroke index of cylinder 2, mod 4 -- for a run
    whose late slot is `slot`."""
    return (slot - (2, 1, 3, 4).index(MARK_CYLINDER)) % 4


def how(run):
    if run.by_cut:
        return "cut"
    if run.by_202:
        return "202"
    if not run.named:
        return "none"
    return "windows" if run.by_windows else "rule"


def report(path, out=sys.stdout):
    """One line a standing run; returns (runs read, named by the mark,
    disagreements with the run's own name)."""
    data = cylscan.read(path)
    n = named = wrong = 0
    name = os.path.basename(path)[:2]
    for run in cylscan.idle_runs(data):
        sp = spans(data, run)
        slot, margin, means = mark(sp)
        if slot is None:
            continue
        n += 1
        own = how(run)
        ok = margin >= NAMED_MS
        named += ok
        if own == "none":
            verdict = "names it" if ok else "unnamed"
        elif not ok:
            verdict = "mark not clear"
        elif slot2_of(slot) == run.slot2:
            verdict = "agrees"
        else:
            verdict = "DISAGREES"
            wrong += 1
        by_cyl = [means[(slot2_of(slot) + k) % 4] for k in (1, 2, 3, 0)]
        print(f"{name} {run.T[1]:7.0f}-{run.T[-1]:7.0f} s {len(sp):6d} spans  "
              "span ms cyl 1 3 4 2: "
              + " ".join(f"{m:6.2f}" for m in by_cyl)
              + f"  margin {margin:+.2f}  own name: {own:7s} {verdict}",
              file=out)
    return n, named, wrong


def windows(path, size):
    """(windows read, windows whose mark is clear, of those the ones that
    name the run's own cylinders, the margins) over the runs of `path`
    that have a name of their own."""
    data = cylscan.read(path)
    n = clear = right = 0
    margins = []
    for run in cylscan.idle_runs(data):
        if not run.named:
            continue
        sp = spans(data, run)
        for i0 in range(1, len(run) - size + 1, size):
            a = bisect.bisect_left(sp, (i0, 0.0))
            b = bisect.bisect_left(sp, (i0 + size, 0.0))
            slot, margin, _ = mark(sp[a:b])
            if slot is None:
                continue
            n += 1
            good = slot2_of(slot) == run.slot2
            margins.append(margin if good else -margin)
            if margin >= NAMED_MS:
                clear += 1
                right += good
    return n, clear, right, margins


#: The converter's shape: each slot's first `ROUND_SPANS` spans of a round
#: are summed, the rounds' sums added up, and the run is named when the
#: largest total stands over the next by `ROUND_FLOOR_MS` and by
#: `ROUND_SLOPE_MS` a round (canfuel's docs/firmware/ideas.md, *0x605 named
#: by the camshaft's mark*). The mark is about 56 ms a round and a round's
#: scatter between two slots about 15 (a span's is 1.35 ms); the slope is
#: half the mark and the floor five times the scatter, so that a bus with
#: no mark is not named by chance: with a floor of 40 ms alone a third of
#: the runs whose spans were put on random slots got a name
#: (with these, none of 358: `--rounds --shuffled`).
#: A run not named in `ROUND_LIMIT` rounds starts its totals again.
ROUND_SPANS = 64
ROUND_FLOOR_MS = 80.0
ROUND_SLOPE_MS = 28.0
ROUND_LIMIT = 32


def rounds(sp):
    """(slot, strokes from the first span to the name) by the converter's
    rounds over `spans()`'s list; (None, None) where no name comes."""
    total = [0.0] * 4
    part, cnt = [0.0] * 4, [0] * 4
    done = 0
    for i, d in sp:
        q = i % 4
        if cnt[q] < ROUND_SPANS:
            part[q] += d
            cnt[q] += 1
        if min(cnt) == ROUND_SPANS:
            done += 1
            total = [a + b for a, b in zip(total, part)]
            part, cnt = [0.0] * 4, [0] * 4
            order = sorted(range(4), key=lambda s: -total[s])
            if (total[order[0]] - total[order[1]]
                    >= max(ROUND_FLOOR_MS, ROUND_SLOPE_MS * done)):
                return order[0], i - sp[0][0]
            if done >= ROUND_LIMIT:
                total, done = [0.0] * 4, 0
    return None, None


def report_rounds(paths, shuffled=False, out=sys.stdout):
    """The converter's rounds over every standing run; `shuffled`: each
    span put on a random slot first, a bus with no mark -- every name is
    then a false one."""
    import random
    rnd = random.Random(1)
    n = named = wrong = 0
    took = []
    for path in paths:
        data = cylscan.read(path)
        for run in cylscan.idle_runs(data):
            sp = spans(data, run)
            whole, _, _ = mark(sp)
            if whole is None:
                continue
            n += 1
            if shuffled:
                sp = [(i - i % 4 + rnd.randrange(4), d) for i, d in sp]
            slot, strokes = rounds(sp)
            if slot is None:
                continue
            named += 1
            if shuffled:
                continue
            took.append(strokes)
            # against the run's own name where it has one, else the
            # whole run's mark
            truth = run.slot2 if run.named else slot2_of(whole)
            wrong += slot2_of(slot) != truth
    took.sort()
    if shuffled:
        print(f"{n} standing runs with their spans on random slots: "
              f"{named} named (any name here is a false one)", file=out)
        return named
    print(f"{n} standing runs: {named} named by rounds of {ROUND_SPANS} "
          f"spans a slot ({ROUND_FLOOR_MS:.0f} ms and {ROUND_SLOPE_MS:.0f} "
          f"ms a round), {wrong} wrongly"
          + (f"; strokes to the name: median {took[len(took) // 2]}, "
             f"nine in ten within {took[len(took) * 9 // 10]}, at most "
             f"{took[-1]}" if took else ""), file=out)
    return wrong


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--windows", type=int, metavar="STROKES",
                    help="read the named runs in windows of this many strokes")
    ap.add_argument("--rounds", action="store_true",
                    help="name each run the way the converter would")
    ap.add_argument("--shuffled", action="store_true",
                    help="with --rounds: the spans on random slots, no mark")
    args = ap.parse_args(argv)
    if args.rounds:
        return 1 if report_rounds(args.files, args.shuffled) else 0
    if args.windows:
        n = clear = right = 0
        margins = []
        for path in args.files:
            a, b, c, m = windows(path, args.windows)
            n, clear, right = n + a, clear + b, right + c
            margins += m
        margins.sort()
        if not n:
            print("no window read")
            return 1
        print(f"{n} windows of {args.windows} strokes: {clear} clear "
              f"({100.0 * clear / n:.1f} %), {right} of them right, "
              f"{clear - right} wrong; margin (negative: the wrong slot) "
              f"lowest {margins[0]:+.2f}, 1st percentile "
              f"{margins[len(margins) // 100]:+.2f}, median "
              f"{margins[len(margins) // 2]:+.2f} ms")
        return 0
    n = named = wrong = 0
    for path in args.files:
        a, b, c = report(path)
        n, named, wrong = n + a, named + b, wrong + c
    print(f"{n} standing runs, {named} named by the mark, {wrong} against "
          "the run's own name")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
