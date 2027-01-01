#!/usr/bin/env python3
"""The idle's settings and their order (m59try.py; README.md, *The idle's
settings, tried against each other*): the desk's checks as tests, the
rules in Python. No ECU image."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59tel as t    # noqa: E402
import m59try as y    # noqa: E402
import m59tune        # noqa: E402


class TheCode(unittest.TestCase):
    def test_every_check(self):
        for what, ok in y.checks():
            self.assertTrue(ok, what)


class TheRules(unittest.TestCase):
    def test_a_setting_there_and_back(self):
        for s in range(y.MOST):
            self.assertEqual(y.setting(*y.fields(s), rich=y.rich(s)), s)
            self.assertEqual(y.parse(y.words(s)), s)
        self.assertEqual([y.words(s) for s in (0, 1, 2, 3, 5, 24, 25, 49, 64, 68, 113, 117)],
                         ["0", "tooth48", "tooth32", "tooth64", "tooth48+half", "early10",
                          "tooth48+early10", "tooth48+early30", "rich500", "rich550",
                          "tooth48+early30+rich500", "tooth48+early30+rich550"])
        self.assertEqual(y.parse("tooth"), 1)
        for bad in ("", "tooth50", "early7", "early", "half+half", "tooth+tooth", "slow",
                    "rich", "rich600", "half+rich500", "rich500+rich550"):
            with self.assertRaises(ValueError):
                y.parse(bad)

    def test_the_probes_threshold(self):
        """Bit 6, release 13 on: 500 mV, with bit 2 550 -- which then halves
        no curve --, standing at the idle with the pair whole alone."""
        self.assertEqual((y.MOST, y.most(12), y.most(13), y.most()), (128, 64, 128, 128))
        self.assertEqual([y.millivolts(b) for b in (y.RICH_OWN, *y.RICH_AT)], [435, 500, 550])
        for s in range(y.MOST):
            self.assertEqual(y.rich(s), (0, 0, 500, 550)[(s >> 6 & 1) * 2 + (s >> 6 & s >> 2 & 1)])
            self.assertEqual(y.fields(s)[1], bool(s & 4) and not s & 64)
            self.assertEqual(y.fields(s)[0::2], y.fields(s & 0x3B)[0::2])
            want = {0: 125, 500: 138, 550: 148}[y.rich(s)]
            self.assertEqual(y.threshold(s), want)
            self.assertEqual((y.threshold(s, idle=False), y.threshold(s, whole=False)), (125, 125))
        with self.assertRaises(ValueError):
            y.setting(48, True, 30, rich=500)
        with self.assertRaises(ValueError):
            y.setting(48, False, 30, rich=600)
        self.assertEqual(y.setting(48, False, 30), 49)
        self.assertEqual(y.setting(48, False, 30, rich=550), 117)

    def test_the_last_tooth_in_the_time(self):
        """796 rpm: a tooth of 6 degCA is 1,256 us, the wheel's own error at
        1 and 4 makes it read 24 rpm more, at 3 and 2 4 less."""
        v = 4 * 796
        level = [round(y.SPEED_OF / (v + w)) for w in y.WHEEL]
        for place in range(4):
            self.assertLessEqual(abs(y.tooth_term(48, level[place & 1], v, place)), 48)
            # 5 rpm slower at the mark than the half turn before: 0.24 ms, 1.15 degCA, earlier
            slow = round(y.SPEED_OF / (v - 20 + y.WHEEL[place & 1]))
            self.assertAlmostEqual(y.tooth_term(48, slow, v, place), -240, delta=48)
            self.assertEqual(y.tooth_term(48, 2 * level[0], v, place), -12 * y.REACH)
            self.assertEqual(y.tooth_term(48, level[0] // 2, v, place), 12 * y.REACH)
            self.assertEqual(y.tooth_term(0, slow, v, place), 0)
            # and nothing from 1,024 rpm up, where the wheel's error is another
            self.assertEqual(y.tooth_term(48, 500, y.TOP, place), 0)
            self.assertNotEqual(y.tooth_term(48, 500, y.TOP - 1, place), 0)

    def test_the_spark_keeps_the_ecus_own_limits(self):
        p = 1256
        self.assertEqual(y.fired(0, 12000, p, 3184, 0), 12000)
        self.assertEqual(y.fired(0, 9000, p, 3184, 0), 8 * p)
        self.assertEqual(y.fired(0, 20000, p, 3184, 0), 14 * p)
        self.assertEqual(y.fired(1, 10100, p, 3184 + 400, 0), 8 * p)
        # the limits by the ring's newest tooth, as the ECU has them
        level = y.SPEED_OF // p - y.WHEEL[0]                         # the tooth adds nothing
        self.assertEqual(y.fired(1, 9000, p, level, 0, newest=1100), 9000)
        self.assertEqual(y.fired(1, 9000, p, level, 0), 8 * p)

    def test_a_stroke_with_no_time_for_the_charge_is_the_ecus_own(self):
        """A supply of some 7 V: the coil asks for 10 ms and more. A spark
        put earlier than that is left where the stabiliser has it, one put
        later stands; and at any charge that fits nothing is asked."""
        p, level = 1256, y.SPEED_OF // 1256 - y.WHEEL[0]
        slow, quick = level + 60, level - 60                          # the tooth 15 rpm under it, and over
        self.assertEqual(y.moved(1, 11000, p, slow, 0), 11000 - 720)
        self.assertEqual(y.moved(1, 11000, p, slow, 0, charge=10280), 11000 - 720)
        self.assertIsNone(y.moved(1, 11000, p, slow, 0, charge=10281))
        self.assertEqual(y.fired(1, 11000, p, slow, 0, charge=10281), 11000)
        self.assertEqual(y.fired(1, 9000, p, slow, 0, charge=12000), 8 * p)
        self.assertEqual(y.fired(1, 11000, p, quick, 0, charge=11500), 11000 + 720)
        self.assertIsNone(y.moved(0, 11000, p, slow, 0))
        self.assertIsNone(y.moved(1, 11000, p, y.TOP, 0))

    def test_the_curves_halved_round_one(self):
        self.assertEqual([y.halved(f) for f in (108, 115, 128, 130, 145)], [118, 121, 128, 129, 136])

    def test_the_injections_end(self):
        self.assertEqual(y.ends(0, 54), 54)
        self.assertEqual([y.ends(y.setting(teeth=n), 54) for n in (3, 10, 40)], [57, 64, 94])
        self.assertEqual(y.ends(y.setting(teeth=40), 54, idle=False), 54)
        self.assertEqual(y.ends(y.setting(teeth=40), 250), 255)

    def test_the_orders_turns(self):
        self.assertEqual("".join("AB"[y.turn(n)] for n in range(16)), "ABBABAABBAABABBA")
        for n in range(2, y.MOST_BLOCKS + 1, 2):
            self.assertEqual(sum(y.turn(k) for k in range(n)), n // 2)
            self.assertNotEqual(y.turn(n - 2), y.turn(n - 1))       # a pair has one of each

    def test_an_order_goes_through_and_back_to_the_kept(self):
        o = y.Order(12, y.pair(5, 12))
        self.assertEqual(y.read(*o.shown()), {"setting": 5, "runs": False, "kept": 5, "block": None,
                                              "left": None, "ended": y.ENDS[0]})
        self.assertTrue(o.request(y.OP_TRY, 0, 1, 2, 4))
        seen = []
        for _ in range(4 * 2 * y.UNIT):
            got = y.read(*o.shown())
            if not seen or seen[-1] != (got["block"], got["setting"]):
                seen.append((got["block"], got["setting"]))
            o.step()
        self.assertEqual(seen, [(0, 0), (1, 1), (2, 1), (3, 0)])
        self.assertEqual((y.read(*o.shown())["ended"], o.now), (y.ENDS[y.THROUGH], 5))
        self.assertTrue(o.request(y.OP_TRY, 0, 1, 2, 4))
        o.step(idle=False)
        self.assertEqual((y.read(*o.shown())["ended"], o.now), (y.ENDS[y.GONE], 5))

    def test_a_record_of_another_release_or_a_damaged_one_is_none(self):
        """The image's own in force, and said so at every key until one is kept again."""
        for own in (0, 1):
            for kept in (y.pair(2, 11), (y.IS_KEPT | 2, 0), (0, 1), (2, y.check(2, 12)),
                         (0xC0, y.check(0xC0, 12)), (0xFF, 0xFF), (0, y.LOST)):
                o = y.Order(12, kept, own)
                self.assertEqual((o.now, o.kept, y.read(*o.shown())["ended"]),
                                 (own, (0, y.LOST), y.ENDS[y.LOST]), kept)
                self.assertEqual(y.Order(12, o.kept, own).block, y.LOST)
                self.assertTrue(o.request(y.OP_STAND, 0))
                self.assertEqual(y.read(*y.Order(12, o.kept, own).shown())["ended"], y.ENDS[0])
        self.assertEqual(y.read(*y.Order(12).shown())["ended"], y.ENDS[0])

    def test_the_images_own_and_a_nought_kept_against_it(self):
        o = y.Order(12, own=1)
        got = y.read(*o.shown())
        self.assertEqual((got["setting"], got["kept"], y.kept_words(got["kept"])),
                         (1, None, "nothing, the image's own"))
        self.assertTrue(o.request(y.OP_STAND, 0))
        for o in (o, y.Order(12, o.kept, own=1)):                     # now, and after the key
            got = y.read(*o.shown())
            self.assertEqual((o.now, got["setting"], got["kept"], y.kept_words(got["kept"])), (0, 0, 0, "0"))
        self.assertEqual(o.shown()[3], 0x80)
        self.assertEqual(y.Order(12, own=0xFF).now, 0)                # an erased byte

    def test_what_is_refused(self):
        o = y.Order(12)
        for bad in ((y.OP_TRY, 64, 0, 1, 2), (y.OP_TRY, 0, 1, 1, 3), (y.OP_TRY, 0, 1, 1, 66),
                    (y.OP_TRY, 0, 1, 0, 2), (y.OP_TRY, 0, 1, 0, 0), (y.OP_STAND, 1, 1),
                    (y.OP_STAND, 64), (0x76, 0)):
            self.assertFalse(o.request(*bad), bad)
        self.assertFalse(o.request(y.OP_TRY, 0, 1, 1, 2, idle=False))
        self.assertEqual(o.shown(), (0, 0, 0, 0))


