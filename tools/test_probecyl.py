"""tools/probecyl.py: the pure parts, and the table held to `GAIN`
(evidence.md S1, *The mixture by cylinder, from the front probe*)."""
import cmath
import io
import math
import os
import tempfile
import types
import unittest
from unittest import mock

import cylscan
import probecyl as pc

STROKE_S = 0.0375            # 800 rpm
FRAME_S = 0.04               # one page of 0x6B0


def run(strokes=4000, slot2=1, weak=()):
    """A real cylscan.Run at a steady 800 rpm, named, cylinder 2 on the
    index `slot2` mod 4; `weak` are stroke indices 14 rpm down."""
    events = [(10.0 + STROKE_S * k, 800.0 - (14.0 if k in weak else 0.0), k)
              for k in range(strokes)]
    r = cylscan.Run(events)
    r.slot2, r.margin = slot2, cylscan.NAMED_MS
    return r


def probe(r, z, seconds, swing=0.0):
    """The front probe every 40 ms: Re(z x e^(2 pi i phase)) on a slow
    swing that does not know the crank."""
    first = r.T[r.slot2 + 1]
    out = []
    t = r.T[0] + 1.0
    while t < r.T[0] + seconds:
        phase = (t - first) / (4 * STROKE_S)
        v = 0.45 + (z * cmath.exp(2j * math.pi * phase)).real
        out.append((t, v + swing * math.sin(2 * math.pi * t / 1.7)))
        t += FRAME_S
    return out


class Ripple(unittest.TestCase):
    def test_a_known_ripple_comes_back_through_the_loops_swing(self):
        r = run()
        z = cmath.rect(0.050, math.radians(-70.0))
        got, se, n = pc.ripple(pc.Phase(r), probe(r, z, 140.0, swing=0.3))
        self.assertGreater(n, 3000)
        self.assertAlmostEqual(abs(got), 0.050, delta=0.002)
        self.assertAlmostEqual(math.degrees(cmath.phase(got)), -70.0, delta=2.0)
        self.assertLess(se, 0.002)

    def test_the_phase_is_counted_from_cylinder_1_whatever_the_slot(self):
        z = cmath.rect(0.040, math.radians(25.0))
        for slot2 in range(4):
            r = run(slot2=slot2)
            got, _, _ = pc.ripple(pc.Phase(r), probe(r, z, 140.0))
            self.assertAlmostEqual(abs(got - z), 0.0, delta=0.001)

    def test_a_probe_that_only_swings_has_none(self):
        r = run()
        got, _, _ = pc.ripple(pc.Phase(r), probe(r, 0j, 140.0, swing=0.3))
        self.assertLess(abs(got), 0.002)

    def test_too_few_pairs_give_nothing(self):
        r = run()
        got, se, n = pc.ripple(pc.Phase(r), probe(r, 0.05 + 0j, 5.0))
        self.assertIsNone(got)
        self.assertIsNone(se)
        self.assertLess(n, 200)

    def test_frames_that_are_not_40_ms_apart_are_no_pair(self):
        r = run()
        samples = probe(r, 0.05 + 0j, 140.0)[::2]      # every other page lost
        self.assertEqual(pc.ripple(pc.Phase(r), samples)[2], 0)

    def test_a_window_reads_its_own_part(self):
        r = run()
        z = cmath.rect(0.030, math.radians(100.0))
        samples = probe(r, z, 140.0)
        _, _, whole = pc.ripple(pc.Phase(r), samples)
        got, _, part = pc.ripple(pc.Phase(r), samples, r.T[0] + 20.0, r.T[0] + 60.0)
        self.assertLess(part, whole / 2)
        self.assertAlmostEqual(abs(got - z), 0.0, delta=0.001)


class Contrasts(unittest.TestCase):
    def test_the_bytes_are_two_contrasts_inside_the_pairs(self):
        # cylinders 1, 3, 4, 2
        self.assertEqual(pc.from_bytes((130, 128, 130, 128)), 0)
        self.assertEqual(pc.from_bytes((128, 138, 134, 128)), complex(-6, -10))
        self.assertEqual(pc.from_bytes((128, 136, 134, 130)),
                         pc.from_bytes((128, 134, 134, 128)))

    def test_a_cylinder_fed_more_reads_rich_on_its_side(self):
        # cylinder 3 alone a step richer: 2 less 3 one step down
        z = pc.contrasts(pc.GAIN * pc.from_bytes((128, 129, 128, 128)))
        self.assertAlmostEqual(z.real, 0.0)
        self.assertAlmostEqual(z.imag, -1.0)
        z = pc.contrasts(pc.GAIN * pc.from_bytes((129, 128, 128, 128)))
        self.assertAlmostEqual(z.real, 1.0)
        self.assertAlmostEqual(z.imag, 0.0)

    def test_the_first_harmonic_of_four_cylinders_is_the_two_contrasts(self):
        # each cylinder's gas a quarter of a cycle after the one before
        for four in ((3.0, 0.0, 0.0, 0.0), (1.0, 4.0, -2.0, 0.5)):
            x1, x3, x4, x2 = four
            harmonic = sum(x * cmath.exp(-2j * math.pi * k / 4)
                           for k, x in enumerate(four))
            self.assertAlmostEqual(harmonic.real, x1 - x4)
            self.assertAlmostEqual(harmonic.imag, x2 - x3)


