#!/usr/bin/env python3
"""The ECU's own frames on the bus, designed anew (`...-tel9`; the owner,
23/12/2026): their layout, their code and their reading, from one table.

    python3 ecu/m59bus.py              # the layout, the code's size, the desk's checks
    python3 ecu/m59bus.py --listing    # and the code as m96dis.py reads it back
    python3 ecu/m59bus.py --image ORIG # and its places in the original image

`frames.md` says what the frames are and why. Three identifiers of their
own, `FAST` (0x6B4, every pass), `CYL` (0x6B5, a cylinder a pass) and
`REST` (0x6B6, every second pass, by pages), stand in the place of 0x6B0,
0x6B1 and 0x6B3, which an image of this design never sends: an identifier
says by itself which layout it carries. 0x6B2 (the idle's four bytes) and
0x6B8 (the requests) stay as `m59tel.py` has them.

**Every value is the ECU's own cell as it stands** (the owner: raw, no
arithmetic on the way): a word low byte first, a byte, a register. b0
alone is put together, of bits: its low half the ECU's burst counter
(0-15: the same number, the same pass), its high half named by `HIGH`.

Holds no ECU code but this project's own. Standard library only.
"""

import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59tel as t   # noqa: E402
import m96dis        # noqa: E402
from m96asm import Asm  # noqa: E402

FAST, CYL, REST = 0x6B4, 0x6B5, 0x6B6
IDS = (FAST, CYL, REST)
PASS_MS = 10                      # a burst, and with it the counter's step
OBJECTS = {FAST: 0xE890, CYL: 0xE8B0, REST: 0xE8E0}   # message objects 9, 11, 14

# ---- where the code stands (bank 8; the ring's place is left erased)
CODE = 0x235F8                    # behind the trim with its targets
OWN_CODE = 0x23010                # behind `m59tel.SEL`'s: page 9 (`build_own`)
END = 0x23FF0                     # `m59tune.END`
AHEAD = 8                         # bytes the processor may fetch ahead: none of ours stands so near a
#                                   bank's end, where they would come from the registers


def bound(bank):
    """The address none of an image's own bytes reaches in a bank of the
    flash (3 on, 0x4000 each): the bank's last `AHEAD` bytes stay erased,
    as the original leaves them, and bank 8 -- the frames' code's and the
    tuning's -- ends at `END`. `freeze()` refuses code past it, and the
    gate holds any image to it (`preflash.places()`)."""
    end = bank + 1 << 14
    return min(END, end - AHEAD) if END >> 14 == bank else end - AHEAD
# ---- the tuning's record, as `m59tune.py` keeps it; sent as it stands
TUNE = 0xC730                     # fourteen bytes of the kept window
TUNE_SIZE = 14
APPLIED = TUNE + TUNE_SIZE        # behind it: the tuning's step in the spark, as last given
TURN = t.SPARE6                   # object 10's E8AC: the page of `REST` sent last but page 0
# ---- the idle's settings and their order, `m59try.py`'s cells (imported there, not here)
TRIAL_NOW = t.OBJ + 0x13          # E8A3
TRIAL_BLOCK = t.OBJ + 0x16        # E8A6
TRIAL_LEFT, TRIAL_KEPT = 0xC755, 0xC74E

