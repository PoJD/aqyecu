#!/usr/bin/env python3
"""The processor of the engine ECU at the desk: an 8XC196Kx, whole.

Not the canfuel firmware: this is for the car's own engine ECU (Bosch
Motronic M5.9.2). Written 23/12/2026 **from Intel's manual, not from
`m96asm.py`** (*8XC196Kx, 8XC196Jx, 87C196CA Microcontroller Family User's
Manual*, 272258-002: Table A-6 what each instruction does and to which
flags, A-9 how many states it takes, 4-3 to 4-12 the memory and its
windows, chapter 5 the interrupts and the PTS), so that a slip in this
project's own reading of an opcode shows as two answers. `m96asm.Cpu`,
the interpreter the desk's checks run on, knows 60-odd instruction forms,
two flags, no interrupt and no time; this one knows the whole set, six
flags, the stack where the ECU has it, the register windows, the
interrupts and the PTS, and counts the states.

    cpu = Cpu(bus)          # bus: what stands round the processor
    cpu.reset()
    cpu.run(states)

`bus` gives `code(pc)` (the byte an instruction fetch reads), `m` (the 64 KB
a data access sees), `slow` and `wslow` (256 flags each: a page whose reads,
or writes, go through the bus's own `rb` / `rw` / `wb` / `ww`, everything
else is plain memory), `bank` (what of the
code's space may change: part of the decoder's key) and `tick(states)`,
called when `cpu.states` has reached `cpu.due`; `m59ecu.py` is the ECU's.

**What it holds to**: a word at an odd address, an opcode the part has not
got, a write into the flash and a fetch from where no code is stop it with
`Fault` -- the processor would do *something*, and the manual does not say
what. **What it is not**: the states are the table's, a bus with no wait
state and a queue that is never empty; the flags the manual calls undefined
(`ST` after a multiply, `N` after NORML, the quotient of an overflowed
divide) are left at what is easiest, none of ours may lean on one.

Holds no ECU code and reads no image. Standard library only.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m96dis   # noqa: E402  (an instruction's length, for `Cpu.waits`)

SP = 0x18
Z, N, V, VT, C, PSE, I, ST = 0x80, 0x40, 0x20, 0x10, 0x08, 0x04, 0x02, 0x01


class Fault(Exception):
    """The program did what the part's manual gives no answer for."""


class Reset(Exception):
    """RST, a wrong IDLPD key or the watchdog."""


# Table A-9: direct, immediate, then (register, memory) for indirect,
# indirect with autoincrement, short and long indexed.
_G1W2 = (4, 5, (6, 8), (7, 9), (6, 8), (7, 9))
_G1B2 = (4, 4, (6, 8), (7, 9), (6, 8), (7, 9))
_G1W3 = (5, 6, (7, 10), (8, 11), (7, 10), (8, 11))
_G1B3 = (5, 5, (7, 10), (8, 11), (7, 10), (8, 11))
_MULU = (14, 15, (16, 19), (17, 19), (17, 20), (18, 21))
_MULUB = (10, 10, (12, 15), (13, 15), (12, 16), (14, 17))
_MUL = (16, 17, (18, 21), (19, 22), (19, 22), (20, 23))
_MULB = (12, 12, (14, 17), (15, 18), (15, 18), (16, 19))
_DIVU = (24, 25, (26, 29), (27, 30), (27, 30), (28, 31))
_DIVUB = (16, 16, (18, 21), (19, 22), (19, 22), (20, 23))
_DIV = (26, 27, (28, 31), (29, 32), (29, 32), (30, 33))
_DIVB = (18, 18, (20, 23), (21, 24), (21, 24), (22, 25))
_LD = (4, 5, (5, 8), (6, 8), (6, 9), (7, 10))
_LDB = (4, 4, (5, 8), (6, 8), (6, 9), (7, 10))
_ST = (4, 0, (5, 8), (6, 9), (6, 9), (7, 10))
_STB = (4, 0, (5, 8), (6, 8), (6, 9), (7, 10))
_PUSH = (8, 9, (11, 14), (12, 15), (12, 15), (13, 16))      # the stack in memory
_POP = (11, 0, (13, 15), (14, 16), (14, 16), (15, 17))