class Fit(unittest.TestCase):
    GAIN = cmath.rect(5.0e-3, math.radians(60.0))
    OWN = complex(-3.0, 1.0)
    SETS = ((128, 134, 134, 128), (130, 136, 134, 128), (130, 128, 130, 128),
            (128, 138, 134, 128), (128, 128, 128, 132))

    def rows(self, noise=()):
        out = []
        for k, four in enumerate(self.SETS):
            x = pc.from_bytes(four)
            r = self.GAIN * (self.OWN + x)
            if noise:
                r *= cmath.exp(complex(*noise[k % len(noise)]))
            out.append((x, r))
        return out

    def test_a_known_gain_and_own_part_come_back(self):
        gain, own, res = pc.fit(self.rows())
        self.assertAlmostEqual(abs(gain - self.GAIN), 0.0, places=8)
        self.assertAlmostEqual(abs(own - self.OWN), 0.0, places=5)
        for size, deg in res:
            self.assertAlmostEqual(size, 0.0, places=6)
            self.assertAlmostEqual(deg, 0.0, places=4)

    def test_a_tenth_of_scatter_moves_the_own_part_under_two_steps(self):
        noise = ((0.10, 0.05), (-0.08, -0.06), (0.02, 0.01), (-0.05, 0.08), (0.06, -0.04))
        gain, own, res = pc.fit(self.rows(noise))
        self.assertLess(abs(own - self.OWN), 2.0)
        self.assertAlmostEqual(abs(gain) / abs(self.GAIN), 1.0, delta=0.25)
        self.assertEqual(len(res), len(self.SETS))

    def test_two_sets_of_bytes_do_not_tell_the_gain_from_the_own_part(self):
        with self.assertRaises(ValueError):
            pc.fit(self.rows()[:2] + self.rows()[:2])

    def test_the_free_fit_finds_the_quarter_cycle_it_was_not_told(self):
        e14, e23, own = pc.free_fit(self.rows())
        self.assertAlmostEqual(abs(e14 - self.GAIN), 0.0, places=9)
        self.assertAlmostEqual(abs(e23 - 1j * self.GAIN), 0.0, places=9)
        self.assertAlmostEqual(abs(own - self.OWN), 0.0, places=6)

    def test_the_free_fit_reads_two_unlike_pairs(self):
        # pair 2/3's gas a sixth of a cycle late and a fifth weaker
        e23 = 0.8 * 1j * self.GAIN * cmath.exp(-2j * math.pi / 6)
        rows = []
        for four in self.SETS:
            x = pc.from_bytes(four) + self.OWN
            rows.append((pc.from_bytes(four), self.GAIN * x.real + e23 * x.imag))
        got14, got23, own = pc.free_fit(rows)
        self.assertAlmostEqual(abs(got23 - e23), 0.0, places=9)
        self.assertAlmostEqual(abs(own - self.OWN), 0.0, places=6)

    def test_the_free_fit_wants_four_sets_of_bytes(self):
        with self.assertRaises(ValueError):
            pc.free_fit(self.rows()[:3])