Field = collections.namedtuple("Field", "name kind addr at what")
#: kinds: "word" a 16-bit cell, low byte first; "byte" an 8-bit cell; "reg"
#: a register; "own" the image's own idle byte, from its map (`addr` the
#: cylinder's place in the firing order); "spark" the ignition byte as VCDS shows it (003.4: register
#: 7F, or `IDLE_SPARK` while the spark is fired by time); "w1", "b1", "b2"
#: a cell by the cylinder's place in the firing order: a word, a byte in a
#: word's room, a byte in a byte's.
FAST_FIELDS = (
    Field("maf", "word", 0xCD6E, 1, "the air by the air mass meter: the mean of a segment's samples, corrected (0x0DC5A)"),
    Field("plate", "reg", 0xB9, 3, "the throttle plate (003.3)"),
    Field("spark", "spark", 0x7F, 4, "the last cylinder's spark, its knock retard in it (003.4)"),
    Field("front", "byte", 0xC816, 5, "the front probe (033.2): one conversion a pass"),
    Field("lambda", "word", 0xC802, 6, "the front lambda controller (033.1 its high byte)"),
)
CYL_FIELDS = (
    Field("rough", "w1", 0xCBF0, 1, "the roughness (202), a signed word"),
    Field("misf", "b1", 0xCC06, 3, "the misfires counted, the low byte (015 / 016)"),
    Field("retard", "b1", 0xCDF7, 4, "the knock control's retard, 0.75 degCA a unit (020)"),
    Field("knock", "w1", 0xCDB4, 5, "the knock sensor's level (026)"),
    Field("factor", "b2", 0x048A, 7, "the fuel factor the injection took, 128 = 1.0"),
)
REST_PAGES = {
    0: (Field("load", "word", 0xCA90, 1, "the load the maps read, behind the filter and the cap: A6 is a hundredth of it"),
        Field("cap", "word", 0xCA92, 3, "the cap on the load"),
        Field("rear", "byte", 0xC817, 5, "the rear probe (036.1)"),
        Field("spark_all", "reg", 0x7E, 6, "the spark before the cylinder's own retard"),
        Field("spark_tune", "byte", None, 7, "the tuning's step in that spark, signed, 0.75 degCA a unit")),
    1: (Field("altitude", "byte", 0xC00D, 1, "the altitude factor (006.4)"),
        Field("intake", "reg", 0x9A, 2, "the intake air (004.4, 006.3)"),
        Field("supply", "reg", 0x9C, 3, "the ECU's supply (004.2)"),
        Field("adapt_add", "byte", 0xC829, 4, "the additive adaptation (032.1), a signed byte"),
        Field("adapt_mul", "byte", 0xC825, 5, "the multiplicative adaptation (032.2)"),
        Field("rear_term", "byte", 0xC86D, 6, "the rear loop's integrator (037.3), a signed byte"),
        Field("idle_set", "reg", 0x5D, 7, "the idle speed asked for (056.2)")),
    2: (Field("idle_reg", "word", 0xCEA8, 1, "the idle regulator (055.2, 056.3), about 0x8000"),
        Field("idle_learnt", "word", 0xC4CE, 3, "the learnt idle air (055.3), about 0x8000"),
        Field("idle_c5", "reg", 0xC5, 5, "the idle's states: bits 6 and 0 are 055.4's"),
        Field("idle_c4", "reg", 0xC4, 6, "the idle's states: bit 1 is 055.4's"),
        Field("trial_kept", "byte", TRIAL_KEPT, 7, "the idle's setting kept for every start, 128 + it; 0 none (m59try.py; 0 to release 11)")),
    3: (Field("loop_front", "byte", 0xC804, 1, "the front lambda loop's states (030.1)"),
        Field("loop_rear", "byte", 0xC873, 2, "the rear loop's states (030.2)"),
        Field("heat_front_on", "byte", 0xD280, 3, "the front heater's state: bit 0 is 041.2's"),
        Field("heat_rear_on", "byte", 0xD288, 4, "the rear heater's state: bit 0 is 041.4's"),
        Field("evap_state", "byte", 0xC126, 5, "the venting test's states (070.4 reads its bit 0)"),
        Field("ready", "byte", 0xC51D, 6, "readiness (100.1)"),
        Field("ready4", "byte", 0xC128, 7, "100.4's byte")),
    4: (Field("heat_front", "byte", 0xD158, 1, "the front probe's heater (041.1)"),
        Field("heat_rear", "byte", 0xD159, 2, "the rear probe's heater (041.3)"),
        Field("evap_duty", "byte", 0xD3A5, 3, "the tank's venting valve (070.1)"),
        Field("evap_lambda", "byte", 0xD224, 4, "the lambda controller's move in the venting test (070.2), a signed byte"),
        Field("evap_flow", "word", 0xCD24, 5, "the venting's flow (070.3)"),
        Field("cleared", "byte", t.CLEARED, 7, "the fault memory's clearings over CAN since the key")),
    5: (Field("run_time", "word", t.RUN_TIME, 1, "the ECU's running time, a count every six minutes"),
        Field("since", "word", 0xCD2A, 3, "100.3's word"),
        Field("misf_sum", "word", 0xCC18, 5, "014.3's own sum"),
        Field("trial_left", "byte", TRIAL_LEFT, 7, "what is left of the order's block, 2.56 s a unit (0 to release 11)")),
    6: t.LAYOUT2[5],                      # the fault memory: a record in three parts
    7: tuple(Field(f"tune{k}", "byte", TUNE + k, k + 1, "the tuning's record")
             for k in range(7)),
    8: tuple(Field(f"tune{k + 7}", "byte", TUNE + k + 7, k + 1, "the tuning's record, its other half")
             for k in range(7)),
    9: (Field("own1", "own", 0, 1, "the image's own idle byte for cylinder 1, from its fuel map"),
        Field("own3", "own", 1, 2, "for cylinder 3"),
        Field("own4", "own", 2, 3, "for cylinder 4"),
        Field("own2", "own", 3, 4, "for cylinder 2"),
        Field("scan", "byte", t.SCAN_AT, 5, "the A/D scan's place as 0x6B4 took the front probe: a pointer's low byte, A2 + 4 an entry"),
        Field("trial_now", "byte", TRIAL_NOW, 6, "the idle's setting in force: bits 1-0 the last tooth's gain, 2 the curves halved, 5-3 the injection's teeth, 6 (release 13 on) the front probe's threshold raised, 500 mV or with bit 2 550, the curves then not halved; bit 7 an order of two settings runs (0 to release 11)"),
        Field("trial_block", "byte", TRIAL_BLOCK, 7, "4 x the order's block, from 0 -- or 4 x why the last one ended (0 to release 11)")),
    10: (Field("cat_mean", "byte", 0xC8C4, 1, "the converter's test: the mean of its evaluations so far (046.3), 256 = 1.0; over 115 (0.45) in driving the fault"),
         Field("cat_temp", "byte", 0xD0AC, 2, "the converter's modelled temperature (046.2), 4 C a count from -48"),
         Field("cat_count", "word", 0xC8F6, 3, "the test's evaluations counted: from 25 to 2,500, where it reports"),
         Field("cat_state", "byte", 0xC8FC, 5, "the test's states: bit 7 it is running"),
         Field("cat_rear", "byte", 0xC8C5, 6, "the rear probe's amplitude as the test has it"),
         Field("cat_model", "byte", 0xC8C7, 7, "and the model's: what a converter at the limit would let through")),
    11: (Field("knock_at", "byte", t.K_TURN, 1, "bits 1-0 the slot this page's counts are of, the firing order (cylinders 1, 3, 4, 2), the next each time the page comes; bits 7-2 the camshaft edge's place as the ECU has learnt it, degCA less 78 (108 at a reset, held to 78-138)"),
         Field("knock_ref", "byte", t.K_COUNTS, 2, "the slot's knocks by the reference: the window's integral over the slot's reference times its threshold; a count that turns over"),
         Field("knock_level", "byte", t.K_COUNTS + 1, 3, "its knocks by the level outright (over 179), the reference's threshold not passed; turns over"),
         Field("knock_put", "byte", t.K_PUT, 4, "the times a stored retard that is not nought was put back into it on entering a region; turns over"),
         Field("knock_judged", "word", t.K_JUDGED, 5, "the ignitions the knock control has judged, all four slots'; turns over"),
         Field("cam_edge", "byte", t.CAM_EDGE, 7, "the camshaft's edge on the crank wheel, half teeth behind the gap, 3 degCA a count")),
    12: (Field("teeth_at", "byte", t.TE_PAIR, 1, "bit 0 the pair this page's sums are of (0 cylinders 1 and 4, 1 cylinders 3 and 2: each pair passes its dead centres on the same teeth), the other each time the page comes; bit 1 the overrun's fuel cut stands"),
         Field("teeth_first", "word", t.TE_NET, 2, "the pair's first cylinder (1 or 3): the sum over its segments of the time the crank took for the 54 degCA from 18 behind its compression's dead centre less the 54 up to 18 before it, us; with the fuel cut at 1,280-2,559 rpm; turns over"),
         Field("teeth_second", "word", t.TE_NET + 4, 4, "the same of the pair's second (4 or 2)"),
         Field("teeth_first_n", "byte", t.TE_SEEN, 6, "the segments in the first's sum; turns over"),
         Field("teeth_second_n", "byte", t.TE_SEEN + 2, 7, "the segments in the second's")),
    13: tuple(Field(f"heard_{name}{k}", "byte", at, 1 + 3 * k + j, what + which)
              for k, which in enumerate((", the older of the two shown", ", the newer"))
              for j, (name, at, what) in enumerate((
                  ("at", t.HEARD_AT, "a decided knock: its number since the boot in bits 7-2 (the low six), its slot in bits 1-0"),
                  ("loud", t.HEARD_LOUD, "how loud: the window's integral as the decision compares it"),
                  ("limit", t.HEARD_LIMIT, "what it was held to: the slot's reference, in the same units"))))
        + (Field("heard_n", "byte", t.HEARD_N, 7, "the knocks decided since the boot, all four slots'; turns over"),),
}
FAULT_PAGE, TUNE_PAGES, OWN_PAGE, CAT_PAGE, KNOCK_PAGE, TEETH_PAGE, HEARD_PAGE, LAST_PAGE = 6, (7, 8), 9, 10, 11, 12, 13, 13
HEARD_RELEASE = 20                # the first that sends page 13, how loud each decided knock was
#                                   (version 10 of the code): a page every 520 ms
FAR_PAGES = (FAULT_PAGE, KNOCK_PAGE, TEETH_PAGE, HEARD_PAGE)   # filled by bank 9's part (`m59try.build_order`'s `page`)
KNOCK_RELEASE = 19                # the first that sends page 11, the knock control's counts and the
#                                   camshaft's edge, and page 12, the crank's teeth on the fuel
#                                   cut (version 9 of the code): a page every 480 ms
TEETH_PAIRS = ((1, 4), (3, 2))    # page 12's two cylinders by b1's bit 0: `3E` 0 and 2, 1 and 3
OWN_RELEASE = 11                  # the first release that sends page 9
CAT_RELEASE = 16                  # the first that sends page 10, the converter's test (version 6
#                                   of the code): from it a page comes round every 400 ms, not 360
TRIAL_RELEASE = 12                # the first with the idle's settings: before it their four bytes are 0
SIGNED = {"adapt_add", "rear_term", "evap_lambda", "spark_tune"}
#: b0's high half, as (name, bit, bits): the cylinder counter counts the
#: ignitions (0-3); `nocount` 1 while the misfire detection does not count
#: (014.4); `loop` 1 while the front lambda loop is closed; `batch` steps
#: with every evaluation of the four; `band` 1 once the crank wheel's band
#: 1 is learnt.
HIGH = {FAST: (("cyl", 4, 2), ("nocount", 6, 1), ("loop", 7, 1)),
        CYL: (("batch", 4, 3), ("band", 7, 1)),
        REST: (("page", 4, 4),)}
