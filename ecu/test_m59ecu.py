"""The board of m59ecu.py, piece by piece, on programs of a few bytes; the
whole images are `preflash.py`'s, which needs the owner's original."""
import json
import os
import random
import tempfile
import unittest
from unittest import mock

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

    def test_the_supply_is_the_cars_unless_another_is_given(self):
        """The coils' charge and the injectors' dead time hang on it: at 512,
        any other channel's figure, a coil charged for 3.3 ms in the place of
        1.9 at the same load."""
        code = STORE(0x1FAF, 0xD0) + STORE(0x1FAC, 0x0E) + HERE
        for given, raw in (({}, 194), ({6: 512}, 128)):
            e = ecu(code, analog=given)
            e.run(0.001)
            self.assertEqual(e.m[0x1FAB], raw)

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


class Pace(unittest.TestCase):
    """INC 30 and a jump back: 3 and 7 states by the manual, two bytes each."""
    LOOP = b"\x07\x30" + b"\x27\xFC"

    def rounds(self, **kw):
        e = ecu(self.LOOP, **kw)
        e.run(0.01)
        return e.m[0x30] | e.m[0x31] << 8

    def test_an_ecu_goes_at_the_cars_from_the_start(self):
        """The desk's own quicker pace has to be asked for."""
        self.assertAlmostEqual(self.rounds(), 80_000 / (10 + 4 * m59ecu.CAR_WAIT), delta=3)
        self.assertAlmostEqual(self.rounds(wait=0), 80_000 / 10, delta=3)

    def test_it_is_put_back_with_the_rest(self):
        e = ecu(self.LOOP)
        e.run(0.001)
        was, ends = e.save(), []
        for _ in (0, 1):
            e.back(was)
            e.run(0.00123)
            ends.append((e.cpu.states, e.cpu.debt, e.m[0x30], e.cpu.pc))
        self.assertEqual(*ends)


class Angle(unittest.TestCase):
    """1,000 rpm: 6 degrees a millisecond, a half tooth half a millisecond."""

    def crank(self):
        e = ecu(HERE)
        e.crank(1000)
        return e

    def test_it_runs_on_without_a_jump_over_two_turns(self):
        e = self.crank()
        was = e.time, e.angle()
        for _ in range(1300):                       # 0.13 s: two turns are 0.12
            e.run(0.0001)
            now = e.time, e.angle()
            self.assertAlmostEqual((now[1] - was[1]) % 720, 6000 * (now[0] - was[0]), delta=0.01)
            was = now

    def test_a_coil_and_an_injection_in_the_wheels_last_half_tooth(self):
        """357-360 of the turn they are in: `half` stands at 0 there and
        `turn` has not turned over yet."""
        e = self.crank()
        for turn in (1, 0, 1):                      # the first turn is 360-720
            while e.half or e.turn != turn:
                e.run(0.0001)
            e.wb(m59ecu.COILS, e.m[m59ecu.COILS] ^ 1)
            e.ww(m59ecu.PULSE + 2, 0x10000 - 8000)
            for at in (e.coils[-1][2], e.opened[-1][3]):
                self.assertTrue(357 <= at - 360 * turn < 360, (turn, at))
            self.assertEqual(e.opened[-1][1:3], (2, 8000))
            e.run(0.001)
        self.assertEqual((len(e.coils), len(e.opened), e.pulses()), (3, 3, [0, 8000, 0, 0]))


class Speed(unittest.TestCase):
    def test_the_road_speed_stands_whatever_the_program_writes(self):
        e = ecu(b"\xC7\x01\x79\xD2\x00" + b"\x27\xFE")     # STB 00,D279[00]
        e.drive(64)
        e.run(0.001)
        self.assertEqual(e.m[0xD279], 50)

    def test_and_after_a_watch_of_the_writes(self):
        e = ecu(b"\xC7\x01\x79\xD2\x00" + b"\x27\xFE")
        e.drive(64)
        e.watch()
        e.watch(False)
        e.run(0.001)
        self.assertEqual(e.m[0xD279], 50)


READ = lambda a, r: bytes((0xB3, 0x01, a & 0xFF, a >> 8, 0x1C, 0x90, 0x1C, r))  # noqa: E731  LDB, ORB
AGAIN = lambda code: code + bytes((0x27, 0xFE - len(code)))  # noqa: E731  round and round