class Table(unittest.TestCase):
    """docs/engine-health/probe-cylinders.csv: what `GAIN` was fitted on."""

    def test_gain_is_the_fit_of_the_table(self):
        rows = pc.table_rows()
        gain, own, res = pc.fit([(x, r) for _, _, x, r in rows])
        self.assertAlmostEqual(abs(gain) / abs(pc.GAIN), 1.0, delta=0.02)
        self.assertAlmostEqual(math.degrees(cmath.phase(gain / pc.GAIN)), 0.0, delta=1.0)
        # evidence.md S1: 4 richer than 1 by nearly five steps, 3 than 2 by one
        self.assertAlmostEqual(own.real, -4.7, delta=0.15)
        self.assertAlmostEqual(own.imag, -1.3, delta=0.15)
        self.assertLess(max(abs(size) for size, _ in res), 0.35)    # `111`
        self.assertLess(max(abs(deg) for _, deg in res), 14.0)      # `109`

    def test_3_is_not_lean_of_2_at_equal_bytes_beyond_the_readings_error(self):
        # evidence.md S1: what the reading rests its first answer on. With the
        # seven stops to `101` both fits had 3 the richer; since C14's
        # evening the free one has the two level, so the sign is not held:
        # what is held is that 3 is not leaner by the step and a half a
        # contrast is good to.
        data = [(x, r) for _, _, x, r in pc.table_rows()]
        _, own, _ = pc.fit(data)
        e14, e23, free = pc.free_fit(data)
        for z in (own, free):
            self.assertLess(z.imag, 1.5)        # 2 less 3: 3 no leaner
            self.assertLess(z.real, -2.5)       # 1 less 4: 4 the richer
        self.assertLess(own.imag, -0.5)
        self.assertAlmostEqual(free.imag, 0.2, delta=0.15)
        self.assertLess(abs(own - free), 1.6)
        between = math.degrees(cmath.phase(e23 / e14))
        self.assertTrue(60.0 < between < 150.0, between)

    def test_the_table_holds_the_stops_gain_was_fitted_on(self):
        got = []
        with open(pc.TABLE, newline="") as fh:
            import csv
            for row in csv.DictReader(fh):
                got.append((int(row["cap"]),
                            tuple(int(row[k]) for k in ("f1", "f3", "f4", "f2"))))
        for stop in pc.CALIBRATED_ON:
            self.assertIn(stop, got)

    def test_the_rear_probe_shows_a_twentieth_at_most(self):
        with open(pc.TABLE, newline="") as fh:
            import csv
            for row in csv.DictReader(fh):
                self.assertLess(float(row["rear_mv"]), float(row["mv"]) / 12.0, row["cap"])

    def test_two_stops_on_one_set_of_bytes_agree_in_angle(self):
        deg = {int(row[0]): math.degrees(cmath.phase(row[3])) for row in pc.table_rows()}
        self.assertAlmostEqual(deg[97], deg[98], delta=2.0)
        self.assertAlmostEqual(deg[94], deg[99], delta=2.0)

    def test_a_stop_is_written_once_and_read_back(self):
        z = cmath.rect(0.0521, math.radians(-61.5))
        row = dict(cap=7, t0=100, min=25.0, from_min=0.0, to_min=25.0, f1=130, f3=136,
                   f4=134, f2=128, mv=52.1, deg=-61.5, se_mv=0.4, pairs=30000,
                   rear_mv=1.2, r=z, x=pc.from_bytes((130, 136, 134, 128)), whole=True)
        piece = dict(row, from_min=5.0, to_min=10.0, whole=False)
        unknown = dict(row, cap=8, x=None)
        with tempfile.TemporaryDirectory() as d:
            table = os.path.join(d, "t.csv")
            self.assertEqual(pc.write_table([row, piece], table), 1)
            self.assertEqual(pc.write_table([row], table), 1)       # replaced, not added
            # a stop with no bytes known, or a stop twice, writes nothing
            # and drops nothing (the audit's A015.4)
            with self.assertRaisesRegex(ValueError, "no bytes known"):
                pc.write_table([dict(row, x=None), unknown], table)
            with self.assertRaisesRegex(ValueError, "two whole rows"):
                pc.write_table([row, dict(row)], table)
            got = pc.table_rows(table)
        self.assertEqual(len(got), 1)
        cap, _, x, r = got[0]
        self.assertEqual((cap, x), (7, complex(-4, -8)))
        self.assertAlmostEqual(abs(r - z), 0.0, places=6)

    def test_a_window_as_long_as_the_stop_is_no_second_whole_row(self):
        """The audit's A015.4: a five-minute stop in six-minute windows
        gave its whole row twice, and a negative window ran backwards."""
        from unittest import mock
        r = run(strokes=8000)
        front = probe(r, 0.04 + 0.02j, 299)
        with mock.patch.object(pc, "read", return_value=([r], front, [])):
            rows = pc.stop_rows("100_fake_z1.txt", minutes=6, four=(130, 128, 130, 128))
            self.assertEqual([row["whole"] for row in rows], [True])
            rows = pc.stop_rows("100_fake_z1.txt", minutes=2, four=(130, 128, 130, 128))
            self.assertEqual(sum(row["whole"] for row in rows), 1)
            self.assertGreater(len(rows), 1)
            for bad in (0, -1, float("nan"), float("inf")):
                with self.assertRaises(ValueError):
                    pc.stop_rows("100_fake_z1.txt", minutes=bad)
            with tempfile.TemporaryDirectory() as d:
                table = os.path.join(d, "t.csv")
                self.assertEqual(pc.write_table(
                    pc.stop_rows("100_fake_z1.txt", minutes=6,
                                 four=(130, 128, 130, 128)), table), 1)
                self.assertEqual(len(pc.table_rows(table)), 1)

    def test_the_ecus_status_gives_a_stops_bytes_where_the_table_has_none(self):
        """F6: a capture read before `cylfuel.py stops` wrote its rows
        takes the four from 0x6B2 (a settled run, the image's own too)."""
        import glob
        fx = os.path.join(os.path.dirname(pc.TABLE), "..", "..", "test", "fixtures")
        p98 = glob.glob(os.path.join(fx, "98_*_z1.txt"))[0]
        p101 = glob.glob(os.path.join(fx, "101_*_z1.txt"))[0]
        self.assertEqual(pc.status_bytes(p98), (130, 136, 134, 128))
        self.assertEqual(pc.status_bytes(p101), (128, 138, 134, 128))
        self.assertEqual((pc.status_bytes(p101), None),
                         pc.table_bytes(101, 1318, 1318 + 60 * 27.3))
        p91 = glob.glob(os.path.join(fx, "91_*_z1.txt"))[0]
        self.assertIsNone(pc.status_bytes(p91))         # no 0x6B2

    def test_the_fuel_factors_table_gives_a_stops_bytes(self):
        self.assertEqual(pc.table_bytes(100, 709, 709 + 60 * 25.4),
                         ((130, 128, 130, 128), None))
        self.assertEqual(pc.table_bytes(101, 1318, 1318 + 60 * 27.3),
                         ((128, 138, 134, 128), None))
        # a piece of the stop, and the stop a few seconds past the row's
        # end (the table's tenth of a minute)
        self.assertEqual(pc.table_bytes(101, 1318 + 300, 1318 + 600)[0], (128, 138, 134, 128))
        self.assertEqual(pc.table_bytes(101, 1317.6, 1318 + 60 * 27.3 + 3.4)[0],
                         (128, 138, 134, 128))
        # nothing of the capture, or nothing at that time: the table is silent
        self.assertEqual(pc.table_bytes(None, 0, 300), (None, None))
        self.assertEqual(pc.table_bytes(1, 0, 300), (None, None))
        self.assertEqual(pc.table_bytes(101, 100, 400), (None, None))

    def test_every_stop_of_the_table_is_held_on_one_set(self):
        """The audit's A017.3 on the car's own tables: only the captures
        the ECU's own trim moved the bytes in, `108`, `115`, `135` (the
        trim let go after the order of release 12's first night), `136`
        (the protocol's stops on release 12) and `144` (release 14's warm
        stop, two pieces of four minutes on two fours), hold more
        than one set, and none has a row in the probe's table, whose every
        row is the fuel factor's four through that whole stop."""
        import csv
        with open(pc.FUEL_TABLE, newline="") as fh:
            caps = sorted({int(row["cap"]) for row in csv.DictReader(fh)})
        many = [cap for cap in caps if len({f for _, _, f in pc.fuel_spans(cap)}) > 1]
        self.assertEqual(many, [108, 115, 135, 136, 144])
        with open(pc.TABLE, newline="") as fh:
            for row in csv.DictReader(fh):
                self.assertNotIn(int(row["cap"]), many)
                t0, t1 = float(row["t0"]), float(row["t0"]) + 60.0 * float(row["min"])
                self.assertEqual(
                    pc.table_bytes(int(row["cap"]), t0, t1),
                    (tuple(int(row[k]) for k in ("f1", "f3", "f4", "f2")), None), row["cap"])

    def test_the_fit_is_printed_with_each_stop_left_out(self):
        out = io.StringIO()
        pc.report_fit(out=out)
        text = out.getvalue()
        self.assertIn("without  100", text)
        self.assertIn("level bytes in both pairs", text)
        self.assertIn("each contrast with a gain of its own", text)


