#!/usr/bin/env python3
"""The ECU's own frame, 0x6B0, read from a capture.

Written 18/12/2026 with the recipe that makes the engine ECU send it
(`ecu/m59img.py`, the recipes ending in `-tel`; `ecu/README.md`, *The
ECU's own figures on the bus*). The frame's bytes are described once, in
`ecu/m59tel.py`'s `LAYOUT`, and this tool reads them through it: nothing
about the frame is written down a second time here.

**What the frame is.** Eight bytes, one frame for each of the ECU's own
bursts (0x280, 0x288, 0x480, 0x488: every 10 ms), sent about 5 ms after
the burst. b0 is the ECU's burst counter, 0 to 15; its two low bits name
the page, so each page comes every 40 ms:

    page 0   the last roughness of cylinders 1 and 3 (VCDS 202), a status
             byte, the load `A6`, the time in the ECU's pass at the request
    page 1   the roughness of cylinders 4 and 2, the altitude factor
             (006.4), the two adaptations (032.1, 032.2)
    page 2   the knock control's retard, cylinder by cylinder (020), the
             lambda controller (033.1), the front probe (033.2)
    page 3   the misfires the ECU counts on each cylinder (what 015 and
             016 would show, and the car refuses), the lambda controller,
             the rear probe (036.1)

**What is read from it.**

* **what the adapter caught** -- by the frame's own counter (a step of
  more than one is frames lost; none is a frame sent twice) and against
  0x280, of which the adapter loses none; and **when the frame was
  sent**: milliseconds after the ECU's burst on the adapter's clock, and
  page 0's own time in the pass. The design's rule is 4.9 to 5.4 ms after
  the send routine's call; a frame within 2 ms of a burst is one the
  adapter mostly loses.
* **the roughness, one value an evaluation.** The ECU evaluates the four
  cylinders together once in 720 degrees and the status byte counts the
  evaluations (0 to 7): a frame that shows the count it showed before
  carries the same four values again and is not taken twice. Page 1 has
  no count of its own and goes by page 0's last; the pair it gave in the
  frame before is not taken again under the next count (the count stepped
  between the two pages). Above about 3,000 rpm an evaluation is shorter than a page's 40
  ms, and the count's steps say how many went unseen. The unit is the
  threshold map's: a warm idle with the crank wheel learnt counts a
  misfire at 4 to 5.
* **the misfires by cylinder**, as rises of the ECU's four counts. The
  ECU clears them every 1,000 crank revolutions: a count that reads less
  than before was cleared, and what it shows then is taken as counted
  since (a floor). What stood in the counts at the first frame is not a
  rise.
* **the knock control's retard by cylinder**: the largest, in degCA, and
  its rises -- one knock is one step up, as `knockscan.py` counts 020.
* **the lambda controller**, the two probes, the altitude factor, the
  adaptations; how long misfire detection was counting (014.4); when the
  crank wheel's band 1 was learnt (204.1).

**The cylinders are the ECU's own**: the roughness words, the counts and
the retard's slots stand in the order 1, 3, 4, 2 in its memory (read in
its code, `ecu/README.md`), and are printed here as 1, 2, 3, 4. No
camshaft's mark is needed, and the mark can be checked against them.

What it cannot say: anything the adapter lost; an evaluation between two
frames of a page; the threshold a roughness was compared with (the map's
value is not in the frame).

    python tools/ecuframe.py FILE...             what was caught, when it was sent, every figure
    python tools/ecuframe.py --minutes FILE...   minute by minute
    python tools/ecuframe.py --dump FILE [--page N] [--from S] [--to S]
                                                 the frames themselves, decoded
"""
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
import m59tel  # noqa: E402

CAN_ID = m59tel.CAN_ID
#: The first frame of the ECU's burst; the adapter loses none of it.
BURST_ID = 0x280
#: Two frames this far apart are a gap (the ignition off, the frame not
#: sent), not frames lost: the counter turns over in 160 ms.
GAP_S = 0.1
#: The counter's steps at a batch of four evaluations: `CBAD` bits 5-3.
BATCHES = 8
#: Page 1 goes by page 0's count while page 0 is this fresh.
FRESH_S = 0.06
CYLINDERS = (1, 2, 3, 4)
#: `--dump`: the figures that stand either side of nought.
SIGNED = {"rough", "lambda", "adapt_add", "adapt_mul"}

