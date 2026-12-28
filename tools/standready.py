#!/usr/bin/env python3
"""Whether a drive's first long stand may begin, in one line, at the car.

*The maintainer*, 28/12/2026, after release 15's first drive (`146`): the
first stand of a drive -- the stand after a write and the warm stop that is
read alike -- waits for three things, and the session measures them on the
capture as it is being written:

- **the oil at 90 C and over** (0x420 byte 3; once there it holds down to
  88 C, the byte wavering a degree at a boundary). The protocol's own, kept at
  his word: the ECU learns the idle's air from 85 C of coolant, and the
  stand after a write was begun on the coolant from 24/12 -- on `146` with
  the oil at 87 C, 5.1 minutes of driving behind it;
- **the crank wheel's band 1 learnt** (204.1 on the ECU's frames): a write
  leaves it not learnt, and the ECU counts no misfire until it is;
- **the converter's test reported in the running trip** (`catscan.py`: bit 7
  of `C126`). A long idle before it has the test take its evaluations behind
  the idle, on a converter that went out there: `146`, and P0422 after it.

GO once the three hold, WAIT with what is missing; beside them how long the
car has been driven in the trip (15 to 20 minutes of ordinary driving bring
all three). NOT ENOUGH where the capture does not carry one of them or the
engine is not running. Reads a capture still being written and sends
nothing. **The live page shows the same line in its header**
(`livepage.py`; `Track`, the rule folded frame by frame, is both's).

**What is certain and what is reckoned**: that the test has reported is the
ECU's own word, bit 7 of its test states' byte `C126` on the frames. The
seconds "in its window" are this tool's reckoning of how far it has come --
the engine at 1,720 to 3,200 rpm with the load between the test's two
curves, on the loop (`catscan.in_test()`): the ECU counts its 2,475
evaluations itself, on no frame, and holds them to the converter's modelled
temperature and a steady load besides, so the seconds run ahead of its
count; 132 to 224 s of them stood at the fifteen reports on file.

    python tools/standready.py CAPTURE [--until S] [--lang cs]

`--until S`: the capture as it stood S seconds in. Exit 0 GO, 1 WAIT,
2 NOT ENOUGH.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import busframes    # noqa: E402
import canlog       # noqa: E402
import catscan      # noqa: E402
import m59tel       # noqa: E402

OIL_C = 90.0                # the protocol's oil
OIL_BACK_C = 88.0           # once there it holds to here: the byte steps in whole
                            # degrees and wavers at a boundary (`144`: 90, 89, 90)
MOVING_KMH = 5.0            # driven: the car over it
NOW_S = 10.0                # the trip is the running one: its end this near the capture's

GO, WAIT, NOT_ENOUGH = "GO", "WAIT", "NOT ENOUGH"


class Track:
    """The three folded frame by frame, on one clock in seconds: `state()`'s
    reading of a capture and the live page's of one being written. `frame()`
    takes 0x280, 0x1A0 and 0x420 as they come, `cells()` what a frame of the
    ECU's was decoded to; `read()` gives `state()`'s dictionary."""

    def __init__(self):
        self.t = 0.0
        self.oil = self.oil_at = None
        self.oil_ok = False         # at `OIL_C` once and not under `OIL_BACK_C` since
        self.band1 = self.band1_at = None
        self.rpm = None
        self.trip = None            # [t0, t1]: the engine over catscan.RUNNING_RPM
        self.driven = 0.0
        self.test = None            # of that trip: None, "open", "before", "done"
        self.test_at = None
        self.seconds = 0.0          # inside the test's window, to its report
        self._speed = None          # the last road speed: (t, km/h)
        self._loop = 1
        self._load = None           # the last load: (t, inside the window)
        self._byte = None           # the last test states' byte: (t, value)

    def frame(self, f, t):
        d = f.data
        self.t = t
        if f.can_id == 0x280 and len(d) >= 8:
            self.rpm = (d[2] | d[3] << 8) / 4.0
            if self.rpm <= catscan.RUNNING_RPM:
                return
            if self.trip is None or t - self.trip[1] > catscan.TRIP_GAP_S:
                self.trip = [t, t]
                self.driven = self.seconds = 0.0
                self.test = self.test_at = None
                if self._byte and t - self._byte[0] <= 1.0:
                    self._reported(*self._byte)
            self.trip[1] = t
        elif f.can_id == 0x1A0 and len(d) >= 4:
            if not d[1] & 0x40 or d[1] & 0x03:      # the road speed not valid
                return
            was, self._speed = self._speed, (t, (d[2] | d[3] << 8) * 0.005)
            if (was and self._running(was[0]) and was[1] >= MOVING_KMH
                    and t - was[0] < 1.0):
                self.driven += t - was[0]
        elif f.can_id == 0x420 and len(d) >= 4:
            c = canlog.oil_c(d[3])
            if c is not None:
                self.oil = c
                if self.oil_at is None and c >= OIL_C:
                    self.oil_at = t
                self.oil_ok = c >= OIL_C or (self.oil_ok and c >= OIL_BACK_C)

    def _running(self, t):
        return self.trip is not None and self.trip[0] <= t <= self.trip[1] + 1.0

    def _reported(self, t, v):
        done = bool(v & catscan.DONE)
        if self.test is None:
            self.test = "before" if done else "open"
        elif self.test == "open" and done:
            self.test, self.test_at = "done", t

    def cells(self, fields, t):
        self.t = t
        if "band1" in fields:
            v = bool(fields["band1"])
            if v and self.band1 is False:
                self.band1_at = t
            if not v:
                self.band1_at = None
            self.band1 = v
        if "loop" in fields:
            self._loop = fields["loop"]
        if "evap_state" in fields:
            self._byte = (t, fields["evap_state"])
            if self._running(t):
                self._reported(*self._byte)
        if "load" in fields:
            was = self._load
            if (was and was[1] and t - was[0] < catscan.SAMPLE_GAP_S
                    and self._running(t) and self.test != "done"):
                self.seconds += t - max(was[0], self.trip[0])
            self._load = (t, bool(self._loop) and self.rpm is not None
                          and catscan.in_test(self.rpm, fields["load"]))

    def read(self, now=None):
        """`state()`'s dictionary as it stands at `now` (the last frame's
        time unless given): the trip and its test only while the engine
        runs."""
        now = self.t if now is None else now
        trip = (tuple(self.trip) if self.trip is not None
                and now - self.trip[1] <= NOW_S else None)
        test = None if trip is None or self.test is None else {
            "trip": trip, "state": self.test, "at": self.test_at,
            "seconds": self.seconds, "parts": []}
        return {"t": now, "oil": self.oil, "oil_at": self.oil_at, "oil_ok": self.oil_ok,
                "band1": self.band1,
                "band1_at": self.band1_at, "trip": trip, "test": test,
                "driven": self.driven if trip else 0.0}


def cells_of(f, rpm):
    """What a frame of the ECU's was decoded to: a list of dictionaries, the
    older frames' names (0x6B0 and 0x6B1; 0x6B4 to 0x6B6 by `busframes.py`)."""
    d = f.data
    if len(d) != 8:
        return ()
    if f.can_id == m59tel.CAN_ID:
        return (m59tel.decode(d)[2],)
    if f.can_id == m59tel.CAN_ID2:
        return (m59tel.decode2(d)[2],)
    if f.can_id in busframes.IDS:
        got = busframes.fields_of(f.can_id, d, rpm)
        return () if got is None else got[2:]
    return ()


