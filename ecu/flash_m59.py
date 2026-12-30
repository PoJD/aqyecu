#!/usr/bin/env python3
"""Drive NefMoto's ecuflash.exe for the engine ECU, one guarded step at a time.

Not the canfuel firmware: see ecu/README.md, *The procedure*. Windows, the
maintainer's laptop, a dumb FTDI/CH340 K-line cable. Every step logs the
tool's whole output (ecuflash writes it all to stderr) beside the files.
Nothing here branches on ecuflash's exit code: what the ECU holds is decided
by reading the calibration back and comparing it (`m59img.py calcheck`); the
tool's own words are only reported. This script's own exit code after
`write`: 0 a success line and no failure line, 1 a failure line (it wins
over a success line), 3 cancelled, 4 no verdict line.

    python flash_m59.py check
    python flash_m59.py read  --orig ORIG.bin --out DIR [--expect IMAGE.bin]
    python flash_m59.py probe --out DIR
    python flash_m59.py write IMAGE.bin --orig ORIG.bin --out DIR [--steps N] [--advance] [--idle-only]
    python flash_m59.py write IMAGE.bin --orig ORIG.bin --out DIR --recipe NAME

"Switch ON/OFF": the bridge's switch, or with the owner's two cables
(ecu/README.md, *The bridge*) the bridged cable in the socket / the plain one.

`read`  : switch OFF (pin 43 not at +12 V), ignition on, engine off.
          `ecuflash kwp read cal --slow -f -vv` (NefMoto after v1.9.9.3, which
          wakes the ECU twice): the held KWP1281 session, 0x0000-0xBFFF, nothing
          written.
`probe` : switch ON before the ignition, ignition on, engine off.
          `ecuflash kwp info`: shows whether the ECU answers in its write
          session (pin 43 reached through OBD 13). Nothing written.
`write` : switch ON before the ignition, ignition on, engine off.
          `ecuflash kwp write full --layout 29F200`. Only the original image,
          a Stage Z image (lowered, or raised with --advance) or a shaped
          image (--recipe NAME, m59img.RECIPES) that passes `m59img.py
          verify` (NefMoto's own preparation included) is written; anything
          else is refused before the cable is opened. **So is any image but
          the original without a passed verdict of `preflash.py`** (the
          owner, 23/12/2026; README, *The gate before a write*): the cloud
          runs the image whole at the desk, this looks its SHA-256 up. The maintainer's
          session uses --recipe and --slow (CLAUDE.md, *The ECU write
          session at the car*).

`write` and `probe` end with the ECU's own count of its flash writes, where
ecuflash's output carries it (`counts_report()`; README, *The count of
writes*): a report beside the verdict, never a part of it.
"""

import argparse
import codecs
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59img  # noqa: E402
import preflash  # noqa: E402

# The local build of NefMoto's source (ecuflash-build.md: the commit and our
# two patches; README, *The ecuflash that reads*),
# the only ecuflash that writes this ECU: the release v1.9.9.3 asks for
# security up-front with a key the M5.9.2 refuses (InvalidKey), and each
# refused key starts a lockout (the car, 15/12: four writes refused, half an
# hour waited). No fallback to the release or to PATH.
DEFAULT_EXE = r"C:\Cars\VW\ecuflash-f29\ecuflash.exe"

# ecuflash's own words (ecuflash/Program.cs, FirstWakeFlash.cs, read 11/12)
READ_OK = "Calibration read succeeded"
WRITE_OK = "Writing ECU flash memory succeeded"
WRITE_FAIL = ("Writing ECU flash memory failed", "FAILURE at ")
NEED_SLOW = "need the held session"
CANCELLED = "Cancelled."

# Decision (README, *What is not known*): the ECU keeps itself powered for a
# while after the ignition goes off; a minute lets it shut down before the
# next power-up decides between the write session and the normal one.
OFF_WAIT_S = 60

# The car, 12/12: with pin 43 at +12 V the OTP boot left every fast init
# unanswered through the black FTDI cable, and answered slow init at 0x01
# (key bytes 6F 0F, `10 81` refused 7F 10 12). ecuflash wakes the write the
# way the connection was opened (KWP2000Interface.WakeForFirstWakeFlash), so
# --slow makes the 0x11 wake a slow init as well.
SLOW_HELP = "ecuflash --slow: slow init for the connect and the write's wake"


