#!/usr/bin/env python3
"""A035. Replay A034.1 through the corrected page, without starting a server."""
from pathlib import Path
import runpy
import sys

sys.path.insert(0, str(Path("tools").resolve()))
import canlog
import livepage


def replay(capture, path, expected):
    state = livepage.State()
    prev, t = None, 0
    with path.open(encoding="ascii") as stream:
        for line in stream:
            f = canlog.parse_line(line)
            if f is None:
                continue
            if prev is not None:
                t += (f.ts_ms - prev) % 60001
            prev = f.ts_ms
            state.feed(f, t / 1000)
    snap = state.snapshot(t / 1000)
    counts = tuple(zip(*snap["knock_kinds"]))
    print(capture, state.frames, "frames, raw", snap["knocks_drive"],
          "new, restored, pending, unjudged", counts, flush=True)
    assert counts == (*expected, (0,) * 4, (0,) * 4)
    assert tuple(snap["knocks_drive"]) == tuple(map(sum, zip(*counts)))


def expiry():
    # Earlier C2 takes a second to settle. C3 settles at its next change.
    k = livepage.Knocks()
    k.load(0.0, 140)
    for c in (2, 3):
        k.retard(c, 0.0, 0)
    k.retard(2, 0.10, 4)
    k.retard(3, 0.20, 4)
    k.retard(3, 0.30, 0)
    k.counts(1.11)
    for t in (60.15, 60.21):
        totals = k.counts(t)
        assert totals[2][0] == totals[3][0] == 1
        print(t, "minute", list(k.minute), "expected", [(0.20, 3)] if t < 60.20 else [])


if __name__ == "__main__":
    expiry()
    prior = runpy.run_path(str(Path(__file__).with_name("A034-replay.py")))
    for number, totals in [(162, ((0, 1, 6, 0), (0, 1, 0, 0))),
                           (164, ((0, 5, 1, 0), (0, 4, 0, 0)))]:
        replay(number, prior["FIXTURES"] / prior["FILES"][number], totals)
