"""Choose the fuel factor's four idle bytes over CAN, through the USBtin,
before the engine starts.

For an image that takes the request -- a recipe ending in `-tel5`, built
20/12/2026 (ecu/README.md, *The idle's four bytes chosen over CAN*; the
audit's A012.5): with the ignition on and the engine not yet started, the
ECU sends 0x6B2 every 160 ms -- the four bytes its maps' rows of 800 and
1,000 rpm will hold, whether they are a request's or the image's own --
and takes a request on 0x6B8 (b0 'F', where the clearing's is 'C').
**Once the crank turns nothing is taken and 0x6B2 stops; the bytes hold
until the ECU's next reset** (the ignition off), and then the image's own
come back.

    python tools/ecufuel.py                       # listens: what the ECU will use
    python tools/ecufuel.py --set 1=132 2=126 3=138 4=134 --confirm --out sel_z1.txt
    python tools/ecufuel.py --restore --confirm   # the image's own four back

**It sends one frame, once, and only with --confirm** (and --set or
--restore). Without it the adapter is opened listen-only and nothing is
sent. With it the tool

1. listens (--listen seconds): 0x6B2 must be there (an image that takes
   the request, the ignition on, the engine not started since), the
   engine not turning (0x280's engine speed 0 throughout); it prints the
   four bytes by cylinder and whose they are;
2. sends the frame, numbered one more than the request accepted last
   (never 0, so never taken for the same one again);
3. listens again (--wait seconds) and says which it was: **accepted**
   (0x6B2 carries the four, active, its number accepted), **refused** (its
   number taken, the refused bit set, the four as before -- a byte out of
   124-140, an unknown operation), **not taken in** (0x6B2 as before) or
   **no answer** (no 0x6B2 since). Accepted only where the last two
   statuses heard are alike and carry the four sent (the audit's
   A012-CAN: requested and confirmed told apart). Exit 0 only for it.

The bytes are given by cylinder, all four (`C=V`, V 124 to 140, 128 =
1.0: `cylfuel.py`'s own range and steps); the wire carries them in the
firing order 1, 3, 4, 2. What a set is expected to do is `cylfuel.py
predict --idle ...`'s, read before it is sent. The frames heard are kept
as a capture of its own with --out (the recorder's format). The port is
the adapter's: this cannot run beside usbtin_capture.py -- the capture
starts once this has closed it, before the engine is started.

**An image ending in `-tel6`** (ecu/README.md, *The idle's four bytes
saved*; the audit's tel6 brief) is told by its status's format, 6, and
gets requests of its own, with a CRC (`m59tel.request6`):

    python tools/ecufuel.py                       # listens: the four, their source, the lock
    python tools/ecufuel.py --set 1=130 2=128 3=128 4=130 --confirm
    python tools/ecufuel.py --save 1=128 2=130 3=136 4=134 --confirm --persistent
    python tools/ecufuel.py --restore --confirm --persistent
    python tools/ecufuel.py --expect saved 1=128 2=130 3=136 4=134

SET holds for this key cycle (TEMP); **SAVE keeps the four in the ECU's
retained RAM for every later start until a RESTORE** (SAVED), and
RESTORE deletes them (IMAGE now and at every later start) -- **both need
--persistent besides --confirm**, and neither is sent to a format 5
image. The ECU judges a request only while its status is not locked
(the crank has not turned since a quiet key-on, 2 s); each byte 124 to
140 and the four together 496 to 544 (a mean of 124 to 136), checked
here before anything is sent. It drops a frame with a wrong CRC or the
number 0 unanswered, re-sends its status for the number it processed
last, and refuses (its number taken, bit 3 set, the selection as it
was) a request while locked, an operation it does not know, a byte or a
sum out of range, a RESTORE with bytes, or a SAVE or RESTORE whose
record does not read back. **Accepted** only on two fresh statuses
alike after the frame, carrying its number, not refused, the source the
operation gives (TEMP, SAVED, IMAGE), the release heard before it and
the four sent; anything else is said as it is, never retried. Retention
is shown only by a later key-on with nothing sent (`--expect`). The
display's number (CylConfig: a digit a cylinder in the order 1, 2, 3, 4,
its step from the image's own four, 5555 being those; `m59tel.cylconfig`)
names a four only within four steps of them -- of B's 1=128 2=128 3=138
4=134 on every release to 10, of the four in the image's maps from
release 11 --: a set with a byte further off, F's 3=128 among them, needs
--unshown, and is said to read a 1 or a 9 there, which stand for four
steps and more (the converter's 9.1; to its 9.0 no number at all).

**An image ending in `-tel8`** (ecu/README.md, *The idle's bytes trimmed
by the ECU*) is told by the release its status names
(`ecuframe.trims`): **the ECU trims the four itself**, IMAGE is the
ECU's own source and carries the four the trim has reached, and the
requests are the switch:

    python tools/ecufuel.py --expect image                       # the ECU's own, whatever four
    python tools/ecufuel.py --expect image 1=128 2=128 3=138 4=134 --release 6   # and that image
    python tools/ecufuel.py --save 1=128 2=128 3=138 4=134 --confirm --persistent   # the trim off, these four
    python tools/ecufuel.py --fix --confirm --persistent         # the trim off, the image's own four
    python tools/ecufuel.py --restore --confirm --persistent     # the trim on again, from the image's four
    python tools/ecufuel.py --set 1=130 2=128 3=128 4=130 --confirm --running    # the engine running

A SET, a SAVE and a FIX switch the trim off (a SET for this key cycle,
the other two for every later start); a RESTORE switches it on again and
forgets what it had learnt. **FIX** carries no bytes: the ECU saves the
image's own four (the request the converter's gesture sends). **With the
engine running the ECU takes a SET alone, and this tool sends it only
with --running** besides --confirm -- the four change under the running
engine within a pass; every other request is refused there, as before
the start once the status is locked, **and from release 5 a SET too
unless the car stands and the engine is at the idle** (the trim's own
limits of road speed and engine speed). **`--release N` holds a status
to the image expected** (the audit's A016.4): another release, a status
that is not whole or none at all, and nothing is sent, and a listening
`--expect` is not as expected. **A status that turns FALLBACK with the
engine running** on such an image is the ECU's word that its own status
failed its CRC (release 5 on; from release 6 also when the ECU's own
set-up had cleared the status's object, the audit's A017.1): the
image's four in force, the trim off until the next key-on, the kept
record untouched.

**Who runs it** (CLAUDE.md): the owner, or a session on his word, each
time -- never as a step of a routine. With `ecuclear.py --confirm` it is
the only thing in this repository that writes to the bus.
"""
import argparse
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import canlog  # noqa: E402
import ecuclear  # noqa: E402
import ecuframe  # noqa: E402
import usbtin_capture  # noqa: E402
from ecuframe import m59tel  # noqa: E402
import m59bus  # noqa: E402
import m59img  # noqa: E402

