"""livepage.py's State: what the page shows of 0x6B2 (the audit's A015.3, A017.2)."""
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
                         ("SAVED", [128, 128, 138, 134], 5555, 1))
        # a wrong one later leaves the whole one shown, and is counted
        other = bytearray(m59tel.state6((130, 128, 130, 128), m59tel.SRC_SAVED, 2, 0, True))
        other[-1] ^= 1
        st.feed(canlog.Frame(200, 0x6B2, bytes(other)), 0.2)
        four = st.snapshot(0.2)["four"]
        self.assertEqual((four["display"], four["crc_bad"]), (5555, 2))

    def test_every_releases_own_four_is_found(self):
        """A release whose recipe is a spark recipe (release 7: the
        released-pedal table moved on release 6) has the own four of the
        recipe it stands on."""
        own = {int(k): livepage.own_four(e["recipe"])
               for k, e in livepage.RELEASES.items()}
        self.assertEqual(own[6], [128, 128, 138, 134])
        self.assertEqual(own[7], own[6])
        self.assertNotIn(None, own.values())
        self.assertIsNone(livepage.own_four(None))
        self.assertIsNone(livepage.own_four("no-such-recipe"))

    def burst(self, st, t, rpm=800.0):
        q = int(rpm * 4)
        st.feed(canlog.Frame(round(t * 1000) & 0xFFFF, 0x280,
                             bytes((0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0))), t)

    def test_the_windows_step_is_read_less_the_target(self):
        # release 7's window at the car, 22/12/2026: 2 is fed, and from 4,
        # not from 1, which rests under it by its target
        self.assertEqual(livepage.own_target(
            livepage.RELEASES["7"]["recipe"]), {1: -0.3, 3: -0.3})
        self.assertEqual(livepage.own_target(livepage.RELEASES["6"]["recipe"]), {})
        w = livepage.TrimWindow()
        for c, v in ((1, -0.32), (2, 0.68), (3, -0.26), (4, -0.08)):
            w.acc[c], w.cnt[c] = v, 1
        plain, less = w.state(), w.state({1: -0.3, 3: -0.3})
        self.assertEqual((plain["hi"], plain["lo"], plain["gap"]), (2, 1, 1.0))
        self.assertEqual((less["hi"], less["lo"], less["gap"]), (2, 4, 0.76))
        self.assertEqual(less["means"], plain["means"])

    def test_a_status_that_stops_coming_is_shown_lost_with_its_age(self):
        """The audit's A017.2: the last whole status stays on the page,
        with its age, and is marked lost once the engine has run past
        `ecuframe.STATUS_LOST_S` without another."""
        limit = livepage.ecuframe.STATUS_LOST_S
        st = livepage.State()
        st.feed(canlog.Frame(0, 0x6B2, self.status(release=5)), 0.0)
        for k in range(1, 401):                       # four seconds of the engine running
            self.burst(st, k / 100.0)
        four = st.snapshot(4.0)["four"]
        self.assertEqual((four["age"], four["ran"], four["lost"]), (4.0, 4.0, False))
        for k in range(401, 701):                     # ... and seven
            self.burst(st, k / 100.0)
        four = st.snapshot(7.5)["four"]               # the page asks half a second later
        self.assertEqual((four["age"], four["ran"], four["lost"]), (7.5, 7.0, True))
        self.assertGreater(four["ran"], limit)
        self.assertEqual(four["display"], 5555)       # the last said, still shown
        # one with its CRC wrong is heard and not read: still lost
        st.feed(canlog.Frame(7010, 0x6B2, self.status(release=5, corrupt=True)), 7.01)
        four = st.snapshot(7.02)["four"]
        self.assertEqual((four["lost"], four["crc_bad"]), (True, 1))
        # a whole one again: fresh
        st.feed(canlog.Frame(7020, 0x6B2, self.status(release=5)), 7.02)
        self.burst(st, 7.03)
        four = st.snapshot(7.03)["four"]
        self.assertEqual((four["age"], four["ran"], four["lost"]), (0.0, 0.0, False))

    def test_a_key_cycle_ages_the_status_and_loses_nothing(self):
        st = livepage.State()
        st.feed(canlog.Frame(0, 0x6B2, self.status()), 0.0)
        for k in range(1, 3001):                      # thirty seconds stopped, the ignition on
            self.burst(st, k / 100.0, rpm=0.0)
        four = st.snapshot(30.0)["four"]
        self.assertEqual((four["age"], four["ran"], four["lost"]), (30.0, 0.0, False))
        # the bus silent for a minute (the key off), then the engine again
        self.burst(st, 90.0)
        self.burst(st, 90.01)
        four = st.snapshot(90.01)["four"]
        self.assertEqual((four["age"], four["lost"]), (90.0, False))
        self.assertLess(four["ran"], 0.02)


if __name__ == "__main__":
    unittest.main()
