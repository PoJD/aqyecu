#!/usr/bin/env python3
"""The ECU's frames of a `...-tel9` image, 0x6B4, 0x6B5 and 0x6B6, in the
shape this folder's readers know.

Written 23/12/2026 with the image that sends them (release 10;
ecu/frames.md: the ECU's raw cells, each once, *the owner*). The bytes are
described once, in `ecu/m59bus.py`, and read through it. The readers were
written on the older frames -- 0x6B0 (four pages), 0x6B1 (eight) and 0x6B3
(the front probe at every pass) -- as rows of named fields, so a new frame
is given the older fields' names and units here, and one reader serves a
capture of either kind. **Nothing of an old capture is read by this file.**

**Where the two designs are not alike**

* **a row holds what one frame holds**: one cylinder's roughness, misfires
  and retard (`rough3`, `misf3`, `retard3`) in a row of 0x6B5 every 40 ms,
  the lambda controller and the front probe in every row of 0x6B4, 10 ms
  apart. A reader goes by the field, not by the page's number;
* **`air` is the air mass meter's own** (`CD6E`; register `4E`, which the
  older frame sent, is equal to it in a steady state). `4E` was the load
  the ECU settled on turned back into air: under the load's cap, and while
  the load's filter is catching up, the two part, and this one is the air
  that came in. `load_raw`, the load before the cap, is reckoned from it and
  0x280's engine speed (`LOAD_OF_AIR`);
* **`load` is `A6`**, a hundredth of the word sent (`load_word`), as the
  ECU itself makes it;
* the front probe comes once a pass; release 11 says its age on page 9 (the
  A/D scan's place), release 10 (`119`-`130`) does not (3 to 7 ms on the
  captures of 0x6B3, `102`-`116`).

`page` of a row is the frame's identifier (0x6B4, 0x6B5), or for 0x6B6
`PAGE + its page`; **the fault memory keeps the older frame's 5**
(`FAULT_ROW`), which every reader of it goes by."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))
import m59bus  # noqa: E402
import m59try  # noqa: E402
import m59tune  # noqa: E402

FAST, CYL, REST, IDS = m59bus.FAST, m59bus.CYL, m59bus.REST, m59bus.IDS
PAGE = 0x6B60                     # a 0x6B6 row's page: this and the frame's own
FAULT_ROW = 5
#: The load before the cap (`CD70`) = `CD6E` x this / the engine speed, as
#: `4E` / (`CD70` x rpm) reads on `97`, `102`, `115` and `116`: 1.683, 1.685,
#: 1.683 and 1.687e-5. `CD6E` is `4E`'s own size, not twice it: 0x0DC57 halves
#: the word that is stored, and the load is made of `F8`, the word before it
#: was halved (0x0DC5F). `119`, 23/12/2026: read as twice, half the air.
LOAD_OF_AIR = 1.0 / 1.685e-5
#: the fields the readers look for in the first frame's rows
FIRST = {"front", "lambda", "cyl", "counting", "batch", "band1", "load", "load_word",
         "rear", "altitude", "adapt_add", "adapt_mul", "loop"}


def _digits(f):
    """`ecuframe._derived()`'s digits, of the cells a page holds."""
    if "idle_c5" in f:
        f["idle_state"] = ((f["idle_c5"] >> 6 & 1) << 2 | (f["idle_c4"] >> 1 & 1) << 1
                           | f["idle_c5"] & 1)
    if "loop_front" in f:
        f["loop1"] = (f["loop_front"] & 1) << 1 | f["loop_front"] >> 2 & 1
        f["loop2"] = (f["loop_front"] >> 1 & 1) << 1 | f["loop_rear"] >> 1 & 1
        f["heat1"], f["heat2"] = f["heat_front_on"] & 1, f["heat_rear_on"] & 1


