#!/usr/bin/env python3
"""The ECU's new frames looked at before the first start, cell by cell.

*The owner*, 23/12/2026: every new frame checked before the engine is first
started on an image, and not after a drive -- with anything out of place
there is no drive, and the ECU's code is put right. For the images whose
recipe ends in `-tel9` (0x6B4, 0x6B5, 0x6B6 and 0x6B2; `ecu/frames.md`).
It reads a capture, one still being written too, and sends nothing:

    python tools/firstlook.py CAPTURE --release 10           # before the start
    python tools/firstlook.py CAPTURE --release 10 --idle    # the first idle, standing
    python tools/firstlook.py CAPTURE --release 12 --setting 0   # after `ecutry.py --stand 0`
    python tools/firstlook.py CAPTURE --release 14 --later   # a later key: the four may have moved

**Before the start** (the ignition on, the engine stopped, twenty seconds
and one slow press of the accelerator to the floor): the frames come at
their rates by the ECU's own counter, each page in its turn, no older frame
beside them; 0x6B2 is whole, of this release, **says IMAGE in every status
and carries the very four of the image's recipe** (the audit's A023.1: a
write empties the kept RAM, so on the first key nothing else is right -- a
SAVE's four hold the trim off though the numbers be the same); the
tuning's record is whole and the image's own -- nought to release 16, from
release 17 the recipe's default set, each cylinder's own spark at full load
(`m59img.own_tune`), nothing kept or asked for --; the idle's setting (release 12 on) is
the image's own by its recipe and none is kept, or, with `--setting`, the
one kept since the write; the fault page reads; and **every cell
stands where it does with the engine stopped**. Those values are not
guessed: the older frames carried the same cells through the same state on
18 captures (`90`-`116`), and most are one number on all of them -- the
lambda controller 32,768, the spark 96, the cap 0. The air by the meter was
never sent before: its value at rest is read in the ECU's code (0x0D46E, the
word 40 of the image's table).

**What that cannot show**: a cell that rests at a constant is shown to be
the right constant, not to move. `--idle` reads the cells that live only
with the engine turning, from ten seconds after the start to the first
metre driven: the roughness, the air and the load it makes, the spark and
its step from the tuning (nought), the knock sensor, the fuel factor
against 0x6B2's four, the cylinder counter against 0x280's engine speed.

**Two things the adapter and the ECU's own tests do, not the image**
(`146`, 28/12/2026: three NO GOs at the car that were the tool's). A pass of
the sixteen is held to the 0x6B4s caught of that same pass (`even()`): on
the pass that sends 0x6B2 as well the adapter catches half of all three.
And at `--idle` **the lambda controller is judged on the loop**: off it the
controller rests at nought or is a test's own -- the secondary air's ramps
it to +30 % for some four seconds at a first idle --, which is said and not
judged.

**Once the car has idled the trim moves the four**: `--idle`, and `--later`
for a key after the first, take any four the trim may stand on
(`m59tel.trim_near`: within its reach of the image's, their sum), still
IMAGE alone; four saved on purpose are said, and are no GO, for the trim
is off with them.

GO (exit 0) with every line in place; **NO GO (exit 1)** with one out of
it; exit 2 where too little was heard to say. Standard library only.
"""
import argparse
import bisect
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import busframes  # noqa: E402
import canlog  # noqa: E402
import ecuframe  # noqa: E402
from busframes import m59bus, m59try, m59tune  # noqa: E402
from ecuframe import m59tel  # noqa: E402
import m59img  # noqa: E402