CR = ecuclear.CR
CYL = (1, 3, 4, 2)                       # the firing order: the wire's order


def parse_set(items):
    """{cylinder: byte} of `C=V` for all four cylinders, each 124 to 140."""
    out = {}
    for item in items:
        c, sep, v = item.partition("=")
        if not sep or not c.strip().isdigit() or int(c) not in CYL:
            raise ValueError(f"{item!r}: a cylinder 1 to 4, '=', a byte")
        try:
            b = int(v)
        except ValueError:
            raise ValueError(f"{item!r}: the byte is a whole number") from None
        if not m59tel.FUEL_LOW <= b <= m59tel.FUEL_HIGH:
            raise ValueError(f"{item!r}: {b} is outside {m59tel.FUEL_LOW} to "
                             f"{m59tel.FUEL_HIGH} -- the ECU would refuse it")
        if int(c) in out:
            raise ValueError(f"cylinder {c} given twice")
        out[int(c)] = b
    if sorted(out) != sorted(CYL):
        raise ValueError("all four cylinders: 1=V 2=V 3=V 4=V")
    return out


def parse_expect(items):
    """(kind, {cylinder: byte} or None) of --expect: own or set and four
    (format 5); image or fallback alone, temp or saved and four (format
    6)."""
    kind, rest = items[0].lower(), items[1:]
    if kind in ("own", "set", "temp", "saved"):
        return kind, parse_set(rest)
    if kind == "image" and rest:
        # a trimming image's own source carries the four the trim has reached
        return kind, parse_set(rest)
    if kind in ("image", "fallback"):
        if rest:
            raise ValueError(f"--expect {kind} takes no bytes: the ECU reports the image's own")
        return kind, None
    raise ValueError("--expect own|set (format 5) or image|temp|saved|fallback "
                     "(format 6), then the four where they are a request's")


