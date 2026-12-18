#!/usr/bin/env python3
"""A very small MCS-96 assembler, and an interpreter for what it assembles.

Not the canfuel firmware: this is for the car's own engine ECU (Bosch
Motronic M5.9.2), whose processor is of the Intel MCS-96 family. Written
18/12/2026 for the one piece of code this project puts into that ECU, the
frame of its own figures (`m59tel.py`; ecu/README.md, *The ECU's own
figures on the bus*). It knows the instructions that patch uses, and
`LDBZE` of the ECU's own dispatcher the patch is entered from, and no
more:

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

    # ---- loads and stores; memory by its 16-bit address, long-indexed on
    #      register 00 (which reads 0), as the ECU's own code does it
    def ldb_mem(self, dst, addr):
        self._emit(f"LDB {dst:02X},{addr:04X}[00]", 0xB3, 0x01, *self._w(addr), dst)

    def ld_mem(self, dst, addr):
        self._emit(f"LD {dst:02X},{addr:04X}[00]", 0xA3, 0x01, *self._w(addr), dst)

    def ldb_imm(self, dst, v):
        self._emit(f"LDB {dst:02X},#{v:02X}", 0xB1, v, dst)

    def stb_mem(self, src, addr):
        self._emit(f"STB {src:02X},{addr:04X}[00]", 0xC7, 0x01, *self._w(addr), src)

    def push(self, reg):
        self._emit(f"PUSH {reg:02X}", 0xC8, reg)

    def pop(self, reg):
        self._emit(f"POP {reg:02X}", 0xCC, reg)

    # ---- arithmetic
    def cmpb_mem(self, reg, addr):
        self._emit(f"CMPB {reg:02X},{addr:04X}[00]", 0x9B, 0x01, *self._w(addr), reg)

    def cmpb_imm(self, reg, v):
        self._emit(f"CMPB {reg:02X},#{v:02X}", 0x99, v, reg)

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

    # ---- jumps
    def _rel8(self, text, op, label, *pre):
        self._emit(text, op, *pre, 0, to=label)
        self.fix.append((len(self.code) - 1, "rel8", label))

    def jne(self, label):
        self._rel8("JNE", 0xD7, label)

    def jnc(self, label):
        self._rel8("JNC", 0xD3, label)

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

    def finish(self):
        for pos, kind, label in self.fix:
            t = self.labels[label]
            if kind == "rel8":
                d = t - (self.org + pos + 1)
                if not -128 <= d <= 127:
                    raise ValueError(f"{label}: out of a short jump's reach ({d})")
                self.code[pos] = d & 0xFF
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


class Cpu:
    """The subset, run. Register 00 reads 0, register 02 reads all ones.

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

    def rw(self, a):
        return self.rb(a) | self.rb(a + 1) << 8

    def ww(self, a, v):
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
        if aa == 2:
            raise NotImplementedError("an indirect operand")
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
        elif base in (0x98, 0x78, 0x68):                     # CMPB, SUBB, SUB
            w = 2 if base == 0x68 else 1
            v = self._val(self._operand(aa, w), w)
            dst = self._fetch()
            r = (self.rb(dst) if w == 1 else self.rw(dst)) - v
            self.c = r >= 0                                  # no borrow
            r &= 0xFF if w == 1 else 0xFFFF
            self.z = r == 0
            if base != 0x98:
                (self.wb if w == 1 else self.ww)(dst, r)
        elif base in (0x70, 0x90):                           # ANDB, ORB
            v = self._val(self._operand(aa, 1), 1)
            dst = self._fetch()
            r = self.rb(dst) & v if base == 0x70 else self.rb(dst) | v
            self.z = r == 0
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
        elif op == 0xC8:                                     # PUSH register
            self._push(self.rw(self._fetch()))
        elif op == 0xCC:                                     # POP register
            self.ww(self._fetch(), self._pop())
        elif op in (0xD7, 0xD3):                             # JNE, JNC
            d = self._fetch()
            d -= 256 if d >= 128 else 0
            if not (self.z if op == 0xD7 else self.c):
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