FAST, CYL, REST = m59bus.FAST, m59bus.CYL, m59bus.REST
OLDER = (m59tel.CAN_ID, m59tel.CAN_ID2, m59tel.CAN_ID4)
#: The first seconds after the ignition, left out: the ECU still fills them.
SETTLE_S = 2.0
#: From the start to the idle that is read, and the least of either stretch.
AFTER_START_S, LEAST_S = 10.0, 10.0
#: 0x280's throttle at the floor and at rest (the owner's pedal, 19/12/2026:
#: 221 and 35), and the plate that goes with each (`95`: 211 and 12).
IDLE_ROW = 1000                     # above it the factor's map runs down to 1,480's row (`119`, a cold idle)
GAPS_LEAST = 10                     # passes behind a gap that say something of the ECU
GAPS_EACH, EVEN = 5, 0.25           # the same of one pass of the sixteen; a pass short of the others
FLOOR, REST_AT, PLATE_OPEN, PLATE_SHUT = 200, 45, 150, 40
#: The positioner's own pass over its stops at the first ignition-on after a
#: write, the pedal at rest: the plate is held against the pedal only behind
#: it. `143`, 27/12/2026, the first capture begun before that ignition: the
#: plate on its closed stop 0.5 s after the ECU's first frame, at 24 deg from
#: 2.2 to 3.0 s, at the start's position from 3.9 s on -- and 89 passes
#: "against the pedal" in a look that was a NO GO for it.
PASS_S = 5.0
#: 0x6B6's pages: how often each has to come, and the stretch by which the
#: rarest has -- the adapter catches a page behind two other frames 0.3 to 1.1
#: times a second (`117`-`144`), so the least of them in any 20 s was 0 to 23
#: times, in any 60 s 6 to 47. Under that stretch a page too seldom is not
#: enough heard, not the ECU's fault (`143` at 25 s: page 9 four times, NO GO).
PAGES_LEAST, PAGES_BY_S = 5, 60.0


def one(*values):
    return lambda v, _: v in values


def span(lo, hi):
    return lambda v, _: lo <= v <= hi


def within(mask):
    return lambda v, _: not v & ~mask


def own_factor(v, ctx):
    """128, or the cylinder's byte of 0x6B2."""
    return v == 128 or v in ctx.get("four", {}).values()


def own_byte(c):
    """The image's own idle byte of cylinder c, by its recipe's maps."""
    return lambda v, ctx: v == ctx.get("own", {}).get(c)


def own_setting(v, ctx):
    """The idle's setting that should be in force: the image's own by its
    recipe, or the one kept since (`--setting`)."""
    return v == ctx.get("setting")


def kept_setting(v, ctx):
    """Nothing kept, or the setting kept since."""
    return v == ctx.get("kept", 0)


def no_order(v, ctx):
    """No order since the key; the one asked to be kept may be this key's."""
    return v == 0 or bool(ctx.get("kept")) and v == 4 * m59try.ASKED


def a_place(v, _):
    """A place in the A/D scan's table (`m59bus.scan_age`)."""
    return m59bus.scan_age(v) is not None


