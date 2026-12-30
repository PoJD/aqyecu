#!/usr/bin/env python3
"""A very small MCS-96 assembler, and an interpreter for what it assembles.

Not the canfuel firmware: this is for the car's own engine ECU (Bosch
Motronic M5.9.2), whose processor is of the Intel MCS-96 family. Written
18/12/2026 for the one piece of code this project puts into that ECU, the
frame of its own figures (`m59tel.py`; ecu/README.md, *The ECU's own
figures on the bus*). It knows the instructions that patch uses — from
19/12/2026 those of the second frame's too (`m59tel.py`, 0x6B1: indexed
loads, word immediates, `MULUB`, the shifts and jumps its fault page
needs) — and `LDBZE` of the ECU's own dispatcher the patch is entered
from; from 20/12/2026 the few `cylfuel.py`'s loop adds (a register into
a register, a byte stored through an index) and, in `Cpu` alone, what the
ECU's own table lookup is written in, so that the loop can be run at the
desk on the routine it calls (ecu/README.md, *A factor for each
cylinder*); from 20/12/2026 too what `...-tel5`'s selection of the idle's
four bytes is written in (`m59tel.py`, `_fuel` and `build_wrap`: `LDB` of
a register, a short index, `MULU`, `DIVU`, `NEG`, a subtraction of three
operands, `DJNZ`, the long call and jump, `RET`; ecu/README.md, *The
idle's four bytes chosen over CAN*); from 20/12/2026 what `...-tel6`'s
saved selection adds (`m59tel.py`, `tel6`: `XORB` and `SHLB` for its
CRC-8, a byte through a register stepped on, a byte stored at a short
index, word compares, `CLR`; ecu/README.md, *The idle's four bytes saved*); from
23/12/2026, in `Cpu` alone, `JNH` and the three that do nothing here (`DI`,
`EI`, `NOP`), for the desk run of the ECU's own overrun fuel cut
(`sparkmap.py`, `cut_check`; ecu/README.md, *The overrun's fuel cut*),
and `SHRL`, for that of its load cap (`cap_check`; *The load's cap at the
top row*); and no more. **From 21/12/2026 a word lies at an even address or nothing is
assembled and nothing runs** (the audit's A016.1: `...-tel8`'s first
build kept four sums as words at odd addresses, and this interpreter ran
them as two bytes each):

* `Asm` writes them, each with the text `m96dis.py` gives the same bytes,
  so a test can hold the two together;
* `Cpu` runs them on a 64 KB memory, to check at the desk what the patch
  writes and where it leaves. **It is this project's reading of each
  opcode, not the processor**: right only as far as `m96dis.py`'s
  decoding is. Code and data are separate spaces, as on the ECU from
  0xC000 up (an instruction is fetched from the bank's flash, a data
  access reaches RAM and the peripherals).

Holds no ECU code and reads no image. Standard library only.
"""