A_SET, B_SET = (128, 138, 134, 128), (128, 139, 133, 128)


class HeldBytes(unittest.TestCase):
    """The audit's A017.3: a stop, and each piece of one, on the bytes
    held through its own stretch -- or on none."""

    def stop(self, fuel_rows, minutes=5, status=None, seconds=600):
        """`stop_rows()` of one stop of `seconds` from 10 s (capture 104,
        a ripple that does not change) against a fuel factor's table of
        `fuel_rows` [(t0, min, four)]; (the rows, 0x6B2 asked how often)."""
        from unittest import mock
        r = run(strokes=int(seconds / STROKE_S))
        front = probe(r, 0.04 + 0.02j, seconds - 1)
        with tempfile.TemporaryDirectory() as d:
            table = os.path.join(d, "fuel.csv")
            with open(table, "w") as fh:
                fh.write("cap,image,t0,min,f1,f3,f4,f2\n")
                for t0, m, four in fuel_rows:
                    fh.write("104,x-tel8,%d,%.1f,%d,%d,%d,%d\n" % (t0, m, *four))
            real = pc.table_bytes
            with mock.patch.object(pc, "read", return_value=([r], front, [])), \
                    mock.patch.object(pc, "ring_of", return_value=[]), \
                    mock.patch.object(pc, "table_bytes",
                                      side_effect=lambda c, a, b: real(c, a, b, table)), \
                    mock.patch.object(pc, "status_bytes", return_value=status) as asked:
                rows = pc.stop_rows("104_fake_z1.txt", minutes=minutes)
            return rows, asked.call_count

    def test_six_seconds_of_another_set_are_seen_on_the_status(self):
        """The audit's E08.1: the table's rows either side of them join."""
        other = lambda p, a, b, f: [t for t in (303.0, 306.0) if a <= t <= b]  # noqa: E731
        rows = [(10, 5.0, A_SET), (316, 4.9, A_SET)]
        self.assertEqual({f for _, _, f in self.fours(self.stop(rows)[0])}, {A_SET})
        with mock.patch.object(pc, "other_bytes", side_effect=other):
            fours = self.fours(self.stop(rows)[0])
        self.assertEqual(fours, [(0.0, 10.0, None), (0.0, 5.0, None), (5.0, 10.0, A_SET)])

    def test_the_status_of_a_real_stop(self):
        import glob
        fx = os.path.join(os.path.dirname(pc.TABLE), "..", "..", "test", "fixtures")
        p101 = glob.glob(os.path.join(fx, "101_*_z1.txt"))[0]
        own = (128, 138, 134, 128)
        self.assertEqual(pc.other_bytes(p101, 1318, 2900, own), [])
        self.assertTrue(pc.other_bytes(p101, 1318, 2900, (128, 137, 134, 129)))

    def fours(self, rows):
        return [(row["from_min"], row["to_min"],
                 tuple(row[k] for k in ("f1", "f3", "f4", "f2")) if row["x"] is not None
                 else None) for row in rows]

    def test_a_stretch_takes_the_one_set_held_through_it(self):
        spans = [(0.0, 300.0, A_SET), (300.0, 600.0, B_SET)]
        self.assertEqual(pc.held_bytes(spans, 0, 300), (A_SET, None))
        self.assertEqual(pc.held_bytes(spans, 300, 600), (B_SET, None))
        self.assertEqual(pc.held_bytes(spans, 60, 240), (A_SET, None))
        for a, b in ((0, 600), (150, 450), (290, 600), (0, 310)):
            four, why = pc.held_bytes(spans, a, b)
            self.assertIsNone(four)
            self.assertIn("more than one set", why)
        # the table's tenth of a minute: a row that ends, or another that
        # reaches in, by `COVER_SLACK_S` at most changes nothing
        self.assertEqual(pc.held_bytes(spans, 0, 300 + pc.COVER_SLACK_S), (A_SET, None))
        self.assertEqual(pc.held_bytes([(3.0, 297.0, A_SET)], 0, 300), (A_SET, None))
        # two rows of one set, end to end, hold the whole
        both = [(0.0, 300.0, A_SET), (302.0, 600.0, A_SET)]
        self.assertEqual(pc.held_bytes(both, 0, 600), (A_SET, None))
        # a gap, or an end the rows do not reach: part of it alone
        for spans2, a, b in (([(0.0, 420.0, A_SET)], 0, 600), ([(0.0, 420.0, A_SET)], 300, 600),
                             ([(120.0, 600.0, A_SET)], 0, 600),
                             ([(0.0, 200.0, A_SET), (400.0, 600.0, A_SET)], 0, 600)):
            four, why = pc.held_bytes(spans2, a, b)
            self.assertIsNone(four)
            self.assertIn("part of it alone", why)
        # no row there at all: silent, which is not the same answer
        self.assertEqual(pc.held_bytes(spans, 700, 900), (None, None))
        self.assertEqual(pc.held_bytes([], 0, 600), (None, None))

    def test_a_stop_of_two_sets_is_read_piece_by_piece_and_whole_on_none(self):
        """The review's case: ten minutes, cylinder 3's byte 138 for five
        and 139 for five. Every row was 138."""
        rows, asked = self.stop([(10, 5.0, A_SET), (310, 5.0, B_SET)], status=A_SET)
        self.assertEqual(self.fours(rows),
                         [(0.0, 10.0, None), (0.0, 5.0, A_SET), (5.0, 10.0, B_SET)])
        whole = rows[0]
        self.assertTrue(whole["whole"])
        self.assertIn("more than one set", whole["why"])
        self.assertEqual([whole[k] for k in ("f1", "f3", "f4", "f2")], [""] * 4)
        self.assertEqual(asked, 0)              # 0x6B2's one four is not asked for it
        self.assertEqual(rows[1]["x"], pc.from_bytes(A_SET))
        self.assertEqual(rows[2]["x"], pc.from_bytes(B_SET))
        from unittest import mock
        out = io.StringIO()
        with mock.patch.object(pc, "stop_rows", return_value=rows):
            pc.report("104_fake_z1.txt", 5, out=out)
        text = out.getvalue().splitlines()
        self.assertIn("no one set of bytes for the whole stop", text[1])
        self.assertNotIn("less the bytes", text[2])
        self.assertIn("on bytes 1=128 2=128 3=138 4=134 | less the bytes", text[-2])
        self.assertIn("on bytes 1=128 2=128 3=139 4=133 | less the bytes", text[-1])

    def test_a_stop_of_two_sets_is_no_row_of_the_table_and_not_fitted(self):
        mixed, _ = self.stop([(10, 5.0, A_SET), (310, 5.0, B_SET)])
        steady, _ = self.stop([(10, 10.0, A_SET)])
        for row in steady:
            row["cap"] = 105
        with tempfile.TemporaryDirectory() as d:
            table = os.path.join(d, "t.csv")
            # the stop as the tool labelled it before: one set, a row
            old = dict(mixed[0], f1=128, f3=138, f4=134, f2=128,
                       x=pc.from_bytes(A_SET), why=None)
            self.assertEqual(pc.write_table([old] + steady, table), 2)
            self.assertEqual([cap for cap, _, _, _ in pc.table_rows(table)], [104, 105])
            # read again: left out, its old row gone, the other capture's kept
            self.assertEqual(pc.write_table(mixed, table), 0)
            self.assertEqual([cap for cap, _, _, _ in pc.table_rows(table)], [105])
            # beside a stop held on one set, that one alone is written
            self.assertEqual(pc.write_table(mixed + steady, table), 1)
            self.assertEqual([cap for cap, _, _, _ in pc.table_rows(table)], [105])
            # and a row without bytes, however it came there, is not fitted
            with open(table, "a") as fh:
                fh.write("106,10,10.0,0.0,10.0,,,,,44.7,26.6,0.0,14949,\n")
            self.assertEqual([cap for cap, _, _, _ in pc.table_rows(table)], [105])

    def test_a_piece_across_the_change_has_no_bytes(self):
        rows, _ = self.stop([(10, 5.0, A_SET), (310, 5.0, B_SET)], minutes=3)
        self.assertEqual(self.fours(rows), [(0.0, 10.0, None), (0.0, 3.0, A_SET),
                                            (3.0, 6.0, None), (6.0, 9.0, B_SET)])
        self.assertIn("more than one set", rows[2]["why"])
        from unittest import mock
        out = io.StringIO()
        with mock.patch.object(pc, "stop_rows", return_value=rows):
            pc.report("104_fake_z1.txt", 3, out=out)
        line = [x for x in out.getvalue().splitlines() if x.lstrip().startswith("3-6")][0]
        self.assertIn("no one set of bytes (more than one set of bytes in it)", line)
        self.assertNotIn("less the bytes", line)

    def test_a_stretch_the_table_holds_part_of_has_no_bytes(self):
        """What `cylfuel.py stops` leaves out of a trimming capture -- a
        last stretch under four minutes on its own four -- is not read
        on the row before it, nor on 0x6B2's one four."""
        rows, asked = self.stop([(10, 7.0, A_SET)], status=A_SET)
        self.assertEqual(self.fours(rows),
                         [(0.0, 10.0, None), (0.0, 5.0, A_SET), (5.0, 10.0, None)])
        self.assertIn("part of it alone", rows[0]["why"])
        self.assertIn("part of it alone", rows[2]["why"])
        self.assertEqual(asked, 0)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(pc.write_table(rows, os.path.join(d, "t.csv")), 0)

    def test_a_stop_held_on_one_set_reads_as_it_did(self):
        # the row's length a tenth of a minute, the stop a few seconds more
        rows, asked = self.stop([(10, 9.9, A_SET)], status=B_SET)
        self.assertEqual(self.fours(rows),
                         [(0.0, 10.0, A_SET), (0.0, 5.0, A_SET), (5.0, 10.0, A_SET)])
        self.assertTrue(all(row["why"] is None for row in rows))
        self.assertEqual(asked, 0)
        from unittest import mock
        out = io.StringIO()
        with mock.patch.object(pc, "stop_rows", return_value=rows):
            pc.report("104_fake_z1.txt", 5, out=out)
        text = out.getvalue()
        self.assertIn("bytes 1=128 2=128 3=138 4=134", text.splitlines()[1])
        self.assertNotIn("on bytes", text)          # a piece names its four only when it differs
        self.assertEqual(text.count("less the bytes"), 3)
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(pc.write_table(rows, os.path.join(d, "t.csv")), 1)

    def test_where_the_table_is_silent_the_capture_s_one_four_stands(self):
        # rows of another stop of the capture: nothing nearest is borrowed
        rows, asked = self.stop([(2000, 10.0, A_SET)], status=B_SET)
        self.assertEqual(self.fours(rows),
                         [(0.0, 10.0, B_SET), (0.0, 5.0, B_SET), (5.0, 10.0, B_SET)])
        self.assertEqual(asked, 1)                  # read once for the capture
        rows, _ = self.stop([(2000, 10.0, A_SET)], status=None)
        self.assertEqual(self.fours(rows),
                         [(0.0, 10.0, None), (0.0, 5.0, None), (5.0, 10.0, None)])
        self.assertTrue(all(row["why"] is None for row in rows))
        with tempfile.TemporaryDirectory() as d:     # unknown, not mixed: the A015.4 refusal
            with self.assertRaisesRegex(ValueError, "no bytes known"):
                pc.write_table(rows, os.path.join(d, "t.csv"))

    def test_bytes_given_on_the_command_line_stand_for_every_row(self):
        from unittest import mock
        r = run(strokes=16000)
        front = probe(r, 0.04 + 0.02j, 599)
        with mock.patch.object(pc, "read", return_value=([r], front, [])), \
                mock.patch.object(pc, "ring_of", return_value=[]), \
                mock.patch.object(pc, "table_bytes") as table:
            rows = pc.stop_rows("104_fake_z1.txt", minutes=5, four=B_SET)
        self.assertEqual({tuple(row[k] for k in ("f1", "f3", "f4", "f2")) for row in rows},
                         {B_SET})
        table.assert_not_called()


