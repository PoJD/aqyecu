#!/usr/bin/env python3
"""The ECU's own figures on the bus: the frames 0x6B0 and 0x6B1, the code
that makes the engine ECU send them, and that code's desk checks.

Not the canfuel firmware: this is the car's own engine ECU (Bosch Motronic
M5.9.2). What the ECU's program was found to do, why the frame is as it is
and how sure all of it is: ecu/README.md, *The ECU's own figures on the
bus* (the owner's word for the build: 18/12/2026).

    python m59tel.py                   the hooks, the listings, the checks
    python m59tel.py --image ORIGINAL  the same, and against the original
                                       image: the hooks' bytes, the erased
                                       flash, each opcode in the ECU's own code

**The frame** — `LAYOUT`, the one description the code below and every
reader (`decode`, tools/ecuframe.py) work from. Identifier 0x6B0, eight
bytes, one for each of the ECU's own bursts of four frames (every 10 ms).
b0 is the ECU's burst counter, 0 to 15: its two low bits name the page,
the whole of it counts the frames.

**The code, in two parts, because the ECU runs two programs** (README,
*The first write*):

* `build()`: 404 bytes for erased flash at 0x17910, in the bank of the
  loop the ECU runs **from its reset until the crank turns**, and two of
  that loop's calls turned to it (`hooks()`). Patch B stands in for the
  call of the ECU's send routine and notes when it was called; patch A
  stands in for the call the loop makes while it waits for its next pass,
  and sends the frame once the ECU's burst counter has stepped and 20
  counts of 256 us have gone since the note. **This alone is the recipe
  `...-tel`, written 18/12/2026: the frame comes with the ignition on and
  stops when the engine starts.**
* `build_pass()`: 376 bytes for erased flash at 0x1BA90, in the bank
  where **the pass of the running engine** begins, and the one jump that
  enters that pass turned to it (`pass_hook()`): the frame for the last
  burst is sent at the start of the next pass, then the pass goes on as
  it did. No rule of time: the burst stands at the pass's end. Both
  parts together are the recipe `...-tel2`.

**A second frame, 0x6B1** (`LAYOUT2`; the owner, 19/12/2026: what a
recording still asked of VCDS — README, *A second frame, 0x6B1*): eight
pages by the burst counter's low three bits, from message object 11,
filled and sent right behind 0x6B0 by `build2()` and `build_pass2()` —
797 bytes in the erased flash behind each part, entered by the one jump
each part ends in (`build(second=True)`, `build_pass(second=True)`,
`second_jumps()`). Its page 5 is the fault memory, a record in three
frames running: the record with the code VCDS's own reader would send,
what the ECU stored at its first filing and at its last (two cells and
the ECU's own running time, `FAULT_PARTS`). With them the recipe is
`...-tel3`; `decode2`, `encode2` and `SCALE2` are its readers'.

**The idle's spark as VCDS shows it** (`tel4()`; the owner, 19/12/2026
night — README, *The idle's spark is fired by time*): at a standing
idle the ECU fires the spark by time and VCDS's 003.4 shows `IDLE_SPARK`,
the angle that time comes to, where `...-tel3`'s frame carries the
ignition byte. Inside `with tel4():` the second frame's b6 on pages 0
and 4 is filled as VCDS's own handler fills 003.4 — four instructions
for one, 11 bytes more in each bank, the clearing's code 11 bytes
further on — and every builder, listing and check here is that
code's: the recipe `...-tel4`.

**The fault memory cleared over CAN** (`_clear()`, `build_clear()`; the
owner, 19/12/2026 — README, *The fault memory cleared over CAN*): 208
bytes behind bank 5's second-frame code, so in the loop before the
start alone. Message object 12 is set up to receive `CLEAR_ID`; eight
bytes that are `CLEAR_KEY` run the generic OBD reader's own six
instructions (`CLEAR_AS`), and `CLEARED` — sent on the fault page while
the memory is empty — counts the clearings that came back.
`tools/ecuclear.py` sends the frame.

**The idle's four bytes chosen over CAN before the start** (`tel5()`,
`_fuel`, `build_wrap()`; the owner, 20/12/2026, on the audit's A012.5 —
README, *The idle's four bytes chosen over CAN*): a frame on `CLEAR_ID`
whose b0 is `FUEL_KEY` asks for four idle bytes of the fuel factor (or
the image's own back); the code behind the clearing judges it and keeps
the answer in message object 13, which sends it as `CAN_ID3` — the
state itself — every 160 ms and at once after a request, before the
start alone; in bank 7 a wrapper round the map lookup reads each
cylinder's map as if its rows of 800 and 1,000 rpm held the accepted
byte. With nothing accepted the image's maps are read as they stand.
`status3`, `state3` and `request3` are its frames'.

**The idle's four bytes saved** (`tel6()`, `build_sel()`, `build_tramp()`,
`_late`; the owner, 20/12/2026, on the audit's tel6 brief — README, *The
idle's four bytes saved*): `...-tel4`'s frames and clearing, and a frame
on `CLEAR_ID` whose b0 is 'F' handed to bank 8 through `TRAMP`, where it
is judged as a SET (this key cycle), a SAVE or a RESTORE (`OPS`, with a
CRC-8 and a number; four bytes of 124 to 140, together 496 to 544). A
SAVE or RESTORE is kept in two records of the RAM the ECU keeps with the
ignition off (`KAM`, `SLOTS`, `record6`), read again at every boot
(`evaluate6`); a window holding anything foreign leaves the image's
maps and refuses everything (FALLBACK). Nothing is judged once the crank
has turned since the last quiet start (`MARK`), nor after a reset the
ECU logged itself (`RESET_WHY`). Object 13 sends the status
(`status6`, format 6: the source, the lock, the release, the four, the
last request's number, a CRC-8) before the start in its own window
behind the send routine's call, and from the running engine's pass
through the dispatcher's jump into bank 8 (`HOOK_RUN`). `checks_tel6()`
runs it all on the interpreter, `Ecu6` the desk's image.

**The front probe at every conversion** (`...-tel7`, the switch `tel7()`
on top of `tel6()`; the owner, 21/12/2026: "start on C15" -- README, *The
front probe at every conversion*): the ECU's A/D scan (`0x01C77`, a run
every millisecond, one entry of its table of thirty a run: `SCAN`,
`SCAN_TABLE`) converts the front probe (`PROBE`) at three entries ten
apart (`SCAN_PROBE`), so once in 10 ms -- and 0x6B0's page 2 carries one
conversion in four. `build_ring()` is 199 bytes behind bank 8's part
(`RING`), entered by the dispatcher's jump in `...-tel6`'s place
(`run_hook()`) and ending in a jump to `...-tel6`'s own `run`: at every
pass of the running engine it moves five probe bytes down in message
object 14's data (`OBJ6`, the ring is the object's own bytes: no RAM
taken) and puts the probe of that pass behind them; on the pass of
every burst 2 of four it writes the burst counter (`BURST`, which counts
0 to 15: 2, 6, 10 and 14 on the car) and the scan's place
with the cylinder counter beside them and asks for the frame, 0x6B3
(`CAN_ID4`; `decode_probe`, `probe_age`). Two samples are shared by one
frame and the next. `checks_tel7()` runs it on the interpreter.

**It holds no ECU code.** The bytes are this project's own, and
`m59img.py` carries the same bytes fixed (`TELEMETRY_PATCH` ...
`TELEMETRY3_PASS_PATCH`, `TELEMETRY5_CLEAR_PATCH`, `FUELSEL_WRAP`,
`TELEMETRY6_CLEAR_PATCH`, `FUELSEL6_WRAP`, `TEL6_TRAMP`, `TEL6_SEL`,
`TEL7_RING`), so
that what goes into an image never comes out of an assembler unseen;
`test_m59tel.py` holds the two together, and both against the listing in
the README.

Standard library only.
"""

import argparse
import collections
import contextlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m96dis  # noqa: E402
from m96asm import Asm, Cpu  # noqa: E402

CAN_ID = 0x6B0

# ---- where it goes (file offsets; ecu/README.md, *What the image says*)
BANK = 0x14000                    # bank 5: the loop before the start, the send routine
PATCH = 0x17910                   # erased flash, 0x17902-0x17FFF in the original
HOOK_WAIT = 0x140C3               # that loop's wait: LCALL 068E1
HOOK_SEND = 0x14480               # that loop: LCALL 15932, the send routine
HOOK_OLD = {HOOK_WAIT: bytes.fromhex("EF1BA8"),
            HOOK_SEND: bytes.fromhex("EFAF14")}
# ---- the running engine's pass (README, *The first write*, *The fix*)
PASS_BANK = 0x18000               # bank 6: where every pass begins
PASS_PATCH = 0x1BA90              # erased flash, 0x1BA8E-0x1BFFF in the original
HOOK_PASS = 0x022FB               # the dispatcher's jump into the pass: LJMP 0C000
HOOK_PASS_OLD = bytes.fromhex("E7029D")
PASS_ENTRY = 0xC000               # 0x18000: the pass's first instruction, LD F0,1F9A
PASS_DECIDED = 0x022E9            # the dispatcher from where a pass is certain
LATCH = 0xE040                    # the bank latch; read back one above
# ---- the ECU's own, by logical address
IDLE = 0x68E1                     # what the wait calls: the checksum's trampoline
SEND = 0xD932                     # 0x15932, the send routine
TIMER1 = 0x1F9A                   # 1 us a count
TICK = 0x36                       # register: TIMER1 at the pass's start
BURST = 0xD0DE                    # steps 0-15 when the four frames are sent
OBJ = 0xE890                      # the CAN controller's message object 9
CTL0, CTL1, ARB, CFG, DATA = OBJ, OBJ + 1, OBJ + 2, OBJ + 6, OBJ + 7
STAMP = 0xE8A7                    # object 10's first data byte: never a valid object
SEND_AFTER = 20                   # counts of 256 us after the send routine's call
F0, F1, F6, F7 = 0xF0, 0xF1, 0xF6, 0xF7   # scratch in the wait (README); at the
                                  # pass's start F0 is free and F6 is kept
# ---- the second frame, 0x6B1 (README, *A second frame, 0x6B1*; `...-tel3`)
CAN_ID2 = 0x6B1
PATCH2 = 0x17AB0                  # erased flash behind the first part's 404 bytes
PASS_PATCH2 = 0x1BC10             # and behind the pass's 376
CLEAR_PATCH = 0x17DCD             # behind the second frame's 797 bytes in bank 5
OBJ2 = 0xE8B0                     # the CAN controller's message object 11
CTL0_2, CTL1_2, ARB_2, CFG_2, DATA2 = OBJ2, OBJ2 + 1, OBJ2 + 2, OBJ2 + 6, OBJ2 + 7
SHOWN = STAMP + 1                 # object 10's second data byte: b2 of the fault page sent last
# ---- the clearing over CAN (`_clear`): bank 5 alone, behind the second frame's code
CLEAR_ID = 0x6B8                  # nothing on the car's bus sends it; its low three bits 0,
                                  # as every identifier the ECU sets up itself
CLEAR_KEY = b"CLRFAULT"           # the frame's eight bytes
OBJ3 = 0xE8C0                     # message object 12, set up to receive as the ECU's own 0x440 is
CTL0_3, CTL1_3, ARB_3, CFG_3, DATA3 = OBJ3, OBJ3 + 1, OBJ3 + 2, OBJ3 + 6, OBJ3 + 7
CLEARED = SHOWN + 1               # object 10's third data byte: clearings run since object 12
                                  # was set up; b3 of the fault page with an empty memory
#: The generic OBD reader's own clearing (bank 5, 0x15367): the list's
#: end put back to its start, then these four of the fixed area.
CLEAR_CALLS = (0x32EF, 0x2FF4, 0x3880, 0x6B0B)
CLEAR_AS = 0x15367                # where the ECU's own code does the same
FAULTS = 0xC12E                   # the fault memory: records of 16 bytes from here
FAULTS_END = 0xC30E               # the word that points behind the last; the list's own end
FAULT_ROOM = (FAULTS_END - FAULTS) // 16
CODES = 0x79EE                    # the table VCDS's fault reading takes its codes from
CODES_N = 109                     # (0x2C22F): five bytes an entry, to 0x7C0F
RUN_TIME = 0xC12C                 # the ECU's own running time: a count every six minutes
                                  # (0x122F9), the word a record takes at a filing

# ---- the idle's spark as VCDS shows it (`tel4`; README, *The idle's
# spark is fired by time*)
IDLE_SPARK = 0xD348               # the ignition byte the timed spark comes to (0x0F40A)
TIMED = (0x8D, 7)                 # the register and its bit: the spark is fired by time
SPARK_AS = 0x2D973                # where VCDS's own handler chooses between the two
_TEL4 = False

# ---- the fuel factor's four idle bytes chosen over CAN before the start
# (`tel5`; README, *The idle's four bytes chosen over CAN*; the audit's
# A012.5): bank 5 behind the clearing, bank 7 around the map lookup
FUEL_KEY = ord("F")               # b0 of a request on CLEAR_ID, where the clearing's is 'C'
FUEL_SET, FUEL_RESTORE = 1, 2     # b1: take b2-b5 / go back to the image's own four
FUEL_LOW, FUEL_HIGH = 124, 140    # every byte of a SET: cylfuel.py's own limits
CAN_ID3 = 0x6B2                   # the status, before the start alone
OBJ4 = 0xE8D0                     # message object 13: the one the ECU never sets up
CTL0_4, CTL1_4, ARB_4, CFG_4, DATA4 = OBJ4, OBJ4 + 1, OBJ4 + 2, OBJ4 + 6, OBJ4 + 7
#: The status frame is the state itself, in object 13's data bytes:
#: b0 the flags, b1 the number of the request taken last, b2-b5 the four
#: bytes in the firing order (1, 3, 4, 2), b6 the number of the request
#: accepted last, b7 0xFF less the four bytes' sum.
ST_FLAGS, ST_TAKEN, ST_BYTES, ST_ACCEPTED, ST_SUM = (DATA4 + i for i in (0, 1, 2, 6, 7))
STATUS = 0x50                     # b0's high nibble: the code's version, 5
ACTIVE, REJECTED = 0x01, 0x08     # b0's bits: the four bytes are a request's; the last refused
STAGE = STAMP + 3                 # object 10's E8AA-E8AE: a request's b2-b6 before it is judged
WRAP = 0x1FE5C                    # bank 7: erased flash behind the code of the gate's recipe
ROWS = 0x0BED0                    # 48 bytes of erased flash before the checksum word
ROWS_SIZE = 48
CYL_PTRS = 0x0BE02                # the four maps' addresses, firing order (m59img.CYL_FUEL_PTRS)
CYL_CALL = 0x1F0A2                # the per-cylinder loop's LCALL 03CCC (m59img.CYL_FUEL_PATCH)
LOOKUP = 0x3CCC                   # the ECU's map lookup, past `ADD 1A,2A`
MAP_IDLE = 0x1A                   # a map's row of 1,000 rpm, its first cell: 18 bytes of axes
X_REG, Y_REG = 0xA4, 0xA6         # the maps' axes: engine speed (40 rpm a unit), load A6
IDLE_TOP, ROW_X = 25, 37          # 1,000 and 1,480 rpm in the axis's units
INDEX = 0xF8                      # the loop's counter: the cylinder's place in the firing order
R1A, R1C, R1D = 0x1A, 0x1C, 0x1D  # the lookup's table slot, its word (256ths) and its byte
_TEL5 = False

# ---- the idle's four bytes saved in the ECU's kept memory (`tel6`; README,
# *The idle's four bytes saved*; the audit's tel6 brief): the request and
# its judging moved to bank 8 behind a trampoline in the common area, the
# status from the running engine's pass as well, two records in RAM the
# ECU keeps with the ignition off
STATUS6 = 0x60                    # b0's high nibble: the status's format, 6
SRC_IMAGE, SRC_TEMP, SRC_SAVED, SRC_FALLBACK = 0, 1, 2, 3   # b0's bits 1-0
SOURCES = ("IMAGE", "TEMP", "SAVED", "FALLBACK")
LOCKED = 0x04                     # b0's bit 2: no request is judged (REJECTED: bit 3)
OP_SET, OP_SAVE, OP_RESTORE = 0x61, 0x62, 0x63   # a request's b1; tel5's 1 and 2 are none
OPS = {OP_SET: "SET", OP_SAVE: "SAVE", OP_RESTORE: "RESTORE"}
ST_RELEASE, ST_NUMBER, ST_CRC = DATA4 + 1, DATA4 + 6, DATA4 + 7
SUM_LOW, SUM_HIGH = 4 * 124, 4 * 136   # the four together: a mean of 124 to 136
CRANK = (0x8C, 3)                 # set by the loop before the start once the crank turns
KAM = (0xC700, 0xC780)            # the window: kept RAM no instruction of the ECU's names
SLOTS = (0xC700, 0xC710)          # the two records, ten bytes each
RECORD = 10
R_COMPAT, R_GEN, R_KIND, R_FOUR, R_CRC = 1, 3, 4, 5, 9
MAGIC = 0x6A                      # a record's first byte once it is whole
KIND_SAVE, KIND_RESTORE = OP_SAVE - 0x60 - 1, OP_RESTORE - 0x60 - 1   # 1, 2
MARK = 0xC720                     # RUN once the crank has turned since the last quiet start
RUN = 0xA5
QUIET = 200                       # bursts (2 s) of a still crank that clear the mark
HELD = 0xFF                       # the quiet count while the ECU's own reset holds the lock
RESET_WHY, RESET_RUNS, RESET_AT = 0xC594, 0xC595, 0xC4E6   # the ECU's own reset log
RESET_RING = (0xC58A, 0xC593)
RESET_PLAIN = 0x51                # the boot's own mark: no reason given for the reset
OURS, QUIETS, SPARE6, PENDING, FRAME = (STAGE + i for i in range(5))   # object 10's E8AA-E8AE
#                                   (SPARE6, E8AC: release 1's burst of the status sent last;
#                                   written by nothing since)
OURS_KEY = 0x5A                   # OURS: the window held nothing foreign at the boot
OBJ5 = 0xE8F0                     # message object 15: never valid, its RAM a scratch
EV = OBJ5 + 2                     # the records' evaluation: valid, corrupt, foreign bits
REQ = OBJ5 + 7                    # a request's eight bytes, copied before they are judged
TEL6_DATA = 0x06CC8               # common area: the records' compatibility (2), the release
TRAMP = 0x06CD0                   # common area: the call into bank 8, as 0x066E6 does it
SEL = 0x22900                     # bank 8: erased flash, 0x2286C-0x23FFF in the original
HOOK_RUN = 0x0230E                # the dispatcher's jump into bank 8: LJMP 0C000
HOOK_RUN_OLD = bytes.fromhex("E7EF9C")
RUN_ENTRY = 0xC000                # bank 8's first instruction
PRE_STEP, RUN_STEP = 0, 8         # the burst whose status goes out, before / after the start
LATE_FROM, LATE_TO = 10, 20       # counts of 256 us after the send routine's call: the
#                                   status's window before the start, ahead of the pair
#                                   (`SEND_AFTER`); a burst with no such window: behind it
SEMANTICS = 1                     # the wrapper's meaning, bound into the compatibility
DESK_DATA6 = bytes((0xC3, 0x5A, 0x2A))   # the desk's compatibility and release
F2, F4, F5 = 0xF2, 0xF4, 0xF5         # bank 8's beside F0-F7: kept on the stack
_TEL6 = False


@contextlib.contextmanager
def tel4():
    """Inside it the second frame's code is `...-tel4`'s: b6 of pages 0
    and 4 is 003.4 as VCDS shows it — the ignition byte, or `IDLE_SPARK`
    while `TIMED` stands — and `CLEAR_PATCH` is where the clearing's
    code stands behind it. `build2()`, `build_pass2()`, `build_clear()`,
    `place(second=True)`, the listings and the checks all follow."""
    global _TEL4, CLEAR_PATCH
    was = _TEL4, CLEAR_PATCH
    try:
        _TEL4 = True
        CLEAR_PATCH = PATCH2 + len(build2()[1])
        yield
    finally:
        _TEL4, CLEAR_PATCH = was


@contextlib.contextmanager
def tel5():
    """Inside it the code is `...-tel5`'s: `...-tel4`'s frames, and the
    clearing's code (`build_clear()`) hands a frame on `CLEAR_ID` whose
    b0 is `FUEL_KEY` to the selection of the four idle bytes, which runs
    behind it with object 13's status (`_fuel`). The bank 7 part is
    `build_wrap()`, the same in or out of it."""
    global _TEL5
    with tel4():
        was = _TEL5
        try:
            _TEL5 = True
            yield
        finally:
            _TEL5 = was


@contextlib.contextmanager
def tel6():
    """Inside it the code is `...-tel6`'s: `...-tel4`'s frames and
    clearing; a frame on `CLEAR_ID` whose b0 is not 'C', and every burst
    before the start, handed to bank 8 (`build_sel()`, through `TRAMP`);
    patch A's way out to the status's own window (`_late`); the running
    engine's status from the dispatcher's jump into bank 8 (`HOOK_RUN`);
    the wrapper (`build_wrap()`) reading the format 6 status."""
    global _TEL6
    with tel4():
        was = _TEL6
        try:
            _TEL6 = True
            yield
        finally:
            _TEL6 = was


# ---- `...-tel7`: the front probe at every conversion, a third frame
CAN_ID4 = 0x6B3                   # nothing on the car's bus sends it; the lowest priority
OBJ6 = 0xE8E0                     # message object 14: free in the engine's program (the
#                                   ECU's set-up clears 9-15; bank 9's other program alone
#                                   writes it, 0x2491B)
CTL0_6, CTL1_6, ARB_6, CFG_6, DATA6 = OBJ6, OBJ6 + 1, OBJ6 + 2, OBJ6 + 6, OBJ6 + 7
RING = 0x23000                    # bank 8: erased flash behind `SEL`'s code
PROBE = 0xC816                    # the front probe as the ECU reads it (`LAYOUT`'s "front")
SCAN = 0x2C                       # register, a word: the A/D scan's place in its table
SCAN_TABLE = (0x05A2, 0x061A)     # the table: 30 entries of four bytes, one converted
#                                   at each run of the routine at 0x01C77 (every ms)
SCAN_PROBE = (1, 11, 21)          # the entries whose result is `PROBE`: one every 10 ms
SCAN_EVERY = 10                   # entries (ms) from one conversion of the probe to the next
PROBE_N = 6                       # the passes the frame holds, b1 the oldest, b6 this one
PROBE_STEP = 2                    # the burst of every four whose pass sends the frame
_TEL7 = False


@contextlib.contextmanager
def tel7():
    """Inside it the code is `...-tel7`'s: `...-tel6`'s byte for byte,
    and the dispatcher's jump into bank 8 (`HOOK_RUN`) goes to
    `build_ring()` first, which keeps the front probe of every pass in
    message object 14 and sends it as `CAN_ID4`, then goes on to
    `build_sel()`'s `run`."""
    global _TEL7
    with tel6():
        was = _TEL7
        try:
            _TEL7 = True
            yield
        finally:
            _TEL7 = was


Field = collections.namedtuple("Field", "name kind addr at what")
#: page -> its fields, in the order the code fills them. kind: "word" a
#: 16-bit cell, low byte first; "byte" an 8-bit cell; "reg" a register;
#: "status" and "time" are made by the code (below). `at` is the frame's
#: byte, 1 to 7.
LAYOUT = {
    0: (Field("rough1", "word", 0xCBF0, 1, "cylinder 1's roughness (202.1)"),
        Field("rough3", "word", 0xCBF2, 3, "cylinder 3's roughness (202.3)"),
        Field("status", "status", None, 5, "batch, cylinder counter, 014.4, band 1"),
        Field("load", "reg", 0xA6, 6, "the load every map reads, A6"),
        Field("pass", "time", None, 7, "TIMER1 less the pass's tick at the request, 64 us a count, mod 256")),
    1: (Field("rough4", "word", 0xCBF4, 1, "cylinder 4's roughness (202.4)"),
        Field("rough2", "word", 0xCBF6, 3, "cylinder 2's roughness (202.2)"),
        Field("altitude", "byte", 0xC00D, 5, "the altitude factor (006.4)"),
        Field("adapt_add", "byte", 0xC829, 6, "the additive adaptation (032.1), a signed byte"),
        Field("adapt_mul", "byte", 0xC825, 7, "the multiplicative adaptation (032.2)")),
    2: (Field("retard1", "byte", 0xCDF7, 1, "knock retard, slot 0: cylinder 1 (020.1)"),
        Field("retard3", "byte", 0xCDF9, 2, "slot 1: cylinder 3 (020.2)"),
        Field("retard4", "byte", 0xCDFB, 3, "slot 2: cylinder 4 (020.3)"),
        Field("retard2", "byte", 0xCDFD, 4, "slot 3: cylinder 2 (020.4)"),
        Field("front", "byte", 0xC816, 7, "the front probe as the ECU reads it (033.2)"),
        Field("lambda", "word", 0xC802, 5, "the lambda controller (033.1 its high byte)")),
    3: (Field("misf1", "byte", 0xCC06, 1, "misfires counted on cylinder 1, the low byte"),
        Field("misf3", "byte", 0xCC08, 2, "on cylinder 3"),
        Field("misf4", "byte", 0xCC0A, 3, "on cylinder 4"),
        Field("misf2", "byte", 0xCC0C, 4, "on cylinder 2"),
        Field("rear", "byte", 0xC817, 7, "the rear probe as the ECU reads it (036.1)"),
        Field("lambda", "word", 0xC802, 5, "the lambda controller")),
}
#: the bytes that stand either side of nought (the others are centred on
#: 128 or count from 0). 032.1 read -100 % on the first capture, `89`,
#: where VCDS showed 0.0: the cell had been taken as centred on 128 like
#: 032.2's.
SIGNED_BYTES = {"adapt_add"}
# ---- the status byte (page 0)
CYL_REG = 0x3E                    # the cylinder counter, 0-3: bits 1-0
BATCH = 0xCBAD                    # steps by 8 with every evaluation of four: bits 5-3
COUNTING = 0xCBF8                 # bit 7 set: misfire detection NOT counting (014.4
                                  # "deaktiv."; VCDS's handler 0x2DDF2, and `89`:
                                  # set in every frame of a stopped engine): bit 7
BAND = 0xC012                     # bit 0: the crank wheel's band 1 learnt: bit 6


#: The second frame's pages, by the burst counter's low three bits; the
#: same description for its code (`_frame2`) and every reader (`decode2`).
#: Kinds beside `LAYOUT`'s: "regw" a word register, low byte first; "shr3"
#: a word cell shifted right by three, its low byte (026's handler,
#: 0x2D9F2); "spare" a byte sent as 0; "fault" and "code" are made by the
#: code from one record of the fault memory ("code": two bytes, the high
#: one first; "rec" the record's byte `addr`, "recw" two of them, a word).
#: Pages 0 and 4 are one page: what moves fastest, every 40 ms.
_FAST = (Field("air", "regw", 0x4E, 1, "the air (003.2, 002.4): the load after the cap times the engine speed"),
         Field("load_raw", "word", 0xCD70, 3, "the meter's own load before the cap"),
         Field("plate", "reg", 0xB9, 5, "the throttle plate (003.3)"),
         Field("spark", "reg", 0x7F, 6, "the last cylinder's ignition byte (003.4); on `...-tel4` 003.4 as VCDS shows it: `IDLE_SPARK` while the spark is fired by time"),
         Field("spark_all", "reg", 0x7E, 7, "the ignition byte before the cylinder's own retard"))
LAYOUT2 = {
    0: _FAST,
    1: (Field("cap", "word", 0xCA92, 1, "the cap on the load, D of the load field"),
        Field("supply", "reg", 0x9C, 3, "the ECU's supply (004.2)"),
        Field("intake", "reg", 0x9A, 4, "the intake air (004.4, 006.3)"),
        Field("idle_set", "reg", 0x5D, 5, "the idle speed asked for (056.2)"),
        Field("idle_c5", "reg", 0xC5, 6, "the idle's states: bits 6 and 0 are 055.4's"),
        Field("idle_c4", "reg", 0xC4, 7, "the idle's states: bit 1 is 055.4's")),
    2: (Field("idle_reg", "word", 0xCEA8, 1, "the idle regulator (055.2, 056.3), about 0x8000"),
        Field("idle_learnt", "word", 0xC4CE, 3, "the learnt idle air (055.3), about 0x8000"),
        Field("misf_sum", "word", 0xCC18, 5, "014.3's own sum"),
        Field("rear_term", "byte", 0xC86D, 7, "the rear loop's integrator (037.3), a signed byte")),
    3: (Field("knock_s0", "shr3", 0xCDB4, 1, "the knock sensor's level, slot 0 (026.1)"),
        Field("knock_s1", "shr3", 0xCDB6, 2, "slot 1 (026.2)"),
        Field("knock_s2", "shr3", 0xCDB8, 3, "slot 2 (026.3)"),
        Field("knock_s3", "shr3", 0xCDBA, 4, "slot 3 (026.4)"),
        Field("loop_front", "byte", 0xC804, 5, "the front lambda loop's states (030.1)"),
        Field("loop_rear", "byte", 0xC873, 6, "the rear loop's states (030.2)"),
        Field("run_lo", "byte", RUN_TIME, 7, "the ECU's running time, a count every six minutes: its low byte")),
    4: _FAST,
    5: (Field("faults", "fault", None, 1, "records in the fault memory, 0 to 30"),
        Field("fault_i", "fault", None, 2, "bits 5-0 which of them this frame shows, from 0; bits 7-6 which part of it (`FAULT_PARTS`); 255 with none"),
        Field("fault_code", "code", None, 3, "its P-code as VCDS's reading takes it, BCD; 0 with none in the table"),
        Field("fault_state", "rec", 1, 5, "the record's byte 1: bits 3-0 the kind, bit 6 present at the last test, bit 7 filed again"),
        Field("fault_obd", "rec", 2, 6, "its byte 2: the kinds a generic reader is shown; 0 while pending"),
        Field("fault_count", "rec", 7, 7, "its byte 7: how often it was filed, to 255")),
    6: (Field("evap_duty", "byte", 0xD3A5, 1, "the tank's venting valve (070.1)"),
        Field("evap_lambda", "byte", 0xD224, 2, "the lambda controller's move in the venting test (070.2), a signed byte"),
        Field("evap_flow", "word", 0xCD24, 3, "the venting's flow (070.3)"),
        Field("evap_state", "byte", 0xC126, 5, "the venting test's states (070.4 reads its bit 0)"),
        Field("ready", "byte", 0xC51D, 6, "readiness (100.1)"),
        Field("ready4", "byte", 0xC128, 7, "100.4's byte")),
    7: (Field("heat_front", "byte", 0xD158, 1, "the front probe's heater (041.1)"),
        Field("heat_front_on", "byte", 0xD280, 2, "its state: bit 0 is 041.2's and 030.1's"),
        Field("heat_rear", "byte", 0xD159, 3, "the rear probe's heater (041.3)"),
        Field("heat_rear_on", "byte", 0xD288, 4, "its state: bit 0 is 041.4's and 030.2's"),
        Field("since", "word", 0xCD2A, 5, "100.3's word"),
        Field("run_hi", "byte", RUN_TIME + 1, 7, "the ECU's running time: its high byte")),
}
#: The fault page's three parts, by bits 7-6 of its b2: a record comes in
#: three frames running, then the next one. b1 and b2 are every part's
#: (`LAYOUT2[5]`'s first two); part 0 is `LAYOUT2[5]`'s other fields. A
#: record's bytes 8 to 15 are what `0x033A0` stores when it files the
#: fault — bytes 12 to 15 again at every filing after the first, `FE`
#: until then (README, *What dates a fault*).
FAULT_PARTS = {
    0: LAYOUT2[5][2:],
    1: (Field("first_a", "rec", 8, 3, "the record's byte 8: the first cell its entry names (0x7838), at the first filing — the engine speed for most"),
        Field("first_b", "rec", 9, 4, "its byte 9: the second (0x7914) — the load or the coolant for most"),
        Field("first_time", "recw", 10, 5, "its bytes 10-11: the ECU's running time at the first filing"),
        Field("present", "rec", 4, 7, "its byte 4: how long the fault has been present, half seconds, to 255")),
    2: (Field("last_a", "rec", 12, 3, "the record's byte 12: the first cell at the last filing after the first; 0xFE with none"),
        Field("last_b", "rec", 13, 4, "its byte 13: the second"),
        Field("last_time", "recw", 14, 5, "its bytes 14-15: the running time at that filing; 0xFEFE with none"),
        Field("fault_entry", "rec", 0, 7, "its byte 0: the entry's number — which of the ECU's tests filed it, the row of the tables at 0x79EE, 0x7838 and 0x7914")),
}
NO_FAULT = 0xFF                   # b2 with no record
SIGNED_BYTES2 = {"rear_term", "evap_lambda"}
_WIDE = ("word", "regw", "code", "recw")


