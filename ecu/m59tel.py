#!/usr/bin/env python3
"""The ECU's own figures on the bus: the frame 0x6B0, the code that makes
the engine ECU send it, and that code's desk checks.

Not the canfuel firmware: this is the car's own engine ECU (Bosch Motronic
M5.9.2). What the ECU's program was found to do, why the frame is as it is
and how sure all of it is: ecu/README.md, *The ECU's own figures on the
bus* (the owner's word for the build: 18/12/2026).

    python m59tel.py                   the two hooks, the listing, the checks
    python m59tel.py --image ORIGINAL  the same, and against the original
                                       image: the hooks' bytes, the erased
                                       flash, each opcode in the ECU's own code

**The frame** — `LAYOUT`, the one description the code below and every
reader (`decode`, tools/ecuframe.py) work from. Identifier 0x6B0, eight
bytes, one for each of the ECU's own bursts of four frames (every 10 ms
with the engine running), sent about 5 ms after the burst. b0 is the ECU's
burst counter, 0 to 15: its two low bits name the page, the whole of it
counts the frames.

**The code** — `build()`: 404 bytes for erased flash at 0x17910, in the
bank of the ECU's main loop, and two of that loop's calls turned to it
(`hooks()`). Patch B stands in for the call of the ECU's send routine and
notes when it was called; patch A stands in for the call the loop makes
while it waits for its next pass, and sends the frame once the ECU's burst
counter has stepped and 20 counts of 256 us have gone since the note.

**It holds no ECU code.** The bytes are this project's own, and
`m59img.py` carries the same bytes fixed (`TELEMETRY_PATCH`), so that what
goes into an image never comes out of an assembler unseen;
`test_m59tel.py` holds the two together, and both against the listing in
the README.

Standard library only.
"""

import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m96dis  # noqa: E402
from m96asm import Asm, Cpu  # noqa: E402

CAN_ID = 0x6B0