def frame(op, four, number):
    """The slcan command: `t`, 0x6B8, eight bytes (`m59tel.request3`, or
    `request6` for a format 6 operation)."""
    data = (m59tel.request6(op, four or None, number) if op in m59tel.OPS8
            else m59tel.request3(op, four, number))
    return b"t%03X8%s" % (m59tel.CLEAR_ID, data.hex().upper().encode())


def by_cylinder(four):
    """`1=V 2=V 3=V 4=V` of four bytes in the firing order, the cylinders
    in their own order."""
    named = dict(zip(CYL, four))
    return " ".join(f"{c}={named[c]}" for c in sorted(named))


def own_of(release):
    """The four the display's number is counted from, in the firing order:
    the image's own from release 11 on, which sends them; None (set B's)
    before."""
    return m59img.own_idle(release) if release >= m59bus.OWN_RELEASE else None


def shown(four, release=0):
    """The display's number for four bytes in the firing order on an image
    of this release, or why it has none."""
    n = m59tel.cylconfig(four, own_of(release))
    whose = "the image's own" if own_of(release) else "B's"
    if n is None:
        return f"the display shows no number (a byte more than 4 steps from {whose})"
    if not m59tel.display_unclipped(four, own_of(release)):
        return (f"the display shows {n}, a 1 or a 9 in it for a byte more than 4 "
                f"steps from {whose} (no number to the converter's 9.0)")
    return f"the display shows {n}"


def words6(status, n=None, rpm=None):
    """One line for a format 6 status (any other: `words()`'s)."""
    if status is None or status["version"] != 6:
        return words(status, n, rpm)
    extra = []
    if status["locked"]:
        extra.append("LOCKED")
    if status["number"]:
        extra.append(f"request {status['number']} "
                     + ("refused" if status["rejected"] else "processed") + " last")
    elif status["rejected"]:
        extra.append("refused bit with no request (read the capture)")
    if not status["whole"]:
        extra.append("ITS CRC IS WRONG")
    tail = (f"; the last {n} of 0x{m59tel.CAN_ID3:03X} alike" if n is not None else "") + (
        "" if rpm is None else f", {rpm:.0f} /min")
    return (f"{by_cylinder(status['four'])} {status['source']}"
            + (", " + ", ".join(extra) if extra else "")
            + f" ({shown(status['four'], status['release'])}), release {status['release']}, format 6{tail}")


def write(lines, path):
    """The slcan lines heard, as a capture in the recorder's format."""
    with open(path, "w", newline="\n", encoding="ascii") as fh:
        fh.write("".join(line + "\n" for line in lines))


def state(path, after=None):
    """(the last 0x6B2's status or None, how many 0x6B2 the same as it at
    the end, the largest engine speed 0x280 carried or None) of the frames
    in `path`; with `after`, of those after that second alone."""
    if not os.path.getsize(path):
        return None, 0, None
    frames = canlog.parse_file(path)
    cut = -1.0 if after is None else after
    seen = [s for t, s in ecuframe.fuel_status(path, frames) if t > cut]
    _, bursts, _ = ecuframe.read_both(path, frames)
    rpm = max((v for t, v in bursts if t > cut), default=None)
    same = 0
    for s in reversed(seen):
        if s != seen[-1]:
            break
        same += 1
    return (seen[-1] if seen else None), same, rpm


def words(status, n=None, rpm=None):
    """One line for a status."""
    if status is None:
        return "no 0x6B2"
    four = " ".join(f"{c}={v}" for c, v in sorted(zip(CYL, status["bytes"])))
    whose = ("a request's" if status["active"] and status["sum_ok"]
             else "the image's own" if not status["active"]
             else "a request's, but its sum is wrong: the image's maps are read")
    extra = []
    if status["rejected"]:
        extra.append(f"request {status['taken']} refused")
    if status["accepted"]:
        extra.append(f"request {status['accepted']} accepted last")
    tail = (f"; the last {n} of 0x{m59tel.CAN_ID3:03X} alike" if n is not None else "") + (
        "" if rpm is None else f", {rpm:.0f} /min")
    return (f"{four} ({whose}" + (", " + ", ".join(extra) if extra else "") + ")"
            + f", version {status['version']}{tail}")