PASS_S = 0.01                # the ring: the probe at every conversion


def ring_of(r, mixture, seconds, curve=lambda u: 0.45 + u, swing=0.0, lost=()):
    """The ring's samples [(pass, t, volts, age)] every 10 ms:
    `curve(swing x sin + mixture(phase))`, the passes in `lost` missing."""
    first = r.T[r.slot2 + 1]
    out = []
    n = 0
    t = r.T[0] + 1.0
    while t < r.T[0] + seconds:
        if n not in lost:
            phase = (t - first) / (4 * STROKE_S)
            u = swing * math.sin(2 * math.pi * t / 1.25) + mixture(phase)
            out.append((n, t, curve(u), 3))
        n += 1
        t += PASS_S
    return out


def wave(z1, z2=0j):
    return lambda phase: ((z1 * cmath.exp(2j * math.pi * phase)).real
                          + (z2 * cmath.exp(4j * math.pi * phase)).real)


def switch(u):
    """A probe that switches: 0.1 V lean, 0.65 V rich, the turn about
    0.435 V (u = 0) and a few tenths of u wide."""
    return 0.10 + 0.55 / (1.0 + math.exp(-u / 0.12) * (0.55 / 0.335 - 1.0))


class Ring(unittest.TestCase):
    """The front probe at every conversion, 0x6B3 (`cycle_rows`,
    `harmonics`, `by_level`, `bend`)."""

    def test_when_turns_at_round(self):
        r = run()
        ph = pc.Phase(r)
        for t in (r.T[0] + 3.0, r.T[0] + 77.7123):
            self.assertAlmostEqual(ph.when(ph.at(t)), t, places=9)
        self.assertIsNone(ph.when(-5.0))
        self.assertIsNone(ph.when(1e6))

    def test_the_harmonics_come_back_through_the_loops_swing(self):
        r = run()
        z1 = cmath.rect(0.050, math.radians(-70.0))
        z2 = cmath.rect(0.008, math.radians(40.0))
        rows = pc.cycle_rows(pc.Phase(r), ring_of(r, wave(z1, z2), 140.0, swing=0.3))
        h, se, n = pc.harmonics(rows)
        self.assertGreater(n, 13000)
        self.assertAlmostEqual(abs(h[1] - z1), 0.0, delta=0.001)
        self.assertAlmostEqual(abs(h[2] - z2), 0.0, delta=0.001)
        self.assertLess(abs(h[3]), 0.001)
        self.assertLess(abs(h[4]), 0.001)
        self.assertLess(se, 0.001)
        # the mean over the cycle is the swing, the ripple gone from it
        self.assertLess(max(abs(m - 0.45) for _, _, m in rows), 0.31)

    def test_it_is_ripple_s_own_quantity_at_a_quarter_of_the_error(self):
        """Page 2 is one sample in four of the ring: the same first
        harmonic, the noise halved."""
        import random
        rnd = random.Random(7)
        r = run()
        z = cmath.rect(0.060, math.radians(-63.0))
        ring = [(n, t, v + rnd.gauss(0.0, 0.03), a)
                for n, t, v, a in ring_of(r, wave(z), 140.0, swing=0.3)]
        page2 = [(t, v) for _, t, v, _ in ring[::4]]
        old, old_se, _ = pc.ripple(pc.Phase(r), page2)
        h, se, _ = pc.harmonics(pc.cycle_rows(pc.Phase(r), ring))
        self.assertAlmostEqual(abs(h[1] - z), 0.0, delta=0.002)
        self.assertAlmostEqual(abs(old - z), 0.0, delta=0.004)
        self.assertLess(se, 0.6 * old_se)

    def test_page_2_reads_the_turn_by_the_four_frames_about_a_pair(self):
        """`ripple()`'s `level`: on a switching probe the pairs about
        which the probe stood in its turn hold several times the whole
        stop's ripple, at the mixture's angle."""
        r = run()
        z = cmath.rect(0.10, math.radians(-65.0))
        ring = ring_of(r, wave(z), 300.0, curve=switch, swing=0.5)
        page2 = [(t, v) for _, t, v, _ in ring[::4]]
        whole, _, n = pc.ripple(pc.Phase(r), page2)
        turn, _, m = pc.ripple(pc.Phase(r), page2, level=pc.TURN)
        self.assertLess(m, 0.5 * n)
        self.assertGreater(abs(turn), 2.0 * abs(whole))
        self.assertAlmostEqual(math.degrees(cmath.phase(turn)), -65.0, delta=10.0)
        # a level nothing stands at: too few pairs
        self.assertIsNone(pc.ripple(pc.Phase(r), page2, level=(2.0, 3.0))[0])

    def test_a_ring_that_says_no_age_has_none(self):
        """Release 10 sends the samples without the scan's place: `130`
        ended the whole reading there (24/12/2026)."""
        ring = [(n, n * PASS_S, 0.4, 3 + n % 2) for n in range(100)]
        self.assertEqual(pc.ages_of(ring, 0.0, 1.0), (3, 4))
        self.assertIsNone(pc.ages_of([(n, t, v, None) for n, t, v, _ in ring], 0.0, 1.0))
        self.assertIsNone(pc.ages_of(ring, 5.0, 6.0))

    def test_a_cycle_with_a_pass_missing_is_left_out(self):
        r = run()
        whole = pc.cycle_rows(pc.Phase(r), ring_of(r, wave(0.05 + 0j), 60.0))
        lost = set(range(1000, 6000, 500))                  # ten passes
        holed = pc.cycle_rows(pc.Phase(r), ring_of(r, wave(0.05 + 0j), 60.0, lost=lost))
        # each missing pass takes the samples half a cycle either side
        self.assertGreater(len(whole) - len(holed), 10 * 12)
        self.assertLess(len(whole) - len(holed), 10 * 20)
        h, _, _ = pc.harmonics(holed)
        self.assertAlmostEqual(abs(h[1] - 0.05), 0.0, delta=0.001)

    def test_a_window_and_too_few_samples(self):
        r = run()
        ring = ring_of(r, wave(0.05 + 0j), 60.0)
        part = pc.cycle_rows(pc.Phase(r), ring, r.T[0] + 10.0, r.T[0] + 20.0)
        self.assertAlmostEqual(len(part), 1000, delta=2)
        self.assertEqual(pc.harmonics(part[:100]), ({}, None, 100))

    def test_a_switching_probe_shows_the_ripple_in_its_turn_alone(self):
        """The same ripple of the mixture reads tens of millivolts on the
        plateaux and most of the probe's swing in its turn; the second
        harmonic it makes there stands at twice the first's angle below
        the threshold and against it above -- the curve's bend."""
        r = run()
        z = cmath.rect(0.10, math.radians(-65.0))
        rows = pc.cycle_rows(pc.Phase(r),
                             ring_of(r, wave(z), 300.0, curve=switch, swing=0.5))
        bands = pc.by_level(rows)
        self.assertEqual(len(bands), len(pc.LEVELS) + 1)
        self.assertAlmostEqual(sum(b[2] for b in bands), 1.0)
        first = [abs(b[3][1]) for b in bands]
        self.assertGreater(first[2], 4 * first[0])
        self.assertGreater(first[2], 4 * first[4])
        for band in bands:                      # the angle is the mixture's
            self.assertAlmostEqual(math.degrees(cmath.phase(band[3][1])), -65.0, delta=8.0)
        self.assertLess(abs(pc.bend(bands[1][3])), 30.0)
        self.assertGreater(abs(pc.bend(bands[3][3])), 150.0)
        # over the whole swing the two sides take each other away
        whole, _, _ = pc.harmonics(rows)
        self.assertLess(abs(whole[2]), 0.3 * abs(bands[1][3][2]))

    def test_a_pair_fed_richer_would_keep_one_angle_on_both_sides(self):
        """What the bend is told from: a second harmonic that is in the
        mixture -- one pair against the other -- passes the curve with
        its own angle below the threshold and above it."""
        r = run()
        z2 = cmath.rect(0.06, math.radians(20.0))
        rows = pc.cycle_rows(pc.Phase(r), ring_of(r, wave(0.004 + 0j, z2), 300.0,
                                                  curve=switch, swing=0.5))
        bands = pc.by_level(rows)
        below, above = bands[1][3][2], bands[3][3][2]
        self.assertAlmostEqual(math.degrees(cmath.phase(below)), 20.0, delta=15.0)
        self.assertAlmostEqual(math.degrees(cmath.phase(above)), 20.0, delta=15.0)

    def test_the_stop_rows_hold_the_ring_where_the_capture_has_it(self):
        from unittest import mock
        r = run(strokes=8000)
        z = cmath.rect(0.05, math.radians(-60.0))
        ring = ring_of(r, wave(z), 299.0)
        front = [(t, v) for _, t, v, _ in ring[::4]]
        with mock.patch.object(pc, "read", return_value=([r], front, [])), \
                mock.patch.object(pc, "ring_of", return_value=ring):
            rows = pc.stop_rows("100_fake_z1.txt", minutes=2, four=(130, 128, 130, 128))
            out = io.StringIO()
            with mock.patch.object(pc, "stop_rows", return_value=rows):
                pc.report("100_fake_z1.txt", 2, out=out)
        whole = rows[0]
        self.assertTrue(whole["whole"])
        self.assertAlmostEqual(abs(whole["ring"]["h"][1] - z), 0.0, delta=0.001)
        self.assertAlmostEqual(abs(whole["ring"]["h"][1] - whole["r"]), 0.0, delta=0.002)
        self.assertEqual(whole["ring"]["age"], (3, 3))
        self.assertIsNotNone(whole["ring"]["levels"])
        self.assertTrue(all(row["ring"]["levels"] is None for row in rows[1:]))
        text = out.getvalue()
        self.assertIn("the ring", text)
        self.assertIn("the probe 3 ms old at the pass", text)
        self.assertIn("the cycle's harmonics 2, 3, 4", text)
        # without the frame the rows are page 2's alone
        with mock.patch.object(pc, "read", return_value=([r], front, [])):
            rows = pc.stop_rows("100_fake_z1.txt", four=(130, 128, 130, 128))
        self.assertIsNone(rows[0]["ring"])
        self.assertEqual(pc.ring_of("no_such_capture_z1.txt"), [])

    def test_cold_stops_are_read_and_never_written(self):
        import contextlib
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            pc.main(["x_z1.txt", "--cold", "--write"])


