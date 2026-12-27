#!/usr/bin/env python3
"""The idle's settings asked for over CAN: two against each other in one
stop, or one kept. One request at a time.

Written 24/12/2026 for the images whose recipe ends in `-tel9` from release
12 on (`ecu/m59try.py`; ecu/README.md, *The idle's settings, tried against
each other*; ecu/frames.md). Such an image has a setting of its own for the
idle -- release 12 `tooth48` -- in force until another is kept; 0 is release
11's idle. This tool listens, and with `--confirm` sends **one**
request on 0x6B8, listens again and says what the ECU made of it.

    python tools/ecutry.py                                    # what is in force: listens alone
    python tools/ecutry.py --try 0 tooth48                    # what it would send
    python tools/ecutry.py --try 0 tooth48 --confirm --running --release 12
    python tools/ecutry.py --stop --confirm --running --release 12
    python tools/ecutry.py --stand 0 --confirm --persistent --release 12         # release 11's idle
    python tools/ecutry.py --stand tooth48 --confirm --persistent --release 12   # and back
    python tools/ecutry.py --restore --confirm --persistent --release 13         # the image's own
    python tools/ecutry.py --expect tooth48 --release 12      # exit 1 unless it stands so

**A setting** is `0`, or of these, joined by `+`: `tooth32`, `tooth48`,
`tooth64` -- the idle's timed spark given the speed of the last tooth, so
many microseconds for each rpm; `early3` ... `early40` -- the injection
ends so many teeth of 6 degCA earlier, at the standing idle alone; `half`
-- the stabiliser's own curves halved; **from release 13** `rich500` or
`rich550` -- the lambda controller takes the front probe for rich from
500 or 550 mV for the image's 435, at the standing idle alone, so that the
idle's mixture is a little richer (not with `half`; an image before
release 13 is not asked for it). Release 13 runs `tooth48+early30` by itself.

**An order** (`--try A B`): the ECU itself goes from A to B and back in
`--blocks` blocks of `--block` seconds -- 64 of 23 s, 24.6 minutes, unless
told otherwise --, A B B A B A A B ..., so that what drifts or comes round
by itself meets both alike, and says on 0x6B6 at every moment which is in
force. **It needs the car standing at the idle
and ends by itself** -- through, or as soon as the car no longer stands at
the idle with the pedal let go -- and the idle is then the kept setting's.
`abtest.py` reads it, off a capture still being written too. **The
adapter's port is one program's**: the capture is stopped for a request
and started again behind it; the seconds between are lost, the order runs on.

**One setting for every later start** is `--stand S`, which needs
`--persistent`: kept until another is, or a write or the battery off empties
the ECU's kept RAM and the image's own is back. **`--stand 0` is the way back
to release 11's idle**, and is kept like any other. **`--restore`, from
release 13, drops whatever is kept**: the image's own setting in force at
once and at every later start, whichever that image's is -- the one request
that needs no setting named (the owner, 26/12/2026: the converter's gesture
sends it, so that an image's new default asks for no new converter). It
needs `--persistent` like `--stand`; an image before release 13 is not asked.

**The wheel.** `tooth...` leans on two constants of this car's crank
wheel, which `abtest.py CAPTURE --wheel` reads off any warm idle. **Before
work on the crank's sensor or its sender wheel `--stand 0`**, and the check at the
first warm stop behind it before the last tooth is let back in; after a flywheel or a
clutch of another mass the check alone (ecu/README.md).

**What should stand** (`--expect S`, listening alone): exit 1 unless S is in
force and no order runs -- **and with `--kept none` unless nothing is kept**,
with `--kept S2` unless S2 is (the audit's A022.2, 27/12/2026: release 13's
own setting in force reads the same whether nothing is kept or a copy of it
is, and a kept copy would outlive the next image's new default). What is kept
is said only once a page 2 was heard.

**When.** The ECU takes a request before the start (an order never) or
with the engine running, the car standing and the engine at the idle; else
it refuses, and says so. With the engine running this tool wants
`--running` besides. **Accepted** only where the last two of the tuning's
records after the frame are alike and carry the request's number, and the
setting shown is the one asked for. Nothing is sent again by itself.
**Until the ECU's answer is heard the tool listens on**, `--listen` and
`--wait` seconds and then two at a time up to 30 in all: with the engine
stopped the adapter catches a page of 0x6B6 every second or two, and 8 s
did not hold two readings alike of each (25/12/2026: `--stand 0` said NO
ANSWER of a request the ECU had taken).

**Who runs it** (CLAUDE.md): the owner, or a session on his word for that
one request, each time -- never as a step of a routine, never on an
earlier word.
"""
import argparse
import sys