#        op: (name, operands, bytes of an operand, states)
_ALU = {
    0x40: ("and", 3, 2, _G1W3), 0x44: ("add", 3, 2, _G1W3),
    0x48: ("sub", 3, 2, _G1W3), 0x4C: ("mulu", 3, 2, _MULU),
    0x50: ("and", 3, 1, _G1B3), 0x54: ("add", 3, 1, _G1B3),
    0x58: ("sub", 3, 1, _G1B3), 0x5C: ("mulu", 3, 1, _MULUB),
    0x60: ("and", 2, 2, _G1W2), 0x64: ("add", 2, 2, _G1W2),
    0x68: ("sub", 2, 2, _G1W2), 0x6C: ("mulu", 2, 2, _MULU),
    0x70: ("and", 2, 1, _G1B2), 0x74: ("add", 2, 1, _G1B2),
    0x78: ("sub", 2, 1, _G1B2), 0x7C: ("mulu", 2, 1, _MULUB),
    0x80: ("or", 2, 2, _G1W2), 0x84: ("xor", 2, 2, _G1W2),
    0x88: ("cmp", 2, 2, _G1W2), 0x8C: ("divu", 2, 2, _DIVU),
    0x90: ("or", 2, 1, _G1B2), 0x94: ("xor", 2, 1, _G1B2),
    0x98: ("cmp", 2, 1, _G1B2), 0x9C: ("divu", 2, 1, _DIVUB),
    0xA0: ("ld", 2, 2, _LD), 0xA4: ("addc", 2, 2, _G1W2),
    0xA8: ("subc", 2, 2, _G1W2), 0xAC: ("ldbze", 2, 1, _LDB),
    0xB0: ("ld", 2, 1, _LDB), 0xB4: ("addc", 2, 1, _G1B2),
    0xB8: ("subc", 2, 1, _G1B2), 0xBC: ("ldbse", 2, 1, _LDB),
}
_SIGNED = {0x4C: ("mul", 3, 2, _MUL), 0x5C: ("mul", 3, 1, _MULB),
           0x6C: ("mul", 2, 2, _MUL), 0x7C: ("mul", 2, 1, _MULB),
           0x8C: ("div", 2, 2, _DIV), 0x9C: ("div", 2, 1, _DIVB)}
# instructions an interrupt is not acknowledged straight after (5.4.1)
_LOGIC = ("and", "or", "xor")


def s8(b):
    return b - 0x100 if b & 0x80 else b


def s16(w):
    return w - 0x10000 if w & 0x8000 else w


def _trunc(n, d):
    """Division as the part does it: towards nought, the remainder with the
    dividend's sign."""
    q = abs(n) // abs(d)
    q = -q if (n < 0) != (d < 0) else q
    return q, n - q * d