# The ECU's own count of its flash writes (README, *The count of writes*; the
# owner, 29/12/2026): the answer to KWP2000 1A 9C, which ecuflash asks for at
# every write and logs only with the change of `ecuflash-ident-answers.patch`
# ("0x1A 0x9C answer: 9C ..."); `kwp info` in the write session has always
# printed it ("Flash status 1A 9C: ..."). Four bytes by NefMoto's names: a
# status, the attempts, the successful attempts, the preconditions.
COUNT_LINES = (re.compile(r"0x1A 0x9C answer: (?P<all>.*?)\.?\s*$", re.M),
               re.compile(r"Flash status 1A 9C: (?P<all>.*?)\s*$", re.M))
COUNT_BYTES = re.compile(r"^(?:9C )?((?:[0-9A-F]{2} ){3}[0-9A-F]{2})(?: |$)")
#: the request that starts the erase: an attempt is counted from there
ERASE_ASKED = "First wake flash: erasing"
#: every reading, a line each, beside the logs (the laptop's, in no repository)
COUNTS_FILE = "flash-counts.jsonl"
#: a count is one byte; what the ECU does at 255 is not known
COUNT_NEAR_END = 240


def counts_of(out):
    """The flash status in ecuflash's output: None where no line carries it,
    else `{"answer": text}` with `status`, `attempts`, `successful` and
    `preconditions` where the answer holds its four bytes."""
    for pat in COUNT_LINES:
        found = pat.findall(out)
        if found:
            text = found[-1].strip()
            got = {"answer": text}
            m = COUNT_BYTES.match(text)
            if m:
                b = [int(x, 16) for x in m.group(1).split()]
                got.update(status=b[0], attempts=b[1], successful=b[2],
                           preconditions=b[3])
            return got
    return None


def counts_report(out, out_dir, what, sha=None, erased=False, whole=False,
                  now=None):
    """What the ECU said of its count of writes, held to the last reading kept
    in `out_dir`; the reading is appended there. Lines to print, never a
    verdict: the answer comes before the erase, so the counts are those the
    write began with."""
    path = os.path.join(out_dir, COUNTS_FILE)
    past = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    past.append(json.loads(line))
                except ValueError:
                    pass                    # a cut line: the rest still read
    got = counts_of(out)
    rec = {"when": (now or datetime.datetime.now()).strftime("%Y-%m-%d %H:%M:%S"),
           "what": what, "sha256": sha, "erased": erased, "whole": whole}
    rec.update(got or {})
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    if got is None:
        return ["the ECU's count of its writes: not in this ecuflash's output "
                "(README, *The count of writes*)"]
    if "attempts" not in got:
        return [f"the ECU's count of its writes: not read, the ECU answered "
                f"{got['answer']!r}"]
    start = " at this write's start" if erased else ""
    lines = [f"the ECU's count of its writes{start}: attempts {got['attempts']}, "
             f"successful {got['successful']} (status 0x{got['status']:02X}, "
             f"preconditions 0x{got['preconditions']:02X})"]
    known = [i for i, r in enumerate(past) if "attempts" in r]
    if known:
        base = past[known[-1]]
        since = past[known[-1]:]
        want = (base["attempts"] + sum(1 for r in since if r.get("erased")),
                base["successful"] + sum(1 for r in since if r.get("whole")))
        said = (f"{base['attempts']} and {base['successful']} on {base['when']}, "
                f"then {want[0] - base['attempts']} erased and "
                f"{want[1] - base['successful']} whole by this directory's record")
        if (got["attempts"], got["successful"]) == want:
            lines.append(f"  as the last reading has it: {said}")
        else:
            lines.append(f"  COUNT MISMATCH: {want[0]} and {want[1]} were to be read "
                         f"({said})")
    else:
        lines.append("  the first reading kept here: nothing to hold it to")
    if max(got["attempts"], got["successful"]) >= COUNT_NEAR_END:
        lines.append("  NEAR THE END OF ITS BYTE (255): what the ECU does there is "
                     "not known (README, *The count of writes*)")
    return lines


def say_counts(*args, **kw):
    """`counts_report()` printed; nothing it meets may reach the write's verdict."""
    try:
        print()
        for line in counts_report(*args, **kw):
            print(line)
    except Exception as e:  # noqa: BLE001 -- a report, never a step of the write
        print(f"the ECU's count of its writes: not reported ({type(e).__name__}: {e})")


def find_exe(given):
    p = given or DEFAULT_EXE
    if os.path.exists(p):
        return p
    sys.exit(f"ecuflash.exe not found at {p}: build NefMoto's source there "
             "(README, *The ecuflash that reads*)")


