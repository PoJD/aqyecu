import unittest

import canlog
import framecheck  # noqa: E402
from framecheck import STAMP_WRAP, check, damaged


def frames(n, step_ms=10):
    """A clean run: 0x280 and 0x1A0 in turn, every step_ms, stamps wrapping."""
    out = []
    t = 0
    for i in range(n):
        ident = "280" if i % 2 else "1A0"
        out.append(f"t{ident}8{i % 256:02X}00000000000000{t % STAMP_WRAP:04X}")
        t += step_ms
    return out


class TestFrameCheck(unittest.TestCase):
    def test_a_clean_capture(self):
        r = check(["# host clock at the first frame: x"] + frames(2000))
        self.assertFalse(damaged(r))
        self.assertGreater(r["frames"], 1000)

    def test_the_stamp_turns_where_the_decoders_does(self):
        """One clock (the audit's D01.1): the counter reaches 60,000."""
        self.assertEqual(STAMP_WRAP, canlog.TIMESTAMP_WRAP_MS)
        self.assertFalse(damaged(check([f"t28080000800C00000000{t % 60001:04X}"
                                        for t in range(59000, 63000, 10)])))

    def test_the_chargers_damage(self):
        # the lines 20/12's trials held without the ground
        bad = ["t6B1E238A000A00000000CD59",          # length E: malformed
               "T12345678800",                         # an extended frame
               "t0B13010203270B"]                       # 0x0B1: not this bus, on the bus running
        lines = frames(1000) + bad + frames(2000)[1000:]   # the bus running on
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

    def test_the_key_off_and_on_within_a_capture(self):
        # 21/12/2026: two lines of 0x050 broken as the key went off, a
        # silence of 7.7 s, the bus again -- the key's, not the adapter's
        before = frames(1000)                      # to 9,990 ms
        broken = ["t058400591049270F", "t0574005920792712"]
        after = [ln[:-4] + f"{(int(ln[-4:], 16) + 17700) % 60000:04X}"
                 for ln in frames(1000)]
        r = check(before + broken + after)
        self.assertFalse(damaged(r))
        self.assertEqual(len(r["key"]), 2)
        # the same line with the bus running on is the adapter's
        lines = frames(2000)
        r = check(lines[:1000] + broken[:1] + lines[1000:])
        self.assertTrue(damaged(r))

    def test_a_testers_session(self):
        # 21/12/2026: VCDS at the airbag unit: 0x200, its answer, the channel
        lines = frames(3000)
        lines[1000] = "t200305C080" + lines[1000][-4:]
        lines[1001] = "t205300D0A5" + lines[1001][-4:]
        lines[1011] = "t7806A0036DAD45CA" + lines[1011][-4:]
        lines[1061] = "t7806A0036DAD45CA" + lines[1061][-4:]
        r = check(lines)
        self.assertFalse(damaged(r))
        self.assertEqual(len(r["tester"]), 3)
        # in pieces, the session carried from one to the next
        carry = {}
        check(lines[:1005], skip=0.0, carry=carry)
        self.assertFalse(damaged(check(lines[1005:], skip=0.0, carry=carry)))
        # the channel's identifier long after the session is the adapter's
        lines[2900] = "t7806A0036DAD45CA" + lines[2900][-4:]
        self.assertTrue(damaged(check(lines)))

    def test_the_ecus_frames_and_0x200_are_the_bus(self):
        lines = frames(1000)
        lines[600] = "t6B28010203040506070807D0"
        lines[700] = "t200301C080" + lines[700][-4:]
        lines[800] = "t6B38021A1B1C1D1E1F3207D0"      # `...-tel7`'s front probe
        self.assertFalse(damaged(check(lines)))

    def test_a_filtered_capture_against_one_without(self):
        old = {"280": 95.0, "480": 20.0, "6B6": 11.0, "520": 1.4, "4A0": 115.0}
        whole = lambda new: [k for k, _, _, ok in framecheck.against(new, old) if not ok]
        good = {"280": 100.0, "480": 99.0, "6B6": 21.0, "520": 0.7}   # `kept`, 28/12/2026
        self.assertEqual(whole(good), [])                  # 0x4A0 is no fixture's
        self.assertEqual(whole({**good, "6B6": 8.4}), ["6B6"])        # `split`
        self.assertEqual(whole({k: v for k, v in good.items() if k != "520"}), ["520"])
        r, span = framecheck.rates(frames(1000), skip=0.0)
        self.assertGreater(span, 0)
        self.assertTrue(set(r) <= framecheck.BUS_IDS)


if __name__ == "__main__":
    unittest.main()