ANY = span(0, 0xFFFF)
#: name: (what must hold with the engine stopped, what at a standing idle).
#: The second is held by the middle 98 % of its values; None is not judged.
CELLS = {
    "cyl": (one(0), None), "nocount": (one(1), None), "loop": (one(0), None),
    "maf": (one(40), span(35, 140)), "plate": (span(8, 215), span(1, 35)),
    "spark": (one(96), span(60, 114)), "front": (span(80, 135), span(38, 222)),
    "lambda": (one(0x8000), span(28000, 37500)),
    "batch": (one(0), None), "band": (one(0, 1), None),
    "rough": (one(0), span(-4000, 4000)), "misf": (one(0), None),
    "retard": (one(0), one(0)), "knock": (one(0), span(1, 80)),
    "factor": (own_factor, own_factor),
    "load": (span(0, 99), span(2200, 6900)), "cap": (one(0), span(12000, 19000)),
    "rear": (span(80, 135), span(38, 222)), "spark_all": (one(96), span(68, 100)),
    "spark_tune": (one(0), one(0)),
    "altitude": (span(108, 135), span(108, 135)), "intake": (span(30, 190), span(30, 190)),
    "supply": (span(143, 214), span(171, 214)), "adapt_add": (span(-32, 32), span(-32, 32)),
    "adapt_mul": (span(96, 160), span(96, 160)), "rear_term": (span(-20, 20), span(-20, 20)),
    "idle_set": (one(0), span(74, 170)),
    "idle_reg": (one(0x8000), span(27500, 36500)),
    "idle_learnt": (span(29500, 34000), span(29500, 34000)),
    "idle_c5": (one(38, 166), None), "idle_c4": (one(0), one(0)),
    "loop_front": (one(0), None), "loop_rear": (one(0), None),
    "heat_front_on": (one(0), None), "heat_rear_on": (one(0), None),
    "evap_state": (one(0, 36), None), "ready": (within(0x6D), within(0x6D)),
    "ready4": (one(0), None),
    "heat_front": (one(20), span(6, 26)), "heat_rear": (one(20), span(6, 26)),
    "evap_duty": (one(0), None), "evap_lambda": (one(0), None), "evap_flow": (one(0), None),
    "cleared": (span(0, 20), span(0, 20)),
    "run_time": (ANY, ANY), "since": (one(0), None), "misf_sum": (one(0), None),
    **{f"own{c}": (own_byte(c), own_byte(c)) for c in (1, 2, 3, 4)}, "scan": (a_place, a_place),
    # the idle's setting (release 12 on): after a write the image's own, none kept, no order;
    # with --setting the one kept since
    "trial_now": (own_setting, own_setting), "trial_block": (no_order, no_order),
    "trial_left": (one(0), one(0)), "trial_kept": (kept_setting, kept_setting),
    # the converter's test (page 10, release 16 on): the count between its start and its goal by the
    # code (`08DA[26]` 25, `0164[FC]` 2,500; 25 at the desk with the engine stopped and at an idle);
    # the rest is the engine's own from the last trip, read and not judged -- no capture has them yet
    "cat_count": (span(0, 2500), span(0, 2500)), "cat_mean": (ANY, ANY), "cat_temp": (ANY, ANY),
    "cat_state": (ANY, ANY), "cat_rear": (ANY, ANY), "cat_model": (ANY, ANY),
    # the knock control's counts and the camshaft's edge (page 11, release 19 on): counts that turn
    # over and are never set, and an edge no capture has shown yet -- read, not judged
    "knock_at": (ANY, ANY), "knock_ref": (ANY, ANY), "knock_level": (ANY, ANY), "knock_put": (ANY, ANY),
    "knock_judged": (ANY, ANY), "cam_edge": (ANY, ANY),
    # the crank's teeth on the fuel cut (page 12, release 19 on): sums the boot sets to nought and
    # only an overrun at 1,280 rpm and over adds to -- before the start nought to the count, which
    # is also the RAM they stand in (D600, over everything the factory's program uses) answering
    "teeth_at": (span(0, 1), span(0, 3)), "teeth_first": (one(0), span(-32768, 32767)),
    "teeth_second": (one(0), span(-32768, 32767)), "teeth_first_n": (one(0), ANY),
    "teeth_second_n": (one(0), ANY),
    # how loud each decided knock was (page 13, release 20 on): in the same RAM, nought from the
    # boot, and no knock is decided before the engine turns under load
    **{f"heard_{x}{k}": (one(0), ANY) for x in ("at", "loud", "limit") for k in (0, 1)}, "heard_n": (one(0), ANY),
}
#: What the ECU's memory holds after a write or a battery off.
FRESH = {"adapt_add": 0, "adapt_mul": 128, "altitude": 115, "band": 0, "ready": 0x6D,
         "idle_learnt": 0x8000}


def fields_of(can_id, page=None):
    return {FAST: m59bus.FAST_FIELDS, CYL: m59bus.CYL_FIELDS}.get(can_id) or m59bus.REST_PAGES[page]


def in_units(name, v):
    """" = 21.0 degC", or nothing for a cell with no scale."""
    if name == "trial_now":
        return f" = {m59try.words(v)}"
    if name == "trial_kept":
        return f" = {m59try.kept_words(m59try.read(0, kept=v)['kept'])}"
    if name == "maf":
        return f" = {m59tel.scaled2('air', v):.2f} g/s"
    if name in ("load", "cap", "knock"):       # as the ECU holds them
        return ""
    for scale in (m59tel.SCALE, m59tel.SCALE2):
        if name in scale:
            unit, f = scale[name]
            return f" = {f(v):.4g} {unit}".rstrip()
    return ""


class Look:
    """The lines of one stretch, and what is wrong or wanting in it."""

    def __init__(self, out):
        self.out, self.wrong, self.wanting = out, [], []

    def line(self, ok, what, text):
        """`ok`: True, False, or None for not enough heard."""
        word = {True: "ok ", False: "NO ", None: "?  "}[ok]
        print(f"  {word} {what:<14} {text}", file=self.out)
        if ok is False:
            self.wrong.append(what)
        elif ok is None:
            self.wanting.append(what)

    def verdict(self, stage):
        if self.wrong:
            print(f"NO GO {stage}: {', '.join(self.wrong)}", file=self.out)
            return 1
        if self.wanting:
            print(f"NOT ENOUGH HEARD {stage}: {', '.join(self.wanting)}", file=self.out)
            return 2
        print(f"GO {stage}: every line in place", file=self.out)
        return 0