Row = collections.namedtuple("Row", "t counter page fields")


def read(path, frames=None):
    """(rows, bursts) of a `_z1` capture: every 0x6B0 frame decoded, and
    [(t, rpm)] for every 0x280; t in seconds from the capture's first
    frame (`cylscan.read()`'s clock)."""
    if frames is None:
        frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs "
                         "can be read for this")
    t0 = frames[0].ts_ms
    rows, bursts = [], []
    for f in frames:
        if f.can_id == CAN_ID and len(f.data) == 8:
            counter, page, fields = m59tel.decode(f.data)
            rows.append(Row((f.ts_ms - t0) / 1000.0, counter, page, fields))
        elif f.can_id == BURST_ID and len(f.data) >= 8:
            bursts.append(((f.ts_ms - t0) / 1000.0,
                           (f.data[2] | f.data[3] << 8) / 4.0))
    return rows, bursts


# --- what was caught, and when it was sent --------------------------------

def caught(rows, bursts):
    """The adapter's catch: frames, lost (by the frame's counter), repeats
    (one burst's frame twice), gaps and their seconds, the 0x280 frames of
    the same span, and the frames of each page."""
    lost = repeats = gaps = 0
    gap_s = 0.0
    for a, b in zip(rows, rows[1:]):
        if b.t - a.t >= GAP_S:
            gaps += 1
            gap_s += b.t - a.t
            continue
        step = (b.counter - a.counter) % 16
        if step == 0:
            repeats += 1
        else:
            lost += step - 1
    beside = 0
    if rows:
        beside = (bisect.bisect_right(bursts, (rows[-1].t, float("inf")))
                  - bisect.bisect_left(bursts, (rows[0].t - 0.008,)))
    return dict(frames=len(rows), lost=lost, repeats=repeats, gaps=gaps,
                gap_s=gap_s, bursts=beside,
                pages=collections.Counter(r.page for r in rows))


def timing(rows, bursts):
    """(ms after the last 0x280 -> frames, ms before the next -> frames,
    page 0's times in the pass in ms). A frame with no burst within 20 ms
    on a side is left out of that side."""
    times = [t for t, _ in bursts]
    after, before = collections.Counter(), collections.Counter()
    for r in rows:
        k = bisect.bisect_right(times, r.t)
        if k and r.t - times[k - 1] < 0.02:
            after[round((r.t - times[k - 1]) * 1000)] += 1
        if k < len(times) and times[k] - r.t < 0.02:
            before[round((times[k] - r.t) * 1000)] += 1
    in_pass = [m59tel.scaled("pass", r.fields["pass"])
               for r in rows if r.page == 0]
    return after, before, in_pass


# --- the cells ------------------------------------------------------------

def series(rows, name):
    """[(t, raw)] of one field, from the page that carries it."""
    return [(r.t, r.fields[name]) for r in rows if name in r.fields]


def evaluations(rows):
    """The roughness, one value an evaluation seen: ({cylinder: [(t,
    roughness in the threshold's unit)]}, evaluations the count's steps
    say were made between page 0's frames)."""
    out = {c: [] for c in CYLINDERS}
    made = 0
    batch = seen0 = seen1 = pair1 = None
    t0 = t1 = None                       # page 0's last frame; page 1's last taken
    for r in rows:
        if r.page == 0:
            b = r.fields["batch"]
            if t0 is not None and r.t - t0 < GAP_S:
                made += (b - batch) % BATCHES
            batch, t0 = b, r.t
            if seen0 != b:
                seen0 = b
                for c in (1, 3):
                    out[c].append((r.t, m59tel.scaled(f"rough{c}", r.fields[f"rough{c}"])))
        elif r.page == 1:
            pair = (r.fields["rough4"], r.fields["rough2"])
            if t0 is not None and r.t - t0 < FRESH_S:
                if seen1 == batch:
                    continue             # this evaluation's pair was taken
                seen1 = batch
                if pair == pair1 and r.t - t1 < FRESH_S:
                    continue             # the count stepped between the pages
            elif pair == pair1:
                continue                 # no count to go by: by the pair's change
            else:
                seen1 = None
            pair1, t1 = pair, r.t
            for c in (4, 2):
                out[c].append((r.t, m59tel.scaled(f"rough{c}", r.fields[f"rough{c}"])))
    return out, made


