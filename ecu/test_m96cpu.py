"""The processor at the desk (`m96cpu.py`): the manual's own examples and
tables, and every instruction the project's interpreter (`m96asm.Cpu`)
knows run on both -- two readings of the same opcode, written apart."""
import random
import unittest

import m96asm
import m96cpu
import m96dis
from m96cpu import C, N, ST, V, VT, Z, Cpu, Fault, Flat, Reset


def cpu(code, regs=None, psw=0):
    bus = Flat(bytes.fromhex(code))
    c = Cpu(bus)
    c.reset()
    c.due = float("inf")
    for a, v in (regs or {}).items():
        bus.m[a] = v & 0xFF
        bus.m[a + 1] = v >> 8 & 0xFF
    bus.m[0x18], bus.m[0x19] = 0x00, 0x70
    c.psw = psw
    return c


class TheManual(unittest.TestCase):
    """What Table A-6 and the figures say, case by case."""

    def flags(self, c):
        return c.psw & (Z | N | V | VT | C | ST)

    def one(self, code, regs=None, psw=0):
        c = cpu(code, regs, psw)
        c.step()
        return c

    def test_the_sign_is_the_true_one_through_an_overflow(self):
        c = self.one("882220", {0x20: 0x8000, 0x22: 1})          # -32768 - 1
        self.assertEqual(self.flags(c), N | V | VT | C)
        c = self.one("882220", {0x20: 0x7FFF, 0x22: 0xFFFF})     # 32767 + 1
        self.assertEqual(self.flags(c), V | VT)
        c = self.one("642220", {0x20: 0x7FFF, 0x22: 1})
        self.assertEqual((c.rw(0x20), self.flags(c)), (0x8000, V | VT))

    def test_the_zero_flag_of_a_carry_only_falls(self):
        c = self.one("a42220", {0x20: 0xFFFF, 0x22: 0}, C)
        self.assertEqual((c.rw(0x20), self.flags(c)), (0, C))
        c = self.one("a42220", {0x20: 0xFFFF, 0x22: 0}, C | Z)
        self.assertEqual(self.flags(c), C | Z)
        c = self.one("a82220", {0x20: 5, 0x22: 4}, 0)            # 5 - 4 - 1
        self.assertEqual((c.rw(0x20), self.flags(c)), (0, C))

    def test_a_multiply_and_a_load_leave_the_flags(self):
        for code in ("6c2220", "7c2220", "a02220", "b02220", "fe6c2220"):
            c = self.one(code, {0x20: 3, 0x22: 5}, C | Z | V)
            self.assertEqual(self.flags(c), C | Z | V, code)

    def test_signed_multiply_and_divide(self):
        c = self.one("fe6c2420", {0x20: 0xFFFE, 0x24: 3})
        self.assertEqual((c.rw(0x20), c.rw(0x22)), (0xFFFA, 0xFFFF))
        c = self.one("fe8c2420", {0x20: 0xFFF9, 0x22: 0xFFFF, 0x24: 2})   # -7 / 2
        self.assertEqual((c.rw(0x20), c.rw(0x22)), (0xFFFD, 0xFFFF))
        c = self.one("fe9c2420", {0x20: 0x0100, 0x24: 2})        # 128: too large
        self.assertTrue(c.psw & V)

    def test_a_divide_that_does_not_fit(self):
        c = self.one("8c2420", {0x20: 0, 0x22: 1, 0x24: 1})
        self.assertEqual(self.flags(c), V | VT)
        c = self.one("8c2420", {0x20: 7, 0x22: 0, 0x24: 2}, V | VT)
        self.assertEqual((c.rw(0x20), c.rw(0x22), self.flags(c)), (3, 1, VT))

    def test_the_sticky_bit(self):
        # Table A-2: C and ST by what was shifted off
        for x, want in ((0b1000, 0), (0b1001, ST), (0b1100, C), (0b1101, C | ST)):
            c = self.one("080320", {0x20: x})
            self.assertEqual(self.flags(c) & (C | ST), want, bin(x))

    def test_shifts(self):
        c = self.one("0a0420", {0x20: 0x8010})
        self.assertEqual((c.rw(0x20), self.flags(c)), (0xF801, N))
        c = self.one("090120", {0x20: 0x4000})
        self.assertEqual((c.rw(0x20), self.flags(c)), (0x8000, N | V | VT))
        c = self.one("092420", {0x20: 1, 0x24: 0x25})            # a register: 5 bits
        self.assertEqual(c.rw(0x20), 0x20)
        c = self.one("0c0420", {0x20: 0, 0x22: 1})
        self.assertEqual((c.rw(0x20), c.rw(0x22)), (0x1000, 0))

    def test_norml(self):
        c = self.one("0f2420", {0x20: 1, 0x22: 0})
        self.assertEqual((c.rw(0x22), c.rb(0x24)), (0x8000, 31))
        self.assertFalse(c.psw & Z)
        c = self.one("0f2420", {0x20: 0, 0x22: 0})
        self.assertEqual(c.rb(0x24), 31)
        self.assertTrue(c.psw & Z)

    def test_the_overflow_trap_is_cleared_by_its_jump(self):
        c = self.one("dc10", psw=VT)
        self.assertEqual((c.pc, c.psw), (0x2092, 0))
        c = self.one("d410", psw=VT)
        self.assertEqual((c.pc, c.psw), (0x2082, 0))

    def test_the_windows(self):
        """The manual's three examples (4.2.2) and its table 4-8."""
        for wsr, direct, at in ((0x4A, 0xEC, 0x014C), (0x3E, 0xC8, 0x1F88),
                                (0x13, 0x82, 0x0182), (0x7E, 0xE0, 0x1FC0),
                                (0x7B, 0xE0, 0x1F60), (0x1F, 0x80, 0x1F80),
                                (0x17, 0x80, 0x0380), (0x2F, 0xC0, 0x03C0),
                                (0x3E, 0xBF, 0x00BF), (0, 0xFF, 0x00FF)):
            c = cpu("fd")
            c.wb(0x14, wsr)
            self.assertEqual(c.reg(direct), at, hex(wsr))

    def test_an_indexed_access_goes_round_the_window(self):
        # 4.2.3: ADD 40H, 80H[0] with window 12H reads 80H, not 380H
        c = cpu("b11214a301800040",
                {0x80: 0x1111, 0x180: 0x2222})
        c.step()
        c.step()
        self.assertEqual(c.rw(0x40), 0x1111)

    def test_a_table_jump(self):
        c = cpu("e2207f22", {0x20: 0x0030, 0x22: 0x3000, 0x30: 0x82})
        c.m[0x3004:0x3006] = b"\x34\x12"
        c.step()
        self.assertEqual(c.pc, 0x1234)

    def test_block_moves(self):
        c = cpu("c12420", {0x20: 0x4000, 0x22: 0x5000, 0x24: 3})
        c.m[0x4000:0x4006] = b"abcdef"
        c.step()
        self.assertEqual((bytes(c.m[0x5000:0x5006]), c.rw(0x20), c.rw(0x22), c.rw(0x24)),
                         (b"abcdef", 0x4006, 0x5006, 3))

    def test_what_stops_it(self):
        for code in ("a02120", "a02021", "a301017020", "10", "e4",
                     "6c2022", "f601"):
            with self.assertRaises(Fault, msg=code):
                c = cpu(code)
                c.step()
        for code in ("ff", "f655"):
            with self.assertRaises(Reset):
                cpu(code).step()

    def test_states(self):
        """Table A-9, some of every kind."""
        for code, regs, want in (
                ("642220", {}, 4), ("65010020", {}, 5), ("44222420", {}, 5),
                ("a22220", {0x22: 0x4000}, 8), ("a22220", {0x22: 0x40}, 5),
                ("a22320", {0x22: 0x4000}, 8), ("a301004020", {}, 10),
                ("c701004020", {}, 10), ("8c2420", {0x24: 1}, 24),
                ("fe8c2420", {0x24: 1}, 26), ("090320", {}, 9), ("0c0020", {}, 8),
                ("d700", {}, 8), ("df00", {}, 4), ("e02000", {0x20: 1}, 5),
                ("e02000", {0x20: 2}, 9), ("ef0000", {}, 13), ("f0", {}, 14),
                ("c820", {}, 8), ("f4", {}, 18), ("fd", {}, 2), ("e70000", {}, 7)):
            self.assertEqual(self.one(code, regs).states, want, code)