class Cpu:
    """One processor on its `bus`. `psw` holds the eight flags as PUSHF
    writes them; `states` the time since the power came on; `deepest` the
    lowest the stack pointer has stood."""

    def __init__(self, bus):
        self.bus = bus
        self.m = bus.m
        self.pc = 0x2080
        self.psw = 0
        self.states = 0
        self.due = 0
        self.attn = False           # something may have made an interrupt due
        self.deepest = 0xFFFF
        self.taken = []             # nothing, or the interrupts taken if `log`
        self.log = False
        self.instructions = 0
        self.wait = self.debt = 0   # more states for each byte of code, and the part of one owed
        self._cache = {}
        self._ops = self._key = None
        self.rekey()

    def reset(self):
        for a in range(0x18):
            self.m[a] = 0
        self.m[2] = self.m[3] = 0xFF
        self.psw = 0
        self.pc = 0x2080
        self.attn = False
        self.rekey()

    # ---- memory
    def rekey(self):
        """The decoder's cache for this window and this bank: a register's
        address is worked out once, when the instruction is decoded."""
        k = (self.m[0x14] & 0x7F, self.bus.bank)
        if k != self._key:
            self._key = k
            self._ops = self._cache.setdefault(k, {})

    def reg(self, a):
        """Where a register-direct operand stands (4.2, *Windowing*)."""
        w = self.m[0x14] & 0x7F
        if w & 0x40:
            if a < 0xE0:
                return a
            n, size, at = w & 0x3F, 0x20, a - 0xE0
        elif w & 0x20:
            if a < 0xC0:
                return a
            n, size, at = w & 0x1F, 0x40, a - 0xC0
        elif w & 0x10:
            if a < 0x80:
                return a
            n, size, at = w & 0x0F, 0x80, a - 0x80
        else:
            return a
        base = n * size
        if base >= 0x400:                   # the registers of the peripherals
            base += 0x1800
        return base + at

    def rb(self, a):
        a &= 0xFFFF
        if self.bus.slow[a >> 8] or a < SP:
            return self.bus.rb(a) if a >= SP else self.sfr_read(a)
        return self.m[a]

    def rw(self, a):
        a &= 0xFFFF
        if a & 1:
            raise Fault(f"a word read at the odd address {a:04X} near {self.pc:04X}")
        if self.bus.slow[a >> 8] or a < SP:
            if a >= SP:
                return self.bus.rw(a)
            return self.sfr_read(a) | self.sfr_read(a + 1) << 8
        return self.m[a] | self.m[a + 1] << 8

    def wb(self, a, v):
        a &= 0xFFFF
        if a < SP:
            self.sfr_write(a, v & 0xFF)
        elif self.bus.wslow[a >> 8]:
            self.bus.wb(a, v & 0xFF)
        else:
            self.m[a] = v & 0xFF

    def ww(self, a, v):
        a &= 0xFFFF
        if a & 1:
            raise Fault(f"a word written at the odd address {a:04X} near {self.pc:04X}")
        if a < SP:
            self.sfr_write(a, v & 0xFF)
            self.sfr_write(a + 1, v >> 8 & 0xFF)
        elif self.bus.wslow[a >> 8]:
            self.bus.ww(a, v & 0xFFFF)
        else:
            self.m[a] = v & 0xFF
            self.m[a + 1] = v >> 8 & 0xFF

    def sfr_read(self, a):
        return self.m[a]

    def sfr_write(self, a, v):
        if a in (0, 1, 2, 3):
            return
        self.m[a] = v
        if a == 0x0A:
            self.bus.watchdog(v)
        elif a == 0x14:
            self.rekey()
        else:
            self.attn = True

    def push(self, v):
        sp = (self.m[SP] | self.m[SP + 1] << 8) - 2 & 0xFFFF
        if sp & 1:
            raise Fault(f"the stack at the odd address {sp:04X}")
        self.m[SP], self.m[SP + 1] = sp & 0xFF, sp >> 8
        if sp < self.deepest:
            self.deepest = sp
        self.ww(sp, v)

    def pop(self):
        sp = self.m[SP] | self.m[SP + 1] << 8
        v = self.rw(sp)
        sp = sp + 2 & 0xFFFF
        self.m[SP], self.m[SP + 1] = sp & 0xFF, sp >> 8
        return v

    @property
    def sp(self):
        return self.m[SP] | self.m[SP + 1] << 8

    # ---- interrupts
    def pend(self, n):
        """Interrupt `n` (0 to 15) asked for."""
        self.m[0x09 if n < 8 else 0x12] |= 1 << (n & 7)
        self.attn = True

    def service(self):
        """The highest interrupt due, taken: a PTS cycle or the call of its
        routine (figure 5-1). Every PTS cycle comes before every routine."""
        m = self.m
        pend = m[0x09] | m[0x12] << 8
        mask = m[0x08] | m[0x13] << 8
        sel = m[0x04] | m[0x05] << 8
        srv = m[0x06] | m[0x07] << 8
        on = pend & mask
        if self.psw & PSE:
            pts = on & sel & 0x7FFF
            if pts:
                n = pts.bit_length() - 1
                self._unpend(n)
                self.pts(n)
                return True
        std = (on & ~sel if self.psw & PSE else on) | srv & mask
        if self.psw & I and std & 0x7FFF:
            n = (std & 0x7FFF).bit_length() - 1
            if srv & mask & 1 << n:
                m[0x06 + (n >> 3)] &= ~(1 << (n & 7)) & 0xFF
            else:
                self._unpend(n)
            at = (0x2000 if n < 8 else 0x2020) + 2 * n
            if self.log:
                self.taken.append((self.states, n, self.pc))
            self.push(self.pc)
            self.pc = self.bus.vector(at)
            self.states += 13
            return True
        self.attn = False
        return False

    def _unpend(self, n):
        self.m[0x09 if n < 8 else 0x12] &= ~(1 << (n & 7)) & 0xFF

    def pts(self, n):
        """One PTS cycle for interrupt `n` (5.6)."""
        cb = self.bus.vector(0x2040 + 2 * n)
        rb, rw, wb, ww = self.rb, self.rw, self.wb, self.ww
        count, con = rb(cb), rb(cb + 1)
        mode = con >> 5
        if mode in (0, 4):                              # block, single transfer
            size = 1 if con & 0x10 else 2
            src, dst = rw(cb + 2), rw(cb + 4)
            s, d = src, dst
            blocks = rb(cb + 6) if mode == 0 else 1
            for _ in range(blocks or 1):
                (wb if size == 1 else ww)(d, (rb if size == 1 else rw)(s))
                s += size if con & 0x02 else 0
                d += size if con & 0x01 else 0
            if con & 0x08:
                ww(cb + 2, s)
            if con & 0x04:
                ww(cb + 4, d)
            self.states += 25 if mode == 4 else 19 + 7 * (blocks or 1)
        elif mode == 6:                                 # the A/D scan (5.6.5)
            p1, p2 = rw(cb + 2), rw(cb + 4)
            cmd = rw(p1)
            ww(p1 + 2, rw(p2))
            self.wb(p2 + 2, cmd & 0xFF)
            if con & 0x08:
                ww(cb + 2, p1 + 4)
            self.states += 25
        else:
            raise Fault(f"PTS mode {mode} (interrupt {n}, its block at {cb:04X})")
        count = count - 1 & 0xFF
        wb(cb, count)
        if not count:
            self.m[0x04 + (n >> 3)] &= ~(1 << (n & 7)) & 0xFF
            self.m[0x06 + (n >> 3)] |= 1 << (n & 7)
            self.attn = True
        if self.log:
            self.taken.append((self.states, n + 0x10, self.pc))

    # ---- running
    def step(self):
        """One instruction, whatever the PTS and the interrupts due before it."""
        if self.states >= self.due:
            self.bus.tick(self.states)
        op = self._ops.get(self.pc) or self._decode(self.pc)
        self.pc = op[1]
        self.states += op[0]()
        self.instructions += 1
        if self.attn and not op[2]:
            self.service()

    def run(self, states=None, stop=(), limit=None):
        """Until `states` more have gone, or the program counter stands in
        `stop` (before that instruction). Returns the pc."""
        end = self.states + states if states is not None else float("inf")
        n = 0
        bus = self.bus
        while self.states < end:
            pc = self.pc
            if pc in stop and n:
                break
            if self.states >= self.due:
                bus.tick(self.states)
            op = self._ops.get(pc) or self._decode(pc)
            self.pc = op[1]
            self.states += op[0]()
            n += 1
            if self.attn and not op[2]:
                self.service()
            if limit is not None and n >= limit:
                raise Fault(f"did not stop: {limit} instructions, at {self.pc:04X}")
        self.instructions += n
        return self.pc

    def waits(self, a_byte):
        """The bus slower from now on: `a_byte` more states for every byte of
        code fetched, a part of a state kept until it is a whole one."""
        self.wait, self.debt = a_byte, 0
        self._cache = {}
        self._ops = self._key = None
        self.rekey()

    def _waiting(self, fn, more):
        def run():
            took = fn()
            self.debt += more
            whole = int(self.debt)
            self.debt -= whole
            return took + whole
        return run

    # ---- the decoder: a closure for each instruction, the way on from it,
    #      whether an interrupt waits one instruction more
    def _decode(self, pc):
        start = pc
        code = self.bus.code
        op = code(pc)
        p = pc + 1
        fn = None
        held = False
        if op == 0xFE:
            inner = code(p)
            if inner & 0xFC not in _SIGNED:
                raise Fault(f"FE before {inner:02X} at {start:04X}")
            fn, p = self._alu(p + 1, inner, _SIGNED[inner & 0xFC])
        elif 0x40 <= op <= 0xBF:
            d = _ALU[op & 0xFC]
            fn, p = self._alu(p, op, d)
            held = d[0] in _LOGIC
        else:
            fn, p, held = self._other(p, op, start)
        if self.wait:
            size = m96dis.decode(bytes(code(start + i) for i in range(8)), 0).size   # p may be where a jump goes
            fn = self._waiting(fn, size * self.wait)
        entry = (fn, p & 0xFFFF, held)
        self._ops[start] = entry
        return entry

    def _where(self, p, aa, size, states):
        """A general operand: (its address as a function -- None if it is
        immediate --, the immediate, the fixed register address or None,
        the states as (register, memory), where the instruction goes on)."""
        code = self.bus.code
        b = code(p)
        if aa == 0:
            a = self.reg(b)
            if size == 2 and a & 1:
                raise Fault(f"a word register at the odd address {b:02X} near {p:04X}")
            return None, None, a, (states[0], states[0]), p + 1
        if aa == 1:
            if size == 1:
                return None, b, None, (states[1], states[1]), p + 1
            return None, b | code(p + 1) << 8, None, (states[1], states[1]), p + 2
        base = self.reg(b & 0xFE)
        m = self.m
        rw, ww = self.rw, self.ww
        if aa == 2:
            if not b & 1:
                def where():
                    return m[base] | m[base + 1] << 8
                if base < SP or base >= 0x200:
                    def where():                                        # noqa: F811
                        return rw(base)
                return where, None, None, states[2], p + 1

            def where():
                a = rw(base)
                ww(base, a + size)
                return a
            return where, None, None, states[3], p + 1
        if b & 1:
            d = code(p + 1) | code(p + 2) << 8
            t, p = states[5], p + 3
        else:
            d = s8(code(p + 1))
            t, p = states[4], p + 2
        if b & 0xFE == 0:
            # the register of noughts: a fixed address, in memory as it is
            fixed = d & 0xFFFF

            def where():
                return fixed
            return where, None, None, t, p
        if base < SP or base >= 0x200:
            def where():
                return rw(base) + d & 0xFFFF
        else:
            def where():
                return (m[base] | m[base + 1] << 8) + d & 0xFFFF
        return where, None, None, t, p

    def _reader(self, w, size):
        """A function giving (value, states) made of `_where`'s answer."""
        where, imm, fixed, t, _ = w
        m = self.m
        if imm is not None:
            r = (imm, t[0])
            return lambda: r
        t0, t1 = t
        if fixed is not None:
            if SP <= fixed < 0x200:
                if size == 1:
                    return lambda: (m[fixed], t0)
                return lambda: (m[fixed] | m[fixed + 1] << 8, t0)
            rd = self.rb if size == 1 else self.rw
            return lambda: (rd(fixed), t0)
        rd = self.rb if size == 1 else self.rw

        def read():
            a = where()
            return rd(a), (t0 if a < 0x200 or 0x1F00 <= a < 0x1FE0 else t1)
        return read

    def _setter(self, a, size):
        m = self.m
        if size == 2 and a & 1:
            raise Fault(f"a word register at the odd address {a:04X}")
        if SP <= a < 0x200:
            if size == 1:
                def put(v):
                    m[a] = v
            else:
                def put(v):
                    m[a] = v & 0xFF
                    m[a + 1] = v >> 8
            return put
        if size == 1:
            return lambda v: self.wb(a, v)
        return lambda v: self.ww(a, v)

    def _getter(self, a, size):
        m = self.m
        if size == 2 and a & 1:
            raise Fault(f"a word register at the odd address {a:04X}")
        if SP <= a < 0x200:
            if size == 1:
                return lambda: m[a]
            return lambda: m[a] | m[a + 1] << 8
        if size == 1:
            return lambda: self.rb(a)
        return lambda: self.rw(a)

    def _alu(self, p, op, d):
        name, nops, size, states = d
        w = self._where(p, op & 3, size, states)
        p = w[4]
        code = self.bus.code
        read = self._reader(w, size)
        src = self.reg(code(p)) if nops == 3 else None
        p += nops == 3
        dst = self.reg(code(p))
        p += 1
        top = 0xFF if size == 1 else 0xFFFF
        sign = 0x80 if size == 1 else 0x8000
        cpu = self

        if name == "ld":
            put = self._setter(dst, size)

            def fn():
                v, t = read()
                put(v)
                return t
            return fn, p
        if name in ("ldbze", "ldbse"):
            put = self._setter(dst, 2)
            ext = name == "ldbse"

            def fn():
                v, t = read()
                put(v | 0xFF00 if ext and v & 0x80 else v)
                return t
            return fn, p

        if name in ("mulu", "mul"):
            get = self._getter(dst if src is None else src, size)
            signed = name == "mul"
            conv = s8 if size == 1 else s16
            if size == 1:
                put = self._setter(dst, 2)
            else:
                if dst & 3:
                    raise Fault(f"a long register at {dst:04X} near {p:04X}")
                lo, hi = self._setter(dst, 2), self._setter(dst + 2, 2)

            def fn():
                v, t = read()
                x = get()
                r = conv(x) * conv(v) if signed else x * v
                if size == 1:
                    put(r & 0xFFFF)
                else:
                    lo(r & 0xFFFF)
                    hi(r >> 16 & 0xFFFF)
                return t
            return fn, p

        if name in ("divu", "div"):
            signed = name == "div"
            if size == 2 and dst & 3:
                raise Fault(f"a long register at {dst:04X} near {p:04X}")
            get = self._getter(dst, 2)
            getm = self._getter(dst + 2, 2) if size == 2 else None
            put = self._setter(dst, 2)
            putm = self._setter(dst + 2, 2) if size == 2 else None
            bits = 8 * size

            def fn():
                v, t = read()
                n = get() if size == 1 else get() | getm() << 16
                over = not v
                if over:
                    q = rem = 0
                elif signed:
                    if n >> 2 * bits - 1:
                        n -= 1 << 2 * bits
                    q, rem = _trunc(n, v - (1 << bits) if v & sign else v)
                    over = not -(top >> 1) <= q <= top >> 1
                else:
                    q, rem = divmod(n, v)
                    over = q > top
                r = (q & top) | (rem & top) << bits
                if size == 1:
                    put(r)
                else:
                    put(r & 0xFFFF)
                    putm(r >> 16)
                cpu.psw = cpu.psw & ~V | (V | VT if over else 0)
                return t
            return fn, p

        get = self._getter(dst if src is None else src, size)
        put = self._setter(dst, size)
        if name in _LOGIC:
            fun = {"and": lambda a, b: a & b, "or": lambda a, b: a | b,
                   "xor": lambda a, b: a ^ b}[name]

            def fn():
                v, t = read()
                r = fun(get(), v)
                put(r)
                cpu.psw = (cpu.psw & (VT | PSE | I | ST) | (0 if r else Z)
                           | (N if r & sign else 0))
                return t
            return fn, p
        if name in ("add", "addc"):
            carry = name == "addc"

            def fn():
                v, t = read()
                x = get()
                f = cpu.psw
                r = x + v + (1 if carry and f & C else 0)
                q = r & top
                g = f & (VT | PSE | I | ST)
                if r > top:
                    g |= C
                if (x ^ q) & (v ^ q) & sign:
                    g |= V | VT
                    if not q & sign:        # the true sign, whatever the word says
                        g |= N
                elif q & sign:
                    g |= N
                if not q and (not carry or f & Z):
                    g |= Z
                put(q)
                cpu.psw = g
                return t
            return fn, p

        # sub, subc, cmp
        borrow, keep = name == "subc", name != "cmp"

        def fn():
            v, t = read()
            x = get()
            f = cpu.psw
            r = x - v - (1 if borrow and not f & C else 0)
            q = r & top
            g = f & (VT | PSE | I | ST)
            if r >= 0:
                g |= C
            if (x ^ v) & (x ^ q) & sign:
                g |= V | VT
                if not q & sign:            # the true sign again
                    g |= N
            elif q & sign:
                g |= N
            if not q and (not borrow or f & Z):
                g |= Z
            if keep:
                put(q)
            cpu.psw = g
            return t
        return fn, p

    def _count(self, b):
        """A shift's count: 0 to 15 as it stands, else a register's."""
        if b < 16:
            return lambda: b
        get = self._getter(self.reg(b), 1)
        return lambda: get() & 0x1F

    def _shift(self, p, op):
        code = self.bus.code
        count, a = self._count(code(p)), self.reg(code(p + 1))
        size = 1 if op & 0x10 else 4 if op & 0x0C == 0x0C else 2
        kind = {0: "r", 1: "l", 2: "a"}[op & 3]
        cpu = self
        bits = 8 * size
        top, sign = (1 << bits) - 1, 1 << bits - 1
        if size == 4:
            if a & 3:
                raise Fault(f"a long register at {a:04X} near {p:04X}")
            g0, g1 = self._getter(a, 2), self._getter(a + 2, 2)
            p0, p1 = self._setter(a, 2), self._setter(a + 2, 2)

            def get():
                return g0() | g1() << 16

            def put(v):
                p0(v & 0xFFFF)
                p1(v >> 16)
        else:
            get, put = self._getter(a, size), self._setter(a, size)
        base = 7 if size == 4 else 6

        def fn():
            k = count()
            x = get()
            f = cpu.psw & (VT | PSE | I | ST)
            if kind == "l":
                r = x << k & top
                if 0 < k <= bits and x >> bits - k & 1:
                    f |= C
                # the overflow flag: the top bit changed on the way
                y = x
                for _ in range(k):
                    if (y ^ y << 1) & sign:
                        f |= V | VT
                        break
                    y = y << 1 & top
            else:
                y = x - (1 << bits) if kind == "a" and x & sign else x
                r = y >> k & top
                f &= ~ST
                if k:
                    if y >> k - 1 & 1:
                        f |= C
                    if y & (1 << k - 1) - 1:
                        f |= ST
            if not r:
                f |= Z
            if r & sign and kind != "r":
                f |= N
            put(r)
            cpu.psw = f
            return base + (k or 1)
        return fn, p + 2

    def _norml(self, p):
        code = self.bus.code
        out, a = self._setter(self.reg(code(p)), 1), self.reg(code(p + 1))
        if a & 3:
            raise Fault(f"a long register at {a:04X} near {p:04X}")
        g0, g1 = self._getter(a, 2), self._getter(a + 2, 2)
        p0, p1 = self._setter(a, 2), self._setter(a + 2, 2)
        cpu = self

        def fn():
            x, k = g0() | g1() << 16, 0
            while not x & 0x80000000 and k < 31:
                x, k = x << 1 & 0xFFFFFFFF, k + 1
            p0(x & 0xFFFF)
            p1(x >> 16)
            out(k)
            cpu.psw = (cpu.psw & (V | VT | PSE | I | ST)
                       | (N if x & 0x80000000 else Z))
            return 8 + (k or 1)
        return fn, p + 2

    def _one(self, p, op):
        code = self.bus.code
        a = self.reg(code(p))
        size = 1 if op & 0x10 else 2
        top, sign = (0xFF, 0x80) if size == 1 else (0xFFFF, 0x8000)
        kind = op & 0x0F
        cpu = self
        put = self._setter(a, size)
        if kind == 1:                                        # CLR
            def fn():
                put(0)
                cpu.psw = cpu.psw & (VT | PSE | I | ST) | Z
                return 3
            return fn, p + 1
        get = self._getter(a, size)
        if kind == 6:                                        # EXT, EXTB
            if size == 2:
                if a & 3:
                    raise Fault(f"a long register at {a:04X} near {p:04X}")
                high = self._setter(a + 2, 2)
            else:
                if a & 1:
                    raise Fault(f"a word register at {a:04X} near {p:04X}")
                high = self._setter(a + 1, 1)

            def fn():
                x = get()
                high(top if x & sign else 0)
                cpu.psw = (cpu.psw & (VT | PSE | I | ST)
                           | (0 if x else Z) | (N if x & sign else 0))
                return 4
            return fn, p + 1

        def fn():
            x = get()
            f = cpu.psw & (VT | PSE | I | ST)
            if kind == 2:                                    # NOT
                r = x ^ top
            elif kind == 3:                                  # NEG: 0 - x
                r = -x & top
                f |= (0 if x else C) | (V | VT if x == sign else 0)
            elif kind == 5:                                  # DEC
                r = x - 1 & top
                f |= (C if x else 0) | (V | VT if x == sign else 0)
            else:                                            # INC
                r = x + 1 & top
                f |= (0 if r else C) | (V | VT if r == sign else 0)
            put(r)
            # the sign is the true one through an overflow (Table A-2)
            neg = bool(r & sign) != bool(f & V)
            cpu.psw = f | (0 if r else Z) | (N if neg else 0)
            return 3
        return fn, p + 1

    def _other(self, p, op, start):
        code = self.bus.code
        cpu = self
        m = self.m
        if op in (0x01, 0x02, 0x03, 0x05, 0x06, 0x07,
                  0x11, 0x12, 0x13, 0x15, 0x16, 0x17):
            fn, p = self._one(p, op)
            return fn, p, False
        if op in (0x08, 0x09, 0x0A, 0x0C, 0x0D, 0x0E, 0x18, 0x19, 0x1A):
            fn, p = self._shift(p, op)
            return fn, p, False
        if op == 0x0F:
            fn, p = self._norml(p)
            return fn, p, False
        if op == 0x00:
            return (lambda: 3), p + 1, False
        if op in (0x04, 0x14, 0x0B, 0x1B):                   # XCH, XCHB
            size = 1 if op & 0x10 else 2
            w = self._where(p, 3 if op & 8 else 0, size, (5, 0, 0, 0, (8, 13), (9, 14)))
            p = w[4]
            a = self.reg(code(p))
            get, put = self._getter(a, size), self._setter(a, size)
            rd, wr = (self.rb, self.wb) if size == 1 else (self.rw, self.ww)
            where, fixed, t = w[0], w[2], w[3]

            def fn():
                at = fixed if where is None else where()
                x, y = rd(at), get()
                put(x)
                wr(at, y)
                return t[0] if at < 0x200 else t[1]
            return fn, p + 1, False
        if op & 0xF0 == 0x20:                                # SJMP, SCALL
            d = (op & 7) << 8 | code(p)
            d -= 0x800 if d & 0x400 else 0
            to = p + 1 + d & 0xFFFF
            if op < 0x28:
                return (lambda: 7), to, False
            back = p + 1 & 0xFFFF

            def fn():
                cpu.push(back)
                return 13
            return fn, to, False
        if op & 0xF0 == 0x30:                                # JBC, JBS
            get = self._getter(self.reg(code(p)), 1)
            to = p + 2 + s8(code(p + 1)) & 0xFFFF
            bit = 1 << (op & 7)
            if op & 8:
                def fn():
                    if get() & bit:
                        cpu.pc = to
                        return 9
                    return 5
            else:
                def fn():
                    if get() & bit:
                        return 5
                    cpu.pc = to
                    return 9
            return fn, p + 2, False
        if op & 0xFC in (0xC0, 0xC4) and op not in (0xC1, 0xC5):    # ST, STB
            size = 2 if op < 0xC4 else 1
            w = self._where(p, op & 3, size, _ST if size == 2 else _STB)
            p = w[4]
            get = self._getter(self.reg(code(p)), size)
            where, fixed, (t0, t1) = w[0], w[2], w[3]
            if where is None:
                put = self._setter(fixed, size)

                def fn():
                    put(get())
                    return t0
            else:
                wr = self.wb if size == 1 else self.ww

                def fn():
                    v = get()
                    a = where()
                    wr(a, v)
                    return t0 if a < 0x200 or 0x1F00 <= a < 0x1FE0 else t1
            return fn, p + 1, False
        if op in (0xC1, 0xCD):                               # BMOV, BMOVI
            get = self._getter(self.reg(code(p)), 2)
            a = self.reg(code(p + 1))
            if a & 3:
                raise Fault(f"BMOV's pointers at {a:04X} near {p:04X}")

            def fn():
                s, d, k = cpu.rw(a), cpu.rw(a + 2), get()
                if not k:
                    raise Fault(f"BMOV of nothing at {start:04X}")
                for _ in range(k):
                    cpu.ww(d, cpu.rw(s))
                    s, d = s + 2, d + 2
                cpu.ww(a, s)
                cpu.ww(a + 2, d)
                return 6 + 14 * k
            return fn, p + 2, False
        if op == 0xC5:                                       # CMPL
            b, a = self.reg(code(p)), self.reg(code(p + 1))
            if a & 3 or b & 3:
                raise Fault(f"CMPL of {a:04X} and {b:04X} near {p:04X}")

            def fn():
                x = cpu.rw(a) | cpu.rw(a + 2) << 16
                y = cpu.rw(b) | cpu.rw(b + 2) << 16
                r = x - y & 0xFFFFFFFF
                f = cpu.psw & (VT | PSE | I | ST) | (C if x >= y else 0)
                over = (x ^ y) & (x ^ r) & 0x80000000
                f |= V | VT if over else 0
                f |= N if bool(r & 0x80000000) != bool(over) else 0
                cpu.psw = f | (0 if r else Z)
                return 7
            return fn, p + 2, False
        if op & 0xFC == 0xC8:                                # PUSH
            w = self._where(p, op & 3, 2, _PUSH)
            read = self._reader(w, 2)

            def fn():
                v, t = read()
                cpu.push(v)
                return t
            return fn, w[4], False
        if op in (0xCC, 0xCE, 0xCF):                         # POP
            w = self._where(p, op & 3, 2, _POP)
            where, fixed, (t0, t1) = w[0], w[2], w[3]
            if where is None:
                put = self._setter(fixed, 2)

                def fn():
                    put(cpu.pop())
                    return t0
            else:
                def fn():
                    v = cpu.pop()
                    cpu.ww(where(), v)
                    return t1
            return fn, w[4], False
        if op & 0xF0 == 0xD0:                                # the conditional jumps
            to = p + 1 + s8(code(p)) & 0xFFFF
            want = bool(op & 8)
            kind = op & 7
            if kind in (0, 3, 5, 6, 7):                      # one flag
                bit = {0: ST, 3: C, 5: V, 6: N, 7: Z}[kind]

                def fn():
                    if bool(cpu.psw & bit) == want:
                        cpu.pc = to
                        return 8
                    return 4
            elif kind == 4:                                  # JNVT, JVT clear it

                def fn():
                    was = bool(cpu.psw & VT)
                    cpu.psw &= ~VT
                    if was == want:
                        cpu.pc = to
                        return 8
                    return 4
            elif kind == 1:                                  # JNH, JH

                def fn():
                    if (cpu.psw & (C | Z) == C) == want:
                        cpu.pc = to
                        return 8
                    return 4
            else:                                            # JGT, JLE

                def fn():
                    if bool(cpu.psw & (N | Z)) == want:
                        cpu.pc = to
                        return 8
                    return 4
            return fn, p + 1, False
        if op in (0xE0, 0xE1):                               # DJNZ, DJNZW
            size = 1 if op == 0xE0 else 2
            a = self.reg(code(p))
            get, put = self._getter(a, size), self._setter(a, size)
            to = p + 2 + s8(code(p + 1)) & 0xFFFF
            top = 0xFF if size == 1 else 0xFFFF

            def fn():
                v = get() - 1 & top
                put(v)
                if v:
                    cpu.pc = to
                    return 8 + size
                return 4 + size
            return fn, p + 2, False
        if op == 0xE2:                                       # TIJMP
            index, mask = self._getter(self.reg(code(p)), 2), code(p + 1)
            base = self._getter(self.reg(code(p + 2)), 2)

            def fn():
                off = cpu.rb(index()) & mask & 0x7F
                cpu.pc = cpu.rw(base() + 2 * off)
                return 18
            return fn, p + 3, False
        if op == 0xE3:                                       # BR
            get = self._getter(self.reg(code(p)), 2)

            def fn():
                cpu.pc = get()
                return 7
            return fn, p + 1, False
        if op in (0xE7, 0xEF):                               # LJMP, LCALL
            d = code(p) | code(p + 1) << 8
            back = p + 2 & 0xFFFF
            to = back + d & 0xFFFF
            if op == 0xE7:
                return (lambda: 7), to, False

            def fn():
                cpu.push(back)
                return 13
            return fn, to, False
        if op == 0xF0:                                       # RET
            def fn():
                cpu.pc = cpu.pop()
                return 14
            return fn, p, False
        if op in (0xF2, 0xF4):                               # PUSHF, PUSHA
            def fn():
                cpu.push(cpu.psw << 8 | m[0x08])
                cpu.psw = 0
                m[0x08] = 0
                if op == 0xF4:
                    cpu.push(m[0x13] << 8 | m[0x14])
                    m[0x13] = 0
                    return 18
                return 8
            return fn, p, True
        if op in (0xF3, 0xF5):                               # POPF, POPA
            def fn():
                if op == 0xF5:
                    v = cpu.pop()
                    m[0x13], m[0x14] = v >> 8, v & 0xFF
                v = cpu.pop()
                cpu.psw, m[0x08] = v >> 8, v & 0xFF
                cpu.attn = True
                cpu.rekey()
                return 18 if op == 0xF5 else 10
            return fn, p, True
        if op == 0xF6:
            key = code(p)

            def fn():
                if key in (1, 2):
                    raise Fault(f"IDLPD #{key} at {start:04X}: the part would stand still")
                raise Reset(f"IDLPD #{key:02X} at {start:04X}")
            return fn, p + 1, False
        if op == 0xFF:
            def fn():
                raise Reset(f"RST at {start:04X} (bank {cpu.bus.bank:X})")
            return fn, p, False
        if op in (0xF8, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD, 0xEC, 0xED):
            off, on = {0xF8: (C, 0), 0xF9: (0, C), 0xFA: (I, 0), 0xFB: (0, I),
                       0xFC: (VT, 0), 0xFD: (0, 0), 0xEC: (PSE, 0),
                       0xED: (0, PSE)}[op]

            def fn():
                cpu.psw = cpu.psw & ~off | on
                if on & (I | PSE):
                    cpu.attn = True
                return 2
            return fn, p, op in (0xFA, 0xFB, 0xEC, 0xED)
        raise Fault(f"opcode {op:02X} at {start:04X} (bank {self.bus.bank:X}): "
                    "the part has no such instruction, or TRAP")


class Flat:
    """Plain memory round the processor: the tests' bus."""

    def __init__(self, code=b"", at=0x2080):
        self.m = bytearray(0x10000)
        self.m[at:at + len(code)] = code
        self.slow = self.wslow = bytearray(256)
        self.bank = 0

    def code(self, a):
        return self.m[a & 0xFFFF]

    def vector(self, a):
        return self.m[a] | self.m[a + 1] << 8

    def watchdog(self, v):
        pass

    def tick(self, states):
        pass

    rb = rw = wb = ww = None