def rises(samples, cleared=False):
    """[(t, rise)] of a cell's samples [(t, value)]. A value under the one
    before: with `cleared` the cell was cleared and what it shows was
    counted since (a count); without, a fall and no rise (a retard)."""
    out = []
    for (_, a), (t, b) in zip(samples, samples[1:]):
        if b > a:
            out.append((t, b - a))
        elif b < a and cleared and b:
            out.append((t, b))
    return out


def misfires(rows):
    """{cylinder: [(t, misfires counted since the frame before)]}."""
    return {c: rises(series(rows, f"misf{c}"), cleared=True) for c in CYLINDERS}


def retards(rows):
    """{cylinder: ([(t, degCA)], [(t, the rise in degCA)])}: every sample
    of the knock control's retard and its rises, the knocks."""
    out = {}
    for c in CYLINDERS:
        s = series(rows, f"retard{c}")
        out[c] = ([(t, m59tel.scaled(f"retard{c}", v)) for t, v in s],
                  [(t, m59tel.scaled(f"retard{c}", v)) for t, v in rises(s)])
    return out


def band_learnt(rows):
    """Seconds at which page 0 first shows the crank wheel's band 1
    learnt; 0.0 if its first frame does, None if none does."""
    first = True
    for r in rows:
        if r.page == 0:
            if r.fields["band1"]:
                return 0.0 if first else r.t
            first = False
    return None


def figures(rows, bursts):
    """Every figure of a stretch of rows, as the reports print them."""
    rough, made = evaluations(rows)
    lam = [m59tel.scaled("lambda", v) for _, v in series(rows, "lambda")]
    page0 = [r for r in rows if r.page == 0]
    ret = retards(rows)
    return dict(
        rpm=statistics.median(r for _, r in bursts) if bursts else None,
        load=statistics.median(r.fields["load"] for r in page0) if page0 else None,
        counting=(sum(r.fields["counting"] for r in page0) / len(page0)
                  if page0 else None),
        rough={c: [v for _, v in rough[c]] for c in CYLINDERS},
        made=made,
        misf={c: sum(n for _, n in v) for c, v in misfires(rows).items()},
        retard={c: max((v for _, v in ret[c][0]), default=None) for c in CYLINDERS},
        knocks={c: len(ret[c][1]) for c in CYLINDERS},
        lam=lam,
        front=[m59tel.scaled("front", v) for _, v in series(rows, "front")],
        rear=[m59tel.scaled("rear", v) for _, v in series(rows, "rear")],
        altitude=[m59tel.scaled("altitude", v) for _, v in series(rows, "altitude")],
        add=[m59tel.scaled("adapt_add", v) for _, v in series(rows, "adapt_add")],
        mul=[m59tel.scaled("adapt_mul", v) for _, v in series(rows, "adapt_mul")],
    )


# --- reports --------------------------------------------------------------

def _quantile(values, q):
    s = sorted(values)
    return s[min(len(s) - 1, int(q * len(s)))]


def _by_ms(counts):
    total = sum(counts.values())
    return "  ".join(f"{ms}: {100 * n / total:.1f} %"
                     for ms, n in sorted(counts.items()))