WIDE = ("word", "w1")


def place_of(cylinder):
    """A cylinder's place in the firing order, 0 to 3."""
    return t.FIRING.index(cylinder)


def last_page(release):
    """The last of 0x6B6's pages that an image of a release sends: 8 to
    release 10, 9 from 11 on, 10 from 16, 12 from 19, 13 from 20."""
    return (HEARD_PAGE if release >= HEARD_RELEASE else TEETH_PAGE if release >= KNOCK_RELEASE else CAT_PAGE if release >= CAT_RELEASE else
            OWN_PAGE if release >= OWN_RELEASE else OWN_PAGE - 1)


def page_ms(release):
    """How often one of 0x6B6's pages but page 0 comes round, ms: one of
    them every fourth burst."""
    return 4 * PASS_MS * last_page(release)


def scan_age(scan):
    """How old 0x6B4's front probe was as it was taken, in runs of the
    A/D scan (ms, 0 to 9), from page 9's byte; None for a byte that is no
    place in the table (`m59tel.SCAN_TABLE`)."""
    at = scan - (t.SCAN_TABLE[0] & 0xFF) & 0xFF
    if at & 3 or at >= t.SCAN_TABLE[1] - t.SCAN_TABLE[0]:
        return None
    return t.probe_age(at >> 2)


def due(counter):
    """(whether `REST` goes out on this burst, whether it is page 0)."""
    return bool(counter & 1), counter & 3 == 1


# --------------------------------------------------------------- the reading

def _values(fields, data):
    out = {}
    for f in fields:
        if f.kind == "spare":
            continue
        v = data[f.at] | data[f.at + 1] << 8 if f.kind in WIDE else data[f.at]
        if f.name in SIGNED:
            v -= 256 if v >= 128 else 0
        elif f.name == "rough":
            v -= 65536 if v >= 32768 else 0
        out[f.name] = v
    return out


def decode(can_id, data):
    """One frame's cells as the ECU holds them, {name: number}: `counter`,
    b0's other bits by `HIGH`, the fields; 0x6B5's with `cylinder` (1-4),
    the fault page as `m59tel.decode2` words it. None for what is no
    frame of this design."""
    data = bytes(data)
    if can_id not in IDS or len(data) != 8:
        return None
    out = {"counter": data[0] & 15}
    for name, bit, bits in HIGH[can_id]:
        out[name] = data[0] >> bit & (1 << bits) - 1
    if can_id == FAST:
        out.update(_values(FAST_FIELDS, data))
    elif can_id == CYL:
        out["cylinder"] = (data[0] & 3) + 1
        out.update(_values(CYL_FIELDS, data))
    elif out["page"] == FAULT_PAGE:
        fields = t.decode2(bytes((5,)) + data[1:], freeze=True)
        out.update(fields if isinstance(fields, dict) else fields[-1])
    elif out["page"] in REST_PAGES:
        out.update(_values(REST_PAGES[out["page"]], data))
        if out["page"] == KNOCK_PAGE:
            at = out["knock_at"]
            out["knock_slot"], out["cam_ref"] = at & 3, t.CAM_REF_LEAST + (at >> 2)
            out["knock_cylinder"] = t.FIRING[at & 3]
        elif out["page"] == TEETH_PAGE:
            out["teeth_pair"], out["teeth_cut"] = out["teeth_at"] & 1, out["teeth_at"] >> 1 & 1
            for k in ("teeth_first", "teeth_second"):
                out[k] -= 65536 if out[k] >= 32768 else 0
    else:
        return None
    return out


def heard(d):
    """Page 13's knocks, [(its number since the boot, 0-255, the cylinder,
    how loud, what it was held to)], the older first: `loud` over `limit`
    is by how much it passed -- under it, a knock by the level outright.
    An entry never written since the boot is left out."""
    out = []
    for k in (0, 1):
        at, loud, limit = (d[f"heard_{x}{k}"] for x in ("at", "loud", "limit"))
        back = (d["heard_n"] - (at >> 2)) & 63
        if loud and back < t.HEARD_ROOM:
            out.append(((d["heard_n"] - back) & 0xFF, t.FIRING[at & 3], loud, limit))
    return out


def encode(can_id, counter, values):
    """The eight bytes `decode()` reads so (not the fault page): `values`
    by name, b0's bits among them; a name left out is 0."""
    b = bytearray(8)
    b[0] = counter & 15
    for name, bit, bits in HIGH[can_id]:
        b[0] |= (values.get(name, 0) & (1 << bits) - 1) << bit
    fields = {FAST: FAST_FIELDS, CYL: CYL_FIELDS}.get(can_id)
    if fields is None:
        if values["page"] == FAULT_PAGE:
            raise ValueError("the fault page is the fault memory's: `m59tel.fault_page`")
        fields = REST_PAGES[values["page"]]
    for f in fields:
        v = 0 if f.kind == "spare" else values.get(f.name, 0)
        b[f.at] = v & 0xFF
        if f.kind in WIDE:
            b[f.at + 1] = v >> 8 & 0xFF
    return bytes(b)


# --------------------------------------------------------------- the code

F0, F1, F2, F4, F6, F7 = 0xF0, 0xF1, 0xF2, 0xF4, 0xF6, 0xF7


def _object(a, can_id, tag):
    """The message object set up to send `can_id` when the ECU's own
    set-up has cleared it, then held. Uses F7."""
    o = OBJECTS[can_id]
    a.ldb_mem(F7, o)
    a.jbs(F7, 7, tag + "_valid")
    a.ldb_imm(F7, can_id >> 3)
    a.stb_mem(F7, o + 2)
    a.ldb_imm(F7, (can_id & 7) << 5)
    a.stb_mem(F7, o + 3)
    a.stb_mem(0x00, o + 4)
    a.stb_mem(0x00, o + 5)
    a.ldb_imm(F7, 0x88)                  # eight bytes, sent, a standard identifier
    a.stb_mem(F7, o + 6)
    a.ldb_imm(F7, 0x55)                  # control 1: nothing pending
    a.stb_mem(F7, o + 1)
    a.ldb_imm(F7, 0x95)                  # control 0: valid, no interrupt
    a.stb_mem(F7, o)
    a.label(tag + "_valid")
    a.ldb_imm(F7, 0xFB)                  # held while it is filled
    a.stb_mem(F7, o + 1)
    return o + 7