class Waits(unittest.TestCase):
    """A slower bus: more states a byte of code, nothing else changed."""

    def test_a_loop_back_costs_its_own_two_bytes(self):
        took = []
        for wait in (0, 0.5):
            c = cpu("fd27fd")                               # NOP; SJMP back to it
            if wait:
                c.waits(wait)
            c.run(limit=None, states=0)
            for _ in range(20):
                c.step()
            took.append(c.states)
        self.assertEqual(took[1] - took[0], 15)             # ten turns of three bytes

    def test_the_parts_of_a_state_add_up(self):
        c, d = cpu("fd" * 10), cpu("fd" * 10)
        d.waits(0.4)
        for _ in range(10):
            c.step()
            d.step()
        self.assertEqual((d.pc, d.states - c.states), (c.pc, 4))


class Interrupts(unittest.TestCase):
    def setup_cpu(self, code, **sfr):
        c = cpu(code)
        for n in range(8):
            c.m[0x2000 + 2 * n: 0x2002 + 2 * n] = (0x3000 + 0x10 * n).to_bytes(2, "little")
            c.m[0x2030 + 2 * n: 0x2032 + 2 * n] = (0x3080 + 0x10 * n).to_bytes(2, "little")
        for a in range(0x3000, 0x3100, 0x10):
            c.m[a:a + 3] = b"\xf4\xf5\xf0"                        # PUSHA, POPA, RET
        for a, v in sfr.items():
            c.m[int(a[1:], 16)] = v
        return c

    def test_one_is_taken_after_ei_and_the_next_instruction(self):
        c = self.setup_cpu("fbfdfdfd", _08=0x10)
        c.pend(4)
        c.step()
        self.assertEqual(c.pc, 0x2081)                           # EI: protected
        c.step()
        self.assertEqual((c.pc, c.rw(c.sp)),
                         (0x3040, 0x2082))
        self.assertEqual(c.m[9], 0)

    def test_the_mask_and_the_priority(self):
        c = self.setup_cpu("fbfdfd", _08=0x14, _13=0x40)
        c.pend(3), c.pend(2), c.pend(4), c.pend(14)
        c.step(), c.step()
        self.assertEqual(c.pc, 0x30E0)                           # EXTINT first
        for _ in range(3):
            c.step()                                             # PUSHA POPA RET
        self.assertEqual((c.pc, c.m[9] & 0x08), (0x3040, 0x08))  # then EPA0; EPA1 masked

    def test_pusha_and_popa_hold_everything(self):
        c = self.setup_cpu("fbfdfd", _08=0x10, _13=0x40, _14=0x4A)
        c.psw = C | N
        c.pend(4)
        c.step(), c.step(), c.step()
        self.assertEqual((c.psw, c.m[8], c.m[0x13], c.m[0x14]), (0, 0, 0, 0x4A))
        self.assertEqual((c.rb(c.sp + 2), c.rb(c.sp + 1)), (0x10, 0x40))   # as the
        c.wb(0x14, 0)                                            # ECU's handlers read them
        c.step()
        self.assertEqual((c.psw & (C | N), c.m[8], c.m[0x13], c.m[0x14]),
                         (C | N, 0x10, 0x40, 0x4A))

    def test_a_pts_single_transfer_and_its_end(self):
        c = self.setup_cpu("fbedfdfdfd", _08=0x10, _04=0x10)
        c.m[0x2048:0x204A] = b"\x68\x01"
        c.m[0x168:0x16E] = bytes([2, 0x85]) + b"\x40\x00\x00\x40"  # word, DU, DI
        c.m[0x40:0x42] = b"\x34\x12"
        c.step(), c.step()
        c.pend(4)
        c.step()
        self.assertEqual((bytes(c.m[0x4000:0x4002]), c.rw(0x16C), c.m[0x168]),
                         (b"\x34\x12", 0x4002, 1))
        self.assertEqual((c.m[4], c.pc), (0x10, 0x2083))
        c.pend(4)
        c.step()
        self.assertEqual((c.m[4], c.m[6], c.m[0x168]), (0, 0x10, 0))
        c.step()
        self.assertEqual((c.pc, c.m[6]), (0x3040, 0))            # the end-of-PTS routine


