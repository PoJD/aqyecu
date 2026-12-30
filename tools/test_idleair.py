"""idleair.py: whether the ECU has learnt the idle's air.

- the rule on made-up pages, edge by edge (`Track`): the verdict before any
  evidence, a learnt word on its reset value, the wait, the coolant, the
  A/C, the two bands and their times;
- the two families of frames it reads (`feed`): 0x6B6's page 2 and 0x6B1's
  pages 1 and 2;
- two captures made after a write of the ECU: `119` (release 10's first
  idle) and `105` (release 6's), and one with the engine never started;
- the converter's own rule beside it (canfuel's oracle, `idledips`), where
  the sibling checkout has it: the constants, and the verdict at `119`'s
  end."""
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "ecu")]

import canlog    # noqa: E402
import idleair   # noqa: E402
import idledips  # noqa: E402
import m59bus    # noqa: E402
import m59tel    # noqa: E402

FIXTURES = os.path.join(os.path.dirname(HERE), "test", "fixtures")
PAGE_S = 0.36               # release 11 sends the page every 360 ms
WARM, COLD = idleair.WARM_RAW, idleair.WARM_RAW - 1
C5_OFF, C5_AC = 0x26, 0x67  # the idle's state byte as the captures have it


def fixture(name):
    return os.path.join(FIXTURES, name)


class Idle:
    """A track at a standing idle, fed a page every `PAGE_S`."""

    def __init__(self, coolant=WARM):
        self.track, self.t = idleair.Track(), 0.0
        self.track.engine(800 * 4, 30)
        self.track.speed(0)
        self.track.temperature(coolant)

    def pages(self, seconds, reg, word=-2000, c5=C5_OFF):
        """Pages for `seconds`, the regulator and the learnt word in counts
        about nought; the last page's answer."""
        got = None
        for _ in range(round(seconds / PAGE_S)):
            self.t += PAGE_S
            got = self.track.page(self.t, idleair.RESET + reg, idleair.RESET + word, c5)
        return got

    def touch(self):
        """The accelerator opened and let go: a new idle."""
        self.track.engine(1700 * 4, 80)
        self.pages(PAGE_S, 0)
        self.track.engine(800 * 4, 30)


