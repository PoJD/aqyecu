"""loadaxis.py: D rebuilt as the ECU builds it, and the inversion that refuses."""
import os
import tempfile
import unittest

from loadaxis import (c00d_of, d0d5, divisor, field, invert, read, solve,
                      t9a_of, Sample)

HERE = os.path.dirname(os.path.abspath(__file__))
LOOP1 = os.path.join(HERE, "..", "test", "fixtures", "vcds", "vcds-loop1-006-003.csv")


class Divisor(unittest.TestCase):
    def test_the_curve_floors_between_its_points_and_holds_its_ends(self):
        self.assertEqual(d0d5(94), 128)
        self.assertEqual(d0d5(96), 127)       # 127.72
        self.assertEqual(d0d5(137), 122)
        self.assertEqual(d0d5(0), 138)
        self.assertEqual(d0d5(255), 117)

    def test_the_corner_at_unity_is_155(self):
        self.assertEqual(divisor(128, 94), 155)

    def test_loop1s_altitude_factor_gives_about_99(self):
        # 006.4 -35.2 % is C00D 83; 006.3 24 degC is 9A 96 or 97
        self.assertEqual(c00d_of(-35.2), 83)
        self.assertEqual(t9a_of(24.0), (96, 97))
        self.assertEqual(divisor(83, 96), 99)

    def test_c00d_is_clamped(self):
        self.assertEqual(divisor(10, 94), divisor(64, 94))
        self.assertEqual(divisor(250, 94), divisor(154, 94))


class Inversion(unittest.TestCase):
    def test_a_code_d_cannot_show_admits_nothing(self):
        # at D 99: 28 -> 72, 29 -> 74, so 73 is never shown
        self.assertEqual(field(28, 99), 72)
        self.assertEqual(field(29, 99), 74)
        self.assertEqual(invert(73, {99}), set())
        self.assertEqual(invert(74, {99}), {29})

    def test_a_saturated_field_reads_255(self):
        self.assertEqual(field(120, 99), 255)

    def test_a_sample_round_trips(self):
        s = Sample(0, 760, 28.9, 24.0, -35.2, None, None, None, None)
        got, ds = solve(s)
        self.assertEqual(ds, {99})
        self.assertEqual(got, {29})


class Reading(unittest.TestCase):
    def test_a_log_without_006_is_refused(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                         encoding="cp1250") as fh:
            fh.write("x\n\n\n,Skupina A:,'014,,,,\n,1,800,25.0,0,0\n")
        try:
            with self.assertRaises(ValueError):
                read(fh.name)
        finally:
            os.unlink(fh.name)

    @unittest.skipUnless(os.path.exists(LOOP1), "loop1's log")
    def test_loop1_inverts_with_five_rejections(self):
        samples = read(LOOP1)
        self.assertEqual(len(samples), 2728)
        rejected = sum(1 for s in samples if not solve(s)[0])
        self.assertEqual(rejected, 5)
        self.assertIsNotNone(samples[0].air)


if __name__ == "__main__":
    unittest.main()


def _write_capture(path, cells, n=400, rpm=800.0):
    import ecuframe
    m59tel = ecuframe.m59tel
    with open(path, "w") as fh:
        for k in range(n):
            ms = 1000 + 10 * k
            q = int(rpm * 4)
            c = cells(k)
            for cid, data in ((0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0))),
                              (m59tel.CAN_ID, m59tel.encode(k & 15, c)),
                              (m59tel.CAN_ID2, m59tel.encode2(k & 15, c))):
                fh.write(f"t{cid:03X}8{bytes(data).hex().upper()}{ms % 60000:04X}\n")


class FromTheFrames(unittest.TestCase):
    """A capture: A6 and D are the ECU's own, nothing is inverted, and the
    rebuild of D is held to the CA92 it sends."""

    def capture(self, cap):
        cells = lambda k: {"load": 30, "altitude": 126, "intake": 117,
                           "cap": cap, "air": 40, "plate": 4}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "97_idle_z1.txt")
            _write_capture(path, cells)
            return read(path)

    def test_the_ecus_own_a6_and_d(self):
        from loadaxis import rebuilt
        d = divisor(126, 117)
        ss = self.capture(100 * d + 37)
        self.assertTrue(ss)
        self.assertEqual(solve(ss[-1]), ({30}, {d}))
        self.assertAlmostEqual(ss[-1].load, field(30, d) * 0.39)
        self.assertAlmostEqual(ss[-1].alt, 100 * (126 - 128) / 128)
        self.assertEqual(rebuilt(ss), (len(ss), len(ss)))

    def test_a_d_the_rebuild_does_not_give_is_counted_out(self):
        from loadaxis import rebuilt
        ss = self.capture(100 * (divisor(126, 117) + 1))
        self.assertEqual(rebuilt(ss), (0, len(ss)))