def fields_of(can_id, data, rpm=None):
    """One frame: (its counter, its row's page, the first frame's fields,
    the second's), either {} where it carries none; None for no frame of
    these. `rpm`: the engine speed then, for `load_raw`."""
    f = m59bus.decode(can_id, data)
    if f is None:
        return None
    counter = f.pop("counter")
    if can_id == FAST:
        maf = f.pop("maf")
        second = {"maf": maf, "air": maf, "plate": f.pop("plate"), "spark": f.pop("spark")}
        if rpm:
            second["load_raw"] = min(round(maf * LOAD_OF_AIR / rpm), 0xFFFF)
        f["counting"] = not f.pop("nocount")
        return counter, FAST, f, second
    if can_id == CYL:
        c = f.pop("cylinder")
        p = m59bus.place_of(c)
        first = {f"rough{c}": f["rough"], f"misf{c}": f["misf"], f"retard{c}": f["retard"],
                 "batch": f["batch"], "band1": bool(f["band"])}
        return counter, CYL, first, {f"knock_s{p}": min(f["knock"] >> 3, 0xFF),
                                     f"factor{c}": f["factor"]}
    page = f.pop("page")
    if page == m59bus.FAULT_PAGE:
        return counter, FAULT_ROW, {}, f
    if page == 0:
        f["load_word"] = f["load"]
        f["load"] = min(f["load"] // 100, 0xFF)
    _digits(f)
    first = {k: v for k, v in f.items() if k in FIRST}
    return counter, PAGE + page, first, {k: v for k, v in f.items() if k not in FIRST}


def is_new(rows):
    """Whether `ecuframe.read_both()`'s rows are of these frames."""
    return any(r.page >= FAST for r in rows[:20])


def passes(rows):
    """The rows of the frame sent on every pass: 0x6B0's all, or 0x6B4's."""
    return [r for r in rows if r.page == FAST] if is_new(rows) else rows


def scan_place(data):
    """The A/D scan's place (`m59tel.probe_age()`'s) of a 0x6B6 page 9, or
    None for a byte that is none."""
    scan = m59bus.decode(REST, data)["scan"]
    return None if m59bus.scan_age(scan) is None else (scan - (m59bus.t.SCAN_TABLE[0] & 0xFF) & 0xFF) >> 2


def own_four(second):
    """[[the image's own idle bytes of 1, 2, 3, 4]] as page 9 sent them
    (release 11 on), each change of them once: one in a capture."""
    out = []
    for r in second:
        if r.page == PAGE + m59bus.OWN_PAGE:
            four = [r.fields[f"own{c}"] for c in (1, 2, 3, 4)]
            if not out or out[-1] != four:
                out.append(four)
    return out


def tuning_records(second, release):
    """[(t, the tuning's record read by `m59tune.read()`)], every one shown:
    its two halves come on two pages, 40 ms apart, so one read across a
    change is not `whole`."""
    out, half = [], None
    for r in second:
        if r.page == PAGE + m59bus.TUNE_PAGES[0]:
            half = [r.fields[f"tune{k}"] for k in range(7)]
        elif r.page == PAGE + m59bus.TUNE_PAGES[1] and half is not None:
            data = bytes(half + [r.fields[f"tune{k}"] for k in range(7, 14)])
            half = None
            out.append((r.t, m59tune.read(data, release)))
    return out


def trials(second, heard=False):
    """[(t, `m59try.read()`'s)]: the idle's setting at every page 9 (release
    12 on; nought and none kept before it), what is left of an order's block
    and the kept setting off the pages 5 and 2 before it.

    `heard`: only the readings behind the first page 2, where the kept
    setting is known. A page 9 caught before it reads "none kept" whatever
    the ECU keeps (26/12/2026, before release 13's first start: `ecutry.py`
    said "kept nothing" of a kept `tooth48`, its listening over before a page
    2 was in) -- whoever says what is kept asks for these alone."""
    out, left, kept, known = [], 0, 0, False
    for r in second:
        if r.page == PAGE + 2:
            kept, known = r.fields["trial_kept"], True
        elif r.page == PAGE + 5:
            left = r.fields["trial_left"]
        elif r.page == PAGE + m59bus.OWN_PAGE and (known or not heard):
            out.append((r.t, m59try.read(r.fields["trial_now"], r.fields["trial_block"], left, kept)))
    return out


def tunings(second, release):
    """`tuning_records()`' changes alone; one that is not whole only where
    it stood so twice."""
    out, last = [], None
    for t, got in tuning_records(second, release):
        if (got["whole"] or got == last) and (not out or out[-1][1] != got):
            out.append((t, got))
        last = got
    return out