class TheRule(unittest.TestCase):
    def test_learnt_until_an_idle_says_not(self):
        """Nothing is kept over the key, so a drive begins at "learnt" with
        no basis; a learnt word off its reset value is "word", and neither
        is a judgement."""
        i = Idle()
        self.assertTrue(i.track.learnt)
        self.assertIsNone(i.track.basis)
        i.track.engine(0, 0)
        self.assertFalse(i.pages(5, 0))
        self.assertEqual(i.track.hold, "stopped")
        self.assertIsNone(i.track.basis)
        i.track.engine(800 * 4, 30)
        self.assertFalse(i.pages(10, -1500))            # the idle not 20 s old
        self.assertEqual((i.track.learnt, i.track.basis, i.track.hold),
                         (True, "word", "settling"))

    def test_a_word_on_its_reset_value_is_not_learnt_at_once(self):
        """Only a write leaves it there. The idle's first page is not read
        for it: it may still carry what the last drive left."""
        i = Idle(coolant=COLD)                          # cold: the word alone speaks
        i.pages(PAGE_S, -2400, word=0)
        self.assertTrue(i.track.learnt)
        i.pages(PAGE_S, -2400, word=0)
        self.assertEqual((i.track.learnt, i.track.basis), (False, "fresh"))
        self.assertEqual(len(i.track.changes), 1)

    def test_the_images_own_word_waits_for_an_idle(self):
        """Release 18's 7800 (A029.4): not learnt until the regulator has stood in the band
        for ten seconds, and learnt then though the word never moved; an older image's
        -2048 is any word; the A/C on in between judges nothing."""
        for release, first in ((18, (False, "fresh")), (17, (True, "word"))):
            with self.subTest(release=release):
                idle = Idle()
                idle.track.image(release)
                idle.pages(5, -100, word=-2048)
                self.assertEqual((idle.track.learnt, idle.track.basis), first)
                self.assertEqual(idle.track.state()["reset"], release == 18)
                idle.pages(5, -100, word=0, c5=C5_AC)
                self.assertEqual((idle.track.learnt, idle.track.basis), first)
                idle.pages(idleair.SETTLE_S + 4, -100, word=-2048)
                self.assertEqual((idle.track.learnt, idle.track.basis), first)
                idle.pages(idleair.LEARNT_S, -100, word=-2048)
                self.assertEqual((idle.track.learnt, idle.track.basis), (True, "idle"))
                idle.touch()
                idle.pages(5, -100, word=-2048)
                self.assertEqual((idle.track.learnt, idle.track.basis), (True, "idle"))
        idle = Idle()                                       # moved before an idle bore it out
        idle.track.image(18)
        idle.pages(idleair.SETTLE_S + 5, -1200, word=-2048)
        idle.pages(5, -600, word=-2331)
        self.assertEqual((idle.track.learnt, idle.track.basis), (False, "fresh"))

    def test_a_silence_is_no_evidence(self):
        """The audit's A030.4: two pages in the band ten seconds apart confirmed the word.
        A short hole, as the adapter leaves them, is passed over; a long one begins the run anew."""
        for hole, learnt in ((idleair.GAP_S - 0.5, True), (idleair.GAP_S + 0.5, False)):
            with self.subTest(hole=hole):
                idle = Idle()
                idle.pages(idleair.SETTLE_S + 1, -1200, word=idleair.m59img.own_air(18) - idleair.RESET)
                idle.track._set(False, "fresh", idle.t)
                idle.pages(3, -100)
                idle.t += hole - PAGE_S
                idle.pages(idleair.LEARNT_S - 3 - hole + 2, -100)
                self.assertEqual(idle.track.learnt, learnt)
                idle.pages(idleair.LEARNT_S, -100)
                self.assertTrue(idle.track.learnt)
        idle = Idle()                                       # and the other run, a minute under the band
        idle.pages(idleair.SETTLE_S + idleair.UNLEARNT_S - 5, -2400)
        idle.t += idleair.GAP_S + 1
        idle.pages(idleair.UNLEARNT_S - 5, -2400)
        self.assertTrue(idle.track.learnt)
        idle.pages(10, -2400)
        self.assertFalse(idle.track.learnt)

    def test_a_touch_between_two_pages_ends_the_idle(self):
        """The audit's A031.1: the pedal up and down again before the next page left
        the settling running. The verdict stays; the 20 s and the 10 s begin anew."""
        for hole in (PAGE_S, idleair.GAP_S - 1, idleair.GAP_S + 1):
            for left in (lambda t: t.engine(1500 * 4, 60), lambda t: t.speed(idleair.STANDSTILL_MMH + 1),
                         lambda t: t.engine(0, 30)):
                with self.subTest(hole=hole):
                    idle = Idle()
                    idle.track.image(18)
                    word = idleair.m59img.own_air(18) - idleair.RESET
                    idle.pages(idleair.SETTLE_S + 1, -1200, word=word)
                    left(idle.track)
                    self.assertIsNone(idle.track.since)
                    self.assertEqual((idle.track.learnt, idle.track.basis), (False, "fresh"))
                    idle.track.engine(800 * 4, 30)
                    idle.track.speed(0)
                    idle.t += hole - PAGE_S
                    idle.pages(idleair.SETTLE_S + idleair.LEARNT_S - 2, -100, word=word)
                    self.assertFalse(idle.track.learnt)
                    idle.pages(4, -100, word=word)
                    self.assertTrue(idle.track.learnt)

    def test_learnt_after_ten_seconds_within_the_band(self):
        i = Idle()
        i.pages(2, -2400, word=0)                       # after a write
        self.assertFalse(i.track.learnt)
        i.pages(idleair.SETTLE_S - 3, idleair.LEARNT_BAND, word=-2400)
        self.assertFalse(i.track.learnt)                # the wait is no evidence
        i.pages(idleair.LEARNT_S, idleair.LEARNT_BAND, word=-2400)
        self.assertFalse(i.track.learnt)                # the idle 29 s old: 9 s of it
        self.assertTrue(i.pages(3, -idleair.LEARNT_BAND, word=-2400))
        self.assertEqual((i.track.learnt, i.track.basis), (True, "idle"))

    def test_a_page_outside_the_band_begins_the_ten_seconds_anew(self):
        i = Idle()
        i.pages(2, -2400, word=0)
        i.pages(idleair.SETTLE_S + idleair.LEARNT_S - 5, -100, word=-2400)
        i.pages(PAGE_S, -(idleair.LEARNT_BAND + 1), word=-2400)
        i.pages(idleair.LEARNT_S - 1, -100, word=-2400)
        self.assertFalse(i.track.learnt)
        i.pages(2, -100, word=-2400)
        self.assertTrue(i.track.learnt)

    def test_cold_or_with_the_ac_on_nothing_is_judged(self):
        """The ECU learns above 85.5 degC only, and with the A/C on the frame
        carries another cell: the regulator then stands about 1 g/s under
        nought whatever was learnt."""
        for kw, hold in ((dict(coolant=COLD), "cold"), (dict(), "ac")):
            i = Idle(**kw)
            c5 = C5_AC if hold == "ac" else C5_OFF
            self.assertFalse(i.pages(200, -2000, c5=c5))
            self.assertTrue(i.track.learnt)
            self.assertEqual(i.track.hold, hold)
            self.assertIsNone(i.track.state()["steps"])

    def test_not_learnt_again_after_a_minute_far_under_nought(self):
        """More than 0.55 g/s under, for 60 s of one idle; a touch of the
        pedal begins a new one."""
        i = Idle()
        under = -(idleair.UNLEARNT_BAND + 1)
        i.pages(idleair.SETTLE_S + idleair.UNLEARNT_S - 2, under)
        self.assertTrue(i.track.learnt)
        i.touch()
        i.pages(idleair.SETTLE_S + idleair.UNLEARNT_S - 2, under)
        self.assertTrue(i.track.learnt)
        i.pages(4, under)
        self.assertEqual((i.track.learnt, i.track.basis), (False, "idle"))

    def test_a_regulator_over_nought_or_just_under_never_takes_it_back(self):
        """A load asks for more air and never for less; one step short is
        not "not learnt"."""
        for reg in (4000, -idleair.UNLEARNT_BAND):
            i = Idle()
            i.pages(600, reg)
            self.assertTrue(i.track.learnt, reg)

    def test_the_stand_after_a_write_idle_by_idle(self):
        """plan.md's stand: the accelerator touched every 45 s, the ECU
        taking one step of 512 an idle. Not learnt from the first idle's
        second page, learnt in the idle where the regulator comes within
        the band, the steps left counted down on the way."""
        i = Idle()
        need, left = -2400, []
        for n in range(5):
            reg = need + 512 * n
            i.pages(idleair.SETTLE_S, reg, word=-512 * n)           # the ECU's wait
            i.pages(25, reg + 512, word=-512 * (n + 1))             # its step taken
            left.append((i.track.learnt, i.track.state()["steps"]))
            i.touch()
        self.assertEqual(left, [(False, 3), (False, 2), (False, 1), (True, 0), (True, 0)])
        self.assertEqual([c[1:3] for c in i.track.changes],
                         [(False, "fresh"), (True, "idle")])


