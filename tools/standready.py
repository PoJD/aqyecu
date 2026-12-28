#!/usr/bin/env python3
"""Whether a drive's first long stand may begin, in one line, at the car.

*The maintainer*, 28/12/2026, after release 15's first drive (`146`): the
first stand of a drive -- the stand after a write and the warm stop that is
read alike -- waits for three things, and the session measures them on the
capture as it is being written:

- **the oil at 90 C and over** (0x420 byte 3). The protocol's own, kept at
  his word: the ECU learns the idle's air from 85 C of coolant, and the
  stand after a write was begun on the coolant from 24/12 -- on `146` with
  the oil at 87 C, 6.6 minutes of driving behind it;
- **the crank wheel's band 1 learnt** (204.1 on the ECU's frames): a write
  leaves it not learnt, and the ECU counts no misfire until it is;
- **the converter's test reported in the running trip** (`catscan.py`: bit 7
  of `C126`). A long idle before it has the test take its evaluations behind
  the idle, on a converter that went out there: `146`, and P0422 after it.

GO once the three hold, WAIT with what is missing; beside them how long the
car has been driven in the trip (15 to 20 minutes of ordinary driving bring
all three). NOT ENOUGH where the capture does not carry one of them or the
engine has not run two minutes. Reads a capture still being written and
sends nothing.

    python tools/standready.py CAPTURE [--until S] [--lang cs]

`--until S`: the capture as it stood S seconds in. Exit 0 GO, 1 WAIT,
2 NOT ENOUGH.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import canlog       # noqa: E402
import catscan      # noqa: E402
import ecuframe     # noqa: E402

OIL_C = 90.0                # the protocol's oil
MOVING_KMH = 5.0            # driven: the car over it
NOW_S = 10.0                # the trip is the running one: its end this near the capture's

GO, WAIT, NOT_ENOUGH = "GO", "WAIT", "NOT ENOUGH"


def state(path, until=None):
    """What the capture says at its end (or `until` seconds in): {"t" --
    its last second --, "oil" (C, or None), "oil_at" -- when it first stood
    at `OIL_C` --, "band1" (True, False, None), "band1_at" -- when it was
    learnt, None if it stood learnt from the first frame --, "trip" (t0, t1)
    of the running trip or None, "test" -- `catscan.the_test()`'s entry of
    that trip, or None --, "driven" -- seconds of it over `MOVING_KMH`}."""
    frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs "
                         "can be read for this")
    t0 = frames[0].ts_ms
    if until is not None:
        frames = [f for f in frames if f.ts_ms is not None and f.ts_ms - t0 <= until * 1000.0]
    oil = oil_at = None
    speed = []
    for f in frames:
        d = f.data
        if f.can_id == 0x420 and len(d) >= 4:
            c = canlog.oil_c(d[3])
            if c is not None:
                oil = c
                if oil_at is None and c >= OIL_C:
                    oil_at = (f.ts_ms - t0) / 1000.0
        elif f.can_id == 0x1A0 and len(d) >= 4:
            speed.append(((f.ts_ms - t0) / 1000.0, (d[2] | d[3] << 8) * 0.005))
    end = (frames[-1].ts_ms - t0) / 1000.0
    rows, bursts, second = ecuframe.read_both(path, frames)
    del frames
    band1 = band1_at = None
    for r in sorted(list(rows) + list(second or ()), key=lambda r: r.t):
        if "band1" not in r.fields:
            continue
        v = bool(r.fields["band1"])
        if v and band1 is False:
            band1_at = r.t
        if not v:
            band1_at = None
        band1 = v
    tests = catscan.the_test(rows, second, bursts, ())
    running = [e for e in tests if end - e["trip"][1] <= NOW_S]
    trips = [t for t in catscan.trips(bursts) if end - t[1] <= NOW_S]
    trip = trips[-1] if trips else None
    driven = 0.0
    if trip:
        for (a, v), (b, _) in zip(speed, speed[1:]):
            if trip[0] <= a <= trip[1] and v >= MOVING_KMH and b - a < 1.0:
                driven += b - a
    return {"t": end, "oil": oil, "oil_at": oil_at, "band1": band1,
            "band1_at": band1_at, "trip": trip,
            "test": running[-1] if running else None, "driven": driven}


def verdict(s):
    """(GO | WAIT | NOT_ENOUGH, [what is missing]) of `state()`'s reading."""
    lacking = [name for name, got in (("the oil", s["oil"]), ("band 1", s["band1"]),
                                      ("the engine running two minutes", s["trip"]),
                                      ("the converter's test", s["test"])) if got is None]
    if lacking:
        return NOT_ENOUGH, lacking
    waits = []
    if s["oil"] < OIL_C:
        waits.append("the oil")
    if not s["band1"]:
        waits.append("band 1")
    if s["test"]["state"] == "open":
        waits.append("the converter's test")
    return (WAIT if waits else GO), waits


