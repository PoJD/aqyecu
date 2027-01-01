#!/usr/bin/env python3
"""The spark and the fuel off the idle moved over CAN: one request at a time.

Written 23/12/2026 for the images whose recipe ends in `-tel9` (release 10
on; `ecu/m59tune.py`, `ecu/frames.md`). Such an
image adds a correction to its spark and fuel maps, 22 cells of whole
steps, **at nought until a request changes it**, and shows it on 0x6B6
three times a second. This tool listens, and with `--confirm` sends **one**
request on 0x6B8, listens again and says what the ECU made of it.

    python tools/ecutune.py                                  # what stands: listens alone
    python tools/ecutune.py --cell "full 4000=-1"            # what it would send
    python tools/ecutune.py --cell "full 4000=-1" --confirm --release 10
    python tools/ecutune.py --load 1 --confirm --release 10      # a numbered set
    python tools/ecutune.py --load 0 --confirm --release 10      # back to nought
    python tools/ecutune.py --keep --confirm --persistent --release 10   # for every later start
    python tools/ecutune.py --expect "full 4000=-1" --release 10    # exit 1 unless it stands so
    python tools/ecutune.py --expect own --release 17               # ... unless the image's own stands

**The cells** (`m59tune.cell_names()`): `full 3000` ... `full 6200` and
`part 2000` ... `part 5000`, the spark at full and at part throttle by the
engine speed, 0.75 degCA a step, + earlier and - later, -8 to +7; `fuel C
part` and `fuel C high`, cylinder C's fuel factor at part throttle and at
full throttle from 4,000 rpm, 1/128 (0.78 %) a step, + richer, -4 to +7 at
part throttle and 0 to +7 at full; **and from release 16 `cyl C`, cylinder
C's own spark at full load** (0.75 degCA a step, + earlier, -8 to +7; whole
from 4,000 rpm and a load of 138, nothing under 3,000 or 110; a step
earlier taken back while the guard has fallen); **and from release 21 `pace`, how
slowly the air is let go at a release of the pedal**: 0 as ever, 1 one and a
half times as slow, 2 twice (`m59try.build_pace`), in the place of `fuel 1
high`; the other three `fuel C high` are spare there, and act on nothing --
on a release before 16
the cell of `cyl C` is `fuel C low`, the fuel at full throttle to 3,000 rpm, never
moved on the car. **The names are the release's**: `--release N`, else the
code's as it stands, and a name the image heard calls otherwise is not
sent. **A CELL
moves by one step from where it stands**, by the ECU's own rule; a second
step is a second request. **Which cell, and when to stop**:
`tunestep.py`, on the captures between two requests.

**When.** The ECU takes a request before the start or with the engine
running, **the car standing and the engine at the idle or still**; else it
refuses, and says so. With the engine running this tool wants `--running`
besides. A CELL and a LOAD hold for this key cycle alone; **a KEEP makes
what stands every later start's**, and needs `--persistent`; to take one
back: `--load 0`, then a KEEP of that. **From release 17 the image begins
on a numbered set of its own, not on nought** (set 1: each cylinder's own
spark at full load, +3 / -2 / -1 / +2 for cylinders 1 / 2 / 3 / 4): there
`--load 1` is the way back to the image's own, `--load 0` is the maps
without those four, and `--expect own` holds the record to the image's.

**Accepted** only where the last two records after the frame are alike,
whole for the release 0x6B2 names, carry the request's number, are not
refused, and hold the cells asked for. Nothing is sent again by itself.

**Who runs it** (CLAUDE.md): the owner, or a session on his word for that
one request, each time -- never as a step of a routine, never on an
earlier word. `ecuclear.py`, `ecufuel.py`, `ecutry.py` and this are all
that writes to the bus here. The adapter's port is one program's: no capture runs then.
"""
import argparse
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import busframes  # noqa: E402
import canlog  # noqa: E402
import ecuclear  # noqa: E402
import ecuframe  # noqa: E402
import ecufuel  # noqa: E402
import usbtin_capture  # noqa: E402
from busframes import m59tune  # noqa: E402
from ecuframe import m59tel  # noqa: E402