def run(exe, args, log):
    """Run ecuflash with args, echo and log everything, return the output.

    stdin is closed: a prompt the tool still shows reads end-of-file and
    cancels ("Cancelled. Nothing was sent / erased."), which is safe.

    The output is passed on as it arrives, not a line at a time, and the
    log is flushed with it: the write's progress can be followed live on
    the screen and in the log (`tail -f`, Get-Content -Wait) whether the
    tool ends its progress lines with a newline or a carriage return (the
    laptop session of 14/12 asked for it).
    """
    cmd = [exe] + args
    stamp = datetime.datetime.now().strftime("%H:%M:%S")
    line = f"[{stamp}] $ {' '.join(cmd)}"
    print(line, flush=True)
    with open(log, "a", encoding="utf-8") as f:
        f.write(line + "\n")
        f.flush()
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT)
        dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
        out = []
        while True:
            raw = os.read(p.stdout.fileno(), 4096)
            chunk = dec.decode(raw, final=not raw)
            if chunk:
                sys.stdout.write(chunk)
                sys.stdout.flush()
                f.write(chunk)
                f.flush()
                out.append(chunk)
            if not raw:
                break
        p.stdout.close()
        p.wait()
        f.write(f"[exit {p.returncode}, not used]\n")
    return "".join(out).replace("\r\n", "\n").replace("\r", "\n")


def ask(text):
    print()
    print(text)
    return input("Type YES to go on: ").strip() == "YES"