def stretch(frames, idle):
    """(t0, t1) in seconds of the part that is read, or None: before the
    start -- to the end where there was none --, or from `AFTER_START_S`
    after it to the first metre."""
    t = lambda f: (f.ts_ms - frames[0].ts_ms) / 1000.0  # noqa: E731
    start = move = None
    for f in frames:
        if f.can_id == 0x280 and start is None and len(f.data) >= 4 and (f.data[2] or f.data[3]):
            start = t(f)
        if (f.can_id == 0x1A0 and start is not None and move is None and len(f.data) >= 4
                and (f.data[2] | f.data[3] << 8) * 0.005 > 0.5):
            move = t(f)
    end = t(frames[-1])
    first = next((t(f) for f in frames if f.can_id in m59bus.IDS or f.can_id in OLDER), None)
    if first is None:
        return None
    if idle:
        a, b = (None, None) if start is None else (start + AFTER_START_S, end if move is None else move)
    else:
        a, b = first + SETTLE_S, end if start is None else start - 0.3
    return None if a is None or b - a < LEAST_S else (a, b)


def behind_a_gap(got, counter=None):
    """The passes 0x6B6 is due on whose 0x6B5 the adapter missed: (on how
    many of them 0x6B6 came, how many) -- of every pass, or of the one with
    this count. The USBtin loses the third of three
    frames sent back to back -- the factory's own 0x480 behind 0x280 and
    0x288 as well (`116`: a quarter of them came) --, so the rate alone
    judges the adapter; with the second one missed the third stands behind a
    gap, and what comes then is what the ECU sent (`117`, 23/12/2026: 357 of
    409, against 123 of 1,564 behind a 0x6B5 caught)."""
    def times(can_id):
        by = {}
        for at, f in got[can_id]:
            by.setdefault(f["counter"], []).append(at)
        return by

    def near(by, counter, at):
        v = by.get(counter, [])
        k = bisect.bisect_left(v, at - 0.05)
        return k < len(v) and v[k] < at + 0.05
    cyl, rest = times(CYL), times(REST)
    alone = [near(rest, f["counter"], at) for at, f in got[FAST]
             if m59bus.due(f["counter"])[0] and not near(cyl, f["counter"], at)
             and counter in (None, f["counter"])]
    return sum(alone), len(alone)


def even(got, can_id, span_s):
    """Whether 0x6B5 or 0x6B6 came on each of its passes of the sixteen:
    (True, "") where it did; else (None under `PAGES_BY_S` -- listen on --
    or False, the passes that fell short). **A pass is held to the 0x6B4s
    the adapter caught of that same pass**, not to the other passes: on the
    pass that sends 0x6B2 as well the three stand one frame further back
    and the adapter catches half of them (`146`, 28/12/2026: two NO GOs
    before the first start, 0x6B6 at 0.39 of its mean on one pass of eight
    with 0x6B4 on that pass as short). A pass short of `EVEN` of the others
    even so is the adapter's where 0x6B6 came behind a 0x6B5 it had missed
    (`behind_a_gap()`, on that pass alone, `GAPS_EACH` of them)."""
    fast = collections.Counter(f["counter"] for _, f in got[FAST])
    mine = collections.Counter(f["counter"] for _, f in got[can_id])
    passes = range(can_id == REST, 16, 1 if can_id == CYL else 2)
    share = {c: mine[c] / max(fast[c], 1) for c in passes}
    mean = sum(share.values()) / len(share)
    short = []
    for c in passes:
        if share[c] > EVEN * mean:
            continue
        came, of = behind_a_gap(got, c) if can_id == REST else (0, 0)
        if not (of >= GAPS_EACH and came >= 0.5 * of):
            short.append(c)
    if not short:
        return True, ""
    return (None if span_s < PAGES_BY_S else False,
            "; on pass " + ", ".join(map(str, short)) + " of the sixteen it came on under "
            f"{100 * EVEN:.0f} % of what the others give"
            + (" -- listen on" if span_s < PAGES_BY_S else ""))