import busframes  # noqa: F401  (puts ecu/ on the path)
import ecuclear
import ecutune
import m59bus
import m59img
import m59try

UNIT_S = m59try.UNIT / 100.0            # a unit of an order's block
ANY = object()                          # `--kept` not asked: whatever is kept
#: A block's length where none is given: 64 of them are 24.6 min, and short
#: ones know the difference better (`abtest.py`, *What it can see*).
BLOCK_S = 23.0


def setting(text):
    """A setting by its words, or by its number."""
    return int(text) if text.isdigit() and int(text) < m59try.MOST else m59try.parse(text)


def words(trial):
    """What `m59try.read()` made of the four bytes, in a line."""
    if trial["runs"]:
        return (f"an order runs: block {trial['block']}, setting {m59try.words(trial['setting'])}, "
                f"some {trial['left']:.0f} s of it left; kept {m59try.kept_words(trial['kept'])}")
    return (f"setting {m59try.words(trial['setting'])}; kept {m59try.kept_words(trial['kept'])}; "
            f"{trial['ended']}")


def standing(s):
    """The newest setting shown twice in a row, of the last four readings
    (a block's change may fall between two); None with none."""
    last = [t for _, t in s["trials"][-4:]]
    for one, two in zip(last[-2::-1], last[:0:-1]):
        if all(one[k] == two[k] for k in ("setting", "runs", "kept")):
            return two
    return None


def ask_of(a):
    """(the request's operation, its bytes, what it says in words) of the
    arguments, or None; ValueError for what the ECU would refuse."""
    if a.stop:
        return m59try.OP_TRY, (0, 0, 0, 0), "the order stopped, the kept setting or the image's own back"
    if a.stand is not None:
        s = setting(a.stand)
        return m59try.OP_STAND, (s, 0, 0, 0), f"setting {m59try.words(s)} now and at every later start"
    if a.restore:
        return m59try.OP_RESTORE, (0, 0, 0, 0), ("the kept setting dropped: the image's own now "
                                                 "and at every later start")
    if a.pair is None:
        return None
    one, two = map(setting, a.pair)
    units = round(a.block / UNIT_S) if 0 < a.block <= 256 * UNIT_S else 0
    if not 1 <= units <= 255:
        raise ValueError(f"a block is {UNIT_S:.2f} to {255 * UNIT_S:.0f} s")
    if a.blocks % 2 or not 2 <= a.blocks <= m59try.MOST_BLOCKS:
        raise ValueError(f"the blocks are an even number, 2 to {m59try.MOST_BLOCKS}")
    return m59try.OP_TRY, (one, two, units, a.blocks), (
        f"A {m59try.words(one)} against B {m59try.words(two)}, {a.blocks} blocks of "
        f"{units * UNIT_S:.1f} s, {a.blocks * units * UNIT_S / 60:.1f} min")


def as_asked(op, args, trial, own=None):
    """Whether what is shown is what `op` asked for. `own`: the image's own
    setting, None where no recipe says it."""
    if op == m59try.OP_STAND:
        return not trial["runs"] and trial["setting"] == trial["kept"] == args[0]
    if op == m59try.OP_RESTORE:
        return (not trial["runs"] and trial["kept"] is None
                and own in (None, trial["setting"]))
    if not args[2]:
        back = own if trial["kept"] is None else trial["kept"]
        return not trial["runs"] and back in (None, trial["setting"])
    return (trial["runs"] and trial["block"] < args[3]
            and trial["setting"] == args[m59try.turn(trial["block"])])


