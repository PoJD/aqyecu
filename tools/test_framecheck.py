import unittest

from framecheck import check, damaged


def frames(n, step_ms=10):
    """A clean run: 0x280 and 0x1A0 in turn, every step_ms, stamps wrapping."""
    out = []
    t = 0
    for i in range(n):
        ident = "280" if i % 2 else "1A0"
        out.append(f"t{ident}8{i % 256:02X}00000000000000{t % 60000:04X}")
        t += step_ms
    return out


class TestFrameCheck(unittest.TestCase):
    def test_a_clean_capture(self):
        r = check(["# host clock at the first frame: x"] + frames(2000))
        self.assertFalse(damaged(r))
        self.assertGreater(r["frames"], 1000)

    def test_the_chargers_damage(self):
        # the lines 20/12's trials held without the ground
        bad = ["t6B1E238A000A00000000CD59",          # length E: malformed
               "T12345678800",                         # an extended frame
               "t0B13010203A000"]                       # 0x0B1: not this bus
        lines = frames(1000) + bad + frames(1000)[500:]
        lines.insert(800, lines[799])                  # a line twice
        r = check(lines)
        self.assertTrue(damaged(r))
        self.assertEqual(len(r["malformed"]), 1)
        self.assertEqual(len(r["rRT"]), 1)
        self.assertEqual(len(r["twice"]), 1)
        self.assertEqual(r["odd_ids"], {"0B1"})

    def test_the_key_on_burst_is_skipped(self):
        burst = ["t0503000000" + "0000"] * 3            # in the first seconds
        self.assertFalse(damaged(check(burst + frames(2000))))

    def test_the_ecus_frames_and_0x200_are_the_bus(self):
        lines = frames(1000)
        lines[600] = "t6B28010203040506070807D0"
        lines[700] = "t200301C080" + lines[700][-4:]
        lines[800] = "t6B38021A1B1C1D1E1F3207D0"      # `...-tel7`'s front probe
        self.assertFalse(damaged(check(lines)))


if __name__ == "__main__":
    unittest.main()