class WhatAReaderGets(unittest.TestCase):
    def test_the_steps_left(self):
        for counts, steps in ((0, 0), (-370, 0), (-371, 1), (-882, 1), (-883, 2),
                              (-1815, 3), (-2900, 5), (900, 2)):
            self.assertEqual(idleair.steps_left(counts), steps, counts)

    def test_the_state_in_vcds_units(self):
        i = Idle()
        i.pages(40, -1815, word=-512)
        s = i.track.state()
        self.assertEqual((s["reg"], s["word"], s["settled"], s["steps"]),
                         (-0.98, -0.28, -0.98, 3))
        self.assertEqual((s["band"], s["step"], s["hold"]), (0.2, 0.28, None))
        i.track.speed(30000)
        i.pages(PAGE_S, -1815, word=-512)
        s = i.track.state()
        self.assertEqual((s["hold"], s["settled"], s["steps"]), ("moving", None, None))

    def test_the_verdict_in_a_line(self):
        self.assertIn("no page", idleair.verdict(idleair.Track()))
        i = Idle()
        i.pages(40, -1815, word=-512)
        line = idleair.verdict(i.track)
        self.assertTrue(line.startswith("learnt (not judged at an idle yet"), line)
        self.assertIn("regulator -0.98 g/s, learnt -0.28 g/s", line)
        self.assertIn("3 step(s) of 0.28 g/s left", line)
        cs = idleair.verdict(i.track, "cs")
        self.assertTrue(cs.startswith("naučeno (na volnoběhu zatím neposouzeno"), cs)
        self.assertIn("regulátor -0.98 g/s", cs)
        self.assertIn("zbývá kroků po 0.28 g/s: 3", cs)

    def test_both_languages_have_every_word(self):
        self.assertEqual(set(idleair.LINE["en"]), set(idleair.LINE["cs"]))
        for lang in ("en", "cs"):
            self.assertEqual(set(idleair.LINE[lang]["holds"]), set(idleair.HOLDS))


