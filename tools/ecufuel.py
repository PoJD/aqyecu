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
    python tools/ecufuel.py --set 1=132 3=138 4=134 2=126 --confirm --out sel_z1.txt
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
        raise ValueError("all four cylinders: 1=V 3=V 4=V 2=V")
    return out


def frame(op, four, number):
    """The slcan command: `t`, 0x6B8, eight bytes (`m59tel.request3`)."""
    return b"t%03X8%s" % (m59tel.CLEAR_ID,
                          m59tel.request3(op, four, number).hex().upper().encode())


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
    four = " ".join(f"{c}={v}" for c, v in zip(CYL, status["bytes"]))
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


def refusal(status, n, rpm):
    if status is None:
        return (f"no 0x{m59tel.CAN_ID3:03X} on the bus -- this image takes no "
                "selection (a recipe ending in -tel5), the ignition is off, or "
                "the engine has started since the ECU's reset (0x6B2 stops then)")
    if rpm is None:
        return "no 0x280: the engine's speed is not known"
    if rpm:
        return (f"the engine is turning ({rpm:.0f} /min): the ECU takes a "
                "request only before the start")
    if status["version"] != m59tel.STATUS >> 4:
        return f"0x6B2 says version {status['version']}, not {m59tel.STATUS >> 4}"
    return None


def verdict(before, after, number, four, same=2):
    """(word, what happened): "accepted", "refused", "not taken in",
    "no answer"; "accepted" only on two statuses alike at the end
    (`same`), and on the four sent read back."""
    if after is None:
        return "no answer", "no 0x6B2 since the frame -- is the ECU still before the start?"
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
                                          zip(CYL, status["bytes"]))
    return None


def session(ser, op, four, confirm, path, listen_s=2.0, wait_s=2.0,
            out=sys.stdout, clock=time.monotonic, expect=None):
    """Listens, sends the request when `confirm` and nothing refuses it,
    listens again. Returns the exit code: 0 accepted (or nothing asked
    for and nothing in the way -- and, listening with `expect`, the
    status as expected), 1 sent and not accepted (or not as expected),
    2 not sent."""
    lines, _ = ecuclear.listen(ser, listen_s, clock)
    write(lines, path)
    before, n, rpm = state(path)
    print(f"before: {words(before, n, rpm)}", file=out)
    why = refusal(before, n, rpm)
    if why is not None:
        print(f"NOT SENT: {why}", file=out)
        return 2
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    what = ap.add_mutually_exclusive_group()
    what.add_argument("--set", nargs=4, metavar="C=V",
                      help="the four idle bytes by cylinder, 124 to 140 (128 = 1.0)")
    what.add_argument("--restore", action="store_true",
                      help="the image's own four back")
    ap.add_argument("--confirm", action="store_true",
                    help="send the request (with --set or --restore)")
    ap.add_argument("--port", help="serial port, e.g. COM5 (default: autodetect)")
    ap.add_argument("--listen", type=float, default=2.0, metavar="S",
                    help="seconds heard before the frame (default 2)")
    ap.add_argument("--wait", type=float, default=2.0, metavar="S",
                    help="seconds heard after it (default 2)")
    ap.add_argument("--out", metavar="FILE",
                    help="keep the frames heard as a capture (the recorder's format)")
    ap.add_argument("--expect", nargs=5, metavar=("own|set", "C=V", "C=V", "C=V", "C=V"),
                    help="listening alone: exit 1 unless 0x6B2's last two "
                         "statuses carry these four, not active (own) or "
                         "active (set), the sum right")
    args = ap.parse_args(argv)
    if args.confirm and not (args.set or args.restore):
        ap.error("--confirm sends a request: give --set or --restore")
    if args.expect and (args.set or args.restore):
        ap.error("--expect goes with listening alone")
    try:
        four = parse_set(args.set) if args.set else None
        expect = None
        if args.expect:
            if args.expect[0] not in ("own", "set"):
                raise ValueError("--expect own or set, then the four")
            expect = (args.expect[0], parse_set(args.expect[1:]))
    except ValueError as e:
        ap.error(str(e))
    op = m59tel.FUEL_SET if four else m59tel.FUEL_RESTORE if args.restore else None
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
                               expect=expect)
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