#: The engine speed and the road speed up to which a request goes out with
#: the engine running: the trim's own limits (release 10's recipe).
RUNNING_RPM, STANDING_KMH = 1200, 0.5
RECIPES = os.path.join(HERE, "..", "ecu", "tune_recipes.json")


def parse_cells(text, release=None):
    """{cell's number: step} of "full 4000=-1, fuel 1 part=2"; {} of
    "nought". The names are `release`'s (`m59tune.cell_names()`)."""
    names, out = m59tune.cell_names(release), {}
    if text.strip() == "nought":
        return out
    for item in text.split(","):
        name, eq, step = item.partition("=")
        name = " ".join(name.split())
        if not eq or name not in names:
            raise ValueError(f"{item.strip()!r}: a cell is one of {', '.join(names)}, "
                             "and its step behind an =")
        out[names.index(name)] = int(step)
    return out


def own_cells(release):
    """{cell's number: step} of the set an image of `release` begins on by
    itself -- its recipe's default: nought to release 16, from release 17
    each cylinder's own spark --; None for an image that is not here."""
    sets = numbered_sets(release)
    try:
        with open(RECIPES, encoding="utf-8") as f:
            default = next(e.get("default", 0) for e in json.load(f).values() if e["release"] == release)
    except (OSError, ValueError, KeyError, StopIteration):
        return None
    return None if sets is None else {i: v for i, v in enumerate(sets[default]) if v}


def numbered_sets(release):
    """The sets of the image of `release`, 0 first, by its recipe here;
    None for one that is not."""
    try:
        with open(RECIPES, encoding="utf-8") as f:
            for entry in json.load(f).values():
                if entry["release"] == release:
                    return m59tune.sets_of(entry["sets"], m59tune.named_as(release, entry.get("code")))
    except (OSError, ValueError, KeyError):
        pass
    return None


def frame(op, number, *args):
    """The slcan command: `t`, 0x6B8, eight bytes."""
    return b"t%03X8%s" % (m59tel.CLEAR_ID,
                          m59tune.request(op, number, *args).hex().upper().encode())


def state(path, after=None):
    """What a capture says from `after` seconds on: dict(new -- whether
    0x6B6 is there --, release by the last whole 0x6B2 or None, records --
    [(t, `m59tune.read()`'s)] of every one shown --, alike -- how many at
    the end are the same --, trials -- `busframes.trials()`', the kept setting heard --, rpm the
    largest or None, kmh the largest)."""
    empty = dict(new=False, release=None, records=[], alike=0, trials=[], rpm=None, kmh=0.0, end=0.0)
    if not os.path.getsize(path):
        return empty
    frames = canlog.parse_file(path)
    if not frames:
        return empty
    t0 = frames[0].ts_ms
    late = lambda t: after is None or t > after  # noqa: E731
    _, bursts, second = ecuframe.read_both(path, frames)
    release = next((s["release"] for t, s in reversed(ecuframe.fuel_status(path, frames))
                    if s.get("version") == 6 and s["whole"]), None)
    kmh = [(f.data[2] | f.data[3] << 8) * 0.005 for f in frames
           if f.can_id == 0x1A0 and len(f.data) >= 4 and f.data[1] & 0x43 == 0x40
           and late((f.ts_ms - t0) / 1000.0)]
    records = [] if release is None else [
        (t, r) for t, r in busframes.tuning_records(second, release) if late(t)]
    alike = 0
    for _, r in reversed(records):
        if r != records[-1][1]:
            break
        alike += 1
    return dict(new=busframes.is_new(second), release=release, records=records, alike=alike,
                trials=[(t, r) for t, r in busframes.trials(second, heard=True) if late(t)],
                rpm=max((v for t, v in bursts if late(t)), default=None),
                kmh=max(kmh, default=0.0), end=(frames[-1].ts_ms - t0) / 1000.0)


def words(s):
    if not s["new"]:
        return "no 0x6B6"
    if s["release"] is None:
        return "no whole 0x6B2: the image's release is not known"
    if not s["records"]:
        return f"release {s['release']}; the tuning's record not seen"
    return (f"release {s['release']}; {m59tune.words(s['records'][-1][1])}; the last "
            f"{s['alike']} records alike; "
            + ("no 0x280" if s["rpm"] is None else f"{s['rpm']:.0f} /min"))