# ---- where it goes (file offsets; ecu/README.md, *What the image says*)
BANK = 0x14000                    # bank 5: the main loop and the send routine
PATCH = 0x17910                   # erased flash, 0x17902-0x17FFF in the original
HOOK_WAIT = 0x140C3               # the main loop's wait: LCALL 068E1
HOOK_SEND = 0x14480               # the main loop: LCALL 15932, the send routine
HOOK_OLD = {HOOK_WAIT: bytes.fromhex("EF1BA8"),
            HOOK_SEND: bytes.fromhex("EFAF14")}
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
F0, F1, F6, F7 = 0xF0, 0xF1, 0xF6, 0xF7   # scratch in the wait (README)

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
        Field("pass", "time", None, 7, "TIMER1 less the pass's tick at the request, 64 us a count")),
    1: (Field("rough4", "word", 0xCBF4, 1, "cylinder 4's roughness (202.4)"),
        Field("rough2", "word", 0xCBF6, 3, "cylinder 2's roughness (202.2)"),
        Field("altitude", "byte", 0xC00D, 5, "the altitude factor (006.4)"),
        Field("adapt_add", "byte", 0xC829, 6, "the additive adaptation (032.1)"),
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
# ---- the status byte (page 0)
CYL_REG = 0x3E                    # the cylinder counter, 0-3: bits 1-0
BATCH = 0xCBAD                    # steps by 8 with every evaluation of four: bits 5-3
COUNTING = 0xCBF8                 # bit 7: misfire detection counting (014.4): bit 7
BAND = 0xC012                     # bit 0: the crank wheel's band 1 learnt: bit 6


# --------------------------------------------------------------- the code

def build():
    """The patch, assembled: (the assembler, its bytes)."""
    a = Asm(m96dis.logical(PATCH))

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

    # ---- patch A, called where the wait called IDLE
    a.ldb_mem(F6, BURST)
    a.cmpb_mem(F6, DATA)                 # b0 of the frame last sent
    a.jne("go")
    a.label("out")
    a.ljmp(IDLE)
    a.label("go")
    a.ld_mem(F0, TIMER1)                 # F1 is its high byte
    a.subb_mem(F1, STAMP)                # counts of 256 us since the send routine's call
    a.cmpb_imm(F1, SEND_AFTER)
    a.jnc("out")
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
    a.ljmp(IDLE)
    # ---- patch B, called where the main loop called the send routine
    a.label("stamp")
    a.push(F0)
    a.ld_mem(F0, TIMER1)
    a.stb_mem(F1, STAMP)
    a.pop(F0)
    a.ljmp(SEND)
    return a, a.finish()


def hooks(a=None):
    """file offset -> (the original's three bytes, the call to the patch)."""
    if a is None:
        a = build()[0]
    out = {}
    for off, to in ((HOOK_WAIT, a.org), (HOOK_SEND, a.labels["stamp"])):
        d = (to - (m96dis.logical(off) + 3)) & 0xFFFF
        out[off] = (HOOK_OLD[off], bytes((0xEF, d & 0xFF, d >> 8)))
    return out


def place(img=None):
    """A 256 KB image with the patch and the hooks on it: `img` (their
    places checked first), or nothing but erased flash."""
    a, code = build()
    out = bytearray(img) if img is not None else bytearray(b"\xff" * 0x40000)
    for off, (old, new) in hooks(a).items():
        if img is not None and bytes(out[off:off + 3]) != old:
            raise ValueError(f"0x{off:05X} is not the original's call")
        out[off:off + 3] = new
    if any(b != 0xFF for b in out[PATCH:PATCH + len(code)]):
        raise ValueError("the patch's place is not erased flash")
    out[PATCH:PATCH + len(code)] = code
    return bytes(out)


def listing():
    """The hooks and the patch as `m96dis.py` reads them back."""
    a, code = build()
    img = place()
    lines = []
    for off, (old, new) in hooks(a).items():
        was = bytearray(img)
        was[off:off + 3] = old
        lines.append(f"{off:05X}  {old.hex(' ').upper()} -> {new.hex(' ').upper()}     "
                     f"{m96dis.decode(was, off).text} -> {m96dis.decode(img, off).text}")
    lines.append("")
    lines.append(m96dis.listing(img, PATCH, PATCH + len(code)))
    return "\n".join(lines)


# --------------------------------------------------------------- the frame

def decode(data):
    """A frame's eight bytes -> (the burst counter, the page, {name: raw}).

    Words are joined low byte first and the roughness is signed; `status`
    is split into `batch` (0-7), `cyl` (0-3), `counting` and `band1`.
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
        if f.kind == "status":
            out["batch"] = (v >> 3) & 7
            out["cyl"] = v & 3
            out["counting"] = bool(v & 0x80)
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
                 | (0x80 if fields.get("counting") else 0)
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
    "adapt_add": ("%", lambda v: 100 * (v - 128) / 128),
    "adapt_mul": ("%", lambda v: 100 * (v - 128) / 128),
    "load": ("A6", lambda v: v),
    "pass": ("ms", lambda v: v * 0.064),
}


def scaled(name, raw):
    """A raw field in the unit of `SCALE` (the cylinder's digit dropped)."""
    key = name.rstrip("1234") if name[-1:] in "1234" and name[:-1] in SCALE else name
    return SCALE[key][1](raw)


# --------------------------------------------------------------- the desk

def _spaces(cells):
    """(data, code): what a data access and an instruction fetch see."""
    code = bytearray(0x10000)
    img = place()
    code[0xC000:] = img[BANK:BANK + 0x4000]
    data = bytearray(0x10000)
    for addr, v in cells.items():
        data[addr] = v
    return data, code


def run_wait(cells, burst, sent, since_call=6000, in_pass=7000, tick=0x4321,
             valid=True):
    """Patch A from the wait's hook to the ECU's own routine.

    `burst` the ECU's counter, `sent` b0 of the frame last sent,
    `since_call` microseconds since the send routine's call, `in_pass`
    since the pass's tick. Returns (the Cpu, instructions run).
    """
    data, code = _spaces(cells)
    data[BURST] = burst
    data[TICK], data[TICK + 1] = tick & 0xFF, tick >> 8
    t = (tick + in_pass) & 0xFFFF
    data[TIMER1], data[TIMER1 + 1] = t & 0xFF, t >> 8
    data[STAMP] = ((t - since_call) & 0xFFFF) >> 8
    data[CTL0] = 0x95 if valid else 0x55
    data[CTL1] = 0x55
    data[DATA] = sent
    cpu = Cpu(data, code)
    return cpu, cpu.run(m96dis.logical(HOOK_WAIT), {IDLE})


def run_send(timer, registers=None):
    """Patch B from the send routine's hook to that routine's entry."""
    data, code = _spaces({})
    for r, v in (registers or {}).items():
        data[r] = v
    data[TIMER1], data[TIMER1 + 1] = timer & 0xFF, timer >> 8
    cpu = Cpu(data, code)
    return cpu, cpu.run(m96dis.logical(HOOK_SEND), {SEND})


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
    bad = 0
    for what, ok in checks(img):
        print(("ok     " if ok else "WRONG  ") + what)
        bad += not ok
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