def rates(look, got, span_s, last):
    """The three frames by the ECU's own counter: how many it sent, how many
    came, none twice, the longest silence."""
    fast = got[FAST]
    passes = lost = twice = 0
    silence = 0.0
    for (ta, a), (tb, b) in zip(fast, fast[1:]):
        step = (b["counter"] - a["counter"]) & 15
        twice += step == 0 and tb - ta < 0.05
        gap = tb - ta
        silence = max(silence, gap)
        passes += step + 16 * max(0, round((gap * 100 - step) / 16))
    lost = passes - (len(fast) - 1)
    rate = passes / (fast[-1][0] - fast[0][0])
    look.line(97 <= rate <= 101, "0x6B4 rate",
              f"{rate:.1f} passes a second by its counter, {100 * lost / max(passes, 1):.0f} % not caught, "
              f"the longest silence {silence:.2f} s")
    look.line(not twice, "0x6B4 twice", f"{twice} sent twice")
    look.line(silence < 1.0, "0x6B4 silence", f"{silence:.2f} s at the most")
    for can_id, share in ((CYL, 1.0), (REST, 0.5)):
        n = len(got[can_id]) / (len(fast) * share)
        by = [sum(1 for _, f in got[can_id] if f["counter"] == c)
              for c in range(can_id == REST, 16, 1 if can_id == CYL else 2)]
        enough, more = n >= 0.5, ""
        if can_id == REST and not enough:
            came, of = behind_a_gap(got)
            enough = of >= GAPS_LEAST and came >= 0.5 * of
            more = f"; where the adapter had missed the 0x6B5 before it, it came on {came} of {of}"
        each, short = even(got, can_id, span_s)
        look.line(each if enough and n <= 1.35 else False, f"0x{can_id:03X} rate",
                  f"{len(got[can_id]) / span_s:.0f} a second, {100 * n:.0f} % of what 0x6B4's give, on "
                  f"its {len(by)} passes of 16 (the adapter misses more of what goes out "
                  f"behind another frame{more}){short}")
    bad = sum(1 for _, f in got[REST]
              if m59bus.due(f["counter"]) != (True, f["page"] == 0))
    look.line(not bad, "0x6B6 turns", f"{bad} of {len(got[REST])} pages on a pass that is not theirs")
    by_page = [sum(1 for _, f in got[REST] if f["page"] == p) for p in range(last + 1)]
    enough = min(by_page) >= PAGES_LEAST
    look.line(enough or (None if span_s < PAGES_BY_S else False), "0x6B6 pages",
              f"0 to {last} came " + " / ".join(map(str, by_page)) + " times"
              + ("" if enough or span_s >= PAGES_BY_S else
                 f": each {PAGES_LEAST} times within {PAGES_BY_S:.0f} s -- listen on"))


def cell(look, name, values, rule, ctx, field, idle, tag=""):
    """One cell against its rule: every value with the engine stopped, the
    middle 98 % of them at the idle."""
    v = sorted(values)
    if not v:
        look.line(None, name + tag, "never came")
        return
    cut = len(v) // 100 if idle else 0
    lo, hi = v[cut], v[-1 - cut]
    ok = all(rule(x, ctx) for x in v[cut:len(v) - cut])
    text = f"{lo}{in_units(name, lo)}" + ("" if lo == hi else f"  to  {hi}{in_units(name, hi)}")
    look.line(ok, name + tag, f"{text}   ({field.what})")


def pedal(look, frames, got, t0, t1):
    """The plate against 0x280's own throttle, over one press to the floor,
    from `PASS_S` after the ECU's first frame: before it the positioner may
    be on its own pass over the stops."""
    t0 += PASS_S - SETTLE_S
    base = frames[0].ts_ms
    seen = [((f.ts_ms - base) / 1000.0, f.data[5]) for f in frames
            if f.can_id == 0x280 and len(f.data) == 8]
    seen = [(t, v) for t, v in seen if t0 <= t < t1]
    ts = [t for t, _ in seen]
    down = up = bad = 0
    for t, f in got[FAST]:
        k = bisect.bisect_left(ts, t - 0.3)
        near = [v for _, v in seen[k:bisect.bisect_right(ts, t + 0.3)]]
        if len(near) < 10:
            continue
        if min(near) >= FLOOR:
            down += 1
            bad += f["plate"] < PLATE_OPEN
        elif max(near) <= REST_AT:
            up += 1
            bad += f["plate"] > PLATE_SHUT
    if down < 20 or up < 20:
        look.line(None, "plate moves", "the accelerator was not held on the floor for a second: "
                                       "the plate is not shown to move")
        return
    look.line(not bad, "plate moves", f"open with 0x280's throttle at the floor and shut with it at rest, "
                                      f"{bad} of {down + up} against it")