class APassInFour(unittest.TestCase):
    """A `-tel9` image sends the probe every 10 ms: the pairs of `ripple()` are 40 ms
    apart, and until 29/12/2026 a capture without a loss had none."""

    @staticmethod
    def rows(step, turn, drop=()):
        return [types.SimpleNamespace(t=n * step, counter=n * turn % 16, fields={"front": n % 200})
                for n in range(4000) if n not in drop]

    def test_whole_and_with_losses_the_samples_are_40_ms_apart(self):
        for drop in ((), set(range(0, 4000, 7))):
            got = pc.one_in_four(self.rows(0.01, 1, drop), "front")
            gaps = [b[0] - a[0] for a, b in zip(got, got[1:])]
            in_pairs = sum(pc.PAIR_S[0] < g < pc.PAIR_S[1] for g in gaps)
            self.assertGreater(in_pairs, 700)
            self.assertGreater(min(gaps), pc.PAIR_S[0])

    def test_the_older_frames_page_is_taken_as_it_comes(self):
        self.assertEqual(len(pc.one_in_four(self.rows(0.04, 4), "front")), 4000)
        self.assertEqual(pc.one_in_four([], "front"), [])


class TheRingOnTheCar(unittest.TestCase):
    """`103`, 21/12/2026: release 3's warm stop of eight minutes on set B
    (evidence.md S1, *The probe at every conversion*)."""

    @classmethod
    def setUpClass(cls):
        import glob
        fx = os.path.join(os.path.dirname(pc.TABLE), "..", "..", "test", "fixtures")
        found = glob.glob(os.path.join(fx, "103_*_z1.txt"))
        if not found:
            raise unittest.SkipTest("fixture absent")
        cls.rows = pc.stop_rows(found[0])

    def test_the_ring_reads_page_2s_ripple_at_half_its_error(self):
        (row,) = self.rows
        ring = row["ring"]
        self.assertGreater(ring["n"], 30000)                # of 48,000 passes
        self.assertAlmostEqual(abs(ring["h"][1]) * 1000, row["mv"], delta=2.5)
        self.assertAlmostEqual(math.degrees(cmath.phase(ring["h"][1])), row["deg"],
                               delta=1.5)
        self.assertLess(ring["se"] * 1000, 0.55 * row["se_mv"])
        self.assertEqual(ring["age"], (2, 2))

    def test_the_ripple_is_the_probes_turn(self):
        # page 2's own reading of the turn, and the ring's
        turn, _, share = self.rows[0]["turn"]
        self.assertAlmostEqual(abs(turn), 0.186, delta=0.005)
        self.assertAlmostEqual(share, 0.23, delta=0.03)
        ring = self.rows[0]["ring"]
        lean, low, mid, high, rich = ring["levels"]
        self.assertGreater(abs(mid[3][1]), 0.15)            # 0.18 V in the turn
        self.assertLess(abs(lean[3][1]), 0.03)              # 24 mV on the plateaux
        self.assertLess(abs(rich[3][1]), 0.03)
        self.assertGreater(lean[2] + rich[2], 0.5)

    def test_the_second_harmonic_is_the_curves_bend(self):
        ring = self.rows[0]["ring"]
        lean, low, mid, high, rich = ring["levels"]
        self.assertLess(abs(pc.bend(low[3])), 45.0)
        self.assertGreater(abs(pc.bend(high[3])), 150.0)
        # 20 to 32 mV on either side, 2 mV left of them over the swing
        self.assertGreater(abs(low[3][2]), 0.015)
        self.assertGreater(abs(high[3][2]), 0.015)
        self.assertLess(abs(ring["h"][2]), 0.004)


