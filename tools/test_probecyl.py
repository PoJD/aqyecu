"""tools/probecyl.py: the pure parts, and the table held to `GAIN`
(open.md S1, *The mixture by cylinder, from the front probe*)."""
import cmath
import io
import math
import os
import tempfile
import unittest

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
        # open.md S1: 4 richer than 1 by four steps, 3 than 2 by one
        self.assertAlmostEqual(own.real, -4.1, delta=0.15)
        self.assertAlmostEqual(own.imag, -1.3, delta=0.15)
        self.assertLess(max(abs(size) for size, _ in res), 0.25)
        self.assertLess(max(abs(deg) for _, deg in res), 8.0)

    def test_3_is_not_lean_of_2_at_equal_bytes_with_or_without_the_model(self):
        # open.md S1: what the reading rests its first answer on
        data = [(x, r) for _, _, x, r in pc.table_rows()]
        _, own, _ = pc.fit(data)
        e14, e23, free = pc.free_fit(data)
        for z in (own, free):
            self.assertLess(z.imag, -0.5)       # 2 less 3: 3 the richer
            self.assertLess(z.real, -2.5)       # 1 less 4: 4 the richer
        self.assertLess(abs(own - free), 1.5)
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
        self.assertEqual(pc.status_bytes(p101), pc.table_bytes(101, 1318))
        p91 = glob.glob(os.path.join(fx, "91_*_z1.txt"))[0]
        self.assertIsNone(pc.status_bytes(p91))         # no 0x6B2

    def test_the_fuel_factors_table_gives_a_stops_bytes(self):
        self.assertEqual(pc.table_bytes(100, 709), (130, 128, 130, 128))
        self.assertEqual(pc.table_bytes(101, 1318), (128, 138, 134, 128))
        self.assertIsNone(pc.table_bytes(None, 0))
        self.assertIsNone(pc.table_bytes(1, 0))

    def test_the_fit_is_printed_with_each_stop_left_out(self):
        out = io.StringIO()
        pc.report_fit(out=out)
        text = out.getvalue()
        self.assertIn("without  100", text)
        self.assertIn("level bytes in both pairs", text)
        self.assertIn("each contrast with a gain of its own", text)


class Dips(unittest.TestCase):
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