def after_power(what):
    print(f"\nNext: ignition OFF, wait {OFF_WAIT_S} s, {what}.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--exe", help="path to ecuflash.exe")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    s = sub.add_parser("read")
    s.add_argument("--orig", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--expect", help="the image the ECU should hold "
                   "(default: the original)")
    s.add_argument("--usb", help="ecuflash --usb index")
    s = sub.add_parser("probe")
    s.add_argument("--out", required=True)
    s.add_argument("--usb", help="ecuflash --usb index")
    s.add_argument("--slow", action="store_true", help=SLOW_HELP)
    s = sub.add_parser("write")
    s.add_argument("image")
    s.add_argument("--orig", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--steps", type=int, default=4)
    s.add_argument("--advance", action="store_true",
                   help="the image raises the cells by --steps")
    s.add_argument("--idle-only", action="store_true",
                   help="the image leaves the rows under 800 rpm alone")
    s.add_argument("--recipe", choices=sorted(m59img.RECIPES),
                   help="a shaped image (m59img.py shaped); --steps and the "
                        "rest are then ignored")
    s.add_argument("--usb", help="ecuflash --usb index")
    s.add_argument("--slow", action="store_true", help=SLOW_HELP)
    s.add_argument("--yes", action="store_true",
                   help="skip the typed YES (only when the maintainer has "
                        "confirmed in the chat that the switch is ON and the "
                        "ignition was switched on after it)")
    a = ap.parse_args(argv)
    exe = find_exe(a.exe)

    if a.cmd == "check":
        log = os.path.join(os.getcwd(), "ecuflash-check.log")
        run(exe, ["--version"], log)
        run(exe, ["layouts"], log)
        run(exe, ["usb"], log)
        print(f"\nlog: {log}")
        return 0

    os.makedirs(a.out, exist_ok=True)
    log = os.path.join(a.out, "ecuflash.log")
    usb = ["--usb", a.usb] if a.usb else []
    slow = ["--slow"] if getattr(a, "slow", False) else []

    if a.cmd == "probe":
        out = run(exe, ["kwp", "info", "-vv"] + slow + usb, log)
        say_counts(out, a.out, "probe")
        print("\nRead the lines above: the ECU's answer in its write session "
              "(pin 43 at +12 V) differs from its normal ident. No answer at "
              "all: the switch, OBD 13, or the ignition order.")
        after_power("switch as the next step needs, ignition ON")
        return 0 if out.strip() else 1

    orig = m59img.load(a.orig)
    if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        sys.exit("--orig is not the original image (SHA-256 differs)")

    if a.cmd == "read":
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        cal = os.path.join(a.out, f"cal-read-{stamp}.bin")
        out = run(exe, ["kwp", "read", "cal", "--slow", "-f", "-vv"] + usb + [cal], log)
        if NEED_SLOW in out:
            print("\nThe tool asks for the held session: is the switch OFF?")
        if not os.path.exists(cal):
            print("\nNO FILE: the read did not finish. Switch OFF, ignition "
                  f"OFF, wait {OFF_WAIT_S} s, ignition ON, `read` again.")
            return 1
        expect = a.expect or a.orig
        name = "the original" if expect == a.orig else expect
        print(f"\necuflash said: {'read succeeded' if READ_OK in out else 'no success line'}")
        rc = m59img.main(["calcheck", cal, expect])
        print(f"\nTHE ECU HOLDS {name}" if rc == 0 else
              f"\nTHE ECU DOES NOT HOLD {name} (see the differences)")
        return rc

    if a.cmd == "write":
        img = m59img.load(a.image)
        sha = hashlib.sha256(img).hexdigest()
        if sha == m59img.ORIGINAL_SHA256:
            what = "the ORIGINAL image"
            if m59img.nefmoto_prepare(img) != img:
                sys.exit("REFUSED: NefMoto would change the original")
        elif a.recipe:
            bad = m59img.verify(orig, img, 0, recipe=a.recipe)
            if bad:
                sys.exit(f"REFUSED, not the shaped image {a.recipe!r}: "
                         + "; ".join(bad))
            what = f"the shaped image {a.recipe!r}"
        else:
            way = "raised" if a.advance else "lowered"
            bad = m59img.verify(orig, img, -a.steps if a.advance else a.steps,
                                a.idle_only)
            if bad:
                sys.exit("REFUSED, not a Stage Z image "
                         f"{way} {a.steps} steps"
                         + (" (idle rows only)" if a.idle_only else "")
                         + ": " + "; ".join(bad))
            what = (f"Stage Z, {way} {a.steps} steps"
                    + (", idle rows only" if a.idle_only else ""))
        if sha != m59img.ORIGINAL_SHA256:           # the way back is never held up
            why = preflash.refusal(sha)
            if why:
                sys.exit(f"REFUSED, not passed at the desk: {why}\n(sha256 {sha}; "
                         "ecu/README.md, *The gate before a write*)")
            what += "; passed at the desk (preflash.py)"
        print(f"image   {a.image}\nsha256  {sha}\nwhat    {what}\n"
              "NefMoto sends it unchanged (checked)")
        if not a.yes and not ask(
                "Switch ON (pin 43 at +12 V) and THEN the ignition on; "
                "engine off and cold; lights, blower, seat heaters, radio "
                "off; VCDS closed; laptop on mains, sleep off."):
            return 1
        out = run(exe, ["kwp", "write", "full", "--layout", "29F200", "-f", "-vv"]
                  + slow + usb + [a.image], log)
        # Decision (14/12/2026, after an independent review): only a success
        # line with no failure line is a success. A failure line wins over a
        # success line, and a cancel or no verdict at all is not a success
        # either: each has its own exit code, so nothing that branches on it
        # can read an unknown write as a written ECU.
        # **And a success line beside a cancel is no verdict** (the audit's
        # E09.1): the two cannot both be true, so what the ECU holds is not
        # known -- the same way out as with no line at all.
        ok = WRITE_OK in out
        failed = any(w in out for w in WRITE_FAIL)
        cancelled = CANCELLED in out
        say_counts(out, a.out, what, sha=sha, erased=ERASE_ASKED in out,
                   whole=ok and not failed and not cancelled)
        if failed:
            print("\nThe tool says the write FAILED"
                  + (" (and also printed a success line: trust the failure)"
                     if ok else "")
                  + ". Next: ignition OFF, "
                  f"LEAVE THE SWITCH ON, wait {OFF_WAIT_S} s, ignition ON, "
                  "`write` again (NefMoto: a failed write is not cleared "
                  "while the ECU stays powered). Do not start the engine.")
            return 1
        if ok and cancelled:
            print("\nno verdict line found that stands: the tool says both that the "
                  "write succeeded and that it was cancelled. Read the output above. "
                  "Do not start the engine until a `read --expect` says what the ECU holds.")
            return 4
        if ok:
            print("\nthe tool says the write SUCCEEDED.")
            # the owner, 27/12/2026: the cable leaves at once, the minute is the
            # ignition's alone
            print("\nNext: ignition OFF, the cable out at once, and the ignition "
                  f"left OFF for at least {OFF_WAIT_S} s; then "
                  "ignition ON: the accelerator not touched and the engine not "
                  "started until the throttle's positioner has stopped buzzing, "
                  "some 20 s (no 098); the owner clears the engine's codes (VCDS, "
                  "or over CAN with the USBtin in); the other units' "
                  "no-communication codes are left (no read-back: "
                  f"ecu/README.md; `read --expect {a.image}` only if a doubt asks for it).")
            return 0
        if cancelled:
            print("\nthe tool CANCELLED before erasing (a prompt -f did not "
                  "skip): run the same ecuflash command by hand in a "
                  "terminal and press Enter at its prompt. NOT WRITTEN.")
            return 3
        print("\nno verdict line found: read the output above. Do not start "
              "the engine until a `read --expect` says what the ECU holds.")
        return 4
    return 2


if __name__ == "__main__":
    sys.exit(main())
