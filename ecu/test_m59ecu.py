"""The board of m59ecu.py, piece by piece, on programs of a few bytes; the
whole images are `preflash.py`'s, which needs the owner's original."""
import random
import unittest

import m59ecu
from m96cpu import Fault, Reset

STORE = lambda a, v: bytes((0xB1, v, 0x1C, 0xC7, 0x01, a & 0xFF, a >> 8, 0x1C))  # noqa: E731
STORE_W = lambda a, v: (bytes((0xA1, v & 0xFF, v >> 8, 0x1C, 0xC3, 0x01,  # noqa: E731
                               a & 0xFF, a >> 8, 0x1C)))
STACK = bytes((0xA1, 0x00, 0x05, 0x18))         # LD SP,#0500
HERE = bytes((0x27, 0xFE))                      # SJMP to itself
EI = b"\xFB"


def ecu(code, vectors=(), at=(), **kw):
    img = bytearray(b"\xFF" * 0x40000)
    img[0x2080:0x2080 + len(code)] = code
    for a, b in at:
        img[a:a + len(b)] = b
    for a, v in vectors:
        img[a:a + 2] = v.to_bytes(2, "little")
    e = m59ecu.Ecu(img, company=False, **kw)
    e.power()
    return e


class Clock(unittest.TestCase):
    def test_timer1_counts_microseconds_and_says_when_it_turns_over(self):
        e = ecu(STORE(0x1F98, 0xC2) + HERE)
        e.run(0.05)
        self.assertAlmostEqual(e.timer(0), 50_000, delta=5)
        self.assertFalse(e.pend & 1 << 17)
        e.run(0.02)
        self.assertAlmostEqual(e.timer(0), 70_000 - 65_536, delta=5)
        self.assertTrue(e.pend & 1 << 17)

    def test_a_compare_comes_at_its_time_and_calls_its_interrupt(self):
        # EPA0 to compare, setting its pin, at 1,000; its interrupt counts in 30
        code = (STACK + STORE(0x1F98, 0xC2) + STORE_W(0x1F60, 0x60)
                + STORE_W(0x1F62, 1000) + b"\xB1\x10\x08" + EI + HERE)
        e = ecu(code, vectors=[(0x2008, 0x3000)], at=[(0x3000, b"\x07\x30\xF0")])
        e.run(0.0009)
        self.assertEqual(e.m[0x30], 0)
        e.run(0.0003)
        self.assertEqual((e.m[0x30], e.outputs[0][1:]), (1, (0, 1)))
        self.assertAlmostEqual(e.outputs[0][0], 0.001, delta=2e-5)
        e.run(0.2)
        self.assertEqual(e.m[0x30], 1, "once: the channel was not re-enabled")

    def test_a_capture_and_timer2_on_the_crank(self):
        code = STORE(0x1F98, 0xC2) + STORE(0x1F9C, 0xE8) + STORE_W(0x1F60, 0x11) + HERE
        e = ecu(code)
        e.run(0.001)
        e.crank(1000)
        e.run(0.06 - 1e-4)                          # one turn
        self.assertEqual(e.timer(1), 116)           # 58 teeth, both edges
        self.assertTrue(e.m[0x1F62] | e.m[0x1F63] << 8)
        e.crank(0)
        n = e.timer(1)
        e.run(0.05)
        self.assertLessEqual(e.timer(1) - n, 1)

    def test_the_watchdog_bites_unless_it_is_told(self):
        e = ecu(b"\xB1\x1E\x0A\xB1\xE1\x0A" + HERE)
        e.run(0.008)
        self.assertFalse(e.resets)
        e.run(0.001)
        self.assertEqual(e.resets[0][1], "the watchdog")


class Around(unittest.TestCase):
    def test_the_latch_changes_the_code_from_c000_and_not_the_data(self):
        e = ecu(STORE(0xE040, 5) + STORE(0xC123, 0x77) + bytes((0xE7,))
                + ((0xC000 - (0x2080 + 19)) & 0xFFFF).to_bytes(2, "little"),
                at=[(5 * 0x4000, HERE)])
        e.run(0.001)
        self.assertEqual((e.bank, e.cpu.pc, e.m[0xC123]), (5, 0xC000, 0x77))
        self.assertEqual(e.rb(0xE041), 5)

    def test_the_ram_is_kept_on_word_alone(self):
        e = ecu(STORE(0xC700, 0x5A) + HERE, ram=0xFF)
        e.run(0.001)
        kept = e.ram()
        e.power()
        self.assertEqual(e.m[0xC700], 0xFF)
        e.power(kept)
        self.assertEqual(e.m[0xC700], 0x5A)

    def test_a_read_or_a_write_where_nothing_stands_stops(self):
        for code in (STORE(0xF000, 1), STORE(0x3000, 1), b"\xB3\x01\x00\xF0\x1C"):
            with self.assertRaises(Fault):
                ecu(code + HERE).run(0.001)

    def test_the_converter(self):
        e = ecu(STORE(0x1FAF, 0xD0) + STORE(0x1FAC, 0x0B) + HERE, analog={3: 0x2A5})
        e.run(0.001)
        self.assertEqual(e.m[0x1FAB] << 2 | e.m[0x1FAA] >> 6, 0x2A5)
        self.assertEqual(e.m[0x1FAA] & 0x0F, 3)

    def test_an_empty_vector_stops(self):
        e = ecu(STACK + b"\xB1\x20\x08" + STORE(0x1FAC, 0x08) + EI + HERE)
        with self.assertRaises(Fault):
            e.run(0.001)