#: An operation by its name, from either format's number (main gives names).
KINDS = {m59tel.FUEL_SET: "set", m59tel.FUEL_RESTORE: "restore",
         m59tel.OP_SET: "set", m59tel.OP_SAVE: "save", m59tel.OP_RESTORE: "restore",
         m59tel.OP_FIX: "fix"}


def other_release(status, release):
    """None when the status names `release` (None: any) -- else what it
    names instead: a tool that expects one image's status does not take
    another's for it, whatever its source and four."""
    if release is None:
        return None
    if status is None:
        return f"no 0x{m59tel.CAN_ID3:03X} on the bus: release {release} was asked for"
    if status["version"] != m59tel.STATUS6 >> 4:
        return (f"0x6B2 is a format {status['version']} status, which names no "
                f"release: release {release} was asked for")
    if not status["whole"]:
        return f"0x6B2's CRC is wrong: its release is not known ({release} asked for)"
    if status["release"] != release:
        return (f"0x6B2 names release {status['release']}, not {release}: "
                "another image answers")
    return None


def refusal(status, n, rpm, kind=None, running=False):
    """Why nothing may be sent (or, listening, nothing read) -- None when
    nothing is in the way. `kind`: the operation asked for, "set",
    "save", "restore", "fix" or None. A format 6 status is read with the
    engine running too (locked, for display and logging); a request needs
    it still and not locked -- but a SET to a trimming image (`...-tel8`)
    with `running`, which needs the engine turning."""
    if status is None:
        return (f"no 0x{m59tel.CAN_ID3:03X} on the bus -- this image takes no "
                "selection (a recipe ending in -tel5, -tel6, -tel7 or -tel8), the ignition is "
                "off, or a -tel5 image's engine has started since its reset "
                "(its 0x6B2 stops then)")
    six = status["version"] == m59tel.STATUS6 >> 4
    trims = six and ecuframe.trims(status)
    if kind == "fix" and not trims:
        return ("FIX is a -tel8 image's request (the ECU trims the four itself): "
                "this status names no such release")
    if running:
        if kind != "set" or not trims:
            return ("--running is for a SET to a -tel8 image: with the engine "
                    "running it takes nothing else, and no other image takes anything")
        if rpm is None:
            return "no 0x280: the engine's speed is not known"
        if not rpm:
            return "--running, and the engine is not turning: send it without"
        if not status["whole"]:
            return "0x6B2's CRC is wrong: its state is not known"
        return None
    if rpm is None and (kind is not None or not six):
        return "no 0x280: the engine's speed is not known"
    if rpm and (kind is not None or not six):
        return (f"the engine is turning ({rpm:.0f} /min): the ECU takes a "
                "request only before the start"
                + (" -- but a SET, with --running" if trims and kind == "set" else ""))
    if six:
        if not status["whole"]:
            return "0x6B2's CRC is wrong: its state is not known"
        if status["locked"] and kind is not None:
            return ("0x6B2 says LOCKED: the crank has turned since the last "
                    "quiet key-on (or the ECU reset itself, or its kept "
                    "memory held what it cannot vouch for) -- nothing is "
                    "judged; ignition off, then on, 2 s with the engine still")
        return None
    if status["version"] != m59tel.STATUS >> 4:
        return f"0x6B2 says version {status['version']}, not {m59tel.STATUS >> 4} or 6"
    if kind == "save":
        return "a format 5 image keeps nothing: SAVE is a -tel6 image's (--set alone)"
    return None


def verdict(before, after, number, four, same=2):
    """(word, what happened): "accepted", "refused", "not taken in",
    "no answer"; "accepted" only on two statuses alike at the end
    (`same`), and on the four sent read back."""
    if after is None:
        return "no answer", "no 0x6B2 since the frame -- is the ECU still before the start?"
    if after["version"] != before["version"]:
        return "odd", (f"0x6B2 turned from format {before['version']} to "
                       f"{after['version']}: read the capture")
    if after["accepted"] == number and after["taken"] == number and same < 2:
        return "odd", "its number accepted on one status alone: read the capture"
    if after["accepted"] == number and after["taken"] == number:
        want = tuple(four) if four is not None else None
        if want is None and not after["active"]:
            return "accepted", "the image's own four are back"
        if want is not None and after["active"] and after["bytes"] == want and after["sum_ok"]:
            return "accepted", "the ECU will use these four from the start"
        return "odd", "its number accepted, the four not what was sent: read the capture"
    if after["taken"] == number and after["rejected"]:
        return "refused", "the ECU took the request and refused it: the four stand as before"
    if after == before:
        return "not taken in", "0x6B2 as before: the ECU did not take the frame in"
    return "odd", "0x6B2 changed otherwise: read the capture"