def refusal(s, release=None):
    """Why nothing is made of what was heard, or None."""
    if not s["new"]:
        return ("no 0x6B6 on the bus -- this image has no tuning over CAN (a recipe "
                "ending in -tel9), or the ignition is off")
    if s["release"] is None:
        return "no whole 0x6B2: the release the record is held to is not known"
    if release is not None and s["release"] != release:
        return f"0x6B2 names release {s['release']}, not {release}"
    if not s["records"] or s["alike"] < 2:
        return "the tuning's record was not seen twice alike"
    if not s["records"][-1][1]["whole"]:
        return "the tuning's record is not whole: its state is not known"
    return None


def not_now(s, running):
    """Why a request is not sent in this state, or None."""
    if s["rpm"] is None:
        return "no 0x280: the engine's speed is not known"
    if s["kmh"] > STANDING_KMH:
        return f"the car is moving ({s['kmh']:.1f} km/h): the ECU would refuse it"
    if s["rpm"] > RUNNING_RPM:
        return f"the engine is not at the idle ({s['rpm']:.0f} /min): the ECU would refuse it"
    if s["rpm"] and not running:
        return f"the engine is running ({s['rpm']:.0f} /min): that needs --running"
    return None


#: How long is listened in all where the first listening leaves the answer
#: open, and the slice it goes on by. With the engine stopped the adapter
#: catches a page of 0x6B6 every 1.4 s and at the worst once in 7 s (`133`,
#: 25/12/2026), and the ECU takes a request in up to 2 s behind the frame:
#: two records alike -- and for `ecutry.py` two settings alike, the kept one
#: off another page -- need not be there in the 8 s of `--listen` and
#: `--wait`. That night `ecutry.py --stand 0` said NO ANSWER of a request
#: the ECU had taken.
LONGEST_S, MORE_S = 30.0, 2.0


def heard(ser, path, seconds, clock, enough, lines=(), after=None):
    """(the lines, the adapter's answers, `state()`, the seconds listened):
    listens `seconds` and on, `MORE_S` at a time and `LONGEST_S` at the
    most, until `enough(state)`. `lines`: what was heard before, written to
    `path` in front; `after`: the state from that second of it on."""
    more, answers = ecuclear.listen(ser, seconds, clock)
    while True:
        ecufuel.write(list(lines) + more, path)
        s = state(path, after=after)
        if enough(s) or seconds >= LONGEST_S:
            return more, answers, s, seconds
        m, a = ecuclear.listen(ser, MORE_S, clock)
        more, answers, seconds = more + m, answers + a, seconds + MORE_S


def waited_words(waited, wait_s):
    """What is said of a listening that went on past `wait_s`."""
    return f" (listened {waited:.0f} s for it)" if waited > wait_s else ""


def settled(word):
    """Whether a verdict's word is the ECU's own answer to the request --
    the others may only say that it has not been heard yet."""
    return word in ("accepted", "refused")


def verdict(before, after, op, number, cells):
    """(word, what happened): "accepted", "refused", "not taken in", "no
    answer" or "odd". `cells`: what must stand, None where not known."""
    if after["alike"] < 2:
        return "no answer", "no two records alike since the frame -- is the ECU still sending?"
    if after["release"] != before["release"]:      # (the audit's A037.3b: a cell is not the same one in each)
        return "odd", (f"release {before['release']} was asked and release {after['release']} answers: "
                       "read the capture")
    old, new = before["records"][-1][1], after["records"][-1][1]
    if not new["whole"]:
        return "odd", "the record is not whole: read the capture"
    if new["number"] != number:
        return (("not taken in", "the record stands as before: the ECU did not take the frame in")
                if new == old else
                ("odd", "the record changed without this request's number: read the capture"))
    if new["refused"]:
        return "refused", ("the ECU refused it: the car moving, the engine off the idle, a step "
                           "of more than one, or a value out of its limits; what stood stands")
    kind = "KEPT" if op == m59tune.OP_KEEP else "TEMP"
    if new["kind"] != kind or (cells is not None and new["cells"] != list(cells)):
        return "odd", "the request's number, but not what it asked for: read the capture"
    return "accepted", m59tune.words(new)