def state(path, until=None):
    """What the capture says at its end (or `until` seconds in): {"t" --
    its last second --, "oil" (C, or None), "oil_at" -- when it first stood
    at `OIL_C` --, "oil_ok" -- there once and not under `OIL_BACK_C` since
    --, "band1" (True, False, None), "band1_at" -- when it was
    learnt, None if it stood learnt from the first frame --, "trip" (t0, t1)
    of the running trip or None, "test" -- {"state": "open", "before" or
    "done", "at", "seconds" in its window to the report or to now} of that
    trip, or None --, "driven" -- seconds of it over `MOVING_KMH`}."""
    frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs "
                         "can be read for this")
    t0 = frames[0].ts_ms
    k = Track()
    for f in frames:
        if f.ts_ms is None:
            continue
        t = (f.ts_ms - t0) / 1000.0
        if until is not None and t > until:
            break
        if f.can_id in (0x280, 0x1A0, 0x420):
            k.frame(f, t)
        else:
            for fields in cells_of(f, k.rpm):
                k.cells(fields, t)
    return k.read()


def verdict(s):
    """(GO | WAIT | NOT_ENOUGH, [what is missing]) of `state()`'s reading."""
    lacking = [name for name, got in (("the oil", s["oil"]), ("band 1", s["band1"]),
                                      ("the engine running", s["trip"]),
                                      ("the converter's test", s["test"])) if got is None]
    if lacking:
        return NOT_ENOUGH, lacking
    waits = []
    if not s.get("oil_ok", s["oil"] >= OIL_C):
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
           "test_none": "the converter's test not carried, or the engine not running",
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
           "test_none": "test katalyzátoru v záznamu není, nebo motor neběží",
           "driven": "ujeto {d:.1f} min z {m:.1f} min od startu",
           "go": "první stání může začít", "wait": "dlouhé stání ještě ne"},
}


def line(s, lang="en"):
    """The one line of `state()`'s reading."""
    w = WORDS[lang]
    word, _ = verdict(s)
    parts = []
    parts.append(w["oil_none"] if s["oil"] is None else
                 w["oil_low" if "the oil" in verdict(s)[1] else "oil"].format(c=s["oil"]))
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
