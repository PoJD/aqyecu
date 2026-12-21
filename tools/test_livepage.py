"""livepage.py's State: what the page shows of 0x6B2 (the audit's A015.3)."""
import os
import sys
import unittest

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ecu")]

import canlog    # noqa: E402
import livepage  # noqa: E402
import m59tel    # noqa: E402


class TheFour(unittest.TestCase):
    B = (128, 138, 134, 128)                       # firing order 1, 3, 4, 2

    def status(self, release=2, corrupt=False):
        data = bytearray(m59tel.state6(self.B, m59tel.SRC_SAVED, release, 0, True))
        data[-1] ^= int(corrupt)
        return bytes(data)

    def test_a_status_with_its_crc_wrong_is_never_shown_as_the_four(self):
        st = livepage.State()
        st.feed(canlog.Frame(0, 0x6B2, self.status(corrupt=True)), 0.0)
        self.assertIsNone(st.snapshot(0.0)["four"])
        st.feed(canlog.Frame(100, 0x6B2, self.status()), 0.1)
        four = st.snapshot(0.1)["four"]
        self.assertEqual((four["source"], four["bytes"], four["display"], four["crc_bad"]),
                         ("SAVED", [128, 128, 138, 134], 1164, 1))
        # a wrong one later leaves the whole one shown, and is counted
        other = bytearray(m59tel.state6((130, 128, 130, 128), m59tel.SRC_SAVED, 2, 0, True))
        other[-1] ^= 1
        st.feed(canlog.Frame(200, 0x6B2, bytes(other)), 0.2)
        four = st.snapshot(0.2)["four"]
        self.assertEqual((four["display"], four["crc_bad"]), (1164, 2))


if __name__ == "__main__":
    unittest.main()