class StandIns(unittest.TestCase):
    """`key()`: what the desk has no hardware for, on a program that goes on
    as the ECU's does without it -- the throttle body's and the road speed's
    faults filed, round and round -- and gathers in 31, 32 and 33 what it
    finds at every pass of its own."""
    ROUND = AGAIN(STORE(0xC0F4, 0x5E) + READ(0xC0F4, 0x31) + STORE(0xC0F8, 0xFF) + READ(0xC0F8, 0x32)
                  + READ(0xE028, 0x33))

    def seen(self, plate, key=True):
        e = ecu(self.ROUND, analog={(0, 4): plate})
        if key:
            e.key()
        e.run(0.02)
        return [e.m[r] for r in (0x31, 0x32, 0x33)]

    def test_they_stand_at_every_look(self):
        """Put right once a millisecond, as to 24/12/2026, they were found wrong in between."""
        self.assertEqual(self.seen(870), [0x48, 0xFB, 0])
        self.assertEqual(self.seen(870, key=False), [0x5E, 0xFF, 0])

    def test_the_idle_switch_goes_by_the_plate(self):
        self.assertEqual(self.seen(600)[2], 0x80)

    def test_a_new_ignition_on_begins_without_them(self):
        e = ecu(STORE(0xC0F8, 0xFF) + HERE)
        e.key()
        e.power()
        e.run(0.001)
        self.assertEqual(e.m[0xC0F8], 0xFF)


class TheSideFile(unittest.TestCase):
    """`extras()`: cells of the owner's to hold, to set and to leave alone, here made up."""

    def setUp(self):
        self.of = tempfile.TemporaryDirectory()
        self.addCleanup(self.of.cleanup)
        clean = mock.patch.dict(os.environ)
        clean.start()
        self.addCleanup(clean.stop)
        os.environ.pop(m59ecu.WHERE, None)
        self.path = os.path.join(self.of.name, m59ecu.EXTRAS)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"hold": [["C700", "55"]], "set": [["C701", "F0", "03"]], "leave": [["C0F8"]]}, f)

    def seen(self):
        e = ecu(AGAIN(STORE(0xC700, 0x12) + READ(0xC700, 0x31) + STORE(0xC0F8, 0xFF) + READ(0xC0F8, 0x32)))
        e.m[0xC701] = 0xA5
        e.key()
        e.run(0.02)
        return [e.m[a] for a in (0x31, 0xC701, 0x32)]

    def test_it_is_found_beside_the_original_and_every_ecu_takes_it(self):
        self.assertEqual(self.seen(), [0x12, 0xA5, 0xFB])
        self.assertTrue(m59ecu.extras(beside=os.path.join(self.of.name, "original.bin")))
        self.assertEqual(self.seen(), [0x55, 0xA3, 0xFF])

    def test_or_where_the_environment_says(self):
        os.environ[m59ecu.WHERE] = self.path
        self.assertEqual(self.seen(), [0x55, 0xA3, 0xFF])
        self.assertTrue(m59ecu.extras(beside="/nowhere/original.bin"))

    def test_none_is_none(self):
        self.assertEqual(m59ecu.extras(beside="/nowhere/original.bin"), {})
        os.environ[m59ecu.WHERE] = os.path.join(self.of.name, "another.json")
        with self.assertRaises(FileNotFoundError):              # named and not there: said, not passed over
            m59ecu.extras()


HOME = os.path.dirname(os.environ.get(m59ecu.WHERE, ""))


@unittest.skipUnless(HOME and os.path.exists(os.path.join(HOME, "original.bin")),
                     "needs the owner's side file (M59_DESK_EXTRAS) and original.bin beside it")
class OnTheOriginal(unittest.TestCase):
    """The owner's own side file, on the owner's image."""

    def half_turns(self):
        """(sparks, injections by cylinder) in a hundred half turns at 795 and at 3,000 rpm."""
        import preflash
        with open(os.path.join(HOME, "original.bin"), "rb") as f:
            e = preflash.engine(f.read(), 795)
        out = []
        for rpm in (795, 3000):
            e.crank(rpm)
            e.run(0.3)
            e.coils.clear()
            e.fuel = [[], [], [], []]
            e.run(3000 / rpm)
            sparks = sum(1 for (_, was, _), (_, now, _) in zip(e.coils, e.coils[1:]) if now & ~was & 3)
            out.append((sparks, [len(f) for f in e.fuel]))
        return out

    def test_no_half_turn_goes_without_its_spark_and_its_injection(self):
        for sparks, injections in self.half_turns():
            self.assertGreaterEqual(sparks, 98)
            self.assertTrue(all(24 <= n <= 26 for n in injections), injections)
        with mock.patch.dict(os.environ):
            del os.environ[m59ecu.WHERE]
            self.assertLess(min(sum(injections) for _, injections in self.half_turns()), 99)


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