def _send(a, can_id):
    a.ldb_imm(F7, 0xE6)                  # TxRqst and NewDat set, the hold released
    a.stb_mem(F7, OBJECTS[can_id] + 1)


def _fill(a, f, at, tag=""):
    """One field into the frame's byte `at`. Uses F0 and F1."""
    if f.kind == "word":
        a.ld_mem(F0, f.addr)
        a.stb_mem(F0, at)
        a.stb_mem(F1, at + 1)
    elif f.kind == "byte":
        a.ldb_mem(F0, f.addr if f.addr is not None else APPLIED)
        a.stb_mem(F0, at)
    elif f.kind == "reg":
        a.stb_mem(f.addr, at)
    elif f.kind == "spare":
        a.stb_mem(0x00, at)
    elif f.kind == "spark":              # as VCDS's own handler (`m59tel.SPARK_AS`)
        a.ldb(F0, f.addr)
        a.jbc(*t.TIMED, tag + "_angle")
        a.ldb_mem(F0, t.IDLE_SPARK)
        a.label(tag + "_angle")
        a.stb_mem(F0, at)
    elif f.kind == "w1":
        a.ld_idx(F0, f.addr, F2)
        a.stb_mem(F0, at)
        a.stb_mem(F1, at + 1)
    elif f.kind == "b1":
        a.ldb_idx(F0, f.addr, F2)
        a.stb_mem(F0, at)
    else:
        raise ValueError(f.kind)


def new_burst(a, no):
    """F6 the burst counter; on to `no` when 0x6B4 has gone out for it."""
    a.ldb_mem(F6, t.BURST)
    a.ldb_mem(F7, OBJECTS[FAST] + 7)
    a.xorb(F7, F6)
    a.andb_imm(F7, 0x0F)
    a.je(no)


def emit_fast(a):
    """0x6B4, with the burst counter in F6. Uses F0, F1, F6 and F7."""
    d = _object(a, FAST, "f")
    a.andb_imm(F6, 0x0F)
    a.ldb(F7, t.CYL_REG)
    a.andb_imm(F7, 0x03)
    a.shlb(F7, 4)
    a.orb(F6, F7)
    a.ldb_mem(F7, t.COUNTING)
    a.jbc(F7, 7, "f_counts")
    a.orb_imm(F6, 0x40)
    a.label("f_counts")
    a.ldb_mem(F7, t.LOOP[0])
    a.jbc(F7, t.LOOP[1], "f_open")
    a.orb_imm(F6, 0x80)
    a.label("f_open")
    a.stb_mem(F6, d)
    for f in FAST_FIELDS:
        _fill(a, f, d + f.at, "f")
        if f.name == "front":            # how old that conversion is: page 9 says it
            a.stb_mem(t.SCAN, t.SCAN_AT)
    _send(a, FAST)


def emit_cyl(a):
    """0x6B5, with the burst counter in F6 (kept). Uses F0-F2 and F7."""
    d = _object(a, CYL, "c")
    a.ldb_mem(F0, t.BATCH)
    a.andb_imm(F0, 0x38)
    a.shlb(F0, 1)                        # its three bits to 6-4
    a.ldb_mem(F7, t.BAND)
    a.jbc(F7, 0, "c_band")
    a.orb_imm(F0, 0x80)
    a.label("c_band")
    a.orb(F0, F6)
    a.stb_mem(F0, d)
    a.ldbze(F2, F6)                      # cylinder 1, 2, 3, 4 by the counter
    a.andb_imm(F2, 0x03)                 # and its place in the firing order:
    a.je("c_place")                      # 0 -> 0
    a.dec(F2)                            # 2 -> 1, 3 -> 2
    a.jne("c_place")
    a.ldb_imm(F2, 3)                     # 1 -> 3
    a.label("c_place")
    a.shl(F2, 1)
    for f in CYL_FIELDS[:-1]:
        _fill(a, f, d + f.at)
    a.shr(F2, 1)
    f = CYL_FIELDS[-1]                   # the factor: four bytes running
    a.ldb_idx(F0, f.addr, F2)
    a.stb_mem(F0, d + f.at)
    _send(a, CYL)


def emit_rest(a):
    """0x6B6, with the burst counter in F6, and back to the caller. Uses F0, F1, F6 and F7."""
    d = _object(a, REST, "r")
    a.jbs(F6, 1, "r_turn")
    a.clrb(F0)                           # bursts 1, 5, 9, 13: page 0
    a.sjmp("r_page")
    a.label("r_turn")                    # 3, 7, 11, 15: the next of the others
    a.ldb_mem(F0, TURN)
    a.incb(F0)
    a.cmpb_imm(F0, LAST_PAGE + 1)
    a.jnc("r_in")                        # a borrow: 0 to the last
    a.ldb_imm(F0, 1)
    a.label("r_in")
    a.cmpb_imm(F0, 0)
    a.jne("r_on")
    a.ldb_imm(F0, 1)
    a.label("r_on")
    a.stb_mem(F0, TURN)
    a.label("r_page")
    a.ldb(F7, F0)
    a.shlb(F7, 4)
    a.orb(F7, F6)
    a.stb_mem(F7, d)
    a.ldb(F7, F0)                        # which page
    for n, fields in sorted(REST_PAGES.items(), key=lambda p: (p[0] == OWN_PAGE, p[0])):
        if n == OWN_PAGE:                # the last asked, and none of the others: its own part
            a.lcall(m96dis.logical(OWN_CODE))
            continue
        a.cmpb_imm(F7, n)
        a.jne(f"r_not{n}")
        if n in FAR_PAGES:
            a.jump("r_fault")            # behind everything: a short jump's reach
        else:
            for f in fields:
                _fill(a, f, d + f.at)
            a.jump("r_send")
        a.label(f"r_not{n}")
    a.label("r_send")
    _send(a, REST)
    a.ret()
    a.label("r_fault")                   # bank 9's, from version 5 of the code (release 14):
    import m59try                        # the records, and the freeze frames behind them
    a.ldb_imm(F7, m59try.PAGE_CALL)
    a.lcall(m59try.TRAMP9)
    a.jump("r_send")


SHOWN_AT = t.SHOWN                       # object 10's second data byte, as before


def build_own():
    """Page 9 into 0x6B6's object, which the caller holds: (the assembler,
    its bytes), for erased flash at `OWN_CODE`. The four are read from the
    maps each time, as a FIX and the boot read them (`m59tel.build_sel`'s
    `own4`), whatever is in use. Uses F0, F1, F6 and F7."""
    d = OBJECTS[REST] + 7
    a = Asm(m96dis.logical(OWN_CODE))
    first = REST_PAGES[OWN_PAGE][0].at
    a.ldbze_imm(F0, 4)
    a.label("w_map")
    a.ldbze(F6, F0)
    a.add(F6, F6)
    a.ld_idx(F6, t.CYL_PTRS - 2, F6)
    a.ldb_short(F7, t.MAP_IDLE, F6)
    a.stb_idx(F7, d + first - 1, F0)
    a.djnz(F0, "w_map")
    for f in REST_PAGES[OWN_PAGE][4:]:
        _fill(a, f, d + f.at)
    a.ret()
    return a, a.finish()