# --------------------------------------------------------------- the code

def _frame(a):
    """The frame itself, written into `a`: the object set up when the
    ECU's own set-up has cleared it, held, filled by `LAYOUT` and sent.
    Comes in with the burst counter in F6; uses F0, F1, F6 and F7."""

    def fill(f):
        if f.kind == "word":
            a.ld_mem(F6, f.addr)
            a.stb_mem(F6, DATA + f.at)
            a.stb_mem(F7, DATA + f.at + 1)
        elif f.kind == "byte":
            a.ldb_mem(F6, f.addr)
            a.stb_mem(F6, DATA + f.at)
        elif f.kind == "reg":
            a.stb_mem(f.addr, DATA + f.at)
        elif f.kind == "time":
            a.stb_mem(F0, DATA + f.at)
        else:                                # the status byte
            a.ldb_mem(F6, BATCH)
            a.orb(F6, CYL_REG)
            a.ldb_mem(F7, COUNTING)
            a.andb_imm(F7, 0x80)
            a.orb(F6, F7)
            a.ldb_mem(F7, BAND)
            a.jbc(F7, 0, "band")
            a.orb_imm(F6, 0x40)
            a.label("band")
            a.stb_mem(F6, DATA + f.at)

    a.ldb_mem(F7, CTL0)                  # the object valid? (the ECU's set-up clears 9-15)
    a.jbs(F7, 7, "ready")
    if CAN_ID & 7:
        raise ValueError("the identifier's low three bits are taken as 0")
    a.ldb_imm(F7, CAN_ID >> 3)
    a.stb_mem(F7, ARB)
    a.stb_mem(0x00, ARB + 1)
    a.stb_mem(0x00, ARB + 2)
    a.stb_mem(0x00, ARB + 3)
    a.ldb_imm(F7, 0x88)                  # eight bytes, sent, a standard identifier
    a.stb_mem(F7, CFG)
    a.ldb_imm(F7, 0x55)                  # control 1: nothing pending
    a.stb_mem(F7, CTL1)
    a.ldb_imm(F7, 0x95)                  # control 0: valid, no interrupt
    a.stb_mem(F7, CTL0)
    a.label("ready")
    a.ld_mem(F0, TIMER1)
    a.sub(F0, TICK)
    a.shr(F0, 6)                         # the request's time in the pass, 64 us a count
    a.ldb_imm(F7, 0xFB)                  # hold the object while it is filled
    a.stb_mem(F7, CTL1)
    a.stb_mem(F6, DATA)                  # b0: the burst counter
    a.jbc(F6, 1, "p01")
    a.sjmp("p23")
    a.label("p01")
    a.jbs(F6, 0, "p1")
    for f in LAYOUT[0]:
        fill(f)
    a.sjmp("send")
    a.label("p1")
    for f in LAYOUT[1]:
        fill(f)
    a.sjmp("send")
    a.label("p23")
    if LAYOUT[2][-1][:4] != LAYOUT[3][-1][:4]:
        raise ValueError("pages 2 and 3 must end in the same field")
    a.jbs(F6, 0, "p3")
    for f in LAYOUT[2][:-1]:
        fill(f)
    a.sjmp("tail")
    a.label("p3")
    for f in LAYOUT[3][:-1]:
        fill(f)
    a.label("tail")
    fill(LAYOUT[2][-1])
    a.label("send")
    a.ldb_imm(F6, 0xE6)                  # send: TxRqst and NewDat set, the hold released
    a.stb_mem(F6, CTL1)


def _frame2(a):
    """The second frame, 0x6B1, written into `a`: object 11 set up when
    the ECU's own set-up has cleared it, held, filled by `LAYOUT2` and
    sent. Entered where 0x6B0 has just been asked for, and takes its b0
    from that frame; uses F0, F1, F6 and F7."""

    def fill(f):
        at = DATA2 + f.at
        if _TEL4 and f.name == "spark":  # as VCDS's handler (`SPARK_AS`)
            a.ldbze(F0, f.addr)          # the ignition byte (F1 goes to 0: scratch here)
            a.jbc(*TIMED, "angle")       # a spark by angle: that byte
            a.ldb_mem(F0, IDLE_SPARK)    # a spark by time: the angle it comes to
            a.label("angle")
            a.stb_mem(F0, at)
        elif f.kind == "word":
            a.ld_mem(F0, f.addr)
            a.stb_mem(F0, at)
            a.stb_mem(F1, at + 1)
        elif f.kind == "byte":
            a.ldb_mem(F0, f.addr)
            a.stb_mem(F0, at)
        elif f.kind == "reg":
            a.stb_mem(f.addr, at)
        elif f.kind == "regw":
            a.stb_mem(f.addr, at)
            a.stb_mem(f.addr + 1, at + 1)
        elif f.kind == "shr3":
            a.ld_mem(F0, f.addr)
            a.shr(F0, 3)
            a.stb_mem(F0, at)
        elif f.kind == "spare":
            a.stb_mem(0x00, at)
        else:
            raise ValueError(f"{f.name}: the fault page is not filled field by field")

    def page(n):
        for f in LAYOUT2[n]:
            fill(f)
        a.sjmp("send")

    if LAYOUT2[0] is not LAYOUT2[4]:
        raise ValueError("pages 0 and 4 are one page")
    a.ldb_mem(F7, CTL0_2)                # the object valid?
    a.jbs(F7, 7, "ready")
    a.ldb_imm(F7, CAN_ID2 >> 3)
    a.stb_mem(F7, ARB_2)
    a.ldb_imm(F7, (CAN_ID2 & 7) << 5)
    a.stb_mem(F7, ARB_2 + 1)
    a.stb_mem(0x00, ARB_2 + 2)
    a.stb_mem(0x00, ARB_2 + 3)
    a.ldb_imm(F7, 0x88)                  # eight bytes, sent, a standard identifier
    a.stb_mem(F7, CFG_2)
    a.ldb_imm(F7, 0x55)                  # control 1: nothing pending
    a.stb_mem(F7, CTL1_2)
    a.ldb_imm(F7, 0x95)                  # control 0: valid, no interrupt
    a.stb_mem(F7, CTL0_2)
    a.label("ready")
    a.ldb_imm(F7, 0xFB)                  # hold the object while it is filled
    a.stb_mem(F7, CTL1_2)
    a.ldb_mem(F6, DATA)                  # b0 of the 0x6B0 just asked for
    a.stb_mem(F6, DATA2)
    a.jbc(F6, 2, "low")
    a.sjmp("high")
    a.label("low")
    a.jbc(F6, 1, "p01")
    a.sjmp("p23")
    a.label("p01")
    a.jbs(F6, 0, "p1")
    a.label("fast")
    page(0)
    a.label("p1")
    page(1)
    a.label("p23")
    a.jbs(F6, 0, "p3")
    page(2)
    a.label("p3")
    page(3)
    a.label("high")
    a.jbs(F6, 1, "p67")
    a.jbc(F6, 0, "p4")
    a.sjmp("p5")
    a.label("p4")
    a.sjmp("fast")
    a.label("p67")
    a.jbs(F6, 0, "p7")
    page(6)
    a.label("p7")
    page(7)
    # ---- page 5: the fault memory, a record in three frames running
    a.label("p5")
    a.ld_mem(F6, FAULTS_END)             # behind the last record
    a.sub_imm(F6, FAULTS)
    a.jnc("none")                        # below the list: as the ECU's own readers, nothing
    a.cmp_imm(F6, FAULTS_END - FAULTS)
    a.jh("none")                         # beyond its room
    a.shr(F6, 4)                         # how many records
    a.jne("some")
    a.label("none")
    a.stb_mem(0x00, DATA2 + 1)
    a.stb_mem(0x02, DATA2 + 2)           # register 02 reads all ones: no record
    a.ldb_mem(F0, CLEARED)               # clearings over CAN since the ignition came on
    a.stb_mem(F0, DATA2 + 3)
    for at in range(4, 8):
        a.stb_mem(0x00, DATA2 + at)
    a.sjmp("send")
    a.label("some")
    a.stb_mem(F6, DATA2 + 1)
    a.ldb_mem(F0, SHOWN)                 # b2 of the fault page sent last
    a.add_imm(F0, 0x40)                  # the same record's next part (F1 is scratch)
    a.cmpb_imm(F0, 0xC0)
    a.jnc("part")                        # a borrow: one of its three
    a.andb_imm(F0, 0x3F)
    a.incb(F0)                           # the next record, from its first part
    a.label("part")
    a.clrb(F1)
    a.orb(F1, F0)
    a.andb_imm(F1, 0x3F)                 # which record
    a.cmpb(F1, F6)
    a.jnc("inside")                      # a borrow: still inside the list
    a.clrb(F0)
    a.label("inside")
    a.stb_mem(F0, SHOWN)
    a.stb_mem(F0, DATA2 + 2)
    a.ldbze(F6, F0)
    a.shl(F6, 4)
    a.andb_imm(F7, 0x03)                 # the record's place in the list, the part's bits off
    a.jbs(F0, 6, "first")
    a.jbc(F0, 7, "record")
    for name, part in (("last", 2), ("first", 1)):
        a.label(name)                    # what a filing stored: two cells, the time
        for f in FAULT_PARTS[part]:
            for k in range(2 if f.kind == "recw" else 1):
                a.ldb_idx(F0, FAULTS + f.addr + k, F6)
                a.stb_mem(F0, DATA2 + f.at + k)
        a.sjmp("send")
    a.label("record")                    # the record: its bytes 2, 7 and 1
    for f in FAULT_PARTS[0][1:]:
        if f.name != "fault_state":
            a.ldb_idx(F0, FAULTS + f.addr, F6)
            a.stb_mem(F0, DATA2 + f.at)
    a.ldb_idx(F1, FAULTS + 1, F6)        # the kind's bits and the states
    a.stb_mem(F1, DATA2 + 5)
    a.ldb_idx(F0, FAULTS, F6)            # the entry's number
    a.stb_mem(0x00, DATA2 + 3)           # no code unless the table has one
    a.stb_mem(0x00, DATA2 + 4)
    a.cmpb_imm(F0, CODES_N)
    a.jc("send")                         # no borrow: beyond the table
    a.andb_imm(F1, 0x0F)
    a.je("send")                         # no kind
    a.mulub_imm(F6, F0, 5)               # the entry's five bytes, as 0x2C22C
    a.ldb_idx(F0, CODES, F6)
    a.stb_mem(F0, DATA2 + 3)             # the code's high byte
    a.add_imm(F6, 5)
    a.label("kind")
    a.dec(F6)                            # bit 0 the entry's byte 4, bit 1 its 3, ...
    a.shrb(F1, 1)
    a.jnc("kind")
    a.ldb_idx(F0, CODES, F6)
    a.stb_mem(F0, DATA2 + 4)             # its low byte, the lowest kind's
    a.label("send")
    a.ldb_imm(F6, 0xE6)                  # send: TxRqst and NewDat set, the hold released
    a.stb_mem(F6, CTL1_2)


def _clear(a):
    """The clearing over CAN, written into `a` — the loop before the
    start alone (the ignition on, the engine not turning), entered
    behind the second frame's code. Message object 12 is set up to
    receive `CLEAR_ID` the way the ECU's set-up makes its own receive
    objects (table 0x06A0: control 0 `95`, control 1 `55`, configuration
    `80`); a frame is taken as the ECU's own receiving takes one
    (0x15CB8: NewDat in control 1, `55` written back, control 1 read
    again), and **on the eight bytes of `CLEAR_KEY` the generic OBD
    reader's own clearing runs, instruction for instruction (0x15367)**.
    `CLEARED` counts the clearings run. Uses F0 and F7 beside what the
    ECU's routines use. **Inside `with tel5():`** a frame whose b0 is
    not the key's goes on to the selection of the four idle bytes
    (`_fuel`, written behind this code), and every way out but the
    clearing's own goes through that code's status before the ECU's
    routine; nothing of the clearing itself changes."""
    a.ldb_mem(F7, CTL0_3)                # object 12 valid? (the ECU's set-up clears 9-15)
    a.jbs(F7, 7, "listening")
    if CLEAR_ID & 7:
        raise ValueError("the identifier's low three bits are taken as 0")
    a.ldb_imm(F7, CLEAR_ID >> 3)
    a.stb_mem(F7, ARB_3)
    a.stb_mem(0x00, ARB_3 + 1)
    a.stb_mem(0x00, ARB_3 + 2)
    a.stb_mem(0x00, ARB_3 + 3)
    a.ldb_imm(F7, 0x80)                  # eight bytes, received, a standard identifier
    a.stb_mem(F7, CFG_3)
    a.stb_mem(0x00, CLEARED)             # no clearing run yet
    a.ldb_imm(F7, 0x55)                  # control 1: nothing new
    a.stb_mem(F7, CTL1_3)
    a.ldb_imm(F7, 0x95)                  # control 0: valid, no interrupt
    a.stb_mem(F7, CTL0_3)
    a.label("out")
    if _TEL5:
        a.jump("fuel")                   # the selection's status, then the ECU's routine
        a.label("other")
        a.jump("request")                # b0 not the key's: perhaps a selection
    elif _TEL6:
        a.jump("sel")                    # bank 8's burst, then the ECU's routine
        a.label("other")
        a.jump("taken")                  # b0 not the key's: bank 8 judges it
    else:
        a.ljmp(IDLE)
    a.label("listening")
    a.ldb_mem(F7, CTL1_3)
    a.jbc(F7, 1, "out")                  # NewDat clear: no frame came
    a.ldb_imm(F7, 0x55)                  # taken, as the ECU's own receiving does
    a.stb_mem(F7, CTL1_3)
    for k, b in enumerate(CLEAR_KEY):
        a.ldb_mem(F7, DATA3 + k)
        a.cmpb_imm(F7, b)
        a.jne("other" if (_TEL5 or _TEL6) and k == 0 else "out")
    a.ldb_mem(F7, CTL1_3)
    a.jbs(F7, 1, "out")                  # another came while this one was read: the next pass
    a.stb_mem(0x00, DATA3)               # the key is used up
    a.ld_imm(F0, FAULTS)                 # the generic reader's own clearing, 0x15367
    a.st_mem(F0, FAULTS_END)
    for routine in CLEAR_CALLS:
        a.lcall(routine)
    a.ldb_mem(F0, CLEARED)               # one more clearing run
    a.incb(F0)
    a.stb_mem(F0, CLEARED)
    a.ljmp(IDLE)
    if _TEL5:
        _fuel(a)
    if _TEL6:
        _late(a)


def _late(a):
    """`...-tel6`'s part in bank 5, behind the clearing: (1) `taken` and
    `sel`, the clearing's two ways out — **the chain**, run once a burst
    right behind the pair — call bank 8 through `TRAMP` with `FRAME` 1 (a
    frame whose b0 is not 'C' was taken) or 0; (2) `late`, where patch A
    leaves for the ECU's routine whenever it sends nothing (`build()`
    inside `with tel6():`), at every turn of the wait.

    **The status before the start goes out once for each time it is
    due** (`PENDING`), and it is due when bank 8 says so (the boot, a
    request, the lock) and **every 16th burst**: the chain of the burst
    before `PRE_STEP`'s sets it. It is sent from `late` in the status's
    own window, `LATE_FROM` to `LATE_TO` counts of 256 us after the send
    routine's call — ahead of the pair, which goes at `SEND_AFTER` —
    when the wait is turning then; **and where a burst's window never
    came, by that burst's chain, right behind the pair**: whether the
    loop's own work leaves the wait that window is not known from the
    image, and the status may not hang on it. The chain looks before it
    calls bank 8, so what bank 8 sets there waits for the next burst's
    window. Nothing is kept from one status to the next but `PENDING`.

    *Release 1 (written 20/12/2026) kept the burst of the status sent
    last (`E8AC`) and sent the 16th burst's only when the burst differed
    from it: after the first one on burst 0 it never did again, and the
    car's status came twice after the key and then not at all (README,
    *Release 1: two statuses after the key*).*

    At the first call after a reset object 13 is not valid, and bank 8
    reads the records before anything else runs. Uses F0, F1, F6 and F7,
    as the wait lets them."""
    a.label("taken")
    a.ldb_imm(F7, 1)
    a.sjmp("call")
    a.label("sel")
    a.clrb(F7)
    a.label("call")
    a.stb_mem(F7, FRAME)
    a.ldb_mem(F7, CTL0_4)                # object 13 valid?
    a.jbc(F7, 7, "bank8")                # not since the reset: bank 8 sets it up
    a.ldb_mem(F7, PENDING)
    a.cmpb_imm(F7, 0)
    a.je("turn")
    a.stb_mem(0x00, PENDING)             # due, and this burst's window never came:
    a.ldb_imm(F7, 0xE6)                  # behind the pair. TxRqst and NewDat set
    a.stb_mem(F7, CTL1_4)
    a.label("turn")
    a.ldb_mem(F7, BURST)
    a.andb_imm(F7, 0x0F)
    a.cmpb_imm(F7, (PRE_STEP - 1) & 0x0F)
    a.jne("bank8")
    a.ldb_imm(F7, 1)                     # every 16th burst: due on the next
    a.stb_mem(F7, PENDING)
    a.label("bank8")
    a.lcall(m96dis.logical(TRAMP))
    a.ljmp(IDLE)
    a.label("late")
    a.ldb_mem(F7, CTL0_4)                # object 13 valid?
    a.jbs(F7, 7, "ready")
    a.stb_mem(0x00, FRAME)               # not since the reset: the boot, at once
    a.lcall(m96dis.logical(TRAMP))
    a.label("ready")
    a.ldb_mem(F7, PENDING)
    a.cmpb_imm(F7, 0)
    a.je("idle")                         # nothing due
    a.ld_mem(F0, TIMER1)                 # F1 is its high byte
    a.subb_mem(F1, STAMP)                # counts of 256 us since the send routine's call
    a.cmpb_imm(F1, LATE_FROM)
    a.jnc("idle")                        # a borrow: too soon behind the ECU's own four
    a.cmpb_imm(F1, LATE_TO)
    a.jc("idle")                         # no borrow: the pair is out; the next burst's
    a.stb_mem(0x00, PENDING)
    a.ldb_imm(F7, 0xE6)                  # send: TxRqst and NewDat set
    a.stb_mem(F7, CTL1_4)
    a.label("idle")
    a.ljmp(IDLE)


def _fuel(a):
    """The selection of the four idle bytes, written into `a` behind the
    clearing (`with tel5():`; README, *The idle's four bytes chosen over
    CAN*) — the loop before the start alone, which only a reset returns
    to: **once the crank turns nothing here runs again**, and a request
    is never looked at with the engine running.

    Every burst (`fuel`): message object 13 set up to send `CAN_ID3`
    when the ECU's set-up has cleared it — at every reset — and then its
    data bytes, which are the state, given the image's own four bytes
    (each map's row of 1,000 rpm, through the four addresses at
    `CYL_PTRS`), not active, both request numbers 0; the status sent
    every 16th burst (160 ms).

    A request (`request`, from the clearing once it has taken a frame
    whose b0 is not 'C'): b0 `FUEL_KEY`, b1 the operation, b2-b5 four
    bytes in the firing order, b6 its number, b7 not read. b2-b6 are
    copied first, and the frame is dropped if another came meanwhile (as
    the clearing does); then, with the status held: number 0 refused,
    the number accepted last taken again changes nothing; `FUEL_SET`
    takes the four bytes only if every one is `FUEL_LOW` to `FUEL_HIGH`,
    else none (refused), and marks them active; `FUEL_RESTORE` gives the
    image's own four back, not active; anything else refused. The status
    goes out at once. Uses F0, F1, F6 and F7, as the wait lets them."""
    a.label("fuel")
    a.ldb_mem(F7, CTL0_4)                # object 13 valid? (the ECU's set-up clears 9-15)
    a.jbs(F7, 7, "status")
    a.ldb_imm(F7, CAN_ID3 >> 3)
    a.stb_mem(F7, ARB_4)
    a.ldb_imm(F7, (CAN_ID3 & 7) << 5)
    a.stb_mem(F7, ARB_4 + 1)
    a.stb_mem(0x00, ARB_4 + 2)
    a.stb_mem(0x00, ARB_4 + 3)
    a.ldb_imm(F7, 0x88)                  # eight bytes, sent, a standard identifier
    a.stb_mem(F7, CFG_4)
    a.ldb_imm(F7, 0x55)                  # control 1: nothing pending
    a.stb_mem(F7, CTL1_4)
    a.call("image")                      # the image's own four, not active
    a.stb_mem(0x00, ST_TAKEN)
    a.stb_mem(0x00, ST_ACCEPTED)
    a.ldb_imm(F7, 0x95)                  # control 0: valid, no interrupt
    a.stb_mem(F7, CTL0_4)
    a.label("status")
    a.ldb_mem(F7, BURST)
    a.andb_imm(F7, 0x0F)
    a.jne("leave")                       # the status every 16th burst
    a.label("send")
    a.ldb_imm(F7, 0xE6)                  # send: TxRqst and NewDat set, the hold released
    a.stb_mem(F7, CTL1_4)
    a.label("leave")
    a.ljmp(IDLE)
    # ---- a request
    a.label("request")
    a.ldb_mem(F7, DATA3)
    a.cmpb_imm(F7, FUEL_KEY)
    a.jne("status")                      # neither key: dropped, as before
    a.ldb_mem(F6, DATA3 + 1)             # the operation
    a.ldbze_imm(F0, 5)
    a.label("copy")                      # b6 to b2 copied before anything is judged
    a.ldb_idx(F7, DATA3 + 1, F0)
    a.stb_idx(F7, STAGE - 1, F0)
    a.djnz(F0, "copy")
    a.ldb_mem(F7, CTL1_3)
    a.jbs(F7, 1, "status")               # another came while this one was read: the next pass
    a.ldb_imm(F7, 0xFB)                  # the status held while it changes
    a.stb_mem(F7, CTL1_4)
    a.ldb_mem(F7, STAGE + 4)             # b6: the request's number
    a.stb_mem(F7, ST_TAKEN)
    a.cmpb(F7, 0x00)
    a.je("refuse")                       # 0 is no number
    a.cmpb_mem(F7, ST_ACCEPTED)
    a.je("send")                         # the one accepted last, again: nothing changes
    a.cmpb_imm(F6, FUEL_RESTORE)
    a.je("restore")
    a.cmpb_imm(F6, FUEL_SET)
    a.jne("refuse")
    a.ldbze_imm(F0, 4)
    a.label("range")
    a.ldb_idx(F7, STAGE - 1, F0)
    a.cmpb_imm(F7, FUEL_LOW)
    a.jnc("refuse")                      # a borrow: below the range
    a.cmpb_imm(F7, FUEL_HIGH + 1)
    a.jc("refuse")                       # no borrow: above it
    a.djnz(F0, "range")
    a.ldbze_imm(F0, 4)
    a.label("take")
    a.ldb_idx(F7, STAGE - 1, F0)
    a.stb_idx(F7, ST_BYTES - 1, F0)
    a.djnz(F0, "take")
    a.ldb_imm(F7, STATUS | ACTIVE)
    a.stb_mem(F7, ST_FLAGS)
    a.call("sum")
    a.sjmp("accepted")
    a.label("restore")
    a.call("image")
    a.label("accepted")
    a.ldb_mem(F7, STAGE + 4)
    a.stb_mem(F7, ST_ACCEPTED)
    a.sjmp("send")
    a.label("refuse")
    a.ldb_mem(F7, ST_FLAGS)
    a.orb_imm(F7, REJECTED)
    a.stb_mem(F7, ST_FLAGS)
    a.sjmp("send")
    # ---- the image's own four bytes, not active; then the sum
    a.label("image")
    a.ldbze_imm(F0, 4)
    a.label("map")
    a.ldbze(F6, F0)
    a.add(F6, F6)
    a.ld_idx(F6, CYL_PTRS - 2, F6)       # the map of the cylinder in place F0 - 1
    a.ldb_short(F7, MAP_IDLE, F6)        # its row of 1,000 rpm
    a.stb_idx(F7, ST_BYTES - 1, F0)
    a.djnz(F0, "map")
    a.ldb_imm(F7, STATUS)
    a.stb_mem(F7, ST_FLAGS)
    a.label("sum")
    a.ldb_imm(F7, 0xFF)
    for i in range(4):
        a.subb_mem(F7, ST_BYTES + i)
    a.stb_mem(F7, ST_SUM)
    a.ret()


def build_wrap():
    """`...-tel5`'s part in bank 7: (the assembler, its bytes), for
    erased flash at `WRAP`, called by the per-cylinder loop in place of
    the map lookup (`CYL_CALL`), with `1A` and `INDEX` as the loop gives
    them. **While object 13's state holds an accepted request** (b0
    `STATUS | ACTIVE`, the rejected bit aside; the sum's complement
    right; the cylinder's byte in range) the cylinder's map is read as if
    its rows of 800 and 1,000 rpm held that byte: the byte itself to
    1,000 rpm, between it and the row of 1,480 rpm from the table at
    `ROWS` (`rows_table`) to 1,480, every division the lookup's own; from
    1,480 rpm, and whenever the state is not an accepted request, the
    ECU's lookup on the map itself. Uses F0 and F1 (free there: README,
    *A factor for each cylinder*) and the lookup's own registers.

    **Inside `with tel6():`** the state is a format 6 status: the
    cylinder's byte is read while b0, its lock and refused bits aside, is
    TEMP or SAVED (`STATUS6 | SRC_TEMP`, `| SRC_SAVED`); IMAGE and
    FALLBACK read the map as it stands. No sum: b7 is a CRC the wrapper
    does not reckon (the status's bytes change before the start alone,
    and the lock bit, which it masks, once at the start)."""
    a = Asm(m96dis.logical(WRAP))
    e2, e4, e6 = 0xE2, 0xE4, 0xE6
    a.ldb_mem(F1, ST_FLAGS)
    if _TEL6:
        a.andb_imm(F1, 0xFF ^ (LOCKED | REJECTED))
        a.cmpb_imm(F1, STATUS6 | SRC_TEMP)
        a.je("take")
        a.cmpb_imm(F1, STATUS6 | SRC_SAVED)
        a.jne("image")                   # IMAGE, FALLBACK, nothing: the map as it stands
        a.label("take")
    else:
        a.andb_imm(F1, 0xFF ^ REJECTED)
        a.cmpb_imm(F1, STATUS | ACTIVE)
        a.jne("image")                   # no request accepted: the map as it stands
        a.ldb_mem(F1, ST_SUM)
        for i in range(4):
            a.addb_mem(F1, ST_BYTES + i)
        a.cmpb_imm(F1, 0xFF)
        a.jne("image")                   # the four and their sum disagree
    a.ldb_idx(F1, ST_BYTES, INDEX)       # this cylinder's byte
    a.cmpb_imm(F1, FUEL_LOW)
    a.jnc("image")
    a.cmpb_imm(F1, FUEL_HIGH + 1)
    a.jc("image")
    a.ldb(F0, X_REG)                     # the engine speed, read once
    a.cmpb_imm(F0, ROW_X)
    a.jc("image")                        # from 1,480 rpm: the map as it stands
    a.cmpb_imm(F0, IDLE_TOP + 1)
    a.jc("between")
    a.ldb(R1D, F1)                       # to 1,000 rpm: the byte itself
    a.ret()
    a.label("image")
    a.ljmp(LOOKUP)
    a.label("between")                   # 1,040 to 1,440 rpm
    a.ld_imm(0xE0, ROWS)                 # the row of 1,480 rpm, by the lookup:
    a.ld_imm(R1A, 0xE0)                  # its slot the register E0 itself
    a.lcall(LOOKUP)                      # 1C: that row at the load, in 256ths
    a.ldb(e2 + 1, F1)
    a.clrb(e2)                           # E2: the byte in 256ths, the row of 1,000 rpm's
    a.ldbze(e4, F0)
    a.sub_imm(e4, IDLE_TOP)              # how far above 1,000 rpm
    a.ld_imm(e6, ROW_X - IDLE_TOP)       # of the gap to 1,480
    a.sub(R1C, e2)
    a.jnc("down")                        # a borrow: the row of 1,480 lower
    a.mulu(R1C, e4)
    a.divu(R1C, e6)
    a.add(R1C, e2)
    a.ret()
    a.label("down")
    a.neg(R1C)
    a.mulu(R1C, e4)
    a.divu(R1C, e6)
    a.sub3(R1C, e2, R1C)
    a.ret()
    return a, a.finish()