class Dips(unittest.TestCase):
    def test_the_ring_dates_a_dip_to_a_hundredth(self):
        weak = set(range(40, 3960, 26))
        r = run(weak=weak)
        late = sorted(r.T[k] + 0.41 for k in weak)
        samples = []
        t = r.T[0] + 1.0
        i = 0
        while t < r.T[-1] - 1.0:
            while i < len(late) and late[i] < t - 0.05:
                i += 1
            dip = i < len(late) and abs(t - late[i]) < 0.02
            samples.append((t, 0.45 - (0.1 if dip else 0.0)))
            t += PASS_S
        found = pc.dips(r, samples, step=pc.DIP_RING_S)
        v, at = pc.dip_of(found[0][1])
        self.assertLess(v, -0.05)
        self.assertAlmostEqual(at, 0.41, delta=0.021)

    def test_a_lean_dip_after_weak_strokes_is_found_at_its_time(self):
        weak = set(range(40, 3960, 26))                 # 151 strokes, every cylinder's
        r = run(weak=weak)
        samples = []
        t = r.T[0] + 1.0
        late = sorted(r.T[k] + 0.40 for k in weak)
        while t < r.T[-1] - 1.0:
            dip = any(abs(t - x) < 0.06 for x in late[max(0, int((t - late[0]) / 0.975) - 1):][:3])
            samples.append((t, 0.45 - (0.1 if dip else 0.0)))
            t += FRAME_S
        found = pc.dips(r, samples)
        self.assertIn(0, found)
        n, series = found[0]
        self.assertEqual(n, len(weak))
        v, at = pc.dip_of(series)
        self.assertLess(v, -0.05)
        self.assertAlmostEqual(at, 0.40, delta=0.05)

    def test_a_handful_of_weak_strokes_is_not_read(self):
        r = run(weak={400, 800, 1200})
        samples = [(r.T[0] + 1.0 + FRAME_S * k, 0.45) for k in range(3000)]
        self.assertEqual(pc.dips(r, samples), {})

    def test_bytes_on_the_command_line_come_in_the_firing_order(self):
        self.assertEqual(pc._bytes_arg(["2=128", "1=130", "4=134", "3=136"]),
                         (130, 136, 134, 128))
        with self.assertRaises(SystemExit):
            pc._bytes_arg(["1=130", "3=136", "4=134"])


if __name__ == "__main__":
    unittest.main()