def session(ser, ask, confirm, path, listen_s=ecuclear.LISTEN_S, wait_s=ecuclear.LISTEN_S, out=sys.stdout,
            clock=time.monotonic, expect=None, persistent=False, running=False,
            release=None):
    """Listens, sends `ask` -- None, ("cell", number, step), ("load", set)
    or ("keep",) -- when `confirm` and nothing stands against it, listens
    again. The exit code: 0 accepted, or nothing asked for and nothing in
    the way, or as `expect` ({cell: step}); 1 sent and not accepted, or
    not as expected; 2 not sent."""
    lines, _, before, _ = heard(ser, path, listen_s, clock, lambda s: refusal(s, release) is None)
    print(f"before: {words(before)}", file=out)
    why = refusal(before, release)
    if why is not None:
        print(f"{'NOT AS EXPECTED' if expect is not None else 'NOT SENT'}: {why}", file=out)
        return 1 if expect is not None else 2
    now = before["records"][-1][1]
    if ask is None:
        if expect is None:
            return 0
        meant, here = m59tune.cell_names(release), m59tune.cell_names(before["release"])
        other = [meant[i] for i in expect if meant[i] != here[i]]
        if other:                                  # (A037.3a: "pace" read as release 20's fuel 1 high)
            print(f"NOT AS EXPECTED: release {before['release']} has no {', '.join(other)}", file=out)
            return 1
        same = now["cells"] == [expect.get(i, 0) for i in range(m59tune.CELLS)]
        print("AS EXPECTED" if same else "NOT AS EXPECTED: other cells stand", file=out)
        return 0 if same else 1
    names, cells = m59tune.cell_names(before["release"]), list(now["cells"])
    if ask[0] == "cell":
        op, args = m59tune.OP_CELL, ask[1:]
        cell, step = args
        least, most = m59tune.limits(cell, before["release"])
        if m59tune.paces(before["release"]) and cell == m59tune.PACE_CELL:
            most = m59tune.PACE_MOST
        if names[cell] != m59tune.cell_names(release)[cell]:
            why = (f"on release {before['release']} that cell is {names[cell]}: say which image the name "
                   "is for, --release N")
        elif m59tune.paces(before["release"]) and cell in m59tune.SPARE_CELLS:
            why = f"{names[cell]} acts on nothing in release {before['release']}"
        elif not least <= step <= most:
            why = f"{names[cell]} goes from {least:+d} to {most:+d}"
        elif abs(step - cells[cell]) != 1:
            why = (f"{names[cell]} stands at {cells[cell]:+d}: a request moves it by one step, "
                   "no more and no less")
        cells[cell] = step
        what = f"{names[cell]} {now['cells'][cell]:+d} -> {step:+d}"
    elif ask[0] == "load":
        op, args = m59tune.OP_LOAD, (ask[1], 0)
        sets = numbered_sets(before["release"])
        if sets is not None and not 0 <= ask[1] < len(sets):
            why = f"release {before['release']} has the sets 0 to {len(sets) - 1}"
        cells = None if sets is None or why else list(sets[ask[1]])
        what = f"set {ask[1]}" + (" (nought)" if not ask[1] else "")
    else:
        op, args = m59tune.OP_KEEP, (0, 0)
        what = "a KEEP: what stands now, for every later start"
        if not persistent:
            why = "a KEEP changes every later start: it needs --persistent besides --confirm"
    why = why or not_now(before, running)
    if why is not None:
        print(f"NOT SENT: {why}", file=out)
        return 2
    number = now["number"] % 255 + 1
    send = frame(op, number, *args)
    if not confirm:
        print(f"{what}\nnothing sent (no --confirm); with it: {send.decode()}", file=out)
        return 0
    cut = before["end"]
    ser.write(send + ecuclear.CR)
    ser.flush()
    _, answers, after, waited = heard(
        ser, path, wait_s, clock, lambda s: settled(verdict(before, s, op, number, cells)[0]),
        lines, cut)
    print(f"sent {send.decode()} ({what}; request {number}) at {cut:.2f} s of the capture; "
          "the adapter: " + ("took it" if "z" in answers else
                             "REFUSED it (BEL)" if "BEL" in answers else
                             "no answer to the command"), file=out)
    print(f"after:  {words(after)}" + waited_words(waited, wait_s), file=out)
    word, said = verdict(before, after, op, number, cells)
    print(f"{word.upper()}: {said}", file=out)
    return 0 if word == "accepted" else 1


