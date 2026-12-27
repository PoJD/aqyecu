"""Tests for m59tel.py and m96asm.py: the frame of the ECU's own figures.

No VW software is needed: the patch is this project's own code, and it is
run from its hooks to the addresses of the ECU's it jumps on to, on a
memory that holds nothing else.

Three things are held together here: the bytes `m59tel.build()` and
`build_pass()` assemble, the bytes `m59img.py` writes into an image
(`TELEMETRY_PATCH`, `TELEMETRY2_PATCH`), and the listings in
ecu/README.md that the owner agreed to — and the same three for the
second frame, 0x6B1 (`build2()`, `build_pass2()`, `TELEMETRY3_PATCH`,
`TELEMETRY3_PASS_PATCH`), and for `...-tel4`'s code, the same builders
inside `tel4()` (`TELEMETRY4_PATCH`, `TELEMETRY4_PASS_PATCH`,
`TELEMETRY4_CLEAR_PATCH`).
"""

import collections
import itertools
import math
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59img  # noqa: E402
import m59tel as t  # noqa: E402
import m96dis  # noqa: E402
from m96asm import Asm, Cpu, OddWord  # noqa: E402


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

    def test_the_second_frames_code_is_what_m59img_writes(self):
        a, code = t.build2()
        self.assertEqual(code, m59img.TELEMETRY3_PATCH)
        self.assertEqual(t.PATCH2, m59img.TELEMETRY3_AT)
        b, twin = t.build_pass2()
        self.assertEqual(twin, m59img.TELEMETRY3_PASS_PATCH)
        self.assertEqual(t.PASS_PATCH2, m59img.TELEMETRY3_PASS_AT)
        self.assertEqual(t.second_jumps(), m59img.TELEMETRY3_JUMPS)
        # one code in two banks: all but the last jump's two bytes
        self.assertEqual(len(code), 797)
        self.assertEqual(code[:-2], twin[:-2])
        self.assertNotEqual(code[-2:], twin[-2:])
        # bank 5's goes on to the clearing's code, right behind it
        self.assertEqual(code[-3:], bytes.fromhex("E70000"))
        clear = t.build_clear()[1]
        self.assertEqual(clear, m59img.TELEMETRY3_CLEAR_PATCH)
        self.assertEqual(t.CLEAR_PATCH, m59img.TELEMETRY3_CLEAR_AT)
        self.assertEqual(t.CLEAR_PATCH, t.PATCH2 + len(code))
        self.assertEqual(len(clear), 208)
        # `...-tel3` is `...-tel2`, those two jumps turned and the three
        # blocks in what was erased flash
        three, two = m59img.TELEMETRY3_CODE, m59img.TELEMETRY2_CODE
        moved = sorted(at for at in two if three[at] != two[at])
        self.assertEqual(moved, [0x17A91, 0x17A92, 0x1BC06, 0x1BC07])
        self.assertEqual(len(three), len(two) + 2 * 797 + 208)
        self.assertTrue(all(old == 0xFF for at, (old, _) in three.items()
                            if at not in two))

    def test_the_second_frame_stands_in_erased_flash_behind_each_part(self):
        img = t.place(second=True)
        for first, n, at in ((t.PATCH, 404, t.PATCH2), (t.PASS_PATCH, 376, t.PASS_PATCH2)):
            self.assertGreaterEqual(at, first + n)
            self.assertEqual(img[first + n:at], b"\xff" * (at - first - n))
            end = at + 797 + (208 if at == t.PATCH2 else 0)    # bank 5: the clearing's too
            self.assertEqual(img[end:end + 11], b"\xff" * 11)
            self.assertLess(end, (at | 0x3FFF) + 1)            # inside its bank
        # the first parts as they are but for the jump
        plain = t.place(running=True)
        self.assertEqual([a for a in range(len(img)) if img[a] != plain[a]
                          and not t.PATCH2 <= a < t.CLEAR_PATCH + 208
                          and not t.PASS_PATCH2 <= a < t.PASS_PATCH2 + 797],
                         [0x17A91, 0x17A92, 0x1BC06, 0x1BC07])
        self.assertEqual(m96dis.decode(img, 0x17A90).text, "LJMP 17AB0")
        self.assertEqual(m96dis.decode(img, 0x1BC05).text, "LJMP 1BC10")
        # its ways out: what the wait called, and the pass part's own
        a, code = t.build2()
        last = m96dis.disasm(img, t.PATCH2, t.PATCH2 + len(code))
        self.assertEqual([i.text for i in last if i.text.startswith(("LJMP", "RET", "LCALL"))],
                         ["LJMP 17DCD"])
        # ... on to the clearing's, whose ways out are the wait's own call
        # and, between them, the four the ECU's clearing calls
        last = m96dis.disasm(img, t.CLEAR_PATCH, t.CLEAR_PATCH + 208)
        self.assertEqual([i.text for i in last if i.text.startswith(("LJMP", "RET", "LCALL"))],
                         ["LJMP 068E1", "LCALL 032EF", "LCALL 02FF4", "LCALL 03880",
                          "LCALL 06B0B", "LJMP 068E1"])
        last = m96dis.disasm(img, t.PASS_PATCH2, t.PASS_PATCH2 + len(code))
        self.assertEqual([i.text for i in last if i.text.startswith(("LJMP", "RET", "LCALL"))],
                         ["LJMP 1BA9E"])
        self.assertEqual(m96dis.decode(img, 0x1BA9E).text, "POP F6")

    def test_the_readme_lists_the_second_frames_bytes(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        line = re.compile(r"^([0-9A-F]{5}) ([0-9A-F]{4})  "
                          r"((?:[0-9A-F]{2} )*[0-9A-F]{2})\s{2,}", re.M)
        # the second frame's code and the clearing's behind it, two listings
        at, code = t.PATCH2, m59img.TELEMETRY3_PATCH + m59img.TELEMETRY3_CLEAR_PATCH
        listed = bytearray()
        for m in line.finditer(text):
            off = int(m.group(1), 16)
            if len(listed) == len(code):     # `...-tel4`'s lines stand further down
                break
            if at <= off < at + len(code):
                self.assertEqual(off, at + len(listed))
                self.assertEqual(int(m.group(2), 16), m96dis.logical(off))
                listed += bytes.fromhex(m.group(3))
        self.assertEqual(bytes(listed), code)
        for off, (old, new) in m59img.TELEMETRY3_JUMPS.items():
            self.assertIn(f"{off:05X}  {old.hex(' ').upper()} -> "
                          f"{new.hex(' ').upper()}", text)
        self.assertIn(m59img.TELEMETRY3_PASS_PATCH[-3:].hex(" ").upper(), text)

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


class Second(unittest.TestCase):
    """The second frame, 0x6B1 (`...-tel3`)."""

    CELLS = {**t.DESK_CELLS, **t.DESK_CELLS2}

    def frames(self, burst, cells=None, part="wait"):
        c = cells if cells is not None else {**self.CELLS, **t.fault_cells(())}
        run = t.run_wait if part == "wait" else t.run_pass
        cpu, _ = run(c, burst, (burst - 1) & 0xFF, second=True)
        return cpu, bytes(cpu.m[t.DATA:t.DATA + 8]), bytes(cpu.m[t.DATA2:t.DATA2 + 8])

    def test_each_page_decodes_to_the_cells_it_was_filled_from(self):
        c = self.CELLS
        word = lambda a: c[a] | c[a + 1] << 8  # noqa: E731
        fast = dict(air=word(0x4E), load_raw=word(0xCD70), plate=0x08,
                    spark=0x58, spark_all=0x5A)
        want = {
            0: fast, 4: fast,
            1: dict(cap=word(0xCA92), supply=0xC3, intake=0x5C, idle_set=0x4E,
                    idle_c5=0x41, idle_c4=0x02),
            2: dict(idle_reg=0x804A, idle_learnt=0x785E, misf_sum=0x0118,
                    rear_term=-3),
            3: dict(knock_s0=2, knock_s1=2, knock_s2=0x27, knock_s3=0xFF,
                    loop_front=5, loop_rear=2, run_lo=0x3C),
            5: dict(faults=0, fault_i=255, fault_part=0, cleared=t.DESK_CLEARED),
            6: dict(evap_duty=0x40, evap_lambda=-8, evap_flow=0x1234,
                    evap_state=0x81, ready=0x65, ready4=0xA0),
            7: dict(heat_front=0x52, heat_front_on=1, heat_rear=0x43,
                    heat_rear_on=0, since=0x0377, run_hi=0x0B),
        }
        for burst in range(16):
            for part in ("wait", "pass"):
                _, one, two = self.frames(burst, part=part)
                counter, page, got = t.decode2(two)
                self.assertEqual((counter, page), (burst, burst & 7))
                self.assertEqual(got, want[page], (burst, part))
                # and 0x6B0 beside it, with the same counter
                self.assertEqual(t.decode(one)[:2], (burst, burst & 3))

    def test_encode2_gives_the_bytes_the_code_fills(self):
        for shown in (0xFF, 0x00, 0x40, 0x81, 0x82):   # every part of the fault page
            cells = {**self.CELLS, **t.fault_cells(t.DESK_FAULTS, shown)}
            for burst in range(16):
                _, _, two = self.frames(burst, cells)
                counter, _, fields = t.decode2(two)
                self.assertEqual(t.encode2(counter, fields), two)
        self.assertEqual(t.encode2(5, {"faults": 0, "fault_i": 255})[1:3], b"\x00\xff")

    def test_the_first_frame_is_not_changed_by_the_second(self):
        for burst in range(16):
            with_it, one, _ = self.frames(burst)
            alone, _ = t.run_wait(self.CELLS, burst, (burst - 1) & 0xFF)
            self.assertEqual(one, bytes(alone.m[t.DATA:t.DATA + 8]))
            self.assertEqual(bytes(with_it.m[t.OBJ:t.OBJ + 7]),
                             bytes(alone.m[t.OBJ:t.OBJ + 7]))

    def test_no_second_frame_without_the_first(self):
        cells = {**self.CELLS, **t.fault_cells(t.DESK_FAULTS, 1)}
        # no burst since the last frame; and before the start, too soon
        # after the send routine's call
        cpu, _ = t.run_wait(cells, 9, 9, second=True)
        self.assertEqual(cpu.writes, [])
        cpu, _ = t.run_wait(cells, 9, 8, since_call=1000, second=True)
        self.assertEqual(cpu.writes, [])
        cpu, _ = t.run_pass(cells, 9, 9, second=True)
        self.assertEqual([w for w in cpu.writes if w[0] < Cpu.STACK - 8], [])

    def test_the_fault_page_shows_a_record_in_three_frames_then_the_next(self):
        shown = 0xFF
        seen = []
        for turn in range(18):
            cells = {**self.CELLS, **t.fault_cells(t.DESK_FAULTS, shown)}
            cpu, _, two = self.frames(5 if turn % 2 else 13, cells)
            _, page, got = t.decode2(two)
            self.assertEqual(page, 5)
            shown = cpu.m[t.SHOWN]
            self.assertEqual(shown, two[2])
            self.assertEqual((got["faults"], got["fault_i"], got["fault_part"]),
                             (3, turn // 3 % 3, turn % 3))
            seen.append(got)
        row = t.desk_codes
        records = [t.desk_record(i, r) for i, r in enumerate(t.DESK_FAULTS)]
        word = lambda r, k: r[k] | r[k + 1] << 8  # noqa: E731
        for i, (r, code) in enumerate(zip(records, (
                row(0x6A)[0] << 8 | row(0x6A)[4], row(0x04)[0] << 8 | row(0x04)[2],
                0))):                    # an entry beyond the table: no code
            head = dict(faults=3, fault_i=i)
            self.assertEqual(seen[3 * i], dict(
                head, fault_part=0, fault_code=code, fault_state=r[1],
                fault_obd=r[2], fault_count=r[7]))
            self.assertEqual(seen[3 * i + 1], dict(
                head, fault_part=1, first_a=r[8], first_b=r[9],
                first_time=word(r, 10), present=r[4]))
            self.assertEqual(seen[3 * i + 2], dict(
                head, fault_part=2, last_a=r[12], last_b=r[13],
                last_time=word(r, 14), fault_entry=r[0]))
        self.assertEqual(seen[9:], seen[:9])
        self.assertEqual([r[0] for r in records], [0x6A, 0x04, 0x70])

    def test_the_fault_page_starts_again_where_the_list_is_shorter(self):
        # the record shown last is gone (the memory cleared and one fault
        # filed since), or the byte holds what the reset left in it
        for shown, n, want in ((0x82, 2, 0x00), (0x41, 1, 0x00), (0x00, 1, 0x40),
                               (0x80, 1, 0x00), (0x80, 2, 0x01), (0xFF, 3, 0x00),
                               (0x7F, 3, 0x00), (0xBF, 3, 0x40), (0xC5, 3, 0x05 & 0),
                               (0x9D, 30, 0x00), (0x9C, 30, 0x1D)):
            cells = {**self.CELLS, **t.fault_cells((t.DESK_FAULTS * 10)[:n], shown)}
            for part in ("wait", "pass"):
                cpu, _, two = self.frames(5, cells, part)
                self.assertEqual((two[1], two[2], cpu.m[t.SHOWN]), (n, want, want),
                                 (hex(shown), n, part))

    def test_the_fault_page_reads_and_never_writes_the_memory(self):
        cells = {**self.CELLS, **t.fault_cells(t.DESK_FAULTS * 10, 28)}
        for burst in (5, 13):
            for part in ("wait", "pass"):
                cpu, _, _ = self.frames(burst, cells, part)
                wrote = {w for w, _ in cpu.writes if w < Cpu.STACK - 8 or w >= Cpu.STACK}
                self.assertTrue(wrote <= set(range(t.OBJ, t.OBJ + 15))
                                | set(range(t.OBJ2, t.OBJ2 + 15)) | {t.SHOWN}, part)
                self.assertFalse(any(t.FAULTS <= w <= t.FAULTS_END + 1 for w in wrote))

    def test_fault_text(self):
        self.assertIsNone(t.fault_text(dict(faults=0, fault_i=255)))
        rec = dict(faults=2, fault_i=0, fault_code=0x0327, fault_state=0xC1,
                   fault_obd=0xC1, fault_count=3)
        self.assertEqual(t.fault_text(rec),
                         "P0327, present, filed 3 times, record 1 of 2")
        rec.update(fault_state=0x81, fault_obd=0, fault_i=1, fault_code=0x1128)
        self.assertEqual(t.fault_text(rec),
                         "P1128, sporadic, pending, filed 3 times, record 2 of 2")
        # its two other parts: what the filing stored, raw
        first = dict(faults=2, fault_i=1, fault_part=1, first_a=62, first_b=180,
                     first_time=1234, present=7)
        self.assertEqual(t.fault_text(first),
                         "record 2 of 2, its first filing: at 123.4 h of running, "
                         "cells 62 and 180; present 3.5 s")
        self.assertTrue(t.fault_text(dict(first, present=255)).endswith("127.5 s or more"))
        last = dict(faults=2, fault_i=1, fault_part=2, last_a=0xFE, last_b=0xFE,
                    last_time=0xFEFE, fault_entry=0x6A)
        self.assertEqual(t.fault_text(last), "record 2 of 2, entry 6A: not filed again")
        last.update(last_a=60, last_b=178, last_time=1240)
        self.assertEqual(t.fault_text(last),
                         "record 2 of 2, entry 6A: filed last at 124.0 h of running, "
                         "cells 60 and 178")
        self.assertIn("no part", t.fault_text(dict(faults=2, fault_i=1, fault_part=3)))

    def test_decode2_tells_the_fault_pages_parts(self):
        self.assertEqual(t.decode2(bytes((5, 0, 0xFF, 0, 0, 0, 0, 0)))[2]["fault_part"], 0)
        _, _, got = t.decode2(bytes((13, 4, 0x43, 62, 180, 0xD2, 0x04, 7)))
        self.assertEqual(got, dict(faults=4, fault_i=3, fault_part=1, first_a=62,
                                   first_b=180, first_time=0x04D2, present=7))
        _, _, got = t.decode2(bytes((5, 4, 0x9D, 0xFE, 0xFE, 0xFE, 0xFE, 0x6A)))
        self.assertEqual(got, dict(faults=4, fault_i=29, fault_part=2, last_a=0xFE,
                                   last_b=0xFE, last_time=0xFEFE, fault_entry=0x6A))
        # bits 7-6 both set and not 255: nothing the code sends
        self.assertEqual(t.decode2(bytes((5, 4, 0xC1, 1, 2, 3, 4, 5)))[2],
                         dict(faults=4, fault_i=1, fault_part=3))

    def test_part_3_is_a_freeze_frames_on_the_new_frames_page(self):
        """Release 14: 0x6B6's fault page shows the freeze frames behind the
        records, a slot in four frames; 0x6B1's reading is as it was."""
        _, _, got = t.decode2(bytes((5, 4, 0xC6, 1, 2, 3, 4, 5)), freeze=True)
        self.assertEqual(got, dict(faults=4, fault_i=6, fault_part=3, slot=1, chunk=2,
                                   slot_bytes=(1, 2, 3, 4, 5)))
        _, _, got = t.decode2(bytes((5, 4, 0xE7, 0x81, 10, 2, 0, 0)), freeze=True)
        self.assertEqual(got, dict(faults=4, fault_i=39, fault_part=3, slot=9, chunk=3,
                                   slot_bytes=(0x81,), slots=10, thrown=2))
        self.assertEqual(t.decode2(bytes((5, 0, 0xFF, 3, 7, 0, 0, 0)), freeze=True)[2],
                         dict(faults=0, fault_i=255, fault_part=0, cleared=3, thrown=7))
        for fields in (dict(faults=2, fault_part=3, slot=1, chunk=0, slot_bytes=(9, 8, 7, 6, 5)),
                       dict(faults=2, fault_part=3, slot=0, chunk=3, slot_bytes=(0x80,), slots=1,
                            thrown=4)):
            got = t.decode2(t.encode2(5, fields), freeze=True)[2]
            self.assertEqual({k: got[k] for k in fields}, fields)
        self.assertIn("freeze frame 2, bytes 0 to 4: 09 08 07 06 05",
                      t.fault_text(t.decode2(t.encode2(5, dict(
                          faults=2, fault_part=3, slot=1, chunk=0, slot_bytes=(9, 8, 7, 6, 5))),
                          freeze=True)[2]))

    def test_the_page_with_the_freeze_frames_in_python(self):
        recs = ((0x6A, 0xC1, 0xC1, 3), (0x04, 0x84, 0x00, 1))
        slots = [bytes(range(16 * i, 16 * i + 16)) for i in range(2)]
        shown, seen = 0xFF, []
        for _ in range(2 * (6 + 8)):
            d, shown = t.fault_page9(recs, shown, slots, thrown=7)
            seen.append(d)
        self.assertEqual([d[1] for d in seen[:14]],
                         [0x00, 0x40, 0x80, 0x01, 0x41, 0x81, *range(0xC0, 0xC8)])
        self.assertEqual(seen[14:], seen[:14])
        # the records' parts are `fault_page`'s own
        self.assertEqual(seen[1], t.fault_page(recs, 0x00)[0])
        self.assertEqual(bytes(seen[6][2:]) + bytes(seen[7][2:]) + bytes(seen[8][2:])
                         + bytes(seen[9][2:3]), slots[0])
        self.assertEqual(bytes(seen[13][2:]), bytes((31, 2, 7, 0, 0)))
        # no slot, a count beyond the table's room, no record
        for held in (0, t.FREEZE_ROOM + 1, 0xFF):
            self.assertEqual(t.fault_page9(recs, 0x81, slots, held=held)[1], 0x00)
        self.assertEqual(t.fault_page9((), 0xC3, slots, thrown=9),
                         (bytes((0, t.NO_FAULT, t.DESK_CLEARED, 9, 0, 0, 0)), 0xC3))


class TheWindowsCheck(unittest.TestCase):
    """Release 14: the trim's sums and count held to a check from one
    evaluation to the next (the audit's R6 E02.1)."""

    def test_any_one_bit_does_not_fit(self):
        sums, n = [0x1234, 0xFFFF, 0, 0x8001], 0x7C
        c = t.sums_check(sums, n)
        self.assertNotEqual(t.sums_check([0, 0, 0, 0], 0), 0)
        for k in range(4):
            for bit in range(16):
                other = list(sums)
                other[k] ^= 1 << bit
                self.assertNotEqual(t.sums_check(other, n), c)
        for bit in range(8):
            self.assertNotEqual(t.sums_check(sums, n ^ 1 << bit), c)

    def test_the_model_throws_a_window_that_does_not_fit_and_counts_it(self):
        with t.tel9():
            own = t.DESK_IDLE
            words = (0, 0x100, -0x100 & 0xFFFF, 0)
            whole, spoilt = t.Trim8(own), t.Trim8(own)
            for tr in (whole, spoilt):
                tr.settle = t.TRIM_SETTLE
                for _ in range(t.TRIM_WINDOW9 - 1):
                    self.assertIsNone(tr.evaluation(words))
            spoilt.sums[1] ^= 0x0100
            self.assertIsNotNone(whole.evaluation(words))
            self.assertIsNone(spoilt.evaluation(words))
            self.assertEqual((whole.thrown, spoilt.thrown), (0, 1))
            self.assertEqual((spoilt.n, list(spoilt.four)), (256 // t.TRIM_WINDOW9, list(own)))
            spoilt.thrown = 0xFF
            spoilt.sums[0] ^= 1
            spoilt.evaluation(words)
            self.assertEqual(spoilt.thrown, 0xFF)

    def test_a_records_two_cells_by_the_images_pointer_tables(self):
        img = bytearray(0x8000)
        for entry, (a, b) in {0x6A: (0x00A4, 0x00A6), 0x2E: (0xD276, 0x009B),
                              0x05: (0x0002, 0x0002), 0x07: (0xC123, 0x009A)}.items():
            img[t.FIRST_CELLS + 2 * entry:t.FIRST_CELLS + 2 * entry + 2] = a.to_bytes(2, "little")
            img[t.SECOND_CELLS + 2 * entry:t.SECOND_CELLS + 2 * entry + 2] = b.to_bytes(2, "little")
        one, two = t.record_cells(0x6A, img)
        self.assertEqual((one[:3], one[3](62)), ((0xA4, "the engine speed", "/min"), 2480))
        self.assertEqual(two[:3], (0xA6, "the load A6", ""))
        one, two = t.record_cells(0x2E, img)
        self.assertEqual(one[1], "the supply")
        self.assertAlmostEqual(one[3](138), 13.74, places=2)
        self.assertEqual((two[1], two[3](180)), ("the coolant", 87.0))
        self.assertEqual(t.record_cells(0x05, img), (None, None))
        one, two = t.record_cells(0x07, img)
        self.assertEqual((one[1], one[3](9), two[1]), ("the cell C123", 9, "the intake air"))
        self.assertIsNone(t.record_cells(t.CODES_N, img))
        # the two tables end where the table of codes begins
        self.assertEqual(t.FIRST_CELLS + 2 * 110, t.SECOND_CELLS)
        self.assertEqual(t.SECOND_CELLS + 2 * t.CODES_N, t.CODES)

    def test_every_page_fills_bytes_1_to_7_once(self):
        self.assertEqual(sorted(t.LAYOUT2), list(range(8)))
        self.assertIs(t.LAYOUT2[0], t.LAYOUT2[4])
        names = set()
        for page, fields in t.LAYOUT2.items():
            used = []
            for f in fields:
                used += [f.at, f.at + 1] if f.kind in ("word", "regw", "code") else [f.at]
            self.assertEqual(sorted(used), [1, 2, 3, 4, 5, 6, 7], page)
            if page != 4:
                self.assertFalse(names & {f.name for f in fields})
                names |= {f.name for f in fields}
        # the fault page's two other parts: b1 and b2 every part's, then
        # five bytes of the record
        self.assertEqual(t.FAULT_PARTS[0], t.LAYOUT2[5][2:])
        self.assertEqual([f.at for f in t.LAYOUT2[5][:2]], [1, 2])
        for part in (1, 2):
            used, fields = [], t.FAULT_PARTS[part]
            for f in fields:
                self.assertIn(f.kind, ("rec", "recw"))
                self.assertLess(f.addr + (f.kind == "recw"), 16)
                used += [f.at, f.at + 1] if f.kind == "recw" else [f.at]
            self.assertEqual(sorted(used), [3, 4, 5, 6, 7], part)
            self.assertFalse(names & {f.name for f in fields})
            names |= {f.name for f in fields}
        # a record's bytes 8 to 11 the first filing's, 12 to 15 the last's
        self.assertEqual([f.addr for f in t.FAULT_PARTS[1]], [8, 9, 10, 4])
        self.assertEqual([f.addr for f in t.FAULT_PARTS[2]], [12, 13, 14, 0])
        # no name of 0x6B0's: a reader keeps both frames' fields in one row
        first = {f.name for fields in t.LAYOUT.values() for f in fields}
        self.assertFalse(names & (first | {"batch", "cyl", "counting", "band1"}))

    def test_the_identifier_and_its_object(self):
        self.assertEqual(t.CAN_ID2, 0x6B1)
        self.assertNotIn(t.CAN_ID2, range(0x600, 0x608))
        self.assertEqual(t.OBJ2, 0xE810 + 16 * (11 - 1))
        self.assertEqual(t.OBJ, 0xE810 + 16 * (9 - 1))
        self.assertEqual(t.SHOWN, 0xE810 + 16 * (10 - 1) + 8)   # object 10's data byte 1
        self.assertEqual(t.FAULT_ROOM, 30)
        self.assertLess(t.FAULT_ROOM, 0x40)      # a record's number fits b2's six bits
        self.assertEqual(t.RUN_TIME, t.FAULTS - 2)

    def test_scaled2_as_vcds_shows_the_cells(self):
        # values off the logs in test/fixtures/vcds: 004.2 12.040 V and
        # 004.4 43.5 degC, 026 0.314 V, 003.3 1.7 and 003.4 6.0, 041.1 26.8
        self.assertAlmostEqual(t.scaled2("supply", 172), 12.04)
        self.assertEqual(t.scaled2("intake", 2 * (29 + 32)), 43.5)
        self.assertEqual(t.scaled2("intake", 2 * (29 + 32) + 1), 43.5)
        self.assertAlmostEqual(t.scaled2("knock_s2", 2), 0.314)
        self.assertAlmostEqual(t.scaled2("plate", 4), 1.736)
        self.assertEqual(t.scaled2("spark", 88), 6.0)
        self.assertEqual(t.scaled2("spark_all", 96), 0.0)
        self.assertAlmostEqual(t.scaled2("heat_front", 21), 26.775)
        self.assertEqual(t.scaled2("idle_set", 78), 780)
        self.assertEqual(t.scaled2("rear_term", -3), -30)
        self.assertAlmostEqual(t.scaled2("idle_reg", 0x8000), 0.0)
        self.assertAlmostEqual(t.scaled2("idle_reg", 0x804A), 0.040)
        # `94`'s standing against VCDS: no step at zero, about 0.00054 g/s
        # a count (055.2 -1.22 and -0.85, 055.3 -0.28)
        self.assertAlmostEqual(t.scaled2("idle_reg", 0x8000 - 2262), -1.221)
        self.assertAlmostEqual(t.scaled2("idle_reg", 0x8000 - 1575), -0.851)
        self.assertAlmostEqual(t.scaled2("idle_learnt", 0x8000 - 512), -0.276)
        self.assertLess(t.scaled2("idle_learnt", 0x785E), -1.0)
        self.assertAlmostEqual(t.scaled2("air", 36), 1.421 + 194 / 182)
        self.assertEqual(t.scaled2("faults", 3), 3)
        # the running time: a count every six minutes
        self.assertEqual(t.scaled2("first_time", 1234), 123.4)
        self.assertEqual(t.scaled2("present", 7), 3.5)

    def test_decode2_wants_eight_bytes(self):
        with self.assertRaises(ValueError):
            t.decode2(bytes(9))


class Clearing(unittest.TestCase):
    """The fault memory cleared over CAN (`_clear`, bank 5 alone)."""

    CELLS = {**t.DESK_CELLS, **t.DESK_CELLS2, **t.fault_cells(t.DESK_FAULTS)}
    KEY = {t.DATA3 + k: b for k, b in enumerate(t.CLEAR_KEY)}

    def run_it(self, extra, burst=9, sent=8, **kw):
        called = []
        cpu, n = t.run_wait({**self.CELLS, **extra}, burst, sent, second=True,
                            called=called, **kw)
        wrote = [(w, v) for w, v in cpu.writes
                 if not Cpu.STACK - 8 <= w < Cpu.STACK
                 and not t.OBJ <= w < t.OBJ + 15 and not t.OBJ2 <= w < t.OBJ2 + 15
                 and w != t.SHOWN]
        return cpu, called, wrote

    def test_the_identifier_the_key_and_the_cells(self):
        self.assertEqual(t.CLEAR_ID, 0x6B8)
        self.assertEqual(t.CLEAR_ID & 7, 0)          # as every identifier the ECU sets up
        self.assertNotIn(t.CLEAR_ID, set(range(0x600, 0x608)) | {t.CAN_ID, t.CAN_ID2})
        self.assertEqual(t.CLEAR_KEY, b"CLRFAULT")
        self.assertEqual((t.OBJ3, t.CTL1_3, t.DATA3), (0xE8C0, 0xE8C1, 0xE8C7))
        self.assertEqual((t.STAMP, t.SHOWN, t.CLEARED), (0xE8A7, 0xE8A8, 0xE8A9))
        self.assertEqual(t.CLEAR_CALLS, (0x32EF, 0x2FF4, 0x3880, 0x6B0B))

    def test_nothing_came_nothing_happens(self):
        cpu, called, wrote = self.run_it({})
        self.assertEqual((called, wrote), ([], []))
        # the key lying in the object from before, but no new frame
        cpu, called, wrote = self.run_it(self.KEY)
        self.assertEqual((called, wrote), ([], []))

    def test_the_key_runs_the_ecus_own_clearing_once(self):
        cpu, called, wrote = self.run_it({**self.KEY, t.CTL1_3: 0x56})
        self.assertEqual([r for r, _, _ in called], list(t.CLEAR_CALLS))
        for _, end, sp in called:
            self.assertEqual(end, t.FAULTS)          # the list's end at its start by then
            self.assertEqual(sp, Cpu.STACK - 4)      # the wait's way back and the call's
        self.assertEqual(wrote, [(t.CTL1_3, 0x55), (t.DATA3, 0),
                                 (t.FAULTS_END, t.FAULTS & 0xFF),
                                 (t.FAULTS_END + 1, t.FAULTS >> 8),
                                 (t.CLEARED, t.DESK_CLEARED + 1)])
        self.assertEqual(cpu.top(), m96dis.logical(t.HOOK_WAIT) + 3)
        # the same frame is not taken twice: NewDat is cleared, the key gone
        again = {t.DATA3 + k: cpu.m[t.DATA3 + k] for k in range(8)}
        cpu, called, wrote = self.run_it({**again, t.CTL1_3: cpu.m[t.CTL1_3]})
        self.assertEqual((called, wrote), ([], []))
        # and a short frame later, over what the key left, is no key
        cpu, called, wrote = self.run_it({**again, t.CTL1_3: 0x56})
        self.assertEqual((called, wrote), ([], [(t.CTL1_3, 0x55)]))

    def test_any_other_eight_bytes_are_taken_and_dropped(self):
        for k in range(8):
            for wrong in (0x00, 0xFF, t.CLEAR_KEY[k] ^ 0x20, t.CLEAR_KEY[k] + 1):
                data = {**self.KEY, t.DATA3 + k: wrong, t.CTL1_3: 0x56}
                cpu, called, wrote = self.run_it(data)
                self.assertEqual((called, wrote), ([], [(t.CTL1_3, 0x55)]), (k, wrong))
                self.assertEqual(cpu.m[t.CLEARED], t.DESK_CLEARED)

    def test_the_object_is_set_up_first_and_the_count_starts_at_nought(self):
        cpu, called, wrote = self.run_it({**self.KEY, t.CTL0_3: 0x55, t.CTL1_3: 0x56})
        self.assertEqual(called, [])
        self.assertEqual(wrote, [(t.ARB_3, 0xD7), (t.ARB_3 + 1, 0), (t.ARB_3 + 2, 0),
                                 (t.ARB_3 + 3, 0), (t.CFG_3, 0x80), (t.CLEARED, 0),
                                 (t.CTL1_3, 0x55), (t.CTL0_3, 0x95)])
        # the identifier as the 82527 holds it: its eight high bits, then three
        self.assertEqual(cpu.m[t.ARB_3] << 3 | cpu.m[t.ARB_3 + 1] >> 5, t.CLEAR_ID)

    def test_a_frame_come_while_the_key_is_read_waits_for_the_next_pass(self):
        cpu, called, wrote = self.run_it({**self.KEY, t.CTL1_3: 0x56}, again=True)
        self.assertEqual(called, [])
        self.assertEqual(bytes(cpu.m[t.DATA3:t.DATA3 + 8]), t.CLEAR_KEY)
        self.assertEqual(cpu.m[t.CLEARED], t.DESK_CLEARED)

    def test_not_looked_at_without_a_burst_and_never_in_the_running_engines_pass(self):
        cpu, called, wrote = self.run_it({**self.KEY, t.CTL1_3: 0x56}, burst=9, sent=9)
        self.assertEqual((called, wrote), ([], []))
        regs = {r: 0 for r in range(0x04, 0x100)}
        cpu, _ = t.run_pass({**self.CELLS, **self.KEY, t.CTL1_3: 0x56}, 9, 8,
                            registers=regs, second=True)
        self.assertEqual(cpu.m[t.CTL1_3], 0x56)      # the frame lies there untouched
        self.assertEqual(cpu.rw(t.FAULTS_END), t.FAULTS + 16 * len(t.DESK_FAULTS))
        text = [x for _, x, _ in t.build_pass2()[0].lines]
        self.assertFalse(any(x.startswith("LCALL") or "E8C" in x for x in text))

    def test_the_empty_page_carries_the_count(self):
        for count in (0, 1, 0x2B, 0xFF):
            cells = {**self.CELLS, **t.fault_cells((), cleared=count)}
            for part in ("wait", "pass"):
                run = t.run_wait if part == "wait" else t.run_pass
                cpu, _ = run(cells, 5, 4, second=True)
                two = bytes(cpu.m[t.DATA2:t.DATA2 + 8])
                self.assertEqual(two, bytes((5, 0, 0xFF, count, 0, 0, 0, 0)), part)
                self.assertEqual(t.decode2(two)[2], dict(
                    faults=0, fault_i=0xFF, fault_part=0, cleared=count))
                self.assertEqual(t.encode2(5, dict(faults=0, fault_i=0xFF,
                                                   cleared=count)), two)
        # a page with a record carries no count
        self.assertNotIn("cleared", t.decode2(t.encode2(5, dict(faults=1, fault_i=0)))[2])

    def test_every_check_of_the_clearing_passes(self):
        for what, ok in t.checks_clear():
            self.assertTrue(ok, what)


class Tel4(unittest.TestCase):
    """`...-tel4`: the second frame's spark as VCDS shows it (README, *The
    idle's spark on the second frame*)."""

    CELLS = {**t.DESK_CELLS, **t.DESK_CELLS2, **t.fault_cells(())}

    def test_the_code_is_what_m59img_writes(self):
        with t.tel4():
            code, twin = t.build2()[1], t.build_pass2()[1]
            clear, at = t.build_clear()[1], t.CLEAR_PATCH
            jumps = t.second_jumps()
        self.assertEqual(code, m59img.TELEMETRY4_PATCH)
        self.assertEqual(twin, m59img.TELEMETRY4_PASS_PATCH)
        self.assertEqual(clear, m59img.TELEMETRY4_CLEAR_PATCH)
        self.assertEqual((t.PATCH2, t.PASS_PATCH2, at),
                         (m59img.TELEMETRY4_AT, m59img.TELEMETRY4_PASS_AT,
                          m59img.TELEMETRY4_CLEAR_AT))
        # entered by `...-tel3`'s two jumps, where `...-tel3`'s code began
        self.assertEqual(jumps, m59img.TELEMETRY3_JUMPS)
        self.assertEqual((m59img.TELEMETRY4_AT, m59img.TELEMETRY4_PASS_AT),
                         (m59img.TELEMETRY3_AT, m59img.TELEMETRY3_PASS_AT))
        # 11 bytes more in each bank, the clearing's 208 that much further on
        self.assertEqual((len(code), len(twin), len(clear)), (808, 808, 208))
        self.assertEqual(at, m59img.TELEMETRY3_CLEAR_AT + 11)
        self.assertEqual(at, t.PATCH2 + len(code))
        self.assertEqual(code[:-2], twin[:-2])
        self.assertEqual(code[-3:], bytes.fromhex("E70000"))
        # ... and the bytes before the spark's store are `...-tel3`'s but
        # for the three jumps that reach across it
        was = m59img.TELEMETRY3_PATCH
        first = was.index(bytes.fromhex("C701BDE87F"))
        self.assertEqual(first, 119)
        self.assertEqual([i for i in range(first) if code[i] != was[i]],
                         [0x50, 0x55, 0x58])
        self.assertEqual(code[first:first + 16],
                         bytes.fromhex("AC7FF0 378D05 B30148D3F0 C701BDE8F0"))
        self.assertEqual(code[first + 16:first + 21], was[first + 5:first + 10])
        four, three = m59img.TELEMETRY4_CODE, m59img.TELEMETRY3_CODE
        self.assertEqual(len(four), len(three) + 22)
        self.assertTrue(all(old == 0xFF for a, (old, _) in four.items()
                            if a not in m59img.TELEMETRY2_CODE))
        self.assertEqual({a: v for a, v in four.items() if a in m59img.TELEMETRY2_CODE},
                         {a: v for a, v in three.items() if a in m59img.TELEMETRY2_CODE})

    def test_the_switch_is_put_back(self):
        before = (t.build2()[1], t.build_clear()[1], t.CLEAR_PATCH)
        with t.tel4():
            self.assertNotEqual(t.build2()[1], before[0])
        self.assertEqual((t.build2()[1], t.build_clear()[1], t.CLEAR_PATCH), before)
        with self.assertRaises(RuntimeError):
            with t.tel4():
                raise RuntimeError
        self.assertEqual((t.build2()[1], t.build_clear()[1], t.CLEAR_PATCH), before)
        self.assertEqual(before[0], m59img.TELEMETRY3_PATCH)

    def test_every_check_passes_on_its_code_and_its_own(self):
        with t.tel4():
            for what, ok in t.checks():
                self.assertTrue(ok, what)
        for what, ok in t.checks_tel4():
            self.assertTrue(ok, what)
        # the checks of `...-tel3`'s code as they were
        for what, ok in t.checks():
            self.assertTrue(ok, what)

    def frame(self, burst, held, part):
        with t.tel4():
            if part == "wait":
                cpu, _ = t.run_wait({**self.CELLS, t.TIMED[0]: held}, burst,
                                    (burst - 1) & 15, second=True)
            else:
                cpu, _ = t.run_pass(self.CELLS, burst, (burst - 1) & 15,
                                    registers={t.TIMED[0]: held}, second=True)
        return t.decode2(bytes(cpu.m[t.DATA2:t.DATA2 + 8]))

    def test_b6_is_the_ignition_byte_or_the_timed_sparks(self):
        # VCDS's handler (0x2D973): 7F, or D348 while bit 7 of 8D stands
        self.assertEqual((t.IDLE_SPARK, t.TIMED, t.SPARK_AS), (0xD348, (0x8D, 7), 0x2D973))
        byte, timed = self.CELLS[0x7F], self.CELLS[t.IDLE_SPARK]
        self.assertNotEqual(byte, timed)
        for part in ("wait", "pass"):
            for burst in (0, 4, 8, 12):
                for held, want in ((0x00, byte), (0x7F, byte), (0x80, timed), (0xFF, timed)):
                    counter, page, got = self.frame(burst, held, part)
                    self.assertEqual((counter, page), (burst, burst & 7))
                    self.assertEqual(got["spark"], want, (part, burst, held))
                    # the angle asked for stays beside it
                    self.assertEqual(got["spark_all"], self.CELLS[0x7E])
                    self.assertEqual(got["plate"], self.CELLS[0xB9])
        # as VCDS shows it: 0.75 x (96 - v) deg BTDC either way
        self.assertEqual(t.scaled2("spark", timed), 0.75 * (96 - timed))

    def test_tel3s_frame_carries_the_ignition_byte_whatever_the_bit(self):
        for held in (0x00, 0x80, 0xFF):
            cpu, _ = t.run_pass(self.CELLS, 4, 3, registers={t.TIMED[0]: held},
                                second=True)
            got = t.decode2(bytes(cpu.m[t.DATA2:t.DATA2 + 8]))[2]
            self.assertEqual(got["spark"], self.CELLS[0x7F])

    def test_the_readme_lists_its_lines(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        lines = [ln for ln in t.listing_tel4().splitlines() if ln]
        self.assertEqual(len(lines), 8)
        for ln in lines:
            self.assertIn(ln, text)
        self.assertIn("fuel34b-adv8-swing6-throttle-gate-wot4-tel4", text)


class Tel5(unittest.TestCase):
    """`...-tel5`: the idle's four bytes chosen over CAN before the start
    (README, *The idle's four bytes chosen over CAN*). The wrapper in bank
    7 is run on the lookup in test_cylfuel.py (`check_select`)."""

    def test_the_code_is_what_m59img_writes(self):
        with t.tel5():
            clear, at = t.build_clear()[1], t.CLEAR_PATCH
        self.assertEqual(clear, m59img.TELEMETRY5_CLEAR_PATCH)
        self.assertEqual(at, m59img.TELEMETRY5_CLEAR_AT)
        self.assertEqual(t.build_wrap()[1], m59img.FUELSEL_WRAP)
        self.assertEqual(t.WRAP, m59img.FUELSEL_WRAP_AT)
        old, new = t.wrap_call()
        self.assertEqual(t.CYL_CALL, m59img.FUELSEL_CALL_AT)
        self.assertEqual(new, m59img.FUELSEL_CALL)
        at_call = m59img.FUELSEL_CALL_AT - m59img.CYL_FUEL_AT
        self.assertEqual(old, m59img.CYL_FUEL_PATCH[at_call:at_call + 3])
        self.assertEqual((t.ROWS, t.ROWS + t.ROWS_SIZE), m59img.FUELSEL_ROWS)
        self.assertEqual(t.CYL_PTRS, m59img.CYL_FUEL_PTRS)
        # `...-tel4`'s frames as they are; its clearing's place, longer
        with t.tel4():
            self.assertEqual(t.build2()[1], m59img.TELEMETRY4_PATCH)
            self.assertEqual(at, t.CLEAR_PATCH)
        self.assertEqual(len(clear), 525)
        self.assertLessEqual(at + len(clear), 0x18000)
        self.assertLessEqual(t.WRAP + len(m59img.FUELSEL_WRAP), 0x20000)
        five = m59img.TELEMETRY5_CODE
        self.assertTrue(all(old == 0xFF for a, (old, _) in five.items()
                            if not m59img.FUELSEL_CALL_AT <= a < m59img.FUELSEL_CALL_AT + 3))

    def test_the_switch_is_put_back(self):
        before = (t.build_clear()[1], t.CLEAR_PATCH, t._TEL4, t._TEL5)
        with t.tel5():
            self.assertTrue(t._TEL4 and t._TEL5)
        with self.assertRaises(RuntimeError):
            with t.tel5():
                raise RuntimeError
        self.assertEqual((t.build_clear()[1], t.CLEAR_PATCH, t._TEL4, t._TEL5), before)

    def test_every_check_passes_on_its_code_and_its_own(self):
        with t.tel5():
            for what, ok in t.checks() + t.checks_clear():
                self.assertTrue(ok, what)
        for what, ok in t.checks_fuel():
            self.assertTrue(ok, what)

    def test_the_status_and_the_request(self):
        st = t.state3((132, 138, 134, 126), True, 7, 7)
        self.assertEqual(st.hex(" ").upper(), "51 07 84 8A 86 7E 07 ED")
        self.assertEqual(t.status3(st), {
            "version": 5, "active": True, "rejected": False, "taken": 7,
            "bytes": (132, 138, 134, 126), "accepted": 7, "sum_ok": True})
        bad = bytearray(st)
        bad[7] ^= 1
        self.assertFalse(t.status3(bad)["sum_ok"])
        self.assertTrue(t.status3(t.state3((130,) * 4, rejected=True))["rejected"])
        self.assertEqual(t.request3(t.FUEL_SET, (130, 136, 134, 128), 3),
                         b"F\x01\x82\x88\x86\x80\x03\x00")
        self.assertEqual(t.request3(t.FUEL_RESTORE, (1, 2, 3, 4), 4),
                         b"F\x02\x00\x00\x00\x00\x04\x00")
        for op, n in ((3, 1), (t.FUEL_SET, 0), (t.FUEL_SET, 256)):
            with self.assertRaises(ValueError):
                t.request3(op, (130,) * 4, n)
        with self.assertRaises(ValueError):
            t.status3(b"\x51" * 7)
        # the request goes on the clearing's identifier, never its key
        self.assertNotEqual(t.FUEL_KEY, t.CLEAR_KEY[0])
        self.assertEqual(t.CAN_ID3, 0x6B2)

    def test_the_rows_table(self):
        y = bytes((t.Y_REG, 8, 36, 7, 7, 10, 10, 20, 20, 146))
        rows = [[128 + i] * 8 for i in range(4)]
        tab = t.rows_table(y, rows)
        self.assertEqual(len(tab), 48)
        self.assertEqual(tab[:6], bytes((t.INDEX, 4, 1, 1, 1, 253)))
        self.assertEqual(tab[6:16], y)
        self.assertEqual(tab[16:24], bytes([128] * 8))
        self.assertEqual(tab[40:48], bytes([131] * 8))
        with self.assertRaises(ValueError):
            t.rows_table(bytes((0xA4,)) + y[1:], rows)
        with self.assertRaises(ValueError):
            t.rows_table(y, rows[:3])

    def test_the_readme_lists_its_lines(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        for ln in t.listing_fuel().splitlines():
            if ln and ln != "...":
                self.assertIn(ln, text)
        self.assertIn("cyl2860-adv8-swing6-throttle-gate-wot4-tel5", text)


class Tel6(unittest.TestCase):
    """`...-tel6`: the idle's four bytes saved in the ECU's kept RAM
    (README, *The idle's four bytes saved*; the audit's tel6 brief). The
    wrapper is run on the lookup in test_cylfuel.py (`check_select`);
    `checks_tel6()` runs every other part on the interpreter."""

    def test_the_code_is_what_m59img_writes(self):
        with t.tel6():
            a, clear = t.build_clear()
            self.assertEqual(t.CLEAR_PATCH, m59img.TELEMETRY6_CLEAR_AT)
            self.assertEqual(clear, m59img.TELEMETRY6_CLEAR_PATCH)
            self.assertEqual(t.build_wrap()[1], m59img.FUELSEL6_WRAP)
            self.assertEqual(t.build_tramp()[1], m59img.TEL6_TRAMP)
            sel_a, sel = t.build_sel()
            self.assertEqual(sel, m59img.TEL6_SEL)
            self.assertEqual(t.run_hook(sel_a), m59img.TEL6_HOOK)
            patch_a = t.build(second=True)[1]
            at = m59img.TELEMETRY6_OUT_AT - t.PATCH
            self.assertEqual(patch_a[at:at + 2], m59img.TELEMETRY6_OUT)
            flash = t.place(second=True, data=b"\xff" * 3)
        self.assertEqual((t.TRAMP, t.SEL, t.TEL6_DATA),
                         (m59img.TEL6_TRAMP_AT, m59img.TEL6_SEL_AT, m59img.TEL6_DATA_AT))
        self.assertEqual(t.WRAP, m59img.FUELSEL_WRAP_AT)
        # the image: `...-tel4`'s frames and `TELEMETRY6_CODE` over them, the
        # wrapper's call and the release aside
        with t.tel4():
            four = t.place(second=True)
        want = {a: new for a, (_, new) in {**m59img.TELEMETRY4_CODE,
                                           **m59img.TELEMETRY6_CODE}.items()
                if not (m59img.FUELSEL_WRAP_AT <= a < m59img.FUELSEL_WRAP_AT + 0x200
                        or m59img.FUELSEL_CALL_AT <= a < m59img.FUELSEL_CALL_AT + 3)}
        self.assertTrue(all(flash[a] == v for a, v in want.items()))
        differ = [a for a in range(len(flash)) if flash[a] != four[a]]
        self.assertTrue(all(a in m59img.TELEMETRY6_CODE for a in differ))
        self.assertTrue(all(old == 0xFF for a, (old, _) in m59img.TELEMETRY6_CODE.items()
                            if a not in m59img.TEL6_HOOK.keys() | {0x0230F, 0x02310}
                            and not m59img.FUELSEL_CALL_AT <= a < m59img.FUELSEL_CALL_AT + 3))
        self.assertLessEqual(t.SEL + len(sel), 0x24000)
        self.assertLessEqual(t.TRAMP + len(m59img.TEL6_TRAMP), 0x06D00)
        self.assertLessEqual(t.CLEAR_PATCH + len(clear), 0x18000)

    def test_the_switch_is_put_back(self):
        before = (t.build_clear()[1], t.CLEAR_PATCH, t._TEL4, t._TEL6)
        with t.tel6():
            self.assertTrue(t._TEL4 and t._TEL6 and not t._TEL5)
        with self.assertRaises(RuntimeError):
            with t.tel6():
                raise RuntimeError
        self.assertEqual((t.build_clear()[1], t.CLEAR_PATCH, t._TEL4, t._TEL6), before)

    def test_every_check_passes_on_its_own(self):
        for what, ok in t.checks_tel6():
            self.assertTrue(ok, what)

    def test_the_status_the_request_and_the_record(self):
        for what, frame in t.TEL6_FRAMES.items():
            data = bytes.fromhex(frame)
            st = t.status6(data)
            self.assertTrue(st["whole"], what)
            self.assertEqual(t.state6(st["four"], t.SOURCES.index(st["source"]),
                                      st["release"], st["number"], st["locked"],
                                      st["rejected"]), data)
        self.assertEqual(t.crc8(b"123456789"), 0xF4)
        self.assertIsNone(t.status6(t.state3((130, 136, 134, 128))))
        r = t.request6(t.OP_SAVE, (128, 136, 134, 130), 9)
        self.assertEqual(r[:7], b"Fb\x80\x88\x86\x82\x09")
        self.assertEqual(r[7], t.crc8(r[:7]))
        self.assertEqual(t.request6(t.OP_RESTORE, None, 3)[2:6], bytes(4))
        rec = t.record6(t.KIND_SAVE, (128, 136, 134, 130), 1, b"\xc3\x5a")
        self.assertEqual(len(rec), t.RECORD)
        self.assertEqual(rec[t.R_CRC], t.crc8(rec[:t.R_CRC]))
        self.assertNotEqual(t.OP_SET, t.FUEL_SET)        # tel5's requests are none here
        with self.assertRaises(ValueError):
            t.tel6_data(b"\x00\x00", 0)

    def test_the_records_as_eval_reads_them(self):
        compat = b"\xc3\x5a"
        lo = t.KAM[0]
        w = bytearray(t.KAM[1] - lo)
        self.assertEqual(t.evaluate6(w, compat)[:2], (t.SRC_IMAGE, None))
        a = t.record6(t.KIND_SAVE, (128, 136, 134, 130), 1, compat)
        w[t.SLOTS[0] - lo:t.SLOTS[0] - lo + 10] = a
        self.assertEqual(t.evaluate6(w, compat)[:2], (t.SRC_SAVED, (128, 136, 134, 130)))
        self.assertEqual(t.evaluate6(w, b"\x00\x00")[0], t.SRC_FALLBACK)  # other maps
        b = t.record6(t.KIND_RESTORE, None, 2, compat)
        w[t.SLOTS[1] - lo:t.SLOTS[1] - lo + 10] = b
        self.assertEqual(t.evaluate6(w, compat)[:3], (t.SRC_IMAGE, None, t.SLOTS[1]))
        w[t.SLOTS[1] - lo + t.R_GEN] = 0x81                    # 128 apart: not ordered
        w[t.SLOTS[1] - lo + t.R_CRC] = t.crc8(bytes(w[t.SLOTS[1] - lo:t.SLOTS[1] - lo + 9]))
        self.assertEqual(t.evaluate6(w, compat)[0], t.SRC_FALLBACK)
        w = bytearray(t.KAM[1] - lo)
        w[0x7F] = 1                                            # something else's byte
        self.assertEqual(t.evaluate6(w, compat), (t.SRC_FALLBACK, None, None, True))

    def test_the_display_number(self):
        # canfuel's frames.md, *CylConfig* (its 6.0), the cylinders' own
        # order 1, 2, 3, 4 in, the firing order 1, 3, 4, 2 to `cylconfig`;
        # then sets read off the display on 22/12 (`idle-log.md`)
        for (c1, c2, c3, c4), n in (((128, 128, 138, 134), 5555), ((130, 128, 136, 134), 7535),
                                    ((129, 127, 137, 133), 6444), ((124, 128, 136, 134), 1535),
                                    ((124, 124, 134, 130), 1111), ((132, 132, 140, 138), 9979),
                                    # further than four steps: 1 or 9 (the converter's 9.1)
                                    ((133, 128, 138, 134), 9555), ((130, 128, 128, 130), 7511),
                                    ((140, 140, 140, 140), 9979), ((128, 123, 138, 134), None),
                                    ((141, 128, 138, 134), None),
                                    ((129, 127, 136, 136), 6437), ((130, 127, 135, 136), 7427)):
            self.assertEqual(t.cylconfig((c1, c3, c4, c2)), n)
        self.assertIsNone(t.cylconfig((128, 138, 134)))
        # from release 11 the image's own four are 5555, whatever they are
        own = (131, 136, 134, 127)
        self.assertEqual((t.cylconfig(own, own), t.cylconfig((132, 136, 133, 127), own),
                          t.cylconfig(own), t.cylconfig((131, 141, 134, 127), own),
                          t.cylconfig((131, 140, 134, 127), own)),
                         (5555, 6554, 8435, None, 5595))
        # release 13's own and its trim's six steps: the digits add to 20
        # while the trim runs, and what is missing is how far past a digit
        own = (128, 137, 132, 131)                              # 128 / 131 / 137 / 132
        for (c1, c2, c3, c4), n in (((128, 131, 137, 132), 5555), ((132, 131, 133, 132), 9515),
                                    ((133, 131, 132, 132), 9515), ((134, 131, 131, 132), 9515),
                                    ((134, 128, 134, 132), 9225), ((126, 125, 140, 137), 3189)):
            self.assertEqual(t.cylconfig((c1, c3, c4, c2), own), n)
            self.assertEqual(t.display_unclipped((c1, c3, c4, c2), own),
                             max(abs(c1 - 128), abs(c2 - 131), abs(c3 - 137), abs(c4 - 132)) <= 4)
        # of the fours the ECU takes, 124 to 140 each: a number each, and
        # one of its own for each of those within four steps of B
        fours = list(itertools.product(range(124, 141), repeat=4))
        codes = [t.cylconfig(f) for f in fours]
        exact = [n for f, n in zip(fours, codes) if t.display_unclipped(f)]
        self.assertEqual((sum(n is not None for n in codes), len(set(codes)),
                          len(exact), len(set(exact))), (17 ** 4, 5103, 5103, 5103))

    def test_the_fours_a_display_number_can_stand_for(self):
        """The audit's K01.1: with release 13's six steps a number with a
        1 and a 9 in it is several fours'."""
        own = (128, 137, 132, 131)                              # 128 / 131 / 137 / 132
        fours = lambda n, reach=6: t.display_fours(n, own, reach)   # noqa: E731
        self.assertEqual(fours(5555), [own])
        # one byte past its digit: the digits' sum tells it (the display of 27/12)
        self.assertEqual(fours(8158), [(131, 137, 135, 125)])  # 131 / 125 / 137 / 135
        # a 1 and a 9: further out by the same step reads the same
        self.assertEqual(fours(9515), [(132, 133, 132, 131), (133, 132, 132, 131),
                                       (134, 131, 132, 131)])
        self.assertEqual(len(fours(9911)), 19)
        self.assertEqual(len(fours(9119)), 19)
        # no four of the trim's: the digits do not add up
        self.assertEqual(fours(9555), [])
        self.assertEqual(fours(505), [])
        # all of them: 1,045 fours, 798 numbers, 397 fours sharing one
        legal = [f for f in itertools.product(range(124, 141), repeat=4)
                 if t.trim_near(f, own, 6)]
        numbers = collections.Counter(t.cylconfig(f, own) for f in legal)
        self.assertEqual((len(legal), len(numbers), max(numbers.values()),
                          sum(n for n in numbers.values() if n > 1)), (1045, 798, 19, 397))
        for f in legal[::7]:
            self.assertIn(f, fours(t.cylconfig(f, own)))
            self.assertEqual(len(fours(t.cylconfig(f, own))), numbers[t.cylconfig(f, own)])
        # to a reach of four every number is one four's (releases 6 to 12)
        own12 = (131, 136, 134, 127)
        legal = [f for f in itertools.product(range(124, 141), repeat=4)
                 if t.trim_near(f, own12, 4)]
        self.assertEqual(len({t.cylconfig(f, own12) for f in legal}), len(legal))
        self.assertTrue(all(t.display_fours(t.cylconfig(f, own12), own12, 4) == [f]
                            for f in legal[::5]))

    def test_unclipped_is_not_the_same_as_named_by_the_number(self):
        """The audit's A021.2: the two questions part on 308 of the 1,045."""
        own = (128, 137, 132, 131)
        self.assertEqual((m59img.own_idle(13), t.trim_rule(13).reach), (own, 6))
        four = lambda n: t.display_four(n, own, 6)          # noqa: E731
        # clipped, and one four's alone: 27/12's photograph
        self.assertEqual(four(8158), (131, 137, 135, 125))
        self.assertFalse(t.display_unclipped(four(8158), own))
        # one of 9515's three is unclipped; the number names none of them
        self.assertIsNone(four(9515))
        self.assertEqual([t.display_unclipped(f, own) for f in t.display_fours(9515, own, 6)],
                         [True, False, False])
        # digits adding to 19, and two fours all the same
        self.assertEqual(t.display_fours(1918, own, 6), [(124, 132, 135, 137), (124, 133, 135, 136)])
        self.assertIsNone(four(1918))
        self.assertIsNone(four(9555))                          # no four of the trim's
        counts, sums = collections.Counter(), collections.Counter()
        groups = collections.defaultdict(list)
        for f in itertools.product(range(124, 141), repeat=4):
            if t.trim_near(f, own, 6):
                groups[t.cylconfig(f, own)].append(f)
        for n, fours in groups.items():
            named = four(n)
            self.assertEqual(named, fours[0] if len(fours) == 1 else None)
            counts.update((named is not None, t.display_unclipped(f, own)) for f in fours)
            if named is None:
                sums[sum(map(int, str(n)))] += 1
        self.assertEqual(counts, {(True, True): 392, (True, False): 256,
                                  (False, True): 52, (False, False): 345})
        self.assertEqual(sums, {19: 51, 20: 52, 21: 47})

    def test_the_kept_window_is_named_by_nothing_in_the_desk_image(self):
        with t.tel6():
            flash = t.place(second=True)
        named = t.window_named(flash, t.KAM)
        own = [h for h in named
               if t.SEL <= int(h.split()[0], 16) < t.SEL + len(m59img.TEL6_SEL)]
        self.assertTrue(own)
        self.assertEqual(named, own)          # only bank 8's own code names it

    def test_the_readme_lists_its_lines(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        for ln in t.listing_tel6(full=False).splitlines():
            if ln and ln != "...":
                self.assertIn(ln, text)
        self.assertIn("cyl2860-adv8-swing6-throttle-gate-wot4-tel6", text)


class Tel7(unittest.TestCase):
    """`...-tel7`: `...-tel6` and the front probe at every conversion on
    0x6B3 (README, *The front probe at every conversion*).
    `checks_tel7()` runs the ring on the interpreter."""

    def test_the_code_is_what_m59img_writes(self):
        with t.tel6():
            six = t.place(second=True)
            run = t.run_hook(t.build_sel()[0])
        with t.tel7():
            a, ring = t.build_ring()
            self.assertEqual(ring, m59img.TEL7_RING)
            self.assertEqual(t.run_hook(), m59img.TEL7_HOOK)
            flash = t.place(second=True)
        self.assertEqual(t.RING, m59img.TEL7_RING_AT)
        self.assertEqual(run, m59img.TEL6_HOOK)
        # the image: `...-tel6`'s and the ring, the jump's two bytes turned
        differ = [i for i in range(len(flash)) if flash[i] != six[i]]
        (hook, (_, new)), = m59img.TEL7_HOOK.items()
        self.assertEqual(differ, [hook + 1, hook + 2]
                         + list(range(t.RING, t.RING + len(ring))))
        self.assertEqual(flash[hook:hook + 3], new)
        self.assertTrue(all(six[i] == 0xFF for i in range(t.RING, t.RING + len(ring))))
        self.assertTrue(all(flash[i] == v for i, (_, v) in m59img.TELEMETRY7_CODE.items()
                            if not (m59img.FUELSEL_WRAP_AT <= i < m59img.FUELSEL_WRAP_AT + 0x200
                                    or m59img.FUELSEL_CALL_AT <= i < m59img.FUELSEL_CALL_AT + 3)))
        self.assertLessEqual(t.RING + len(ring), 0x24000)
        self.assertGreaterEqual(t.RING, t.SEL + len(m59img.TEL6_SEL))

    def test_the_switch_is_put_back(self):
        before = (t.run_hook(t.build_sel()[0]), t._TEL6, t._TEL7)
        with t.tel7():
            self.assertTrue(t._TEL4 and t._TEL6 and t._TEL7 and not t._TEL5)
        with self.assertRaises(RuntimeError):
            with t.tel7():
                raise RuntimeError
        self.assertEqual((t.run_hook(t.build_sel()[0]), t._TEL6, t._TEL7), before)
        self.assertFalse(t._TEL7)

    def test_every_check_passes_on_its_own(self):
        checks = t.checks_tel7()
        self.assertGreaterEqual(len(checks), 6)
        for what, ok in checks:
            self.assertTrue(ok, what)

    def test_the_frame_is_its_own_and_reads_back(self):
        self.assertEqual(t.CAN_ID4, 0x6B3)
        self.assertNotIn(t.CAN_ID4, (t.CAN_ID, t.CAN_ID2, t.CAN_ID3, t.CLEAR_ID))
        self.assertNotIn(t.CAN_ID4, range(0x600, 0x608))
        data = t.encode_probe(0x106, (10, 20, 30, 40, 50, 60), 29, 3)
        self.assertEqual(data, bytes((6, 10, 20, 30, 40, 50, 60, 29 << 2 | 3)))
        self.assertEqual(t.decode_probe(data), (6, (10, 20, 30, 40, 50, 60), 29, 3))
        with self.assertRaises(ValueError):
            t.decode_probe(bytes(7))
        with self.assertRaises(ValueError):
            t.encode_probe(0, (1, 2, 3), 0, 0)
        with self.assertRaises(ValueError):
            t.encode_probe(0, (1,) * 6, 0, 4)

    def test_the_probes_age_by_the_scans_place(self):
        # the place is the entry converted next: right behind the probe's
        # own entry the byte is fresh, just before the next nine runs old
        lo, hi = t.SCAN_TABLE
        self.assertEqual((hi - lo) // 4, 30)
        self.assertEqual(t.SCAN_PROBE, (1, 11, 21))
        for entry in t.SCAN_PROBE:
            self.assertEqual(t.probe_age(entry + 1), 0)
            self.assertEqual(t.probe_age(entry), 9)
        self.assertEqual(sorted({t.probe_age(p) for p in range(30)}), list(range(10)))
        self.assertEqual(t.probe_age(0), 8)       # 29 was the last of entry 21's ten

    def test_the_readme_lists_its_lines(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        for ln in t.listing_tel7().splitlines():
            if ln:
                self.assertIn(ln, text)
        self.assertIn("cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7", text)


class Tel8(unittest.TestCase):
    """`...-tel8`: `...-tel7` and the idle's four bytes trimmed by the
    ECU (README, *The idle's bytes trimmed by the ECU*).
    `checks_all_tel8()` runs `...-tel6`'s and `...-tel7`'s checks on its
    code and its own, the trim on the interpreter against `Trim8`."""

    NAME = "cylb-adv8-swing6-throttle-gate-wot4-air-tel8"

    def test_the_code_is_what_m59img_writes(self):
        with t.tel7():
            seven = t.place(second=True)
        with t.tel8():
            a, sel = t.build_sel()
            ring = t.build_ring(a.labels["run"])[1]
            trim = t.build_trim(a)[1]
            self.assertEqual(t.build_wrap()[1], m59img.FUELSEL8_WRAP)
            self.assertEqual(sel, m59img.TEL8_SEL)
            self.assertEqual(ring, m59img.TEL8_RING)
            self.assertEqual(trim, m59img.TEL8_TRIM)
            self.assertEqual(t.run_hook(a), m59img.TEL7_HOOK)
            flash = t.place(second=True)
        self.assertEqual((t.TRIM, t.TRIM_DATA), (m59img.TEL8_TRIM_AT, m59img.TEL8_DATA_AT))
        self.assertEqual(len(m59img.FUELSEL8_WRAP), len(m59img.FUELSEL6_WRAP))
        self.assertEqual(set(m59img.TELEMETRY8_CODE) - set(m59img.TELEMETRY7_CODE),
                         set(range(t.SEL + len(m59img.TEL6_SEL), t.SEL + len(sel)))
                         | set(range(t.TRIM, t.TRIM + len(trim))))
        # the desk's image: every byte of the recipe's code but the wrapper
        # and its call, which the factor's patch places
        self.assertTrue(all(flash[i] == v for i, (_, v) in m59img.TELEMETRY8_CODE.items()
                            if not (m59img.FUELSEL_WRAP_AT <= i < m59img.FUELSEL_WRAP_AT + 0x200
                                    or m59img.FUELSEL_CALL_AT <= i < m59img.FUELSEL_CALL_AT + 3)))
        # from `...-tel7`'s: bank 8's part, the ring's last jump, the trim
        # and its three limits -- bank 5's part and the trampoline as they were
        differ = {i for i in range(len(flash)) if flash[i] != seven[i]}
        self.assertLessEqual(differ, set(range(t.SEL, t.SEL + len(sel)))
                             | {t.RING + len(ring) - 2}
                             | set(range(t.TRIM, t.TRIM + len(trim)))
                             | set(range(t.TRIM_DATA, t.TRIM_DATA + 3)))
        self.assertEqual(flash[t.TRIM_DATA:t.TRIM_DATA + 3], t.DESK_TRIM)
        # the parts lie apart, inside bank 8, the limits under the trampoline
        self.assertLessEqual(t.SEL + len(sel), t.RING)
        self.assertLessEqual(t.RING + len(ring), t.TRIM)
        self.assertLessEqual(t.TRIM + len(trim), 0x24000)
        self.assertLessEqual(t.TRIM_DATA + 3, t.TRAMP)
        self.assertEqual(t.TRIM_DATA, t.TEL6_DATA + 3)

    def test_the_switch_is_put_back(self):
        before = (t.build_wrap()[1], t.build_sel()[1], t._TEL6, t._TEL7, t._TEL8,
                  t.SEMANTICS)
        with t.tel8():
            self.assertTrue(t._TEL4 and t._TEL6 and t._TEL7 and t._TEL8 and not t._TEL5)
            self.assertEqual(t.SEMANTICS, 2)
        with t.tel8(ring=False):
            self.assertTrue(t._TEL8 and not t._TEL7)
        with self.assertRaises(RuntimeError):
            with t.tel8():
                raise RuntimeError
        self.assertEqual((t.build_wrap()[1], t.build_sel()[1], t._TEL6, t._TEL7, t._TEL8,
                          t.SEMANTICS), before)
        self.assertEqual(t.SEMANTICS, 1)
        self.assertFalse(t._TEL8)
        with t.tel7():
            self.assertEqual(t.build_sel()[1], m59img.TEL6_SEL)

    def test_every_check_passes_on_its_own(self):
        checks = t.checks_all_tel8()
        self.assertGreaterEqual(len(checks), 60)
        for what, ok in checks:
            self.assertTrue(ok, what)

    def test_a_record_means_another_thing(self):
        # the same maps under `...-tel7` and `...-tel8`: the compatibility
        # differs, so neither reads the other's record as its own
        rows = bytes(range(t.ROWS_SIZE))
        maps = [[128] * 48] * 4
        seven = t.compat_of(rows, maps)
        with t.tel8():
            self.assertNotEqual(t.compat_of(rows, maps), seven)
        self.assertEqual(t.compat_of(rows, maps), seven)

    def test_the_limits_are_three_bytes_of_data(self):
        self.assertEqual(t.trim_data(), t.DESK_TRIM)
        self.assertEqual(t.trim_data(0, 1200, None), bytes((0, 30, 0)))
        self.assertEqual(t.trim_limits(t.DESK_TRIM), (0.0, 1200, None))
        # under 20 km/h: 15 units of 1.28
        self.assertEqual(t.trim_data(20, 1200, None), bytes((15, 30, 0)))
        self.assertEqual(t.trim_limits(bytes((15, 30, 0)))[0], 19.2)
        self.assertEqual(t.trim_data(0, 900, 80.25), bytes((0, 22, 171)))
        self.assertEqual(t.trim_limits(bytes((0, 22, 171))), (0.0, 880, 80.25))
        for bad in ((-1, 1200, None), (400, 1200, None), (0, 0, None),
                    (0, 1480, None), (0, 1200, -60), (0, 1200, 200)):
            with self.assertRaises(ValueError):
                t.trim_data(*bad)

    def test_one_evaluations_count(self):
        self.assertEqual(t.trim_count(0), 128)
        self.assertEqual(t.trim_count(16), 129)
        self.assertEqual(t.trim_count(0xFFF0), 127)
        self.assertEqual(t.trim_count(0x7FFF), 255)          # +128 units: held to 8
        self.assertEqual(t.trim_count(0x8000), 1)
        self.assertEqual(t.trim_count(8 * 256), 255)
        self.assertEqual(t.trim_count(-8 * 256 & 0xFFFF), 1)
        # a window of 256 never wraps a sum's word
        self.assertLess(256 * 255, 0x10000)
        # the dead band: 0.3 units of the mean, in the sums' unit
        self.assertEqual(t.TRIM_DEAD, round(0.3 * 16 * 256))

    def test_the_rule(self):
        own = (128, 138, 134, 128)
        level = [256 * 128] * 4
        self.assertIsNone(t.trim_move(level, own, own))
        rough = list(level)
        rough[1] += t.TRIM_DEAD
        self.assertEqual(t.trim_move(rough, own, own), (1, 0))
        rough[1] -= 1
        self.assertIsNone(t.trim_move(rough, own, own))
        # of equals the first in the firing order, either way
        two = [level[0], level[0] + 2000, level[0] + 2000, level[0]]
        self.assertEqual(t.trim_move(two, own, own), (1, 0))
        # the reach, and the range
        far = [level[0], level[0] + 5000, level[0], level[0] - 5000]
        self.assertEqual(t.trim_move(far, own, own), (1, 3))
        self.assertIsNone(t.trim_move(far, (128, 138 + t.TRIM_REACH, 134, 128), own))
        self.assertIsNone(t.trim_move(far, (128, 138, 134, 128 - t.TRIM_REACH), own))
        self.assertIsNone(t.trim_move(far, (128, t.FUEL_HIGH, 134, 128),
                                      (128, t.FUEL_HIGH - 1, 134, 128)))
        self.assertIsNone(t.trim_move(far, (128, 138, 134, t.FUEL_LOW),
                                      (128, 138, 134, t.FUEL_LOW + 1)))

    def test_the_step_of_two(self):
        # release 11's: two steps from 0.9 of a unit on, one where two do not fit
        self.assertEqual(t.TRIM_DOUBLE, math.ceil(0.9 * 16 * 256))
        own = (131, 136, 134, 127)
        level = [256 * 128] * 4
        for apart, n in ((t.TRIM_DEAD, 1), (t.TRIM_DOUBLE - 1, 1), (t.TRIM_DOUBLE, 2), (9000, 2)):
            sums = [level[0], level[0] + apart, level[0], level[0]]
            self.assertEqual(t.trim_steps(sums, own, own, t.TRIM_DOUBLE), (1, 0, n), apart)
            self.assertEqual(t.trim_steps(sums, own, own), (1, 0, 1), apart)
        self.assertIsNone(t.trim_steps(level, own, own, t.TRIM_DOUBLE))
        far = [level[0], level[0] + 5000, level[0], level[0] - 5000]
        for four, n in (((131, 139, 134, 124), None),          # 140, but 2's at its lowest
                        ((131, 138, 134, 125), 1), ((131, 137, 134, 126), 2),
                        ((131, 136, 134, 127), 2)):
            got = t.trim_steps(far, four, own, t.TRIM_DOUBLE)
            self.assertEqual(got, n and (1, 3, n), four)
        # what the object does by itself is what the code around it is
        self.assertIsNone(t.Trim8(own).double)
        with t.tel9():
            self.assertEqual(t.Trim8(own).double, t.TRIM_DOUBLE)

    def test_the_rule_of_release_13(self):
        """A window of 64 evaluations, the dead band 0.5 of a unit, two
        steps from 0.9 and three from 1.3, the reach 6 -- the last code's
        (`...-tel9`'s version 4); the releases before keep theirs."""
        r = t.RULE_13
        self.assertEqual(r, t.TrimRule(64, 2048, (3687, 5325), 6))
        self.assertEqual([round(v / t.TARGET_UNIT, 2) for v in (r.dead, *r.far)], [0.5, 0.9, 1.3])
        self.assertEqual([t.trim_rule(n) for n in (6, 10, 11, 12, 13, 14)],
                         [t.RULE_8, t.RULE_8, t.RULE_11, t.RULE_11, r, r])
        self.assertEqual(t.trim_rule(), t.RULE_8)
        with t.tel9():
            self.assertEqual(t.trim_rule(), r)
            self.assertEqual(t.Trim8((131, 136, 134, 127)).rule, r)
        # an evaluation counts four times as much in a quarter of the window:
        # a window's sum is the same figure for the same mean roughness
        # (and it is read four times as finely, in 64ths of a unit for 16ths)
        for word in (0, 16, 0xFFF0, 0x7FFF, 0x8000, 8 * 256, -8 * 256 & 0xFFFF, 304, 0xFE00):
            self.assertEqual(t.trim_count(word, r), 4 * t.trim_count(word, t.RULE_8), word)
        self.assertEqual([t.trim_count(w, r) for w in (300, 303, 304, 0xFFFF)], [587, 587, 588, 511])
        self.assertEqual(t.trim_count(0, r) * r.window, t.trim_count(0) * t.RULE_8.window)
        self.assertLess(r.window * t.trim_count(0x7FFF, r), 0x10000)
        own = (128, 131, 137, 132)
        level = [256 * 128] * 4
        for apart, n in ((r.dead - 1, None), (r.dead, 1), (r.far[0] - 1, 1), (r.far[0], 2),
                         (r.far[1] - 1, 2), (r.far[1], 3), (12000, 3)):
            sums = [level[0], level[0] + apart, level[0], level[0]]
            self.assertEqual(t.trim_steps(sums, own, own, rule=r), n and (1, 0, n), apart)
        # the most steps that stand: the reach is six, a request's range 124 to 140
        far = [level[0], level[0] + 6000, level[0], level[0] - 6000]
        for four, n in (((128, 131, 137, 132), 3), ((128, 134, 137, 129), 3),
                        ((128, 135, 137, 128), 2), ((128, 136, 137, 127), 1),
                        ((128, 137, 137, 126), None)):
            self.assertEqual(t.trim_steps(far, four, own, rule=r), n and (1, 3, n), four)
        self.assertTrue(t.trim_near((128, 137, 137, 126), own, r.reach))
        self.assertFalse(t.trim_near((128, 137, 137, 126), own))            # four, to release 12
        self.assertFalse(t.trim_near((128, 138, 137, 125), own, r.reach))
        # 3 stands at 137 of 140: three steps up and no more, whatever the reach
        up = [level[0] - 6000, level[0], level[0] + 6000, level[0]]
        self.assertEqual(t.trim_steps(up, own, own, rule=r), (2, 0, 3))
        self.assertIsNone(t.trim_steps(up, (125, 131, 140, 132), own, rule=r))

    def test_the_four_stand_near_the_images(self):
        # the audit's A016.2: what the trim may write and what the boot
        # takes from a record of the ECU's own four -- all four held, not
        # only the two that move
        own = (128, 138, 134, 128)
        self.assertTrue(t.trim_near(own, own))
        self.assertTrue(t.trim_near((128, 140, 132, 128), own))
        self.assertTrue(t.trim_near((124, 140, 136, 128), own))
        for bad in ((128, 141, 131, 128),            # past a request's range
                    (123, 140, 137, 128),
                    (133, 138, 134, 123),            # past the reach, the total kept
                    (128, 139, 134, 128),            # the total moved
                    (128, 131, 133, 128),            # the review's four: bit 3 of 139
                    (128, 138, 134)):
            self.assertFalse(t.trim_near(bad, own), bad)
        # the rule refuses a step from four that are not near already: a
        # byte the step does not touch, off its place
        far = [256 * 128, 256 * 128 + 5000, 256 * 128, 256 * 128 - 5000]
        self.assertEqual(t.trim_move(far, own, own), (1, 3))
        self.assertIsNone(t.trim_move(far, (136, 138, 134, 120), own))
        self.assertIsNone(t.trim_move(far, (128, 138, 135, 128), own))

    def test_a_record_of_the_ecus_own_four_is_judged_by_the_images(self):
        own = (128, 138, 134, 128)
        with t.tel8():
            compat = b"\x12\x34"

            def window(kind, four, work=b""):
                w = bytearray(t.KAM[1] - t.KAM[0])
                r = bytearray(t.RECORD)
                r[0], r[1:3], r[t.R_GEN], r[t.R_KIND] = t.MAGIC, compat, 1, kind
                r[t.R_FOUR:t.R_FOUR + 4] = bytes(four)
                r[t.R_CRC] = t.crc8(bytes(r[:t.R_CRC]))
                w[:t.RECORD] = r
                w[t.WORK[0] - t.KAM[0]:t.WORK[0] - t.KAM[0] + len(work)] = work
                return bytes(w)

            with self.assertRaises(ValueError):
                t.evaluate6(window(t.KIND_RESTORE, own), compat)
            near = (128, 140, 132, 128)
            self.assertEqual(t.evaluate6(window(t.KIND_RESTORE, near), compat, own)[:2],
                             (t.SRC_IMAGE, near))
            # a whole record -- its sum right -- whose four are not the trim's
            for bad in ((128, 131, 133, 128), (133, 138, 134, 123), (128, 141, 131, 128)):
                self.assertEqual(t.evaluate6(window(t.KIND_RESTORE, bad), compat, own)[:2],
                                 (t.SRC_FALLBACK, None), bad)
            # a SAVE keeps a request's limits: the owner's four, any set
            self.assertEqual(t.evaluate6(window(t.KIND_SAVE, (128, 131, 133, 128)),
                                         compat, own)[:2],
                             (t.SRC_SAVED, (128, 131, 133, 128)))
            # the working cells are no part of the window's noughts ...
            full = bytes(range(1, 1 + t.WORK[1] - t.WORK[0]))
            self.assertEqual(t.evaluate6(window(t.KIND_RESTORE, near, full), compat, own)[:2],
                             (t.SRC_IMAGE, near))
            # ... and the byte after them is
            self.assertTrue(t.evaluate6(window(t.KIND_RESTORE, near, full + b"\x01"),
                                        compat, own)[3])
        # `...-tel6`'s reading is as it was: the cells are foreign there
        self.assertTrue(t.evaluate6(window(t.KIND_RESTORE, (0, 0, 0, 0), b"\x01"), compat)[3])

    def test_the_working_cells_are_aligned_kept_ram(self):
        # the audit's A016.1 and A016.3: the sums' four words at even
        # addresses, every cell in the kept window, behind the records and
        # their mark, none in the CAN controller
        self.assertEqual(t.T_SUMS % 2, 0)
        self.assertEqual((t.T_SUMS, t.T_N, t.T_LAST, t.T_SETTLE),
                         (0xC770, 0xC778, 0xC779, 0xC77A))
        self.assertLess(max(t.SLOTS) + t.RECORD, t.WORK[0])
        self.assertLess(t.MARK, t.WORK[0])
        self.assertLessEqual(t.WORK[1], t.KAM[1])
        self.assertEqual(t.WORK[1], t.T_SETTLE + 1)

    def test_no_word_at_an_odd_address(self):
        with t.tel8():
            img = t.place(second=True)
            hi = t.TRIM + len(t.build_trim(t.build_sel()[0])[1])
        ops = t.word_ops(img, t.SEL, hi)
        self.assertGreater(len(ops), 20)
        self.assertEqual(t.odd_words(img, t.SEL, hi), [])
        # the scan sees one when there is one: release 4's first, as the
        # review lists it (LD F0, E8F7[00])
        code = bytes.fromhex("A301F7E8F0")
        self.assertEqual([w[1] for w in t.odd_words(code + bytes(8), 0, len(code))], [0xE8F7])

    def test_the_two_routines_are_where_bank_8s_part_calls_them(self):
        with t.tel8():
            a = t.build_sel()[0]
            tr = t.build_trim(a)[0]
            self.assertEqual(t.trim_entries(),
                             {k: tr.labels[k] for k in ("near", "sound", "fault")})
            # `fault` is `sound` past its test of the CRC (the audit's
            # A017.1: `run` makes the fault's state of an object lost whose
            # data are no format 6 status), and `run` calls the two
            at = a.labels["run"] - a.labels["sel"]
            to = a.labels["r_valid"] - a.labels["sel"]
            calls = [to_ for off, text, to_ in a.lines
                     if at <= off < to and text.startswith("LCALL")]
            self.assertEqual(calls, [tr.labels["fault"], tr.labels["sound"]])
            self.assertGreater(tr.labels["fault"], tr.labels["sound"])

    def test_the_trim_in_python(self):
        own = (128, 138, 134, 128)
        tr = t.Trim8(own)
        words = (0, 256, 0, 0xFF00)                  # 3 a unit rough, 2 a unit smooth
        moves = [tr.evaluation(words) for _ in range(t.TRIM_SETTLE + 256)]
        self.assertEqual([m for m in moves if m], [(1, 3)])
        self.assertIsNotNone(moves[-1])
        self.assertEqual(tr.four, [128, 139, 134, 127])
        # the four's sum never moves
        self.assertEqual(sum(tr.four), sum(own))
        # an evaluation the limits leave out: nothing summed, settling anew
        n = tr.n
        self.assertIsNone(tr.evaluation(words, speed=1))
        self.assertEqual((tr.n, tr.settle), (n, 0))
        for cells in (dict(loop=False), dict(band=False), dict(counting=False),
                      dict(rpm=31), dict(speed=1)):
            self.assertFalse(tr.holds(**cells), cells)
        self.assertTrue(tr.holds(rpm=30, speed=0, coolant=0))
        # with a speed allowed, a crawl is summed
        self.assertTrue(t.Trim8(own, limits=t.trim_data(20)).holds(speed=15))
        self.assertFalse(t.Trim8(own, limits=t.trim_data(20)).holds(speed=16))
        # the range ends it before the reach: from set B's 138 cylinder 3
        # has two steps to the highest byte a request may name
        tr = t.Trim8(own)
        for _ in range(8 * (t.TRIM_SETTLE + 256)):
            tr.evaluation(words)
        self.assertEqual(tr.four, [128, t.FUEL_HIGH, 134, 126])
        # the reach: four steps and no further
        own = (128, 132, 134, 130)
        tr = t.Trim8(own)
        for _ in range(8 * (t.TRIM_SETTLE + 256)):
            tr.evaluation(words)
        self.assertEqual(tr.four, [128, 132 + t.TRIM_REACH, 134, 130 - t.TRIM_REACH])

    def test_the_recipe_is_its_code(self):
        rec = m59img.RECIPES[self.NAME]
        self.assertEqual((rec["fuelsave"], rec["probe"], rec["trim"]), (6, True, (0, 1200, None)))
        self.assertTrue(all(rec["code"][a] == v for a, v in m59img.TELEMETRY8_CODE.items()))
        # set B at the idle's rows, the rest `...-air-tel7`'s maps
        seven = m59img.RECIPES["cyl2860-adv8-swing6-throttle-gate-wot4-air-tel7"]
        for c, b in zip(m59img.CYL_ORDER, (128, 138, 134, 128)):
            self.assertEqual(set(rec["cylfuel"][c][0] + rec["cylfuel"][c][1]), {b})
            self.assertEqual(rec["cylfuel"][c][2:], seven["cylfuel"][c][2:])
        self.assertIsNone(seven.get("trim"))

    def test_release_6_is_the_trim_without_a_target(self):
        # the image in the car stays its recipe's, byte for byte: the
        # target is another recipe's and another code's
        rec = m59img.RECIPES[self.NAME]
        self.assertIsNone(rec.get("target"))
        at, plain, _ = m59img.TEL8_GOAL_CALL
        self.assertEqual(rec["code"][at], (0xFF, plain))
        self.assertFalse(any(a in rec["code"] for a in range(
            m59img.TEL8_GOAL_AT, m59img.TEL8_GOAL_AT + len(m59img.TEL8_GOAL))))

    def test_the_readme_lists_its_lines(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        for ln in t.listing_tel8(full=False).splitlines():
            if ln:
                self.assertIn(ln, text)
        self.assertIn(self.NAME, text)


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
        # the second frame's
        a.ldb_idx(0xF0, 0xC130, 0xF6)
        a.ldbze(0xF6, 0xF0)
        a.sub_imm(0xF6, 0xC12E)
        a.add_imm(0xF6, 5)
        a.cmp_imm(0xF6, 0x01E0)
        a.cmpb(0xF0, 0xF6)
        a.mulub_imm(0xF6, 0xF0, 5)
        a.shl(0xF6, 4)
        a.shrb(0xF1, 1)
        a.incb(0xF0)
        a.clrb(0xF0)
        a.dec(0xF6)
        # `...-tel5`'s
        a.ldb(0x1D, 0xF1)
        a.ldb_short(0xF7, 0x1A, 0xF6)
        a.ldb_short(0xF7, -4, 0xF6)
        a.ld_idx(0xF6, 0xBE00, 0xF6)
        a.addb_mem(0xF1, 0xE8D9)
        a.mulu(0x1C, 0xE4)
        a.divu(0x1C, 0xE6)
        a.neg(0x1C)
        a.sub3(0x1C, 0xE2, 0x1E)
        a.ret()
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

    def test_a_word_is_loaded_and_stored_as_the_ecus_own_clearing_does(self):
        # the generic reader's two at 0x15367: A1 2E C1 F0, C3 01 0E C3 F0
        a = Asm(0xF000)
        a.ld_imm(0xF0, 0xC12E)
        a.st_mem(0xF0, 0xC30E)
        self.assertEqual(a.finish(), bytes.fromhex("A12EC1F0" "C3010EC3F0"))
        cpu = self.run_code(a)
        self.assertEqual(cpu.writes, [(0xC30E, 0x2E), (0xC30F, 0xC1)])
        self.assertEqual(cpu.rw(0xF0), 0xC12E)

    def test_a_word_at_an_odd_address_is_refused(self):
        # the audit's A016.1: the processor's manual promises nothing of a
        # word at an odd address, so neither the assembler writes one nor
        # the interpreter runs one
        for op in (lambda a: a.ld_mem(0xF0, 0xE8F7), lambda a: a.st_mem(0xF0, 0xE8F7),
                   lambda a: a.ld_idx(0xF0, 0x00, 0xE8F7)):
            with self.assertRaises(ValueError):
                op(Asm(0xF000))
        a = Asm(0xF000)
        a.ld_mem(0xF0, 0xE8F6)
        a.st_mem(0xF0, 0xC770)
        a.finish()
        # code that was not assembled here: the interpreter stops on it
        for raw in ("A301F7E8F0", "C301F7E8F0"):
            code = bytearray(0x10000)
            code[0xF000:0xF005] = bytes.fromhex(raw)
            with self.assertRaises(OddWord):
                Cpu(bytearray(0x10000), code).run(0xF000, {0xF005})

    def test_a_long_shifts_right_as_one_number(self):
        # the load cap's scaling, SHRL F0,#7 (0C 07 F0), run on its bytes
        code = bytearray(0x10000)
        code[0xF000:0xF003] = bytes.fromhex("0C07F0")
        cpu = Cpu(bytearray(0x10000), code)
        cpu.ww(0xF0, 0x3456)
        cpu.ww(0xF2, 0x0012)
        cpu.run(0xF000, {0xF003})
        self.assertEqual(cpu.rw(0xF0) | cpu.rw(0xF2) << 16, 0x123456 >> 7)
        self.assertTrue(cpu.c)                  # the last bit shifted out

    def test_a_call_is_assembled_by_its_distance(self):
        # the same reader's LCALL 032EF at 0x15370 (logical D370): EF 7C 5F
        a = Asm(0xD370)
        a.lcall(0x32EF)
        self.assertEqual(a.finish(), bytes.fromhex("EF7C5F"))
        self.assertEqual(m96dis.decode(b"\xff" * 0x15370 + a.finish(), 0x15370).text,
                         "LCALL 032EF")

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

    def test_the_second_frames_instructions(self):
        # a record's byte through a word register, the entry times five,
        # the lowest bit shifted out: 0x6A, kind 4 -> the entry's byte 2
        data = bytearray(0x10000)
        data[0xC12E + 0x20], data[0xC12F + 0x20] = 0x6A, 0x84
        for j in range(5):
            data[0x79EE + 5 * 0x6A + j] = 0xB0 + j
        a = Asm(0xF000)
        a.ldb_imm(0xF0, 2)
        a.ldbze(0xF6, 0xF0)
        a.shl(0xF6, 4)
        a.ldb_idx(0xF1, 0xC12F, 0xF6)
        a.ldb_idx(0xF0, 0xC12E, 0xF6)
        a.andb_imm(0xF1, 0x0F)
        a.mulub_imm(0xF6, 0xF0, 5)
        a.add_imm(0xF6, 5)
        a.label("kind")
        a.dec(0xF6)
        a.shrb(0xF1, 1)
        a.jnc("kind")
        a.ldb_idx(0xF0, 0x79EE, 0xF6)
        a.stb_mem(0xF0, 0xC100)
        cpu = self.run_code(a, data)
        self.assertEqual(cpu.writes, [(0xC100, 0xB2)])

    def test_higher_is_no_borrow_and_not_equal(self):
        for v, c_taken, h_taken, e_taken in ((0x01DF, False, False, False),
                                             (0x01E0, True, False, True),
                                             (0x01E1, True, True, False)):
            for jump, taken in (("jc", c_taken), ("jh", h_taken), ("je", e_taken)):
                a = Asm(0xF000)
                a.ldb_imm(0xF6, v & 0xFF)
                a.ldb_imm(0xF7, v >> 8)
                a.cmp_imm(0xF6, 0x01E0)
                getattr(a, jump)("over")
                a.stb_mem(0x02, 0xC100)
                a.label("over")
                cpu = self.run_code(a)
                self.assertEqual(cpu.writes == [], taken, (hex(v), jump))

    def test_a_part_steps_to_the_next_and_a_record_wraps_to_the_first(self):
        # ADD / CMPB / JNC / ANDB / INCB, then CLRB / ORB / ANDB / CMPB /
        # JNC as the fault page steps its b2: three parts, then the next
        # record, the first again behind the last
        for shown, n, want in ((0x00, 3, 0x40), (0x40, 3, 0x80), (0x80, 3, 0x01),
                               (0x82, 3, 0x00), (0xFF, 3, 0x00), (0x9D, 30, 0x00),
                               (0x5D, 30, 0x9D), (0x07, 1, 0x00), (0xBF, 3, 0x40)):
            a = Asm(0xF000)
            a.ldb_imm(0xF0, shown)
            a.ldb_imm(0xF1, 0xA5)            # what the word's high byte held
            a.ldb_imm(0xF6, n)
            a.add_imm(0xF0, 0x40)
            a.cmpb_imm(0xF0, 0xC0)
            a.jnc("part")
            a.andb_imm(0xF0, 0x3F)
            a.incb(0xF0)
            a.label("part")
            a.clrb(0xF1)
            a.orb(0xF1, 0xF0)
            a.andb_imm(0xF1, 0x3F)
            a.cmpb(0xF1, 0xF6)
            a.jnc("inside")
            a.clrb(0xF0)
            a.label("inside")
            a.stb_mem(0xF0, 0xC100)
            cpu = self.run_code(a)
            self.assertEqual(cpu.writes, [(0xC100, want)], (hex(shown), n))

    def test_a_records_place_with_the_parts_bits_off(self):
        # LDBZE / SHL / ANDB: b2 times sixteen, less the part's two bits
        for b2, want in ((0x00, 0), (0x41, 16), (0x9D, 29 * 16), (0x82, 32)):
            a = Asm(0xF000)
            a.ldb_imm(0xF0, b2)
            a.ldbze(0xF6, 0xF0)
            a.shl(0xF6, 4)
            a.andb_imm(0xF7, 0x03)
            a.stb_mem(0xF6, 0xC100)
            a.stb_mem(0xF7, 0xC101)
            cpu = self.run_code(a)
            self.assertEqual(cpu.writes, [(0xC100, want & 0xFF), (0xC101, want >> 8)])

    def test_an_unknown_opcode_stops_it(self):
        code = bytearray(0x10000)
        code[0xF000] = 0xFF
        cpu = Cpu(bytearray(0x10000), code)
        with self.assertRaises(NotImplementedError):
            cpu.run(0xF000, {0})


if __name__ == "__main__":
    unittest.main()


class Target(unittest.TestCase):
    """The trim with a target of each cylinder's own (README, *The trim's
    target*; the owner, 22/12/2026): `target()` turns one call of the
    trim to `t_goal`, 99 bytes behind it, which adds four words of the
    recipe to a window's sums. Release 8 is release 6 with it, release 7
    stands on release 8."""

    NAME = "cylb-adv8-swing6-throttle-gate-wot4-air-target-tel8"
    PLAIN = "cylb-adv8-swing6-throttle-gate-wot4-air-tel8"

    def test_the_code_is_what_m59img_writes(self):
        with t.tel8():
            a = t.build_sel()[0]
            plain = t.build_trim(a)[1]
            with t.target():
                sel = t.build_sel()[1]
                trim = t.build_trim(t.build_sel()[0])[1]
                flash = t.place(second=True)
        at, was, now = m59img.TEL8_GOAL_CALL
        self.assertEqual(sel, m59img.TEL8_SEL)
        self.assertEqual(plain, m59img.TEL8_TRIM)
        self.assertEqual(trim[len(plain):], m59img.TEL8_GOAL)
        self.assertEqual([i for i in range(len(plain)) if plain[i] != trim[i]],
                         [at - t.TRIM])
        self.assertEqual((plain[at - t.TRIM], trim[at - t.TRIM]), (was, now))
        self.assertEqual((t.TRIM + len(plain), t.TRIM_TARGET),
                         (m59img.TEL8_GOAL_AT, m59img.TEL8_TARGET_AT))
        self.assertEqual(set(m59img.TELEMETRY8T_CODE) - set(m59img.TELEMETRY8_CODE),
                         set(range(m59img.TEL8_GOAL_AT, m59img.TEL8_GOAL_AT + 99)))
        self.assertTrue(all(flash[i] == v for i, (_, v) in m59img.TELEMETRY8T_CODE.items()
                            if not (m59img.FUELSEL_WRAP_AT <= i < m59img.FUELSEL_WRAP_AT + 0x200
                                    or m59img.FUELSEL_CALL_AT <= i < m59img.FUELSEL_CALL_AT + 3)))
        self.assertEqual(flash[t.TRIM_TARGET:t.TRIM_TARGET + 8], t.DESK_TARGET)
        self.assertEqual(t.TRIM_TARGET + 8, t.TEL6_DATA)
        self.assertEqual(t.TRIM_TARGET % 2, 0)
        self.assertLessEqual(t.TRIM + len(trim), 0x24000)

    def test_the_switch_is_put_back(self):
        with t.tel8():
            plain = t.build_trim()[1]
            with t.target():
                self.assertTrue(t._TARGET)
                with t.target(False):
                    self.assertEqual(t.build_trim()[1], plain)
                self.assertNotEqual(t.build_trim()[1], plain)
            with self.assertRaises(RuntimeError):
                with t.target():
                    raise RuntimeError
            self.assertEqual(t.build_trim()[1], plain)
        self.assertFalse(t._TARGET)

    def test_every_check_passes_on_its_own(self):
        plain = t.checks_all_tel8()
        checks = t.checks_all_tel8(targets=True)
        own = t.checks_target()
        self.assertGreaterEqual(len(own), 7)
        self.assertEqual(len(checks), len(plain) + len(own))
        for what, ok in checks:
            self.assertTrue(ok, what)

    def test_the_targets_are_four_words_of_data(self):
        self.assertEqual(t.target_data(), bytes(8))
        self.assertEqual(t.FIRING, m59img.CYL_ORDER)
        data = t.target_data({1: -0.3, 3: -0.3})
        # the firing order 1, 3, 4, 2: the two fed more read 1,229 rougher
        self.assertEqual(data, bytes.fromhex("CD04CD0400000000"))
        self.assertEqual(t.target_starts(data), (1229, 1229, 0, 0))
        self.assertEqual(t.target_starts(data)[0], t.TRIM_DEAD)
        # only the differences count: 2 and 4 left rougher is the same
        self.assertEqual(t.target_data({2: 0.3, 4: 0.3}), data)
        self.assertEqual(t.target_starts(t.target_data({2: -0.5})), (0, 0, 0, 2048))
        units = t.target_units(data)
        self.assertEqual((units[2], units[4]), (0.0, 0.0))
        self.assertAlmostEqual(units[1], -0.3, places=3)
        self.assertAlmostEqual(units[3], -0.3, places=3)
        for bad in ({0: 0.1}, {5: 0.1}, {1: -0.6, 2: 0.5}):
            with self.assertRaises(ValueError):
                t.target_data(bad)
        with self.assertRaises(ValueError):
            t.target_starts(bytes(7))

    def test_the_rule_levels_to_the_targets(self):
        own = (128, 138, 134, 128)
        start = t.target_starts(t.target_data({1: -0.3, 3: -0.3}))

        def run(words, n=1):
            tr = t.Trim8(own, start=start)
            tr.settle = t.TRIM_SETTLE
            for _ in range(256 * n):
                tr.evaluation(words)
            return tr

        # a level engine: the first of the two fed more gains from the
        # first of the others, and the sums hold the targets
        tr = run((0, 0, 0, 0))
        self.assertEqual(tr.four, [129, 138, 133, 128])
        self.assertEqual(tr.sums, [128 * 256 + 1229, 128 * 256 + 1229, 128 * 256, 128 * 256])
        # 1 and 3 0.3 units under 2 and 4: at their targets, nothing moves
        low = -77 & 0xFFFF
        self.assertEqual(run((low, low, 0, 0), 4).four, list(own))
        # 0.6 under: now they are the smooth ones, and give
        low = -154 & 0xFFFF
        self.assertEqual(run((low, low, 0, 0)).four, [127, 138, 135, 128])
        # no target: the rule as it was
        plain = t.Trim8(own)
        plain.settle = t.TRIM_SETTLE
        for _ in range(256):
            plain.evaluation((0, 0, 0, 0))
        self.assertEqual(plain.four, list(own))
        # a sum is held at a word's top
        tr = t.Trim8(own, start=(4096, 0, 0, 0))
        tr.settle = t.TRIM_SETTLE
        for _ in range(256):
            tr.evaluation((0x7FFF, 0x7FFF, 0, 0))
        self.assertEqual(tr.sums[:2], [0xFFFF, 255 * 256])

    def test_the_readme_lists_its_lines(self):
        with open(os.path.join(HERE, "README.md"), encoding="utf-8") as f:
            text = f.read()
        for ln in t.listing_target().splitlines():
            if ln:
                self.assertIn(ln, text)
        self.assertIn(self.NAME, text)
        self.assertIn(f"{t.TRIM_TARGET:05X}", text)

    def test_the_recipes_are_their_code(self):
        rec, plain = m59img.RECIPES[self.NAME], m59img.RECIPES[self.PLAIN]
        self.assertEqual((rec["fuelsave"], rec["probe"], rec["trim"]), (8, True, (0, 1200, None)))
        self.assertEqual(rec["target"], {1: -0.3, 3: -0.3})
        self.assertTrue(all(rec["code"][a] == v for a, v in m59img.TELEMETRY8T_CODE.items()))
        self.assertEqual(rec["cylfuel"], plain["cylfuel"])
        differ = {a for a in set(rec["code"]) | set(plain["code"])
                  if rec["code"].get(a) != plain["code"].get(a)}
        self.assertEqual(differ, {m59img.TEL8_GOAL_CALL[0]}
                         | set(range(m59img.TEL8_GOAL_AT, m59img.TEL8_GOAL_AT + 99)))
        seven = m59img.RECIPES["cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-tel8"]
        self.assertEqual((seven["fuelsave"], seven["target"], seven["trim"]),
                         (7, rec["target"], rec["trim"]))
        self.assertEqual(seven["code"], rec["code"])
        self.assertEqual(seven["cylfuel"], rec["cylfuel"])