def verdict6(before, after, n, op, number, wire):
    """(word, what happened) for a format 6 request. **What the last
    status says is read only once it can be** (the audit's X05.1): format
    6, whole, of the release heard before, and the last two alike -- else
    "unknown", never "not taken in" on a status nothing vouches for.
    "accepted" only on
    two fresh statuses alike (`n`), whole, carrying its number, not
    refused, the source the operation gives, the release heard before
    and the four sent (RESTORE: the image's own, as the ECU reports
    them); "refused" on its number with bit 3, the selection as before;
    "not taken in", "no answer"; "unknown" for anything else."""
    if after is None:
        return "no answer", "no 0x6B2 since the frame -- is the ignition still on?"
    if after["version"] != 6:
        return "unknown", (f"the last 0x6B2 is a format {after['version']} status: "
                           "read the capture")
    if not after["whole"]:
        return "unknown", "the last status's CRC is wrong: what it says is not read"
    if after["release"] != before["release"]:
        return "unknown", (f"the release changed ({before['release']} -> "
                           f"{after['release']}): another image answered?")
    if n < 2:
        return "unknown", "one fresh status alone, not two alike: read the capture"
    if after["number"] != number:
        if (after["number"], after["four"], after["source"]) == (
                before["number"], before["four"], before["source"]):
            return "not taken in", ("0x6B2 as before: the ECU did not take the "
                                    "frame in (dropped: its CRC, or another frame "
                                    "came first)")
        return "unknown", "0x6B2 changed without this request's number: read the capture"
    if after["rejected"]:
        if (after["source"], after["four"]) == (before["source"], before["four"]):
            return "refused", ("the ECU took the request and refused it: the "
                               "selection stands as before")
        return "unknown", "refused, and the selection changed: read the capture"
    want_src = {m59tel.OP_SET: "TEMP", m59tel.OP_SAVE: "SAVED",
                m59tel.OP_RESTORE: "IMAGE", m59tel.OP_FIX: "SAVED"}[op]
    if after["source"] != want_src:
        return "unknown", (f"its number accepted, the source {after['source']}, "
                           f"not {want_src}: read the capture")
    if wire is not None and after["four"] != tuple(wire):
        return "unknown", "its number accepted, the four not what was sent: read the capture"
    trims = ecuframe.trims(after)
    if trims and op != m59tel.OP_SAVE:
        return "accepted", {
            m59tel.OP_SET: "the ECU uses these four for this key cycle, the trim "
                           "off until the ignition goes off",
            m59tel.OP_FIX: "the image's own four saved in the ECU: these from "
                           "now on and at every later key-on, the trim off "
                           "until a RESTORE",
            m59tel.OP_RESTORE: "the ECU's own again: the image's four now, the "
                               "trim running from them, what it had learnt "
                               "forgotten"}[op]
    return "accepted", {
        m59tel.OP_SET: "the ECU will use these four from the start, for this "
                       "key cycle alone",
        m59tel.OP_SAVE: "saved in the ECU: these four from the start, now and "
                        "at every later key-on until a RESTORE"
                        + (", the trim off" if trims else "") + " -- shown only "
                        "by a later key-on with nothing sent (--expect saved ...)",
        m59tel.OP_RESTORE: "the saved four deleted: the image's own now and at "
                           "every later key-on"}[op]


def as_expected6(status, n, expect):
    """None when a format 6 status is `expect` -- (the source, the four by
    cylinder or None for IMAGE and FALLBACK, which the ECU reports as the
    image's own): two alike at the end, whole, that source, those four;
    else what differs."""
    kind, four = expect
    if n < 2:
        return "fewer than two statuses alike at the end"
    if not status["whole"]:
        return "its CRC is wrong"
    if status["source"] != kind.upper():
        return f"the source is {status['source']}"
    if four is not None and status["four"] != tuple(four[c] for c in CYL):
        return f"the four are {by_cylinder(status['four'])}"
    return None