def options(ap):
    """The options of every tool that sends one request (`ecutry.py` too)."""
    ap.add_argument("--confirm", action="store_true",
                    help="send the one request (on the owner's word, each time)")
    ap.add_argument("--running", action="store_true",
                    help="the engine may run, the car standing at the idle")
    ap.add_argument("--release", type=int, metavar="N",
                    help="nothing sent to an image of another release")
    ap.add_argument("--port", help="serial port, e.g. COM5 (default: autodetect)")
    ap.add_argument("--listen", type=float, default=ecuclear.LISTEN_S, metavar="S")
    ap.add_argument("--wait", type=float, default=ecuclear.LISTEN_S, metavar="S")
    ap.add_argument("--out", metavar="FILE", help="keep what was heard as a capture")


def at_the_adapter(a, run):
    """`run(ser, path)` on the USBtin opened by `options()`' arguments:
    listening only but with `--confirm`; its exit code."""
    usbtin_capture.require_serial()
    port = a.port or usbtin_capture.find_port()
    path = a.out or tempfile.NamedTemporaryFile(suffix="_z1.txt", delete=False).name
    try:
        with usbtin_capture.serial.Serial(port, baudrate=115200, timeout=0.1) as ser:
            ser.write(b"C" + ecuclear.CR)    # a channel left open: not checked
            ser.flush()
            time.sleep(0.1)
            ser.reset_input_buffer()
            usbtin_capture.command(ser, usbtin_capture.BITRATE_CMD)
            usbtin_capture.command(ser, b"Z1")
            usbtin_capture.command(ser, b"O" if a.confirm else b"L")
            print(f"USBtin on {port}, 500 kbit/s, "
                  + ("NORMAL -- this node ACKs the bus and may send" if a.confirm
                     else "LISTEN ONLY -- nothing can be sent"))
            try:
                code = run(ser, path)
            finally:
                ser.write(b"C" + ecuclear.CR)
                ser.flush()
                time.sleep(0.1)
                usbtin_capture.report_flags(usbtin_capture.read_flags(ser))
    finally:
        if not a.out and os.path.exists(path):
            os.remove(path)
    if a.out:
        print(f"the frames heard: {a.out}")
    return code


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    what = ap.add_mutually_exclusive_group()
    what.add_argument("--cell", metavar="NAME=STEP", help='one cell to a step, "full 4000=-1"')
    what.add_argument("--load", type=int, metavar="SET",
                      help="a numbered set of the image's; 0 is nought")
    what.add_argument("--keep", action="store_true",
                      help="what stands now for every later start (needs --persistent)")
    what.add_argument("--expect", metavar="CELLS",
                      help='listening alone: exit 1 unless these cells stand, "NAME=STEP, ...", '
                           '"nought", or "own": what the image of --release begins on by itself '
                           "(release 17: each cylinder's own spark)")
    ap.add_argument("--persistent", action="store_true", help="--keep: meant so")
    options(ap)
    a = ap.parse_args(argv)
    ask = expect = None
    try:
        if a.cell:
            cells = parse_cells(a.cell, a.release)
            if len(cells) != 1:
                raise ValueError("one cell a request")
            ask = ("cell", *next(iter(cells.items())))
        elif a.load is not None:
            ask = ("load", a.load)
        elif a.keep:
            ask = ("keep",)
        elif a.expect and a.expect.strip() == "own":
            expect = own_cells(a.release)
            if expect is None:
                raise ValueError("--expect own: say which image, --release N, one whose recipe is here")
        elif a.expect:
            expect = parse_cells(a.expect, a.release)
    except ValueError as e:
        ap.error(str(e))
    if a.confirm and ask is None:
        ap.error("--confirm sends a request: --cell, --load or --keep")
    if a.confirm and a.release is None:
        ap.error("--confirm sends: say which image it is for, --release N (0x6B2 names it when listening)")
    return at_the_adapter(a, lambda ser, path: session(
        ser, ask, a.confirm, path, a.listen, a.wait, expect=expect, persistent=a.persistent,
        running=a.running, release=a.release))


if __name__ == "__main__":
    sys.exit(main())