class Asm:
    def __init__(self, org):
        self.org = org          # logical address of the first byte
        self.code = bytearray()
        self.labels = {}
        self.fix = []           # (position, kind, label)
        self.lines = []         # (offset, text, jump's label or None)

    @property
    def pc(self):
        return self.org + len(self.code)

    def label(self, name):
        if name in self.labels:
            raise ValueError(f"label {name!r} set twice")
        self.labels[name] = self.pc

    def _emit(self, text, *b, to=None):
        self.lines.append((len(self.code), text, to))
        self.code += bytes(b)

    @staticmethod
    def _w(v):
        return v & 0xFF, (v >> 8) & 0xFF

    @staticmethod
    def _even(addr, what="a word"):
        """A word lies at an even address, in memory and in the register
        file alike (the family's manual: one at an odd address is not
        guaranteed to work; the audit's A016.1). `Cpu` holds the same at
        every access it runs."""
        if addr & 1:
            raise ValueError(f"{what} at the odd address {addr:04X}: a word's "
                             "address is even (two byte accesses instead)")
        return addr

    # ---- loads and stores; memory by its 16-bit address, long-indexed on
    #      register 00 (which reads 0), as the ECU's own code does it
    def ldb_mem(self, dst, addr):
        self._emit(f"LDB {dst:02X},{addr:04X}[00]", 0xB3, 0x01, *self._w(addr), dst)

    def ld_mem(self, dst, addr):
        self._even(addr), self._even(dst, "a word register")
        self._emit(f"LD {dst:02X},{addr:04X}[00]", 0xA3, 0x01, *self._w(addr), dst)

    def ldb_imm(self, dst, v):
        self._emit(f"LDB {dst:02X},#{v:02X}", 0xB1, v, dst)

    def stb_mem(self, src, addr):
        self._emit(f"STB {src:02X},{addr:04X}[00]", 0xC7, 0x01, *self._w(addr), src)

    def ld_imm(self, dst, v):
        self._emit(f"LD {dst:02X},#{v:04X}", 0xA1, *self._w(v), dst)

    def st_mem(self, src, addr):
        self._even(addr), self._even(src, "a word register")
        self._emit(f"ST {src:02X},{addr:04X}[00]", 0xC3, 0x01, *self._w(addr), src)

    def push(self, reg):
        self._emit(f"PUSH {reg:02X}", 0xC8, reg)

    def pop(self, reg):
        self._emit(f"POP {reg:02X}", 0xCC, reg)

    # ---- arithmetic
    def cmpb_mem(self, reg, addr):
        self._emit(f"CMPB {reg:02X},{addr:04X}[00]", 0x9B, 0x01, *self._w(addr), reg)

    def cmpb_imm(self, reg, v):
        self._emit(f"CMPB {reg:02X},#{v:02X}", 0x99, v, reg)

    def sub_mem(self, reg, addr):
        """The word at `addr` off the word register."""
        self._even(addr), self._even(reg, "a word register")
        self._emit(f"SUB {reg:02X},{addr:04X}[00]", 0x6B, 0x01, *self._w(addr), reg)

    def cmp_mem(self, reg, addr):
        """The word register against the word at `addr`."""
        self._even(addr), self._even(reg, "a word register")
        self._emit(f"CMP {reg:02X},{addr:04X}[00]", 0x8B, 0x01, *self._w(addr), reg)

    def subb_mem(self, reg, addr):
        self._emit(f"SUBB {reg:02X},{addr:04X}[00]", 0x7B, 0x01, *self._w(addr), reg)

    def sub(self, dst, src):
        self._emit(f"SUB {dst:02X},{src:02X}", 0x68, src, dst)

    def shr(self, reg, n):
        self._emit(f"SHR {reg:02X},#{n:X}", 0x08, n, reg)

    def andb_imm(self, dst, v):
        self._emit(f"ANDB {dst:02X},#{v:02X}", 0x71, v, dst)

    def orb_imm(self, dst, v):
        self._emit(f"ORB {dst:02X},#{v:02X}", 0x91, v, dst)

    def orb(self, dst, src):
        self._emit(f"ORB {dst:02X},{src:02X}", 0x90, src, dst)

    # ---- the second frame's (0x6B1): a table read through a register,
    #      words against a constant, the fault page's steps
    def ldb_idx(self, dst, addr, base):
        """A byte at `addr` + the word register `base`."""
        self._emit(f"LDB {dst:02X},{addr:04X}[{base:02X}]", 0xB3, base | 1,
                   *self._w(addr), dst)

    def ldbze(self, dst, src):
        self._emit(f"LDBZE {dst:02X},{src:02X}", 0xAC, src, dst)

    def sub_imm(self, dst, v):
        self._emit(f"SUB {dst:02X},#{v:04X}", 0x69, *self._w(v), dst)

    def add_imm(self, dst, v):
        self._emit(f"ADD {dst:02X},#{v:04X}", 0x65, *self._w(v), dst)

    def cmp_imm(self, dst, v):
        self._emit(f"CMP {dst:02X},#{v:04X}", 0x89, *self._w(v), dst)

    def cmpb(self, dst, src):
        self._emit(f"CMPB {dst:02X},{src:02X}", 0x98, src, dst)

    def mulub_imm(self, dst, src, v):
        """The word `dst` = the byte `src` times a constant."""
        self._emit(f"MULUB {dst:02X},{src:02X},#{v:02X}", 0x5D, v, src, dst)

    def shl(self, reg, n):
        self._emit(f"SHL {reg:02X},#{n:X}", 0x09, n, reg)

    def shrb(self, reg, n):
        self._emit(f"SHRB {reg:02X},#{n:X}", 0x18, n, reg)

    def incb(self, reg):
        self._emit(f"INCB {reg:02X}", 0x17, reg)

    def clrb(self, reg):
        self._emit(f"CLRB {reg:02X}", 0x11, reg)

    def dec(self, reg):
        self._emit(f"DEC {reg:02X}", 0x05, reg)

    # ---- the per-cylinder fuel loop's (cylfuel.py): a counter, a word
    #      register into another, a byte stored through an index
    def ldbze_imm(self, dst, v):
        self._emit(f"LDBZE {dst:02X},#{v:02X}", 0xAD, v, dst)

    def ld(self, dst, src):
        self._emit(f"LD {dst:02X},{src:02X}", 0xA0, src, dst)

    def add(self, dst, src):
        self._emit(f"ADD {dst:02X},{src:02X}", 0x64, src, dst)

    def stb_idx(self, src, addr, base):
        """A byte to `addr` + the word register `base`."""
        self._emit(f"STB {src:02X},{addr:04X}[{base:02X}]", 0xC7, base | 1,
                   *self._w(addr), src)

    # ---- the idle's four bytes chosen over CAN (`m59tel.py`, `tel5`): a
    #      register into a register, short and long indexed loads, a byte
    #      added from memory, the lookup's own arithmetic, a loop, calls
    #      inside the code
    def ldb(self, dst, src):
        self._emit(f"LDB {dst:02X},{src:02X}", 0xB0, src, dst)

    def ldb_short(self, dst, disp, base):
        """A byte at the word register `base` + a displacement of -128 to 127."""
        if not -128 <= disp <= 127 or base & 1:
            raise ValueError("a short index is -128 to 127 off an even register")
        self._emit(f"LDB {dst:02X},{disp:+X}[{base:02X}]", 0xB3, base,
                   disp & 0xFF, dst)

    def ld_idx(self, dst, addr, base):
        """A word at `addr` + the word register `base` (which holds an
        even number: `Cpu` checks the sum)."""
        self._even(addr), self._even(dst, "a word register")
        self._emit(f"LD {dst:02X},{addr:04X}[{base:02X}]", 0xA3, base | 1,
                   *self._w(addr), dst)

    def addb(self, dst, src):
        self._emit(f"ADDB {dst:02X},{src:02X}", 0x74, src, dst)

    def addb_mem(self, reg, addr):
        self._emit(f"ADDB {reg:02X},{addr:04X}[00]", 0x77, 0x01, *self._w(addr), reg)

    def mulu(self, dst, src):
        """The long `dst` = its low word times the word `src`."""
        self._emit(f"MULU {dst:02X},{src:02X}", 0x6C, src, dst)

    def divu(self, dst, src):
        """The long `dst` by the word `src`: the quotient in its low word,
        the remainder in its high."""
        self._emit(f"DIVU {dst:02X},{src:02X}", 0x8C, src, dst)

    def neg(self, reg):
        self._emit(f"NEG {reg:02X}", 0x03, reg)

    def sub3(self, dst, a, b):
        """The word `dst` = `a` - `b`."""
        self._emit(f"SUB {dst:02X},{a:02X},{b:02X}", 0x48, b, a, dst)

    # ---- `...-tel6`'s saved selection (`m59tel.py`, `tel6`): the CRC-8's
    #      exclusive or and shift, a byte through a register stepped on,
    #      a byte stored and or-ed at a short index, word compares
    def xorb(self, dst, src):
        self._emit(f"XORB {dst:02X},{src:02X}", 0x94, src, dst)

    def xorb_imm(self, dst, v):
        self._emit(f"XORB {dst:02X},#{v:02X}", 0x95, v, dst)

    def shlb(self, reg, n):
        self._emit(f"SHLB {reg:02X},#{n:X}", 0x19, n, reg)

    def ldb_inc(self, dst, ptr):
        """A byte at the word register `ptr`, which then steps on by one."""
        if ptr & 1:
            raise ValueError("a pointer is an even register")
        self._emit(f"LDB {dst:02X},[{ptr:02X}]+", 0xB2, ptr | 1, dst)

    def ldbze_inc(self, dst, ptr):
        """The word `dst` = the byte at `ptr`, which then steps on by one."""
        if ptr & 1:
            raise ValueError("a pointer is an even register")
        self._emit(f"LDBZE {dst:02X},[{ptr:02X}]+", 0xAE, ptr | 1, dst)

    def orb_mem(self, dst, addr):
        self._emit(f"ORB {dst:02X},{addr:04X}[00]", 0x93, 0x01, *self._w(addr), dst)

    def subb_imm(self, dst, v):
        self._emit(f"SUBB {dst:02X},#{v:02X}", 0x79, v, dst)

    def stb_short(self, src, disp, base):
        """A byte to the word register `base` + a displacement of -128 to 127."""
        if not -128 <= disp <= 127 or base & 1:
            raise ValueError("a short index is -128 to 127 off an even register")
        self._emit(f"STB {src:02X},{disp:+X}[{base:02X}]", 0xC7, base,
                   disp & 0xFF, src)

    def cmp(self, dst, src):
        self._emit(f"CMP {dst:02X},{src:02X}", 0x88, src, dst)

    def clr(self, reg):
        self._emit(f"CLR {reg:02X}", 0x01, reg)

    def orb_short(self, dst, disp, base):
        """`dst` |= the byte at the word register `base` + -128 to 127."""
        if not -128 <= disp <= 127 or base & 1:
            raise ValueError("a short index is -128 to 127 off an even register")
        self._emit(f"ORB {dst:02X},{disp:+X}[{base:02X}]", 0x93, base, disp & 0xFF, dst)

    # ---- `...-tel9`'s tuning (`m59tune.py`): two byte registers
    def subb_reg(self, dst, src):
        self._emit(f"SUBB {dst:02X},{src:02X}", 0x78, src, dst)

    def andb(self, dst, src):
        self._emit(f"ANDB {dst:02X},{src:02X}", 0x70, src, dst)

    def ret(self):
        self._emit("RET", 0xF0)

    def djnz(self, reg, label):
        """The byte `reg` one less; on to `label` unless it is now 0."""
        self._rel8(f"DJNZ {reg:02X}", 0xE0, label, reg)

    def call(self, label):
        """LCALL to a label of this code's own."""
        self._emit("LCALL", 0xEF, 0, 0, to=label)
        self.fix.append((len(self.code) - 2, "rel16", label))

    def jump(self, label):
        """LJMP to a label of this code's own (or an `extern`)."""
        self._emit("LJMP", 0xE7, 0, 0, to=label)
        self.fix.append((len(self.code) - 2, "rel16", label))

    def extern(self, name, addr):
        """A label outside the code, for a short jump out of it."""
        if name in self.labels:
            raise ValueError(f"label {name!r} set twice")
        self.labels[name] = addr

    # ---- jumps
    def _rel8(self, text, op, label, *pre):
        self._emit(text, op, *pre, 0, to=label)
        self.fix.append((len(self.code) - 1, "rel8", label))

    def jne(self, label):
        self._rel8("JNE", 0xD7, label)

    def jnc(self, label):
        self._rel8("JNC", 0xD3, label)

    def jc(self, label):
        self._rel8("JC", 0xDB, label)

    def je(self, label):
        self._rel8("JE", 0xDF, label)

    def jh(self, label):
        self._rel8("JH", 0xD9, label)

    def jbs(self, reg, bit, label):
        self._rel8(f"JBS {reg:02X},{bit}", 0x38 + bit, label, reg)

    def jbc(self, reg, bit, label):
        self._rel8(f"JBC {reg:02X},{bit}", 0x30 + bit, label, reg)

    def sjmp(self, label):
        self._emit("SJMP", 0x20, 0, to=label)
        self.fix.append((len(self.code) - 2, "rel11", label))

    def ljmp(self, addr):
        """A jump to a logical address outside the patch."""
        d = (addr - (self.pc + 3)) & 0xFFFF
        self._emit("LJMP", 0xE7, *self._w(d), to=addr)

    def lcall(self, addr):
        """A call of a routine of the ECU's own, by its logical address."""
        d = (addr - (self.pc + 3)) & 0xFFFF
        self._emit("LCALL", 0xEF, *self._w(d), to=addr)

    def finish(self):
        for pos, kind, label in self.fix:
            t = self.labels[label]
            if kind == "rel8":
                d = t - (self.org + pos + 1)
                if not -128 <= d <= 127:
                    raise ValueError(f"{label}: out of a short jump's reach ({d})")
                self.code[pos] = d & 0xFF
            elif kind == "rel16":
                d = (t - (self.org + pos + 2)) & 0xFFFF
                self.code[pos:pos + 2] = bytes(self._w(d))
            else:
                d = t - (self.org + pos + 2)
                if not -1024 <= d <= 1023:
                    raise ValueError(f"{label}: out of SJMP's reach ({d})")
                self.code[pos] = 0x20 | ((d >> 8) & 7)
                self.code[pos + 1] = d & 0xFF
        return bytes(self.code)

    def target(self, to):
        """The logical address a line's jump goes to."""
        return self.labels[to] if isinstance(to, str) else to