def as_expected(status, n, expect):
    """None when the status is `expect` -- ("own" or "set", the four by
    cylinder): the last two 0x6B2 alike, the sum right, active for "set"
    and not for "own", the four the same; else what differs (the audit's
    A013.4: a listen-only exit of nought does not by itself say which
    four the ECU holds)."""
    kind, four = expect
    want = tuple(four[c] for c in CYL)
    if n < 2:
        return "fewer than two statuses alike at the end"
    if not status["sum_ok"]:
        return "its sum is wrong"
    if status["active"] != (kind == "set"):
        return ("active: a request's four" if status["active"]
                else "not active: the image's own four")
    if status["bytes"] != want:
        return "the four are " + " ".join(f"{c}={v}" for c, v in
                                          sorted(zip(CYL, status["bytes"])))
    return None


def session(ser, op, four, confirm, path, listen_s=2.0, wait_s=2.0,
            out=sys.stdout, clock=time.monotonic, expect=None,
            persistent=False, unshown=False, running=False, release=None):
    """Listens, sends the request when `confirm` and nothing refuses it,
    listens again. Returns the exit code: 0 accepted (or nothing asked
    for and nothing in the way -- and, listening with `expect`, the
    status as expected), 1 sent and not accepted (or not as expected),
    2 not sent. On a format 6 image (`session6`) SAVE, RESTORE and FIX
    need `persistent`, a set the display cannot show `unshown`; a SET to
    a trimming image with the engine running `running`. `release`: the
    release the status must name (format 6) -- another, or none, and
    nothing is sent and nothing is as expected (the audit's A016.4)."""
    kind = KINDS.get(op, op)
    lines, _ = ecuclear.listen(ser, listen_s, clock)
    write(lines, path)
    before, n, rpm = state(path)
    six = before is not None and before["version"] == m59tel.STATUS6 >> 4
    print(f"before: {(words6 if six else words)(before, n, rpm)}", file=out)
    wrong = other_release(before, release)
    if wrong is not None:
        print(("NOT SENT: " if kind is not None else "NOT AS EXPECTED: ") + wrong,
              file=out)
        return 2 if kind is not None else 1
    why = refusal(before, n, rpm, kind, running)
    if why is None and expect is not None and (expect[0] in ("own", "set")) == six:
        why = (f"--expect {expect[0]} is for a format "
               f"{5 if six else 6} status, this one is {before['version']}")
    if why is not None:
        print(f"NOT SENT: {why}", file=out)
        return 2
    if six:
        op = {None: None, "set": m59tel.OP_SET, "save": m59tel.OP_SAVE,
              "restore": m59tel.OP_RESTORE, "fix": m59tel.OP_FIX}[kind]
        return session6(ser, op, four, confirm, path, lines, before, n, out,
                        clock, expect, persistent, unshown, wait_s)
    op = {None: None, "set": m59tel.FUEL_SET, "restore": m59tel.FUEL_RESTORE}[kind]
    if op is None:
        if expect is None:
            return 0
        differs = as_expected(before, n, expect)
        if differs is None:
            print("AS EXPECTED: the image's own four, not active, the last "
                  "two statuses alike" if expect[0] == "own" else "AS EXPECTED: the request's four, active, the last two "
                  "statuses alike", file=out)
            return 0
        print(f"NOT AS EXPECTED: {differs}", file=out)
        return 1
    wire = None if op == m59tel.FUEL_RESTORE else tuple(four[c] for c in CYL)
    number = before["accepted"] % 255 + 1
    send = frame(op, wire or (), number)
    if not confirm:
        print(f"nothing sent (no --confirm); with it: {send.decode()}", file=out)
        return 0
    cut = max([t for t, _ in ecuframe.fuel_status(path)] + [0.0])
    ser.write(send + CR)
    ser.flush()
    more, answers = ecuclear.listen(ser, wait_s, clock)
    print(f"sent {send.decode()} (request {number}) at {cut:.2f} s of the capture; "
          "the adapter: " + ("took it" if "z" in answers else
                             "REFUSED it (BEL)" if "BEL" in answers else
                             "no answer to the command"), file=out)
    write(lines + more, path)
    after, n, rpm = state(path, after=cut)
    print(f"after:  {words(after, n, rpm)}", file=out)
    word, what = verdict(before, after, number, wire, n)
    print(f"{word.upper()}: {what}", file=out)
    return 0 if word == "accepted" else 1


