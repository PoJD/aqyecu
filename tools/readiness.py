#!/usr/bin/env python3
"""Readiness in words: which of the ECU's own tests have run since the last
clearing, and which are left.

Written 28/12/2026 (`docs/proposals.md`'s F10, taken into the plan with F23
after P0422 behind `146`). The ECU's frames carry VCDS 100.1's byte since
`-tel3` (0x6B1, and a `...-tel9` image's 0x6B6; the cell `C51D`,
`ecu/README.md`, *A second frame*): a bit for each test, **set while the
test has not run**. A write and a clearing -- by VCDS, over CAN or by the
pedal -- put it to `6D`, the five tests this ECU has (`FRESH`), with 032 and
the misfire counters (`ecu/README.md`, *How the fault memory is cleared*);
each test then clears its bit as it reports, most in a drive's first twenty
minutes, the secondary air's only at a start cool enough for it and the
converter's after some two minutes in its window (`catscan.py`). An
emissions test reads the same byte (*general*).

    python tools/readiness.py CAPTURE...      # the byte at the start, each test as it closed, what is left

`words()` is the one line `ecuframe.py --faults`, `ecuclear.py` and the live
page say; `catscan.py`'s first line is `changes()` and `closings()`. The
bits are in OBD's order (SAE J1979, mode 1 PID 1's last byte), which is the
order `6D` has this engine's five in; *not read*: each bit against the
digits of VCDS's label. Read only. Standard library only.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

#: A test by its bit: (English, as "the ...'s" test; Czech; and short, for
#: the live page's header, Czech and English).
TESTS = (("the converter's", "katalyzátor", "kat", "converter"),
         ("the heated converter's", "vyhřívaný katalyzátor", "vyhř. kat", "heated conv."),
         ("the tank's venting's", "odvětrání nádrže", "odvětrání", "tank venting"),
         ("the secondary air's", "sekundární vzduch", "sek. vzduch", "sec. air"),
         ("the A/C's", "klimatizace", "klima", "A/C"),
         ("the probes'", "lambda sondy", "sondy", "probes"),
         ("the probes' heaters'", "vyhřívání sond", "vyhř. sond", "probe heaters"),
         ("the exhaust recirculation's", "recirkulace spalin", "EGR", "EGR"))
#: The byte a write or a clearing leaves: the tests this ECU has, all open.
FRESH = 0x6D


def left(byte):
    """[the bits] of the tests not yet run, the ECU's own five and any
    other bit the byte has set."""
    return [b for b in range(8) if byte >> b & 1]


def state(byte):
    """What a page shows of the byte: dict(byte, of -- the tests this ECU
    has --, done -- how many of them have run --, left -- [the bits] still
    open --, cs, en -- their short names --, fresh -- as a write or a
    clearing leaves it); None with no byte heard."""
    if byte is None:
        return None
    mine = [b for b in range(8) if FRESH >> b & 1]
    return {"byte": byte, "of": len(mine), "done": sum(1 for b in mine if not byte >> b & 1),
            "left": left(byte), "cs": [TESTS[b][2] for b in left(byte)],
            "en": [TESTS[b][3] for b in left(byte)], "fresh": byte == FRESH}


def words(byte, lang="en"):
    """The byte in one phrase: the tests complete and the tests left."""
    s = state(byte)
    if s is None:
        return "připravenost neslyšena" if lang == "cs" else "readiness not heard"
    k = 1 if lang == "cs" else 0
    names = ", ".join(TESTS[b][k] for b in s["left"])
    if lang == "cs":
        if not s["left"]:
            return f"připravenost {byte:02X}: všech {s['of']} testů jednotky proběhlo"
        if byte == FRESH:
            return (f"připravenost {byte:02X}: žádný z {s['of']} testů jednotky ještě neproběhl "
                    f"(jako po zápisu nebo smazání); zbývá: {names}")
        return (f"připravenost {byte:02X}: proběhlo {s['done']} z {s['of']} testů jednotky; "
                f"zbývá: {names}")
    if not s["left"]:
        return f"readiness {byte:02X}: all {s['of']} of the ECU's tests have run"
    if byte == FRESH:
        return (f"readiness {byte:02X}: none of the ECU's {s['of']} tests has run yet (as a write "
                f"or a clearing leaves it); left: {names}")
    return (f"readiness {byte:02X}: {s['done']} of the ECU's {s['of']} tests have run; "
            f"left: {names}")


def changes(second):
    """[(t, byte)] at the first frame that carries it and at each change;
    `second`: `ecuframe.read_both()`'s third."""
    out = []
    for r in second:
        v = r.fields.get("ready")
        if v is not None and (not out or out[-1][1] != v):
            out.append((r.t, v))
    return out


def closings(seen):
    """[(t, bit, closed)] of `changes()`: each test's bit as it cleared
    (closed True: the test reported) or was set again (False: a clearing)."""
    return [(t, b, bool(w >> b & 1)) for (t, v), (_, w) in zip(seen[1:], seen)
            for b in range(8) if (w ^ v) >> b & 1]


def lines(second, lang="en"):
    """A capture's readiness in lines: the byte at the start in words, each
    test as it closed with its second, a clearing where the bits came back,
    the byte at the end; [] on a capture that does not carry it."""
    seen = changes(second)
    if not seen:
        return []
    out = [f"at the start, {seen[0][0]:.0f} s: {words(seen[0][1], lang)}"]
    by_time = {}
    for t, b, closed in closings(seen):
        by_time.setdefault((t, closed), []).append(b)
    for (t, closed), bits in sorted(by_time.items()):
        names = ", ".join(TESTS[b][0] for b in bits)
        out.append(f"{t:10.0f} s  {'closed' if closed else 'OPEN AGAIN (a clearing)'}: {names}")
    if len(seen) > 1:
        out.append(f"at the end: {words(seen[-1][1], lang)}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("captures", nargs="+", help="captures with the ECU's second frame")
    a = ap.parse_args(argv)
    import ecuframe
    for path in a.captures:
        got = lines(ecuframe.read_both(path)[2])
        print(f"{os.path.basename(path)}: " + (got[0] if got else "readiness not carried"))
        for line in got[1:]:
            print("  " + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
