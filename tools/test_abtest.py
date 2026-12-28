#!/usr/bin/env python3
"""abtest.py: two settings against each other in one stop -- its rules on
figures made here, and on a piece of the car's own idle (`132`, release
11) that is given an order of blocks it never had: with nothing changed in
it, and with the engine's unrest made smaller in every B block."""

import io
import os
import random
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abtest       # noqa: E402
import busframes    # noqa: E402
import cylscan      # noqa: E402
import ecuframe     # noqa: E402
import m59bus       # noqa: E402
import m59try       # noqa: E402

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test", "fixtures")
DRIVE = os.path.join(FIXTURES, "132_tel9r11drive_z1.txt")
STAND = 2060.0                          # s, in its warm stop
BLOCK, BLOCKS = 10.24, 24


def ordered(path, out, start, block, blocks, calm=1.0, a=0, b=1):
    """The capture `path` from `start` on, its 0x6B6 saying an order of
    `blocks` of `block` seconds as release 12 does, written to `out`; in
    the B blocks the engine speed's (0x280 b2-b3) distance from its own
    mean made `calm` times what it was. No fixture is touched."""
    wrap, last, first, mean = 0, None, None, None
    with open(path) as src, open(out, "w") as dst:
        for line in src:
            if line[0] != "t" or len(line) < 9:
                continue
            n = int(line[4])
            stamp = int(line[5 + 2 * n:9 + 2 * n], 16)
            wrap += 60000 if last is not None and stamp < last - 30000 else 0
            last = stamp
            first = wrap + stamp if first is None else first
            t = (wrap + stamp - first) / 1000 - start
            if t < -8:
                continue
            if t > block * blocks + 4:
                break
            k = int(t // block) if t >= 0 else -1
            runs = 0 <= k < blocks
            data = bytearray.fromhex(line[5:5 + 2 * n])
            if line[1:4] == "6B6" and data[0] >> 4 == 5:
                data[7] = int((block - t % block) / 2.56) if runs else 0
            elif line[1:4] == "6B6" and data[0] >> 4 == 9:
                data[6] = m59try.RUNS | (b if m59try.turn(k) else a) if runs else 0
                data[7] = 4 * k if runs else 4 * m59try.THROUGH if t > 0 else 0
            elif line[1:4] == "280":
                v = data[2] | data[3] << 8
                mean = v if mean is None else mean + (v - mean) * 0.012
                if runs and m59try.turn(k):
                    v = round(mean + (v - mean) * calm)
                    data[2], data[3] = v & 255, v >> 8
            dst.write(line[:5] + data.hex().upper() + line[5 + 2 * n:])


def refired(path, out, swapped=False):
    """The capture `path`, its order's spark bytes as release 12 would have
    sent them: every mark at a setting with the last tooth in the spark
    gets the time of `m59try`'s formula, the tooth's speed the one the
    recorded byte holds; `swapped`: the code with the wheel's two constants
    at the wrong halves."""
    rows, bursts, second = ecuframe.read_both(path)
    runs = cylscan.idle_runs(cylscan.read(path))
    new = {}
    for t, s, place, before, speed, byte, spark, target in abtest.marks(
            rows, bursts, second, [(r.T[1], r.T[-1]) for r in runs]):
        gain = m59try.fields(s)[0]
        if gain:
            time = m59try.timed(before, spark, target)
            period = 8 * time / (byte + 0.5)
            fired = m59try.fired(s, time, round(period), before, place + swapped)
            new[t] = place, int(8 * fired / period)
    times, wrap, last, first = sorted(new), 0, None, None
    with open(path) as src, open(out, "w") as dst:
        k = 0
        for line in src:
            n = int(line[4])
            stamp = int(line[5 + 2 * n:9 + 2 * n], 16)
            wrap += 60000 if last is not None and stamp < last - 30000 else 0
            last = stamp
            first = wrap + stamp if first is None else first
            t = (wrap + stamp - first) / 1000
            while k < len(times) and times[k] < t - 1e-6:
                k += 1
            data = bytearray.fromhex(line[5:5 + 2 * n])
            if (line[1:4] == "6B4" and k < len(times) and times[k] - t < 0.04
                    and data[0] >> 4 & 3 == new[times[k]][0]):
                data[4] = new[times[k]][1]
                line = line[:5] + data.hex().upper() + line[5 + 2 * n:]
            dst.write(line)


class OnTheCarsOwnIdle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.said, cls.path = {}, {}
        for name, calm in (("same", 1.0), ("calm", 0.7), ("fired", 1.0), ("swapped", 1.0)):
            path = cls.path[name] = os.path.join(cls.dir.name, name + "_z1.txt")
            if name in ("same", "calm"):
                ordered(DRIVE, path, STAND, BLOCK, BLOCKS, calm)
            else:
                refired(cls.path["same"], path, name == "swapped")
            text = io.StringIO()
            verdict = abtest.report([path], lang="en" if name in ("same", "fired") else "cs", out=text)
            cls.said[name] = verdict, text.getvalue().splitlines()

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_nothing_changed_is_never_a_calmer_setting(self):
        verdict, lines = self.said["same"]
        self.assertIn(verdict, ("none", "more"))
        self.assertIn("A 0 against B tooth48, 24 blocks seen, 4.1 min", lines[0])
        self.assertRegex(lines[-1], "^(NO DIFFERENCE|NOT ENOUGH YET)")
        self.assertIn("12 pairs of blocks", lines[-1])

    def test_a_calmer_setting_is_found_and_said_in_czech(self):
        verdict, lines = self.said["calm"]
        self.assertEqual(verdict, "B")
        self.assertRegex(lines[-1], r"^B \(tooth48\) JE KLIDNĚJŠÍ: kroky B proti A −(2|3)\d,\d %")
        steps = next(x for x in lines if "rozptyl kroků" in x)
        share = float(steps.split()[-1].replace(",", "."))
        self.assertAlmostEqual(share, -30, delta=6)

    def test_the_czech_report_is_written_whole_where_the_output_is_cp1250(self):
        """25/12/2026, at the car: the report's last line carries U+2212,
        which the laptop's cp1250 has not, and the tool died on it with its
        output in a file."""
        raw = io.BytesIO()
        out = io.TextIOWrapper(raw, encoding="cp1250")
        with mock.patch.object(sys, "stdout", out):
            code = abtest.main([self.path["calm"], "--lang", "cs"])
            out.flush()
        self.assertEqual(code, 0)
        self.assertRegex(raw.getvalue().decode("utf-8"), r"JE KLIDNĚJŠÍ: kroky B proti A −\d")

    def test_the_misfires_are_said_to_be_no_yardstick(self):
        """0 against `tooth48`: under their row, in both languages."""
        for name, row, words in (("same", "the ECU's misfires", "(no yardstick here: "),
                                 ("calm", "vynechání podle", "(není to měřítko: ")):
            lines = self.said[name][1]
            at = next(i for i, x in enumerate(lines) if row in x)
            self.assertTrue(lines[at + 1].strip().startswith(words), lines[at:at + 2])

    def test_the_lambda_controller_is_read_and_a_threshold_of_the_probes_named(self):
        """Release 13's `rich...` settings: the controller's mean under
        each setting is a row of every report, and where the two settings
        differ in the probe's threshold the line under it says that B less
        A is the mixture's shift -- here on an idle nothing was changed in,
        so next to none."""
        for name, row in (("same", "the lambda controller, %"), ("calm", "lambda regulátor, %")):
            lines = self.said[name][1]
            at = next(i for i, x in enumerate(lines) if row in x)
            self.assertNotIn("práh sondy", lines[at + 1])
            self.assertNotIn("the probe's threshold", lines[at + 1])
        own, rich = m59try.parse("tooth48+early30"), m59try.parse("tooth48+early30+rich550")
        path = os.path.join(self.dir.name, "rich_z1.txt")
        ordered(DRIVE, path, STAND, BLOCK, BLOCKS, 1.0, a=own, b=rich)
        for lang, row, words in (("en", "the lambda controller, %", "(the probe's threshold: the idle in B on "),
                                 ("cs", "lambda regulátor, %", "(práh sondy: volnoběh v B o ")):
            text = io.StringIO()
            abtest.report([path], lang=lang, out=text)
            lines = text.getvalue().splitlines()
            self.assertIn("A tooth48+early30 against B tooth48+early30+rich550", lines[0])
            at = next(i for i, x in enumerate(lines) if row in x)
            a, b, d = (float(v.replace(",", ".")) for v in lines[at].split("%")[1].split()[:3])
            self.assertAlmostEqual(b - a, d, delta=0.011)
            self.assertLess(abs(d), 0.3)
            self.assertTrue(lines[at + 1].strip().startswith(words), lines[at:at + 2])
        self.assertEqual((abtest.richer((own, rich), 0.25), abtest.richer((own, own | 2), 0.25),
                          abtest.richer((own | m59try.RICH, rich), -0.1, "cs")),
                         ("the probe's threshold: the idle in B on +0.25 % of fuel against A (+ = richer)", None,
                          "práh sondy: volnoběh v B o -0,10 % paliva proti A (+ = bohatší)"))

    def test_the_frames_report_says_the_order_in_a_line(self):
        text = io.StringIO()
        ecuframe.report_trials(ecuframe.read_both(self.path["same"])[2], out=text)
        lines = text.getvalue().splitlines()
        self.assertEqual(len(lines), 1, lines)
        self.assertRegex(lines[0], r"settings against each other: 0 and tooth48, 24 blocks to \d+\.\d\d s, "
                                   r"then: the order went through")

    def test_the_wheel_read_off_an_ordinary_idle(self):
        """`132` itself is release 11's: its own drive says the constants, and
        the same with the last tooth in half its sparks."""
        for name in ("same", "fired"):
            text = io.StringIO()
            self.assertEqual(abtest.wheel(self.path[name], out=text), 0)
            said = text.getvalue()
            self.assertRegex(said, r"^THE WHEEL IS RIGHT: the last tooth less its half turn, rpm: "
                                   r"cylinders 1 and 4 \+2[2-5]\.\d \(built in \+23\.8\), "
                                   r"2 and 3 -[2-5]\.\d \(built in -4\.0\); \d{3,4} sparks a half")

    def test_an_image_without_the_idles_page_has_no_setting(self):
        """Release 10 sends no page 9: its idle is read as at 0."""
        rows, bursts, second = ecuframe.read_both(self.path["same"])
        nine = busframes.PAGE + m59bus.OWN_PAGE
        read, text = ecuframe.read_both, io.StringIO()
        ecuframe.read_both = lambda *_: (rows, bursts, [r for r in second if r.page != nine])
        try:
            self.assertEqual(abtest.wheel(self.path["same"], out=text), 0)
        finally:
            ecuframe.read_both = read
        self.assertIn("THE WHEEL IS RIGHT", text.getvalue())

    def test_a_wheel_the_wrong_way_round_or_far_off_is_said(self):
        """On the piece as it was driven, at 0 all through."""
        rows, bursts, second = ecuframe.read_both(self.path["same"])
        for r in second:
            if "trial_now" in r.fields:
                r.fields["trial_now"] = 0

        def said(constants=m59try.WHEEL):
            with mock.patch.object(m59try, "WHEEL", constants), \
                    mock.patch.object(ecuframe, "read_both", lambda *_: (rows, bursts, second)):
                text = io.StringIO()
                return abtest.wheel(self.path["same"], "cs", text), text.getvalue()
        self.assertEqual(said()[0], 0)
        one, other = m59try.WHEEL
        for constants in ((other, one), (one - 20, other)):
            code, text = said(constants)
            self.assertEqual(code, 1)
            self.assertIn("KOLO NESEDÍ, VOLNOBĚH NA 0 (víc než 4 ot/min vedle", text)
        for r in rows:                                   # the counter a cylinder on: a car wired so
            if "cyl" in r.fields:
                r.fields["cyl"] = (r.fields["cyl"] + 1) & 3
        code, text = said()
        self.assertEqual(code, 1)
        self.assertIn("půlky jsou prohozené", text)

    def test_the_spark_with_the_tooth_in_it_is_held_to_its_formula(self):
        """Release 11's own sparks in blocks that name the last tooth are not
        that law's, but stand where it does; fired by it, they are its own;
        with the wheel's constants swapped the halves part by 9 degrees."""
        verdict, lines = self.said["fired"]
        self.assertNotEqual(verdict, "stop")
        self.assertRegex(lines[1], r"the last tooth against its formula \(\+ = later\): cylinders "
                                   r"1 and 4 [+-]0\.[0-4]°, 2 and 3 [+-]0\.[0-4]° -- as it should be")
        verdict, lines = self.said["swapped"]
        self.assertEqual((verdict, len(lines)), ("stop", 2))
        self.assertRegex(lines[1], r"^STOP: předstih se zubem není, jaký má být \(proti vzorci "
                                   r"válce 1 a 4 \+[34],\d°, 2 a 3 -[34],\d°\)")


class ByTheIntakeAir(unittest.TestCase):
    """`--intake`: the pairs in bands of the intake air (27/12/2026: a
    setting may tell in the cool first minutes of a stop alone)."""

    PAIRS = [dict(intake=t, got={"steps": (3.0, 3.0 - d), "health": (30.0, 30.0 - 10 * d)})
             for t, d in ((18.0, 0.5), (24.0, 0.7), (29.9, 0.6), (30.0, 0.1), (44.0, -0.1),
                          (61.0, 0.0), (None, 2.0))]

    def test_each_pair_is_in_the_band_of_its_own_intake_air(self):
        bands = abtest.by_intake(self.PAIRS, [45, 30])
        self.assertEqual([(lo, hi, d["steps"][4]) for lo, hi, d in bands],
                         [(None, 30, 3), (30, 45, 2), (45, None, 1)])
        cool = bands[0][2]["health"]
        self.assertAlmostEqual(cool[2], -6.0)                 # B less A, IdleHealth
        self.assertAlmostEqual(bands[1][2]["health"][2], 0.0)
        self.assertIsNone(bands[2][2]["health"][3])           # one pair has no error

    def test_a_band_with_no_pair_is_left_out_and_the_lines_say_the_rest(self):
        self.assertEqual([(lo, hi) for lo, hi, _ in abtest.by_intake(self.PAIRS, [10, 30])],
                         [(10, 30), (30, None)])
        lines = abtest.intake_lines(self.PAIRS, [30, 45])
        self.assertIn("by the intake air", lines[0])
        self.assertIn("under 30 °C: 3 pairs, IdleHealth 30.0 -> 24.0 (B - A -6.0 ± ", lines[1])
        self.assertIn("45 °C and over: 1 pair, IdleHealth 30.0 -> 30.0 (B - A +0.0)", lines[3])
        czech = abtest.intake_lines(self.PAIRS, [30, 45], "cs")
        self.assertIn("podle teploty sání", czech[0])
        self.assertIn("pod 30 °C: 3 páry, IdleHealth 30,0 -> 24,0 (B - A -6,0 ± ", czech[1])
        self.assertEqual(abtest.intake_lines([dict(intake=None, got={})], [30]), [])

    def test_a_captures_pairs_carry_the_intake_air_and_the_report_prints_the_bands(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "same_z1.txt")
            ordered(DRIVE, path, STAND, BLOCK, BLOCKS)
            pairs = abtest.pairs_of(path)[0]
            air = sorted(p["intake"] for p in pairs)
            self.assertEqual(len(air), 12)
            self.assertTrue(all(0 < v < 90 for v in air), air)
            edge = (air[5] + air[6]) / 2
            text = io.StringIO()
            abtest.report([path], out=text, intake=(edge,))
            lines = text.getvalue().splitlines()
            at = next(i for i, x in enumerate(lines) if "by the intake air" in x)
            self.assertIn("every intake air together", lines[-2])
            counts = [int(x.split(":")[1].split()[0]) for x in lines[at + 1:-2]]
            self.assertEqual(sum(counts), 12)
            self.assertRegex(lines[-1], "^(NO DIFFERENCE|NOT ENOUGH YET)")
            plain = io.StringIO()
            abtest.report([path], out=plain)
            self.assertNotIn("by the intake air", plain.getvalue())

    @staticmethod
    def band(d, sd, n, a=37.0):
        """A band's `differences()`: B less A `d`, the pairs' scatter `sd`."""
        se = sd / n ** 0.5
        return {"health": (a, a + d, d, se, n), "steps": (2.8, 2.7, -0.1, 0.05, n)}

    def test_a_band_has_one_verdict_and_never_two(self):
        """The audit's A021.1: 37 against 31 fitted two of the plan's
        branches, and five pairs could fit one."""
        judged, band = abtest.band_judged, self.band
        self.assertEqual(judged(band(-6.0, 7.0, 13)), ("B", "unsized"))   # 37 -> 31
        self.assertEqual(judged(band(-6.0, 7.0, 7)), ("few", None))       # the same, too few
        self.assertEqual(judged(band(-3.1, 6.8, 5)), ("few", None))       # `138` under 30 degC
        self.assertEqual(judged(band(-6.0, 9.0, 12)), ("few", None))      # enough of them, too wide
        self.assertEqual(judged(band(-12.0, 7.0, 13)), ("B", "over"))
        self.assertEqual(judged(band(-2.5, 2.0, 13)), ("B", "under"))
        self.assertEqual(judged(band(+6.0, 7.0, 13)), ("A", "unsized"))
        self.assertEqual(judged(band(-0.5, 7.0, 13)), ("alike", None))
        self.assertEqual(judged(band(-3.0, 7.0, 13)), ("open", None))
        self.assertEqual(judged({}), ("few", None))
        self.assertEqual(judged({"health": (30.0, 24.0, -6.0, None, 1)}), ("few", None))
        for lang in ("en", "cs"):
            words = {abtest.band_words(band(d, sd, n), lang)
                     for d, sd, n in ((-6, 7, 13), (-6, 7, 7), (-12, 7, 13), (-2.5, 2, 13),
                                      (6, 7, 13), (-0.5, 7, 13), (-3, 7, 13))}
            self.assertEqual(len(words), 7)

    def test_a_cool_gain_is_said_where_the_whole_order_says_none(self):
        """The audit's A021.1: the last line pools every temperature."""
        rnd = random.Random(3)
        pairs = []
        for k in range(48):
            cool = k < 12
            gain = -6.0 if cool else 0.0
            a = 36.0 if cool else 22.0
            steps = 2.4 * (1 + rnd.gauss(0, 0.02))
            pairs.append(dict(intake=18.0 + k, got={
                "steps": (steps, steps * (1 + rnd.gauss(0, 0.05))),
                "health": (a, a + gain + rnd.gauss(0, 4.0))}))
        self.assertEqual(abtest.judged(abtest.differences(pairs))[0], "none")
        cool, warm = [d for _, _, d in abtest.by_intake(pairs, [30])]
        self.assertEqual(abtest.band_judged(cool)[0], "B")
        self.assertEqual(abtest.band_judged(warm)[0], "alike")
        lines = abtest.intake_lines(pairs, [30])
        self.assertIn("B CALMER", lines[1])
        self.assertIn("ALIKE", lines[2])
        self.assertIn("every intake air together", lines[3])

    def test_no_difference_names_the_intake_air_it_was_read_in(self):
        """The audit's K02.1: an order run hot says nothing of a cool port."""
        diff = {"steps": (2.37, 2.36, -0.0135, 0.0535, 32), "health": (21.3, 21.2, -0.06, 1.21, 32)}
        self.assertEqual(abtest.judged(diff)[0], "none")
        line = abtest.last_line(diff, 5.0, 0.76, ["tooth48", "tooth48+early30"], air=(48.2, 63.4))
        self.assertRegex(line, r"^NO DIFFERENCE worth having \(within 5 %, at an intake air of "
                               r"48 to 63 °C\): the steps of B against A −0\.6 % ± 4\.6")
        czech = abtest.last_line(diff, 5.0, 0.76, ["a", "b"], "cs", air=(48.2, 63.4))
        self.assertIn("(do 5 %, při sání 48 až 63 °C)", czech)
        self.assertIn("(within 5 %):", abtest.last_line(diff, 5.0, 0.76, ["a", "b"]))
        self.assertEqual(abtest.air_of([{"intake": 48.2}, {"intake": None}, {"intake": 63.4}, {}]),
                         (48.2, 63.4))
        self.assertIsNone(abtest.air_of([{"intake": None}, {}]))
        # a calmer setting's line is as it was: it is said of the stop it was read in
        calm = {"steps": (3.02, 2.56, -0.458, 0.037, 32), "health": (38.8, 28.7, -10.1, 0.86, 32)}
        self.assertNotIn("intake", abtest.last_line(calm, 5.0, 0.76, ["0", "tooth48"], air=(20, 40)))


class TheFansTwoRules(unittest.TestCase):
    """The audit's A022.1 and A022.2, and the owner's word of 28/12/2026
    (F19): which strokes ran with the fan on is an estimate, read by
    a second either of two rules finds with the supply's alone beside it; and the order's first
    block is mostly not in the capture."""

    def test_the_two_rules_seconds_and_what_only_one_has(self):
        one, two = [(10.0, 30.0), (100.0, 110.0)], [(20.0, 45.0), (60.0, 80.0), (190.0, 230.0)]
        self.assertEqual(abtest.together(one, two, 0.0, 200.0), (30.0, 55.0, 10.0, 1, 2))
        self.assertEqual(abtest.together([], two, 0.0, 200.0), (0.0, 55.0, 0.0, 0, 3))
        self.assertEqual(abtest.together(one, one, 15.0, 105.0), (20.0, 20.0, 20.0, 0, 0))

    def test_the_figures_are_read_on_a_second_either_rule_finds(self):
        self.assertEqual(abtest.FAN_RULE, "both")
        self.assertEqual(sorted(abtest.RULES), ["both", "steps", "supply"])
        self.assertEqual(sorted(abtest.BESIDE), sorted(abtest.RULES))
        self.assertTrue(all(k != v and v in abtest.RULES for k, v in abtest.BESIDE.items()))
        with self.assertRaises(ValueError):
            abtest.orders_read(os.devnull, rule="coolant")

    def test_a_second_either_rule_finds(self):
        one, two = [(13.5, 35.3), (108.5, 131.0)], [(15.1, 35.3), (195.8, 218.9), (133.0, 140.0)]
        self.assertEqual(abtest.joined(one, two),
                         [(13.5, 35.3), (108.5, 140.0), (195.8, 218.9)])
        self.assertEqual(abtest.joined([], two), sorted(two))
        self.assertEqual(abtest.joined([], []), [])

    def test_neither_rule_finds_every_cycle(self):
        """`137`, release 12's `early10`: there it is `loadstep.py`'s rule
        that misses 7 of the fan's 18 runs, the supply's that has them all;
        a second either finds reads the order as well as the better one."""
        read = abtest.orders_read(os.path.join(FIXTURES, "137_tel9r12early10_z1.txt"))
        self.assertEqual((read["rule"], len(read["pairs"])), ("both", 31))
        (span, one, two), = read["fans"]
        on = abtest.together(one, two, *span)
        self.assertEqual([round(x) for x in on[:3]] + list(on[3:]), [403, 241, 238, 7, 0])
        self.assertEqual(len(one), 18)
        gaps = [b[0] - a[0] for a, b in zip(one, one[1:])]
        self.assertTrue(all(78 < g < 93 for g in gaps), gaps)         # the fan's own rhythm
        both, supply = (abtest.differences(read[k])["health"] for k in ("pairs", "beside"))
        reach = [abtest.student(0.95, d[4] - 1) * d[3] for d in (both, supply)]
        self.assertAlmostEqual(reach[0], 1.2, delta=0.1)
        self.assertAlmostEqual(reach[1], 1.2, delta=0.1)

    def test_pairs_of_stays_on_the_supplys_rule(self):
        """`lab/held.py` read `142`'s order through it before the rules
        changed places, by rules frozen before its score (A019)."""
        asked = []

        def read(path, drop, frames, rule):
            asked.append(rule)
            return dict(pairs=[1], seen=[2], teeth=[3])
        with mock.patch.object(abtest, "orders_read", side_effect=read):
            self.assertEqual(abtest.pairs_of("x"), ([1], [2], [3]))
            abtest.pairs_of("x", rule="steps")
        self.assertEqual(asked, ["supply", "steps"])

    def test_an_order_outside_a_warm_standing_idle_is_said(self):
        self.assertEqual(abtest.outside([(0.0, 100.0), (150.0, 400.0)], 50.0, 300.0), 50.0)
        self.assertEqual(abtest.outside([], 50.0, 300.0), 250.0)
        self.assertEqual(abtest.outside([(0.0, 900.0)], 50.0, 300.0), 0.0)
        fans = [((50.0, 300.0), [], [])]
        self.assertEqual(abtest.unread_lines([dict(fans=fans, unread=[4.0])]), [])
        line, = abtest.unread_lines([dict(fans=fans, unread=[50.0])])
        self.assertIn("NOTE: 50 s of the order's 250 are no warm standing idle", line)
        self.assertIn("loadstep.py's rule does not look for the fan there", line)
        czech, = abtest.unread_lines([dict(fans=fans, unread=[50.0])], "cs")
        self.assertIn("POZOR: 50 s ze 250 s střídání není teplý volnoběh na místě", czech)

    def test_what_the_capture_has_of_the_orders_beginning(self):
        order = [(n, n % 2, 13.0 + 23.0 * n if n else 22.0, 35.0 + 23.0 * n) for n in range(8)]
        first = abtest.first_block(order, [0, 2, 4, 6])
        self.assertEqual((first["first"], first["pairs"], first["unread"]), (0, 4, []))
        self.assertAlmostEqual(first["seen"], 14.0)
        self.assertAlmostEqual(first["length"], 23.0)
        self.assertEqual(abtest.first_block(order, [2, 4, 6])["unread"], [0])
        self.assertEqual(abtest.first_block(order[3:], [4, 6])["first"], 3)
        self.assertEqual(abtest.first_block(order[3:], [4, 6])["pairs"], 2)
        self.assertIsNone(abtest.first_block(order[:2], [])["length"])
        lines = abtest.first_lines([dict(first=[abtest.first_block(order, [2, 4, 6])])])
        self.assertEqual(lines, ["  the first block seen for 14.0 s of 23.0 (9.0 s of it before the "
                                 "capture: the port changing hands); 3 of 4 pairs read, not read: "
                                 "blocks 0-1"])
        czech = abtest.first_lines([dict(first=[abtest.first_block(order, [0, 2, 4, 6])])], "cs")
        self.assertEqual(czech, ["  první blok zachycen 14,0 s z 23,0 (9,0 s před začátkem záznamu: "
                                 "předání portu); přečteno 4 z 4 párů"])
        self.assertIn("first 3 blocks are not in the capture",
                      abtest.first_lines([dict(first=[abtest.first_block(order[3:], [4, 6])])])[0])

    def test_a_pair_with_a_block_beyond_the_edge_is_counted(self):
        pairs = [dict(intake=t, airs=airs, got={"steps": (3.0, 2.9), "health": (30.0, 29.0)})
                 for t, airs in ((25.0, (24.0, 26.0)), (29.5, (28.9, 30.1)), (30.2, (29.8, 30.6)),
                                 (40.0, (39.0, 41.0)), (27.0, (None, 27.0)))]
        self.assertEqual(abtest.astride(pairs, [30], None, 30), 2)       # one over, one not heard
        self.assertEqual(abtest.astride(pairs, [30], 30, None), 1)
        lines = abtest.intake_lines(pairs, [30])
        self.assertIn("under 30 °C: 3 pairs (2 of them with a block beyond the band's edge)", lines[1])
        self.assertIn("pod 30 °C: 3 páry (2 z nich s blokem za hranicí pásma)",
                      abtest.intake_lines(pairs, [30], "cs")[1])
        # pairs with no `airs` (made by hand) are in their band whole
        self.assertEqual(abtest.astride([dict(intake=25.0)], [30], None, 30), 0)

    @staticmethod
    def pairs(gain, n=16, cool=8, seed=5):
        rnd = random.Random(seed)
        return [dict(intake=20.0 + 2 * k, got={
            "steps": (2.4, 2.4 * (1 + rnd.gauss(0, 0.03))),
            "health": (30.0, 30.0 + (gain if k < cool else 0.0) + rnd.gauss(0, 2.0))})
            for k in range(n)]

    def test_the_other_rule_is_set_beside_and_a_verdict_of_its_own_is_said(self):
        first, other = self.pairs(0.0, 26, 13), self.pairs(-9.0, 26, 13)
        fans = [((0.0, 600.0), [(100.0, 120.0)], [(98.0, 121.0), (300.0, 322.0)])]
        read = [dict(rule="steps", beside=other, fans=fans)]
        lines = abtest.beside_lines(read, first, (46,), 5.0)
        self.assertIn("the fan by the other rule (the supply's fall alone", lines[0])
        self.assertIn("it decides nothing", lines[0])
        self.assertIn("on for 20 s by the supply, 45 s by loadstep.py's rule, 20 s by both; spans "
                      "only one has: the supply 0, loadstep.py's rule 1", lines[1])
        self.assertRegex(lines[2], r"under 46 °C: 13 pairs, IdleHealth B - A -\d+\.\d ± \d\.\d, the "
                                   r"steps [+-]\d\.\d ± \d\.\d % -- B CALMER")
        self.assertIn("46 °C and over: 13 pairs", lines[3])
        self.assertIn("the whole order: 26 pairs", lines[4])
        self.assertIn("NOTE: by the other rule (the supply) the verdict is another for: under 46 °C",
                      lines[-1])
        self.assertIn("The answer stays the first's (loadstep.py's rule)", lines[-1])
        # the same pairs by both rules: nothing to note; no bands asked for, none said
        same = abtest.beside_lines([dict(rule="steps", beside=first, fans=fans)], first, (), 5.0)
        self.assertEqual(len(same), 3)
        self.assertNotIn("NOTE", same[-1])
        czech = abtest.beside_lines(read, first, (46,), 5.0, "cs")
        self.assertIn("nerozhoduje", czech[0])
        self.assertIn("POZOR: podle druhého pravidla (napětí) vychází jinak: pod 46 °C", czech[-1])
        self.assertIn("Odpověď je ta podle prvního (pravidlo z loadstep.py)", czech[-1])
        # the rules the other way round: the words follow
        turned = abtest.beside_lines([dict(rule="supply", beside=other, fans=fans)], first, (46,), 5.0)
        self.assertIn("the fan by the other rule (loadstep.py's rule: torque", turned[0])
        self.assertIn("The answer stays the first's (the supply)", turned[-1])
        # neither rule found the fan: no lines
        self.assertEqual(abtest.beside_lines(
            [dict(rule="steps", beside=first, fans=[((0.0, 600.0), [], [])])], first, (46,), 5.0), [])

    def test_on_the_orders_the_review_read(self):
        """`142`, release 13's `rich550`: the supply's rule has the fan on
        for 181 s and `loadstep.py`'s for 364, and B less A of IdleHealth is
        -1.3 by the rule the figures are read on and +0.2 by the supply's,
        with nothing else changed; both are "alike"."""
        path = os.path.join(FIXTURES, "142_tel9r13rich550_z1.txt")
        frames = abtest.canlog.parse_file(path)
        read = abtest.orders_read(path, frames=frames, rule="steps")
        self.assertEqual((read["rule"], len(read["pairs"])), ("steps", 32))
        (span, one, two), = read["fans"]
        on = abtest.together(one, two, *span)
        self.assertEqual([round(x) for x in on[:3]] + list(on[3:]), [181, 364, 160, 1, 7])
        self.assertEqual(read["unread"], [0.0])                       # the whole order a warm standing idle
        d1, d2 = (abtest.differences(read[k])["health"] for k in ("pairs", "beside"))
        self.assertAlmostEqual(d1[2], -1.31, delta=0.02)
        self.assertAlmostEqual(d2[2], 0.25, delta=0.02)
        self.assertLess(d1[3], 0.8 * d2[3])                           # and scatters less
        for k in ("pairs", "beside"):
            self.assertEqual(abtest.band_judged(abtest.differences(read[k]))[0], "alike")
        # the two rules the other way round are the same two readings
        turned = abtest.orders_read(path, frames=frames, rule="supply")
        self.assertEqual((turned["pairs"], turned["beside"]), (read["beside"], read["pairs"]))
        first, = read["first"]
        self.assertEqual((first["first"], first["pairs"], first["unread"]), (0, 32, []))
        self.assertAlmostEqual(first["seen"], 14.0, delta=0.2)
        self.assertAlmostEqual(first["length"], 23.04, delta=0.05)
        text = io.StringIO()
        with mock.patch.object(abtest, "orders_read", return_value=read):
            abtest.report(["142"], out=text, intake=(30, 45))
        lines = text.getvalue().splitlines()
        self.assertIn("the first block seen for 14.0 s of 23.0", lines[2])
        whole = dict(first=0, seen=22.6, length=23.0, pairs=4, unread=[])
        self.assertEqual(abtest.first_lines([dict(first=[whole])]), ["  4 of 4 pairs read"])
        # --pairs: every pair and every span with the rule that found it (it died to 28/12)
        each = io.StringIO()
        with mock.patch.object(abtest, "orders_read", return_value=read):
            self.assertEqual(abtest.report(["142"], each=True, out=each), "none")
        spans = [x for x in each.getvalue().splitlines() if x.startswith("  the fan ")]
        self.assertEqual(sum(x.endswith("by the supply") for x in spans), len(one))
        self.assertEqual(sum(x.endswith("by loadstep.py's rule") for x in spans), len(two))
        health = next(x for x in lines if x.startswith("  IdleHealth"))
        self.assertRegex(health, r"IdleHealth +24\.1 +22\.8 +-1\.3 +1\.4")
        at = next(i for i, x in enumerate(lines) if "the fan by the other rule" in x)
        self.assertIn("45 °C and over: 32 pairs, IdleHealth B - A +0.2 ± 1.9", lines[at + 2])
        self.assertEqual(lines[-2], "  the whole order, every intake air together, the fan by "
                                    "loadstep.py's rule:")
        self.assertRegex(lines[-1], r"^NO DIFFERENCE worth having \(within 5 %, at an intake air of "
                                    r"63 to 66 °C\): the steps of B against A −1\.4 % ± 2\.3")


class TheRules(unittest.TestCase):
    def made(self, effect, noise=0.09, pairs=32, health=2.0, seed=1):
        rnd = random.Random(seed)
        out = []
        for _ in range(pairs):
            a = 3.0 * (1 + rnd.gauss(0, 0.05))
            d = effect + rnd.gauss(0, noise)
            e = health * effect + rnd.gauss(0, 2 * noise)
            out.append(dict(got={"steps": (a, a * (1 + d)), "health": (35.0, 35.0 * (1 + e))}))
        return abtest.differences(out)

    def test_the_verdicts(self):
        self.assertEqual(abtest.judged(self.made(-0.12)), ("B", 0))
        self.assertEqual(abtest.judged(self.made(+0.12)), ("A", 0))
        self.assertEqual(abtest.judged(self.made(0.0, noise=0.04)), ("none", 0))
        self.assertEqual(abtest.judged(self.made(-0.12, pairs=7)), ("more", 1))
        verdict, more = abtest.judged(self.made(-0.03, noise=0.12, pairs=10))
        self.assertEqual(verdict, "more")
        self.assertGreater(more, 5)
        self.assertEqual(abtest.judged({}), ("more", abtest.PAIRS))

    def test_steps_and_idlehealth_against_each_other_say_nothing(self):
        diff = self.made(-0.12, noise=0.02, health=-2.0)
        self.assertEqual(abtest.judged(diff)[0], "more")

    def test_nothing_changed_seldom_fools_it(self):
        """Looked at after every fourth pair from the eighth to the 32nd."""
        wrong = 0
        for seed in range(300):
            wrong += any(abtest.judged(self.made(0.0, pairs=n, seed=seed))[0] in "AB"
                         for n in range(8, 33, 4))
        self.assertLess(wrong / 300, 0.08)

    def test_the_fans_step_is_measured_and_taken_off(self):
        f = lambda v, n: ({"steps": v}, n)  # noqa: E731
        blocks = {0: (f(3.0, 400), f(2.0, 200)), 1: (f(3.2, 300), f(2.2, 300)),
                  2: (f(2.8, 500), f(1.8, 100)), 3: (None, f(2.1, 600)), 4: (f(3.0, 600), None)}
        got = abtest.without_fan(blocks)
        self.assertAlmostEqual(got[3][0]["steps"], 3.1)
        self.assertAlmostEqual(got[0][0]["steps"], 3.0)
        self.assertEqual((got[3][1], got[4][1]), (1.0, 0.0))
        # too few blocks with both: the fan's strokes are left out, its whole block with them
        few = abtest.without_fan({k: blocks[k] for k in (0, 3, 4)})
        self.assertEqual(sorted(few), [0, 4])
        self.assertAlmostEqual(few[0][0]["steps"], 3.0)

    def test_the_blocks_are_the_ecus_own(self):
        """An order, the car driving off in its fourth block, another order."""
        page = []
        now = lambda s, n: (m59try.RUNS | s, 4 * n)  # noqa: E731
        for t, (one, block) in enumerate([(0, 0)] * 2 + [now(0, 0)] * 3 + [now(1, 1)] * 3
                                         + [now(1, 2)] * 3 + [now(0, 3)] + [(0, 4 * m59try.GONE)] * 2
                                         + [now(0, 0)] * 2 + [now(9, 1)] * 2):
            page.append((float(t), m59try.read(one, block, 0, 0)))
        old, busframes.trials = busframes.trials, lambda second: page
        try:
            got = abtest.blocks_of(None)
        finally:
            busframes.trials = old
        self.assertEqual([[b[:2] for b in o] for o in got],
                         [[(0, 0), (1, 1), (2, 1), (3, 0)], [(0, 0), (1, 9)]])
        self.assertEqual(got[0][1][2:], (5.0, 7.0))

    def test_only_the_last_tooth_takes_the_misfires_for_a_yardstick_away(self):
        tooth, half, early = (m59try.parse(x) for x in ("tooth48", "half", "early10"))
        for pair in ((0, half), (0, early), (tooth, tooth | half), (0, None)):
            self.assertIsNone(abtest.no_yardstick(pair), pair)
        for pair in ((0, tooth), (tooth, half), (m59try.parse("tooth32"), tooth)):
            self.assertTrue(abtest.no_yardstick(pair, "cs"), pair)

    def test_students_points(self):
        for p, df, want in ((0.95, 7, 2.365), (0.99, 7, 3.499), (0.95, 31, 2.040), (0.99, 31, 2.744)):
            self.assertAlmostEqual(abtest.student(p, df) / want, 1, delta=0.01)


class TheLivePagesReading(unittest.TestCase):
    """`brief()`, `--json`: an order as the live page shows it (F16)."""

    def test_142_in_brief(self):
        got = abtest.brief(os.path.join(FIXTURES, "142_tel9r13rich550_z1.txt"), lang="cs")
        self.assertEqual(got["names"], ["tooth48+early30", "tooth48+early30+rich550"])
        self.assertEqual((got["pairs"], got["verdict"]), (32, "none"))
        self.assertEqual([r["key"] for r in got["rows"]], list(abtest.BRIEF))
        health = got["rows"][1]
        self.assertEqual((health["name"], health["a"], health["b"], health["d"], health["reach"],
                          health["digits"]), ("IdleHealth", 23.9, 22.9, -1.1, 1.3, 1))
        self.assertTrue(got["last"].startswith("ŽÁDNÝ ROZDÍL"), got["last"])

    def test_no_order_is_null_as_json(self):
        out = io.StringIO()
        with mock.patch("sys.stdout", out):
            self.assertEqual(abtest.main([os.path.join(FIXTURES, "132_tel9r11drive_z1.txt"),
                                          "--json"]), 0)
        self.assertEqual(out.getvalue().strip(), "null")

    def test_a_spark_off_its_formula_is_the_brief_s_stop(self):
        read = {"seen": [((49, 51), 4, 100.0)], "pairs": [], "teeth": [], "rule": "steps"}
        with mock.patch.object(abtest, "orders_read", return_value=read), \
                mock.patch.object(abtest, "tooth_held", return_value=(True, "STOP: the spark")):
            got = abtest.brief("x")
        self.assertEqual((got["verdict"], got["last"], got["rows"]), ("stop", "STOP: the spark", []))
        with mock.patch.object(abtest, "orders_read", return_value=read), \
                mock.patch.object(abtest, "tooth_held", return_value=None):
            got = abtest.brief("x")
        self.assertEqual(got["verdict"], "more")
        self.assertTrue(got["last"].startswith("NOT ENOUGH YET"))


if __name__ == "__main__":
    unittest.main()
