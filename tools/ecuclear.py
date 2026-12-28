"""Clear the engine ECU's fault memory over CAN, through the USBtin.

For an image that takes the frame -- a recipe ending in `-tel3`, `-tel4`,
`-tel5`, `-tel6`, `-tel7`, `-tel8` or `-tel9`, built 19/12/2026 (ecu/README.md, *The fault memory cleared over CAN*): eight
bytes, "CLRFAULT", on identifier 0x6B8 run the ECU's own clearing, the one
VCDS's 05 runs. **That clearing resets the lambda adaptations (032 to
0 / 0), the readiness and the misfire counters with the faults** -- so
Adapt1 and Adapt2 are read off before it, as before a write.

    python tools/ecuclear.py                       # listens, says what it would do
    python tools/ecuclear.py --confirm --out clear_z1.txt

**It sends one frame, once, and only with --confirm.** Without it the
adapter is opened listen-only and nothing is sent. With it the tool

1. listens (--listen seconds): the ECU's two frames must be there, the
   engine must not be turning (0x280's engine speed at 0 throughout -- the
   ECU looks at the frame only in its loop before the start), and the
   fault page must have been read, **every record it counts** (the
   audit's X05.2: a clearing takes the details with it, and the page shows
   a record at a time -- it listens on for them, to `LONGEST_S`; one still
   unread and nothing is sent without --unread); it prints the records,
   the count of clearings the empty page carries, 032 and the readiness
   byte, each "not heard" where it was not -- and the byte in words on a
   line of its own, the ECU's tests that have run and those left
   (`readiness.py`: a clearing opens all five again);
2. sends the frame;
3. listens again (--wait seconds) and says which it was: **cleared** (the
   memory empty and the count one more, or empty where records stood),
   **not taken in** (everything as before), or **no answer** (no fault
   page since). Exit 0 only for the first.

The frames it heard are kept as a capture of its own with --out (the
recorder's format; `ecuframe.py --faults` reads it). The port is the
adapter's: this cannot run beside usbtin_capture.py.

**Who runs it** (CLAUDE.md): the owner, or a session on his word, each
time -- never as a step of a routine. With `ecufuel.py --confirm` (the
idle's four bytes chosen or saved before the start, `...-tel5` and
`...-tel6`) it is the only
thing in this repository that writes to the bus.
"""
import argparse
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import busframes  # noqa: E402
import ecuframe  # noqa: E402
import readiness  # noqa: E402
import usbtin_capture  # noqa: E402
from ecuframe import m59tel  # noqa: E402

CR = b"\r"
BEL = b"\x07"
#: seconds heard before a frame and after it, here and in `ecutune.py`: 0x6B6 is
#: the third frame in a row and the USBtin loses most of them, so a page comes
#: about once in 1.3 s (`117`: the tuning's record whole and twice alike in 2 of
#: 24 stretches of 2 s, 20 of 4, all of 6)
LISTEN_S = 8.0
#: and how long, `MORE_S` at a time, for a record the page has not shown yet
#: -- and for the fault page itself, before the frame and after it, where it
#: has not come twice alike (27/12/2026, at the car on release 14: 8 s heard
#: it once, and a clearing was refused that 25 s made)
LONGEST_S, MORE_S = 30.0, 2.0

#: The one command this tool ever sends on the bus: slcan's `t`, the
#: identifier, eight bytes, the key.
SEND = b"t%03X8%s" % (m59tel.CLEAR_ID, m59tel.CLEAR_KEY.hex().upper().encode())


def state(rows, bursts, second):
    """What a stretch of frames says: dict(frames0, frames1, speeds -- how
    many 0x280 -- and rpm, the largest engine speed among them; records
    and held as `ecuframe.fault_memory()`; count, the clearings' count on
    the empty page, None while a record stands or none was read twice;
    add, mul -- 032's two cells in percent -- and ready, the readiness
    byte, each as last sent or None)."""
    records, held = ecuframe.fault_memory(second)
    counts = ecuframe.clear_log(second)
    last = lambda rs, field: next(  # noqa: E731
        (r.fields[field] for r in reversed(rs) if field in r.fields), None)
    add, mul, ready = last(rows, "adapt_add"), last(rows, "adapt_mul"), last(second, "ready")
    return dict(
        frames0=len(busframes.passes(rows)), frames1=len(second), speeds=len(bursts),
        names=((f"0x{busframes.FAST:03X}", f"0x{busframes.CYL:03X} and 0x{busframes.REST:03X}")
               if busframes.is_new(rows) else
               (f"0x{m59tel.CAN_ID:03X}", f"0x{m59tel.CAN_ID2:03X}")),
        rpm=max((v for _, v in bursts), default=None),
        records=records, held=held,
        count=counts[-1].count if counts and records == 0 else None,
        add=None if add is None else m59tel.scaled("adapt_add", add),
        mul=None if mul is None else m59tel.scaled("adapt_mul", mul),
        ready=ready)