class OddWord(ValueError):
    """A word read or written at an odd address (`Cpu._word`)."""


class Cpu:
    """The subset, run. Register 00 reads 0, register 02 reads all ones.
    **A word at an odd address stops it** (`OddWord`).

    `data` is what a data access sees, `code` what an instruction fetch
    sees (the same array when none is given). `writes` lists every write
    outside the register file, in order.
    """

    STACK = 0x7000              # anywhere unused; the part's is register 18

    def __init__(self, data, code=None):
        self.m = data
        self.code = code if code is not None else data
        self.pc = 0
        self.sp = self.STACK
        self.z = self.c = False
        self.writes = []

    def rb(self, a):
        a &= 0xFFFF
        if a in (0, 1):
            return 0
        if a in (2, 3):
            return 0xFF
        return self.m[a]

    def wb(self, a, v):
        a &= 0xFFFF
        if a in (0, 1, 2, 3):
            return
        if a >= 0x100:
            self.writes.append((a, v & 0xFF))
        self.m[a] = v & 0xFF

    def _word(self, a):
        """A word's address, which is even -- a register's and a memory
        cell's alike (`Asm._even`): the processor's manual guarantees
        nothing for a word at an odd one, the ECU's own code has none
        among its 2,633 word operations on an absolute address, and an
        interpreter that took one as two bytes passed code the processor
        may not run (the audit's A016.1)."""
        if a & 1:
            raise OddWord(f"a word at the odd address {a & 0xFFFF:04X} "
                          f"(the instruction before {self.pc:04X})")
        return a

    def rw(self, a):
        self._word(a)
        return self.rb(a) | self.rb(a + 1) << 8

    def ww(self, a, v):
        self._word(a)
        self.wb(a, v)
        self.wb(a + 1, v >> 8)

    def _fetch(self):
        b = self.code[self.pc]
        self.pc = (self.pc + 1) & 0xFFFF
        return b

    def _operand(self, aa, width):
        """The address of a general operand, or ("imm", value)."""
        b = self._fetch()
        if aa == 0:
            return b
        if aa == 1:
            if width == 1:
                return ("imm", b)
            return ("imm", b | self._fetch() << 8)
        if aa == 2:                     # indirect; bit 0: step on after
            a = self.rw(b & 0xFE)
            if b & 1:
                self.ww(b & 0xFE, a + width)
            return a
        reg = b & 0xFE
        if b & 1:
            d = self._fetch() | self._fetch() << 8
        else:
            d = self._fetch()
            d -= 256 if d >= 128 else 0
        return (self.rw(reg) + d) & 0xFFFF

    def _val(self, opnd, width):
        if isinstance(opnd, tuple):
            return opnd[1]
        return self.rb(opnd) if width == 1 else self.rw(opnd)

    def _push(self, v):
        self.sp -= 2
        self.m[self.sp], self.m[self.sp + 1] = v & 0xFF, (v >> 8) & 0xFF

    def _pop(self):
        v = self.m[self.sp] | self.m[self.sp + 1] << 8
        self.sp += 2
        return v

    def top(self):
        """The word on top of the stack (a call's way back)."""
        return self.m[self.sp] | self.m[self.sp + 1] << 8

    def step(self):
        at = self.pc
        op = self._fetch()
        aa = op & 3
        base = op & 0xFC
        if base in (0xB0, 0xA0):                             # LDB, LD
            w = 1 if base == 0xB0 else 2
            v = self._val(self._operand(aa, w), w)
            dst = self._fetch()
            (self.wb if w == 1 else self.ww)(dst, v)
        elif base == 0xAC:                                   # LDBZE: a byte into a word
            v = self._val(self._operand(aa, 1), 1)
            self.ww(self._fetch(), v)
        elif op == 0xC7:                                     # STB, indexed
            a = self._operand(aa, 1)
            self.wb(a, self.rb(self._fetch()))
        elif op == 0xC3:                                     # ST, indexed
            a = self._operand(aa, 2)
            self.ww(a, self.rw(self._fetch()))
        elif base in (0x98, 0x78, 0x68, 0x88):               # CMPB, SUBB, SUB, CMP
            w = 2 if base in (0x68, 0x88) else 1
            v = self._val(self._operand(aa, w), w)
            dst = self._fetch()
            r = (self.rb(dst) if w == 1 else self.rw(dst)) - v
            self.c = r >= 0                                  # no borrow
            r &= 0xFF if w == 1 else 0xFFFF
            self.z = r == 0
            if base not in (0x98, 0x88):
                (self.wb if w == 1 else self.ww)(dst, r)
        elif base in (0x64, 0x74, 0x44, 0x54, 0x48):         # ADD, ADDB; three
            w = 1 if base in (0x74, 0x54) else 2             # operands: ADD,
            v = self._val(self._operand(aa, w), w)           # ADDB, SUB
            rd = self.rb if w == 1 else self.rw
            first = rd(self._fetch()) if base in (0x44, 0x54, 0x48) else None
            dst = self._fetch()
            top = 0xFF if w == 1 else 0xFFFF
            if base == 0x48:
                r = first - v
                self.c = r >= 0                              # no borrow
            else:
                r = (rd(dst) if first is None else first) + v
                self.c = r > top
            r &= top
            self.z = r == 0
            (self.wb if w == 1 else self.ww)(dst, r)
        elif base in (0x6C, 0x8C):                           # MULU, DIVU: a long
            v = self._val(self._operand(aa, 2), 2)           # at the destination
            dst = self._fetch()
            if base == 0x6C:
                r = self.rw(dst) * v
            else:
                if not v:
                    raise ZeroDivisionError(f"DIVU by 0 at {at:04X}")
                n = self.rw(dst) | self.rw(dst + 2) << 16
                r = (n // v) & 0xFFFF | (n % v) << 16        # quotient, remainder
            self.ww(dst, r)
            self.ww(dst + 2, r >> 16)
        elif op in (0x01, 0x03, 0x07):                       # CLR, NEG, INC: a word
            reg = self._fetch()
            r = {0x01: 0, 0x03: -self.rw(reg), 0x07: self.rw(reg) + 1}[op]
            self.c = op == 0x03 and r == 0 or r > 0xFFFF
            self.z = r & 0xFFFF == 0
            self.ww(reg, r)
        elif op == 0x15:                                     # DECB
            reg = self._fetch()
            r = self.rb(reg) - 1
            self.c = r >= 0
            self.z = r & 0xFF == 0
            self.wb(reg, r)
        elif op == 0xE0:                                     # DJNZ: a byte counter
            reg = self._fetch()
            d = self._fetch()
            d -= 256 if d >= 128 else 0
            self.wb(reg, self.rb(reg) - 1)
            if self.rb(reg):
                self.pc = (self.pc + d) & 0xFFFF
        elif op == 0xF0:                                     # RET
            self.pc = self._pop()
        elif base in (0x5C, 0x7C):                           # MULUB; 5C: three
            v = self._val(self._operand(aa, 1), 1)           # operands
            src = self._fetch() if base == 0x5C else None
            dst = self._fetch()
            self.ww(dst, self.rb(dst if src is None else src) * v)   # the flags stay
        elif op == 0x09:                                     # SHL, a word
            n, reg = self._fetch(), self._fetch()
            if n > 15:
                raise NotImplementedError("a shift by a register")
            v = self.rw(reg) << n
            self.c = bool(v & 0x10000)
            v &= 0xFFFF
            self.z = v == 0
            self.ww(reg, v)
        elif op == 0x19:                                     # SHLB
            n, reg = self._fetch(), self._fetch()
            if n > 15:
                raise NotImplementedError("a shift by a register")
            v = self.rb(reg) << n
            self.c = bool(v & 0x100)
            v &= 0xFF
            self.z = v == 0
            self.wb(reg, v)
        elif op == 0x18:                                     # SHRB
            n, reg = self._fetch(), self._fetch()
            if n > 15:
                raise NotImplementedError("a shift by a register")
            v = self.rb(reg)
            self.c = bool(n and (v >> (n - 1)) & 1)
            v >>= n
            self.z = v == 0
            self.wb(reg, v)
        elif op == 0x17:                                     # INCB
            reg = self._fetch()
            r = self.rb(reg) + 1
            self.c = r > 0xFF
            self.z = r & 0xFF == 0
            self.wb(reg, r)
        elif op == 0x11:                                     # CLRB
            self.wb(self._fetch(), 0)
            self.z, self.c = True, False
        elif op == 0x05:                                     # DEC, a word
            reg = self._fetch()
            r = self.rw(reg) - 1
            self.c = r >= 0
            self.z = r & 0xFFFF == 0
            self.ww(reg, r)
        elif base in (0x70, 0x90, 0x94):                     # ANDB, ORB, XORB
            v = self._val(self._operand(aa, 1), 1)
            dst = self._fetch()
            r = {0x70: self.rb(dst) & v, 0x90: self.rb(dst) | v,
                 0x94: self.rb(dst) ^ v}[base]
            self.z = r == 0
            self.c = False
            self.wb(dst, r)
        elif op == 0x08:                                     # SHR, a word
            n, reg = self._fetch(), self._fetch()
            if n > 15:
                raise NotImplementedError("a shift by a register")
            v = self.rw(reg)
            self.c = bool(n and (v >> (n - 1)) & 1)
            v >>= n
            self.z = v == 0
            self.ww(reg, v)
        elif op == 0x0C:                                     # SHRL, a long
            n, reg = self._fetch(), self._fetch()
            if n > 15:
                raise NotImplementedError("a shift by a register")
            v = self.rw(reg) | self.rw(reg + 2) << 16
            self.c = bool(n and (v >> (n - 1)) & 1)
            v >>= n
            self.z = v == 0
            self.ww(reg, v)
            self.ww(reg + 2, v >> 16)
        elif op == 0xC8:                                     # PUSH register
            self._push(self.rw(self._fetch()))
        elif op == 0xCC:                                     # POP register
            self.ww(self._fetch(), self._pop())
        elif op in (0xD7, 0xD3, 0xDF, 0xDB, 0xD9, 0xD1):     # JNE, JNC, JE, JC, JH, JNH
            d = self._fetch()
            d -= 256 if d >= 128 else 0
            take = {0xD7: not self.z, 0xD3: not self.c, 0xDF: self.z,
                    0xDB: self.c, 0xD9: self.c and not self.z,
                    0xD1: not self.c or self.z}[op]
            if take:
                self.pc = (self.pc + d) & 0xFFFF
        elif 0x30 <= op <= 0x3F:                             # JBC, JBS
            reg = self._fetch()
            d = self._fetch()
            d -= 256 if d >= 128 else 0
            bit = (self.rb(reg) >> (op & 7)) & 1
            if bool(bit) == bool(op & 8):
                self.pc = (self.pc + d) & 0xFFFF
        elif 0x20 <= op <= 0x27:                             # SJMP
            d = (op & 7) << 8 | self._fetch()
            d -= 0x800 if d & 0x400 else 0
            self.pc = (self.pc + d) & 0xFFFF
        elif op in (0xE7, 0xEF):                             # LJMP, LCALL
            d = self._fetch() | self._fetch() << 8
            if op == 0xEF:
                self._push(self.pc)
            self.pc = (self.pc + d) & 0xFFFF
        elif op in (0xFA, 0xFB, 0xFD):                       # DI, EI, NOP: nothing
            pass                                             # here to mask or pass
        else:
            raise NotImplementedError(f"opcode {op:02X} at {at:04X}")

    def run(self, start, stop_at, limit=2000):
        """From `start` until the program counter is in `stop_at`;
        returns how many instructions that took."""
        self.pc = start
        n = 0
        while self.pc not in stop_at:
            self.step()
            n += 1
            if n > limit:
                raise RuntimeError("did not stop")
        return n