def wrap_call():
    """(the per-cylinder loop's three bytes at `CYL_CALL`, the call of
    `build_wrap()`'s code)."""
    d = (m96dis.logical(WRAP) - (m96dis.logical(CYL_CALL) + 3)) & 0xFFFF
    old = (LOOKUP - (m96dis.logical(CYL_CALL) + 3)) & 0xFFFF
    return (bytes((0xEF, old & 0xFF, old >> 8)), bytes((0xEF, d & 0xFF, d >> 8)))


def rows_table(y_axis, rows1480):
    """The 48 bytes at `ROWS`: a table the ECU's lookup reads with
    `INDEX` for its rows (0 to 3, each a point: 1, 1, 1, 253) and the
    maps' own load axis (`y_axis`: its register, its count and its
    steps, the maps' bytes 8 to 17), its cells the four maps' rows of
    1,480 rpm in the firing order."""
    y_axis = bytes(y_axis)
    if len(y_axis) != 10 or y_axis[0] != Y_REG or y_axis[1] != 8:
        raise ValueError("not the maps' load axis (A6, eight points)")
    if len(rows1480) != 4 or any(len(r) != 8 for r in rows1480):
        raise ValueError("four rows of eight cells")
    out = bytes((INDEX, 4, 1, 1, 1, 253)) + y_axis + bytes(v for r in rows1480 for v in r)
    if len(out) != ROWS_SIZE:
        raise ValueError("the table is 48 bytes")
    return out


def crc8(data, crc=0):
    """CRC-8/SMBUS: polynomial 0x07, `crc` the initial value (0), no
    reflection, no final exclusive or; b"123456789" gives 0xF4. The
    status's b7 over b0-b6, a request's b7 over its b0-b6, a record's
    last byte over its first nine."""
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) ^ 0x07) & 0xFF if crc & 0x80 else (crc << 1) & 0xFF
    return crc


def build_tramp():
    """`...-tel6`'s call into bank 8, for erased flash in the common area
    at `TRAMP`: (the assembler, its bytes). The ECU's own trampolines'
    shape (0x066E6, 0x022FE): the latch read back and kept on the stack,
    bank 8 named, the call, the latch put back. Called from bank 5 with
    `FRAME` set; uses F6 alone, kept."""
    a = Asm(m96dis.logical(TRAMP))
    a.ldb_mem(F6, LATCH + 1)
    a.push(F6)
    a.andb_imm(F6, 0xF0)
    a.orb_imm(F6, SEL >> 14)
    a.stb_mem(F6, LATCH)
    a.lcall(m96dis.logical(SEL))
    a.pop(F6)
    a.stb_mem(F6, LATCH)
    a.ret()
    return a, a.finish()


def build_sel():
    """`...-tel6`'s part in bank 8: (the assembler, its bytes), for erased
    flash at `SEL`. Two ways in:

    `sel`, from bank 5 through `TRAMP` once a burst before the start (and
    at the first wait after a reset), `FRAME` 1 when a frame on
    `CLEAR_ID` whose b0 is not 'C' was taken. **The boot**, when object 13
    is not valid (every reset): object 13 set up to send `CAN_ID3`, the
    records read (`eval`), the status made from them (`apply`) — IMAGE,
    SAVED with the record's four, or FALLBACK with the image's own —
    the release from `TEL6_DATA`, the number 0, the lock, the CRC, sent
    once (`PENDING`). **Every burst**: the mark of a crank that has
    turned (`MARK`, cleared after `QUIET` bursts of a still crank; held
    through a reset the ECU logged itself), the lock bit as it stands
    (`locked`), and a request: its eight bytes copied (`REQ`), dropped
    if another came meanwhile, if its CRC is not whole or its number is 0;
    the number processed last again: the status again; else judged with
    the status held — refused while locked, refused unless SET or SAVE
    four in range (each `FUEL_LOW` to `FUEL_HIGH`, together `SUM_LOW` to
    `SUM_HIGH`) or RESTORE with four noughts; SAVE and RESTORE only once
    the record is written and read back (`commit`). The status goes out
    from bank 5's window (`_late`).

    `run`, from the dispatcher's jump into bank 8 (`HOOK_RUN`) once a
    pass of the running engine: object 13 set up again after the ECU's
    own set-up has cleared it, if its data are a whole format 6 status;
    the lock bit set once; `MARK` kept; the status sent on the `RUN_STEP`
    burst of every 16; then bank 8's own first instruction.

    Uses F0-F7, F2 and F4 kept on the stack (F6 by the trampoline or `run`
    itself); the records in `KAM`, object 15's RAM (`EV`, `REQ`), object
    10's (`OURS` ...)."""
    a = Asm(m96dis.logical(SEL))
    a.label("sel")
    a.push(F2)
    a.push(F4)
    a.ldb_mem(F7, CTL0_4)                # object 13 valid? (the ECU's set-up clears 9-15)
    a.jbc(F7, 7, "boot")
    a.jump("every")
    # ---- the boot
    a.label("boot")
    _obj13(a)
    a.call("eval")                       # F6 the source, F0 the newest record
    a.stb_mem(0x00, OURS)
    a.ldb_mem(F7, EV)
    a.jbs(F7, 7, "theirs")               # something foreign in the window: never written
    a.ldb_imm(F7, OURS_KEY)
    a.stb_mem(F7, OURS)
    a.label("theirs")
    a.call("apply")
    a.ldb_mem(F7, TEL6_DATA + 2)
    a.stb_mem(F7, ST_RELEASE)
    a.stb_mem(0x00, ST_NUMBER)
    a.stb_mem(0x00, QUIETS)
    a.ldb_mem(F7, OURS)                  # a reset the ECU logged itself at this boot
    a.cmpb_imm(F7, OURS_KEY)             # (0x0C1C4): the lock held through it
    a.jne("counted")
    a.ldb_mem(F7, RESET_RUNS)
    a.cmpb_imm(F7, 0)
    a.jne("counted")
    a.ld_mem(F2, RESET_AT)
    a.cmp_imm(F2, RESET_RING[0])
    a.jnc("counted")                     # a borrow: no pointer into the ring
    a.cmp_imm(F2, RESET_RING[1] + 1)
    a.jc("counted")
    a.ldb_short(F7, 0, F2)
    a.cmpb_imm(F7, RESET_PLAIN)
    a.je("counted")
    a.ldb_imm(F7, HELD)
    a.stb_mem(F7, QUIETS)
    a.ldb_imm(F7, RUN)
    a.stb_mem(F7, MARK)
    a.label("counted")
    a.call("locked")
    a.ldb_mem(F7, ST_FLAGS)
    a.orb(F7, F6)
    a.stb_mem(F7, ST_FLAGS)
    a.call("seal")
    a.ldb_imm(F7, 1)
    a.stb_mem(F7, PENDING)
    a.ldb_imm(F7, 0x95)                  # control 0: valid, no interrupt
    a.stb_mem(F7, CTL0_4)
    # ---- every burst: the mark
    a.label("every")
    a.ldb_mem(F7, OURS)
    a.cmpb_imm(F7, OURS_KEY)
    a.jne("lock")
    a.jbc(CRANK[0], CRANK[1], "still")
    a.ldb_imm(F7, RUN)                   # the crank turns
    a.stb_mem(F7, MARK)
    a.ldb_mem(F7, QUIETS)
    a.cmpb_imm(F7, HELD)
    a.je("lock")
    a.stb_mem(0x00, QUIETS)
    a.sjmp("lock")
    a.label("still")
    a.ldb_mem(F7, MARK)
    a.cmpb_imm(F7, RUN)
    a.jne("lock")
    a.ldb_mem(F7, QUIETS)
    a.cmpb_imm(F7, HELD)
    a.je("lock")
    a.incb(F7)
    a.stb_mem(F7, QUIETS)
    a.cmpb_imm(F7, QUIET)
    a.jnc("lock")                        # a borrow: not yet
    a.stb_mem(0x00, MARK)                # still long enough: a start of its own
    # ---- the lock bit as it stands
    a.label("lock")
    a.call("locked")
    a.ldb_mem(F7, ST_FLAGS)
    a.andb_imm(F7, 0xFF ^ LOCKED)
    a.orb(F7, F6)
    a.cmpb_mem(F7, ST_FLAGS)
    a.je("request")
    a.ldb_imm(F6, 0xFB)                  # the status held while it changes
    a.stb_mem(F6, CTL1_4)
    a.stb_mem(F7, ST_FLAGS)
    a.call("seal")
    a.call("release")
    a.sjmp("request")
    a.label("again")                     # processed already: the status again
    a.ldb_imm(F7, 1)
    a.stb_mem(F7, PENDING)
    a.label("drop")
    a.jump("leave")
    # ---- a request
    a.label("request")
    a.ldb_mem(F7, FRAME)
    a.cmpb_imm(F7, 0)
    a.je("drop")
    a.ldb_mem(F7, DATA3)
    a.cmpb_imm(F7, FUEL_KEY)
    a.jne("drop")                        # neither key: dropped, as before
    a.ldbze_imm(F0, 8)
    a.label("copy")                      # all eight copied before anything is judged
    a.ldb_idx(F7, DATA3 - 1, F0)
    a.stb_idx(F7, REQ - 1, F0)
    a.djnz(F0, "copy")
    a.ldb_mem(F7, CTL1_3)
    a.jbs(F7, 1, "drop")                 # another came while this one was read: the next pass
    a.ld_imm(F2, REQ)
    a.ldb_imm(F4, 7)
    a.call("crc")
    a.cmpb_mem(F5, REQ + 7)
    a.jne("drop")                        # not whole: dropped, nothing answered
    a.ldb_mem(F7, REQ + 6)
    a.cmpb_imm(F7, 0)
    a.je("drop")                         # 0 is no number
    a.cmpb_mem(F7, ST_NUMBER)
    a.je("again")
    a.ldb_imm(F6, 0xFB)                  # the status held while it is judged
    a.stb_mem(F6, CTL1_4)
    a.stb_mem(F7, ST_NUMBER)
    a.call("locked")
    a.cmpb_imm(F6, 0)
    a.jne("refuse")
    a.ldb_mem(F7, REQ + 1)
    a.cmpb_imm(F7, OP_SET)
    a.je("set")
    a.cmpb_imm(F7, OP_SAVE)
    a.je("save")
    a.cmpb_imm(F7, OP_RESTORE)
    a.jne("refuse")
    a.ldb_mem(F7, REQ + 2)               # RESTORE: four noughts
    for k in (3, 4, 5):
        a.orb_mem(F7, REQ + k)
    a.jne("refuse")
    a.call("commit")
    a.cmpb_imm(F5, 0)
    a.jne("refuse")
    a.ldb_imm(F6, SRC_IMAGE)
    a.call("apply")
    a.sjmp("judged")
    a.label("save")
    a.ld_imm(F2, REQ + 2)
    a.call("check")
    a.cmpb_imm(F5, 0)
    a.jne("refuse")
    a.call("commit")
    a.cmpb_imm(F5, 0)
    a.jne("refuse")
    a.ldb_imm(F6, SRC_SAVED)             # the four the record holds, as read back
    a.call("apply")
    a.sjmp("judged")
    a.label("set")
    a.ld_imm(F2, REQ + 2)
    a.call("check")
    a.cmpb_imm(F5, 0)
    a.jne("refuse")
    a.ldbze_imm(F0, 4)
    a.label("take")
    a.ldb_idx(F7, REQ + 1, F0)
    a.stb_idx(F7, ST_BYTES - 1, F0)
    a.djnz(F0, "take")
    a.ldb_imm(F7, STATUS6 | SRC_TEMP)
    a.stb_mem(F7, ST_FLAGS)
    a.sjmp("judged")
    a.label("refuse")
    a.ldb_mem(F7, ST_FLAGS)
    a.orb_imm(F7, REJECTED)
    a.stb_mem(F7, ST_FLAGS)
    a.label("judged")
    a.call("locked")
    a.ldb_mem(F7, ST_FLAGS)
    a.andb_imm(F7, 0xFF ^ LOCKED)
    a.orb(F7, F6)
    a.stb_mem(F7, ST_FLAGS)
    a.call("seal")
    a.call("release")
    a.label("leave")
    a.pop(F4)
    a.pop(F2)
    a.ret()
    # ---- the running engine, once a pass
    a.label("run")
    a.push(F6)
    a.ldb_mem(F7, CTL0_4)
    a.jbs(F7, 7, "r_valid")
    a.ldb_mem(F7, ST_FLAGS)              # cleared by the ECU's set-up (a bus-off), or
    a.andb_imm(F7, 0xF0)                 # never set up since the reset: taken back only
    a.cmpb_imm(F7, STATUS6)              # if its data are a whole format 6 status
    a.jne("r_quit")
    a.push(F2)
    a.push(F4)
    a.call("seal_ok")
    a.pop(F4)
    a.pop(F2)
    a.je("r_again")
    a.label("r_quit")
    a.jump("r_out")
    a.label("r_again")
    _obj13(a)
    a.ldb_imm(F7, 0x95)
    a.stb_mem(F7, CTL0_4)
    a.label("r_valid")
    a.ldb_mem(F7, ST_FLAGS)
    a.jbs(F7, 2, "r_locked")
    a.push(F2)
    a.push(F4)
    a.ldb_imm(F6, 0xFB)                  # locked once, for the rest of the run
    a.stb_mem(F6, CTL1_4)
    a.orb_imm(F7, LOCKED)
    a.stb_mem(F7, ST_FLAGS)
    a.call("seal")
    a.ldb_imm(F6, 0xF7)
    a.stb_mem(F6, CTL1_4)
    a.pop(F4)
    a.pop(F2)
    a.label("r_locked")
    a.ldb_mem(F7, OURS)
    a.cmpb_imm(F7, OURS_KEY)
    a.jne("r_step")
    a.ldb_imm(F7, RUN)
    a.stb_mem(F7, MARK)
    a.label("r_step")
    a.ldb_mem(F7, BURST)
    a.andb_imm(F7, 0x0F)
    a.cmpb_imm(F7, RUN_STEP)
    a.jne("r_out")
    a.ldb_imm(F7, 0xE6)                  # send: TxRqst and NewDat set
    a.stb_mem(F7, CTL1_4)
    a.label("r_out")
    a.pop(F6)
    a.ljmp(RUN_ENTRY)
    # ---- the records: read (F6 the source, F0 the newest or 0, EV)
    a.label("eval")
    a.stb_mem(0x00, EV)
    for lo, n in ((SLOTS[0] + RECORD, SLOTS[1] - SLOTS[0] - RECORD),
                  (SLOTS[1] + RECORD, MARK - SLOTS[1] - RECORD),
                  (MARK + 1, KAM[1] - MARK - 1)):
        a.ld_imm(F2, lo)
        a.ldb_imm(F4, n)
        a.call("zeros")
        a.cmpb_imm(F5, 0)
        a.jne("f_near")
    a.ldb_mem(F6, MARK)
    a.cmpb_imm(F6, 0)
    a.je("marked")
    a.cmpb_imm(F6, RUN)
    a.je("marked")
    a.label("f_near")
    a.jump("foreign")
    a.label("marked")
    for i, at in enumerate(SLOTS):
        a.ldb_mem(F6, at)
        a.cmpb_imm(F6, 0)
        a.je(f"e{i}")                    # out of use
        a.cmpb_imm(F6, MAGIC)
        a.jne("f_near")
        a.ld_imm(F2, at)
        a.call("slot")
        a.ldb_mem(F6, EV)
        a.cmpb_imm(F5, 0)
        a.jne(f"c{i}")
        a.orb_imm(F6, 1 << i)            # whole
        a.sjmp(f"s{i}")
        a.label(f"c{i}")
        a.orb_imm(F6, 4 << i)            # marked whole, and not
        a.label(f"s{i}")
        a.stb_mem(F6, EV)
        a.label(f"e{i}")
    a.ldb_mem(F6, EV)
    a.andb_imm(F6, 0x0C)
    a.jne("fallback")
    a.ldb_mem(F6, EV)
    a.cmpb_imm(F6, 1)
    a.je("newA")
    a.cmpb_imm(F6, 2)
    a.je("newB")
    a.cmpb_imm(F6, 3)
    a.je("both")
    a.clr(F0)                            # nothing kept
    a.ldb_imm(F6, SRC_IMAGE)
    a.ret()
    a.label("both")
    a.ldb_mem(F6, SLOTS[1] + R_GEN)      # B's generation less A's
    a.subb_mem(F6, SLOTS[0] + R_GEN)
    a.je("fallback")
    a.cmpb_imm(F6, 0x80)
    a.je("fallback")
    a.jnc("newB")                        # a borrow: under 128, B the newer
    a.label("newA")
    a.ld_imm(F0, SLOTS[0])
    a.sjmp("kind")
    a.label("newB")
    a.ld_imm(F0, SLOTS[1])
    a.label("kind")
    a.ldb_short(F6, R_KIND, F0)
    a.cmpb_imm(F6, KIND_SAVE)
    a.ldb_imm(F6, SRC_SAVED)
    a.je("e_out")
    a.ldb_imm(F6, SRC_IMAGE)             # a RESTORE stands
    a.label("e_out")
    a.ret()
    a.label("foreign")
    a.ldb_imm(F6, 0x80)
    a.stb_mem(F6, EV)
    a.label("fallback")
    a.clr(F0)
    a.ldb_imm(F6, SRC_FALLBACK)
    a.ret()
    # ---- one record (F2): F5 0 if whole
    a.label("slot")
    a.ldb_imm(F5, 1)
    a.ldb_short(F6, 0, F2)
    a.cmpb_imm(F6, MAGIC)
    a.jne("s_out")
    a.ldb_short(F6, R_COMPAT, F2)
    a.cmpb_mem(F6, TEL6_DATA)
    a.jne("s_out")
    a.ldb_short(F6, R_COMPAT + 1, F2)
    a.cmpb_mem(F6, TEL6_DATA + 1)
    a.jne("s_out")
    a.ldb_short(F6, R_GEN, F2)
    a.cmpb_imm(F6, 0)
    a.je("s_out")
    a.push(F2)
    a.ldb_imm(F4, R_CRC)
    a.call("crc")
    a.pop(F2)
    a.ldb_short(F6, R_CRC, F2)
    a.cmpb(F6, F5)
    a.ldb_imm(F5, 1)
    a.jne("s_out")
    a.ldb_short(F6, R_KIND, F2)
    a.cmpb_imm(F6, KIND_RESTORE)
    a.je("s_none")
    a.cmpb_imm(F6, KIND_SAVE)
    a.jne("s_out")
    a.push(F2)
    a.add_imm(F2, R_FOUR)
    a.call("check")
    a.pop(F2)
    a.ret()
    a.label("s_none")
    a.ldb_short(F6, R_FOUR, F2)
    for k in (1, 2, 3):
        a.orb_short(F6, R_FOUR + k, F2)
    a.jne("s_out")
    a.clrb(F5)
    a.label("s_out")
    a.ret()
    # ---- four bytes (F2): F5 0 if each and all four in range
    a.label("check")
    a.ldb_imm(F5, 1)
    a.clr(F0)
    a.ldb_imm(F4, 4)
    a.label("each")
    a.ldbze_inc(F6, F2)
    a.cmpb_imm(F6, FUEL_LOW)
    a.jnc("c_out")                       # a borrow: below
    a.cmpb_imm(F6, FUEL_HIGH + 1)
    a.jc("c_out")                        # no borrow: above
    a.add(F0, F6)
    a.djnz(F4, "each")
    a.sub_imm(F0, SUM_LOW)
    a.jnc("c_out")
    a.cmp_imm(F0, SUM_HIGH - SUM_LOW)
    a.jh("c_out")
    a.clrb(F5)
    a.label("c_out")
    a.ret()
    # ---- the record written: F5 0 once it is read back whole and newest
    a.label("commit")
    a.call("eval")
    a.ldb_mem(F7, EV)
    a.jbc(F7, 7, "c_ours")
    a.jump("c_bad")                      # foreign: never written
    a.label("c_ours")
    a.cmpb_imm(F6, SRC_FALLBACK)
    a.jne("normal")
    a.stb_mem(0x00, SLOTS[0])            # neither trusted: both out of use first
    a.stb_mem(0x00, SLOTS[1])
    a.sjmp("first")
    a.label("normal")
    a.cmp(F0, 0x00)
    a.je("first")
    a.ldb_short(F7, R_GEN, F0)           # the newest's generation and one, never 0
    a.incb(F7)
    a.jne("next")
    a.incb(F7)
    a.label("next")
    a.ld_imm(F2, (SLOTS[0] + SLOTS[1]) & 0xFFFF)
    a.sub(F2, F0)                        # the other record
    a.sjmp("write")
    a.label("first")
    a.ld_imm(F2, SLOTS[0])
    a.ldb_imm(F7, 1)
    a.label("write")
    a.stb_short(0x00, 0, F2)             # out of use while it is written
    a.ldb_mem(F6, TEL6_DATA)
    a.stb_short(F6, R_COMPAT, F2)
    a.ldb_mem(F6, TEL6_DATA + 1)
    a.stb_short(F6, R_COMPAT + 1, F2)
    a.stb_short(F7, R_GEN, F2)
    a.ldb_mem(F6, REQ + 1)
    a.subb_imm(F6, OP_SET)               # SAVE 1, RESTORE 2
    a.stb_short(F6, R_KIND, F2)
    for k in range(4):
        a.ldb_mem(F6, REQ + 2 + k)
        a.stb_short(F6, R_FOUR + k, F2)
    a.push(F2)
    a.add_imm(F2, 1)
    a.ldb_imm(F4, R_CRC - 1)
    a.ldb_imm(F5, crc8([MAGIC]))         # as the first byte will read
    a.call("crc_on")
    a.pop(F2)
    a.stb_short(F5, R_CRC, F2)
    a.ldb_imm(F6, MAGIC)                 # the last byte: now it stands
    a.stb_short(F6, 0, F2)
    a.push(F2)
    a.call("eval")
    a.pop(F2)
    a.cmp(F0, F2)
    a.jne("undo")                        # not read back as the newest
    for k in range(4):
        a.ldb_short(F6, R_FOUR + k, F0)
        a.cmpb_mem(F6, REQ + 2 + k)
        a.jne("undo")
    a.clrb(F5)
    a.ret()
    a.label("undo")
    a.stb_short(0x00, 0, F2)
    a.label("c_bad")
    a.ldb_imm(F5, 1)
    a.ret()
    # ---- small routines
    a.label("locked")                    # F6 LOCKED or 0
    a.ldb_imm(F6, LOCKED)
    a.ldb_mem(F7, OURS)
    a.cmpb_imm(F7, OURS_KEY)
    a.jne("l_out")
    a.jbs(CRANK[0], CRANK[1], "l_out")
    a.ldb_mem(F7, MARK)
    a.cmpb_imm(F7, RUN)
    a.je("l_out")
    a.clrb(F6)
    a.label("l_out")
    a.ret()
    a.label("apply")                     # the status from F6 the source, F0 the record
    a.ldb(F7, F6)
    a.orb_imm(F7, STATUS6)
    a.stb_mem(F7, ST_FLAGS)
    a.cmpb_imm(F6, SRC_SAVED)
    a.jne("image")
    for k in range(4):
        a.ldb_short(F7, R_FOUR + k, F0)
        a.stb_mem(F7, ST_BYTES + k)
    a.ret()
    a.label("image")                     # the maps' own four, through CYL_PTRS
    a.ldbze_imm(F0, 4)
    a.label("map")
    a.ldbze(F6, F0)
    a.add(F6, F6)
    a.ld_idx(F6, CYL_PTRS - 2, F6)
    a.ldb_short(F7, MAP_IDLE, F6)
    a.stb_idx(F7, ST_BYTES - 1, F0)
    a.djnz(F0, "map")
    a.ret()
    a.label("seal")                      # b7: the CRC over b0-b6
    a.ld_imm(F2, DATA4)
    a.ldb_imm(F4, 7)
    a.call("crc")
    a.stb_mem(F5, ST_CRC)
    a.ret()
    a.label("seal_ok")                   # Z set if b7 is the CRC over b0-b6
    a.ld_imm(F2, DATA4)
    a.ldb_imm(F4, 7)
    a.call("crc")
    a.cmpb_mem(F5, ST_CRC)
    a.ret()
    a.label("release")                   # the hold let go, the status due
    a.ldb_imm(F6, 0xF7)
    a.stb_mem(F6, CTL1_4)
    a.ldb_imm(F6, 1)
    a.stb_mem(F6, PENDING)
    a.ret()
    a.label("zeros")                     # F5 the or of F4 bytes from F2
    a.clrb(F5)
    a.label("z1")
    a.ldb_inc(F6, F2)
    a.orb(F5, F6)
    a.djnz(F4, "z1")
    a.ret()
    a.label("crc")                       # F5 the CRC-8 of F4 bytes from F2
    a.clrb(F5)
    a.label("crc_on")
    a.ldb_inc(F6, F2)
    a.xorb(F5, F6)
    a.ldb_imm(F6, 8)
    a.label("bit")
    a.shlb(F5, 1)
    a.jnc("keep")
    a.xorb_imm(F5, 0x07)
    a.label("keep")
    a.djnz(F6, "bit")
    a.djnz(F4, "crc_on")
    a.ret()
    return a, a.finish()


def _obj13(a):
    """Message object 13 set up to send `CAN_ID3`, its data as they
    stand: the identifier, eight bytes sent, control 1 nothing pending."""
    a.ldb_imm(F7, CAN_ID3 >> 3)
    a.stb_mem(F7, ARB_4)
    a.ldb_imm(F7, (CAN_ID3 & 7) << 5)
    a.stb_mem(F7, ARB_4 + 1)
    a.stb_mem(0x00, ARB_4 + 2)
    a.stb_mem(0x00, ARB_4 + 3)
    a.ldb_imm(F7, 0x88)                  # eight bytes, sent, a standard identifier
    a.stb_mem(F7, CFG_4)
    a.ldb_imm(F7, 0x55)                  # control 1: nothing pending
    a.stb_mem(F7, CTL1_4)


def run_hook(a=None):
    """file offset -> (the dispatcher's jump into bank 8, the jump to
    `build_sel()`'s `run`; inside `with tel7():` to `build_ring()`,
    which goes on to `run`)."""
    if a is None:
        a = build_sel()[0]
    to = m96dis.logical(RING) if _TEL7 else a.labels["run"]
    d = (to - (m96dis.logical(HOOK_RUN) + 3)) & 0xFFFF
    return {HOOK_RUN: (HOOK_RUN_OLD, bytes((0xE7, d & 0xFF, d >> 8)))}


def build_ring(run=None):
    """`...-tel7`'s part in bank 8: (the assembler, its bytes), for erased
    flash at `RING`. Entered by the dispatcher's jump into bank 8, once a
    pass of the running engine, ahead of `build_sel()`'s `run` (`run`:
    its logical address; `...-tel6`'s own when None), which it jumps to.

    **The front probe is converted once in 10 ms** by the ECU's A/D scan
    (0x01C77: one entry of the table at `SCAN_TABLE` at each run, the
    probe's cell `PROBE` at three of its thirty), and a pass comes every
    10 ms: so each pass holds one conversion, and the six kept here are
    the probe at 100 a second where `LAYOUT`'s page 2 carries one in
    four. Message object 14's data bytes are the store and the frame at
    once: b1-b6 move down a byte at every pass and b6 takes `PROBE`; on
    the pass of the burst `PROBE_STEP` of every four — and only when the
    burst counter has stepped since the frame before — b0 takes the
    burst counter, b7 the scan's place (the entries gone since the
    table's first, times four) with the cylinder counter in its two low
    bits, and the frame is requested: one in 40 ms, two of its six
    samples the frame before's last two, so that one lost frame costs
    two samples and a reader sees a pass that came twice or not at all.
    The object is held (CPUUpd) while its bytes move. It is set up when
    found not valid, as the others are.

    Uses F7 alone, saved with F6 on the stack and put back before `run`
    (which keeps the pair itself: the dispatcher's F2-F7 leave as they
    came)."""
    if run is None:
        run = build_sel()[0].labels["run"]
    a = Asm(m96dis.logical(RING))
    a.push(F6)                           # F6 and F7, as `run` keeps them
    a.ldb_mem(F7, CTL0_6)                # object 14 valid? (the ECU's set-up clears 9-15)
    a.jbs(F7, 7, "p_valid")
    a.ldb_imm(F7, CAN_ID4 >> 3)          # no: the identifier
    a.stb_mem(F7, ARB_6)
    a.ldb_imm(F7, (CAN_ID4 & 7) << 5)
    a.stb_mem(F7, ARB_6 + 1)
    a.stb_mem(0x00, ARB_6 + 2)
    a.stb_mem(0x00, ARB_6 + 3)
    a.ldb_imm(F7, 0x88)                  # eight bytes, sent, a standard identifier
    a.stb_mem(F7, CFG_6)
    a.ldb_imm(F7, 0x55)                  # control 1: nothing pending
    a.stb_mem(F7, CTL1_6)
    a.ldb_imm(F7, 0x95)                  # control 0: valid, no interrupts
    a.stb_mem(F7, CTL0_6)
    a.label("p_valid")
    a.ldb_imm(F7, 0xFB)                  # hold the object
    a.stb_mem(F7, CTL1_6)
    for i in range(1, PROBE_N):          # b1-b5: the five passes before, a byte down
        a.ldb_mem(F7, DATA6 + i + 1)
        a.stb_mem(F7, DATA6 + i)
    a.ldb_mem(F7, PROBE)                 # b6: the probe at this pass
    a.stb_mem(F7, DATA6 + PROBE_N)
    a.ldb_mem(F7, BURST)                 # a burst since the frame before?
    a.cmpb_mem(F7, DATA6)
    a.je("p_keep")
    a.andb_imm(F7, 0x03)                 # and the burst of every four
    a.cmpb_imm(F7, PROBE_STEP)
    a.jne("p_keep")
    a.ldb_mem(F7, BURST)                 # b0: the burst counter
    a.stb_mem(F7, DATA6)
    a.ldb(F7, SCAN)                      # b7: the scan's place, four an entry,
    a.subb_imm(F7, SCAN_TABLE[0] & 0xFF)
    a.andb_imm(F7, 0xFC)
    a.orb(F7, CYL_REG)                   # and the cylinder counter
    a.stb_mem(F7, DATA6 + 7)
    a.ldb_imm(F7, 0xE6)                  # send: TxRqst and NewDat set, the hold off
    a.stb_mem(F7, CTL1_6)
    a.jump("p_out")
    a.label("p_keep")
    a.ldb_imm(F7, 0xF7)                  # the hold off, nothing asked
    a.stb_mem(F7, CTL1_6)
    a.label("p_out")
    a.pop(F6)
    a.ljmp(run)                          # on to `...-tel6`'s `run`
    return a, a.finish()