class Bus(unittest.TestCase):
    SET = ((0xE800, 0x00), (0xE896, 0x88), (0xE892, 0x6B0 >> 3), (0xE893, 0),
           (0xE890, 0x95), (0xE897, 0x11), (0xE891, 0xE6))

    def sender(self):
        return ecu(b"".join(STORE(a, v) for a, v in self.SET) + HERE)

    def test_a_frame_asked_for_goes_out_once_after_its_time(self):
        e = self.sender()
        e.run(0.0002)
        self.assertFalse(e.sent)
        self.assertEqual(e.can.r[0x91] >> 4 & 3, 2)
        e.run(0.01)
        self.assertEqual([(i, d[0], len(d)) for _, i, d in e.sent], [(0x6B0, 0x11, 8)])
        self.assertEqual(e.can.r[0x91] >> 4 & 3, 1)

    def test_control_bits_in_pairs(self):
        e = ecu(HERE)
        c = e.can
        c.write(0x90, 0x55)
        c.write(0x90, 0xBF)                         # MsgVal set, the rest left
        self.assertEqual(c.r[0x90], 0x95)
        c.write(0x90, 0x7F)                         # and cleared
        self.assertEqual(c.r[0x90], 0x55)

    def test_off_the_bus_and_back(self):
        e = self.sender()
        e.can.bus_off()
        e.run(0.01)
        # the program's own `E800 = 0` came after: it is on the bus again
        self.assertEqual(len(e.sent), 1)
        e.can.bus_off()
        e.can.write(0x91, 0xE6)
        e.run(0.01)
        self.assertEqual(len(e.sent), 1)
        self.assertTrue(e.can.read(1) & 0x80)
        e.can.write(0, 0)
        e.run(0.01)
        self.assertEqual(len(e.sent), 2)

    def test_a_frame_received_goes_into_the_object_set_for_it(self):
        e = ecu(HERE)
        for a, v in ((6, 0xFF), (7, 0xFF), (0, 0), (0xC2, 0x6B8 >> 3), (0xC6, 0x80), (0xC0, 0x95),
                     (0xC1, 0x55)):
            e.can.write(a, v)
        self.assertIsNone(e.can.receive(0x440, bytes(8)))
        self.assertEqual(e.can.receive(0x6B8, bytes(range(7))), 12)
        self.assertEqual(e.can.r[0xC1] & 3, 2)
        self.assertEqual(e.can.r[0xC6] >> 4, 7)
        self.assertEqual(bytes(e.can.r[0xC7:0xCE]), bytes(range(7)))


class Injection(unittest.TestCase):
    def test_a_word_written_is_an_injection_and_none_is_none(self):
        e = ecu(STORE_W(0xE002, 0x10000 - 8000) + b"\x27\xFE")
        e.run(0.001)
        self.assertEqual(e.pulses(), [0, 8000, 0, 0])


class Speed(unittest.TestCase):
    def test_the_road_speed_stands_whatever_the_program_writes(self):
        e = ecu(b"\xC7\x01\x79\xD2\x00" + b"\x27\xFE")     # STB 00,D279[00]
        e.drive(64)
        e.run(0.001)
        self.assertEqual(e.m[0xD279], 50)


class Back(unittest.TestCase):
    def test_the_ecu_put_back_runs_the_same_again(self):
        code = (STORE(0x1F98, 0xC2) + STORE(0x1F9C, 0xE8) + STORE_W(0x1F60, 0x11)
                + b"\x07\x30" + bytes((0x27, 0xFC)))
        e = ecu(code)
        e.crank(1000)
        e.run(0.01)
        was = e.save()
        ends = []
        for _ in range(2):
            e.run(0.05)
            ends.append((bytes(e.m), e.cpu.pc, e.cpu.states, e.timer(1), e.half))
            e.back(was)
        self.assertEqual(ends[0], ends[1])
        self.assertAlmostEqual(e.time, 0.01, delta=1e-5)


class Noise(unittest.TestCase):
    def test_the_ram_can_come_up_as_noise(self):
        e = ecu(HERE, ram=random.Random(1))
        self.assertGreater(len(set(e.m[0xC000:0xC200])), 100)
        self.assertTrue(issubclass(Reset, Exception))


if __name__ == "__main__":
    unittest.main()