def report(name, rows, bursts, out=sys.stdout):
    if not rows:
        print(f"{name}: no 0x{CAN_ID:03X} frame -- the ECU's image is not "
              "one that sends it (m59img.py, the recipes ending in -tel), "
              "or the capture was filtered without it", file=out)
        return
    c = caught(rows, bursts)
    span = rows[-1].t - rows[0].t
    print(f"{name}: 0x{CAN_ID:03X}, the ECU's own frame", file=out)
    line = f"  frames     {c['frames']:,} over {span:,.1f} s"
    if c["bursts"]:
        line += (f"; 0x280 in the same span {c['bursts']:,}: "
                 f"{100 * c['frames'] / c['bursts']:.1f} % caught")
    print(line, file=out)
    sent = c["frames"] + c["lost"]
    print(f"  counter    {c['lost']:,} lost by the frame's own count "
          f"({100 * c['lost'] / sent:.2f} %), {c['repeats']:,} sent twice, "
          f"{c['gaps']} gaps of {GAP_S} s or more ({c['gap_s']:,.1f} s)", file=out)
    print("  pages      " + "  ".join(f"{p}: {c['pages'][p]:,}" for p in range(4)),
          file=out)
    after, before, in_pass = timing(rows, bursts)
    if after:
        print(f"  sent       ms after 0x280   {_by_ms(after)}", file=out)
        print(f"             ms before the next   {_by_ms(before)}", file=out)
    if in_pass:
        print(f"  in the pass  page 0's own clock: median "
              f"{statistics.median(in_pass):.1f} ms, 5 % to 95 % "
              f"{_quantile(in_pass, 0.05):.1f} to {_quantile(in_pass, 0.95):.1f}, "
              f"largest {max(in_pass):.1f}", file=out)
    f = figures(rows, bursts)
    learnt = band_learnt(rows)
    print("  band 1     " + ("not learnt in any frame" if learnt is None
                             else "learnt from the first frame" if learnt == 0.0
                             else f"learnt from {learnt:,.1f} s") + " (204.1)",
          file=out)
    if f["counting"] is not None:
        print(f"  counting   misfire detection in {100 * f['counting']:.0f} % "
              f"of page 0's frames (014.4)", file=out)
    for key, what, fmt, unit in (("altitude", "altitude factor (006.4)", ".2f", ""),
                                 ("add", "032.1", "+.2f", " %"),
                                 ("mul", "032.2", "+.2f", " %")):
        if f[key]:
            v = f[key]
            print(f"  {what:24s} {v[0]:{fmt}}{unit} at the first frame, "
                  f"{v[-1]:{fmt}}{unit} at the last, "
                  f"{min(v):{fmt}} to {max(v):{fmt}}", file=out)
    if f["lam"]:
        print(f"  lambda controller        mean {statistics.fmean(f['lam']):+.2f} %, "
              f"{min(f['lam']):+.2f} to {max(f['lam']):+.2f} (033.1)", file=out)
    for key, what in (("front", "front probe (033.2)"), ("rear", "rear probe (036.1)")):
        if f[key]:
            print(f"  {what:24s} mean {statistics.fmean(f[key]):.3f} V, "
                  f"{min(f[key]):.3f} to {max(f[key]):.3f}", file=out)
    print("  cylinder                       1        2        3        4", file=out)

    def cells(what, fmt, values):
        print(f"  {what:26s}" + "".join(
            f"{'-':>9s}" if values[c] is None else f"{format(values[c], fmt):>9s}"
            for c in CYLINDERS), file=out)

    seen = min(len(f["rough"][c]) for c in CYLINDERS)
    cells("roughness, mean", "+.2f", {c: statistics.fmean(v) if v else None
                                      for c, v in f["rough"].items()})
    cells("roughness, largest", "+.2f", {c: max(v, default=None)
                                         for c, v in f["rough"].items()})
    cells("evaluations seen", ",d", {c: len(v) for c, v in f["rough"].items()})
    if f["made"]:
        print(f"    ({f['made']:,} made by the count's steps: "
              f"{100 * seen / f['made']:.0f} % seen)", file=out)
    cells("misfires counted", ",d", f["misf"])
    cells("retard, largest degCA", ".2f", f["retard"])
    cells("knocks (the retard's rises)", ",d", f["knocks"])