def decode_probe(data):
    """(the burst counter, the six passes' probe bytes — the oldest
    first —, the scan's place in entries from the table's first, the
    cylinder counter) of a 0x6B3 frame's eight bytes."""
    if len(data) != 8:
        raise ValueError("a 0x6B3 frame has eight bytes")
    return (data[0], tuple(data[1:1 + PROBE_N]), data[7] >> 2, data[7] & 3)


def encode_probe(counter, probes, place, cyl):
    """The eight bytes `decode_probe()` reads so."""
    if len(probes) != PROBE_N or not 0 <= place < 64 or not 0 <= cyl < 4:
        raise ValueError("six probe bytes, a place of 0-63, a counter of 0-3")
    return bytes((counter & 0xFF, *probes, place << 2 | cyl))


def probe_age(place):
    """Runs of the A/D scan (ms) from the probe's last conversion to the
    pass a frame with this place was filled in: 0 to 9. The place is the
    entry converted next; the probe's are `SCAN_PROBE`."""
    return (place - SCAN_PROBE[0] - 1) % SCAN_EVERY


def compat_of(rows, maps):
    """The two bytes a `...-tel6` image's records are bound to: the first
    two of the SHA-256 of the wrapper's meaning (`SEMANTICS`), the table
    of the rows of 1,480 rpm (`rows_table`, 48 bytes) and the four maps'
    48 cells each in the firing order. Another calibration, or another
    meaning, reads every record made under this one as not whole."""
    import hashlib
    if len(rows) != ROWS_SIZE or len(maps) != 4 or any(len(m) != 48 for m in maps):
        raise ValueError("the rows' table and four maps of 48 cells")
    h = hashlib.sha256(b"aqyecu tel6" + bytes((SEMANTICS,)) + bytes(rows)
                       + b"".join(bytes(m) for m in maps)).digest()
    return h[:2]


def tel6_data(compat, release):
    """The three bytes at `TEL6_DATA`: the compatibility, the release."""
    if len(compat) != 2:
        raise ValueError("two bytes of compatibility")
    if not 1 <= release <= 255:
        raise ValueError("a release is 1 to 255 (0 is none)")
    return bytes(compat) + bytes((release,))


def state6(four, source=SRC_IMAGE, release=1, number=0, locked=False,
           rejected=False):
    """object 13's eight bytes as `...-tel6` keeps them: b0 the format,
    the source, the lock and the refused bit, b1 the release, b2-b5 the
    four in the firing order, b6 the request processed last, b7 the
    CRC-8 over b0-b6."""
    b = bytes((STATUS6 | source | (LOCKED if locked else 0)
               | (REJECTED if rejected else 0), release, *four, number))
    return b + bytes((crc8(b),))


def status6(data):
    """A format 6 status's fields; None for another format."""
    data = bytes(data)
    if len(data) != 8 or data[0] >> 4 != STATUS6 >> 4:
        return None
    return {"source": SOURCES[data[0] & 3], "locked": bool(data[0] & LOCKED),
            "rejected": bool(data[0] & REJECTED), "release": data[1],
            "four": tuple(data[2:6]), "number": data[6],
            "whole": crc8(data[:7]) == data[7]}


#: The display's digit for a byte (the audit's tel6 brief, *Shared display
#: contract*): 128, 130 ... 140 are 1 to 7; any other byte has none.
DIGITS = {128 + 2 * i: 1 + i for i in range(7)}


def cylconfig(four):
    """The four-digit number the display shows for four bytes in the
    firing order (1, 3, 4, 2): the digits in the cylinders' own order 1,
    2, 3, 4 from the left (`DIGITS`), 1111 to 7777; None when a byte has
    no digit -- the whole number unknown, never rounded."""
    four = tuple(four)
    if len(four) != 4 or any(v not in DIGITS for v in four):
        return None
    c1, c3, c4, c2 = four
    d = [DIGITS[v] for v in (c1, c2, c3, c4)]
    return 1000 * d[0] + 100 * d[1] + 10 * d[2] + d[3]


def request6(op, four, number):
    """A `...-tel6` request: 'F', the operation, four bytes in the firing
    order (noughts for RESTORE), its number, the CRC-8 over b0-b6."""
    b = bytes((FUEL_KEY, op, *(four or (0, 0, 0, 0)), number))
    if len(b) != 7:
        raise ValueError("four bytes")
    return b + bytes((crc8(b),))


def record6(kind, four, gen, compat):
    """A record as `commit` writes it: ten bytes."""
    b = bytes((MAGIC, *compat, gen, kind, *(four or (0, 0, 0, 0))))
    return b + bytes((crc8(b),))


def evaluate6(window, compat):
    """The records as `eval` reads them, in Python: (the source, the four
    of a SAVE or None, the newest record's address or None, foreign).
    `window` the 128 bytes of `KAM`."""
    w = bytes(window)
    lo = KAM[0]
    at = lambda a: w[a - lo]  # noqa: E731
    foreign = any(at(a) for a in range(lo, KAM[1])
                  if not (SLOTS[0] <= a < SLOTS[0] + RECORD
                          or SLOTS[1] <= a < SLOTS[1] + RECORD or a == MARK))
    foreign |= at(MARK) not in (0, RUN) or any(at(s) not in (0, MAGIC) for s in SLOTS)
    if foreign:
        return SRC_FALLBACK, None, None, True

    def whole(s):
        r = w[s - lo:s - lo + RECORD]
        if (r[0] != MAGIC or r[1:3] != bytes(compat) or r[R_GEN] == 0
                or crc8(r[:R_CRC]) != r[R_CRC]):
            return False
        four = r[R_FOUR:R_FOUR + 4]
        if r[R_KIND] == KIND_RESTORE:
            return not any(four)
        return (r[R_KIND] == KIND_SAVE and all(FUEL_LOW <= v <= FUEL_HIGH for v in four)
                and SUM_LOW <= sum(four) <= SUM_HIGH)

    ok = [whole(s) for s in SLOTS]
    bad = [at(s) == MAGIC and not k for s, k in zip(SLOTS, ok)]
    if any(bad):
        return SRC_FALLBACK, None, None, False
    if ok == [False, False]:
        return SRC_IMAGE, None, None, False
    if all(ok):
        d = (at(SLOTS[1] + R_GEN) - at(SLOTS[0] + R_GEN)) & 0xFF
        if d in (0, 0x80):
            return SRC_FALLBACK, None, None, False
        newest = SLOTS[1] if d < 0x80 else SLOTS[0]
    else:
        newest = SLOTS[ok.index(True)]
    if at(newest + R_KIND) == KIND_SAVE:
        return SRC_SAVED, tuple(w[newest - lo + R_FOUR:newest - lo + R_FOUR + 4]), newest, False
    return SRC_IMAGE, None, newest, False


def build(second=False):
    """The patch for the loop before the start, assembled: (the
    assembler, its bytes). `second`: once 0x6B0 is asked for it goes on
    to the second frame's code (`build2()`) and not back to the ECU's
    routine — one jump's two bytes. Inside `with tel6():` its way out
    when it sends nothing goes to the status's window (`_late`), not to
    the ECU's routine — the same jump's two bytes."""
    a = Asm(m96dis.logical(PATCH))
    # ---- patch A, called where the wait called IDLE
    a.ldb_mem(F6, BURST)
    a.cmpb_mem(F6, DATA)                 # b0 of the frame last sent
    a.jne("go")
    a.label("out")
    a.ljmp(build_clear()[0].labels["late"] if _TEL6 else IDLE)
    a.label("go")
    a.ld_mem(F0, TIMER1)                 # F1 is its high byte
    a.subb_mem(F1, STAMP)                # counts of 256 us since the send routine's call
    a.cmpb_imm(F1, SEND_AFTER)
    a.jnc("out")
    _frame(a)
    a.ljmp(m96dis.logical(PATCH2) if second else IDLE)
    # ---- patch B, called where that loop called the send routine
    a.label("stamp")
    a.push(F0)
    a.ld_mem(F0, TIMER1)
    a.stb_mem(F1, STAMP)
    a.pop(F0)
    a.ljmp(SEND)
    return a, a.finish()


def build2():
    """The second frame's code for the loop before the start: (the
    assembler, its bytes). Entered from `build(second=True)`'s last
    jump; goes on to the clearing's code right behind it
    (`build_clear()`), which leaves for the ECU's routine as that part
    did."""
    a = Asm(m96dis.logical(PATCH2))
    _frame2(a)
    a.ljmp(a.pc + 3)
    return a, a.finish()


def build_clear():
    """The clearing over CAN, behind `build2()`'s code in bank 5: (the
    assembler, its bytes)."""
    if CLEAR_PATCH != PATCH2 + len(build2()[1]):
        raise ValueError("the clearing's code stands right behind the second frame's")
    a = Asm(m96dis.logical(CLEAR_PATCH))
    _clear(a)
    return a, a.finish()


def build_pass2():
    """The second frame's code for the running engine's pass: (the
    assembler, its bytes). Entered from `build_pass(second=True)`'s last
    jump; leaves through that part's own way out, where F6 / F7 come
    back off the stack."""
    a = Asm(m96dis.logical(PASS_PATCH2))
    _frame2(a)
    a.ljmp(build_pass()[0].labels["out"])
    return a, a.finish()


def build_pass(second=False):
    """The patch for the running engine's pass, assembled: (the
    assembler, its bytes). Entered by the dispatcher's jump (0x22FB) in
    place of the pass's first instruction and left for that instruction;
    F6 / F7 are kept on the stack, F0 / F1 are what that instruction
    loads anew. `second`: once 0x6B0 is asked for it goes on to
    `build_pass2()`."""
    a = Asm(m96dis.logical(PASS_PATCH))
    a.push(F6)
    a.ldb_mem(F6, BURST)
    a.cmpb_mem(F6, DATA)                 # b0 of the frame last sent
    a.jne("go")
    a.label("out")
    a.pop(F6)
    a.ljmp(PASS_ENTRY)
    a.label("go")
    _frame(a)
    a.ljmp(m96dis.logical(PASS_PATCH2) if second else a.labels["out"])
    return a, a.finish()


def pass_hook(a=None):
    """file offset -> (the original's jump into the pass, the jump to the
    patch)."""
    if a is None:
        a = build_pass()[0]
    d = (a.org - (m96dis.logical(HOOK_PASS) + 3)) & 0xFFFF
    return {HOOK_PASS: (HOOK_PASS_OLD, bytes((0xE7, d & 0xFF, d >> 8)))}


def hooks(a=None):
    """file offset -> (the original's three bytes, the call to the patch)."""
    if a is None:
        a = build()[0]
    out = {}
    for off, to in ((HOOK_WAIT, a.org), (HOOK_SEND, a.labels["stamp"])):
        d = (to - (m96dis.logical(off) + 3)) & 0xFFFF
        out[off] = (HOOK_OLD[off], bytes((0xEF, d & 0xFF, d >> 8)))
    return out


def place(img=None, running=False, second=False, data=None):
    """A 256 KB image with the patch and the hooks on it: `img` (their
    places checked first), or nothing but erased flash. `running`: the
    patch for the running engine's pass and its hook as well. `second`:
    the second frame's code behind each part (`...-tel3`; with it the
    pass's part always) and the clearing's behind bank 5's. Inside `with
    tel6():` (and `second`) the trampoline, bank 8's code and its hook as
    well, and `data` at `TEL6_DATA` (the records' compatibility and the
    release, `tel6_data()`; the desk's own when None). Inside `with
    tel7():` `build_ring()` at `RING` too, the hook turned to it."""
    out = bytearray(img) if img is not None else bytearray(b"\xff" * 0x40000)
    a, code = build(second)
    parts = [(PATCH, code, hooks(a))]
    if second:
        parts.append((PATCH2, build2()[1], {}))
        parts.append((CLEAR_PATCH, build_clear()[1], {}))
    if running or second:
        a, code = build_pass(second)
        parts.append((PASS_PATCH, code, pass_hook(a)))
    if second:
        parts.append((PASS_PATCH2, build_pass2()[1], {}))
    if second and _TEL6:
        parts.append((TEL6_DATA, DESK_DATA6 if data is None else data, {}))
        parts.append((TRAMP, build_tramp()[1], {}))
        a, code = build_sel()
        parts.append((SEL, code, run_hook(a)))
        if _TEL7:
            parts.append((RING, build_ring(a.labels["run"])[1], {}))
    for at, code, hk in parts:
        for off, (old, new) in hk.items():
            if img is not None and bytes(out[off:off + 3]) != old:
                raise ValueError(f"0x{off:05X} is not the original's call")
            out[off:off + 3] = new
        if any(b != 0xFF for b in out[at:at + len(code)]):
            raise ValueError("the patch's place is not erased flash")
        out[at:at + len(code)] = code
    return bytes(out)


def _listing(img, hk, at, n):
    lines = []
    for off, (old, new) in hk.items():
        was = bytearray(img)
        was[off:off + 3] = old
        lines.append(f"{off:05X}  {old.hex(' ').upper()} -> {new.hex(' ').upper()}     "
                     f"{m96dis.decode(was, off).text} -> {m96dis.decode(img, off).text}")
    lines.append("")
    lines.append(m96dis.listing(img, at, at + n))
    return "\n".join(lines)


def listing():
    """The hooks and the patch for the loop before the start as
    `m96dis.py` reads them back."""
    a, code = build()
    return _listing(place(), hooks(a), PATCH, len(code))


def listing_pass():
    """The hook and the patch for the running engine's pass, the same."""
    a, code = build_pass()
    return _listing(place(running=True), pass_hook(a), PASS_PATCH, len(code))


def listing2():
    """The second frame's code for the loop before the start, and the one
    jump of the first part that enters it, as `m96dis.py` reads them."""
    img = place(second=True)
    was = place()
    jump = _last_jump(build(True)[0], PATCH)
    return _jump_line(was, img, jump) + "\n\n" + m96dis.listing(
        img, PATCH2, PATCH2 + len(build2()[1]))


def listing_clear():
    """The clearing's code as `m96dis.py` reads it back."""
    return m96dis.listing(place(second=True), CLEAR_PATCH,
                          CLEAR_PATCH + len(build_clear()[1]))


def listing_pass2():
    """The same for the running engine's pass."""
    img = place(second=True)
    was = place(running=True)
    jump = _last_jump(build_pass(True)[0], PASS_PATCH)
    return _jump_line(was, img, jump) + "\n\n" + m96dis.listing(
        img, PASS_PATCH2, PASS_PATCH2 + len(build_pass2()[1]))


def second_jumps():
    """file offset -> (the three bytes of `...-tel2`'s jump, `...-tel3`'s):
    where each part goes once 0x6B0 is asked for."""
    out = {}
    for one, two, at in ((build, lambda: build(True), PATCH),
                         (build_pass, lambda: build_pass(True), PASS_PATCH)):
        off = _last_jump(two()[0], at)
        out[off] = (one()[1][off - at:off - at + 3], two()[1][off - at:off - at + 3])
    return out


def _last_jump(a, at):
    """The file offset of the jump that leaves the frame's code: the one
    `LJMP` whose target is the second frame's."""
    to = {m96dis.logical(PATCH2), m96dis.logical(PASS_PATCH2)}
    (off,) = [o for o, text, t in a.lines if text == "LJMP" and t in to]
    return at + off


def _jump_line(was, img, off):
    old, new = bytes(was[off:off + 3]), bytes(img[off:off + 3])
    return (f"{off:05X}  {old.hex(' ').upper()} -> {new.hex(' ').upper()}     "
            f"{m96dis.decode(was, off).text} -> {m96dis.decode(img, off).text}")


# --------------------------------------------------------------- the frame

def decode(data):
    """A frame's eight bytes -> (the burst counter, the page, {name: raw}).

    Words are joined low byte first and the roughness is signed; so is
    the additive adaptation, a byte about nought (`SIGNED_BYTES`: the
    ECU's reset writes 0 to `C828`, and VCDS's handler adds 0x80 to
    `C829` before it scales it, 0x2D945); `status` is split into `batch`
    (0-7), `cyl` (0-3), `counting` and `band1`. `counting` is the status
    byte's bit 7 clear: the ECU's bit says that misfire detection is
    blocked (`COUNTING`).
    """
    if len(data) != 8:
        raise ValueError(f"the frame has 8 bytes, not {len(data)}")
    page = data[0] & 3
    out = {}
    for f in LAYOUT[page]:
        v = data[f.at]
        if f.kind == "word":
            v |= data[f.at + 1] << 8
            if f.name.startswith("rough") and v >= 0x8000:
                v -= 0x10000
        if f.name in SIGNED_BYTES and v >= 0x80:
            v -= 0x100
        if f.kind == "status":
            out["batch"] = (v >> 3) & 7
            out["cyl"] = v & 3
            out["counting"] = not v & 0x80      # the cell's bit says "blocked"
            out["band1"] = bool(v & 0x40)
        else:
            out[f.name] = v
    return data[0], page, out


def encode(counter, fields):
    """`decode()` the other way: the eight bytes for this burst counter
    and {name: raw}, a field left out being 0. For the tests of a reader;
    the ECU's bytes come from the code above."""
    data = bytearray(8)
    data[0] = counter & 0xFF
    for f in LAYOUT[counter & 3]:
        if f.kind == "status":
            v = ((fields.get("batch", 0) & 7) << 3 | fields.get("cyl", 0) & 3
                 | (0 if fields.get("counting") else 0x80)
                 | (0x40 if fields.get("band1") else 0))
        else:
            v = fields.get(f.name, 0)
        data[f.at] = v & 0xFF
        if f.kind == "word":
            data[f.at + 1] = (v >> 8) & 0xFF
    return bytes(data)


#: name -> (unit, raw -> the figure VCDS would show or the README's scale)
SCALE = {
    "rough": ("threshold units", lambda v: v / 256),
    "retard": ("degCA", lambda v: v * 0.75),
    "misf": ("misfires, mod 256", lambda v: v),
    "lambda": ("%", lambda v: 100 * (v - 0x8000) / 0x8000),
    "front": ("V", lambda v: 0.005 * (v - 38)),
    "rear": ("V", lambda v: 0.005 * (v - 38)),
    "altitude": ("", lambda v: v / 128),
    "adapt_add": ("%", lambda v: 100 * v / 128),
    "adapt_mul": ("%", lambda v: 100 * (v - 128) / 128),
    "load": ("A6", lambda v: v),
    # 192 and over is a time before the tick: a pass of the running
    # engine started early (the wait before the start asks at 134 to 156)
    "pass": ("ms", lambda v: (v - 256 if v >= 192 else v) * 0.064),
}


def scaled(name, raw):
    """A raw field in the unit of `SCALE` (the cylinder's digit dropped)."""
    key = name.rstrip("1234") if name[-1:] in "1234" and name[:-1] in SCALE else name
    return SCALE[key][1](raw)


def status3(data):
    """0x6B2's eight bytes (`...-tel5`) -> {version, active, rejected,
    taken, bytes, accepted, sum_ok}: `bytes` the four in the firing order
    (cylinders 1, 3, 4, 2), `taken` the number of the request taken last,
    `accepted` of the one accepted last, `sum_ok` whether b7 is 0xFF less
    their sum -- what the ECU uses: the four while `active` and `sum_ok`
    (a byte outside `FUEL_LOW`-`FUEL_HIGH` its map's own), else the
    image's maps."""
    data = bytes(data)
    if len(data) != 8:
        raise ValueError("0x6B2 carries eight bytes")
    return {"version": data[0] >> 4, "active": bool(data[0] & ACTIVE),
            "rejected": bool(data[0] & REJECTED), "taken": data[1],
            "bytes": tuple(data[2:6]), "accepted": data[6],
            "sum_ok": (sum(data[2:6]) + data[7]) & 0xFF == 0xFF}


def state3(four, active=False, taken=0, accepted=0, rejected=False):
    """The eight bytes of object 13's state, as `_fuel` writes them."""
    four = bytes(four)
    return bytes((STATUS | (ACTIVE if active else 0) | (REJECTED if rejected else 0),
                  taken)) + four + bytes((accepted, (0xFF - sum(four)) & 0xFF))


def request3(op, four, number):
    """A request's eight bytes on `CLEAR_ID`: `op` `FUEL_SET` or
    `FUEL_RESTORE`, the four bytes in the firing order (nought for a
    RESTORE), its number (1-255)."""
    if op not in (FUEL_SET, FUEL_RESTORE) or not 1 <= number <= 255:
        raise ValueError("SET or RESTORE, numbered 1 to 255")
    four = bytes(four) if op == FUEL_SET else bytes(4)
    if len(four) != 4:
        raise ValueError("four bytes")
    return bytes((FUEL_KEY, op)) + four + bytes((number, 0))


def decode2(data):
    """A 0x6B1 frame's eight bytes -> (the burst counter, the page, {name:
    raw}). Words are joined low byte first, the fault's code high byte
    first (0x0327 is P0327); the bytes of `SIGNED_BYTES2` stand either
    side of nought; a spare byte is left out. **The fault page** gives
    `faults`, `fault_i` (the record, from 0; 255 with none), `fault_part`
    (0 to 2; 3 is no part the code sends) and that part's fields
    (`FAULT_PARTS`) — or, with no record, `cleared` alone: the clearings
    run over CAN since the ignition came on (`_clear`)."""
    if len(data) != 8:
        raise ValueError(f"the frame has 8 bytes, not {len(data)}")
    page = data[0] & 7
    out = {}
    fields = LAYOUT2[page]
    if page == 5:
        none = data[2] == NO_FAULT
        out = {"faults": data[1], "fault_i": data[2] if none else data[2] & 0x3F,
               "fault_part": 0 if none else data[2] >> 6}
        fields = FAULT_PARTS.get(out["fault_part"], ())
        if none:
            return data[0], page, {**out, "cleared": data[3]}
    for f in fields:
        v = data[f.at]
        if f.kind in ("word", "regw", "recw"):
            v |= data[f.at + 1] << 8
        elif f.kind == "code":
            v = v << 8 | data[f.at + 1]
        elif f.kind == "spare":
            continue
        if f.name in SIGNED_BYTES2 and v >= 0x80:
            v -= 0x100
        out[f.name] = v
    return data[0], page, out


def encode2(counter, fields):
    """`decode2()` the other way, a field left out being 0 (the fault
    page's `fault_part` too: the record itself). For the tests of a
    reader."""
    data = bytearray(8)
    data[0] = counter & 0xFF
    layout = LAYOUT2[counter & 7]
    if counter & 7 == 5:
        i = fields.get("fault_i", 0)
        part = fields.get("fault_part", 0)
        data[1] = fields.get("faults", 0) & 0xFF
        data[2] = NO_FAULT if i == NO_FAULT else part << 6 | i & 0x3F
        layout = FAULT_PARTS[part]
        if i == NO_FAULT:
            data[3] = fields.get("cleared", 0) & 0xFF
            return bytes(data)
    for f in layout:
        v = fields.get(f.name, 0)
        if f.kind == "code":
            data[f.at], data[f.at + 1] = (v >> 8) & 0xFF, v & 0xFF
            continue
        data[f.at] = v & 0xFF
        if f.kind in ("word", "regw", "recw"):
            data[f.at + 1] = (v >> 8) & 0xFF
    return bytes(data)


def _gs(w):
    """KWP type 0x19 as VCDS shows it: a word's high byte times 1.421 and
    its low byte over 182, g/s."""
    return (w >> 8) * 1.421 + (w & 0xFF) / 182


def _gs_signed(v):
    """055.2 / 055.3 (0x2E1F4): the cell less 0x8000, about 0.00054 g/s
    a count, as VCDS shows it.

    The handler scales by 256 / 2621 into KWP's signed type 0x35, and
    this function once decoded that as KWP's two bytes about 0x8000 —
    which puts a step of +0.114 g/s into every negative value. VCDS
    shows none: on `94`'s standing (19/12/2026) its 055.2 and 055.3
    against the frame's cells, 246 samples from -0.81 to -1.23 g/s and
    a steady -0.28, are the cell times 0.0005398 g/s, 95 % of them to
    0.01 g/s (`ecu/README.md`, *The second frame, read on the car*).
    The positive side is taken to be the same line: no VCDS reading of
    a positive value lies beside the frame yet."""
    return round((v - 0x8000) * 0.00054, 3)