def session(ser, ask, confirm, path, listen_s=ecuclear.LISTEN_S, wait_s=ecuclear.LISTEN_S,
            out=sys.stdout, clock=ecutune.time.monotonic, expect=None, persistent=False,
            running=False, release=None, kept=ANY):
    """Listens, sends `ask` (`ask_of()`'s) when `confirm` and nothing stands
    against it, listens again. The exit code: 0 accepted, or nothing asked
    for, or as `expect` (a setting, no order running) **and as `kept`**
    (None: nothing kept; a setting: that one; `ANY`: not asked -- the
    audit's A022.2: the image's own setting in force reads the same with
    nothing kept and with a copy of it kept); 1 sent and not accepted, or
    not as expected; 2 not sent. What is kept is never taken from a page 9
    alone: `ecutune.state()` gives the readings behind the first page 2."""
    lines, _, before, _ = ecutune.heard(
        ser, path, listen_s, clock,
        lambda s: ecutune.refusal(s, release) is None and standing(s) is not None)
    print(f"before: {ecutune.words(before)}", file=out)
    now = standing(before)
    why = ecutune.refusal(before, release)
    if why is None and before["release"] < m59bus.TRIAL_RELEASE:
        why = (f"release {before['release']} has no settings of the idle: "
               f"release {m59bus.TRIAL_RELEASE} on")
    if why is None and now is None:
        why = "the idle's setting was not seen twice alike"
    if now is not None and before["release"] is not None and before["release"] >= m59bus.TRIAL_RELEASE:
        print(f"        {words(now)}", file=out)
    if why is not None:
        print(f"{'NOT AS EXPECTED' if expect is not None else 'NOT SENT'}: {why}", file=out)
        return 1 if expect is not None else 2
    if ask is None:
        if expect is None:
            return 0
        same = not now["runs"] and now["setting"] == expect
        if same and kept is not ANY and now["kept"] != kept:
            print(f"NOT AS EXPECTED: kept {m59try.kept_words(now['kept'])}, not "
                  f"{m59try.kept_words(kept)}", file=out)
            return 1
        print("AS EXPECTED" + ("" if kept is not ANY or now["kept"] is None or not same else
                               f" -- and {m59try.words(now['kept'])} is kept: --kept none asks "
                               f"that nothing is") if same else "NOT AS EXPECTED", file=out)
        return 0 if same else 1
    op, args, what = ask
    past = [s for s in args[:1 if op == m59try.OP_STAND else 2] if s >= m59try.most(before["release"])]
    if past:
        why = (f"release {before['release']} has no {m59try.words(past[0])}: the probe's "
               f"threshold is a setting from release {m59try.RICH_FROM} on")
    elif op == m59try.OP_RESTORE and before["release"] < m59try.RESTORE_FROM:
        own = m59img.own_setting(before["release"])
        why = (f"release {before['release']} has no RESTORE (release {m59try.RESTORE_FROM} on): "
               f"its own setting is asked for by name, --stand "
               f"{m59try.words(own) if own is not None else 'S'}")
    elif op in (m59try.OP_STAND, m59try.OP_RESTORE) and not persistent:
        why = "it changes every later start: that needs --persistent besides --confirm"
    elif op == m59try.OP_TRY and args[2] and not before["rpm"]:
        why = "an order runs at the standing idle alone: the engine is not running"
    elif op == m59try.OP_TRY and not args[2] and not now["runs"]:
        why = "no order runs"
    why = why or ecutune.not_now(before, running)
    if why is not None:
        print(f"NOT SENT: {why}", file=out)
        return 2
    number = before["records"][-1][1]["number"] % 255 + 1
    send = ecutune.frame(op, number, *args)
    if not confirm:
        print(f"{what}\nnothing sent (no --confirm); with it: {send.decode()}", file=out)
        return 0
    cut = before["end"]
    ser.write(send + ecuclear.CR)
    ser.flush()
    _, answers, after, waited = ecutune.heard(
        ser, path, wait_s, clock,
        lambda s: ecutune.settled(verdict(before, s, standing(s), op, args, number)[0]), lines, cut)
    print(f"sent {send.decode()} ({what}; request {number}) at {cut:.2f} s of the capture; "
          "the adapter: " + ("took it" if "z" in answers else
                             "REFUSED it (BEL)" if "BEL" in answers else
                             "no answer to the command"), file=out)
    then = standing(after)
    print(f"after:  {ecutune.words(after)}" + ecutune.waited_words(waited, wait_s)
          + (f"\n        {words(then)}" if then else ""), file=out)
    word, said = verdict(before, after, then, op, args, number)
    print(f"{word.upper()}: {said}", file=out)
    return 0 if word == "accepted" else 1