def turning(look, got, bursts):
    """The cylinder counter against the engine speed: four ignitions in two
    turns."""
    bt = [t for t, _ in bursts]
    steps = want = 0.0
    for (ta, a), (tb, b) in zip(got[FAST], got[FAST][1:]):
        if tb - ta > 0.045:
            continue
        rpm = [r for _, r in bursts[bisect.bisect_left(bt, ta - 0.05):bisect.bisect_right(bt, tb + 0.05)]]
        if rpm:
            steps += (b["cyl"] - a["cyl"]) & 3
            want += (tb - ta) * sum(rpm) / len(rpm) / 30.0
    if want < 100:
        look.line(None, "cyl counts", "too few passes in a row")
        return
    look.line(abs(steps / want - 1) < 0.05, "cyl counts",
              f"{steps:.0f} ignitions for {want:.0f} by 0x280's engine speed")


def meter(look, got, bursts):
    """The load the maps read against the air the meter gives at that speed."""
    bt = [t for t, _ in bursts]
    maf = [(t, f["maf"]) for t, f in got[FAST]]
    mt = [t for t, _ in maf]
    ratio = []
    for t, f in got[REST]:
        if f["page"]:
            continue
        r = [x for _, x in bursts[bisect.bisect_left(bt, t - 0.25):bisect.bisect_right(bt, t + 0.05)]]
        m = [x for _, x in maf[bisect.bisect_left(mt, t - 0.25):bisect.bisect_right(mt, t + 0.05)]]
        if r and m and f["load"]:
            ratio.append(sum(m) / len(m) * busframes.LOAD_OF_AIR / (sum(r) / len(r)) / f["load"])
    if len(ratio) < 20:
        look.line(None, "maf to load", "too few")
        return
    mid = sorted(ratio)[len(ratio) // 2]
    look.line(0.9 <= mid <= 1.1, "maf to load",
              f"the air makes {mid:.3f} of the load the maps read, in the middle of {len(ratio)}")


def own_state(look, path, frames, second, release, t0, t1, moved=False):
    """0x6B2, the tuning's record, the fault page. Returns the four.
    `moved`: the car has idled on this image, so the trim may have."""
    status = [(t, s) for t, s in ecuframe.fuel_status(path, frames) if t0 <= t < t1]
    timed = [(t, s) for t, s in status if s.get("version") == 6 and s["whole"]]
    whole = [s for _, s in timed]
    if not whole:
        look.line(False if status else None, "0x6B2", "no whole status")
        return {}
    last = whole[-1]
    four = {c: last["bytes"][m59bus.place_of(c)] for c in (1, 2, 3, 4)}
    look.line(len(whole) == len(status), "0x6B2 whole", f"{len(whole)} of {len(status)} statuses")
    # every whole status, not the last alone (the audit's A030.3)
    other = [(t, s["release"]) for t, s in timed if s["release"] != release]
    look.line(not other, "0x6B2 release", f"{last['release']}, asked for {release}"
              + ("" if not other or len(other) == len(whole) else
                 f"; {len(other)} of {len(whole)} statuses of another, the first {other[0][1]} at {other[0][0]:.1f} s"))
    own = m59img.own_idle(release)              # the firing order, as the status has them
    states = {(s["source"], tuple(s["bytes"])) for s in whole}
    right = own is not None and all(
        source == "IMAGE" and (m59tel.trim_near(b, own, m59tel.trim_rule(release).reach)
                               if moved else b == own) for source, b in states)
    look.line(right and not last["rejected"], "0x6B2 the four",
              ", ".join(f"{c}={four[c]}" for c in (1, 2, 3, 4)) + f", "
              + {"IMAGE": "the image's own, the trim on", "SAVED": "saved, the trim off",
                 "TEMP": "a SET of this key's: the ignition off for a minute"}.get(
                     last["source"], last["source"])
              + ("; the last request refused" if last["rejected"] else "")
              + ("" if len(states) == 1 or moved else f"; {len(states)} states in {len(whole)} statuses")
              + ("" if right or own is None or last["source"] != "IMAGE" else "; the recipe's are "
                 + ", ".join(f"{c}={own[m59bus.place_of(c)]}" for c in (1, 2, 3, 4))))
    records = [(t, r) for t, r in busframes.tuning_records(second, release) if t0 <= t < t1]
    if len(records) < 2:
        look.line(None, "the tuning", "its record was not seen twice")
    else:
        r = records[-1][1]
        torn = [t for t, x in records if not x["whole"]]
        records = [(t, x) for t, x in records if x["whole"]]
        # the image's own record: nought to release 16; from release 17 the recipe's default
        # set -- each cylinder's own spark -- begun by the image itself, not kept nor asked for
        num, cells = m59img.own_tune(release) or (0, (0,) * m59tune.CELLS)
        # every whole record, not the last alone: one that agreed hid 54 that did not (A029.6);
        # one that is not whole counts against the image where it is the last, else it is said
        off = [(t, x) for t, x in records if not (
            tuple(x["cells"]) == cells and not x["fell"] and not x["refused"]
            and (not num or x["set"] == num and x["kind"] == "DEFAULT"))]
        among = ""
        if off:
            r = off[-1][1]
            among = (f"; {len(off)} of {len(records)} records so, from {off[0][0]:.1f} to {off[-1][0]:.1f} s"
                     if len(off) < len(records) else "")
        if torn:
            among += f"; {len(torn)} not whole, the last at {torn[-1]:.1f} s"
        right = (False if off or not r["whole"] else None if len(records) < 2 else True)
        look.line(right, "the tuning", m59tune.words(r) + ("" if right or not r["whole"] else
                  "; the image's own is set " + str(num) + ": " + (", ".join(
                      f"{n} {v:+d}" for n, v in zip(m59tune.cell_names(release), cells) if v)
                      or "every cell at nought")) + among)
    n, held = ecuframe.fault_memory([r for r in second if t0 <= r.t < t1])
    look.line(None if n is None else True, "fault page",
              "not read twice alike" if n is None else "the memory empty" if not n else
              f"{n} record{'s' if n != 1 else ''}: ecuframe.py --faults")
    if release >= m59tel.FREEZE_FROM:          # the page's own new bytes (release 14)
        slots, said, thrown = ecuframe.freeze_frames([r for r in second if t0 <= r.t < t1])
        if thrown is not None:
            look.line(thrown == 0, "the trim's windows", f"{thrown} thrown away since the start"
                      + ("" if not thrown else ": its sums did not fit their check"))
        else:                                   # on the empty page and behind a slot alone (A023.4)
            print("       the trim's windows: their count was not on the bus -- "
                  + ("not heard" if not n else "a record in the list and no freeze frame behind it")
                  + "; not shown to be nought", file=look.out)
        if said:
            look.line(len(slots) == said, "freeze frames",
                      f"{len(slots)} of {said} read whole: ecuframe.py --faults")
    return four


def look_at(path, release, idle, out, setting=None, later=False):
    """The exit code of one capture's stretch. `setting`: the idle's setting
    kept over CAN since the write, None for none."""
    frames = [f for f in canlog.parse_file(path)] if os.path.getsize(path) else []
    where = stretch(frames, idle) if frames else None
    stage = "for the first drive" if idle else "for the first start"
    look = Look(out)
    if where is None:
        print(f"{os.path.basename(path)}: no {LEAST_S:.0f} s "
              + ("of a standing idle, ten seconds after a start" if idle else
                 "of the ECU's frames with the engine stopped"), file=out)
        return 2
    t0, t1 = where
    base = frames[0].ts_ms
    at = [((f.ts_ms - base) / 1000.0, f) for f in frames]
    here = [(t, f) for t, f in at if t0 <= t < t1]
    print(f"{os.path.basename(path)}: {t0:.1f} to {t1:.1f} s, "
          + ("a standing idle" if idle else "the engine stopped"), file=out)
    old = {f.can_id for _, f in here if f.can_id in OLDER}
    look.line(not old, "older frames", "none" if not old else
              ", ".join(f"0x{i:03X}" for i in sorted(old)) + " on the bus: not a -tel9 image")
    got = {i: [] for i in m59bus.IDS}
    unread = 0
    for t, f in here:
        if f.can_id in got:
            d = m59bus.decode(f.can_id, f.data)
            unread += d is None
            if d is not None:
                got[f.can_id].append((t, d))
    look.line(not unread, "unread", f"{unread} of the three frames with a length or a page not theirs")
    for i in m59bus.IDS:
        if len(got[i]) < 100:
            look.line(False, f"0x{i:03X}", f"{len(got[i])} came")
    if min(map(len, got.values())) < 100:
        return look.verdict(stage)
    _, bursts, second = ecuframe.read_both(path, frames)
    last = m59bus.last_page(release)
    rates(look, got, t1 - t0, last)
    bt = [t for t, _ in bursts]
    for t, d in got[CYL]:                      # the idle's row of the factor's map alone
        near = [r for _, r in bursts[bisect.bisect_left(bt, t - 0.1):bisect.bisect_right(bt, t + 0.1)]]
        d["slow"] = bool(near) and max(near) <= IDLE_ROW
    ctx = {"four": own_state(look, path, frames, second, release, t0, t1, idle or later),
           "own": dict(zip((1, 3, 4, 2), m59img.own_idle(release) or ())),
           "setting": m59img.own_setting(release) if setting is None else setting,
           "kept": 0 if setting is None else m59try.IS_KEPT | setting}
    k = 1 if idle else 0
    for can_id, page in [(FAST, None), (CYL, None)] + [(REST, p) for p in range(last + 1)]:
        if page == m59bus.FAULT_PAGE or page in m59bus.TUNE_PAGES:
            continue
        print(f"  0x{can_id:03X}" + ("" if page is None else f" page {page}"), file=out)
        rows = [f for _, f in got[can_id] if page is None or f["page"] == page]
        bits = [m59bus.t.Field(n, "", None, 0, "b0") for n, _, _ in m59bus.HIGH[can_id] if n != "page"]
        for f in list(fields_of(can_id, page)) + bits:
            rule = CELLS[f.name][k] if f.kind != "spare" else None
            if rule is None:
                continue
            if can_id == CYL and f.name in ("rough", "misf", "retard", "knock", "factor"):
                if f.name == "factor" and idle:
                    rows = [r for r in rows if r["slow"]]
                for c in (1, 2, 3, 4):
                    own = {"four": {c: ctx["four"].get(c)}}
                    cell(look, f.name, [r[f.name] for r in rows if r["cylinder"] == c], rule, own, f,
                         idle, f" {c}")
            elif can_id == FAST and f.name == "lambda" and idle:
                # off the loop the controller is a test's, not the mixture's: the
                # secondary air's ramps it to +30 % at a first idle (`146`)
                off = [r[f.name] for r in rows if not r["loop"] and not rule(r[f.name], ctx)]
                cell(look, f.name, [r[f.name] for r in rows if r["loop"] or rule(r[f.name], ctx)],
                     rule, ctx, f, idle)
                if off:
                    print(f"       off the loop     the controller to {max(off)}{in_units(f.name, max(off))}: "
                          "a test of the ECU's own (the secondary air's ramps it so), not judged", file=out)
            else:
                cell(look, f.name, [r[f.name] for r in rows], rule, ctx, f, idle)
    # a page that brings one of several things a time has to have brought each (the audit's A035.5:
    # noughts at the right rate with a slot never seen pass every cell's rule)
    for page, name, each, what in ((m59bus.KNOCK_PAGE, "knock_slot", range(4), "slot"),
                                   (m59bus.TEETH_PAGE, "teeth_pair", range(2), "pair")):
        if page > last:
            continue
        came = collections.Counter(f[name] for _, f in got[REST] if f["page"] == page)
        look.line(True if all(came[k] >= 2 for k in each) else None if sum(came.values()) < 4 * len(each) else False,
                  f"page {page}",
                  f"every {what} twice and more: " + ", ".join(f"{what} {k} {came[k]} times" for k in each))
    if idle:
        near = [(t, r) for t, r in bursts if t0 - 1 <= t < t1 + 1]
        turning(look, got, near)
        meter(look, got, near)
    else:
        pedal(look, frames, got, t0, t1)
        last = {}
        for i in m59bus.IDS:
            for _, d in got[i]:
                last.update({n: d[n] for n in FRESH if n in d})
        # (the learnt idle air's reset word is the image's own from release 18: `m59img.own_air`)
        rest = {**FRESH, "idle_learnt": m59img.own_air(release) or FRESH["idle_learnt"]}
        fresh = all(last.get(n) == v for n, v in rest.items())
        print("       the memory     " + ("as a write or a battery off leaves it" if fresh else
                                          "with what earlier drives taught it"), file=out)
    return look.verdict(stage)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", help="a _z1 capture, one still being written too")
    ap.add_argument("--release", type=int, required=True, help="the image's, as 0x6B2 must name it")
    ap.add_argument("--idle", action="store_true", help="the first standing idle, not before the start")
    ap.add_argument("--setting", metavar="S", help="the idle's setting kept since the write "
                    "(ecutry.py --stand S), held to in the place of the image's own")
    ap.add_argument("--later", action="store_true", help="a key after the first idle on this image: "
                    "the trim may have moved the four (within its reach); without it they are the recipe's own")
    args = ap.parse_args(argv)
    try:
        setting = None if args.setting is None else m59try.parse(args.setting)
    except ValueError as e:
        ap.error(str(e))
    return look_at(args.capture, args.release, args.idle, sys.stdout, setting, args.later)


if __name__ == "__main__":
    sys.exit(main())
