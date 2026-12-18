"""Tests for m59tel.py and m96asm.py: the frame of the ECU's own figures.

No VW software is needed: the patch is this project's own code, and it is
run from its hooks to the addresses of the ECU's it jumps on to, on a
memory that holds nothing else.

Three things are held together here: the bytes `m59tel.build()` and
`build_pass()` assemble, the bytes `m59img.py` writes into an image
(`TELEMETRY_PATCH`, `TELEMETRY2_PATCH`), and the listings in
ecu/README.md that the owner agreed to.
"""

import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59img  # noqa: E402
import m59tel as t  # noqa: E402
import m96dis  # noqa: E402
from m96asm import Asm, Cpu  # noqa: E402


class Bytes(unittest.TestCase):
    def test_the_assembled_patch_is_what_m59img_writes(self):
        a, code = t.build()
        self.assertEqual(code, m59img.TELEMETRY_PATCH)
        self.assertEqual(t.PATCH, m59img.TELEMETRY_AT)
        self.assertEqual(t.hooks(a), m59img.TELEMETRY_HOOKS)

    def test_the_pass_patch_is_what_m59img_writes(self):
        a, code = t.build_pass()
        self.assertEqual(code, m59img.TELEMETRY2_PATCH)
        self.assertEqual(t.PASS_PATCH, m59img.TELEMETRY2_AT)
        self.assertEqual(t.pass_hook(a), m59img.TELEMETRY2_HOOKS)
        # `...-tel2` is `...-tel` and that beside it, nothing of it moved
        for at, pair in m59img.TELEMETRY_CODE.items():
            self.assertEqual(m59img.TELEMETRY2_CODE[at], pair)
        self.assertEqual(len(m59img.TELEMETRY2_CODE),
                         len(m59img.TELEMETRY_CODE) + len(code) + 3)

    def test_the_readme_lists_the_same_bytes(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        line = re.compile(r"^([0-9A-F]{5}) ([0-9A-F]{4})  "
                          r"((?:[0-9A-F]{2} )*[0-9A-F]{2})\s{2,}", re.M)
        for at, code, hooks in (
                (t.PATCH, m59img.TELEMETRY_PATCH, m59img.TELEMETRY_HOOKS),
                (t.PASS_PATCH, m59img.TELEMETRY2_PATCH, m59img.TELEMETRY2_HOOKS)):
            listed = bytearray()
            for m in line.finditer(text):
                off = int(m.group(1), 16)
                if at <= off < at + len(code):
                    self.assertEqual(off, at + len(listed))
                    self.assertEqual(int(m.group(2), 16), m96dis.logical(off))
                    listed += bytes.fromhex(m.group(3))
            self.assertEqual(bytes(listed), code)
            for off, (old, new) in hooks.items():
                self.assertIn(f"{off:05X}  {old.hex(' ').upper()} -> "
                              f"{new.hex(' ').upper()}", text)

    def test_the_pass_is_entered_by_the_dispatchers_jump_and_goes_on(self):
        img = t.place(running=True)
        a, code = t.build_pass()
        hook = m96dis.decode(img, t.HOOK_PASS)
        self.assertEqual(hook.text, "LJMP 0FA90")
        self.assertEqual(m96dis.logical(t.PASS_PATCH), 0xFA90)
        ins = m96dis.disasm(img, t.PASS_PATCH, t.PASS_PATCH + len(code))
        # its only ways out: the pass's first instruction, from one place
        self.assertEqual([i.text for i in ins if i.text.startswith(("LJMP", "RET", "LCALL"))],
                         ["LJMP 18000", "LJMP 1BA9E"])
        self.assertEqual([i.text for i in ins[:6]],
                         ["PUSH F6", "LDB F6,D0DE[00]", "CMPB F6,E897[00]",
                          "JNE 1BAA3", "POP F6", "LJMP 18000"])
        # and the frame's own code is the first part's, instruction for
        # instruction: what ran on the car in `89`
        first = m96dis.disasm(t.place(), t.PATCH, t.PATCH + 404)
        jump = re.compile(r"^((?:SJMP|J[A-Z]+)\b.*?)[0-9A-F]{5}$")
        strip = lambda i: jump.sub(r"\1", i.text)  # noqa: E731
        self.assertEqual([strip(i) for i in ins[6:-1]],
                         [strip(i) for i in first[8:-6]])

    def test_place_puts_the_pass_patch_only_when_asked(self):
        self.assertEqual(t.place()[t.PASS_PATCH:t.PASS_PATCH + 8], b"\xff" * 8)
        img = bytearray(b"\xff" * 0x40000)
        for off, old in t.HOOK_OLD.items():
            img[off:off + 3] = old
        img[t.HOOK_PASS:t.HOOK_PASS + 3] = t.HOOK_PASS_OLD
        both = t.place(bytes(img), running=True)
        self.assertEqual(both[t.PASS_PATCH:t.PASS_PATCH + 376],
                         m59img.TELEMETRY2_PATCH)
        self.assertEqual(both[t.PATCH:t.PATCH + 404], m59img.TELEMETRY_PATCH)
        bad = bytearray(img)
        bad[t.HOOK_PASS + 2] ^= 1
        with self.assertRaises(ValueError):
            t.place(bytes(bad), running=True)
        bad = bytearray(img)
        bad[t.PASS_PATCH + 300] = 0
        with self.assertRaises(ValueError):
            t.place(bytes(bad), running=True)

    def test_the_hooks_call_the_patchs_two_entries(self):
        img = t.place()
        a, code = t.build()
        wait = m96dis.decode(img, t.HOOK_WAIT)
        send = m96dis.decode(img, t.HOOK_SEND)
        self.assertEqual(wait.text, "LCALL 17910")
        self.assertEqual(m96dis.logical(send.target), a.labels["stamp"])
        # and each entry leaves by a jump to what the hook called before
        last = m96dis.disasm(img, t.PATCH, t.PATCH + len(code))
        self.assertEqual(last[-1].text, "LJMP 15932")
        self.assertEqual([i.text for i in last if i.text.startswith("LJMP")],
                         ["LJMP 068E1", "LJMP 068E1", "LJMP 15932"])

    def test_place_asks_for_the_calls_and_for_erased_flash(self):
        img = bytearray(b"\xff" * 0x40000)
        for off, old in t.HOOK_OLD.items():
            img[off:off + 3] = old
        self.assertEqual(t.place(bytes(img))[t.PATCH:t.PATCH + 404],
                         m59img.TELEMETRY_PATCH)
        bad = bytearray(img)
        bad[t.HOOK_SEND + 1] ^= 1
        with self.assertRaises(ValueError):
            t.place(bytes(bad))
        bad = bytearray(img)
        bad[t.PATCH + 400] = 0
        with self.assertRaises(ValueError):
            t.place(bytes(bad))


class Desk(unittest.TestCase):
    def test_every_check_passes(self):
        for what, ok in t.checks():
            self.assertTrue(ok, what)

    def test_each_page_decodes_to_the_cells_it_was_filled_from(self):
        c = t.DESK_CELLS
        word = lambda a: c[a] | c[a + 1] << 8  # noqa: E731
        signed = lambda v: v - 0x10000 if v >= 0x8000 else v  # noqa: E731
        want = {
            0: dict(rough1=signed(word(0xCBF0)), rough3=signed(word(0xCBF2)),
                    batch=5, cyl=2, counting=False, band1=True, load=0x1E),
            1: dict(rough4=signed(word(0xCBF4)), rough2=signed(word(0xCBF6)),
                    altitude=0x7C, adapt_add=0x81 - 0x100, adapt_mul=0x7F),
            2: dict(retard1=4, retard3=0, retard4=6, retard2=1,
                    front=0x7D, **{"lambda": 0x80CD}),
            3: dict(misf1=3, misf3=17, misf4=0, misf2=1,
                    rear=0xA4, **{"lambda": 0x80CD}),
        }
        for burst in range(16):
            cpu, _ = t.run_wait(c, burst, (burst - 1) & 0xFF)
            counter, page, got = t.decode(bytes(cpu.m[t.DATA:t.DATA + 8]))
            self.assertEqual((counter, page), (burst, burst & 3))
            got.pop("pass", None)
            self.assertEqual(got, want[page])

    def test_encode_gives_the_bytes_the_code_fills(self):
        """A reader's tests make their frames with `encode()`: it must be
        the patch's own frame, byte for byte, on every page."""
        for burst in range(16):
            for in_pass in (64, 7000):
                cpu, _ = t.run_wait(t.DESK_CELLS, burst, (burst - 1) & 0xFF,
                                    in_pass=in_pass)
                frame = bytes(cpu.m[t.DATA:t.DATA + 8])
                counter, _, fields = t.decode(frame)
                self.assertEqual(t.encode(counter, fields), frame)

    def test_the_pass_fills_the_same_frame_as_the_wait(self):
        """One frame's code in two places: on every page the running
        engine's patch leaves the bytes the first part leaves, but page
        0's last, the time in the pass."""
        for burst in range(16):
            wait, _ = t.run_wait(t.DESK_CELLS, burst, (burst - 1) & 0xFF,
                                 in_pass=640)
            run, _ = t.run_pass(t.DESK_CELLS, burst, (burst - 1) & 0xFF,
                                since_tick=640)
            self.assertEqual(bytes(run.m[t.OBJ:t.OBJ + 15]),
                             bytes(wait.m[t.OBJ:t.OBJ + 15]))
            self.assertEqual(run.pc, t.PASS_ENTRY)

    def test_the_pass_sends_one_frame_for_a_burst_and_keeps_every_register(self):
        keep = {r: (0x11 * r) & 0xFF for r in range(0x04, 0x100)
                if r not in (t.F0, t.F1, t.TICK, t.TICK + 1, t.CYL_REG, 0xA6)}
        cpu, _ = t.run_pass(t.DESK_CELLS, 9, 8, registers=keep)
        self.assertEqual(cpu.m[t.DATA], 9)
        self.assertEqual({r: cpu.m[r] for r in keep}, keep)
        self.assertEqual(cpu.sp, Cpu.STACK)
        again, n = t.run_pass(t.DESK_CELLS, 9, cpu.m[t.DATA], registers=keep)
        self.assertEqual(n, 7)
        self.assertEqual([w for w in again.writes if w[0] < Cpu.STACK - 8], [])
        self.assertEqual({r: again.m[r] for r in range(0x04, 0x100) if r in keep}, keep)
        self.assertEqual((again.m[t.F0], again.m[t.F1]), (0, 0))   # untouched

    def test_a_pass_started_early_shows_in_page_0s_last_byte(self):
        for us, want in ((0, 0), (40, 0), (64, 1), (-64, 0xFF), (-3000, 0xD1)):
            cpu, _ = t.run_pass(t.DESK_CELLS, 4, 3, since_tick=us)
            self.assertEqual(cpu.m[t.DATA + 7], want, us)
            self.assertEqual(t.scaled("pass", want), us // 64 * 0.064)

    def test_one_frame_for_a_burst(self):
        cpu, _ = t.run_wait(t.DESK_CELLS, 9, 8)
        self.assertEqual(cpu.m[t.DATA], 9)
        again, n = t.run_wait(t.DESK_CELLS, 9, cpu.m[t.DATA])
        self.assertEqual((again.writes, n), ([], 5))

    def test_page_0_ends_in_the_requests_time_in_the_pass(self):
        for us in (64, 5120, 7000, 9999, 16319):
            cpu, _ = t.run_wait(t.DESK_CELLS, 4, 3, in_pass=us)
            _, page, got = t.decode(bytes(cpu.m[t.DATA:t.DATA + 8]))
            self.assertEqual((page, got["pass"]), (0, us // 64))

    def test_the_status_byte_bit_by_bit(self):
        for batch, cyl, counting, band in ((0, 0, 0x00, 0), (0x38, 3, 0x80, 1),
                                           (0x10, 1, 0x7F, 0xFE), (0x08, 2, 0xFF, 0xFF)):
            cells = dict(t.DESK_CELLS)
            cells.update({t.BATCH: batch, t.CYL_REG: cyl,
                          t.COUNTING: counting, t.BAND: band})
            cpu, _ = t.run_wait(cells, 0, 15)
            _, _, got = t.decode(bytes(cpu.m[t.DATA:t.DATA + 8]))
            self.assertEqual(
                (got["batch"], got["cyl"], got["counting"], got["band1"]),
                (batch >> 3, cyl, not counting & 0x80, bool(band & 1)))

    def test_patch_a_writes_four_register_bytes_and_no_others(self):
        for burst, sent in ((1, 0), (2, 1), (3, 2), (4, 3), (5, 5)):
            keep = {r: (0x11 * r) & 0xFF for r in range(0x04, 0x100)
                    if r not in (t.F0, t.F1, t.F6, t.F7, t.TICK, t.TICK + 1,
                                 t.CYL_REG, 0xA6)}
            cells = dict(t.DESK_CELLS)
            cells.update(keep)
            cpu, _ = t.run_wait(cells, burst, sent)
            self.assertEqual({r: cpu.m[r] for r in keep}, keep)

    def test_the_stamp_is_what_the_wait_measures_from(self):
        # patch B at one time, patch A some time later: 20 counts apart
        stamp, _ = t.run_send(0x1234)
        self.assertEqual(stamp.m[t.STAMP], 0x12)
        for later, sends in ((0x25FF, False), (0x2600, True)):
            data, code = t._spaces(t.DESK_CELLS)
            data[t.STAMP] = stamp.m[t.STAMP]
            data[t.BURST], data[t.DATA] = 1, 0
            data[t.CTL0], data[t.CTL1] = 0x95, 0x55
            data[t.TIMER1], data[t.TIMER1 + 1] = later & 0xFF, later >> 8
            cpu = Cpu(data, code)
            cpu.run(m96dis.logical(t.HOOK_WAIT), {t.IDLE})
            self.assertEqual(cpu.m[t.CTL1] == 0xE6, sends, hex(later))


class Layout(unittest.TestCase):
    def test_every_page_fills_bytes_1_to_7_once(self):
        for page, fields in t.LAYOUT.items():
            used = []
            for f in fields:
                used += [f.at, f.at + 1] if f.kind == "word" else [f.at]
            self.assertEqual(sorted(used), [1, 2, 3, 4, 5, 6, 7], page)

    def test_the_cells_are_in_firing_order_and_named_by_cylinder(self):
        # ecu/README.md: the misfire code's and the knock control's arrays
        # run 1, 3, 4, 2 in steps of two
        for page, stem, base in ((2, "retard", 0xCDF7), (3, "misf", 0xCC06)):
            got = [(f.name, f.addr) for f in t.LAYOUT[page][:4]]
            self.assertEqual(got, [(f"{stem}{c}", base + 2 * i)
                                   for i, c in enumerate((1, 3, 4, 2))])
        rough = {f.name: f.addr for p in (0, 1) for f in t.LAYOUT[p]
                 if f.kind == "word"}
        self.assertEqual(rough, {"rough1": 0xCBF0, "rough3": 0xCBF2,
                                 "rough4": 0xCBF4, "rough2": 0xCBF6})

    def test_the_identifier_is_free_of_the_converters(self):
        self.assertEqual(t.CAN_ID, 0x6B0)
        self.assertNotIn(t.CAN_ID, range(0x600, 0x608))
        self.assertEqual(t.CAN_ID & 7, 0)

    def test_scaled(self):
        self.assertEqual(t.scaled("rough3", 256), 1.0)
        self.assertEqual(t.scaled("rough3", -128), -0.5)
        self.assertEqual(t.scaled("retard2", 4), 3.0)
        self.assertEqual(t.scaled("lambda", 0x8000), 0.0)
        self.assertAlmostEqual(t.scaled("lambda", 0x8100), 0.78125)
        self.assertAlmostEqual(t.scaled("front", 38 + 90), 0.45)
        # 032.1 is a signed byte, 032.2 centred on 128 (`89`: the frame's
        # 00 and 80 where VCDS showed 0.0 and 0.0 after the write)
        self.assertAlmostEqual(t.scaled("adapt_add", -7), -5.46875)
        self.assertEqual(t.scaled("adapt_add", 0), 0.0)
        self.assertEqual(t.scaled("adapt_mul", 0x80), 0.0)
        self.assertAlmostEqual(t.scaled("adapt_mul", 139), 8.59375)
        self.assertAlmostEqual(t.scaled("altitude", 115), 0.8984375)
        self.assertAlmostEqual(t.scaled("pass", 100), 6.4)
        self.assertEqual(t.scaled("misf4", 7), 7)

    def test_decode_wants_eight_bytes(self):
        with self.assertRaises(ValueError):
            t.decode(bytes(7))


class Assembler(unittest.TestCase):
    def test_a_short_jump_out_of_reach_is_refused(self):
        a = Asm(0xF000)
        a.jne("far")
        for _ in range(40):
            a.ld_mem(0xF0, 0x1234)
        a.label("far")
        with self.assertRaises(ValueError):
            a.finish()

    def test_a_label_is_set_once(self):
        a = Asm(0xF000)
        a.label("x")
        with self.assertRaises(ValueError):
            a.label("x")

    def test_each_line_reads_back_as_written(self):
        a = Asm(0xF000)
        a.ldb_mem(0xF6, 0xD0DE)
        a.cmpb_imm(0xF1, 0x14)
        a.subb_mem(0xF1, 0xE8A7)
        a.push(0xF0)
        a.pop(0xF0)
        a.shr(0xF0, 6)
        a.orb(0xF6, 0x3E)
        code = a.finish()
        img = bytearray(0x40000)
        img[0x3000:0x3000 + len(code)] = code
        got = [i.text for i in m96dis.disasm(img, 0x3000, 0x3000 + len(code))]
        self.assertEqual(got, [text for _, text, _ in a.lines])


class Interpreter(unittest.TestCase):
    def run_code(self, a, data=None):
        code = bytearray(0x10000)
        raw = a.finish()
        code[a.org:a.org + len(raw)] = raw
        cpu = Cpu(data if data is not None else bytearray(0x10000), code)
        cpu.run(a.org, {a.org + len(raw)})
        return cpu

    def test_register_00_reads_nought_and_02_all_ones(self):
        a = Asm(0xF000)
        a.stb_mem(0x00, 0xC100)
        a.stb_mem(0x02, 0xC101)
        cpu = self.run_code(a)
        self.assertEqual(cpu.writes, [(0xC100, 0x00), (0xC101, 0xFF)])

    def test_data_and_code_are_separate_spaces(self):
        a = Asm(0xF000)
        a.ldb_mem(0xF6, 0xF000)          # the patch's own first byte, as data
        a.stb_mem(0xF6, 0xC100)
        cpu = self.run_code(a)
        self.assertEqual(cpu.writes, [(0xC100, 0x00)])

    def test_a_borrow_clears_the_carry(self):
        # CMPB / JNC as the ECU's own wait uses them: the jump is taken
        # while the first operand is the smaller
        for v, taken in ((19, True), (20, False), (21, False)):
            a = Asm(0xF000)
            a.ldb_imm(0xF1, v)
            a.cmpb_imm(0xF1, 20)
            a.jnc("under")
            a.stb_mem(0x02, 0xC100)
            a.label("under")
            cpu = self.run_code(a)
            self.assertEqual(cpu.writes == [], taken, v)

    def test_an_unknown_opcode_stops_it(self):
        code = bytearray(0x10000)
        code[0xF000] = 0xFF
        cpu = Cpu(bytearray(0x10000), code)
        with self.assertRaises(NotImplementedError):
            cpu.run(0xF000, {0})


if __name__ == "__main__":
    unittest.main()