class TheFrames(unittest.TestCase):
    """`feed()` over both families, the bus's own frames between."""

    def bus(self, track, t, rpm=800, throttle=30, coolant=WARM):
        q = rpm * 4
        for cid, data in ((0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, throttle, 0, 0))),
                          (0x1A0, bytes((0, 0x40, 0, 0, 0, 0, 0, 0))),
                          (0x288, bytes((0, coolant, 0, 0, 0, 78, 0, 0)))):
            self.assertIsNone(idleair.feed(track, t, canlog.Frame(round(t * 1000), cid, data)))

    def test_page_2_of_0x6b6(self):
        track, t = idleair.Track(), 0.0
        got = []
        for n in range(120):
            t += PAGE_S
            self.bus(track, t)
            for page in (0, 2):
                got.append(idleair.feed(track, t, canlog.Frame(
                    round(t * 1000), m59bus.REST, m59bus.encode(m59bus.REST, n, dict(
                        page=page, idle_reg=idleair.RESET - 100,
                        idle_learnt=idleair.RESET - 2300, idle_c5=C5_OFF)))))
        self.assertEqual(got.count(None), 120)          # another page is no page of it
        self.assertEqual(got[-1], True)
        self.assertEqual((track.learnt, track.basis), (True, "idle"))
        self.assertEqual((track.reg, track.word), (-100, -2300))

    def test_the_older_0x6b1_carries_the_state_on_another_page(self):
        """Pages 1 and 2 of 0x6B1 (`92` on): the A/C's bit comes with page 1,
        and until one is heard nothing is read."""
        track, t = idleair.Track(), 0.0
        words = dict(idle_reg=idleair.RESET - 2400, idle_learnt=idleair.RESET)

        def send(counter, fields):
            return idleair.feed(track, t, canlog.Frame(
                round(t * 1000), m59tel.CAN_ID2, m59tel.encode2(counter, fields)))
        for _ in range(3):
            t += PAGE_S
            self.bus(track, t)
            self.assertFalse(send(2, words))
        self.assertEqual((track.learnt, track.hold), (True, "ac"))
        self.assertIsNone(send(1, dict(idle_c5=C5_OFF)))
        for _ in range(2):
            t += PAGE_S
            self.bus(track, t)
            send(2, words)
        self.assertEqual((track.learnt, track.basis), (False, "fresh"))

    def test_the_ac_on_page_1_ends_the_idle_with_no_page_2(self):
        """The audit's A032.2: 0x6B1's page 1 showed the A/C on and off again, page 2
        lost in between; the 20 s and the 10 s went on through it."""
        for hears_page_2 in (True, False):
            with self.subTest(hears_page_2=hears_page_2):
                track, when = idleair.Track(), []
                for n in range(int(70 / PAGE_S)):
                    t = n * PAGE_S
                    ac = 24.0 <= t < 24.8
                    words = dict(idle_reg=idleair.RESET - (2400 if t < 16 else 100),
                                 idle_learnt=idleair.RESET - (0 if t < 16 else 2048))
                    self.bus(track, t)
                    for page, fields in ((1, dict(idle_c5=C5_AC if ac else C5_OFF)), (2, words)):
                        if page == 1 or hears_page_2 or not ac:
                            idleair.feed(track, t, canlog.Frame(round(t * 1000), m59tel.CAN_ID2,
                                                                m59tel.encode2(page, fields)))
                    if ac:
                        self.assertIsNone(track.since)
                    if track.learnt and track.basis == "idle":
                        when.append(t)
                self.assertAlmostEqual(when[0], 24.8 + idleair.SETTLE_S + idleair.LEARNT_S,
                                       delta=2 * PAGE_S)