def session6(ser, op, four, confirm, path, lines, before, n, out, clock,
             expect, persistent, unshown, wait_s):
    """`session`'s part for a format 6 image, once nothing refused it."""
    if op is None:
        if expect is None:
            return 0
        differs = as_expected6(before, n, expect)
        if differs is None:
            print(f"AS EXPECTED: {before['source']}, "
                  f"{by_cylinder(before['four'])}, release {before['release']}, "
                  "the last two statuses alike", file=out)
            return 0
        print(f"NOT AS EXPECTED: {differs}", file=out)
        return 1
    wire = (None if op in (m59tel.OP_RESTORE, m59tel.OP_FIX)
            else tuple(four[c] for c in CYL))
    name = m59tel.OPS8[op]
    trims = ecuframe.trims(before)
    if wire is not None:
        total = sum(wire)
        if not m59tel.SUM_LOW <= total <= m59tel.SUM_HIGH:
            print(f"NOT SENT: the four add up to {total}, outside "
                  f"{m59tel.SUM_LOW} to {m59tel.SUM_HIGH} (a mean of 124 to 136): "
                  "the ECU would refuse it", file=out)
            return 2
        if not m59tel.display_unclipped(wire, own_of(before["release"])):
            print(f"WARNING: {by_cylinder(wire)} -- {shown(wire, before['release'])}: the display "
                  "will not name it while it is in force", file=out)
            if not unshown:
                print("NOT SENT: a set the display cannot show needs --unshown", file=out)
                return 2
        else:
            print(f"{name} {by_cylinder(wire)}: {shown(wire, before['release'])}", file=out)
    if op == m59tel.OP_SET:
        print("note: a SET holds for this key cycle alone; "
              + (f"the SAVED {by_cylinder(before['four'])} comes back at the next key-on"
                 if before["source"] == "SAVED" else
                 "the ECU's own four, as its trim left them, come back at the "
                 "next key-on, and the trim with them"
                 if trims and before["source"] == "IMAGE" else
                 "whatever is saved in the ECU (if anything) comes back at the next key-on"),
              file=out)
    if op in (m59tel.OP_SAVE, m59tel.OP_RESTORE, m59tel.OP_FIX):
        print("note: " + ("a FIX changes every later start: the image's own four "
                          "saved, the trim off until a RESTORE"
                          if op == m59tel.OP_FIX else
                          "a SAVE changes every later start, until a RESTORE"
                          + (": the trim off" if trims else "")
                          if op == m59tel.OP_SAVE else
                          "a RESTORE changes every later start: the image's own four "
                          "from now on, the trim running from them, what it had "
                          "learnt forgotten" if trims else
                          "a RESTORE changes every later start: the image's own four "
                          "from now on, any saved four deleted"), file=out)
        if not persistent:
            print(f"NOT SENT: {name} changes later starts: it needs --persistent "
                  "besides --confirm", file=out)
            return 2
    number = before["number"] % 255 + 1
    send = frame(op, wire, number)
    if not confirm:
        print(f"nothing sent (no --confirm); with it: {send.decode()}", file=out)
        return 0
    cut = max([t for t, _ in ecuframe.fuel_status(path)] + [0.0])
    ser.write(send + CR)
    ser.flush()
    more, answers = ecuclear.listen(ser, wait_s, clock)
    print(f"sent {send.decode()} ({name}, request {number}) at {cut:.2f} s of the "
          "capture; the adapter: " + ("took it" if "z" in answers else
                                      "REFUSED it (BEL)" if "BEL" in answers else
                                      "no answer to the command"), file=out)
    write(lines + more, path)
    after, n2, rpm = state(path, after=cut)
    print(f"after:  {words6(after, n2, rpm)}", file=out)
    word, what = verdict6(before, after, n2, op, number, wire)
    print(f"{word.upper()}: {what}", file=out)
    return 0 if word == "accepted" else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    what = ap.add_mutually_exclusive_group()
    what.add_argument("--set", nargs=4, metavar="C=V",
                      help="the four idle bytes by cylinder, 124 to 140 (128 = 1.0)")
    what.add_argument("--save", nargs=4, metavar="C=V",
                      help="a -tel6 image: the four saved in the ECU for every "
                           "later start (needs --persistent)")
    what.add_argument("--restore", action="store_true",
                      help="the image's own four back (a -tel6 image: any saved "
                           "four deleted, needs --persistent; a -tel8 image: the "
                           "trim on again)")
    what.add_argument("--fix", action="store_true",
                      help="a -tel8 image: the image's own four saved, the trim "
                           "off until a RESTORE (needs --persistent)")
    ap.add_argument("--confirm", action="store_true",
                    help="send the request (with --set, --save, --restore or --fix)")
    ap.add_argument("--running", action="store_true",
                    help="a -tel8 image: send a SET with the engine running")
    ap.add_argument("--persistent", action="store_true",
                    help="a -tel6 image: SAVE or RESTORE may change later starts")
    ap.add_argument("--unshown", action="store_true",
                    help="a -tel6 image: send a set the display cannot name "
                         "(a byte more than 4 steps from B's, from release 11 "
                         "from the image's own: a 1 or a 9 there)")
    ap.add_argument("--port", help="serial port, e.g. COM5 (default: autodetect)")
    ap.add_argument("--listen", type=float, default=2.0, metavar="S",
                    help="seconds heard before the frame (default 2)")
    ap.add_argument("--wait", type=float, default=2.0, metavar="S",
                    help="seconds heard after it (default 2)")
    ap.add_argument("--out", metavar="FILE",
                    help="keep the frames heard as a capture (the recorder's format)")
    ap.add_argument("--release", type=int, metavar="N",
                    help="a format 6 image: the release its status must name -- "
                         "another and nothing is sent (exit 2), and listening "
                         "alone exits 1")
    ap.add_argument("--expect", nargs="+", metavar="KIND [C=V ...]",
                    help="listening alone: exit 1 unless 0x6B2's last two "
                         "statuses are this -- a format 5 image: own or set "
                         "and the four (not active / active, the sum right); "
                         "a format 6 image: image, temp, saved or fallback, "
                         "the four with temp and saved (and with image on a "
                         "-tel8 image, whose own four the trim moves)")
    args = ap.parse_args(argv)
    if args.confirm and not (args.set or args.save or args.restore or args.fix):
        ap.error("--confirm sends a request: give --set, --save, --restore or --fix")
    if args.confirm and args.release is None:
        ap.error("--confirm sends: say which image it is for, --release N (0x6B2 names it when listening)")
    if args.expect and (args.set or args.save or args.restore or args.fix):
        ap.error("--expect goes with listening alone")
    if args.running and not args.set:
        ap.error("--running goes with --set")
    try:
        four = parse_set(args.set or args.save) if (args.set or args.save) else None
        expect = parse_expect(args.expect) if args.expect else None
    except ValueError as e:
        ap.error(str(e))
    op = ("set" if args.set else "save" if args.save
          else "restore" if args.restore else "fix" if args.fix else None)
    usbtin_capture.require_serial()
    port = args.port or usbtin_capture.find_port()
    keep = args.out
    path = keep or tempfile.NamedTemporaryFile(suffix="_z1.txt", delete=False).name
    try:
        with usbtin_capture.serial.Serial(port, baudrate=115200, timeout=0.1) as ser:
            ser.write(b"C" + CR)             # a channel left open: not checked
            ser.flush()
            time.sleep(0.1)
            ser.reset_input_buffer()
            usbtin_capture.command(ser, usbtin_capture.BITRATE_CMD)
            usbtin_capture.command(ser, b"Z1")
            usbtin_capture.command(ser, b"O" if args.confirm else b"L")
            print(f"USBtin on {port}, 500 kbit/s, "
                  + ("NORMAL -- this node ACKs the bus and may send"
                     if args.confirm else "LISTEN ONLY -- nothing can be sent"))
            try:
                code = session(ser, op, four, args.confirm, path, args.listen, args.wait,
                               expect=expect, persistent=args.persistent,
                               unshown=args.unshown, running=args.running,
                               release=args.release)
            finally:
                ser.write(b"C" + CR)
                ser.flush()
                time.sleep(0.1)
                usbtin_capture.report_flags(usbtin_capture.read_flags(ser))
    finally:
        if not keep and os.path.exists(path):
            os.remove(path)
    if keep:
        print(f"the frames heard: {keep}")
    return code


if __name__ == "__main__":
    sys.exit(main())