#: 0x6B1's fields in the units VCDS shows (each handler in bank B read
#: 19/12/2026; README, *The cells behind VCDS's other blocks*)
SCALE2 = {
    "air": ("g/s", lambda v: _gs(v * 25 // 2)),
    "load_raw": ("counts", lambda v: v),
    "plate": ("deg", lambda v: 0.434 * v),
    "spark": ("deg BTDC", lambda v: 0.75 * (96 - v)),
    "spark_all": ("deg BTDC", lambda v: 0.75 * (96 - v)),
    "cap": ("counts", lambda v: v),
    "supply": ("V", lambda v: 0.07 * v),
    "intake": ("degC", lambda v: 1.5 * ((v >> 1) - 32)),
    "idle_set": ("/min", lambda v: 10 * v),
    "idle_reg": ("g/s", _gs_signed),
    "idle_learnt": ("g/s", _gs_signed),
    "misf_sum": ("", lambda v: v),
    "rear_term": ("ms", lambda v: 10 * v),
    "knock": ("V", lambda v: 0.157 * v),
    "evap_duty": ("%", lambda v: 100 * v / 256),
    "evap_lambda": ("%", lambda v: 100 * v / 128),
    "evap_flow": ("g/s", lambda v: _gs(v * 3204 >> 16)),
    "heat_front": ("", lambda v: 0.255 * min(255, v * 1291 >> 8)),
    "heat_rear": ("", lambda v: 0.255 * min(255, v * 1291 >> 8)),
    # the ECU's running time: a count every 36,000 passes' worth of 10 ms
    "run_time": ("h", lambda v: v / 10),
    "first_time": ("h", lambda v: v / 10),
    "last_time": ("h", lambda v: v / 10),
    "present": ("s", lambda v: v / 2),
}
#: What a record's two stored cells are, by the cell's address in the
#: pointer tables at 0x7838 and 0x7914: (what, unit, raw -> the figure).
#: `D276` is the supply, register `9C` times 180 / 256 (0x1C5BC) — about
#: 0.1 V a count; register 02 reads all ones: no cell.
RECORD_CELLS = {
    0x00A4: ("the engine speed", "/min", lambda v: 40 * v),
    0x00A6: ("the load A6", "", lambda v: v),
    0x009B: ("the coolant", "degC", lambda v: 0.75 * v - 48),
    0x009A: ("the intake air", "degC", lambda v: 0.75 * v - 48),
    0xD276: ("the supply", "V", lambda v: 0.07 * v * 256 / 180),
}
FIRST_CELLS, SECOND_CELLS = 0x7838, 0x7914     # a word an entry, the cell's address
NOT_AGAIN = 0xFE                  # a record's bytes 12 to 15 until it is filed again


def scaled2(name, raw):
    """A raw field of 0x6B1 in the unit of `SCALE2`, or as it is."""
    key = "knock" if name.startswith("knock_s") else name
    return SCALE2[key][1](raw) if key in SCALE2 else raw


def record_cells(entry, img):
    """The two cells an entry's record stores at a filing, read off the
    image's own pointer tables: ((address, what, unit, raw -> figure) or
    None for no cell, the same for the second). None for an entry beyond
    the tables."""
    if not 0 <= entry < CODES_N:
        return None
    out = []
    for table in (FIRST_CELLS, SECOND_CELLS):
        addr = img[table + 2 * entry] | img[table + 2 * entry + 1] << 8
        if addr == 0x0002:
            out.append(None)
        else:
            out.append((addr,) + RECORD_CELLS.get(
                addr, (f"the cell {addr:04X}", "", lambda v: v)))
    return tuple(out)


def fault_text(fields):
    """One fault page's frame in a line, or None for the page that says
    the memory is empty: `P0327, present, filed 3 times, record 1 of 2`
    for the record itself (VCDS's "sporadic" is the record's bit 6 clear,
    0x2C2B1), and for its two other parts what the filing stored, raw."""
    if not fields.get("faults"):
        return None
    where = f"record {fields['fault_i'] + 1} of {fields['faults']}"
    part = fields.get("fault_part", 0)
    if part == 1:
        return (f"{where}, its first filing: at {fields['first_time'] / 10:.1f} h "
                f"of running, cells {fields['first_a']} and {fields['first_b']}; "
                f"present {fields['present'] / 2:.1f} s"
                + (" or more" if fields["present"] == 0xFF else ""))
    if part == 2:
        again = (fields["last_a"], fields["last_time"]) != (NOT_AGAIN, NOT_AGAIN * 0x101)
        return (f"{where}, entry {fields['fault_entry']:02X}: "
                + (f"filed last at {fields['last_time'] / 10:.1f} h of running, "
                   f"cells {fields['last_a']} and {fields['last_b']}"
                   if again else "not filed again"))
    if part:
        return f"{where}: no part the code sends"
    code = fields["fault_code"]
    state = fields["fault_state"]
    return (f"P{code:04X}, " + ("present" if state & 0x40 else "sporadic")
            + ("" if fields["fault_obd"] else ", pending")
            + f", filed {fields['fault_count']} times, {where}")


# --------------------------------------------------------------- the desk

def _spaces(cells, second=False):
    """(data, code): what a data access and an instruction fetch see."""
    code = bytearray(0x10000)
    img = place(second=second)
    code[0xC000:] = img[BANK:BANK + 0x4000]
    data = bytearray(0x10000)
    for addr, v in cells.items():
        data[addr] = v
    return data, code


def run_wait(cells, burst, sent, since_call=6000, in_pass=7000, tick=0x4321,
             valid=True, second=False, called=None, again=False):
    """Patch A from the wait's hook to the ECU's own routine.

    `burst` the ECU's counter, `sent` b0 of the frame last sent,
    `since_call` microseconds since the send routine's call, `in_pass`
    since the pass's tick. `second`: the image with the second frame's
    code (object 11 valid unless `cells` says otherwise) and the
    clearing's (object 12 valid with nothing new, unless `cells` says
    otherwise; under `tel5()` object 13 valid and nothing pending as
    well). `called`: a list that takes (the routine, the list's
    end then, the stack pointer) for each of `CLEAR_CALLS` the code
    calls — the desk stands in for the ECU's four routines, each
    returning at once. `again`: control 1 of object 12 reads NewDat set
    once more after the code has cleared it (another frame came).
    Returns (the Cpu, instructions run).
    """
    data, code = _spaces(cells, second)
    data[CTL0_2], data[CTL1_2] = cells.get(CTL0_2, 0x95), 0x55
    data[CTL0_3], data[CTL1_3] = cells.get(CTL0_3, 0x95), cells.get(CTL1_3, 0x55)
    data[CTL0_4], data[CTL1_4] = cells.get(CTL0_4, 0x95), cells.get(CTL1_4, 0x55)
    data[BURST] = burst
    data[TICK], data[TICK + 1] = tick & 0xFF, tick >> 8
    t = (tick + in_pass) & 0xFFFF
    data[TIMER1], data[TIMER1 + 1] = t & 0xFF, t >> 8
    data[STAMP] = ((t - since_call) & 0xFFFF) >> 8
    data[CTL0] = 0x95 if valid else 0x55
    data[CTL1] = 0x55
    data[DATA] = sent
    cpu = _Again(data, code) if again else Cpu(data, code)
    pc, n = m96dis.logical(HOOK_WAIT), 0
    while True:
        n += cpu.run(pc, {IDLE, *CLEAR_CALLS})
        if cpu.pc == IDLE:
            return cpu, n
        if called is None:
            raise RuntimeError(f"the code called {cpu.pc:04X}")
        called.append((cpu.pc, cpu.rw(FAULTS_END), cpu.sp))
        pc = cpu._pop()                  # the routine's RET


class _Again(Cpu):
    """A frame comes again while the first is read: control 1 of object
    12 shows NewDat set at every read after the code has written it."""

    def wb(self, a, v):
        super().wb(a, v)
        if a == CTL1_3:
            self.m[a] = 0x56


def run_send(timer, registers=None):
    """Patch B from the send routine's hook to that routine's entry."""
    data, code = _spaces({})
    for r, v in (registers or {}).items():
        data[r] = v
    data[TIMER1], data[TIMER1 + 1] = timer & 0xFF, timer >> 8
    cpu = Cpu(data, code)
    return cpu, cpu.run(m96dis.logical(HOOK_SEND), {SEND})


def run_pass(cells, burst, sent, since_tick=40, tick=0x4321, valid=True,
             registers=None, img=None, start=HOOK_PASS, bank=0x34, second=False):
    """The running engine's patch from the dispatcher's jump (0x22FB) to
    the pass's first instruction.

    `burst` the ECU's counter, `sent` b0 of the frame last sent,
    `since_tick` microseconds since the pass's tick (negative: a pass
    started early). `img`: run on this image's common area and bank 6
    instead of the patch on erased flash, from `start` — 0x22E9 is where
    the dispatcher has decided to run a pass — with `bank` what the bank
    latch reads back. Returns (the Cpu, instructions run).
    """
    code = bytearray(0x10000)
    flash = img if img is not None else place(running=True, second=second)
    code[0x2000:0xC000] = flash[0x2000:0xC000]
    code[0xC000:] = flash[PASS_BANK:PASS_BANK + 0x4000]
    data = bytearray(0x10000)
    data[CTL0_2], data[CTL1_2] = 0x95, 0x55
    for addr, v in {**cells, **(registers or {})}.items():
        data[addr] = v
    data[BURST] = burst
    data[TICK], data[TICK + 1] = tick & 0xFF, tick >> 8
    t = (tick + since_tick) & 0xFFFF
    data[TIMER1], data[TIMER1 + 1] = t & 0xFF, t >> 8
    data[CTL0] = 0x95 if valid else 0x55
    data[CTL1] = 0x55
    data[DATA] = sent
    data[LATCH + 1] = bank
    cpu = Cpu(data, code)
    return cpu, cpu.run(m96dis.logical(start), {PASS_ENTRY})


class _Banked(Cpu):
    """The ECU's banks at the desk: an instruction fetch from 0xC000 up
    reads the bank the latch (`LATCH`) names, the latch reads back one
    above; the common area is the image's for fetches and data reads
    alike. `again`: control 1 of object 12 shows NewDat set again after
    the code has written it (another frame came)."""

    def __init__(self, data, flash, again=False):
        code = bytearray(0x10000)
        code[0x2000:0xC000] = flash[0x2000:0xC000]
        super().__init__(data, code)
        self.flash, self.again = flash, again
        self._bank(data[LATCH + 1] & 0x0F)

    def _bank(self, b):
        self.code[0xC000:] = self.flash[b * 0x4000:(b + 1) * 0x4000]

    def wb(self, a, v):
        super().wb(a, v)
        a &= 0xFFFF
        if a == LATCH:
            self.m[LATCH + 1] = v & 0xFF
            self._bank(v & 0x0F)
        elif a == CTL1_3 and self.again:
            self.m[a] = 0x56


def _data6(flash, cells, kam=None):
    """A data space for `...-tel6` at the desk: the common area as the
    image holds it, `cells` over it, `kam` (the 128 bytes of `KAM`)."""
    data = bytearray(0x10000)
    data[0x2000:0xC000] = flash[0x2000:0xC000]
    if kam is not None:
        data[KAM[0]:KAM[1]] = bytes(kam)
    for addr, v in cells.items():
        data[addr] = v
    return data


def run_wait6(flash, cells, burst, sent, since_call=6000, in_pass=7000,
              tick=0x4321, kam=None, again=False, called=None):
    """`...-tel6`'s loop before the start at the desk, from the wait's
    hook to the ECU's routine (`IDLE`): patch A, the frames' code, the
    clearing, bank 5's part, the trampoline, bank 8, back — on `flash`,
    an image `place()` made inside `with tel6():`. `burst`, `sent`,
    `since_call`, `in_pass` as `run_wait`; `cells` set over defaults
    (objects 9, 11, 12 valid with nothing new, 13 as `cells` says, the
    latch on bank 5). Returns (the Cpu, instructions run)."""
    base = {CTL0_2: 0x95, CTL1_2: 0x55, CTL0_3: 0x95, CTL1_3: 0x55,
            CTL0_4: 0x55, CTL1_4: 0x55, CTL0: 0x95, CTL1: 0x55,
            LATCH + 1: 0x35}
    data = _data6(flash, {**base, **cells}, kam)
    data[BURST] = burst
    data[TICK], data[TICK + 1] = tick & 0xFF, tick >> 8
    t = (tick + in_pass) & 0xFFFF
    data[TIMER1], data[TIMER1 + 1] = t & 0xFF, t >> 8
    data[STAMP] = ((t - since_call) & 0xFFFF) >> 8
    data[DATA] = sent
    cpu = _Banked(data, flash, again)
    pc, n = m96dis.logical(HOOK_WAIT), 0
    while True:
        n += cpu.run(pc, {IDLE, *CLEAR_CALLS}, limit=40000)
        if cpu.pc == IDLE:
            return cpu, n
        if called is None:
            raise RuntimeError(f"the code called {cpu.pc:04X}")
        called.append((cpu.pc, cpu.rw(FAULTS_END), cpu.sp))
        pc = cpu._pop()


def run_pass6(flash, cells, burst, kam=None):
    """`...-tel6`'s running part at the desk: from the dispatcher's jump
    into bank 8 (`HOOK_RUN`, the latch on bank 8) to bank 8's own first
    instruction. Returns (the Cpu, instructions run)."""
    data = _data6(flash, {LATCH + 1: 0x38, **cells}, kam)
    data[BURST] = burst
    cpu = _Banked(data, flash)
    return cpu, cpu.run(m96dis.logical(HOOK_RUN), {RUN_ENTRY}, limit=20000)


class Ecu6:
    """One `...-tel6` ECU through key cycles at the desk: its kept RAM
    (`kam`, and the ECU's own reset log) carried from boot to boot, the
    rest new at each; within a boot, the CAN controller's RAM (objects 10,
    12, 13, 15) carried from call to call. The loop before the start in
    the order of its time: `window()` a turn of the wait ahead of the
    next pair, in the status's window (`_late`); `burst()` the pair's
    chain (the clearing, bank 5's part, bank 8); `behind()` a turn of
    the wait behind that pair; `cycle()` one whole pass made of the
    three, every turn of its wait; `request()` a frame on `CLEAR_ID`
    then a burst; `run()` a pass of the running engine."""

    CAN = (OBJ - 0x10, 0xE900)           # objects 8-15: the controller's RAM kept in a boot
    CALL_AT = 3900                       # the send routine's call in the pass, us (README,
    #                                      *The first write*: about 3.9 ms)
    PASS = 10000                         # the loop's raster, us
    TURN = 200                           # one turn of the wait, us (the desk's: the checksum's
    #                                      slice was not timed)

    def __init__(self, flash, extra=None, kam=None):
        self.flash = flash
        self.extra = dict(extra or {})   # the maps' cells and anything else, every boot
        self.kam = bytearray(kam if kam is not None else bytes(KAM[1] - KAM[0]))
        self.log = {RESET_WHY: RESET_PLAIN, RESET_RUNS: 3, RESET_AT: 0x8C,
                    RESET_AT + 1: 0xC5, 0xC58C: RESET_PLAIN}
        self.boot()

    def boot(self, own_reset=None):
        """A reset: the controller's RAM and the registers new; `own_reset`
        a reason the ECU logged at this boot (0x0C1C4's ring), else none."""
        self.can = {}
        self.crank = False
        self.step = 0
        if own_reset is not None:
            self.log[RESET_RUNS] = 0
            at = 0xC58D
            self.log[RESET_AT], self.log[RESET_AT + 1] = at & 0xFF, at >> 8
            self.log[at] = own_reset
        else:
            self.log[RESET_RUNS] = (self.log.get(RESET_RUNS, 0) % 9) + 1
        self.writes = []
        return self

    def _cells(self, cells):
        return {**self.extra, **self.log, **self.can,
                CRANK[0]: (1 << CRANK[1]) if self.crank else 0, **cells}

    def counts(self, since_call, tick=0x4321):
        """The counts of 256 us the code reads `since_call` us after the
        send routine's call: TIMER1's high byte less the stamp's, as
        `run_wait6` sets the two."""
        x = (tick + self.CALL_AT) & 0xFFFF
        return ((((x + since_call) & 0xFFFF) >> 8) - (x >> 8)) & 0xFF

    def _keep(self, cpu):
        self.kam[:] = cpu.m[KAM[0]:KAM[1]]
        self.can = {a: cpu.m[a] for a in range(*self.CAN)}
        self.last = list(cpu.writes)
        if self.can[CTL1_4] == 0xE6:      # the controller sends it and clears TxRqst
            self.can[CTL1_4] = 0x55
        for a in (RESET_WHY, RESET_RUNS, RESET_AT, RESET_AT + 1):
            self.log[a] = cpu.m[a]
        self.writes += cpu.writes

    def burst(self, cells=None, frame=None, again=False, since_call=6000):
        """One burst before the start, the pair sent: the clearing (with
        `frame` in object 12 if given), bank 5's part, bank 8."""
        c = dict(cells or {})
        if frame is not None:
            c[CTL1_3] = 0x56
            c.update({DATA3 + k: b for k, b in enumerate(frame)})
        self.step = (self.step + 1) & 0xFF
        cpu, n = run_wait6(self.flash, self._cells(c), self.step & 0x0F,
                           (self.step - 1) & 0x0F, since_call=since_call,
                           in_pass=self.CALL_AT + since_call,
                           kam=self.kam, again=again)
        self._keep(cpu)
        self.n = n
        return cpu

    def window(self, cells=None, since_call=3500):
        """A turn of the wait ahead of the next burst's pair — the ECU's
        counter stepped, 0x6B0 not yet sent for it, `since_call` us since
        the send routine's call: under `SEND_AFTER` counts patch A leaves
        through `late`."""
        if self.counts(since_call) >= SEND_AFTER:
            raise ValueError("at 20 counts the wait's turn is the pair's (`burst`)")
        cpu, n = run_wait6(self.flash, self._cells(cells or {}), (self.step + 1) & 0x0F,
                           self.step & 0x0F, since_call=since_call,
                           in_pass=self.CALL_AT + since_call, kam=self.kam)
        self._keep(cpu)
        self.n = n
        return cpu

    def behind(self, cells=None, since_call=5600):
        """A turn of the wait behind the pair of the burst just sent."""
        cpu, n = run_wait6(self.flash, self._cells(cells or {}), self.step & 0x0F,
                           self.step & 0x0F, since_call=since_call,
                           in_pass=self.CALL_AT + since_call, kam=self.kam)
        self._keep(cpu)
        self.n = n
        return cpu

    def cycle(self, wait_from=1000, frame=None, again=False):
        """One whole pass of the loop before the start, every turn of its
        wait in the order of time: the send routine's call (the stamp; the
        ECU's counter steps), the wait turning from `wait_from` us after
        it, a turn every `TURN` — ahead of the pair (`window`), the pair's
        chain at the first turn with `SEND_AFTER` counts gone (`burst`,
        with `frame` in object 12), behind the pair to the pass's end
        (`behind`). `wait_from`: when the loop's own work behind the call
        is done; at 20 counts or later the pass has no window ahead of the
        pair. Returns [(us since the call, 'window' | 'chain' | 'behind')]
        for every turn that asked object 13 to send."""
        asked, t, paired = [], wait_from, False
        while self.CALL_AT + t < self.PASS or not paired:
            if paired:
                self.behind(since_call=t)
                where = "behind"
            elif self.counts(t) >= SEND_AFTER:
                self.burst(frame=frame, again=again, since_call=t)
                where, paired = "chain", True
            else:
                self.window(since_call=t)
                where = "window"
            if self.sent():
                asked.append((t, where))
            t += self.TURN
        return asked

    def request(self, data, again=False):
        cpu = self.burst(frame=data, again=again)
        return cpu

    def run(self, burst=1, cells=None):
        cpu, n = run_pass6(self.flash, self._cells(cells or {}), burst, kam=self.kam)
        self._keep(cpu)
        self.n = n
        return cpu

    def status(self):
        return bytes(self.can.get(DATA4 + k, 0) for k in range(8))

    def sent(self):
        """Whether the last run asked object 13 to send (E6 to control 1)."""
        return (CTL1_4, 0xE6) in self.last

    def kam_writes(self):
        """The last run's writes into `KAM`, in order."""
        return [(a, v) for a, v in self.last if KAM[0] <= a < KAM[1]]


#: cells set to values a wrong byte order or a wrong cell would show
DESK_CELLS = {0xCBF0: 0x34, 0xCBF1: 0x12, 0xCBF2: 0x78, 0xCBF3: 0x56,
              0xCBF4: 0xBC, 0xCBF5: 0x9A, 0xCBF6: 0xF0, 0xCBF7: 0xDE,
              BATCH: 0x28, CYL_REG: 2, COUNTING: 0x93, BAND: 0x01,
              0xA6: 0x1E, 0xC00D: 0x7C, 0xC829: 0x81, 0xC825: 0x7F,
              0xCDF7: 4, 0xCDF9: 0, 0xCDFB: 6, 0xCDFD: 1,
              0xC802: 0xCD, 0xC803: 0x80, 0xC816: 0x7D, 0xC817: 0xA4,
              0xCC06: 3, 0xCC08: 17, 0xCC0A: 0, 0xCC0C: 1}
DESK_FRAMES = {0: "34 12 78 56 EA 1E 6D", 1: "BC 9A F0 DE 7C 81 7F",
               2: "04 00 06 01 CD 80 7D", 3: "03 11 00 01 CD 80 A4"}


def checks(img=None):
    """The desk's checks: [(what, passed)]. With the original image, also
    the hooks' bytes, the erased flash and each opcode in the ECU's code."""
    out = []
    a, code = build()
    blank = place()
    ins = m96dis.disasm(blank, PATCH, PATCH + len(code))
    same = len(ins) == len(a.lines) and all(
        i.off - PATCH == off and (
            m96dis.logical(i.target) == a.target(to) and i.text.startswith(text)
            if to is not None else i.text == text)
        for i, (off, text, to) in zip(ins, a.lines))
    out.append((f"{len(code)} bytes read back through m96dis.py as the "
                f"{len(a.lines)} instructions written", same))
    back = m96dis.logical(HOOK_WAIT) + 3
    for page in range(4):
        burst = 0x0C + page
        cpu, n = run_wait(DESK_CELLS, burst, (burst - 1) & 0xFF)
        frame = bytes(cpu.m[DATA:DATA + 8])
        want = bytes([burst]) + bytes.fromhex(DESK_FRAMES[page])
        stray = sorted({w for w, _ in cpu.writes
                        if not OBJ <= w < OBJ + 15 and not Cpu.STACK - 8 <= w < Cpu.STACK})
        good = (frame == want and cpu.m[CTL1] == 0xE6 and cpu.top() == back
                and not stray)
        out.append((f"page {page}: {n} instructions, frame "
                    f"{frame.hex(' ').upper()}, control 1 {cpu.m[CTL1]:02X}, "
                    f"back to {cpu.top():04X}, nothing written outside the "
                    f"object", good))
    cpu, n = run_wait(DESK_CELLS, 5, 5)
    out.append((f"no burst since the last frame: {n} instructions, "
                f"{len(cpu.writes)} writes", not cpu.writes))
    edge = True
    for tick in (0x4321, 0x43FF, 0xF000, 0xFF80):
        for since in (0, 255, 19 * 256 - 1, 19 * 256 + 255, 20 * 256 + 255,
                      21 * 256, 12000):
            cpu, n = run_wait(DESK_CELLS, 5, 4, since_call=since, tick=tick)
            t = (tick + 7000) & 0xFFFF
            counts = ((t >> 8) - (((t - since) & 0xFFFF) >> 8)) & 0xFF
            sent = cpu.m[CTL1] == 0xE6
            edge &= sent == (counts >= SEND_AFTER) and (sent or not cpu.writes)
    out.append((f"sent from {SEND_AFTER} counts of 256 us after the send "
                f"routine's call and not before, wherever TIMER1 stands", edge))
    cpu, n = run_wait(DESK_CELLS, 6, 5, valid=False)
    order = [w for w, _ in cpu.writes if OBJ <= w < DATA][:8]
    obj = bytes(cpu.m[OBJ:DATA])
    good = (order == [ARB, ARB + 1, ARB + 2, ARB + 3, CFG, CTL1, CTL0, CTL1]
            and obj == bytes((0x95, 0xE6, CAN_ID >> 3, 0, 0, 0, 0x88))
            and cpu.m[DATA] == 6)
    out.append((f"the object not valid: set up first — identifier, "
                f"configuration, control 1, control 0 — then the frame "
                f"({n} instructions)", good))
    regs = {r: 0xA0 + (r & 0x0F) for r in range(0x04, 0x100)}
    cpu, n = run_send(0xC734, regs)
    wr = [(w, v) for w, v in cpu.writes if not Cpu.STACK - 8 <= w < Cpu.STACK]
    good = (wr == [(STAMP, 0xC7)] and cpu.sp == Cpu.STACK - 2
            and cpu.top() == m96dis.logical(HOOK_SEND) + 3
            and all(cpu.m[r] == v for r, v in regs.items()))
    out.append((f"patch B: {n} instructions, one write (TIMER1's high byte "
                f"to {STAMP:04X}), every register as it was, back to "
                f"{cpu.top():04X}", good))
    if img is not None:
        try:
            place(img)
            out.append(("the original holds the two calls and erased flash "
                        "where the patch goes", True))
        except ValueError as e:
            out.append((str(e), False))
        fac = collections.Counter(i.op for i in m96dis.disasm(img, HOOK_WAIT, PATCH - 0x10))
        mine = sorted({i.op for i in ins})
        rare = min(mine, key=lambda op: fac[op])
        out.append((f"each of the patch's {len(mine)} opcodes stands in the "
                    f"ECU's own code of the bank (the rarest, {rare:02X}, "
                    f"{fac[rare]} times)", all(fac[op] for op in mine)))
    return out + checks_pass(img) + checks_second(img) + checks_clear(img)


def _plain(cpu):
    """A run's writes outside the stack."""
    return [(w, v) for w, v in cpu.writes if not Cpu.STACK - 8 <= w < Cpu.STACK]


def checks_pass(img=None):
    """The same for the running engine's patch: [(what, passed)]."""
    out = []
    a, code = build_pass()
    blank = place(running=True)
    ins = m96dis.disasm(blank, PASS_PATCH, PASS_PATCH + len(code))
    same = len(ins) == len(a.lines) and all(
        i.off - PASS_PATCH == off and (
            m96dis.logical(i.target) == a.target(to) and i.text.startswith(text)
            if to is not None else i.text == text)
        for i, (off, text, to) in zip(ins, a.lines))
    out.append((f"the pass: {len(code)} bytes read back through m96dis.py "
                f"as the {len(a.lines)} instructions written", same))
    regs = {r: 0xA0 + (r & 0x0F) for r in range(0x04, 0x100) if r not in (TICK, TICK + 1)}
    regs.update({r: DESK_CELLS[r] for r in DESK_CELLS if r < 0x100})
    kept = [r for r in regs if r not in (F0, F1)]
    for page in range(4):
        burst = 0x0C + page
        cpu, n = run_pass(DESK_CELLS, burst, (burst - 1) & 0xFF, registers=regs)
        frame = bytes(cpu.m[DATA:DATA + 8])
        want = bytes([burst]) + bytes.fromhex(DESK_FRAMES[page])
        if page == 0:
            want = want[:7] + bytes([0])         # 40 us into the pass
        stray = sorted({w for w, _ in _plain(cpu) if not OBJ <= w < OBJ + 15})
        good = (frame == want and cpu.m[CTL1] == 0xE6 and not stray
                and cpu.sp == Cpu.STACK
                and all(cpu.m[r] == regs[r] for r in kept))
        out.append((f"the pass, page {page}: {n} instructions, frame "
                    f"{frame.hex(' ').upper()}, control 1 {cpu.m[CTL1]:02X}, "
                    f"on to {cpu.pc:04X} with the stack and every register "
                    f"but F0 / F1 as they were, nothing written outside the "
                    f"object", good))
    cpu, n = run_pass(DESK_CELLS, 5, 5, registers=regs)
    out.append((f"the pass, no burst since the last frame: {n} instructions, "
                f"{len(_plain(cpu))} writes, every register but none changed",
                not _plain(cpu) and cpu.sp == Cpu.STACK
                and all(cpu.m[r] == v for r, v in regs.items())))
    early = True
    for tick in (0x4321, 0x00FF, 0xFF80):
        for since in (0, 63, 64, 500, -64, -3000):
            cpu, n = run_pass(DESK_CELLS, 4, 3, since_tick=since, tick=tick)
            early &= cpu.m[DATA + 7] == ((since & 0xFFFF) >> 6) & 0xFF
    out.append(("the pass, page 0's last byte: TIMER1 less the tick in 64 us "
                "counts, 0xD1 for a pass started 3 ms early", early))
    cpu, n = run_pass(DESK_CELLS, 6, 5, valid=False)
    order = [w for w, _ in cpu.writes if OBJ <= w < DATA][:8]
    obj = bytes(cpu.m[OBJ:DATA])
    good = (order == [ARB, ARB + 1, ARB + 2, ARB + 3, CFG, CTL1, CTL0, CTL1]
            and obj == bytes((0x95, 0xE6, CAN_ID >> 3, 0, 0, 0, 0x88))
            and cpu.m[DATA] == 6)
    out.append((f"the pass, the object not valid: set up first, then the "
                f"frame ({n} instructions)", good))
    if img is not None:
        try:
            new = place(img, running=True)
        except ValueError as e:
            return out + [(str(e), False)]
        out.append(("the original holds the jump into the pass and erased "
                    "flash where its patch goes", True))
        first = m96dis.decode(img, PASS_BANK)
        out.append((f"the pass's first instruction loads F0 / F1 anew "
                    f"({first.text})", first.text == f"LD F0,{TIMER1:04X}[00]"))
        # the ECU's own dispatcher, from where a pass is certain to the
        # pass's first instruction: the original's and the patched one's
        both = True
        for bank in (0x34, 0x37, 0xF4):
            for burst, sent in ((9, 8), (9, 9)):
                ends = []
                for flash in (img, new):
                    cpu, n = run_pass(DESK_CELLS, burst, sent, registers=regs,
                                      img=flash, start=PASS_DECIDED, bank=bank)
                    ends.append((cpu, n))
                (was, n0), (now, n1) = ends
                wr = [(w, v) for w, v in _plain(now) if not OBJ <= w < OBJ + 15]
                both &= (wr == _plain(was) == [(LATCH, bank & 0xF0 | 6)]
                         and now.sp == was.sp == Cpu.STACK - 2
                         and now.top() == was.top() == bank
                         and all(now.m[r] == was.m[r] for r in range(0x04, 0x100)
                                 if r not in (F0, F1))
                         and (burst == sent) == (not [w for w, _ in _plain(now)
                                                      if OBJ <= w < OBJ + 15]))
        out.append((f"the ECU's own dispatcher from {PASS_DECIDED:05X} to the "
                    f"pass's first instruction, the original's {n0} "
                    f"instructions and the patched image's {n1}: the same "
                    f"bank written, the same word on the stack, every "
                    f"register but F0 / F1 the same", both))
        end = PASS_PATCH
        while img[end - 1] == 0xFF:
            end -= 1
        last = m96dis.decode(img, end - 1)
        out.append((f"bank 6's own code ends before the patch "
                    f"({last.off:05X}: {last.text}; erased from there to "
                    f"the bank's end, {PASS_BANK + 0x4000 - end} bytes)",
                    last.text == "RET" and all(b == 0xFF for b in
                                               img[end:PASS_BANK + 0x4000])))
        mine = sorted({i.op for i in ins})
        where = (("bank 6's", PASS_BANK, PASS_PATCH - 0x10),
                 ("the dispatcher's", 0x021E0, 0x02360),
                 ("bank 5's", HOOK_WAIT, PATCH - 0x10))
        found = collections.Counter()
        left = set(mine)
        for name, lo, hi in where:
            got = {i.op for i in m96dis.disasm(img, lo, hi)} & left
            found[name] = len(got)
            left -= got
        out.append((f"each of the pass patch's {len(mine)} opcodes stands in "
                    f"the ECU's own code: "
                    + ", ".join(f"{n} in {name}" for name, n in found.items() if n),
                    not left))
    return out


#: the second frame's cells, the same way
DESK_CELLS2 = {0x4E: 0x9A, 0x4F: 0x02, 0xCD70: 0x55, 0xCD71: 0x1B, 0xB9: 0x08,
               0x7F: 0x58, 0x7E: 0x5A, IDLE_SPARK: 0x63,
               0xCA92: 0x10, 0xCA93: 0x27, 0x9C: 0xC3, 0x9A: 0x5C, 0x5D: 0x4E,
               0xC5: 0x41, 0xC4: 0x02,
               0xCEA8: 0x4A, 0xCEA9: 0x80, 0xC4CE: 0x5E, 0xC4CF: 0x78,
               0xCC18: 0x18, 0xCC19: 0x01, 0xC86D: 0xFD,
               0xCDB4: 0x10, 0xCDB5: 0x00, 0xCDB6: 0x17, 0xCDB7: 0x00,
               0xCDB8: 0x38, 0xCDB9: 0x01, 0xCDBA: 0xFF, 0xCDBB: 0x07,
               0xC804: 0x05, 0xC873: 0x02,
               0xD3A5: 0x40, 0xD224: 0xF8, 0xCD24: 0x34, 0xCD25: 0x12,
               0xC126: 0x81, 0xC51D: 0x65, 0xC128: 0xA0,
               0xD158: 0x52, 0xD280: 0x01, 0xD159: 0x43, 0xD288: 0x00,
               0xCD2A: 0x77, 0xCD2B: 0x03, RUN_TIME: 0x3C, RUN_TIME + 1: 0x0B}
DESK_FRAMES2 = {0: "9A 02 55 1B 08 58 5A", 1: "10 27 C3 5C 4E 41 02",
                2: "4A 80 5E 78 18 01 FD", 3: "02 02 27 FF 05 02 3C",
                4: "9A 02 55 1B 08 58 5A", 5: "00 FF 2A 00 00 00 00",
                6: "40 F8 34 12 81 65 A0", 7: "52 01 43 00 77 03 0B"}


def desk_frame2(page, timed=False):
    """b1 to b7 of the second frame's `page` from the desk's cells.
    `timed`: `TIMED` stands — on `...-tel4`'s code b6 of pages 0 and 4
    is then `IDLE_SPARK`'s, on `...-tel3`'s the ignition byte either
    way."""
    want = bytearray.fromhex(DESK_FRAMES2[page])
    if _TEL4 and timed and page in (0, 4):
        want[5] = DESK_CELLS2[IDLE_SPARK]
    return bytes(want)


#: three records for the fault page: (the entry, bytes 1, 2 and 7)
DESK_FAULTS = ((0x6A, 0xC1, 0xC1, 3), (0x04, 0x84, 0x00, 1), (0x70, 0x42, 0x00, 9))
DESK_CLEARED = 0x2A               # the desk's count of clearings: page 5's b3 above


def desk_record(i, record):
    """The 16 bytes of the desk's record `i`: the entry and bytes 1, 2
    and 7 as given, every other byte telling its record and its place."""
    entry, b1, b2, b7 = record
    out = bytearray((0x1D * (i + 1) + 7 * k) & 0xFF for k in range(16))
    out[0], out[1], out[2], out[7] = entry, b1, b2, b7
    return bytes(out)


def desk_codes(entry):
    """A table of codes for the desk, nothing of the ECU's: an entry's
    five bytes, each telling its entry and its place."""
    return bytes([(3 * entry + 1) & 0xFF] + [(7 * entry + 0x11 * j) & 0xFF
                                             for j in (1, 2, 3, 4)])


def fault_cells(records, shown=0xFF, table=desk_codes, end=None, cleared=DESK_CLEARED):
    """The cells of a fault memory holding `records` — (entry, byte 1,
    byte 2, byte 7) each, the other bytes `desk_record()`'s — with
    `shown` b2 of the fault page sent last, `table(entry)` the five
    bytes of an entry's codes and `cleared` the clearings' count."""
    cells = {SHOWN: shown, CLEARED: cleared}
    for e in range(CODES_N):
        for j, b in enumerate(table(e)):
            cells[CODES + 5 * e + j] = b
    for i, record in enumerate(records):
        for k, b in enumerate(desk_record(i, record)):
            cells[FAULTS + 16 * i + k] = b
    if end is None:
        end = FAULTS + 16 * len(records)
    cells[FAULTS_END], cells[FAULTS_END + 1] = end & 0xFF, end >> 8
    return cells


def fault_page(records, shown, table=desk_codes, end=None, cleared=DESK_CLEARED):
    """What the fault page must carry, written out in Python — the
    record's part by VCDS's own reader (0x2C1F2-0x2C2A7), the two parts
    after it the record's own bytes: (the frame's bytes 1 to 7, b2 then
    sent). A record comes in three frames running, then the next one;
    with none the page carries the clearings' count."""
    n = (len(records) if end is None else (end - FAULTS) >> 4
         if FAULTS <= end <= FAULTS_END else 0)
    if not n:
        return bytes((0, NO_FAULT, cleared, 0, 0, 0, 0)), shown
    b2 = (shown + 0x40) & 0xFF
    if b2 >= 0xC0:
        b2 = (b2 & 0x3F) + 1
    if b2 & 0x3F >= n:
        b2 = 0
    i, part = b2 & 0x3F, b2 >> 6
    rec = desk_record(i, records[i])
    if part == 1:
        return bytes((n, b2, rec[8], rec[9], rec[10], rec[11], rec[4])), b2
    if part == 2:
        return bytes((n, b2, rec[12], rec[13], rec[14], rec[15], rec[0])), b2
    entry, b1 = rec[0], rec[1]
    hi = lo = 0
    if entry < CODES_N and b1 & 0x0F:
        row = table(entry)
        hi = row[0]
        lo = row[4 - min(k for k in range(4) if b1 >> k & 1)]
    return bytes((n, b2, hi, lo, b1, rec[2], rec[7])), b2


def checks_second(img=None):
    """The same for the second frame, 0x6B1 — both parts with its code
    behind them: [(what, passed)]. With the original image, also the
    erased flash, the table VCDS's reader uses and every code in it."""
    out = []
    blank = place(second=True)
    lines = 0
    for name, at, build_it in (("before the start", PATCH2, build2),
                               ("the pass", PASS_PATCH2, build_pass2)):
        a, code = build_it()
        ins = m96dis.disasm(blank, at, at + len(code))
        same = len(ins) == len(a.lines) and all(
            i.off - at == off and (
                m96dis.logical(i.target) == a.target(to) and i.text.startswith(text)
                if to is not None else i.text == text)
            for i, (off, text, to) in zip(ins, a.lines))
        lines = len(a.lines)
        out.append((f"0x6B1, {name}: {len(code)} bytes at {at:05X} read back "
                    f"through m96dis.py as the {len(a.lines)} instructions "
                    f"written", same))
    moved = {off: (old.hex().upper(), new.hex().upper())
             for off, (old, new) in second_jumps().items()}
    first = (bytes(blank[PATCH:PATCH + 404]), bytes(blank[PASS_PATCH:PASS_PATCH + 376]))
    plain = place(running=True)
    behind = max(PATCH2 + 0x400, CLEAR_PATCH + len(build_clear()[1]))
    differ = [off for off in range(0x40000) if blank[off] != plain[off]
              and not PATCH2 <= off < behind
              and not PASS_PATCH2 <= off < PASS_PATCH2 + 0x400]
    out.append((f"0x6B0's code as `...-tel2` has it but for one jump's two "
                f"bytes in each part ({', '.join(f'{o:05X}' for o in differ)}); "
                f"the hooks the same three",
                len(differ) == 4 and len(moved) == 2 and len(first[0]) == 404
                and all(o in (j + 1, j + 2) for o in differ for j in moved
                        if j <= o <= j + 2)))
    cells = {**DESK_CELLS, **DESK_CELLS2, **fault_cells(())}
    mine = lambda w: (OBJ <= w < OBJ + 15 or OBJ2 <= w < OBJ2 + 15  # noqa: E731
                      or w == SHOWN)
    back = m96dis.logical(HOOK_WAIT) + 3
    regs = {r: 0xA0 + (r & 0x0F) for r in range(0x04, 0x100) if r not in (TICK, TICK + 1)}
    regs.update({r: v for r, v in cells.items() if r < 0x100})
    kept = [r for r in regs if r not in (F0, F1)]
    most = {}
    for part in ("wait", "pass"):
        good, counts, alone = True, [], []
        for burst in range(8, 16):
            page = burst & 7
            if part == "wait":
                cpu, n = run_wait(cells, burst, burst - 1, second=True)
                n0 = run_wait(cells, burst, burst - 1)[1]
                home = cpu.top() == back
            else:
                cpu, n = run_pass(cells, burst, burst - 1, registers=regs, second=True)
                n0 = run_pass(cells, burst, burst - 1, registers=regs)[1]
                home = (cpu.pc == PASS_ENTRY and cpu.sp == Cpu.STACK
                        and all(cpu.m[r] == regs[r] for r in kept))
            one = bytes(cpu.m[DATA:DATA + 8])
            two = bytes(cpu.m[DATA2:DATA2 + 8])
            want1 = bytes([burst]) + bytes.fromhex(DESK_FRAMES[burst & 3])
            if burst & 3 == 0:
                want1 = want1[:7] + one[7:]          # the time in the pass
            timed = (regs if part == "pass" else cells).get(TIMED[0], 0) >> TIMED[1] & 1
            want2 = bytes([burst]) + desk_frame2(page, timed)
            stray = sorted({w for w, _ in _plain(cpu) if not mine(w)})
            good &= (one == want1 and two == want2 and home and not stray
                     and cpu.m[CTL1] == 0xE6 and cpu.m[CTL1_2] == 0xE6
                     and cpu.m[CTL0_2] == 0x95)
            counts.append(n)
            alone.append(n0)
        most[part] = (max(counts), max(alone))
        out.append((f"0x6B1, {part}: every page's frame behind 0x6B0's, the "
                    f"same counter in both, {min(counts)} to {max(counts)} "
                    f"instructions for the two ({min(alone)} to {max(alone)} "
                    f"for 0x6B0 alone; the wait's with the look at object "
                    f"12), nothing written outside the two "
                    f"objects and {SHOWN:04X}", good))
    quiet = True
    for part in ("wait", "pass"):
        if part == "wait":
            cpu, n = run_wait(cells, 5, 5, second=True)
        else:
            cpu, n = run_pass(cells, 5, 5, registers=regs, second=True)
        quiet &= not _plain(cpu)
    out.append(("0x6B1: no burst since the last frame, no write in either part", quiet))
    cpu, n = run_wait({**cells, CTL0_2: 0x55}, 9, 8, second=True)
    order = [w for w, _ in cpu.writes if OBJ2 <= w < DATA2][:8]
    obj = bytes(cpu.m[OBJ2:DATA2])
    out.append(("0x6B1, the object not valid: set up first — identifier "
                f"{obj[2]:02X} {obj[3]:02X} ({(obj[2] << 3 | obj[3] >> 5):03X}), "
                "configuration, control 1, control 0 — then the frame",
                order == [ARB_2, ARB_2 + 1, ARB_2 + 2, ARB_2 + 3, CFG_2, CTL1_2,
                          CTL0_2, CTL1_2]
                and obj == bytes((0x95, 0xE6, CAN_ID2 >> 3, (CAN_ID2 & 7) << 5,
                                  0, 0, 0x88))
                and (obj[2] << 3 | obj[3] >> 5) == CAN_ID2))
    # ---- the fault page
    good, steps = True, []
    shown = 0xFF
    for turn in range(20):               # three records, round and round
        c = {**cells, **fault_cells(DESK_FAULTS, shown)}
        cpu, n = run_wait(c, 13, 12, second=True)
        want, shown = fault_page(DESK_FAULTS, shown)
        good &= (bytes(cpu.m[DATA2 + 1:DATA2 + 8]) == want and cpu.m[SHOWN] == shown
                 and shown == (turn % 3) << 6 | (turn // 3) % 3)
        steps.append(n)
        run = run_pass(c, 13, 12, registers=regs, second=True)[0]
        good &= bytes(run.m[DATA2 + 1:DATA2 + 8]) == want and run.m[SHOWN] == shown
    out.append((f"the fault page: three records come round, each in three "
                f"frames running — the record with its code from the table "
                f"by its lowest kind and its bytes 1, 2 and 7; its bytes 8 "
                f"to 11 and 4; its bytes 12 to 15 and 0 ({max(steps)} "
                f"instructions at most for the two frames)", good))
    good = True
    for records, end, shown0 in (((), None, 7), (DESK_FAULTS, FAULTS - 16, 0),
                                 (DESK_FAULTS, FAULTS_END + 16, 0),
                                 (DESK_FAULTS[:1], None, 0), (DESK_FAULTS[:1], None, 29),
                                 (DESK_FAULTS[:1], None, 0x40), (DESK_FAULTS[:1], None, 0x80),
                                 (DESK_FAULTS[:2], None, 0x81), (DESK_FAULTS[:2], None, 0x42),
                                 (DESK_FAULTS * 10, None, 28), (DESK_FAULTS * 10, None, 29),
                                 (DESK_FAULTS * 10, None, 0x9D), (DESK_FAULTS * 10, None, 0x5D),
                                 (DESK_FAULTS * 10, None, 0xBF), (DESK_FAULTS * 10, None, 0x7F),
                                 (DESK_FAULTS * 10, None, 0xFF), (DESK_FAULTS * 10, None, 0xC5),
                                 (DESK_FAULTS * 10, FAULTS_END, 200)):
        c = {**cells, **fault_cells(records, shown0, end=end)}
        cpu, n = run_wait(c, 5, 4, second=True)
        want, shown = fault_page(records, shown0, end=end)
        good &= bytes(cpu.m[DATA2 + 1:DATA2 + 8]) == want
        good &= cpu.m[SHOWN] == shown and not [w for w, _ in _plain(cpu) if not mine(w)]
    out.append(("the fault page: an empty memory, a pointer below the list "
                "or beyond its room (no record: 00 FF, the clearings' count "
                "and four noughts), one "
                "record, two, thirty, the list shorter than the record shown "
                "last, a wild b2 kept from before — each as the page's rule "
                "written out, the list's own bounds as VCDS's reader", good))
    good = True
    for entry in (0, 1, CODES_N - 1, CODES_N, 0xFF):
        for b1 in range(0, 0x100, 5):
            rec = ((entry, b1, 0x5A, 0xA5),)
            cpu, n = run_wait({**cells, **fault_cells(rec)}, 5, 4, second=True)
            good &= bytes(cpu.m[DATA2 + 1:DATA2 + 8]) == fault_page(rec, 0xFF)[0]
    out.append((f"the fault page: every kind's bit chooses its byte of the "
                f"entry, the lowest first; no kind, or an entry beyond the "
                f"table's {CODES_N}, gives code 0000", good))
    if img is not None:
        try:
            place(img, second=True)
            out.append(("the original holds erased flash where the second "
                        "frame's code goes, in both banks", True))
        except ValueError as e:
            out.append((str(e), False))
        reader = [i.text for i in m96dis.disasm(img, 0x2C22C, 0x2C239)]
        out.append((f"VCDS's fault reader takes its codes where the page "
                    f"does ({'; '.join(reader)})",
                    reader == ["MULUB F0,#05", f"ADD F0,#{CODES:04X}",
                               f"CMP F0,#{CODES + 5 * CODES_N:04X}", "JNC 2C248"]))
        real = lambda e: bytes(img[CODES + 5 * e:CODES + 5 * e + 5])  # noqa: E731
        good, seen = True, set()
        for entry in range(CODES_N):
            for kind in (1, 2, 4, 8, 0x0A, 0x0F):
                rec = ((entry, 0x40 | kind, 0, 1),)
                cpu, n = run_wait({**cells, **fault_cells(rec, table=real)}, 5, 4,
                                  second=True)
                got = bytes(cpu.m[DATA2 + 1:DATA2 + 8])
                good &= got == fault_page(rec, 0xFF, table=real)[0]
                seen.add(got[2:4])
        out.append((f"the fault page on the image's own table: all "
                    f"{CODES_N} entries by each kind, {len(seen)} different "
                    f"codes, each the one VCDS's reader would send", good))
        # the ECU's own dispatcher into the pass, as for `...-tel2`
        new = place(img, second=True)
        both, n0, n1 = True, 0, 0
        for bank in (0x34, 0x37, 0xF4):
            for burst, sent in ((13, 12), (9, 9)):
                c = {**cells, **fault_cells(DESK_FAULTS)}
                was, n0 = run_pass(c, burst, sent, registers=regs, img=img,
                                   start=PASS_DECIDED, bank=bank)
                now, n1 = run_pass(c, burst, sent, registers=regs, img=new,
                                   start=PASS_DECIDED, bank=bank)
                both &= ([(w, v) for w, v in _plain(now) if not mine(w)]
                         == _plain(was) == [(LATCH, bank & 0xF0 | 6)]
                         and now.sp == was.sp == Cpu.STACK - 2
                         and now.top() == was.top() == bank
                         and all(now.m[r] == was.m[r] for r in range(0x04, 0x100)
                                 if r not in (F0, F1))
                         and (burst == sent) == (not [w for w, _ in _plain(now)
                                                      if mine(w)]))
        out.append((f"the ECU's own dispatcher from {PASS_DECIDED:05X} to the "
                    f"pass's first instruction on the image with both frames: "
                    f"the same bank written, the same word on the stack, every "
                    f"register but F0 / F1 the same", both))
        mine_ops = sorted({i.op for i in m96dis.disasm(blank, PATCH2,
                                                       PATCH2 + len(build2()[1]))})
        where = (("bank 5's", HOOK_WAIT, PATCH - 0x10), ("bank 6's", PASS_BANK, PASS_PATCH - 0x10),
                 ("bank B's", 0x2C000, 0x2F000))
        left, found = set(mine_ops), collections.Counter()
        for name, lo, hi in where:
            got = {i.op for i in m96dis.disasm(img, lo, hi)} & left
            found[name] = len(got)
            left -= got
        out.append((f"each of the second frame's {len(mine_ops)} opcodes stands "
                    f"in the ECU's own code: "
                    + ", ".join(f"{n} in {name}" for name, n in found.items() if n),
                    not left))
    return out


def checks_clear(img=None):
    """The clearing over CAN on the desk: [(what, passed)]. The ECU's
    four routines are stood in for (`run_wait`'s `called`); with the
    original image, the code is held to the ECU's own clearing and
    receiving as well."""
    out = []
    blank = place(second=True)
    a, code = build_clear()
    ins = m96dis.disasm(blank, CLEAR_PATCH, CLEAR_PATCH + len(code))
    same = len(ins) == len(a.lines) and all(
        i.off - CLEAR_PATCH == off and (
            m96dis.logical(i.target) == a.target(to) and i.text.startswith(text)
            if to is not None else i.text == text)
        for i, (off, text, to) in zip(ins, a.lines))
    out.append((f"the clearing: {len(code)} bytes at {CLEAR_PATCH:05X} read back "
                f"through m96dis.py as the {len(a.lines)} instructions written; "
                f"{(CLEAR_PATCH | 0x3FFF) + 1 - CLEAR_PATCH - len(code)} bytes of "
                f"the bank left", same))
    pass_text = [t for _, t, _ in build_pass2()[0].lines]
    out.append(("the running engine's pass holds none of it: no call, object "
                "12 not named", not any(
                    t.startswith("LCALL") or f"{OBJ3 >> 4:03X}" in t for t in pass_text)))
    base = {**DESK_CELLS, **DESK_CELLS2, **fault_cells(DESK_FAULTS)}
    back = m96dis.logical(HOOK_WAIT) + 3
    frames = lambda w: OBJ <= w < OBJ + 15 or OBJ2 <= w < OBJ2 + 15 or w == SHOWN  # noqa: E731
    mine = lambda cpu: [(w, v) for w, v in _plain(cpu) if not frames(w)]  # noqa: E731
    key = {DATA3 + k: b for k, b in enumerate(CLEAR_KEY)}
    # nothing came
    called = []
    cpu, n = run_wait(base, 9, 8, second=True, called=called)
    out.append((f"object 12 valid and no frame: nothing written, no call "
                f"({n} instructions with the two frames)",
                not mine(cpu) and not called and cpu.top() == back))
    # the object not valid: set up, as the ECU sets up its own
    called = []
    cpu, n = run_wait({**base, **key, CTL0_3: 0x55, CTL1_3: 0x56, CLEARED: 9},
                      9, 8, second=True, called=called)
    obj = bytes(cpu.m[OBJ3:DATA3])
    out.append((f"object 12 not valid: set up to receive {CLEAR_ID:03X} — "
                f"identifier {obj[2]:02X} {obj[3]:02X}, configuration "
                f"{obj[6]:02X}, the count at 0, control 1 {obj[1]:02X}, control 0 "
                f"{obj[0]:02X}, in that order — and nothing cleared in that pass",
                [w for w, _ in mine(cpu)] == [ARB_3, ARB_3 + 1, ARB_3 + 2, ARB_3 + 3,
                                              CFG_3, CLEARED, CTL1_3, CTL0_3]
                and obj == bytes((0x95, 0x55, CLEAR_ID >> 3, 0, 0, 0, 0x80))
                and cpu.m[CLEARED] == 0 and not called and cpu.top() == back))
    # a frame that is not the key
    good, tried = True, 0
    wrong = [bytes(8), bytes(CLEAR_KEY[::-1]), CLEAR_KEY[:7] + b"\x00",
             b"\x00" + CLEAR_KEY[1:]]
    wrong += [CLEAR_KEY[:k] + bytes([CLEAR_KEY[k] ^ 1 << bit]) + CLEAR_KEY[k + 1:]
              for k in range(8) for bit in range(8)]
    for data in wrong:
        called = []
        c = {**base, CTL1_3: 0x56, **{DATA3 + k: b for k, b in enumerate(data)}}
        cpu, n = run_wait(c, 9, 8, second=True, called=called)
        good &= (mine(cpu) == [(CTL1_3, 0x55)] and not called and cpu.top() == back
                 and bytes(cpu.m[DATA3:DATA3 + 8]) == data)
        tried += 1
    out.append((f"a frame that is not the key ({tried} tried: every bit of it "
                f"changed in turn, noughts, the key backwards): taken — "
                f"control 1 back to 55 — and nothing else", good))
    # the key
    called = []
    cpu, n = run_wait({**base, **key, CTL1_3: 0x56}, 9, 8, second=True, called=called)
    after = [w for w, _ in mine(cpu)]
    ret = m96dis.logical(CLEAR_PATCH) + [off for off, t, _ in a.lines
                                         if t == "LCALL"][0]
    out.append((f"the key: control 1 back to 55, the key's first byte "
                f"zeroed, the list's end ({FAULTS_END:04X}) put to its start "
                f"({FAULTS:04X}), then {', '.join(f'{r:05X}' for r in CLEAR_CALLS)} "
                f"called in that order with the way back on the stack, the "
                f"count one more ({DESK_CLEARED:02X} to {cpu.m[CLEARED]:02X}), and "
                f"on to the ECU's routine with the stack as it was",
                after == [CTL1_3, DATA3, FAULTS_END, FAULTS_END + 1, CLEARED]
                and [r for r, _, _ in called] == list(CLEAR_CALLS)
                and all(end == FAULTS and sp == Cpu.STACK - 4 for _, end, sp in called)
                and cpu.m[CLEARED] == DESK_CLEARED + 1 and cpu.m[DATA3] == 0
                and cpu.m[CTL1_3] == 0x55 and cpu.rw(FAULTS_END) == FAULTS
                and cpu.top() == back and cpu.sp == Cpu.STACK - 2
                and ret > 0))
    # the page that follows shows the count (the desk's routines empty nothing: by the model)
    c = {**base, **fault_cells(()), CLEARED: DESK_CLEARED + 1}
    cpu, n = run_wait(c, 5, 4, second=True)
    out.append(("the fault page with the memory empty then carries the "
                "count in b3", bytes(cpu.m[DATA2 + 1:DATA2 + 8])
                == fault_page((), 0xFF, cleared=DESK_CLEARED + 1)[0]))
    # another frame while the key is read
    called = []
    cpu, n = run_wait({**base, **key, CTL1_3: 0x56}, 9, 8, second=True,
                      called=called, again=True)
    out.append(("another frame come while the key is read: nothing cleared "
                "in that pass, the frame still there for the next",
                not called and cpu.m[CTL1_3] == 0x56 and cpu.m[CLEARED] == DESK_CLEARED
                and bytes(cpu.m[DATA3:DATA3 + 8]) == CLEAR_KEY and cpu.top() == back))
    # no burst since the last frame: the code is not reached at all
    called = []
    cpu, n = run_wait({**base, **key, CTL1_3: 0x56}, 9, 9, second=True, called=called)
    out.append(("no burst since the last frame: object 12 not looked at",
                not _plain(cpu) and not called))
    if img is not None:
        theirs = [i.text for i in m96dis.disasm(img, CLEAR_AS, CLEAR_AS + 21)]
        at = [off for off, t, _ in a.lines if t.startswith(f"LD {F0:02X},#")][0]
        ours = [i.text for i in m96dis.disasm(blank, CLEAR_PATCH + at,
                                              CLEAR_PATCH + at + 21)]
        out.append((f"the six instructions of the clearing are the generic "
                    f"reader's own at {CLEAR_AS:05X} ({'; '.join(theirs)})",
                    ours == theirs and len(theirs) == 6))
        vcds = [i.text for i in m96dis.disasm(img, 0x2C2E8, 0x2C310)]
        out.append(("VCDS's clearing (bank B, 2C2E8) calls the same four in "
                    "the same order",
                    [t for t in vcds if t.startswith("LCALL")][:4]
                    == [f"LCALL {r:05X}" for r in CLEAR_CALLS]))
        row = bytes(img[0x06A0:0x06A8])           # object 5, 0x440: the ECU's own
        out.append((f"object 12 is set up as the ECU's table sets up its own "
                    f"receive object for 440 ({row[:7].hex(' ').upper()}): the "
                    f"same controls and configuration, the identifier's low "
                    f"bytes 0 as in every row",
                    (row[0], row[1], row[6]) == (0x95, 0x55, 0x80)
                    and (row[2] << 3) == 0x440 and not any(row[3:6])
                    and all(not any(img[r + 3:r + 6]) for r in range(0x0680, 0x06C0, 8))))
        took = [i.text for i in m96dis.disasm(img, 0x15CB8, 0x15CCA)]
        out.append((f"a frame is taken as the ECU takes its own "
                    f"({'; '.join(took)})",
                    took == ["LDB F0,E851[00]", "JBS F0,1,15CC2", "SJMP 15D0C",
                             "LDB F0,#55", "STB F0,E851[00]"]))
        ops = sorted({i.op for i in ins})
        own = {i.op for i in m96dis.disasm(img, HOOK_WAIT, PATCH - 0x10)}
        out.append((f"each of the clearing's {len(ops)} opcodes stands in bank "
                    f"5's own code", set(ops) <= own))
        seen = set()
        for r in range(0x0680, 0x06C0, 8):
            seen.add(img[r + 2] << 3)
        out.append((f"the ECU's own identifiers ({', '.join(f'{i:03X}' for i in sorted(seen))}) "
                    f"and the telemetry's two leave {CLEAR_ID:03X} free",
                    CLEAR_ID not in seen | {CAN_ID, CAN_ID2}))
    return out


#: The desk's four maps for `...-tel5`: their addresses at `CYL_PTRS`, the
#: byte of each one's row of 1,000 rpm (`MAP_IDLE`) -- cyl2860's four.
DESK_MAPS = {1: 0x92CC, 3: 0xBE0A, 4: 0xBE4C, 2: 0xBE8E}
DESK_IDLE = (130, 136, 134, 128)            # firing order 1, 3, 4, 2


def desk_maps():
    """The cells of `DESK_MAPS`: the four addresses and the four bytes."""
    out = {}
    for i, (c, at) in enumerate(DESK_MAPS.items()):
        out[CYL_PTRS + 2 * i], out[CYL_PTRS + 2 * i + 1] = at & 0xFF, at >> 8
        out[at + MAP_IDLE] = DESK_IDLE[i]
    return out


def listing_fuel():
    """`...-tel5`'s code as `m96dis.py` reads it back: the clearing's
    two new ways out and the selection behind it in bank 5, the wrapper
    in bank 7."""
    with tel5():
        img = place(second=True)
        a, code = build_clear()
        at = CLEAR_PATCH + [off for off, t, to in a.lines if to == "fuel"][0]
        fuel = CLEAR_PATCH + a.labels["fuel"] - m96dis.logical(CLEAR_PATCH)
        bank5 = (m96dis.listing(img, at, at + 6) + "\n...\n"
                 + m96dis.listing(img, fuel, CLEAR_PATCH + len(code)))
    w = bytearray(b"\xff" * 0x40000)
    wc = build_wrap()[1]
    w[WRAP:WRAP + len(wc)] = wc
    return bank5 + "\n\n" + m96dis.listing(bytes(w), WRAP, WRAP + len(wc))


def checks_fuel(img=None):
    """`...-tel5`'s selection on the desk, bank 5: [(what, passed)]. The
    wrapper in bank 7 is run on the ECU's own lookup by `cylfuel.py code
    --image ORIG --recipe NAME` (`cylfuel.check_select`); here its code
    is read back. With the original image, each opcode is held to bank
    5's and bank 7's own code and the identifier to the ECU's own."""
    out = []
    with tel5():
        blank = place(second=True)
        a, code = build_clear()
        ins = m96dis.disasm(blank, CLEAR_PATCH, CLEAR_PATCH + len(code))
        same = len(ins) == len(a.lines) and all(
            i.off - CLEAR_PATCH == off and (
                m96dis.logical(i.target) == a.target(to) and i.text.startswith(text)
                if to is not None else i.text == text)
            for i, (off, text, to) in zip(ins, a.lines))
        left = (CLEAR_PATCH | 0x3FFF) + 1 - CLEAR_PATCH - len(code)
        out.append((f"the clearing and the selection: {len(code)} bytes at "
                    f"{CLEAR_PATCH:05X} read back through m96dis.py as the "
                    f"{len(a.lines)} instructions written; {left} bytes of the "
                    f"bank left", same and left >= 0))
        w, wc = build_wrap()
        wimg = bytearray(b"\xff" * 0x40000)
        wimg[WRAP:WRAP + len(wc)] = wc
        wins = m96dis.disasm(bytes(wimg), WRAP, WRAP + len(wc))
        wsame = len(wins) == len(w.lines) and all(
            i.off - WRAP == off and (
                m96dis.logical(i.target) == w.target(to) and i.text.startswith(text)
                if to is not None else i.text == text)
            for i, (off, text, to) in zip(wins, w.lines))
        out.append((f"the wrapper: {len(wc)} bytes at {WRAP:05X} read back as "
                    f"the {len(w.lines)} instructions written; "
                    f"{0x20000 - WRAP - len(wc)} bytes of bank 7 left", wsame))
        pass_text = [t for _, t, _ in build_pass2()[0].lines]
        out.append(("the running engine's pass names neither object 13 nor the "
                    "state", not any(f"{OBJ4 >> 4:03X}" in t for t in pass_text)))
        base = {**DESK_CELLS, **DESK_CELLS2, **fault_cells(DESK_FAULTS), **desk_maps()}
        back = m96dis.logical(HOOK_WAIT) + 3
        mine = lambda cpu: [(w, v) for w, v in _plain(cpu)  # noqa: E731
                            if not (OBJ <= w < OBJ + 15 or OBJ2 <= w < OBJ2 + 15
                                    or w == SHOWN)]
        obj13 = lambda cpu: {a: cpu.m[a] for a in range(OBJ4, OBJ4 + 15)}  # noqa: E731
        state = lambda cpu: bytes(cpu.m[DATA4:DATA4 + 8])  # noqa: E731
        # set up at a reset
        cpu, n = run_wait({**base, CTL0_4: 0x55}, 9, 8, second=True)
        writes = [w for w, _ in mine(cpu)]
        image = state3(DESK_IDLE)
        out.append((f"object 13 not valid (every reset): set up to send "
                    f"{CAN_ID3:03X} -- identifier {cpu.m[ARB_4]:02X} "
                    f"{cpu.m[ARB_4 + 1]:02X}, configuration {cpu.m[CFG_4]:02X}, "
                    f"control 1 55 -- its state the maps' own four through "
                    f"{CYL_PTRS:04X} ({state(cpu).hex(' ').upper()}: not active, "
                    f"both numbers 0, the sum's complement), control 0 95 last; "
                    f"nothing sent off the 16th burst",
                    writes[:6] == [ARB_4, ARB_4 + 1, ARB_4 + 2, ARB_4 + 3, CFG_4, CTL1_4]
                    and writes[-1] == CTL0_4 and cpu.m[CTL0_4] == 0x95
                    and cpu.m[CTL1_4] == 0x55 and state(cpu) == image
                    and (cpu.m[ARB_4] << 3 | cpu.m[ARB_4 + 1] >> 5) == CAN_ID3
                    and cpu.m[CFG_4] == 0x88 and cpu.top() == back
                    and set(writes) <= set(range(OBJ4, OBJ4 + 15))))
        ready = obj13(cpu)
        ready[CTL1_4] = 0x55
        # every burst
        cpu, n = run_wait({**base, **ready}, 9, 8, second=True)
        quiet = not mine(cpu) and cpu.top() == back
        cpu, n0 = run_wait({**base, **ready}, 0, 15, second=True)
        out.append((f"object 13 valid, no request: nothing written off the 16th "
                    f"burst; on it ({n0} instructions) control 1 E6 alone -- the "
                    f"status sent every 160 ms",
                    quiet and mine(cpu) == [(CTL1_4, 0xE6)] and state(cpu) == image))

        def ask(data, st=None, burst=9, again=False):
            cells = {**base, **ready, CTL1_3: 0x56,
                     **{DATA3 + k: b for k, b in enumerate(data)}}
            if st is not None:
                cells.update({DATA4 + k: b for k, b in enumerate(st)})
            return run_wait(cells, burst, (burst - 1) & 15, second=True, again=again)

        moved = (132, 138, 134, 126)
        cpu, n = ask(request3(FUEL_SET, moved, 7))
        took = [w for w, _ in mine(cpu)]
        out.append((f"a SET in range ({n} instructions): b2-b6 copied to "
                    f"{STAGE:04X}-{STAGE + 4:04X} first, the status held (FB), "
                    f"the four taken, active, both numbers 7, the sum's "
                    f"complement, sent at once (E6): {state(cpu).hex(' ').upper()}",
                    state(cpu) == state3(moved, True, 7, 7)
                    and cpu.m[CTL1_4] == 0xE6 and took[0] == CTL1_3
                    and took[1:6] == [STAGE + 4, STAGE + 3, STAGE + 2, STAGE + 1, STAGE]
                    and took[6] == CTL1_4 and cpu.top() == back
                    and set(took) <= {CTL1_3, CTL1_4, *range(STAGE, STAGE + 5),
                                      *range(DATA4, DATA4 + 8)}))
        st = state(cpu)
        good, tried = True, 0
        for what, data in (
                ("number 0", request3(FUEL_SET, moved, 1)[:6] + b"\x00\x00"),
                ("operation 3", bytes((FUEL_KEY, 3)) + bytes(moved) + b"\x08\x00"),
                ("operation 0", bytes((FUEL_KEY, 0)) + bytes(moved) + b"\x08\x00"),
                *((f"byte {k + 1} at {v}", request3(
                    FUEL_SET, moved[:k] + (v,) + moved[k + 1:], 8))
                  for k in range(4) for v in (FUEL_LOW - 1, FUEL_HIGH + 1, 0, 255))):
            cpu, n = ask(data, st)
            num = data[6]
            good &= (state(cpu) == state3(moved, True, num, 7, rejected=True)
                     and cpu.m[CTL1_4] == 0xE6 and cpu.top() == back)
            tried += 1
        out.append((f"a request refused ({tried} tried: number 0, operations 0 "
                    f"and 3, each byte at {FUEL_LOW - 1}, {FUEL_HIGH + 1}, 0 and "
                    f"255): the four and the number accepted stay, the number "
                    f"taken and the refused bit set, sent at once", good))
        cpu, n = ask(request3(FUEL_SET, (128,) * 4, 7), st)
        out.append(("the number accepted last, again (whatever its bytes): "
                    "nothing changes, the status sent at once",
                    state(cpu) == st and cpu.m[CTL1_4] == 0xE6))
        ends = (FUEL_LOW, FUEL_HIGH, FUEL_LOW, FUEL_HIGH)
        cpu, n = ask(request3(FUEL_SET, ends, 9), st)
        out.append((f"the range's ends ({FUEL_LOW}, {FUEL_HIGH}) taken",
                    state(cpu) == state3(ends, True, 9, 9)))
        refused = state3(moved, True, 8, 7, rejected=True)
        cpu, n = ask(request3(FUEL_RESTORE, (), 10), refused)
        out.append(("a RESTORE: the maps' own four, not active, the refused bit "
                    "gone, both numbers its",
                    state(cpu) == state3(DESK_IDLE, False, 10, 10)
                    and cpu.m[CTL1_4] == 0xE6))
        cpu, n = ask(request3(FUEL_SET, moved, 11), st, again=True)
        out.append(("another frame come while a request is read: nothing taken, "
                    "the status not touched, the frame left for the next pass",
                    state(cpu) == st and cpu.m[CTL1_3] == 0x56
                    and cpu.m[CTL1_4] == 0x55))
        good = True
        for data in (bytes(8), b"G" + bytes(request3(FUEL_SET, moved, 12))[1:],
                     b"\xff" * 8):
            cpu, n = ask(data, st)
            good &= (mine(cpu) == [(CTL1_3, 0x55)] and state(cpu) == st
                     and cpu.top() == back)
        out.append(("a frame whose b0 is neither 'C' nor 'F': taken and dropped "
                    "as before, the state untouched", good))
        called = []
        cells = {**base, **ready, CTL1_3: 0x56,
                 **{DATA3 + k: b for k, b in enumerate(CLEAR_KEY)},
                 **{DATA4 + k: b for k, b in enumerate(st)}}
        cpu, n = run_wait(cells, 9, 8, second=True, called=called)
        out.append(("the key CLRFAULT clears as before -- the four routines, the "
                    "count one more -- and leaves the selection as it was",
                    [r for r, _, _ in called] == list(CLEAR_CALLS)
                    and cpu.m[CLEARED] == DESK_CLEARED + 1 and state(cpu) == st))
        cpu, n = ask(request3(FUEL_SET, moved, 13), st, burst=5)
        out.append(("a request is looked at on any burst, not the 16th alone",
                    state(cpu)[1] == 13))
    with tel4():
        old = build_clear()[0]
    with tel5():
        new = build_clear()[0]
    four = [t for _, t, _ in old.lines]
    at = [k for k, (_, t, to) in enumerate(new.lines) if to == "request"][0]
    five = [t for _, t, _ in new.lines[:at] + new.lines[at + 1:len(four) + 1]]
    jumps = [(t, to) for (_, t, to) in old.lines if to is not None]
    jumps5 = [(t, to) for (_, t, to) in new.lines[:at] + new.lines[at + 1:len(four) + 1]
              if to is not None]
    moved = [(a, b) for a, b in zip(jumps, jumps5) if a != b]
    out.append((f"`...-tel4`'s clearing stands instruction for instruction in "
                f"`...-tel5`'s ({len(four)} of them), one jump put in behind "
                f"its way out; of its jumps only the way out goes elsewhere "
                f"(IDLE to the selection's status) and the key's first byte's "
                f"(to the request), the selection's {len(new.lines) - len(four) - 1} "
                f"instructions behind",
                four == five and len(moved) == 2
                and moved[0][1] == ("LJMP", "fuel")
                and moved[1][1] == ("JNE", "other")))
    if img is not None:
        own5 = {i.op for i in m96dis.disasm(img, HOOK_WAIT, PATCH - 0x10)}
        own7 = ({i.op for i in m96dis.disasm(img, 0x1C000, 0x1F000)}
                | {i.op for i in m96dis.disasm(img, 0x3CC9, 0x3D9D)})
        with tel5():
            ops5 = sorted({i.op for i in m96dis.disasm(
                place(second=True), CLEAR_PATCH, CLEAR_PATCH + len(build_clear()[1]))})
        ops7 = sorted({i.op for i in wins})
        out.append((f"each of the selection's {len(ops5)} opcodes stands in bank "
                    f"5's own code, each of the wrapper's {len(ops7)} in bank 7's "
                    f"or the lookup's own (03CC9: its NEG, MULU, DIVU and RET "
                    f"on 1C as the wrapper's)",
                    set(ops5) <= own5 and set(ops7) <= own7))
        seen = {img[r + 2] << 3 | img[r + 3] >> 5 for r in range(0x0680, 0x06C0, 8)}
        out.append((f"the ECU's own identifiers and the telemetry's three leave "
                    f"{CAN_ID3:03X} free", CAN_ID3 not in seen | {CAN_ID, CAN_ID2, CLEAR_ID}))
        nobody = all(not (img[k] == 0xD0 and img[k + 1] == 0xE8)
                     and not (img[k] == 0xD7 and img[k + 1] == 0xE8)
                     for k in range(0x2000, 0x3C000))
        out.append(("no code of the ECU's own names object 13's control or "
                    "data bytes by address (E8D0, E8D7)", nobody))
    return out


#: the brief's six status frames (the audit's tel6 brief, *Read-only test
#: frames*), release 0x2A, the image's own four 130 136 134 128
TEL6_FRAMES = {
    "boot on the image": "60 2A 82 88 86 80 00 D0",
    "SAVE A accepted, request 9": "62 2A 80 88 86 82 09 B8",
    "A locked after the start": "66 2A 80 88 86 82 09 CD",
    "the next boot, the crank still for 2 s": "62 2A 80 88 86 82 00 87",
    "the next boot, before that": "66 2A 80 88 86 82 00 F2",
    "TEMP F accepted, request 10": "61 2A 82 80 82 80 0A 22",
}
DESK_A, DESK_F, DESK_B = (128, 136, 134, 130), (130, 128, 130, 128), (128, 138, 134, 128)


def _readback(flash, a, at, n):
    """Whether `n` bytes at `at` read back through m96dis.py as `a`'s lines."""
    ins = m96dis.disasm(flash, at, at + n)
    return len(ins) == len(a.lines) and all(
        i.off - at == off and (
            m96dis.logical(i.target) == a.target(to) and i.text.startswith(text)
            if to is not None else i.text == text)
        for i, (off, text, to) in zip(ins, a.lines))


def listing_tel6(full=True):
    """`...-tel6`'s code as `m96dis.py` reads it back: bank 5's part
    behind the clearing, the trampoline, bank 8 (not with `full` False:
    the README's, which names bank 8's parts instead), the wrapper."""
    with tel6():
        img = place(second=True)
        a, code = build_clear()
        at = CLEAR_PATCH + a.labels["taken"] - m96dis.logical(CLEAR_PATCH)
        out = [m96dis.listing(img, at, CLEAR_PATCH + len(code)),
               m96dis.listing(img, TRAMP, TRAMP + len(build_tramp()[1]))]
        if full:
            out.append(m96dis.listing(img, SEL, SEL + len(build_sel()[1])))
        w = bytearray(b"\xff" * 0x40000)
        wc = build_wrap()[1]
        w[WRAP:WRAP + len(wc)] = wc
        out.append(m96dis.listing(bytes(w), WRAP, WRAP + len(wc)))
    return "\n\n".join(out)


def _boot_state(flash, kam, extra, own_reset=None):
    """The status a boot on `kam` makes, and the ECU after it."""
    ecu = Ecu6(flash, extra, kam)
    if own_reset is not None:
        ecu.boot(own_reset)
    ecu.burst()
    return ecu.status(), ecu


def checks_tel6(img=None):
    """`...-tel6` on the desk: [(what, passed)]. The wrapper in bank 7
    is run on the ECU's own lookup by `cylfuel.py code --image ORIG
    --recipe NAME` (`cylfuel.check_select`); here every other part, on
    the interpreter with the banks switched as the latch names them. With
    the original image: each place erased, the hook's bytes, each opcode
    in the ECU's own code, the window named by no instruction."""
    out = []
    with tel6():
        flash = place(second=True)
        own = DESK_IDLE
        maps = desk_maps()
        compat, release = DESK_DATA6[:2], DESK_DATA6[2]
        # ---- the code as written
        parts = [("bank 5's part behind the clearing", build_clear(), CLEAR_PATCH,
                  (CLEAR_PATCH | 0x3FFF) + 1),
                 ("the trampoline", build_tramp(), TRAMP, 0x06D00),
                 ("bank 8's part", build_sel(), SEL, 0x24000)]
        for what, (a, code), at, end in parts:
            out.append((f"{what}: {len(code)} bytes at {at:05X} read back through "
                        f"m96dis.py as the {len(a.lines)} instructions written; "
                        f"{end - at - len(code)} bytes left before {end:05X}",
                        _readback(flash, a, at, len(code)) and at + len(code) <= end))
        w, wc = build_wrap()
        wimg = bytearray(b"\xff" * 0x40000)
        wimg[WRAP:WRAP + len(wc)] = wc
        out.append((f"the wrapper: {len(wc)} bytes at {WRAP:05X} read back as the "
                    f"{len(w.lines)} instructions written; {0x20000 - WRAP - len(wc)} "
                    f"bytes of bank 7 left", _readback(bytes(wimg), w, WRAP, len(wc))))
        text = " ".join(t for _, t, _ in w.lines)
        out.append(("the wrapper reads the format 6 status: TEMP (61) or SAVED (62), "
                    "the lock and refused bits masked (F3), no sum",
                    "ANDB F1,#F3" in text and "CMPB F1,#61" in text
                    and "CMPB F1,#62" in text and "ADDB" not in text))
        # ---- CRC-8 as the code reckons it
        a = build_sel()[0]
        data = _data6(flash, {LATCH + 1: 0x38, F2: 0x00, F2 + 1: 0x71, F4: 9})
        data[0x7100:0x7109] = b"123456789"
        cpu = _Banked(data, flash)
        cpu._push(0xFFFF)
        cpu.run(a.labels["crc"], {0xFFFF}, limit=2000)
        vectors = [bytes.fromhex(v) for v in TEL6_FRAMES.values()]
        out.append((f"CRC-8/SMBUS: '123456789' gives F4 by `crc8` and by the code's own "
                    f"routine ({cpu.m[F5]:02X}); the brief's six frames whole, and every "
                    f"one of their 384 single-bit changes not",
                    crc8(b"123456789") == 0xF4 and cpu.m[F5] == 0xF4
                    and all(crc8(v[:7]) == v[7] for v in vectors)
                    and all(crc8(bytes(b ^ (1 << k) if i == j else b
                                        for i, b in enumerate(v))[:7])
                            != bytes(b ^ (1 << k) if i == j else b
                                     for i, b in enumerate(v))[7]
                            for v in vectors for j in range(8) for k in range(8))))
        # ---- the owner's case, frame by frame
        seen = {}
        ecu = Ecu6(flash, maps)
        ecu.burst()
        seen["boot on the image"] = ecu.status()
        boot_sent = ecu.sent()
        ecu.window()
        first = ecu.sent()
        ecu.request(request6(OP_SAVE, DESK_A, 9))
        seen["SAVE A accepted, request 9"] = ecu.status()
        chain_sent = ecu.sent()
        ecu.crank = True
        ecu.burst()
        seen["A locked after the start"] = ecu.status()
        ecu.run(burst=3)
        ecu.boot()
        ecu.burst()
        seen["the next boot, before that"] = ecu.status()
        for _ in range(QUIET):
            ecu.burst()
        seen["the next boot, the crank still for 2 s"] = ecu.status()
        ecu.request(request6(OP_SET, DESK_F, 10))
        seen["TEMP F accepted, request 10"] = ecu.status()
        good = all(seen[k] == bytes.fromhex(v) for k, v in TEL6_FRAMES.items())
        out.append(("the owner's case on the desk, release 2A: "
                    + "; ".join(f"{k} {seen[k].hex(' ').upper()}" for k in TEL6_FRAMES)
                    + " -- each the brief's frame byte for byte", good))
        out.append(("the boot's burst and a request's ask nothing of object 13 themselves "
                    "(bank 8 only says a status is due); the wait's next turn in the "
                    "window ahead of the pair sends it", not boot_sent and not chain_sent
                    and first))
        # ---- the status's cadence: the loop pass by pass, every turn of its wait
        def passes(wait_from, n=100, at=None):
            e6 = Ecu6(flash, maps)
            seen = []
            for k in range(n):
                w = wait_from(k) if callable(wait_from) else wait_from
                frame = at.get(k) if at else None
                for t, where in e6.cycle(wait_from=w, frame=frame):
                    seen.append((k, e6.step & 0x0F, e6.counts(t), where))
            return e6, seen

        e6, seen = passes(1000)
        due = [k for k in range(100) if (k + 1) & 0x0F == PRE_STEP]
        out.append((f"every 16th burst, 100 passes run turn by turn, the wait turning "
                    f"ahead of the pair: the boot's status in the first pass's window, "
                    f"then one on each burst {PRE_STEP} — {len(due)} of them — each at "
                    f"{LATE_FROM} counts, in the window, none behind the pair, none twice "
                    f"(release 1: the boot's, the first burst {PRE_STEP}'s, and no more)",
                    seen == [(0, 1, LATE_FROM, "window")]
                    + [(k, PRE_STEP, LATE_FROM, "window") for k in due]))
        e6, seen = passes(5300)
        out.append((f"the same where the loop's own work leaves no window ahead of the "
                    f"pair (the wait turning from 21 counts): the boot's status behind "
                    f"the second pass's pair, then one on each burst {PRE_STEP}, asked by "
                    f"that burst's chain right behind the pair — never none, never twice",
                    seen == [(1, 2, 21, "chain")]
                    + [(k, PRE_STEP, 21, "chain") for k in due]))
        e6, seen = passes(lambda k: 5300 if k % 3 else 1000)
        out.append(("passes with a window and without it mixed (two in three without): "
                    "still one status for each burst due, in the window where that pass "
                    "has one, behind the pair where it has none",
                    [(k, b) for k, b, _, _ in seen] == [(0, 1)] + [(k, PRE_STEP) for k in due]
                    and all(where == ("chain" if k % 3 else "window")
                            for k, _, _, where in seen)))
        good = True
        for wait_from, where, first in ((1000, "window", LATE_FROM), (5300, "chain", 21)):
            e6, seen = passes(wait_from, n=12, at={5: request6(OP_SET, DESK_F, 3)})
            good &= (seen == [(0 if where == "window" else 1, 1 if where == "window" else 2,
                               first, where), (6, 7, first, where)]
                     and e6.status() == state6(DESK_F, SRC_TEMP, release, 3))
        out.append(("a request's answer: judged in its burst's chain, the status at the "
                    "next burst — in its window, or behind its pair where it has none — "
                    "once", good))
        e6 = Ecu6(flash, maps)
        e6.burst()
        edges = []
        for us, want in ((2300, False), (2500, True)):
            e6.window(since_call=us)
            edges.append((e6.counts(us), e6.sent() == want))
        e6.request(request6(OP_SET, DESK_F, 3))
        e6.behind()
        held = not e6.sent() and e6.can[PENDING] == 1
        e6.window(since_call=4900)
        edges.append((e6.counts(4900), e6.sent()))
        e6.window(since_call=4950)
        out.append((f"the window's ends: nothing at {LATE_FROM - 1} counts, sent at "
                    f"{LATE_FROM} and at {LATE_TO - 1}; a status due is not sent by the "
                    f"wait's turns behind the pair (it waits for the next burst), and not "
                    f"a second time by the window's next turn",
                    edges == [(LATE_FROM - 1, True), (LATE_FROM, True), (LATE_TO - 1, True)]
                    and held and not e6.sent() and e6.can[PENDING] == 0))
        text = " ".join(t for _, t, _ in build_clear()[0].lines)
        out.append((f"nothing is kept from one status to the next but the byte that says "
                    f"one is due: bank 5's part writes {PENDING:04X}, {FRAME:04X} and "
                    f"object 13's control 1 alone, and release 1's note of the burst "
                    f"({SPARE6:04X}) is named by no instruction",
                    f"{SPARE6:04X}"[2:] + f"{SPARE6:04X}"[:2] not in build_clear()[1].hex().upper()
                    and f"{SPARE6:04X}"[2:] + f"{SPARE6:04X}"[:2]
                    not in build_sel()[1].hex().upper()))
        ecu.boot()
        ecu.burst()
        out.append(("TEMP lasts to the key: the next boot (no start between) is SAVED A "
                    "again, unlocked at once (the crank never turned)",
                    ecu.status() == state6(DESK_A, SRC_SAVED, release)))
        ecu.request(request6(OP_SET, DESK_F, 1))
        ecu.request(request6(OP_RESTORE, None, 2))
        r = ecu.status()
        ecu.boot()
        ecu.burst()
        out.append(("RESTORE while TEMP masks a saved choice: IMAGE now and at the next "
                    "boot", r == state6(own, SRC_IMAGE, release, 2)
                    and ecu.status() == state6(own, SRC_IMAGE, release)))
        ecu.request(request6(OP_SAVE, own, 3))
        s_img = ecu.status()
        ecu.boot()
        ecu.burst()
        out.append(("the image's own four saved: SAVED, told from IMAGE by its source, "
                    "the same four", s_img == state6(own, SRC_SAVED, release, 3)
                    and ecu.status() == state6(own, SRC_SAVED, release)))
        # ---- what is refused, dropped or answered again
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.request(request6(OP_SAVE, DESK_A, 9))
        st = ecu.status()
        kam = bytes(ecu.kam)
        dropped = []
        tel5_set = request3(FUEL_SET, DESK_F, 7)
        for what, frame in (
                ("number 0", request6(OP_SET, DESK_F, 0)),
                ("a CRC one off", request6(OP_SET, DESK_F, 12)[:7]
                 + bytes(((request6(OP_SET, DESK_F, 12)[7] + 1) & 0xFF,))),
                ("tel5's SET as tel5 sends it", tel5_set),
                ("another frame come meanwhile", None)):
            if frame is None:
                ecu.request(request6(OP_SET, DESK_F, 13), again=True)
            else:
                ecu.request(frame)
            dropped.append(ecu.status() == st and bytes(ecu.kam) == kam
                           and not ecu.kam_writes())
        out.append(("dropped, nothing answered, nothing written: number 0, a CRC not "
                    "whole, tel5's SET as tel5 sends it (b7 no CRC), a frame another "
                    "overtook while it was read", all(dropped)))
        ecu.request(request6(OP_SET, DESK_F, 9))
        out.append(("the number processed last again, whatever its bytes: nothing "
                    "judged, the status due again (PENDING)",
                    ecu.status() == st and ecu.can[PENDING] == 1))
        good, tried = True, 0
        for what, op, four in (
                ("tel5's SET with a CRC", FUEL_SET, DESK_F),
                ("tel5's RESTORE with a CRC", FUEL_RESTORE, None),
                ("operation 64", 0x64, DESK_F),
                *((f"byte {k + 1} at {v}", OP_SET, DESK_A[:k] + (v,) + DESK_A[k + 1:])
                  for k in range(4) for v in (FUEL_LOW - 1, FUEL_HIGH + 1, 0, 255)),
                *((f"SAVE, byte {k + 1} at {v}", OP_SAVE, DESK_A[:k] + (v,) + DESK_A[k + 1:])
                  for k in range(4) for v in (FUEL_LOW - 1, FUEL_HIGH + 1)),
                ("four at 140 (560)", OP_SET, (140,) * 4),
                ("SAVE four at 137 (548)", OP_SAVE, (137,) * 4),
                ("four at 124 and one 123", OP_SET, (124, 124, 124, 123)),
                ("RESTORE with a byte", OP_RESTORE, (0, 0, 1, 0))):
            tried += 1
            n = 20 + tried
            ecu.request(request6(op, four, n))
            good &= (ecu.status() == state6(DESK_A, SRC_SAVED, release, n, rejected=True)
                     and bytes(ecu.kam) == kam and ecu.can[PENDING] == 1)
        out.append((f"refused ({tried} tried: tel5's two operations with a CRC, operation "
                    f"64, each byte at {FUEL_LOW - 1}, {FUEL_HIGH + 1}, 0 and 255 for SET "
                    f"and the first two for SAVE, four over {SUM_HIGH}, a byte under "
                    f"{FUEL_LOW}, RESTORE with a byte): the four and the source stay, the "
                    f"number processed and the refused bit set, nothing written", good))
        ends = (124, 124, 124, 124)
        ecu.request(request6(OP_SET, ends, 60))
        e1 = ecu.status()
        top = (136, 136, 136, 136)
        ecu.request(request6(OP_SET, top, 61))
        out.append((f"the ends taken: four at 124 ({SUM_LOW}), four at 136 ({SUM_HIGH}); "
                    f"an accepted request clears the refused bit",
                    e1 == state6(ends, SRC_TEMP, release, 60)
                    and ecu.status() == state6(top, SRC_TEMP, release, 61)))
        # ---- the locks
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.crank = True
        ecu.request(request6(OP_SET, DESK_F, 5))
        crank = ecu.status() == state6(own, SRC_IMAGE, release, 5, locked=True,
                                       rejected=True)
        ecu.crank = False
        ecu.request(request6(OP_SET, DESK_F, 6))
        held = ecu.status() == state6(own, SRC_IMAGE, release, 6, locked=True,
                                      rejected=True)
        out.append(("once the crank turns (8C bit 3) a request is refused and the status "
                    "locked; the crank still again, still locked: the mark stands",
                    crank and held and ecu.kam[MARK - KAM[0]] == RUN))
        for _ in range(QUIET - 2):
            ecu.burst()
        before = ecu.status()[0] & LOCKED
        ecu.burst()
        ecu.burst()
        ecu.request(request6(OP_SET, DESK_F, 7))
        out.append((f"the mark cleared after {QUIET} bursts of a still crank (2 s), not "
                    f"before; then a request is judged",
                    before and ecu.status() == state6(DESK_F, SRC_TEMP, release, 7)
                    and ecu.kam[MARK - KAM[0]] == 0))
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.boot(own_reset=0x25)
        for _ in range(QUIET + 20):
            ecu.burst()
        ecu.request(request6(OP_SET, DESK_F, 8))
        own_held = ecu.status() == state6(own, SRC_IMAGE, release, 8, locked=True,
                                          rejected=True)
        ecu.boot()
        for _ in range(QUIET + 1):
            ecu.burst()
        ecu.request(request6(OP_SET, DESK_F, 9))
        out.append(("a reset the ECU logged itself (0x0C1C4's ring: 25, its software "
                    "watchdog): locked through the whole boot, the crank still or not; "
                    "the next plain boot unlocks after 2 s",
                    own_held and ecu.status() == state6(DESK_F, SRC_TEMP, release, 9)))
        ecu = Ecu6(flash, maps)
        ecu.log.update({RESET_RUNS: 0, RESET_AT: 0x8A, RESET_AT + 1: 0xC5, 0xC58A: 0})
        ecu.log[RESET_RUNS] = 0
        cpu = run_wait6(flash, ecu._cells({RESET_RUNS: 0}), 1, 0, kam=ecu.kam)[0]
        ecu2 = Ecu6(flash, maps)
        cpu2 = run_wait6(flash, ecu2._cells({RESET_RUNS: 0, RESET_AT: 0,
                                             RESET_AT + 1: 0}), 1, 0, kam=ecu2.kam)[0]
        out.append(("the log as the ECU's own init leaves it (0x0C480: count 0, the "
                    "ring nought at C58A) reads as a logged reset: that one boot "
                    "locked; a pointer outside the ring (kept RAM cleared) reads as none",
                    cpu.m[ST_FLAGS] & LOCKED and not cpu2.m[ST_FLAGS] & LOCKED))
        # ---- the running engine
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.request(request6(OP_SET, DESK_F, 4))
        st = ecu.status()
        regs = {F2: 0x11, F2 + 1: 0x22, F4: 0x33, F5: 0x44, F6: 0x55, F7: 0x66, F0: 0x77}
        cpu = ecu.run(burst=3, cells=regs)
        locked_once = (ecu.status() == state6(DESK_F, SRC_TEMP, release, 4, locked=True)
                       and not ecu.sent())
        kept = all(cpu.m[r] == v for r, v in regs.items() if r != F0) \
            and cpu.sp == Cpu.STACK
        cpu = ecu.run(burst=RUN_STEP)
        step = ecu.sent() and [a for a, _ in ecu.last] == [MARK, CTL1_4]
        out.append((f"the first pass of the running engine locks the status and seals it "
                    f"again ({st.hex(' ').upper()} -> {ecu.status().hex(' ').upper()}), "
                    f"F2-F7 and the stack as they came; after it each pass writes the mark "
                    f"alone, and on burst {RUN_STEP} of 16 control 1 E6 -- every 160 ms",
                    locked_once and kept and step))
        ecu.can[CTL0_4] = 0x55             # the ECU's set-up after a bus-off
        ecu.run(burst=5)
        back = ecu.can[CTL0_4] == 0x95 and ecu.status() == state6(
            DESK_F, SRC_TEMP, release, 4, locked=True)
        ecu.can[CTL0_4] = 0x55
        ecu.can[DATA4 + 3] ^= 1
        ecu.run(burst=RUN_STEP)
        out.append(("object 13 cleared by the ECU's own set-up while running: set up again "
                    "with its data as they stood when they are a whole format 6 status; "
                    "with a byte changed, left alone and nothing sent",
                    back and ecu.can[CTL0_4] == 0x55 and not ecu.sent()
                    and not [a for a, _ in ecu.last if OBJ4 <= a < OBJ4 + 15]))
        # ---- the window: foreign bytes, battery loss, corrupt and old records
        clean = bytes(KAM[1] - KAM[0])
        st, ecu = _boot_state(flash, clean, maps)
        out.append(("a window of noughts (a clean install, or the ECU's own clearing "
                    "after a battery loss): IMAGE, writable",
                    st == state6(own, SRC_IMAGE, release) and ecu.can[OURS] == OURS_KEY))
        good = True
        for off in (RECORD, 15, 0x1F, 0x21, 0x7F):
            k = bytearray(clean)
            k[off] = 0x40
            st, ecu = _boot_state(flash, k, maps)
            ecu.request(request6(OP_SAVE, DESK_A, 3))
            ecu.request(request6(OP_SET, DESK_F, 4))
            good &= (ecu.status() == state6(own, SRC_FALLBACK, release, 4, locked=True,
                                            rejected=True)
                     and bytes(ecu.kam) == bytes(k) and not ecu.kam_writes())
            ecu.run(burst=RUN_STEP)
            good &= not ecu.kam_writes()
        for mark in (0x01, 0xFF):
            k = bytearray(clean)
            k[MARK - KAM[0]] = mark
            st, ecu = _boot_state(flash, k, maps)
            good &= st[0] & 3 == SRC_FALLBACK and ecu.can[OURS] != OURS_KEY
        out.append(("a byte of the window outside the records and the mark not nought, "
                    "or the mark neither 0 nor A5: FALLBACK, locked, every request "
                    "refused and nothing ever written there, the running engine's mark "
                    "included", good))
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.request(request6(OP_SAVE, DESK_A, 1))
        one = bytes(ecu.kam)
        good, n = True, 0
        for i in range(RECORD):
            for k in range(8):
                bad = bytearray(one)
                bad[i] ^= 1 << k
                stt, e = _boot_state(flash, bad, maps)
                n += 1
                py = evaluate6(bad, compat)
                good &= stt[0] & 3 == SRC_FALLBACK and py[0] == SRC_FALLBACK
                if bad[0] == 0:            # put out of use: as nothing kept
                    good &= False
        out.append((f"a whole SAVE record with any one of its {n} bits changed: FALLBACK "
                    f"(never the record, never IMAGE as if nothing were kept), the code "
                    f"and `evaluate6` alike", good))
        other = bytes((compat[0] ^ 0x80, compat[1]))
        old = bytearray(clean)
        old[0:RECORD] = record6(KIND_SAVE, DESK_A, 1, other)
        st, ecu = _boot_state(flash, old, maps)
        ecu.request(request6(OP_SAVE, DESK_B, 2))
        rec = ecu.status()
        st2, _ = _boot_state(flash, ecu.kam, maps)
        out.append(("a record made under another calibration: FALLBACK with the image's "
                    "four, never its own; a SAVE then puts it out of use and stands",
                    st == state6(own, SRC_FALLBACK, release)
                    and rec == state6(DESK_B, SRC_SAVED, release, 2)
                    and st2 == state6(DESK_B, SRC_SAVED, release)))
        same = bytearray(clean)
        same[0:RECORD] = record6(KIND_SAVE, DESK_A, 7, compat)
        same[16:16 + RECORD] = record6(KIND_SAVE, DESK_B, 7, compat)
        half = bytearray(same)
        half[16:16 + RECORD] = record6(KIND_SAVE, DESK_B, 7 + 128, compat)
        st, _ = _boot_state(flash, same, maps)
        st2, _ = _boot_state(flash, half, maps)
        out.append(("two whole records of one generation, or 128 apart: FALLBACK",
                    st[0] & 3 == SRC_FALLBACK and st2[0] & 3 == SRC_FALLBACK))
        # ---- generations
        good = True
        for g in (1, 126, 127, 128, 254, 255):
            k = bytearray(clean)
            k[0:RECORD] = record6(KIND_SAVE, DESK_A, g, compat)
            st, ecu = _boot_state(flash, k, maps)
            ecu.request(request6(OP_SAVE, DESK_B, 1))
            nxt = ecu.kam[16 + R_GEN]
            st2, ecu = _boot_state(flash, ecu.kam, maps)
            ecu.request(request6(OP_SAVE, DESK_F, 2))
            st3, _ = _boot_state(flash, ecu.kam, maps)
            good &= (nxt == (g % 255) + 1 and st2 == state6(DESK_B, SRC_SAVED, release)
                     and st3 == state6(DESK_F, SRC_SAVED, release)
                     and ecu.kam[R_GEN] == (nxt % 255) + 1)
        out.append(("each SAVE takes the other record and the next generation, 255 to 1 "
                    "(never 0), and the newer stands across every wrap (from 1, 126, 127, "
                    "128, 254, 255)", good))
        # ---- a write broken off at every byte
        starts = {"nothing kept": clean}
        e = Ecu6(flash, maps)
        e.burst()
        e.request(request6(OP_SAVE, DESK_A, 1))
        starts["A saved"] = bytes(e.kam)
        e.request(request6(OP_SAVE, DESK_B, 2))
        starts["A then B saved"] = bytes(e.kam)
        e.request(request6(OP_RESTORE, None, 3))
        starts["B then RESTORE"] = bytes(e.kam)
        k = bytearray(starts["A saved"])
        k[16:16 + RECORD] = record6(KIND_SAVE, DESK_B, 2, compat)
        k[16 + 6] ^= 1
        starts["A, and B corrupt"] = bytes(k)
        good, cuts = True, 0
        for name, kam in starts.items():
            was, _ = _boot_state(flash, kam, maps)
            for op, four in ((OP_SAVE, DESK_F), (OP_RESTORE, None)):
                ecu = Ecu6(flash, maps, kam)
                ecu.burst()
                ecu.request(request6(op, four, 5))
                now = ecu.status()
                writes = ecu.kam_writes()
                ok_now = now[6] == 5 and not now[0] & REJECTED
                want = state6(DESK_F if op == OP_SAVE else own,
                              SRC_SAVED if op == OP_SAVE else SRC_IMAGE, release)
                after, _ = _boot_state(flash, ecu.kam, maps)
                good &= ok_now and after == want
                for cut in range(len(writes) + 1):
                    k = bytearray(kam)
                    for a, v in writes[:cut]:
                        k[a - KAM[0]] = v
                    st, _ = _boot_state(flash, k, maps)
                    cuts += 1
                    plain = lambda s: s[:1] + s[2:6]  # noqa: E731
                    allowed = {plain(was), plain(want)}
                    if name == "A, and B corrupt":   # uncertain before: the image's four
                        allowed.add(plain(state6(own, SRC_IMAGE, release)))
                    good &= plain(st) in allowed
        out.append((f"a SAVE and a RESTORE broken off after every one of their writes "
                    f"({cuts} cuts from five starting windows): each next boot the state "
                    f"before or the state after, never a third; from a corrupt window the "
                    f"image's four on the way (both records put out of use first)", good))
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.request(request6(OP_SAVE, DESK_A, 1))
        w = [a - KAM[0] for a, _ in ecu.kam_writes()]
        good = w[0] == 0 and w[-1] == 0 and ecu.kam_writes()[-1][1] == MAGIC \
            and sorted(set(w)) == list(range(RECORD))
        out.append((f"a record is written first byte nought, the other nine, the first "
                    f"byte {MAGIC:02X} last -- {len(w)} writes, all inside its ten bytes",
                    good))
        # ---- what the code touches
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.request(request6(OP_SAVE, DESK_A, 1))
        ecu.request(request6(OP_SET, DESK_F, 2))
        ecu.crank = True
        ecu.burst()
        ecu.run(burst=RUN_STEP)
        ram = sorted({a for a, _ in ecu.writes if a >= 0x100})
        allowed = (set(range(*KAM)) | set(range(OBJ4, OBJ4 + 15))
                   | set(range(OBJ5, OBJ5 + 15)) | set(range(STAGE, STAGE + 5))
                   | set(range(OBJ, OBJ + 15)) | set(range(OBJ2, OBJ2 + 15))
                   | {CTL1_3, SHOWN, LATCH})
        stray = [a for a in ram if a not in allowed]
        out.append(("everything the code writes beyond the registers: the window, objects "
                    "9 to 13 and 15, object 10's spare bytes, the latch -- nothing of the "
                    "ECU's own " + (f"(stray: {', '.join(f'{a:04X}' for a in stray[:5])})"
                                    if stray else ""), not stray))
        called = []
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.request(request6(OP_SET, DESK_F, 2))
        st = ecu.status()
        cells = {CTL1_3: 0x56, **{DATA3 + k: b for k, b in enumerate(CLEAR_KEY)}}
        cpu, n = run_wait6(flash, ecu._cells(cells), 3, 2, kam=ecu.kam, called=called)
        out.append(("the key CLRFAULT clears as before -- the four routines, the count "
                    "one more -- and leaves the selection as it was",
                    [r for r, _, _ in called] == list(CLEAR_CALLS)
                    and bytes(cpu.m[DATA4:DATA4 + 8]) == st))
    with tel4():
        old = build_clear()[0]
    with tel6():
        new = build_clear()[0]
    four = [t for _, t, _ in old.lines]
    at = [k for k, (_, t, to) in enumerate(new.lines) if to == "taken"][0]
    six = [t for _, t, _ in new.lines[:at] + new.lines[at + 1:len(four) + 1]]
    jumps = [(t, to) for (_, t, to) in old.lines if to is not None]
    jumps6 = [(t, to) for (_, t, to) in new.lines[:at] + new.lines[at + 1:len(four) + 1]
              if to is not None]
    moved = [(p, q) for p, q in zip(jumps, jumps6) if p != q]
    out.append((f"`...-tel4`'s clearing stands instruction for instruction in "
                f"`...-tel6`'s ({len(four)} of them), one jump put in behind its way "
                f"out; of its jumps only the way out goes elsewhere (to bank 8) and the "
                f"key's first byte's (to a request)",
                four == six and len(moved) == 2 and moved[0][1] == ("LJMP", "sel")
                and moved[1][1] == ("JNE", "other")))
    with tel4():
        a4 = build(second=True)[0]
    with tel6():
        a6 = build(second=True)[0]
    with tel6():
        late = build_clear()[0].labels["late"]
    diff = [(p, q) for p, q in zip(a4.lines, a6.lines) if p != q]
    out.append(("patch A as `...-tel4` has it, its one way out to the ECU's routine "
                "turned to the status's window",
                len(a4.lines) == len(a6.lines) and len(diff) == 1
                and diff[0][0][2] == IDLE and diff[0][1][2] == late))
    if img is not None:
        with tel6():
            sel_ops = {i.op for i in m96dis.disasm(place(second=True), SEL,
                                                   SEL + len(build_sel()[1]))}
            late_ops = {i.op for i in m96dis.disasm(place(second=True), CLEAR_PATCH,
                                                    CLEAR_PATCH + len(build_clear()[1]))}
        own8 = {i.op for i in m96dis.disasm(img, 0x20000, 0x21EC4)}
        own5 = {i.op for i in m96dis.disasm(img, HOOK_WAIT, PATCH - 0x10)}
        common = {i.op for i in m96dis.disasm(img, 0x2000, 0x2400)}
        missing8 = sorted(sel_ops - own8 - own5 - common)
        out.append((f"each of bank 8's {len(sel_ops)} opcodes stands in the ECU's own code "
                    f"(bank 8, bank 5 or the common area's first kilobyte)"
                    + (f"; not found: {', '.join(f'{o:02X}' for o in missing8)}"
                       if missing8 else ""), not missing8))
        out.append(("bank 5's part: each opcode in bank 5's own code",
                    late_ops <= own5))
        own7 = ({i.op for i in m96dis.disasm(img, 0x1C000, 0x1F000)}
                | {i.op for i in m96dis.disasm(img, 0x3CC9, 0x3D9D)})
        out.append(("the wrapper: each opcode in bank 7's own code or the lookup's",
                    {i.op for i in m96dis.disasm(bytes(wimg), WRAP, WRAP + len(wc))}
                    <= own7))
        erased = all(all(b == 0xFF for b in img[at:at + n]) for at, n in (
            (SEL, len(build_sel()[1])), (TRAMP, 29), (TEL6_DATA, 3)))
        out.append((f"the places erased in the original: bank 8 at {SEL:05X}, the common "
                    f"area at {TEL6_DATA:05X}-{TRAMP + 28:05X}; the hook's bytes "
                    f"{HOOK_RUN_OLD.hex(' ').upper()} at {HOOK_RUN:05X}",
                    erased and bytes(img[HOOK_RUN:HOOK_RUN + 3]) == HOOK_RUN_OLD))
        named = window_named(img)
        out.append((f"no instruction of the ECU's own names an address of the window "
                    f"{KAM[0]:04X}-{KAM[1] - 1:04X} (long-indexed, direct or immediate, "
                    f"every bank and the common area){': ' + ', '.join(named[:4]) if named else ''}",
                    not named))
    return out


#: the stretch of kept RAM round the window that no instruction names:
#: from behind the last cell named below it (C5F1, the end of the clear
#: whose bound `#C5F2` at 0x2521D is the one name inside) to the first
#: named above (C800). A byte index off a base at or under C5F1 reaches
#: C6F0 at most; a short index of -128 off a pointer at or over C800
#: reaches C780: the window C700-C77F lies beyond both.
KAM_GAP = (0xC5F3, 0xC800)


def window_named(img, gap=KAM_GAP):
    """Every instruction of `img`'s code -- the common area to 0x6D00
    and banks 3 to B, swept as `m96dis.py --xref` sweeps them -- that
    names an address in `gap`: as a cell (long-indexed or short on 00),
    as the base of a long index, or as a 16-bit immediate. As text."""
    import re
    lo, hi = gap
    out = []
    for code in (range(0x2000, 0x6D00), range(0xC000, 0x30000)):
        p = code.start
        while p < code.stop:
            i = m96dis.decode(img, p)
            names = list(i.refs) + [int(m, 16) for m in re.findall(
                r"(?:#|\b)([0-9A-F]{4})(?=\[|\b)", i.text)]
            if any(lo <= v < hi for v in names):
                out.append(f"{i.off:05X} {i.text}")
            p += i.size
    return out


def listing_tel4():
    """The spark's fill of `...-tel4` in each bank, as `m96dis.py` reads
    it back: the four instructions that stand for `...-tel3`'s one."""
    with tel4():
        img = place(second=True)
        out = []
        for at, build_it in ((PATCH2, build2), (PASS_PATCH2, build_pass2)):
            a = build_it()[0]
            first = [off for off, text, _ in a.lines if text.startswith("LDBZE")
                     and text.endswith(f"{LAYOUT2[0][3].addr:02X}")][0]
            out.append(m96dis.listing(img, at + first, at + first + 16))
    return "\n\n".join(out)


def checks_tel4(img=None):
    """`...-tel4`'s own checks, beside every check of `...-tel3`'s run
    on its code (`with tel4(): checks()`): [(what, passed)]. With the
    original image, VCDS's own handler is held to the same choice."""
    out = []
    spark = LAYOUT2[0][3]
    if (spark.name, spark.addr, spark.at) != ("spark", 0x7F, 6):
        raise ValueError("the fast page's fourth field is the spark, b6")
    reg, bit = TIMED
    builders = (("before the start", build2), ("the pass", build_pass2))
    old = {name: b() for name, b in builders}
    old_clear = build_clear()
    with tel4():
        new = {name: b() for name, b in builders}
        new_clear = build_clear()
        new_at = CLEAR_PATCH
    # ---- the code: tel3's, the one store turned into four instructions
    same, grown = True, set()
    for name, _ in builders:
        (a0, c0), (a1, c1) = old[name], new[name]
        at = [k for k, (_, text, _) in enumerate(a0.lines)
              if text == f"STB {spark.addr:02X},{DATA2 + spark.at:04X}[00]"]
        same &= len(at) == 1
        k = at[0]
        off = a0.lines[k][0]
        four = [text for _, text, _ in a1.lines[k:k + 4]]
        grow = a1.lines[k + 4][0] - a0.lines[k + 1][0]
        grown.add((len(c1) - len(c0), grow))
        moved = lambda o: o if o <= off else o + grow  # noqa: E731
        inside = lambda a, t: a.org <= t < a.org + 0x400  # noqa: E731
        rest0 = a0.lines[:k] + a0.lines[k + 1:]
        rest1 = a1.lines[:k] + a1.lines[k + 4:]
        same &= (four == [f"LDBZE {F0:02X},{spark.addr:02X}", f"JBC {reg:02X},{bit}",
                          f"LDB {F0:02X},{IDLE_SPARK:04X}[00]",
                          f"STB {F0:02X},{DATA2 + spark.at:04X}[00]"]
                 and a1.target(a1.lines[k + 1][2]) == a1.org + a1.lines[k + 3][0]
                 and len(rest0) == len(rest1)
                 and all(o1 == moved(o0) and t0 == t1
                         and ((to0 is None) == (to1 is None))
                         and (to0 is None
                              or (a1.target(to1) - a1.org == moved(a0.target(to0) - a0.org)
                                  if inside(a0, a0.target(to0))
                                  else a1.target(to1) == a0.target(to0)))
                         for (o0, t0, to0), (o1, t1, to1) in zip(rest0, rest1)))
    out.append((f"`...-tel4`'s second frame is `...-tel3`'s instruction for "
                f"instruction but the spark's store (STB {spark.addr:02X}), "
                f"which is LDBZE F0,{spark.addr:02X}; JBC {reg:02X},{bit}; "
                f"LDB F0,{IDLE_SPARK:04X}; STB F0: "
                f"{', '.join(str(g[0]) for g in sorted(grown))} bytes more in "
                f"each part, every jump to the place it went to",
                same and grown == {(11, 11)}))
    (a0, c0), (a1, c1) = old_clear, new_clear
    out.append((f"the clearing's code is the same {len(a0.lines)} instructions "
                f"{new_at - CLEAR_PATCH} bytes further on ({new_at:05X}), each "
                f"call and jump out to the same place",
                new_at - CLEAR_PATCH == 11 and len(c0) == len(c1)
                and [(o, t) for o, t, _ in a0.lines] == [(o, t) for o, t, _ in a1.lines]
                and all((to0 is None) == (to1 is None)
                        and (to0 is None
                             or (a1.target(to1) - a1.org == a0.target(to0) - a0.org
                                 if a0.org <= a0.target(to0) < a0.org + len(c0)
                                 else a1.target(to1) == a0.target(to0)))
                        for (_, _, to0), (_, _, to1) in zip(a0.lines, a1.lines))))
    # ---- what it sends: tel3's frames but b6 of pages 0 and 4
    cells = {**DESK_CELLS, **DESK_CELLS2, **fault_cells(DESK_FAULTS)}
    regs = {r: 0xA0 + (r & 0x0F) for r in range(0x04, 0x100) if r not in (TICK, TICK + 1)}
    regs.update({r: v for r, v in cells.items() if r < 0x100})
    fast = other = kept = True
    more = set()
    for part in ("wait", "pass"):
        for burst in range(16):
            for held in (0x00, 0x80, 0x7F, 0xFF):
                if part == "wait":
                    run = lambda: run_wait({**cells, reg: held}, burst,  # noqa: E731
                                           (burst - 1) & 15, second=True)
                else:
                    run = lambda: run_pass(cells, burst, (burst - 1) & 15,  # noqa: E731
                                           registers={**regs, reg: held}, second=True)
                was, n0 = run()
                with tel4():
                    now, n1 = run()
                f0 = bytes(was.m[DATA2:DATA2 + 8])
                f1 = bytes(now.m[DATA2:DATA2 + 8])
                w0 = {w: v for w, v in _plain(was)}
                w1 = {w: v for w, v in _plain(now)}
                page = burst & 7
                if page in (0, 4):
                    want = cells[IDLE_SPARK] if held & 0x80 else cells[spark.addr]
                    fast &= (f1[6] == want and f0[6] == cells[spark.addr]
                             and f1[:6] + f1[7:] == f0[:6] + f0[7:])
                    more.add(n1 - n0)
                    w0.pop(DATA2 + 6, None)
                    w1.pop(DATA2 + 6, None)
                else:
                    other &= f1 == f0 and n1 == n0
                kept &= (w1 == w0 and now.sp == was.sp and now.pc == was.pc
                         and bytes(now.m[DATA:DATA + 8]) == bytes(was.m[DATA:DATA + 8])
                         and all(now.m[r] == was.m[r] for r in range(0x04, 0x100)
                                 if r not in (F0, F1))
                         and now.m[IDLE_SPARK] == cells[IDLE_SPARK])
    out.append((f"pages 0 and 4 from both hooks, bit {bit} of {reg:02X} clear "
                f"and set, its other bits clear and set: b6 the ignition byte "
                f"or {IDLE_SPARK:04X}'s, every other byte `...-tel3`'s, "
                f"{min(more)} or {max(more)} instructions more", fast
                and more == {2, 3}))
    out.append(("every other page, the fault page among them: `...-tel3`'s "
                "frame byte for byte and as many instructions, whatever that "
                "bit", other))
    out.append((f"nothing else written and every register but F0 / F1 as on "
                f"`...-tel3` — {reg:02X}, {spark.addr:02X} and {IDLE_SPARK:04X} "
                f"read and left; 0x6B0's frame the same", kept))
    if img is not None:
        theirs = [i.text for i in m96dis.disasm(img, SPARK_AS, SPARK_AS + 11)]
        out.append((f"VCDS's own handler for 003.4 makes the same choice at "
                    f"{SPARK_AS:05X} ({'; '.join(theirs)})",
                    theirs == [f"LDB FC,{spark.addr:02X}",
                               f"JBC {reg:02X},{bit},{SPARK_AS + 11:05X}",
                               f"LDB FC,{IDLE_SPARK:04X}[00]"]))
        store = bytes((0xC7, 0x01, IDLE_SPARK & 0xFF, IDLE_SPARK >> 8))
        sets, clears = bytes((0x91, 1 << bit, reg)), bytes((0x71, 0xFF ^ 1 << bit, reg))
        found = {k: [o for o in range(0x2000, len(img) - 4) if img[o:o + len(b)] == b]
                 for k, b in (("store", store), ("set", sets), ("clear", clears))}
        out.append((f"the original writes {IDLE_SPARK:04X} in one place "
                    f"({', '.join(f'{o:05X}' for o in found['store'])}), sets "
                    f"the bit in one ({', '.join(f'{o:05X}' for o in found['set'])}) "
                    f"and clears it in one ({', '.join(f'{o:05X}' for o in found['clear'])}): "
                    f"the ignition's own routine, bank 3",
                    all(len(v) == 1 and 0xC000 <= v[0] < 0x10000 for v in found.values())))
        with tel4():
            try:
                done = place(img, second=True)
                left5 = sum(1 for b in done[CLEAR_PATCH + len(new_clear[1]):BANK + 0x4000]
                            if b == 0xFF)
                left6 = sum(1 for b in done[PASS_PATCH2 + len(new["the pass"][1]):
                                            PASS_BANK + 0x4000] if b == 0xFF)
                out.append((f"the original holds erased flash where every part "
                            f"goes; {left5} bytes of bank 5 and {left6} of bank "
                            f"6 stay erased behind them", left5 == 344 and left6 == 200))
            except ValueError as e:
                out.append((str(e), False))
    return out


def listing_tel7():
    """`...-tel7`'s code as `m96dis.py` reads it back: the dispatcher's
    jump into bank 8 turned to it, and the ring."""
    with tel6():
        was = place(second=True)
    with tel7():
        img = place(second=True)
        n = len(build_ring()[1])
    return _jump_line(was, img, HOOK_RUN) + "\n\n" + m96dis.listing(img, RING, RING + n)


#: the scan routine's own bytes where it turns its pointer back to the
#: table's first entry (0x01D21: CMP 2C,#0618 / JNC / LD 2C,#05A2)
SCAN_WRAP = (0x01D21, bytes.fromhex("8918062C" "D307" "A1A2052C"))


def checks_tel7(img=None):
    """`...-tel7` on the desk: [(what, passed)], on the interpreter with
    the banks switched. With the original image: the ring's place erased,
    object 14 named by bank 9's other program alone, the A/D scan's table
    and its turn as `SCAN_TABLE` and `SCAN_PROBE` have them."""
    out = []
    with tel6():
        flash6 = place(second=True)
    with tel7():
        flash = place(second=True)
        a, code = build_ring()
        maps = desk_maps()
        release = DESK_DATA6[2]
        apart = {i for i in range(len(flash)) if flash[i] != flash6[i]}
        out.append((f"`...-tel6` byte for byte but the dispatcher's jump (its two bytes "
                    f"at {HOOK_RUN + 1:05X}) and {len(code)} bytes at {RING:05X}, "
                    f"behind bank 8's part ({SEL + len(build_sel()[1]) - 1:05X})",
                    apart <= {HOOK_RUN + 1, HOOK_RUN + 2} | set(range(RING, RING + len(code)))
                    and SEL + len(build_sel()[1]) <= RING
                    and RING + len(code) <= 0x24000))
        # ---- the object set up, and a pass that only keeps
        ecu = Ecu6(flash, maps)
        ecu.burst()
        ecu.request(request6(OP_SET, DESK_F, 4))
        regs = {F2: 0x11, F2 + 1: 0x22, F4: 0x33, F5: 0x44, F6: 0x55, F7: 0x66,
                F0: 0x77}
        cpu = ecu.run(burst=3, cells={**regs, PROBE: 0x41, SCAN: 0xAA, CYL_REG: 1})
        setup = [(w, v) for w, v in ecu.last if OBJ6 <= w < OBJ6 + 16]
        want = [(ARB_6, CAN_ID4 >> 3), (ARB_6 + 1, (CAN_ID4 & 7) << 5), (ARB_6 + 2, 0),
                (ARB_6 + 3, 0), (CFG_6, 0x88), (CTL1_6, 0x55), (CTL0_6, 0x95),
                (CTL1_6, 0xFB)]
        out.append((f"object 14 found not valid is set up to send 0x{CAN_ID4:03X} (eight "
                    f"bytes, a standard identifier, valid last), then held; the pass of a "
                    f"burst that is not {PROBE_STEP} of four keeps the probe in b6 and lets "
                    f"go (F7) with nothing asked; F2-F7 and the stack as they came",
                    setup[:len(want)] == want and setup[-1] == (CTL1_6, 0xF7)
                    and ecu.can[DATA6 + PROBE_N] == 0x41
                    and (CTL1_6, 0xE6) not in setup
                    and all(cpu.m[r] == v for r, v in regs.items() if r != F0)
                    and cpu.sp == Cpu.STACK))
        # ---- the same passes on `...-tel6`: everything else as it was
        ecu6 = Ecu6(flash6, maps)
        ecu6.burst()
        ecu6.request(request6(OP_SET, DESK_F, 4))
        ecu6.run(burst=3, cells=regs)
        same = [(w, v) for w, v in ecu.last if not OBJ6 <= w < OBJ6 + 16] == ecu6.last
        for b in (4, RUN_STEP, 9):
            ecu.run(burst=b, cells={PROBE: 0x50 + b})
            ecu6.run(burst=b)
            same &= ([(w, v) for w, v in ecu.last if not OBJ6 <= w < OBJ6 + 16]
                     == ecu6.last and ecu.status() == ecu6.status()
                     and ecu.sent() == ecu6.sent())
        out.append((f"every other write of a pass is `...-tel6`'s own, in its order: the "
                    f"lock, the seal, the mark, the status on burst {RUN_STEP} of 16",
                    same and ecu.status() == state6(DESK_F, SRC_TEMP, release, 4,
                                                    locked=True)))
        # ---- sixteen passes: the six kept, a frame in four
        ecu = Ecu6(flash, maps)
        ecu.burst()
        probes, frames, order = [], [], True
        for k in range(20):
            burst, v = k & 0x0F, 0x60 + 3 * k
            place_ = 4 * ((2 + k) % 30)
            ecu.run(burst=burst, cells={PROBE: v, SCAN: (SCAN_TABLE[0] + place_) & 0xFF,
                                        CYL_REG: k & 3})
            probes.append(v)
            mine = [(w, x) for w, x in ecu.last if OBJ6 <= w < OBJ6 + 16]
            if mine[-1] == (CTL1_6, 0xE6):
                frames.append((k, bytes(ecu.can[DATA6 + i] for i in range(8))))
                order &= mine[-2][0] == DATA6 + 7 and (CTL1_6, 0xFB) in mine[:-2]
            else:
                order &= mine[-1] == (CTL1_6, 0xF7) and burst & 3 != PROBE_STEP
        good = [k for k, _ in frames] == [2, 6, 10, 14, 18]
        for k, data in frames[1:]:
            counter, six, place_, cyl = decode_probe(data)
            good &= (counter == k & 0x0F and list(six) == probes[k - 5:k + 1]
                     and place_ == (2 + k) % 30 and cyl == k & 3
                     and data == encode_probe(counter, six, place_, cyl))
        over = all(a[1][5:7] == b[1][1:3] for a, b in zip(frames[1:], frames[2:]))
        out.append((f"twenty passes: a frame asked on the pass of bursts 2, 6, 10 and 14 "
                    f"of 16 -- one in 40 ms --, b0 the burst, b1-b6 the probe of that pass "
                    f"and the five before, the oldest first, b7 the scan's place and the "
                    f"cylinder counter; a frame's last two are the next one's first two; "
                    f"the object held while its bytes move, asked last",
                    good and over and order))
        # ---- the burst counter standing still: nothing asked twice
        ecu.run(burst=2, cells={PROBE: 0x11})
        ecu.run(burst=2, cells={PROBE: 0x12})
        still = (CTL1_6, 0xE6) not in ecu.last and ecu.can[DATA6 + PROBE_N] == 0x12 \
            and ecu.can[DATA6 + PROBE_N - 1] == 0x11
        ecu.can[CTL0_6] = 0x55             # the ECU's set-up after a bus-off
        ecu.run(burst=6, cells={PROBE: 0x13})
        out.append(("a burst counter that has not stepped since the frame before asks for "
                    "none, and the probe is kept all the same; object 14 cleared by the "
                    "ECU's own set-up is set up again, its six as they stood",
                    still and ecu.can[CTL0_6] == 0x95 and (CTL1_6, 0xE6) in ecu.last
                    and [ecu.can[DATA6 + i] for i in (4, 5, 6)] == [0x11, 0x12, 0x13]))
        ages = [probe_age((e + 1) % 30) for e in SCAN_PROBE]
        out.append((f"the probe's age by the place: 0 right behind each of its entries "
                    f"({', '.join(map(str, SCAN_PROBE))} of 30), 9 just before the next",
                    ages == [0, 0, 0] and probe_age(SCAN_PROBE[1]) == 9
                    and sorted({probe_age(p) for p in range(30)}) == list(range(10))))
    if img is not None:
        lo, hi = SCAN_TABLE
        dest = [img[lo + 4 * i + 2] | img[lo + 4 * i + 3] << 8 for i in range((hi - lo) // 4)]
        out.append((f"the original: the ring's place erased ({RING:05X}-"
                    f"{RING + len(code) - 1:05X}); the A/D scan's table at {lo:04X}-"
                    f"{hi - 1:04X} is thirty entries, the front probe's cell {PROBE:04X} "
                    f"the result of entries {', '.join(map(str, SCAN_PROBE))} and of no "
                    f"other; the scan turns its pointer (register {SCAN:02X}) back at "
                    f"{SCAN_WRAP[0]:05X} as read",
                    all(b == 0xFF for b in img[RING:RING + len(code)])
                    and len(dest) == 30
                    and tuple(i for i, d in enumerate(dest) if d == PROBE) == SCAN_PROBE
                    and bytes(img[SCAN_WRAP[0]:SCAN_WRAP[0] + len(SCAN_WRAP[1])])
                    == SCAN_WRAP[1]))
        named = []
        for off in range(0, len(img) - 4):
            if img[off + 1] == 0x01 and img[off + 3] == OBJ6 >> 8 \
                    and OBJ6 & 0xFF <= img[off + 2] <= (OBJ6 & 0xFF) + 15 \
                    and img[off] in (0xC7, 0xB3, 0xC3, 0xA3, 0x9B, 0x73, 0x93):
                named.append(off)
        out.append((f"object 14 ({OBJ6:04X}-{OBJ6 + 14:04X}) is named by bank 9 alone "
                    f"in the original ({len(named)} instructions, "
                    f"{min(named, default=0):05X}-{max(named, default=0):05X}): the "
                    f"other program's, which sets the controller up itself",
                    bool(named) and all(0x24000 <= o < 0x28000 for o in named)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=" ".join(__doc__.split("\n\n")[0].split()))
    ap.add_argument("--image", help="the original image, to check the patch's place in it")
    a = ap.parse_args(argv)
    img = None
    if a.image:
        with open(a.image, "rb") as f:
            img = f.read()
    print(listing())
    print()
    print(listing_pass())
    print()
    print(listing2())
    print()
    print(listing_pass2())
    print()
    print(listing_clear())
    print()
    bad = 0
    for what, ok in checks(img):
        print(("ok     " if ok else "WRONG  ") + what)
        bad += not ok
    print()
    print("`...-tel4`: the idle's spark as VCDS shows it (the spark's fill "
          "in each bank; then every check above on its code, and its own)")
    print()
    print(listing_tel4())
    print()
    with tel4():
        again = checks(img)
    for what, ok in again + checks_tel4(img):
        print(("ok     " if ok else "WRONG  ") + what)
        bad += not ok
    print()
    print("`...-tel5`: the idle's four bytes chosen over CAN before the start "
          "(the clearing's new ways out and the selection in bank 5, the "
          "wrapper in bank 7; then every check above on its code, and its own)")
    print()
    print(listing_fuel())
    print()
    with tel5():
        again = checks(img) + checks_clear(img)
    for what, ok in again + checks_fuel(img):
        print(("ok     " if ok else "WRONG  ") + what)
        bad += not ok
    print()
    print("`...-tel6`: the idle's four bytes saved in the ECU's kept RAM (bank "
          "5's part behind the clearing, the trampoline, bank 8, the wrapper; "
          "then its checks, on the interpreter with the banks switched)")
    print()
    print(listing_tel6())
    print()
    for what, ok in checks_tel6(img):
        print(("ok     " if ok else "WRONG  ") + what)
        bad += not ok
    print()
    print("`...-tel7`: the front probe at every conversion, a third frame (the "
          "dispatcher's jump into bank 8 and the ring behind bank 8's part; "
          "`...-tel6`'s code as it stands)")
    print()
    print(listing_tel7())
    print()
    for what, ok in checks_tel7(img):
        print(("ok     " if ok else "WRONG  ") + what)
        bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