class OnTheCar(unittest.TestCase):
    def test_release_10s_first_idle_after_its_write(self):
        """`119`: the learnt word on its reset value, the regulator carrying
        the whole of it, about -2.2 g/s."""
        track, stops, pages = idleair.walk(fixture("119_tel9r10idle1_z1.txt"))
        self.assertGreater(pages, 100)
        self.assertEqual((track.learnt, track.basis), (False, "fresh"))
        self.assertEqual(track.changes[0][1:3], (False, "fresh"))
        self.assertEqual(track.word, 0)
        self.assertLess(idleair.g_s(track.reg), -1.0)
        out = io.StringIO()
        idleair.report(fixture("119_tel9r10idle1_z1.txt"), out)
        self.assertIn("at the end: learning (the learnt word was the one a write leaves)",
                      out.getvalue())

    def test_release_6s_first_idle_from_the_older_frame(self):
        """`105`, 0x6B1: the same after release 6's write."""
        track, _, pages = idleair.walk(fixture("105_tel8r6idle_z1.txt"))
        self.assertGreater(pages, 100)
        self.assertEqual((track.learnt, track.basis), (False, "fresh"))

    def test_release_18s_first_stand_after_its_write(self):
        """The audit's A029.4. `158`: the image's own word, 7800, on every page and no
        idle warm enough -- not learnt, for all that the word is not 8000; `159`: not
        learnt through the first judged stretch (-0.64 g/s left), learnt at 721.6 s."""
        track, stops, _ = idleair.walk(fixture("158_tel9r18first_z1.txt"))
        self.assertEqual((track.learnt, track.basis, track.word, stops), (False, "fresh", -2048, []))
        self.assertTrue(track.state()["reset"])
        track, stops, _ = idleair.walk(fixture("159_tel9r18drive_z1.txt"))
        self.assertEqual([(s.learnt, s.basis) for s in stops], [(False, "fresh"), (True, "idle"), (True, "idle")])
        self.assertEqual([(round(t, 1), ok, basis) for t, ok, basis, *_ in track.changes if basis == "idle"],
                         [(721.6, True, "idle")])

    def test_release_17s_word_is_judged_as_before(self):
        track, _, _ = idleair.walk(fixture("157_tel9r17tune1_z1.txt"))
        self.assertEqual([c[1:3] for c in track.changes], [(True, "word"), (True, "idle")])

    def test_an_engine_never_started_says_nothing(self):
        track, stops, pages = idleair.walk(fixture("131_tel9r11first_z1.txt"))
        self.assertGreater(pages, 10)
        self.assertEqual((track.learnt, track.basis, stops), (True, None, []))
        self.assertEqual(idleair.main([fixture("131_tel9r11first_z1.txt"), "--now"]), 0)


@unittest.skipUnless(hasattr(idledips, "AIR_IN"),
                     "canfuel's oracle before its version 8.0: no idle's air in it")
class TheConvertersRule(unittest.TestCase):
    """canfuel's converter keeps the same rule from its 8.0, counting pages
    where this tool counts seconds (its `idledips.py` is the twin its C
    tests are held to)."""

    def test_the_same_bands_and_gates(self):
        self.assertEqual((idledips.AIR_ZERO, idledips.AIR_IN, idledips.AIR_OUT, idledips.AIR_AC),
                         (idleair.RESET, idleair.LEARNT_BAND, idleair.UNLEARNT_BAND,
                          idleair.AC_ON))
        self.assertEqual(idledips.AIR_WARM_C100, idleair.WARM_RAW * 75 - 4800)
        self.assertEqual((idledips.GATE_SPEED_MMH, idledips.GATE_THROTTLE),
                         (idleair.STANDSTILL_MMH, idleair.THROTTLE_REST))

    def test_its_pages_are_this_tools_seconds(self):
        """At release 19's 480 ms a page (the converter from its 10.0), to the page."""
        for pages, seconds in ((idledips.AIR_WAIT + 1, idleair.SETTLE_S),
                               (idledips.AIR_IN_PAGES, idleair.LEARNT_S),
                               (idledips.AIR_OUT_PAGES, idleair.UNLEARNT_S)):
            self.assertLess(abs(pages * 0.48 - seconds), 0.7, (pages, seconds))

    def test_its_pages_at_release_20s_520_ms(self):
        """The page comes every 520 ms from release 20 (frames.md): the converter's counted
        waits are a twelfth longer there than this tool's seconds, never shorter (A029.4)."""
        for pages, seconds in ((idledips.AIR_WAIT + 1, idleair.SETTLE_S),
                               (idledips.AIR_IN_PAGES, idleair.LEARNT_S),
                               (idledips.AIR_OUT_PAGES, idleair.UNLEARNT_S)):
            self.assertTrue(seconds <= pages * 0.52 <= 1.15 * seconds, (pages, seconds))

    def test_the_same_verdict_on_the_capture(self):
        for name in ("119_tel9r10idle1_z1.txt", "131_tel9r11first_z1.txt"):
            track, _, _ = idleair.walk(fixture(name))
            summary = idledips.tel_summary(canlog.parse_file(fixture(name)))
            self.assertEqual(summary["air_learnt"], int(track.learnt), name)


if __name__ == "__main__":
    unittest.main()