class TwoReadings(unittest.TestCase):
    """Every form `m96asm.Cpu` runs, on random registers and memory: the
    memory, the program counter, the stack and the two flags it keeps."""

    TWO = [op for b in (0x64, 0x68, 0x6C, 0x70, 0x74, 0x78, 0x7C, 0x88, 0x8C, 0x90,
                        0x94, 0x98, 0xA0, 0xAC, 0xB0) for op in range(b, b + 4)]
    THREE = [op for b in (0x44, 0x48, 0x54, 0x5C) for op in range(b, b + 4)]
    STORE = [0xC3, 0xC7]
    ONE = [0x01, 0x03, 0x05, 0x07, 0x11, 0x15, 0x17]
    SHIFT = [0x08, 0x09, 0x0C, 0x18, 0x19]
    JUMP = [0xD1, 0xD3, 0xD7, 0xD9, 0xDB, 0xDF] + list(range(0x30, 0x40)) + [0xE0]
    REST = [0xC8, 0xCC, 0xE7, 0xEF, 0xF0, 0x20, 0x23, 0x24, 0x27, 0xFA, 0xFB, 0xFD]

    def one(self, rnd, op, base):
        def reg(step=2):
            return rnd.randrange(0x20, 0x100, step)
        width = 2 if op < 0xC0 and m96dis._ALU.get(op & 0xFC, ("", 0, 1))[2] == 2 else 1
        long = op & 0xFC in (0x6C, 0x8C)
        if op in self.TWO + self.THREE + self.STORE:
            aa = op & 3
            wide = 2 if width == 2 or op == 0xC3 else 1
            x = ([reg(wide)] if aa == 0 else
                 [rnd.randrange(256) for _ in range(wide)] if aa == 1 else
                 [reg() | rnd.randrange(2)] if aa == 2 else None)
            if aa == 3:
                x = ([reg() | 1, rnd.randrange(0, 256, 2), rnd.randrange(256)]
                     if rnd.randrange(2) else [reg(), rnd.randrange(0, 256, 2)])
            code = [op] + x
            if op in self.THREE:
                code.append(reg(wide))
            to_word = op & 0xFC in (0xAC, 0x5C, 0x7C)
            code.append(reg(4) if long else reg(2) if to_word else reg(wide))
        elif op in self.ONE:
            code = [op, reg(1 if op & 0x10 else 2)]
        elif op in self.SHIFT:
            code = [op, rnd.randrange(16), reg(4 if op == 0x0C else 1 if op & 0x10 else 2)]
        elif op in (0xC8, 0xCC):
            code = [op, reg()]
        elif op == 0xE0 or 0x30 <= op < 0x40:
            code = [op, reg(1), rnd.randrange(256)]
        else:
            code = [op, rnd.randrange(256), rnd.randrange(256)]
        code += [0xFD] * (6 - len(code))
        mem = bytearray(base)
        mem[0x20:0x100] = rnd.randbytes(0xE0)
        for a in range(0x20, 0x100, 2):                 # pointers clear of the CPU's own
            if rnd.randrange(3):                        # registers, and even
                mem[a] &= 0xFE
                mem[a + 1] = rnd.randrange(0x60, 0xF0)
        mem[0:0x18] = bytes(0x18)
        mem[2] = mem[3] = 0xFF
        mem[0x18:0x1A] = b"\x00\x70"
        mem[0x2080:0x2086] = bytes(code)
        zero, carry = rnd.randrange(2), rnd.randrange(2)

        bus = Flat()
        bus.m[:] = mem
        new = Cpu(bus)
        new.due = float("inf")
        new.psw = (Z if zero else 0) | (C if carry else 0)
        old = m96asm.Cpu(bytearray(mem))
        old.pc, old.sp, old.z, old.c = 0x2080, 0x7000, bool(zero), bool(carry)
        try:
            old.step()
        except (m96asm.OddWord, ZeroDivisionError) as e:
            if isinstance(e, m96asm.OddWord):
                with self.assertRaises(Fault, msg=bytes(code).hex()):
                    new.step()
            return False
        new.step()
        bus.m[0x18:0x1A] = mem[0x18:0x1A]               # the old one keeps its own
        want = (old.m, old.pc, old.z, old.c)
        got = (bus.m, new.pc, bool(new.psw & Z), bool(new.psw & C))
        if want != got:
            at = [hex(i) for i in range(65536) if old.m[i] != bus.m[i]][:6]
            self.fail(f"{bytes(code).hex(' ')}: {m96dis.decode(bytes(mem), 0x2080)}, "
                      f"old {want[1:]}, new {got[1:]}, memory {at}")
        return True

    def test_every_form(self):
        rnd = random.Random(1)
        forms = (self.TWO + self.THREE + self.STORE + self.ONE + self.SHIFT + self.JUMP
                 + self.REST)
        ran = {op: 0 for op in forms}
        for op in forms:
            base = rnd.randbytes(0x10000)
            for _ in range(60):
                ran[op] += self.one(rnd, op, base)
        self.assertGreater(min(ran.values()), 5, ran)

    def test_the_lengths_are_the_disassemblers(self):
        """Every opcode: where the instruction ends, by both readings."""
        rnd = random.Random(2)
        for op in list(range(0x100)) + [0xFE00 | b for b in (0x4C, 0x5C, 0x6C, 0x7C, 0x8C, 0x9C)]:
            for _ in range(8):
                body = (bytes([op >> 8, op & 0xFF]) if op > 0xFF else bytes([op])) + bytes(
                    rnd.randrange(0x20, 0x100, 4) for _ in range(6))
                bus = Flat(body)
                try:
                    end = Cpu(bus)._decode(0x2080)[1]
                except (Fault, KeyError):
                    continue
                i = m96dis.decode(bytes(bus.m), 0x2080)
                if "J" == i.text[0] or i.text.split()[0] in (
                        "SJMP", "SCALL", "LJMP", "LCALL", "DJNZ", "DJNZW"):
                    if op in range(0x20, 0x30) or op in (0xE7, 0xEF):
                        self.assertEqual(end, i.target & 0xFFFF, i.text)
                        continue
                if "??" in i.text:
                    self.assertIn(op, (0xEC, 0xED), i.text)      # DPTS, EPTS
                    continue
                self.assertEqual(end, 0x2080 + i.size, i.text)


if __name__ == "__main__":
    unittest.main()