def verdict(before, after, then, op, args, number):
    """(word, what happened), the word as `ecutune.verdict()`'s."""
    if after["alike"] < 2 or then is None:
        return "no answer", "no two alike since the frame -- is the ECU still sending?"
    old, new = before["records"][-1][1], after["records"][-1][1]
    if not new["whole"]:
        return "odd", "the record is not whole: read the capture"
    if new["number"] != number:
        return (("not taken in", "the record stands as before: the ECU did not take the frame in")
                if new == old else
                ("odd", "the record changed without this request's number: read the capture"))
    if new["refused"]:
        return "refused", ("the ECU refused it: the car moving, the pedal touched, the engine off "
                           "the idle, or a value out of its limits; what was in force stays")
    if not as_asked(op, args, then, m59img.own_setting(after["release"])):
        return "odd", "the request's number, but not what it asked for: read the capture"
    return "accepted", words(then)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    what = ap.add_mutually_exclusive_group()
    what.add_argument("--try", dest="pair", nargs=2, metavar=("A", "B"),
                      help="two settings against each other, the ECU changing them")
    what.add_argument("--stop", action="store_true", help="end the order that runs")
    what.add_argument("--stand", metavar="S",
                      help="one setting, 0 too, now and at every later start (needs --persistent)")
    what.add_argument("--restore", action="store_true",
                      help="from release 13: the kept setting dropped, the image's own now and "
                           "at every later start (needs --persistent)")
    what.add_argument("--expect", metavar="S",
                      help="listening alone: exit 1 unless this setting stands and no order runs")
    ap.add_argument("--kept", metavar="S",
                    help="with --expect: exit 1 as well unless this setting is the kept one; "
                         "`none`: unless nothing is kept (the image's own in force by itself)")
    ap.add_argument("--block", type=float, default=BLOCK_S, metavar="S",
                    help="--try: a block's length (default %(default).0f s)")
    ap.add_argument("--blocks", type=int, default=m59try.MOST_BLOCKS, metavar="N",
                    help="--try: how many, an even number (default %(default)s)")
    ap.add_argument("--persistent", action="store_true", help="--stand, --restore: meant so")
    ecutune.options(ap)
    a = ap.parse_args(argv)
    try:
        ask = ask_of(a)
        expect = None if a.expect is None else setting(a.expect)
        kept = ANY if a.kept is None else None if a.kept == "none" else setting(a.kept)
    except ValueError as e:
        ap.error(str(e))
    if a.kept is not None and a.expect is None:
        ap.error("--kept goes with --expect")
    if a.confirm and ask is None:
        ap.error("--confirm sends a request: --try, --stop, --stand or --restore")
    if a.confirm and a.release is None:
        ap.error("--confirm sends: say which image it is for, --release N (0x6B2 names it when listening)")
    return ecutune.at_the_adapter(a, lambda ser, path: session(
        ser, ask, a.confirm, path, a.listen, a.wait, expect=expect, persistent=a.persistent,
        running=a.running, release=a.release, kept=kept))


if __name__ == "__main__":
    sys.exit(main())
