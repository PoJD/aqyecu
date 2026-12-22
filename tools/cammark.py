"""The camshaft's mark on the bus, checked -- `cylscan.py` names every
standing idle by it, and this is what holds it to the record.

Found 17/12/2026 at the owner's question (is anything on the bus that
names the cylinders, now that the strongest stroke no longer does?).
No byte does: every byte of 0x280, 0x288 and 0x480 was set against the
cylinder of the stroke it arrived in, and only engine speed differs by
cylinder; nor does any byte change, nor the fuel counter step, on one
cylinder more than on another. **The frames' own timing does.** The ECU
sends 0x280 about every 10 ms, and once in every 720 degrees of crank
it sends late: in the stroke after the frame that brings cylinder 4's
speed, the next two frames come 0.6 and 0.9 ms later than in the other
three strokes, and the time is given back before cylinder 2's speed
arrives. The engine's own evenness does not enter it.

The measurement is `cylscan.spans()` and `cylscan.mark()`; since
18/12/2026 it is the only thing that names a cylinder (the owner).
As found, on every capture then in the corpus (`09` to `87`, 358
standing runs): the late stroke 0.60 to 1.14 ms clear in every one and
cylinder 4's in all 297 that had a name of their own -- five by an
injector cut, three by VCDS block 202 (`name202.py`, removed since),
289 by the strongest stroke being cylinder 2 on the images through `75`.

Why the ECU does it is *not known* (*reasoned*: work it does once a
camshaft revolution holds its 10 ms task back). It is a property of
this ECU's program: an image that changes the code could move it. What
would show that: the default report against a capture that holds one of
the owner's cuts (`cylscan.KNOWN_CUTS`) -- the slot that goes dead has
to be the cylinder he pulled.

**Only for the captures without the ECU's own frame** (through `89`).
From `90` on the frame 0x6B0 carries the ECU's cylinder counter and
names every cylinder outright (`ecuframe.py`); `ecuframe.py --bus` holds
the mark to that counter -- on `90` and `91` the same cylinder in 99 %
of the frames in the first 0.7 of every stroke, all four runs -- so the
mark's names on the old captures stand, and this tool is not needed on
a new one.

    python tools/cammark.py FILE...         every standing run: the mark,
                                            its margin, and the known cut
                                            where the run holds one
    python tools/cammark.py --windows 512 FILE...
                                            how many windows of that many
                                            strokes name what the whole run
                                            does
    python tools/cammark.py --rounds [--shuffled] FILE...
                                            the converter's shape (canfuel's
                                            docs/firmware/frames.md, 0x605):
                                            how many strokes into a run it
                                            is named
"""
from __future__ import annotations

import argparse
import bisect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cylscan  # noqa: E402

NAMED_MS = cylscan.NAMED_MS
mark = cylscan.mark
slot2_of = cylscan.slot2_of


def spans(data, run):
    """`cylscan.spans()` for every stroke of `run` outside its cuts."""
    return cylscan.spans(cylscan.frame_ms(data),
                         [(i, run.T[i]) for i in range(2, len(run.T) - 1)
                          if not run.cut[i]])


def report(path, out=sys.stdout):
    """One line a standing run; returns (runs read, named by the mark,
    runs whose known cut is not the cylinder the mark's names put out)."""
    data = cylscan.read(path)
    n = named = wrong = 0
    import ecuframe
    name = ecuframe.capture_id(path)[0] or os.path.basename(path)
    for run in cylscan.idle_runs(data):
        sp = spans(data, run)
        slot, margin, means = mark(sp)
        if slot is None:
            continue
        n += 1
        named += run.named
        verdict = "named" if run.named else "NOT NAMED"
        if run.known_cut:
            out_cyl = cylscan.cut_cylinder(run)
            if out_cyl == run.known_cut:
                verdict += f", the cut of {run.known_cut} agrees"
            else:
                verdict += (f", THE CUT OF {run.known_cut} READS AS "
                            f"{out_cyl}")
                wrong += 1
        by_cyl = [means[(slot2_of(slot) + k) % 4] for k in (1, 0, 2, 3)]
        print(f"{name} {run.T[1]:7.0f}-{run.T[-1]:7.0f} s {len(sp):6d} spans  "
              "span ms cyl 1 2 3 4: "
              + " ".join(f"{m:6.2f}" for m in by_cyl)
              + f"  margin {margin:+.2f}  {verdict}", file=out)
    return n, named, wrong


def windows(path, size):
    """(windows read, windows whose mark is clear, of those the ones that
    name what the whole run does, the margins) over the named runs."""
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
#: `ROUND_SLOPE_MS` a round (canfuel's docs/firmware/frames.md, *0x605*). The mark is about 56 ms a round and a round's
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
            wrong += slot2_of(slot) != slot2_of(whole)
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
          "a known cut")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