def unread(s):
    """The records the page counts and has not shown twice alike, from 1."""
    return [i + 1 for i in range(s["records"] or 0) if i not in s["held"]]


def refusal(before, unread_too=False):
    """Why the frame is not sent on what was heard, or None. `unread_too`:
    a record not read is no reason."""
    if not before["frames1"]:
        return (f"no 0x{m59tel.CAN_ID2:03X}, nor 0x{busframes.REST:03X}, on the bus -- this image "
                "takes no clearing over CAN (a recipe ending in -tel3 to -tel9), or the ignition is off")
    if not before["speeds"]:
        return "no 0x280: the engine's speed is not known"
    if before["rpm"]:
        return (f"the engine is turning ({before['rpm']:.0f} /min): the ECU looks "
                "at the frame only before the start -- ignition on, engine stopped")
    if before["records"] is None:
        return "the fault page was not read twice the same: nothing to compare with"
    if unread(before) and not unread_too:
        return (f"record {', '.join(map(str, unread(before)))} of {before['records']} was not "
                "read: a clearing would take it unread -- listen again (--listen), or --unread")
    return None


def verdict(before, after):
    """(word, what happened) from the state before the frame and after it:
    "cleared", "not taken in", "no answer" or "odd"."""
    if after["records"] is None:
        return "no answer", ("no fault page read twice since the frame -- "
                             "is the ECU still sending?")
    if after["records"] == 0 and after["count"] is not None:
        if before["records"]:
            return "cleared", (f"{before['records']} record"
                               + ("s" if before["records"] != 1 else "")
                               + f" before, the memory empty now, the count at {after['count']}")
        if before["count"] is not None and after["count"] == (before["count"] + 1) & 0xFF:
            return "cleared", (f"the memory was empty and is; the count went "
                               f"{before['count']} -> {after['count']}: the "
                               "clearing ran to its end")
    if (after["records"], after["count"]) == (before["records"], before["count"]):
        return "not taken in", ("the records and the count stand as before: the ECU "
                                "did not take the frame in, or took it for no key")
    return "odd", (f"records {before['records']} -> {after['records']}, the count "
                   f"{before['count']} -> {after['count']}: read the capture")


def words(s):
    """One line for a state."""
    if s["records"] is None:
        memory = "the fault page not read twice"
    elif s["records"]:
        memory = "; ".join(ecuframe._fault_line(s["held"][i], i, s["records"])
                           .split(", record")[0] for i in sorted(s["held"]))
        memory = f"{s['records']} record" + ("s" if s["records"] != 1 else "") + ": " + memory
        if unread(s):
            memory += f" -- NOT READ: record {', '.join(map(str, unread(s)))}"
    else:
        memory = "the memory empty" + ("" if s["count"] is None else
                                       f", {s['count']} cleared over CAN since the ignition came on")
    adapt = ("032 not heard" if s["add"] is None or s["mul"] is None
             else f"032 {s['add']:+.1f} % / {s['mul']:+.1f} %")
    ready = ", readiness not heard" if s["ready"] is None else f", readiness {s['ready']:02X}"
    rpm = "no 0x280" if s["rpm"] is None else f"{s['rpm']:.0f} /min"
    return (f"{memory}; {adapt}{ready}; {rpm} "
            f"({s['frames0']} of {s['names'][0]}, {s['frames1']} of {s['names'][1]})")