def build(run=None, sel=None):
    """Bank 8's part: (the assembler, its bytes), for erased flash at
    `CODE`. Two ways in: `b_wait`, from the loop before the start once a
    burst (`m59tel.build_tramp`), all three frames and on into `sel`;
    `b_run`, from the dispatcher once a pass of the running engine, 0x6B5
    and 0x6B6 -- 0x6B4 went out at the pass's start, from bank 6
    (`m59tel.build_pass`) -- and on into `run`."""
    if run is None or sel is None:
        s = t.build_sel()[0].labels
        run, sel = s["run"], s["sel"]
    a = Asm(m96dis.logical(CODE))
    a.label("b_wait")
    new_burst(a, "w_done")
    a.sjmp("w_go")
    a.label("w_done")
    a.ljmp(sel)
    a.label("w_go")
    a.push(F6)
    emit_fast(a)
    a.pop(F6)
    a.push(F2)
    a.push(F4)
    a.push(F6)
    a.lcall(t._tune("step"))             # its record's CRC
    a.pop(F6)
    a.call("frames")
    a.pop(F4)
    a.pop(F2)
    a.sjmp("w_done")
    a.label("b_run")
    a.push(F6)
    a.push(F0)
    a.push(F2)
    a.push(F4)
    a.lcall(t._tune("step"))             # the tuning's guard, its record's CRC: every
    #                                      pass, ahead of the burst -- off the bus the
    #                                      counter stands and the engine runs on
    a.ldb_mem(F6, t.BURST)               # 0x6B5 gone out for this burst already?
    a.ldb_mem(F7, OBJECTS[CYL] + 7)
    a.xorb(F7, F6)
    a.andb_imm(F7, 0x0F)
    a.je("n_done")
    a.call("frames")
    a.label("n_done")
    a.pop(F4)
    a.pop(F2)
    a.pop(F0)
    a.pop(F6)
    a.ljmp(run)
    a.label("frames")                    # F0-F2, F6 and F7 used
    a.andb_imm(F6, 0x0F)
    emit_cyl(a)
    a.jbs(F6, 0, "odd")
    a.ret()
    a.label("odd")
    emit_rest(a)
    return a, a.finish()


# ------------------------------------------------- the code as an image has it

FROZEN = os.path.join(HERE, "tel9_code.json")


def image_code():
    """Every byte of the code `...-tel9` adds to the original, the desk's
    data left out: {address: (the original's byte, ours)}."""
    out = {}

    def put(at, pairs):
        for i, pair in enumerate(pairs):
            if at + i in out:            # a part grown into the next one's place
                raise ValueError(f"two parts on 0x{at + i:05X}")
            out[at + i] = pair
    with t.tel9(), t.target():
        for at, code, hk in t.placed(second=True, data=b""):
            put(at, [(0xFF, b) for b in code])
            for off, (old, new) in hk.items():
                put(off, list(zip(old, new)))
        put(t.WRAP, [(0xFF, b) for b in t.build_wrap()[1]])
    return out


def freeze(version, path=FROZEN):
    """The code kept under a version (`tel9_code.json`), which a recipe
    names: an image is built from the bytes kept, whatever the source is
    by then. A version whose image has been in the car is never written
    over with other bytes (the caller's to know)."""
    data = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    code, runs = image_code(), []
    over = sorted(a for a in code if a >= 0xC000 and a >= bound(a >> 14))
    if over:
        raise ValueError(f"code at 0x{over[0]:05X}, at or past its bank's bound "
                         f"0x{bound(over[0] >> 14):05X}")
    for a in sorted(code):
        if not runs or a != runs[-1][0] + len(runs[-1][1]):
            runs.append((a, [], []))
        runs[-1][1].append(code[a][0])
        runs[-1][2].append(code[a][1])
    data[str(version)] = {
        f"{a:05X}": {**({} if set(was) == {0xFF} else {"was": bytes(was).hex()}),
                     "is": bytes(now).hex()} for a, was, now in runs}
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, indent=1) + "\n")
    return len(code)


# --------------------------------------------------------------- the desk

def cells_of(can_id, page=None, cylinder=None):
    """[(byte of the frame, the cell's address)] a frame is filled from,
    b0 aside; the fault page's, a spare byte and the image's own four
    (flash, not a cell) left out."""
    fields = {FAST: FAST_FIELDS, CYL: CYL_FIELDS}.get(can_id) or REST_PAGES[page]
    p = place_of(cylinder) if cylinder else 0
    out = []
    for f in fields:
        if f.kind in ("spare", "own"):
            continue
        at = {"w1": 2 * p, "b1": 2 * p, "b2": p}.get(f.kind, 0) + (
            f.addr if f.addr is not None else APPLIED)
        out += [(f.at + k, at + k) for k in range(2 if f.kind in WIDE else 1)]
    return out


def _bytes(ecu, can_id):
    return bytes(ecu.can.get(OBJECTS[can_id] + 7 + k, 0) for k in range(8))


def _asked(ecu, can_id):
    """Whether the last run asked the frame's object to send, last of its
    writes, with the object held while its bytes moved."""
    o = OBJECTS[can_id]
    mine = [w for w in ecu.last9 if o <= w[0] < o + 15]
    hold = [i for i, w in enumerate(mine) if w == (o + 1, 0xFB)]
    data = [i for i, w in enumerate(mine) if w[0] >= o + 7]
    return (bool(mine) and mine[-1] == (o + 1, 0xE6) and len(hold) == 1
            and all(i > hold[0] for i in data) and len(data) >= 8)


def bank6(ecu, burst, cells=None):
    """The running engine's own hook at the pass's start (`PASS_PATCH`),
    on an `m59tel.Ecu6`: the instructions it took."""
    data = t._data6(ecu.flash, {**ecu._cells(cells or {}), t.LATCH + 1: 0x36,
                                t.BURST: burst}, ecu.kam)
    cpu = t._Banked(data, ecu.flash)
    regs = {r: 0x30 + i for i, r in enumerate(range(0xF2, 0xF8))}
    for r, v in regs.items():
        cpu.wb(r, v)
    n = cpu.run(m96dis.logical(t.PASS_PATCH), {t.PASS_ENTRY}, 3000)
    ecu._keep(cpu)
    ecu.whole = all(cpu.rb(r) == v for r, v in regs.items()) and cpu.sp == cpu.STACK
    return n