WORDS = {
    "en": {GO: "GO", WAIT: "WAIT", NOT_ENOUGH: "NOT ENOUGH",
           "oil": "the oil {c:.0f} °C", "oil_low": "the oil {c:.0f} °C (90 and over wanted)",
           "oil_none": "no oil temperature",
           "b1": "band 1 learnt", "b1_at": "band 1 learnt at {t:.0f} s",
           "b1_not": "band 1 NOT learnt", "b1_none": "band 1 not carried",
           "test_done": "the converter's test reported at {t:.0f} s, {m:.1f} min in",
           "test_before": "the converter's test reported before the capture",
           "test_open": "the converter's test NOT reported, {s:.0f} s in its window",
           "test_none": "the converter's test not carried, or the engine not two minutes running",
           "driven": "driven {d:.1f} min of the trip's {m:.1f}",
           "go": "the first stand may begin", "wait": "no long stand yet"},
    "cs": {GO: "MŮŽEŠ", WAIT: "ČEKAT", NOT_ENOUGH: "ZATÍM MÁLO",
           "oil": "olej {c:.0f} °C", "oil_low": "olej {c:.0f} °C (chce 90 a víc)",
           "oil_none": "teplota oleje není",
           "b1": "band 1 naučen", "b1_at": "band 1 naučen v {t:.0f} s",
           "b1_not": "band 1 NENAUČEN", "b1_none": "band 1 v záznamu není",
           "test_done": "test katalyzátoru doběhl v {t:.0f} s, {m:.1f} min po startu",
           "test_before": "test katalyzátoru doběhl před záznamem",
           "test_open": "test katalyzátoru NEDOBĚHL, {s:.0f} s v jeho okně",
           "test_none": "test katalyzátoru v záznamu není, nebo motor neběží dvě minuty",
           "driven": "ujeto {d:.1f} min z {m:.1f} min od startu",
           "go": "první stání může začít", "wait": "dlouhé stání ještě ne"},
}


def line(s, lang="en"):
    """The one line of `state()`'s reading."""
    w = WORDS[lang]
    word, _ = verdict(s)
    parts = []
    parts.append(w["oil_none"] if s["oil"] is None else
                 w["oil" if s["oil"] >= OIL_C else "oil_low"].format(c=s["oil"]))
    parts.append(w["b1_none"] if s["band1"] is None else w["b1_not"] if not s["band1"] else
                 w["b1"] if s["band1_at"] is None else w["b1_at"].format(t=s["band1_at"]))
    e = s["test"]
    if e is None:
        parts.append(w["test_none"])
    elif e["state"] == "done":
        parts.append(w["test_done"].format(t=e["at"], m=(e["at"] - e["trip"][0]) / 60))
    elif e["state"] == "before":
        parts.append(w["test_before"])
    else:
        parts.append(w["test_open"].format(s=e["seconds"]))
    text = f"{w[word]} -- " + ", ".join(parts)
    if s["trip"]:
        text += "; " + w["driven"].format(d=s["driven"] / 60,
                                          m=(s["trip"][1] - s["trip"][0]) / 60)
    if word != NOT_ENOUGH:
        text += " -- " + w["go" if word == GO else "wait"]
    return text.replace(".", ",") if lang == "cs" else text


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Whether a drive's first long stand may begin: the oil at 90 C, "
                    "the crank wheel's band 1 learnt, the converter's test reported; "
                    "one line, on a capture still being written.")
    ap.add_argument("capture")
    ap.add_argument("--until", type=float, metavar="S",
                    help="the capture as it stood S seconds in")
    ap.add_argument("--lang", choices=("en", "cs"), default="en",
                    help="the line's language (default: en)")
    args = ap.parse_args(argv)
    s = state(args.capture, args.until)
    print(f"{os.path.basename(args.capture)} at {s['t']:.0f} s: {line(s, args.lang)}")
    return {GO: 0, WAIT: 1, NOT_ENOUGH: 2}[verdict(s)[0]]


if __name__ == "__main__":
    sys.exit(main())