class TheBelt(unittest.TestCase):
    """A camshaft out of its place against the crank (release 20)."""

    def test_the_places_that_are_the_belts_own(self):
        t = y.t
        self.assertEqual([y.belt(d) for d in (105, 108)], [None, None])          # the car's, 165 and 166
        self.assertEqual([y.belt(105 + 3 * n) for n in (-4, -3, 4, 5)],
                         [t.BELT_EARLY, None, None, t.BELT_LATE])
        for tooth in (15, 18):                       # a tooth of the belt either way is out from either place
            for d in (105, 108):
                self.assertEqual((y.belt(d - tooth), y.belt(d + tooth)), (t.BELT_EARLY, t.BELT_LATE))

    def test_the_entry_in_the_ecus_tables(self):
        new = {a: n for a, (_, n) in y.fault_tables().items()}
        at = y.t.CODES + 5 * y.t.BELT_ENTRY
        self.assertEqual(new[at], bytes.fromhex("0016161616"))
        self.assertEqual(new[0x7460 + 5 * y.t.BELT_ENTRY], new[at])
        self.assertEqual({len(o) - len(n) for o, n in y.fault_tables().values()}, {0})
        self.assertEqual(len(y.belt_call()), len(y.BELT_OLD))


class ThePlaces(unittest.TestCase):
    def test_cylinder_2s_sound(self):
        """The owner, 1/1/2027: a quarter more for cylinder 2 alone, at 2,000 to
        3,000 rpm, and never at full throttle."""
        f = y.hum_limit
        self.assertEqual([f(s, 62, 0, 32) for s in range(4)], [32, 32, 32, 40])
        self.assertEqual([f(3, a, 0, 32) for a in (49, 50, 75, 76)], [32, 40, 40, 32])
        self.assertEqual([f(3, 62, p, 32) for p in (112, 119, 120, 149)], [40, 40, 32, 32])
        self.assertEqual(f(3, 62, 0, 240), 255)
        self.assertEqual(t.FIRING[y.HUM_SLOT], 2)

    def test_the_dashpots_pace(self):
        self.assertEqual([[y.pace_share(s, r) for r in (25, 38, 50, 75, 100, 125)] for s in (0, 1, 2, 7)],
                         [[12, 14, 16, 22, 28, 34], [8, 9, 11, 15, 28, 34], [6, 7, 8, 11, 28, 34],
                          [6, 7, 8, 11, 28, 34]])

    def test_no_part_meets_another(self):
        with t.tel9():
            spans = sorted((a, a + len(b)) for a, b, _ in y.placed())
        for (_, end), (start, _) in zip(spans, spans[1:]):
            self.assertLessEqual(end, start)
        self.assertEqual(m59tune.DATA_END, y.PACE_STUB)     # the tuning's sets, the lambda
        self.assertLessEqual(next(b for a, b in spans if a == y.FULL_STUB), y.DATA)   # controller's
        #                                                     way round at full load, the tables
        end = next(b for a, b in spans if a == y.TRAMP9)
        self.assertLessEqual(end, y.OWN)
        self.assertLess(y.OWN, t.TEL6_DATA)

    def test_the_wheel_and_the_gains_are_data(self):
        d = y.data_bytes()
        self.assertEqual(tuple(d[:4]), y.GAINS)
        self.assertEqual([int.from_bytes(d[k:k + 2], "little", signed=True) for k in (4, 6)],
                         list(y.WHEEL))
        self.assertEqual(tuple(d[8:]), y.TEETH)


if __name__ == "__main__":
    unittest.main()