def listen(ser, seconds, clock=time.monotonic):
    """The slcan lines of `seconds`: (frames' lines, the adapter's other
    answers -- `z` for a frame it took to send, BEL for one it refused)."""
    lines, answers = [], []
    pending = bytearray()
    deadline = clock() + seconds
    while clock() < deadline:
        chunk = ser.read(4096)
        if not chunk:
            continue
        pending += chunk
        while CR in pending:
            raw, _, pending = pending.partition(CR)
            if BEL in raw:
                answers.append("BEL")
            line = bytes(raw).replace(BEL, b"").decode("ascii", errors="replace").strip()
            if line[:1] in ("t", "T", "r", "R") and len(line) > 4:
                lines.append(line)
            elif line:
                answers.append(line)
    if BEL in pending:
        answers.append("BEL")
    return lines, answers


def read_lines(lines, path):
    """`ecuframe.read_both()` of the lines heard, written to `path`; three
    empty lists while there is no frame."""
    with open(path, "w", newline="\n", encoding="ascii") as fh:
        fh.write("".join(line + "\n" for line in lines))
    if not lines:
        return [], [], []
    return ecuframe.read_both(path)


def session(ser, confirm, path, listen_s=LISTEN_S, wait_s=LISTEN_S, out=sys.stdout,
            clock=time.monotonic, unread_too=False):
    """Listens, sends the frame when `confirm` and nothing refuses it,
    listens again; the lines heard go to `path`. Returns the exit code: 0
    cleared (or nothing asked for and nothing in the way), 1 sent and not
    cleared, 2 not sent."""
    lines, _ = listen(ser, listen_s, clock)
    before = state(*read_lines(lines, path))
    while ((unread(before) or before["records"] is None and before["frames1"])
           and listen_s < LONGEST_S):
        lines += listen(ser, MORE_S, clock)[0]
        listen_s += MORE_S
        before = state(*read_lines(lines, path))
    print(f"before: {words(before)}", file=out)
    if before["ready"] is not None:
        print(f"        {readiness.words(before['ready'])}", file=out)
    why = refusal(before, unread_too)
    if why is not None:
        print(f"NOT SENT: {why}", file=out)
        return 2
    if not confirm:
        print(f"nothing sent (no --confirm); with it: {SEND.decode()} -- the ECU's "
              "own clearing: the faults, the readiness, the misfire counters "
              "and 032 to 0 / 0", file=out)
        return 0
    cut = max([r.t for r in ecuframe.read_both(path)[2]] + [0.0])
    ser.write(SEND + CR)
    ser.flush()
    more, answers = listen(ser, wait_s, clock)
    print(f"sent {SEND.decode()} at {cut:.2f} s of the capture; the adapter: "
          + ("took it" if "z" in answers else
             "REFUSED it (BEL)" if "BEL" in answers else "no answer to the command"),
          file=out)
    def since():
        rows, bursts, second = read_lines(lines + more, path)
        return state([r for r in rows if r.t > cut], [b for b in bursts if b[0] > cut],
                     [r for r in second if r.t > cut])
    after = since()
    while after["records"] is None and after["frames1"] and wait_s < LONGEST_S:
        more += listen(ser, MORE_S, clock)[0]
        wait_s += MORE_S
        after = since()
    print(f"after:  {words(after)}", file=out)
    if after["ready"] is not None:
        print(f"        {readiness.words(after['ready'])}", file=out)
    word, what = verdict(before, after)
    print(f"{word.upper()}: {what}", file=out)
    return 0 if word == "cleared" else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--confirm", action="store_true",
                    help="send the frame: the ECU's own clearing, 032 reset with it")
    ap.add_argument("--unread", action="store_true",
                    help="clear with a record the fault page counts and never showed")
    ap.add_argument("--port", help="serial port, e.g. COM5 (default: autodetect)")
    ap.add_argument("--listen", type=float, default=LISTEN_S, metavar="S",
                    help="seconds heard before the frame (default %(default)s)")
    ap.add_argument("--wait", type=float, default=LISTEN_S, metavar="S",
                    help="seconds heard after it (default %(default)s)")
    ap.add_argument("--out", metavar="FILE",
                    help="keep the frames heard as a capture (the recorder's format)")
    args = ap.parse_args(argv)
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
            # listen-only unless a frame is to be sent
            usbtin_capture.command(ser, b"O" if args.confirm else b"L")
            print(f"USBtin on {port}, 500 kbit/s, "
                  + ("NORMAL -- this node ACKs the bus and may send"
                     if args.confirm else "LISTEN ONLY -- nothing can be sent"))
            try:
                code = session(ser, args.confirm, path, args.listen, args.wait,
                               unread_too=args.unread)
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