def report_minutes(name, rows, bursts, out=sys.stdout):
    if not rows:
        return report(name, rows, bursts, out)
    print(f"{name}: 0x{CAN_ID:03X} minute by minute, cylinders 1 2 3 4 -- "
          "caught: of 0x280's frames; count: misfire detection counting "
          "(014.4); knocks: the retard's rises", file=out)
    numbers = lambda width: " ".join(f"{c:>{width}d}" for c in CYLINDERS)  # noqa: E731
    print(f"  {'min':>3s} {'rpm':>6s} {'A6':>3s} {'caught':>6s} {'count':>5s} | "
          f"{'roughness, mean':<27s}  {'largest':<23s} | {'misfires':<15s} | "
          f"{'retard, degCA':<19s}  {'knocks':<11s} | {'lambda':>6s}  "
          f"{'front':>5s} {'rear':>5s}", file=out)
    print(f"  {'':3s} {'':6s} {'':3s} {'':6s} {'':5s} | "
          f"{numbers(6)}  {numbers(5)} | {numbers(3)} | {numbers(4)}  "
          f"{numbers(2)} | {'%':>6s}  {'V':>5s} {'V':>5s}", file=out)
    times = [t for t, _ in bursts]
    row_t = [r.t for r in rows]
    for m in range(int(rows[-1].t // 60) + 1):
        a, b = bisect.bisect_left(row_t, 60 * m), bisect.bisect_left(row_t, 60 * m + 60)
        if a == b:
            continue
        part = rows[a:b]
        beside = bursts[bisect.bisect_left(times, 60 * m):
                        bisect.bisect_left(times, 60 * m + 60)]
        f = figures(part, beside)

        def four(values, fmt, width):
            return " ".join(f"{'-':>{width}s}" if values[c] is None
                            else f"{format(values[c], fmt):>{width}s}"
                            for c in CYLINDERS)

        mean = {c: statistics.fmean(v) if v else None for c, v in f["rough"].items()}
        top = {c: max(v, default=None) for c, v in f["rough"].items()}
        share = f"{100 * len(part) / len(beside):5.1f}%" if beside else "     -"
        rpm = f"{f['rpm']:6.0f}" if f["rpm"] is not None else "     -"
        load = f"{f['load']:3.0f}" if f["load"] is not None else "  -"
        counting = (f"{100 * f['counting']:4.0f}%" if f["counting"] is not None
                    else "    -")
        lam = (f"{statistics.fmean(f['lam']):+6.2f}" if f["lam"] else "     -")
        front = f"{statistics.fmean(f['front']):.2f}" if f["front"] else "   -"
        rear = f"{statistics.fmean(f['rear']):.2f}" if f["rear"] else "   -"
        print(f"  {m:3d} {rpm} {load} {share} {counting} | "
              f"{four(mean, '+.2f', 6)}  {four(top, '+.1f', 5)} | "
              f"{four(f['misf'], 'd', 3)} | {four(f['retard'], '.1f', 4)}  "
              f"{four(f['knocks'], 'd', 2)} | {lam}  {front:>5s} {rear:>5s}", file=out)


def report_dump(rows, page=None, t0=None, t1=None, out=sys.stdout):
    for r in rows:
        if page is not None and r.page != page:
            continue
        if (t0 is not None and r.t < t0) or (t1 is not None and r.t > t1):
            continue
        cells = []
        for name, raw in r.fields.items():
            if name in ("batch", "cyl"):
                cells.append(f"{name} {raw}")
            elif name in ("counting", "band1"):
                cells.append(f"{name} {int(raw)}")
            else:
                key = name.rstrip("1234") if name[:-1] in m59tel.SCALE else name
                unit = m59tel.SCALE[key][0]
                value = m59tel.scaled(name, raw)
                text = (f"{value}" if not isinstance(value, float)
                        else f"{value:+.2f}" if key in SIGNED else f"{value:.2f}")
                cells.append(f"{name} {text}" + (f" {unit}" if unit and len(unit) < 6 else ""))
        print(f"{r.t:10.3f}  {r.counter:2d}  page {r.page}  " + "  ".join(cells),
              file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="The ECU's own frame, 0x6B0 (ecu/m59tel.py), read from "
                    "a capture: what the adapter caught, when the frame was "
                    "sent, and its figures by cylinder.")
    ap.add_argument("files", nargs="+", metavar="FILE", help="_z1 captures")
    ap.add_argument("--minutes", action="store_true",
                    help="minute by minute")
    ap.add_argument("--dump", action="store_true",
                    help="every frame, decoded")
    ap.add_argument("--page", type=int, choices=range(4),
                    help="--dump: this page only")
    ap.add_argument("--from", dest="t0", type=float, metavar="S",
                    help="--dump: from this second of the capture")
    ap.add_argument("--to", dest="t1", type=float, metavar="S",
                    help="--dump: to this second")
    a = ap.parse_args(argv)
    found = False
    for path in a.files:
        rows, bursts = read(path)
        found |= bool(rows)
        name = os.path.basename(path)
        if a.dump:
            report_dump(rows, a.page, a.t0, a.t1, out=sys.stdout)
        elif a.minutes:
            report_minutes(name, rows, bursts, out=sys.stdout)
        else:
            report(name, rows, bursts, out=sys.stdout)
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