def checks(img=None):
    """[(what, passed)]: the code on the interpreter against the layout.
    With the original image: the places erased, every opcode the ECU's
    own, the cells named by its own code."""
    import random
    import m59tune
    out, rnd = [], random.Random(4)
    good = True
    for fields in (FAST_FIELDS, CYL_FIELDS, *REST_PAGES.values()):
        if fields is REST_PAGES[FAULT_PAGE]:
            continue
        used = [f.at + k for f in fields for k in range(2 if f.kind in WIDE else 1)]
        good &= sorted(used) == list(range(1, 8))
    was = {f.name: f.addr for fs in t.LAYOUT2.values() for f in fs if f.addr is not None}
    both = [(f, was[f.name]) for fs in REST_PAGES.values() for f in fs
            if f.name in was and f.addr is not None]
    out.append((f"b1-b7 of every frame and page used once each; the {len(both)} cells the "
                f"second frame had by the same name are the same cells",
                good and len(both) >= 20 and all(f.addr == a for f, a in both)))
    good = True
    for _ in range(400):
        i = rnd.choice(IDS)
        page = rnd.choice([p for p in REST_PAGES if p != FAULT_PAGE])
        fields = {FAST: FAST_FIELDS, CYL: CYL_FIELDS}.get(i) or REST_PAGES[page]
        v = {n: rnd.randrange(1 << bits) for n, _, bits in HIGH[i]}
        if i == REST:
            v["page"] = page
        for f in fields:
            if f.kind != "spare":
                n = 16 if f.kind in WIDE else 8
                x = rnd.randrange(1 << n)
                v[f.name] = x - (1 << n) if (f.name in SIGNED or f.name == "rough") \
                    and x >> n - 1 else x
        c = rnd.randrange(16)
        d = decode(i, encode(i, c, v))
        if i == REST and page == KNOCK_PAGE:    # what `decode` makes of b1 beside it
            at = d["knock_at"]
            good &= (d.pop("knock_slot"), d.pop("cam_ref"), d.pop("knock_cylinder")) == (
                at & 3, t.CAM_REF_LEAST + (at >> 2), t.FIRING[at & 3])
        if i == REST and page == TEETH_PAGE:
            at = d["teeth_at"]
            good &= (d.pop("teeth_pair"), d.pop("teeth_cut")) == (at & 1, at >> 1 & 1)
            for k in ("teeth_first", "teeth_second"):
                d[k] &= 0xFFFF
        good &= d.pop("counter") == c and (i != CYL or d.pop("cylinder") == (c & 3) + 1) \
            and d == v
    out.append(("400 frames of random cells written and read back the same", good))
    with t.tel9(), t.target():
        a, code = build()
        flash = t.place(second=True)
        pa, pc = t.build(second=True)
        ba, bc = t.build_pass(True)
        out.append((f"bank 8's part: {len(code)} bytes at {CODE:05X}, read back through "
                    f"m96dis.py as the {len(a.lines)} instructions written; bank 6's hook "
                    f"{len(bc)} bytes, bank 5's patch A {len(pc)} (0x6B0 and 0x6B1 took "
                    f"1,184 and 1,212)",
                    t._readback(flash, a, CODE, len(code)) and len(code) <= m59tune.CODE - CODE
                    and t._readback(flash, ba, t.PASS_PATCH, len(bc))
                    and t._readback(flash, pa, t.PATCH, len(pc))))
        names = {OBJECTS[i] for i in IDS} | {t.OBJ4}
        out.append(("the three frames' objects are their own, none the ECU's nor 0x6B2's",
                    len(names) == 4 and set(OBJECTS.values()) == {t.OBJ, t.OBJ2, t.OBJ6}))

        def cells():
            c = {k: rnd.randrange(256) for fs in (FAST_FIELDS, *(
                 REST_PAGES[p] for p in REST_PAGES if p != FAULT_PAGE and p not in TUNE_PAGES))
                 for f in fs if f.addr is not None and f.kind != "own"
                 for k in range(f.addr, f.addr + (2 if f.kind in WIDE else 1))}
            c.pop(t.SCAN_AT)               # the code's own cell, from the scan's register
            c[t.SCAN] = rnd.randrange(256)
            c.update({x: rnd.randrange(256) for x in range(0xCBF0, 0xCBF8)})
            c.update({x: rnd.randrange(256) for x in range(0xCC06, 0xCC0E)})
            c.update({x: rnd.randrange(256) for x in range(0xCDF7, 0xCDFF)})
            c.update({x: rnd.randrange(256) for x in range(0xCDB4, 0xCDBC)})
            c.update({x: rnd.randrange(256) for x in range(0x048A, 0x048E)})
            c.update({t.CYL_REG: rnd.randrange(256), t.COUNTING: rnd.randrange(256),
                      t.LOOP[0]: rnd.randrange(256), t.BATCH: rnd.randrange(256),
                      t.BAND: rnd.randrange(256), t.TIMED[0]: rnd.randrange(256),
                      t.IDLE_SPARK: rnd.randrange(256),
                      t.CLEARED: 0})     # (the clearing's own cell: nought since the key)
            for r in (0x5D, *range(*t.K_CELLS), t.CAM_REF + 1, *range(*t.TE_CELLS), t.CUT[0]):
                c[r] = rnd.randrange(256)
            c[TRIAL_NOW] &= 0x3F           # a setting in force, whole, and no order running
            c[TRIAL_NOW + 1] = c[TRIAL_NOW] ^ 0xFF       # (`m59try.py` has its own desk)
            return c

        def holds(ecu, can_id, c, burst, page=None):
            """The frame in the object is the cells'."""
            got = _bytes(ecu, can_id)
            if got[0] & 15 != burst & 15:
                return False
            hi = got[0] >> 4
            if can_id == FAST:
                want = (c[t.CYL_REG] & 3 | (c[t.COUNTING] >> 7) << 2
                        | (c[t.LOOP[0]] >> t.LOOP[1] & 1) << 3)
            elif can_id == CYL:
                want = c[t.BATCH] >> 3 & 7 | (c[t.BAND] & 1) << 3
            else:
                want = page
            if hi != want:
                return False
            if page == FAULT_PAGE:
                return True
            if page == KNOCK_PAGE:           # bank 9's: the next slot's counts each time
                k = c[t.K_TURN] + 1 & 3
                return got[1:] == bytes((
                    (c[t.CAM_REF + 1] - t.CAM_REF_LEAST & 0x3F) << 2 | k, c[t.K_COUNTS + 2 * k],
                    c[t.K_COUNTS + 2 * k + 1], c[t.K_PUT + k], c[t.K_JUDGED],
                    c[t.K_JUDGED + 1], c[t.CAM_EDGE]))
            if page == TEETH_PAGE:           # bank 9's too: the other pair each time
                k = (c[t.TE_PAIR] ^ 1) & 1
                return got[1:] == bytes((
                    k | (c[t.CUT[0]] >> t.CUT[1] & 1) << 1, c[t.TE_NET + 2 * k],
                    c[t.TE_NET + 2 * k + 1], c[t.TE_NET + 2 * k + 4], c[t.TE_NET + 2 * k + 5],
                    c[t.TE_SEEN + k], c[t.TE_SEEN + k + 2]))
            if page == HEARD_PAGE:           # and here: the next two knocks of the ring
                n, was = c[t.HEARD_N], c[t.HEARD_SHOWN]
                new = n - was & 0xFF
                k = n - t.HEARD_ROOM + 2 if new > t.HEARD_ROOM else was + min(new, 2)
                return got[1:] == bytes(
                    [c[at + (k + j) % t.HEARD_ROOM] for j in (-1, 0)
                     for at in (t.HEARD_AT, t.HEARD_LOUD, t.HEARD_LIMIT)] + [n])
            mem = {**{TUNE + k: ecu.kam[TUNE - t.KAM[0] + k] for k in range(TUNE_SIZE + 1)},
                   **c, t.SCAN_AT: ecu.can.get(t.SCAN_AT)}
            if can_id == REST and page == OWN_PAGE and got[1:5] != bytes(t.DESK_IDLE):
                return False
            if can_id == FAST and mem[t.SCAN_AT] != c[t.SCAN]:
                return False
            if can_id == FAST and c[t.TIMED[0]] >> t.TIMED[1] & 1:
                mem[0x7F] = c[t.IDLE_SPARK]
            spare = {f.at for f in REST_PAGES.get(page, ()) if f.kind == "spare"} \
                if can_id == REST else set()
            return (all(got[k] == mem[at] for k, at in cells_of(
                        can_id, page, (burst & 3) + 1 if can_id == CYL else None))
                    and all(got[k] == 0 for k in spare))

        # ---- before the start
        maps = t.desk_maps()
        ecu = t.Ecu6(flash, maps)
        good, seen, held = True, [], True
        ecu.burst()
        for k in range(2, 66):
            c = cells()
            ecu.burst(cells=c)
            b = ecu.step & 15
            rest, zero = due(b)
            good &= holds(ecu, FAST, c, b) and holds(ecu, CYL, c, b)
            held &= _asked(ecu, FAST) and _asked(ecu, CYL) and _asked(ecu, REST) == rest
            if rest:
                page = _bytes(ecu, REST)[0] >> 4
                seen.append(page)
                good &= (page == 0) == zero and holds(ecu, REST, c, b, page)
        turn = [p for p in seen if p]
        out.append(("before the start, 64 bursts of random cells: 0x6B4 and 0x6B5 on every "
                    "one, 0x6B6 on the odd ones, each byte its cell's; page 0 every other "
                    f"time, pages 1 to {LAST_PAGE} round and round between",
                    good and seen.count(0) == 16 and all(
                        y == x % LAST_PAGE + 1 for x, y in zip(turn, turn[1:]))))
        out.append(("each object held while its bytes move and asked to send last, once "
                    "a burst", held))
        # (the desk's `behind()` writes 0x6B4's b0 itself, the burst alone)
        before = [_bytes(ecu, i)[i == FAST:] for i in IDS]
        ecu.behind(cells=cells())
        ecu.behind(cells=cells())
        out.append(("the wait turning on in the same burst sends none of them again",
                    before == [_bytes(ecu, i)[i == FAST:] for i in IDS]
                    and not ecu.last9))
        # ---- the running engine
        ecu.crank = True
        ecu.burst()
        good, held, whole, seen, cost = True, True, True, [], []
        regs = {t.F2: 0x11, t.F2 + 1: 0x22, t.F4: 0x33, t.F5: 0x44, F6: 0x55, F7: 0x66}
        for k in range(1, 81):
            c = {x: v for x, v in cells().items()}
            b = (ecu.step + k) & 15
            n = bank6(ecu, b, c)
            good &= holds(ecu, FAST, c, b)
            held &= _asked(ecu, FAST)
            whole &= ecu.whole and not [w for w in ecu.last if w[0] >= 0x100]
            c2 = {**cells(), t.X_REG: 100, **regs}
            c2.pop(t.CLEARED)
            cpu = ecu.run(burst=b, cells=c2)
            whole &= all(cpu.rb(r) == v for r, v in regs.items()) and cpu.sp == cpu.STACK
            rest, zero = due(b)
            good &= holds(ecu, CYL, c2, b)
            held &= (_asked(ecu, CYL) and _asked(ecu, REST) == rest
                     and not [w for w in ecu.last9 if OBJECTS[FAST] <= w[0]
                              < OBJECTS[FAST] + 15])
            if rest:
                page = _bytes(ecu, REST)[0] >> 4
                seen.append(page)
                good &= (page == 0) == zero and holds(ecu, REST, {**c2, t.CLEARED: 0}, b, page)
            cost.append(n + ecu.n)
        out.append(("with the engine running, 80 passes: 0x6B4 from the pass's start (bank "
                    "6), 0x6B5 and 0x6B6 behind the dispatcher (bank 8), byte for byte the "
                    "cells of their moment, the same order of pages", good
                    and set(range(LAST_PAGE + 1)) == set(seen)))
        out.append((f"objects held and asked last there too; registers F2-F7 and the stack "
                    f"as they came, nothing of the ECU's written; {min(cost)} to {max(cost)} "
                    f"instructions a pass with 0x6B2, the trim and the tuning's nought in "
                    f"them", held and whole))
        # ---- an object the ECU's own set-up cleared
        good = True
        for i in IDS:
            ecu.can[OBJECTS[i]] = 0x55
            c = cells()
            bank6(ecu, 9, c)
            ecu.run(burst=9, cells=c)
            o = OBJECTS[i]
            arb = (i >> 3, (i & 7) << 5, 0, 0, 0x88)
            good &= (ecu.can[o] == 0x95 and ecu.can[o + 1] == 0xE6
                     and tuple(ecu.can[o + 2 + k] for k in range(5)) == arb)
            bank6(ecu, 10, c)
            ecu.run(burst=10, cells=c)
        out.append(("an object cleared by the ECU's own set-up (after a bus-off) is set up "
                    "again in the next pass -- its identifier, eight bytes, valid last -- "
                    "and sent", good))
        # ---- the fault memory
        ecu = t.Ecu6(flash, maps)
        ecu.burst()
        good, shown, parts = True, None, []
        recs = ((0x6A, 0xC1, 0xC1, 3), (0x04, 0x84, 0x00, 1), (0x70, 0x42, 0x00, 9))
        for k in range(40 * LAST_PAGE):
            ecu.burst(cells={**t.fault_cells(recs, shown=ecu.can.get(SHOWN_AT, 0)),
                             **t.freeze_cells(())})
            d = _bytes(ecu, REST)
            if _asked(ecu, REST) and d[0] >> 4 == FAULT_PAGE:
                want, shown2 = t.fault_page(recs, shown if shown is not None else d[2])
                f = decode(REST, d)
                parts.append((f["fault_i"], f["fault_part"]))
                if shown is not None:
                    good &= d[1:] == want
                shown = d[2]
        out.append(("the fault page: three records in three parts each, one after another, "
                    f"as `m59tel.fault_page` has them; a record every {0.12 * LAST_PAGE:.2f} s",
                    good and parts[:9] == [((parts[0][0] + (parts[0][1] + k) // 3) % 3,
                                            (parts[0][1] + k) % 3) for k in range(9)]))
        # ---- and the freeze frames behind the records
        rnd = random.Random(14)
        table = [bytes(rnd.randrange(256) for _ in range(t.FREEZE_SIZE))
                 for _ in range(t.FREEZE_ROOM)]
        good, rounds = True, {}
        for held, n_recs, thrown in ((0, 3, 0), (1, 3, 5), (2, 1, 0), (t.FREEZE_ROOM, 3, 255),
                                     (t.FREEZE_ROOM + 1, 3, 1), (0xFF, 2, 0), (3, 0, 9)):
            ecu = t.Ecu6(flash, maps)
            ecu.burst()
            slots, shown, seen, got = table[:min(held, t.FREEZE_ROOM)], None, [], {}
            for k in range(100 * (3 * n_recs + 4 * len(slots) + 2)):
                ecu.burst(cells={**t.fault_cells(recs[:n_recs],
                                                 shown=ecu.can.get(SHOWN_AT, 0)),
                                 **t.freeze_cells(slots, held, thrown)})
                d = _bytes(ecu, REST)
                if not (_asked(ecu, REST) and d[0] >> 4 == FAULT_PAGE):
                    continue
                if shown is not None:
                    want, _ = t.fault_page9(recs[:n_recs], shown, slots, held, thrown)
                    good &= d[1:] == want
                f = decode(REST, d)
                good &= f.get("thrown", thrown) == thrown
                if f["fault_part"] == t.FREEZE_PART:
                    got.setdefault(f["slot"], {})[f["chunk"]] = f["slot_bytes"]
                    good &= f.get("slots", held) == held
                seen.append(d[2])
                shown = d[2]
            whole = [bytes(b for c in range(t.FREEZE_CHUNKS) for b in got[s][c])
                     for s in sorted(got)]
            there = slots if n_recs and held <= t.FREEZE_ROOM else []
            good &= whole == there and len(seen) > 3 * n_recs + 4 * len(there) + 2
            good &= all(b == t.NO_FAULT for b in seen) if not n_recs else \
                {b for b in seen if b < 0xC0} == {p << 6 | i for i in range(n_recs)
                                                  for p in range(3)}
            rounds[held] = len(set(seen))
        out.append((f"and behind the last record's third part the freeze frames (`C046`, "
                    f"their count at `C0E6`), a slot in {t.FREEZE_CHUNKS} frames -- its bytes "
                    f"0-4, 5-9, 10-14, then byte 15 with the count and the trim's windows "
                    f"thrown away -- as `m59tel.fault_page9` has them, the slots read back "
                    f"whole off the page: none, one, two and all {t.FREEZE_ROOM}; a count "
                    f"beyond the table's room (the cleared table's FF) shows none; with no "
                    f"record the empty page alone, the windows thrown away in its b4",
                    good and rounds == {0: 9, 1: 13, 2: 11, t.FREEZE_ROOM: 49,
                                        t.FREEZE_ROOM + 1: 9, 0xFF: 6, 3: 1}))
    if img is not None:
        out += _checks_image(img)
    return out


def _checks_image(img):
    out = []
    import m59try
    import m59tune
    with t.tel9(), t.target():
        parts = {"bank 5": ((t.PATCH, t.build(True)[1]), (t.CLEAR_PATCH, t.build_clear()[1])),
                 "bank 6": ((t.PASS_PATCH, t.build_pass(True)[1]),),
                 "bank 7": ((t.WRAP, t.build_wrap()[1]),),
                 "bank 8": ((t.SEL, t.build_sel()[1]), (t.TRIM, t.build_trim()[1]),
                            (OWN_CODE, build_own()[1]), (CODE, build()[1]),
                            (m59tune.CODE, m59tune.build()[1])),
                 "the common area": ((t.TRAMP, t.build_tramp()[1]),
                                     (m59tune.DATA, m59tune.data_bytes())),
                 "the idle's settings": tuple((at, c) for at, c, _ in m59try.placed())}
        spans = sorted((at, at + len(c)) for ps in parts.values() for at, c in ps)
        out.append(("every part's place is erased in the original, and no two meet",
                    all(set(img[lo:hi]) == {0xFF} for lo, hi in spans)
                    and all(x[1] <= y[0] for x, y in zip(spans, spans[1:]))))
        ends = [b + 0x4000 - AHEAD for b in range(0xC000, 0x40000, 0x4000)]
        out.append((f"no part reaches the last {AHEAD} bytes of its bank, which the original leaves "
                    f"erased in every one: the processor fetches ahead of what it runs",
                    all(set(img[e:e + AHEAD]) == {0xFF} for e in ends)
                    and not any(lo < e + AHEAD and hi > e for lo, hi in spans for e in ends)))
        own = set()
        for lo, hi in ((0x3800, 0x4000), (0xC000, 0x18000), (0x20000, 0x21EC4),
                       (0x2000, 0x2400)):
            own |= {i.op for i in m96dis.disasm(img, lo, hi)}
        used = set()
        for ps in parts.values():
            for at, c in ps:
                if at not in (m59tune.DATA, m59try.DATA):
                    f = bytearray(b"\xff" * 0x40000)
                    f[at:at + len(c)] = c
                    used |= {i.op for i in m96dis.disasm(bytes(f), at, at + len(c))}
        gone = sorted(used - own)
        out.append((f"each of the {len(used)} opcodes of the whole design stands in the ECU's "
                    f"own code" + (f"; not: {', '.join(f'{o:02X}' for o in gone)}"
                                   if gone else ""), not gone))
        out.append((f"0x{0xCD6E:04X} is written once, at 0x0DC5A-0x0DC90's end, from the "
                    f"samples' mean and the meter's correction",
                    len([i for i in m96dis.disasm(img, 0xC000, 0x10000)
                         if i.text.startswith("ST ") and "CD6E[00]" in i.text]) >= 1))
    return out


def layout():
    """The frames as a table, for `frames.md`."""
    out = []
    for i, name, fields in ((FAST, "every pass", FAST_FIELDS),
                            (CYL, "a cylinder a pass", CYL_FIELDS)):
        out.append(f"0x{i:03X}  {name}")
        out += [_line(f) for f in fields]
    for p, fields in REST_PAGES.items():
        out.append(f"0x{REST:03X} page {p}" + ("  the fault memory" if p == FAULT_PAGE else ""))
        if p != FAULT_PAGE:
            out += [_line(f) for f in fields]
    return "\n".join(out)


def _line(f):
    b = f"b{f.at}-{f.at + 1}" if f.kind in WIDE else f"b{f.at}"
    cell = ("-" if f.kind == "spare" else "map" if f.kind == "own" else f"{f.addr or APPLIED:04X}"
            + {"w1": "+2p", "b1": "+2p", "b2": "+p"}.get(f.kind, ""))
    return f"  {b:<5} {cell:<8} {f.name:<14} {f.what}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=" ".join(__doc__.split("\n\n")[0].split()))
    ap.add_argument("--image", help="the original image, to check the places in it")
    ap.add_argument("--listing", action="store_true", help="the code as m96dis.py reads it back")
    ap.add_argument("--freeze", type=int, metavar="VERSION",
                    help="keep the code as it stands under this version in tel9_code.json, "
                         "which the recipes build from; only while no image in the car has had the version")
    a = ap.parse_args(argv)
    if a.freeze is not None:
        print(f"version {a.freeze}: {freeze(a.freeze)} bytes of code kept in "
              f"{os.path.basename(FROZEN)}")
        return 0
    img = None
    if a.image:
        with open(a.image, "rb") as f:
            img = f.read()
    print(layout())
    if a.listing:
        with t.tel9():
            print()
            print(m96dis.listing(t.place(second=True), CODE, CODE + len(build()[1])))
    print()
    bad = 0
    for what, ok in checks(img):
        print(("ok     " if ok else "WRONG  ") + what)
        bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
