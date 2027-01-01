"""livepage.py's State: what the page shows of 0x6B2 (the audit's A015.3, A017.2),
of the tuning over CAN (0x6B6, a `...-tel9` image) and of the idle's air."""
import os
import re
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)),
                os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ecu")]

import canlog    # noqa: E402
import idleair   # noqa: E402
import idledips  # noqa: E402
import livepage  # noqa: E402
import m59bus    # noqa: E402
import m59img    # noqa: E402
import m59tel    # noqa: E402
import m59tune   # noqa: E402
import standready  # noqa: E402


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
        # release 11's own, in its -tel9 recipe over the maps it stands on
        self.assertEqual(own.get(11, [131, 127, 136, 134]), [131, 127, 136, 134])
        for k, four in own.items():
            c1, c3, c4, c2 = m59img.own_idle(k) or (four[0], four[2], four[3], four[1])
            self.assertEqual(four, [c1, c2, c3, c4], k)
        self.assertIsNone(livepage.own_four(None))
        self.assertIsNone(livepage.own_four("no-such-recipe"))

    def test_the_ecus_own_word_of_its_four_comes_before_the_recipes(self):
        """0x6B6's page 9 (release 11 on): what the page shows is counted from it once heard."""
        st = livepage.State()
        st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6((129, 138, 130, 127), m59tel.SRC_IMAGE, 21, 0, True))), 0.0)
        four = st.snapshot(0.0)["four"]
        self.assertEqual((four["own"], four["display"]), ([129, 127, 138, 130], 5555))
        page = m59bus.encode(m59bus.REST, 0, dict(page=m59bus.OWN_PAGE, own1=129, own2=127, own3=138, own4=131))
        self.assertEqual(livepage.busframes.fields_of(m59bus.REST, page)[1], livepage.busframes.PAGE + m59bus.OWN_PAGE)
        st.feed(canlog.Frame(100, m59bus.REST, page), 0.1)
        four = st.snapshot(0.1)["four"]
        self.assertEqual((four["own"], four["display"]), ([129, 127, 138, 131], 5554))

    def test_another_image_keeps_nothing_of_the_one_before(self):
        """The audit's A037.3c: release 21's pace stayed on the page under release 20's name."""
        st = livepage.State()
        said = lambda n, r, t: st.feed(canlog.Frame(n, 0x6B2, bytes(m59tel.state6(  # noqa: E731
            (129, 138, 130, 127), m59tel.SRC_IMAGE, r, 0, True))), t)
        said(0, 21, 0.0)
        st.feed(canlog.Frame(50, m59bus.REST, m59bus.encode(m59bus.REST, 0, dict(
            page=m59bus.OWN_PAGE, own1=129, own2=127, own3=138, own4=131))), 0.05)
        rec = m59tune.record({m59tune.PACE_CELL: 2}, kind=1, release=21, number=7, base=0)
        for k, page in enumerate(m59bus.TUNE_PAGES):
            st.feed(canlog.Frame(100 + 40 * k, m59bus.REST, m59bus.encode(m59bus.REST, k, {
                "page": page, **{f"tune{i}": rec[i] for i in range(14)}})), 0.1 + 0.04 * k)
        self.assertEqual(st.snapshot(0.2)["tune"]["record"]["pace"], 2)
        said(300, 21, 0.3)                                     # the same image again: kept
        self.assertEqual(st.snapshot(0.3)["tune"]["record"]["pace"], 2)
        said(400, 20, 0.4)
        now = st.snapshot(0.4)
        self.assertNotIn("record", now["tune"] or {})
        self.assertNotEqual(now["four"]["own"], [129, 127, 138, 131])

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

    def test_the_window_and_the_reach_are_the_releases_own(self):
        """Release 13 judges every 64 evaluations, from 0.5 of a unit, and
        goes six steps from the image's own four; to release 12 256, 0.3
        and four (`m59tel.trim_rule`)."""
        for release, of, dead, reach in ((12, 256, 0.3, 4), (13, 64, 0.5, 6), (6, 256, 0.3, 4)):
            st = livepage.State()
            st.feed(canlog.Frame(0, 0x6B2, self.status(release=release)), 0.0)
            four = st.snapshot(0.1)["four"]
            self.assertEqual((four["window"]["of"], four["window"]["dead"], four["reach"]),
                             (of, dead, reach), release)
        # a window of the old length half summed is not carried into the new rule's
        w = livepage.TrimWindow()
        w.made, w.acc[1], w.cnt[1] = 100, 3.0, 100
        w.of(13)
        self.assertEqual((w.N, w.made, w.cnt[1], w.REACH), (64, 0, 0, 6))
        w.made = 10
        w.of(13)
        self.assertEqual(w.made, 10)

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


class TheIdle(unittest.TestCase):
    """IdleHealth on the page is the display's: the converter's own walk over
    the same frames (idledips.IdleTrack)."""

    def test_the_figure_is_the_converters(self):
        path = os.path.join(idledips.FIXTURES, "09_idle_60s_z1.txt")
        st = livepage.State()
        frames = canlog.parse_file(path)
        t0 = frames[0].ts_ms
        first = None
        for f in frames:
            now = (f.ts_ms - t0) / 1000.0
            st.feed(f, now)
            if first is None and st.grade.index() is not None:
                first = now
        self.assertGreater(first, 8.0)      # 4 s to settle and two ticks of 2 s
        s = st.snapshot((frames[-1].ts_ms - t0) / 1000.0)
        self.assertEqual(s["ih"], idledips.health_summary(path)["idle_health"])
        track = idledips.idle_frames(frames, keep=True)
        rpm, _ = track.mean(track.steps[-1][0] - 60000)
        self.assertEqual(s["ih_min"], round(rpm * 50.0))


class TheKey(unittest.TestCase):
    """The capture followed over a key-off with the engine running to the end
    (23/12/2026: the first frame behind the silence, half of one, was shown as
    the adapter's damage)."""

    def follow(self, lines):
        st, stop = livepage.State(), threading.Event()
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x_z1.txt")
            with open(path, "w", encoding="ascii") as f:
                f.write("\n".join(lines) + "\n")
            th = threading.Thread(target=livepage.follow, args=(path, st, stop), daemon=True)
            th.start()
            for _ in range(200):
                if st.caught_up:
                    break
                time.sleep(0.02)
            stop.set()
            th.join(5)
        self.assertTrue(st.caught_up)
        return st

    @staticmethod
    def running(t0, t1):
        return [f"t28080000800C00000000{t % 60000:04X}" for t in range(t0, t1, 10)]

    BAD = "t07841FC5FF00"

    def test_a_broken_frame_first_behind_the_silence_is_the_keys(self):
        st = self.follow(self.running(0, 20000) + [f"{self.BAD}{50000:04X}"]
                         + self.running(50010, 58000))
        self.assertIsNone(st.damage_first)
        self.assertEqual(st.damage_start, 1)

    def test_the_same_frame_with_the_engine_running_is_damage(self):
        st = self.follow(self.running(0, 20000) + [f"{self.BAD}{20000:04X}"]
                         + self.running(20010, 28000))
        self.assertIsNotNone(st.damage_first)


class TheKnocks(unittest.TestCase):
    """A rise of the retard told apart as `ecuframe.knocks()` tells it, a
    frame at a time (the audit's A034.1). On `162` and `164` whole the two
    agree: knocks 0 / 1 / 6 / 0 with one put back, and 0 / 5 / 1 / 0 with
    four, where the rises are 0 / 2 / 6 / 0 and 0 / 9 / 1 / 0."""
    STEP = 4                                        # raw: one knock's 3.0 degCA at these speeds

    def setUp(self):
        self.k = livepage.Knocks()
        self.t = 0.0

    def test_the_minute_goes_by_the_rises_time_not_by_when_it_was_judged(self):
        """The audit's A035.8: cylinder 2 rises first and is judged last."""
        self.k._settle(3, "knock", 0.20)
        self.k._settle(2, "knock", 0.10)
        self.k.counts(60.15)
        self.assertEqual(self.k.minute, [(0.20, 3)])
        self.k.counts(60.21)
        self.assertEqual(self.k.minute, [])

    def run_to(self, t, load=140, **retard):
        """Page 0 every 100 ms and the retard every 40 ms up to `t`, at one load and one value."""
        while self.t < t - 1e-9:
            self.t = round(self.t + 0.04, 2)
            if int(self.t * 100) % 10 < 4:
                self.k.load(self.t, load)
            self.k.retard(2, self.t, retard.get("raw", self.raw))

    def counts(self, later=0.0):
        return self.k.counts(self.t + later)[2]

    def test_a_step_that_stands_is_a_knock_once_its_second_is_over(self):
        self.raw = 0
        self.run_to(2.0)
        self.raw = self.STEP
        self.run_to(2.5)
        self.assertEqual(self.counts(), [0, 0, 1, 0])           # pending
        self.run_to(3.2)
        self.assertEqual(self.counts(), [1, 0, 0, 0])
        self.assertEqual(self.counts(later=30), [1, 0, 0, 0])   # and never counted twice

    def test_a_first_step_given_back_within_the_second_is_a_value_put_back(self):
        self.raw = 0
        self.run_to(2.0)
        self.raw = self.STEP
        self.run_to(2.5)
        self.raw = self.STEP - 1                                # 0.75 degCA back after half a second
        self.run_to(4.0)
        self.assertEqual(self.counts(), [0, 1, 0, 0])

    def test_a_rise_as_the_load_comes_over_the_gate_is_a_value_put_back(self):
        self.raw = 0
        self.run_to(2.0, load=35)
        self.raw = self.STEP
        self.run_to(2.1, load=70)                               # the load under the gate 0.4 s before
        self.run_to(4.0, load=70)
        self.assertEqual(self.counts(), [0, 1, 0, 0])

    def test_a_rise_of_another_size_from_nought_is_a_value_put_back(self):
        self.raw = 0
        self.run_to(2.0)
        self.raw = 2                                            # 1.5 degCA: what `164` shows four times on cylinder 2
        self.run_to(4.0)
        self.assertEqual(self.counts(), [0, 1, 0, 0])

    def test_two_steps_over_lost_frames_are_one_rise_and_a_knock(self):
        self.raw = 0
        self.run_to(2.0)
        self.t += 0.3                                           # the adapter lost a third of a second
        self.raw = 2 * self.STEP
        self.run_to(4.0)
        self.assertEqual(self.counts(), [1, 0, 0, 0])

    def test_a_step_on_a_retard_already_held_is_a_knock(self):
        self.raw = 0
        self.run_to(2.0)
        self.raw = self.STEP
        self.run_to(2.6)
        self.raw = 2 * self.STEP
        self.run_to(5.0)
        self.assertEqual(self.counts(), [2, 0, 0, 0])

    def test_a_capture_that_ends_inside_the_second_leaves_it_pending(self):
        self.raw = 0
        self.run_to(2.0)
        self.raw = self.STEP
        self.run_to(2.2)
        self.assertEqual(self.counts(), [0, 0, 1, 0])

    def test_with_no_load_heard_the_rise_is_unjudged(self):
        self.k.retard(2, 0.0, 0)
        self.k.retard(2, 0.04, self.STEP)
        self.assertEqual(self.k.counts(5.0)[2], [0, 0, 0, 1])

    def test_the_state_carries_both_counts_and_the_page_says_rises(self):
        st = livepage.State()
        snap = st.snapshot(1.0)
        self.assertEqual(snap["knock_kinds"], [[0, 0, 0, 0]] * 4)
        self.assertEqual(snap["knocks_drive"], [0, 0, 0, 0])    # the raw rises, as every reader had them
        with open(os.path.join(os.path.dirname(os.path.abspath(livepage.__file__)), "livepage.html"),
                  encoding="utf-8") as f:
            page = f.read()
        self.assertIn('retard (nárůsty za minutu)', page)
        self.assertIn('retard (rises a minute)', page)
        self.assertNotIn("knocks a minute", page)
        self.assertNotIn("klepnutí za minutu", page)


class TheTuning(unittest.TestCase):
    """The spark and the fuel moved over CAN, as the driving view has them."""
    STEPS = {"full 4000": 2, "full 4600": 2, "full 5000": 1, "fuel 1 part": 1,
             "fuel 2 part": 2, "fuel 3 part": -1, "fuel 4 part": -2, "fuel 2 high": 4}

    def setUp(self):
        self.st, self.t = livepage.State(), 0.0
        self.st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(
            (128, 138, 134, 128), m59tel.SRC_IMAGE, 10, 0, True))), 0.0)

    def put(self, can_id, **cells):
        self.t += 0.02
        self.st.feed(canlog.Frame(round(self.t * 1000), can_id,
                                  m59bus.encode(can_id, 0, cells)), self.t)

    def record(self, release=10, halves=(7, 8), **more):
        names = m59tune.cell_names(20)
        rec = m59tune.record({names.index(n): v for n, v in self.STEPS.items()},
                             kind=1, release=release, number=6, base=1, **more)
        for page in halves:
            self.put(m59bus.REST, page=page, **{f"tune{k}": rec[k] for k in range(14)})

    def engine(self, rpm, load):
        q = int(rpm * 4)
        self.t += 0.01
        self.st.feed(canlog.Frame(round(self.t * 1000), 0x280,
                                  bytes((0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0))), self.t)
        self.put(m59bus.REST, page=0, load=100 * load, spark_all=70,
                 spark_tune=m59tune.spark_step(self.st.tune["cells"], int(rpm / 40), load)
                 if self.st.tune else 0)

    def shown(self):
        return self.st.snapshot(self.t)["tune"]

    def test_an_image_without_it_shows_none(self):
        self.assertIsNone(self.shown())

    def test_the_steps_the_spark_and_the_cells_at_work(self):
        self.record()
        self.engine(4300, 140)
        got = self.shown()
        self.assertEqual(got["record"]["full"], [0, 2, 2, 1, 0, 0])
        self.assertEqual(got["record"]["fuel"], [[1, 0, 0], [2, 0, 4], [-1, 0, 0], [-2, 0, 0]])
        self.assertEqual((got["record"]["kind"], got["record"]["number"], got["lost"]),
                         ("TEMP", 6, False))
        self.assertEqual((got["spark"], got["step"]), (19.5, 2))
        self.assertEqual((got["at_work"], got["fuel_step"]), ([0, 0, 1], [0, 4, 0, 0]))
        self.assertEqual((got["full_rpm"][1:], got["most"]),
                         ([3000, 4000, 4600, 5000, 5600, 6200], m59tune.SPARK_MOST))
        self.assertEqual(got["spark_load"], [m59tune.SPARK_FROM,
                                             m59tune.SPARK_FROM + m59tune.SPARK_SPAN])
        self.assertFalse(got["band"])
        self.engine(3480, 86)                     # between the maps, half-way each
        got = self.shown()
        self.assertEqual(got["at_work"], [0.5, 0.26, 0.24])
        self.assertAlmostEqual(got["fuel_step"][1], 0.5 * 2 + 0.5 * 0.48 * 4, delta=0.1)

    def test_from_release_21_the_dashpots_pace(self):
        self.st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(
            (128, 138, 134, 128), m59tel.SRC_IMAGE, 21, 0, True))), self.t)
        names = m59tune.cell_names(21)
        rec = m59tune.record({names.index("pace"): 2, names.index("fuel 2 part"): 2}, kind=1, release=21, number=7, base=1)
        for page in (7, 8):
            self.put(m59bus.REST, page=page, **{f"tune{k}": rec[k] for k in range(14)})
        self.engine(4300, 140)
        got = self.shown()
        self.assertEqual((got["paced"], got["record"]["pace"], got["on"]), (True, 2, True))
        self.assertEqual(got["record"]["fuel"][0], [0, 0, 0])     # no fuel of cylinder 1's
        self.assertEqual((got["at_work"][2], got["fuel_step"]), (0, [0, 0, 0, 0]))
        self.engine(2400, 60)
        self.assertEqual(self.shown()["fuel_step"], [0, 2, 0, 0])
        with open(os.path.join(os.path.dirname(os.path.abspath(livepage.__file__)), "livepage.html"),
                  encoding="utf-8") as f:
            self.assertIn("r.pace", f.read())

    def test_from_release_16_the_middle_cell_is_the_cylinders_spark(self):
        self.record()
        self.engine(4300, 140)
        self.assertFalse(self.shown()["cyl"])                     # release 10: the fuel to 3,000 rpm
        self.st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(
            (128, 138, 134, 128), m59tel.SRC_IMAGE, 16, 0, True))), self.t)
        steps = dict(self.STEPS, **{"cyl 4": 3})
        names = m59tune.cell_names(16)
        rec = m59tune.record({names.index(n): v for n, v in steps.items()}, kind=1, release=16, number=7, base=1)
        for page in (7, 8):
            self.put(m59bus.REST, page=page, **{f"tune{k}": rec[k] for k in range(14)})
        self.engine(4300, 140)
        got = self.shown()
        self.assertTrue(got["cyl"])
        self.assertEqual(got["record"]["fuel"][3], [-2, 3, 0])    # cylinder 4: part, its spark, high
        each = got["each"]                                        # each cylinder's spark, with the common one
        self.assertEqual((each["own"], each["rpm"]), ([0, 0, 0, 3], list(m59tune.SPARK_FULL_RPM)))
        cells = self.st.tune["cells"]
        self.assertEqual([b - a for a, b in zip(each["full"][0], each["full"][3])], [0, 3, 3, 3, 3, 3])
        self.assertEqual(each["full"][0], [cells[k] for k in range(6)])
        self.assertEqual(each["now"][3] - each["now"][0], 3)
        self.assertAlmostEqual(each["deg"][3] - each["deg"][0], 2.25, delta=0.11)
        self.assertEqual(got["at_work"][1], 1)                    # whole from 4,000 rpm and a load of 138
        self.engine(3480, 140)
        self.assertEqual(self.shown()["at_work"][1], round(3 / 7, 2))    # fading in from 3,000 rpm
        self.engine(2500, 140)
        self.assertEqual(self.shown()["at_work"][1], 0)

    def test_the_band_the_fuel_is_read_in_wants_the_loop(self):
        self.record()
        for rpm, load, loop, band in ((2300, 55, 1, True), (2300, 55, 0, False),
                                      (2900, 55, 1, False), (2300, 90, 1, False)):
            self.put(m59bus.FAST, maf=900, spark=70, loop=loop, **{"lambda": 0x8000})
            self.engine(rpm, load)
            self.assertEqual(self.shown()["band"], band, (rpm, load, loop))
        self.engine(2300, 55)
        self.assertEqual(self.shown()["fuel_step"], [1, 2, -1, -2])

    def test_the_compressions_view_is_teethscans_reading(self):
        """Release 19's page 12 (*the owner*, 30/12/2026): None without the
        page; with it the cut's flag, the band, and each pair as
        `teethscan.py` reads the frames."""
        self.assertIsNone(self.st.snapshot(self.t)["teeth"])
        self.engine(2000, 14)
        sums = {0: [0, 0, 0, 0], 1: [0, 0, 0, 0]}
        for k in range(60):
            p = k & 1
            sums[p] = [sums[p][0] + (8 * 40 if p else 8 * 5) & 0xFFFF, sums[p][1] + 8 * 5 & 0xFFFF,
                       sums[p][2] + 8 & 0xFF, sums[p][3] + 8 & 0xFF]
            self.t += 0.46
            self.engine(2000, 14)
            self.put(m59bus.REST, page=m59bus.TEETH_PAGE, teeth_at=p | 2, teeth_first=sums[p][0],
                     teeth_second=sums[p][1], teeth_first_n=sums[p][2], teeth_second_n=sums[p][3])
        c = self.st.snapshot(self.t)["teeth"]
        self.assertEqual((c["cut"], c["band"], c["enough"]), (True, True, livepage.teethscan.ENOUGH))
        one, two = c["pairs"]
        self.assertEqual(((one["first"], one["second"]), (two["first"], two["second"])), ((1, 4), (3, 2)))
        self.assertEqual((one["us"], two["us"]), (0.0, 35.0))
        self.assertEqual(one["n"], [232, 232])
        self.assertEqual((one["verdict"], two["verdict"]), ("not enough", "not enough"))
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        for want in ('data-v="comp"', "function compression(s)", "body.comp .comp-only"):
            self.assertIn(want, page)

    def test_its_view_comes_by_itself_only_while_a_tuning_stands(self):
        """The owner, 27/12/2026: on the image's own it is the driving view,
        with the misfires."""
        rec = m59tune.record({}, kind=0, release=10, number=0, base=0)
        for page in (7, 8):
            self.put(m59bus.REST, page=page, **{f"tune{k}": rec[k] for k in range(14)})
        self.assertEqual((self.shown()["record"]["kind"], self.shown()["on"]), ("DEFAULT", False))
        self.record()
        self.assertTrue(self.shown()["on"])
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            self.assertIn('s.tune && s.tune.on ? "tune" : "drive"', fh.read())

    def test_release_17_s_own_set_is_no_tuning_that_stands(self):
        """Each cylinder's own spark is the image's default there: the driving
        view on it, the tuning's as soon as a cell is another or it is kept."""
        self.st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(
            (129, 138, 130, 127), m59tel.SRC_IMAGE, 17, 0, True))), self.t)
        num, cells = livepage.m59img.own_tune(17)

        def put(cells, kind, base):
            rec = m59tune.record(list(cells), kind=kind, release=17, number=0, base=base)
            for page in (7, 8):
                self.put(m59bus.REST, page=page, **{f"tune{k}": rec[k] for k in range(14)})
            return self.shown()
        got = put(cells, m59tune.DEFAULT, num)
        self.assertEqual((got["record"]["set"], got["on"]), (1, False))
        self.assertEqual(got["each"]["own"], [3, -2, -1, 2])
        back = list(cells)
        back[m59tune.cell_of("cyl", 1)] -= 1
        self.assertTrue(put(back, m59tune.TEMP, num)["on"])
        self.assertTrue(put(cells, m59tune.KEPT, num)["on"])
        self.assertTrue(put([0] * m59tune.CELLS, m59tune.TEMP, 0)["on"])      # nought is a set asked for there

    def test_a_step_the_sparks_sum_held_back_reads_nought(self):
        """From the code's version 7 the byte is `WITHHELD` for the one pass
        in which a step earlier was held back at the guard: never 64 steps."""
        self.st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(
            (129, 138, 130, 127), m59tel.SRC_IMAGE, 17, 0, True))), self.t)
        self.record(release=17)
        self.put(m59bus.REST, page=0, spark_tune=1)
        self.assertEqual(self.shown()["step"], 1)
        self.put(m59bus.REST, page=0, spark_tune=m59tune.WITHHELD)
        self.assertEqual(self.shown()["step"], 0)

    def test_the_range_asked_for_is_green_on_the_driving_view(self):
        """The owner, 27/12/2026: seen without looking at the laptop."""
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        for said in ('tout:"MIMO:", tband:"V PÁSMU"', 'tout:"OUTSIDE:", tband:"IN THE BAND"',
                     'class="panel r1 w2 drive-only tune-too comp-too" id="p_ride"><div id="ride" class="band">',
                     '$("claude").classList.toggle("in", ride === 1)'):
            self.assertIn(said, page)

    def test_with_the_engine_running_what_is_unread_is_lost_in_seconds(self):
        """The audit's A025.2: the half minute is the stopped engine's, where
        the adapter misses pages; running, the setting and the steps are
        the last known after `TUNE_RUN_S`, counted from the engine's start."""
        def run(rpm, seconds):
            until = self.t + seconds
            while self.t < until:
                self.engine(rpm, 55 if rpm else 0)
            s = self.st.snapshot(self.t)
            return s["tune"]["lost"], self.st.law(self.t)["lost"]

        def pages():
            self.record(release=14)
            self.put(m59bus.REST, page=9, trial_now=49, trial_block=0)

        self.st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(
            (129, 138, 130, 127), m59tel.SRC_IMAGE, 14, 0, True))), 0.0)
        pages()
        self.assertEqual(run(2300, livepage.TUNE_RUN_S - 1), (False, False))
        self.assertEqual(run(2300, 2), (True, True))
        self.assertEqual(self.shown()["fuel_step"], [1, 2, -1, -2])     # the last known, said lost
        self.assertGreater(self.shown()["age"], livepage.TUNE_RUN_S)
        pages()
        self.assertEqual(run(2300, 1), (False, False))
        self.assertEqual(run(0, 20), (False, False))                    # stopped: the half minute
        self.assertEqual(run(800, livepage.TUNE_RUN_S - 1), (False, False))   # from the start on
        self.assertEqual(run(800, 2), (True, True))
        pages()
        self.assertEqual(run(0, livepage.TUNE_LOST_S + 1), (True, True))

    def test_what_ran_out_stays_lost_over_a_stop_and_a_start(self):
        """The audit's A026.1: the limit is the engine's state's, and a
        record that had run out came back as the engine stopped (the half
        minute) and again as it started (the five seconds counted from the
        start) with nothing heard. Lost stays lost until that record itself
        is read anew -- also where the page was not asked before the turn."""
        def run(rpm, seconds, ask=True):
            until = self.t + seconds
            while self.t < until:
                self.engine(rpm, 55 if rpm else 0)
            if ask:
                return self.st.snapshot(self.t)["tune"]["lost"], self.st.law(self.t)["lost"]

        def tuning():
            self.record(release=14)

        def setting():
            self.put(m59bus.REST, page=9, trial_now=49, trial_block=0)

        self.st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(
            (129, 138, 130, 127), m59tel.SRC_IMAGE, 14, 0, True))), 0.0)
        tuning(), setting()
        self.assertEqual(run(2300, livepage.TUNE_RUN_S + 1), (True, True))
        self.assertEqual(run(0, 1), (True, True))             # the stop brings nothing back
        self.assertEqual(run(0, livepage.TUNE_LOST_S), (True, True))
        self.assertEqual(run(800, 1), (True, True))           # nor the start
        self.assertGreater(self.shown()["age"], livepage.TUNE_LOST_S)
        setting()                                             # each by its own reading alone
        self.assertEqual(run(800, 1), (True, False))
        self.record(release=14, halves=(8,))                  # half a record is none
        self.assertEqual(run(800, 1), (True, False))
        tuning()
        self.assertEqual(run(800, 1), (False, False))
        # run out with the engine running and the page not asked until it has stopped
        run(2300, livepage.TUNE_RUN_S + 1, ask=False)
        self.assertEqual(run(0, 1), (True, True))
        # the start's allowance holds for what had not run out: heard stopped, the
        # five seconds from the start on
        tuning(), setting()
        self.assertEqual(run(0, 20), (False, False))
        self.assertEqual(run(800, livepage.TUNE_RUN_S - 1), (False, False))
        self.assertEqual(run(800, 2), (True, True))
        # and a key off, the bus silent, is a stop like any other
        tuning(), setting()
        run(2300, livepage.TUNE_RUN_S + 1, ask=False)
        self.st.silence()
        self.assertEqual((self.shown()["lost"], self.st.law(self.t)["lost"]), (True, True))

    def test_a_record_that_does_not_add_up_is_never_shown_and_said_lost(self):
        self.record(release=9)                    # another release's sum
        self.assertIsNone(self.shown()["record"])
        self.t += livepage.TUNE_LOST_S + 0.1
        self.assertTrue(self.shown()["lost"])
        self.record()
        self.assertEqual((self.shown()["lost"], self.shown()["record"]["number"]), (False, 6))
        self.record(halves=(8,))                  # half of one: passed over
        self.assertEqual(self.shown()["record"]["number"], 6)

    def test_the_guard_fallen_is_said(self):
        self.record(fell=True)
        self.assertTrue(self.shown()["record"]["fell"])

    def test_the_page_has_each_word_in_both_languages(self):
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        words = page[page.index("const T = {"):page.index("}[LANG];")]
        cs, en = words.split("\n  en: ")
        used = set(re.findall(r"\bT\.(\w+)", page)) | set(re.findall(r'data-t="(\w+)"', page))
        for name in used:
            for text in (cs, en):
                self.assertRegex(text, rf"\b{name}:")


class TheOrderOfTwoSettings(unittest.TestCase):
    """The page's A and B while the ECU changes between them (the owner,
    26/12/2026), and nothing there with no order running."""

    class Track:
        """A track whose steps are 1 rpm in A's blocks and 2 in B's."""
        def mean(self, a, b):
            n = max(0, round((b - a) / 40))
            block = int(a // 25600)
            return (2.0 if livepage.m59try.turn(block) else 1.0), n

    def feed(self, blocks, seconds=25.6):
        t, trial = livepage.m59try, livepage.Trial()
        one, two = t.parse("tooth48"), t.parse("tooth48+early30")
        for k in range(round(blocks * seconds / 0.4)):
            n = int(k * 0.4 // seconds)
            trial.page(k * 0.4, t.read(t.RUNS | (two if t.turn(n) else one), n << 2))
        return trial

    def test_each_block_goes_to_its_own_setting(self):
        got = self.feed(4).read(self.Track())
        self.assertEqual(got["names"], ["tooth48", "tooth48+early30"])
        self.assertEqual(got["blocks"], [(0, 0, 50.0), (1, 1, 100.0), (2, 1, 100.0), (3, 0, 50.0)])
        self.assertEqual(got["means"], [50.0, 100.0])

    def test_a_block_just_begun_has_no_figure(self):
        got = self.feed(1.1).read(self.Track())
        self.assertEqual(got["blocks"][-1], (1, 1, None))

    def test_the_order_over_and_no_order_show_nothing(self):
        trial = self.feed(2)
        trial.page(60.0, livepage.m59try.read(49, 8))
        self.assertIsNone(trial.read(self.Track()))
        self.assertIsNone(livepage.Trial().read(self.Track()))


class TheOrdersOwnReading(unittest.TestCase):
    """`abtest.py`'s reading of the order under the blocks, and a message
    that counts by itself (F16, *the owner*, 25/12/2026: the page as it was
    on the night of the orders)."""

    def test_the_order_is_read_while_it_runs_and_once_more_behind_its_end(self):
        state, stop = livepage.State(), threading.Event()
        got = {"names": ["tooth48", "tooth48+early30"], "pairs": 3, "rows": [],
               "verdict": "more", "last": "NOT ENOUGH YET"}
        calls = []

        def run(cmd, **kw):
            calls.append(cmd)
            if len(calls) == 1:
                state.trial.blocks = []                 # the order ends behind the first reading
            elif len(calls) == 2:
                stop.set()
            return mock.Mock(stdout=livepage.json.dumps(got))

        state.trial.blocks = [[0, 49, 0.0, 20.0]]
        with mock.patch.object(livepage.subprocess, "run", run):
            livepage.orders("cap_z1.txt", "cs", state, stop, every=0.01)
        self.assertEqual(len(calls), 2)                 # running, and the whole order once
        self.assertEqual([os.path.basename(x) for x in calls[0][1:3]], ["abtest.py", "cap_z1.txt"])
        self.assertEqual(calls[0][3:], ["--lang", "cs", "--json"])
        self.assertEqual((state.order["last"], state.order["runs"]), ("NOT ENOUGH YET", False))
        self.assertIs(state.snapshot(0.0)["order"], state.order)

    def test_nothing_is_run_with_no_order_and_an_old_reading_goes(self):
        state, stop = livepage.State(), threading.Event()
        state.order = {"last": "B IS CALMER", "at": time.time() - livepage.ORDER_KEEP_S - 1}
        with mock.patch.object(livepage.subprocess, "run") as run, \
                mock.patch.object(stop, "wait", lambda s: stop.set()):
            livepage.orders("cap_z1.txt", "en", state, stop)
        run.assert_not_called()
        self.assertIsNone(state.order)

    def test_a_reading_that_cannot_be_made_shows_nothing(self):
        state, stop = livepage.State(), threading.Event()
        state.trial.blocks = [[0, 49, 0.0, 20.0]]
        with mock.patch.object(livepage.subprocess, "run",
                               return_value=mock.Mock(stdout="Traceback")), \
                mock.patch.object(stop, "wait", lambda s: stop.set()):
            livepage.orders("cap_z1.txt", "en", state, stop)
        self.assertIsNone(state.order)

    def test_the_page_draws_it(self):
        with open(os.path.join(os.path.dirname(livepage.__file__), "livepage.html"),
                  encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("function orderText(o)", page)
        self.assertIn("orderText(s.order)", page)
        self.assertEqual(page.count("opairs:"), 2)
        self.assertEqual(page.count('class="panel no-order"'), 2)       # the spark's tile and its neighbour
        self.assertIn('classList.toggle("order", !!s.order)', page)

    def test_a_pull_is_counted_once_it_has_lasted(self):
        s = livepage.State()
        s.rpm = 4000.0
        for k in range(540):                            # a lift at 3 s for 0.2 s
            thr = 100 if 300 <= k < 320 else 250
            s._pull(thr, k / 100)
        self.assertEqual(len(s.pulls), 1)               # 3 s held: one; then 2.2 s: not yet
        self.assertAlmostEqual(s.pulls[0], livepage.PULL_S, delta=0.02)
        for k in range(540, 900):
            s._pull(250, k / 100)
        self.assertEqual(len(s.pulls), 2)               # counted once, however long it lasts
        s.rpm = 0.0
        s._pull(250, 10.0)                              # the pedal to the floor, the engine stopped
        s._pull(250, 20.0)
        self.assertEqual(len(s.pulls), 2)

    def test_the_touches_of_a_stop_are_counted(self):
        s = livepage.State()
        s.claude = {"text": "plyn {touches 2}", "at": 0.0}
        s.rpm = 1700.0
        s._touch(1.0)                                   # the car moves: none
        self.assertEqual(s.said(1.0, wall=1.0)["text"], "plyn 0/2")
        s.stop_since = 2.0
        for t, rpm in enumerate((800, 1500, 1700, 1200, 1500, 900, 1450, 800), 3):
            s.rpm = float(rpm)                          # 1,200 is not back at the idle: one touch still
            s._touch(float(t))
        self.assertEqual(s.said(11.0, wall=11.0)["text"], "plyn 2/2 ✓")
        s.stop_since = None                             # driven off: the next stop counts anew
        s._touch(12.0)
        self.assertEqual(s.said(12.0, wall=12.0)["text"], "plyn 0/2")

    def test_a_message_counts_by_itself(self):
        s = livepage.State()
        self.assertIsNone(s.said(0.0))
        s.claude = {"text": "Stůj ještě {stop 25}, pak {pulls 3} tahy; pauza {left 5}. {pulls}",
                    "at": 1000.0}
        # the car moves: no stop to count
        self.assertEqual(s.said(50.0, wall=1060.0)["text"],
                         "Stůj ještě –, pak 0/3 tahy; pauza 4:00. 0")
        s.stop_since = 100.0
        self.assertIn("Stůj ještě 20:00,", s.said(400.0, wall=1060.0)["text"])
        self.assertIn("Stůj ještě 0:00 ✓,", s.said(100.0 + 26 * 60, wall=1060.0)["text"])
        self.assertIn("pauza 0:00 ✓.", s.said(400.0, wall=1000.0 + 301)["text"])
        # two pulls behind the message, one before it; the capture's 500 s is the clock's 1,200
        s.host_at, s.t_at, s.caught_up = 1200.0, 500.0, True
        s.pulls = [200.0, 350.0, 480.0]                 # 900, 1,050 and 1,180 on the clock
        self.assertIn("pak 2/3 tahy", s.said(500.0, wall=1200.0)["text"])
        s.pulls.append(499.0)
        got = s.said(500.0, wall=1200.0)
        self.assertIn("pak 3/3 ✓ tahy", got["text"])
        self.assertTrue(got["text"].endswith(" 3"))
        self.assertEqual(got["at"], 1000.0)             # the sound goes by this, not by the text
        self.assertEqual(s.claude["text"].count("{"), 4)            # the file's text is kept
        self.assertEqual(s.snapshot(500.0)["claude"]["at"], 1000.0)
        # a text without a token is as it was
        s.claude = {"text": "V PÁSMU {x}", "at": 1.0}
        self.assertEqual(s.said(0.0)["text"], "V PÁSMU {x}")


class TheStopsMinutes(unittest.TestCase):
    """The standing idle minute by minute, where no order runs."""

    class Track:
        def mean(self, a, b):
            return 0.6, 100

    def test_a_minute_closes_and_the_running_one_is_first(self):
        m, track = livepage.Minutes(), self.Track()
        for s in range(131):
            m.stop(float(s), True, track)
            for q in (3200, 3167, 3200, 3168):      # one fall over 8 rpm, one of 8 alone
                m.speed(q)
            m.rough(2, 0.5)
        m.misfires(3)
        got = m.read(131.0, track)
        self.assertEqual([r["n"] for r in got], [3, 2, 1])
        self.assertEqual([r["falls"] for r in got], [11, 60, 60])
        self.assertEqual([r["misf"] for r in got], [3, 0, 0])
        self.assertEqual(got[1]["rough"], [None, 0.5, None, None])
        self.assertEqual(got[1]["ih"], 30)

    def test_driving_shows_none_and_a_new_stop_begins_anew(self):
        m, track = livepage.Minutes(), self.Track()
        for s in range(70):
            m.stop(float(s), True, track)
        m.stop(70.0, False, track)
        self.assertIsNone(m.read(70.0, track))
        m.stop(80.0, True, track)
        self.assertEqual([r["n"] for r in m.read(81.0, track)], [1])

    def test_no_more_rows_than_fit(self):
        m, track = livepage.Minutes(), self.Track()
        for s in range(0, 900, 5):
            m.stop(float(s), True, track)
        self.assertEqual(len(m.read(900.0, track)), m.KEPT)


class TheIdlesAir(unittest.TestCase):
    """Whether the idle's air is learnt, in the standing view (the owner,
    24/12/2026): idleair.py's rule over the page's own frames."""

    def setUp(self):
        self.st, self.t = livepage.State(), 0.0

    def idle(self, seconds, reg, word, c5=0x26):
        for n in range(round(seconds / 0.36)):
            self.t += 0.36
            ms = round(self.t * 1000)
            q = 800 * 4
            for cid, data in ((0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, 30, 0, 0))),
                              (0x1A0, bytes((0, 0x40, 0, 0, 0, 0, 0, 0))),
                              (0x288, bytes((0, idleair.WARM_RAW, 0, 0, 0, 78, 0, 0))),
                              (m59bus.REST, m59bus.encode(m59bus.REST, n, dict(
                                  page=2, idle_reg=idleair.RESET + reg,
                                  idle_learnt=idleair.RESET + word, idle_c5=c5)))):
                self.st.feed(canlog.Frame(ms, cid, data), self.t)
        return self.st.snapshot(self.t)["idleair"]

    def test_an_image_without_the_cells_shows_nothing(self):
        self.assertIsNone(self.st.snapshot(0.0)["idleair"])

    def test_after_a_write_learning_with_the_steps_left(self):
        a = self.idle(2, -2400, 0)
        self.assertEqual((a["learnt"], a["basis"], a["hold"], a["steps"]),
                         (False, "fresh", "settling", None))
        a = self.idle(40, -1815, -512)
        self.assertEqual((a["learnt"], a["reg"], a["word"], a["steps"], a["band"]),
                         (False, -0.98, -0.28, 3, 0.2))

    def test_learnt_once_the_regulator_has_stood_in_the_band(self):
        self.idle(2, -2400, 0)
        a = self.idle(40, -100, -2300)
        self.assertEqual((a["learnt"], a["basis"], a["steps"]), (True, "idle", 0))

    def test_with_the_ac_on_it_says_why_nothing_is_read(self):
        a = self.idle(40, -2000, -2300, c5=0x67)
        self.assertEqual((a["learnt"], a["basis"], a["hold"]), (True, None, "ac"))

    def test_the_page_has_the_line_and_a_word_for_every_hold(self):
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn('id="idleair"', page)
        self.assertIn('html("idleair", airText(s.idleair));', page)
        words = page[page.index("const T = {"):page.index("}[LANG];")]
        for text in words.split("\n  en: "):
            held = text[text.index("airhold:{"):]
            held = held[:held.index("}")]
            for hold in idleair.HOLDS:
                self.assertRegex(held, rf"\b{hold}:")


class TheTrimsWindow(unittest.TestCase):
    """The window rebuilt from the frames, and what the page says of the
    trim (the audit's R02.1, E03.1, E03.2, X04.1)."""

    OLD = (100, 100, 100, 100)

    def pages(self, w, k, t, rough, holds=(True, True)):
        """An evaluation `k` on 0x6B0's two pages, ten milliseconds apart."""
        w.frame(0, {"batch": k % 8, "rough1": rough[0], "rough3": rough[2]}, t, holds[0])
        w.frame(1, {"rough4": rough[3], "rough2": rough[1]}, t + 0.01, holds[1])

    def test_an_evaluation_is_in_the_window_with_all_four(self):
        """The audit's own case: 32 left out, 256 summed, cylinder 4 far
        off on the last left out and on the last summed."""
        w = livepage.TrimWindow()
        for k in range(1, 289):
            four = {32: 7 * 256, 288: -7 * 256}.get(k, 80)       # units of 1/256
            self.pages(w, k, 0.15 * k, (0, 0, 0, four))
        self.assertEqual((w.made, w.cnt[4]), (0, 0))
        self.assertAlmostEqual(w.last[4], (255 * 80 / 256 - 7) / 256, places=6)
        self.assertAlmostEqual(w.last[4], 1163 / 4096, delta=0.001)

    def test_a_gate_between_the_pages_leaves_the_evaluation_whole(self):
        w = livepage.TrimWindow()
        for k in range(1, 41):
            self.pages(w, k, 0.15 * k, (0, 0, 0, 0))
        self.pages(w, 41, 0.15 * 41, (0, 0, 0, 0), holds=(True, False))
        self.assertEqual((w.made, set(w.cnt.values())), (9, {9}))
        self.pages(w, 42, 0.15 * 42, (0, 0, 0, 0), holds=(False, True))
        self.assertEqual((w.made, set(w.cnt.values()), w.settle), (9, {9}, w.SETTLE))

    def test_a_lost_half_closes_the_window_at_the_next_evaluation(self):
        w = livepage.TrimWindow()
        for k in range(1, 289):
            t = 0.15 * k
            if k < 288:
                self.pages(w, k, t, (0, 0, 0, 0))
            else:
                w.frame(0, {"batch": k % 8, "rough1": 0, "rough3": 0}, t, True)
        self.assertIsNone(w.last)
        self.pages(w, 289, 0.15 * 289, (0, 0, 0, 0))
        self.assertEqual((w.made, set(w.cnt.values())), (1, {1}))
        self.assertIsNotNone(w.last)

    def test_a_pause_keeps_the_sum_and_a_new_session_does_not(self):
        st = livepage.State()
        w = st.tw
        for k in range(1, 101):
            self.pages(w, k, 0.15 * k, (0, 0, 0, 0))
        self.pages(w, 101, 0.15 * 101, (0, 0, 0, 0), holds=(False, False))
        self.assertEqual(w.made, 100 - w.SETTLE)
        # the 32 after the pause left out, on 0x6B5's frames as well
        for k in range(102, 102 + w.SETTLE):
            for c in (1, 2, 3, 4):
                w.one(c, k % 8, 0, 0.15 * k + 0.03 * c, True)
        self.assertEqual((w.made, w.cnt[2], w.settle), (68, 68, 0))
        st.silence()
        self.assertEqual((w.made, w.cnt[2], w.last, w.settle, w.since),
                         (0, 0, None, w.SETTLE, "start"))

    def test_the_trims_two_limits_and_the_step_one_of_them_holds(self):
        """The audit's A022.3: release 13's limits are the reach of six
        from the image's own four and 124 to 140, whichever comes first, and
        the page coloured by the reach alone."""
        own = livepage.own_four(livepage.RELEASES["13"]["recipe"])
        self.assertEqual(own, [128, 131, 137, 132])
        room = livepage.trim_room(own, own, 6)
        self.assertEqual([r[:2] for r in room], [(124, 134), (125, 137), (131, 140), (126, 138)])
        self.assertEqual([r[2:] for r in room], [(4, 6), (6, 6), (6, 3), (6, 6)])
        # the display's 8158: 131 / 125 / 137 / 135, cylinder 2 on its floor
        room = livepage.trim_room([131, 125, 137, 135], own, 6)
        self.assertEqual([r[2:] for r in room], [(7, 3), (0, 12), (6, 3), (9, 3)])
        due = dict(gap=0.9, dead=0.5, hi=1, lo=2)
        self.assertEqual(livepage.trim_held(due, room), {"cyl": 2, "at": "min", "limit": 125})
        self.assertIsNone(livepage.trim_held(dict(due, hi=3, lo=1), room))      # 3 from 1: it can
        self.assertIsNone(livepage.trim_held(dict(due, gap=0.4), room))         # no step due
        self.assertIsNone(livepage.trim_held(dict(due, gap=None, hi=None, lo=None), room))
        self.assertIsNone(livepage.trim_held(None, room))
        # cylinder 3 at 140 is three steps from its own and has none left; 1 at 124 none down
        room = livepage.trim_room([124, 131, 140, 133], own, 6)
        self.assertEqual((room[2][3], room[0][2]), (0, 0))
        self.assertEqual(livepage.trim_held(dict(due, hi=3, lo=4), room),
                         {"cyl": 3, "at": "max", "limit": 140})
        self.assertEqual(livepage.trim_held(dict(due, hi=2, lo=1), room),
                         {"cyl": 1, "at": "min", "limit": 124})
        # on the page: the four of 8158 on release 13, and a status lost holds nothing
        st = livepage.State()
        four = (131, 137, 135, 125)                                  # the firing order
        st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(four, m59tel.SRC_IMAGE, 13, 0, True))), 0.0)
        for c, v in ((1, 0.6), (2, -0.6), (3, 0.0), (4, 0.0)):
            st.tw.acc[c], st.tw.cnt[c] = v, 1
        shown = st.snapshot(0.1)["four"]
        self.assertEqual(shown["room"][1], [125, 137, 0, 12])
        self.assertEqual(shown["held"], {"cyl": 2, "at": "min", "limit": 125})
        st.status_ran = livepage.ecuframe.STATUS_LOST_S + 1
        self.assertIsNone(st.snapshot(0.1)["four"]["held"])
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        for word in ("atmax:", "atmin:", "held:"):
            self.assertEqual(page.count(word), 2, word)
        self.assertIn("f.room", page)
        self.assertIn("f.held", page)
        self.assertIn("w.seen < w.n", page)            # the arrow with a question mark

    def stand(self, st, t, **over):
        """Everything the trim wants, a release 6 image standing at the idle."""
        q = 800 * 4
        first = dict(batch=1, band1=1, counting=1, **{"lambda": 0x8000})
        first.update({k: v for k, v in over.items() if k in first})
        st.feed(canlog.Frame(0, 0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0))), t)
        st.feed(canlog.Frame(0, 0x1A0, bytes((0, 0x40, 0, 0, 0, 0, 0, 0))), t)
        for page in range(4):
            st.feed(canlog.Frame(0, m59tel.CAN_ID, bytes(m59tel.encode(page, first))), t)
        for page in range(8):
            if page != 5:
                st.feed(canlog.Frame(0, m59tel.CAN_ID2, bytes(m59tel.encode2(
                    page, dict(loop_front=over.get("loop_front", 5))))), t)

    def status(self, st, t, source=m59tel.SRC_IMAGE):
        st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6((128, 138, 134, 128), source, 6, 0,
                                                           True))), t)

    def why(self, st, t):
        return st.snapshot(t)["four"]["why"]

    def test_what_holds_the_trim_is_said_by_its_name(self):
        for over, want in (({}, ["settling"]), ({"loop_front": 1}, ["lambda"]),
                           ({"counting": 0}, ["counting"]), ({"band1": 0}, ["band1"])):
            st = livepage.State()
            self.status(st, 0.0)
            self.stand(st, 0.01, **over)
            self.assertEqual(self.why(st, 0.02), want, over)
        # a controller word alone is no evidence of the loop (`108`'s start)
        st = livepage.State()
        self.status(st, 0.0)
        self.stand(st, 0.01)
        del st.f1["loop_front"]
        self.assertEqual(self.why(st, 0.02), ["unheard"])
        # the conditions once heard and no longer
        self.assertIn("unheard", self.why(st, 0.02 + livepage.FIELD_S + 1))
        self.status(st, 9.0, m59tel.SRC_TEMP)
        self.assertEqual(self.why(st, 9.0), ["source"])

    def test_a_status_lost_is_no_learning_now(self):
        st = livepage.State()
        self.status(st, 0.0)
        for k in range(1, 700):
            self.stand(st, k / 100.0)
        st.tw.made = 0
        four = st.snapshot(6.99)["four"]
        self.assertEqual((four["lost"], four["why"], four["window"]["since"]),
                         (True, ["lost"], "lost"))

    def test_the_page_has_a_word_for_every_reason_in_both_languages(self):
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        with open(os.path.join(livepage.HERE, "livepage.py"), encoding="utf-8") as fh:
            code = fh.read()
        code = code[code.index("    def _trim_why(self):"):code.index("    def _stop(self, now):")]
        reasons = {"settling", "band1", "counting", "lambda", "source"} \
            | set(re.findall(r'why\.append\("(\w+)"\)', code))
        self.assertLessEqual({"lost", "stopped", "rpm", "speed", "unheard", "order"}, reasons)
        said = re.findall(r"trimwhy:\{(.*?)\}", page)
        self.assertEqual(len(said), 2)
        for text in said:
            self.assertEqual(set(re.findall(r'(\w+):"', text)), reasons)


class TheBannersLearn(unittest.TestCase):
    """One number in the converter's order: band 1, air, trim, tooth."""

    def state(self, band1=True, learnt=True, source="IMAGE", setting=1, lost=False):
        st = livepage.State()
        st.f0["band1"] = int(band1)
        st.band1 = band1
        st.air.at, st.air.learnt, st.air.basis = 0.0, learnt, "idle"
        st.status = {"version": 6, "release": 14, "source": source, "whole": True}
        st.law = lambda now: {"setting": setting, "lost": lost}
        return st

    def test_each_digit_is_its_own_state(self):
        for change, digits in (({}, [2, 2, 2, 2]), ({"band1": False}, [1, 2, 2, 2]),
                               ({"learnt": False}, [2, 1, 2, 2]), ({"source": "TEMP"}, [2, 2, 1, 2]),
                               ({"setting": 0}, [2, 2, 2, 1]), ({"setting": 4}, [2, 2, 2, 1]),
                               ({"lost": True}, [2, 2, 2, None])):
            self.assertEqual(self.state(**change).learn(0.0)["digits"], digits, change)

    def test_what_is_not_heard_is_no_digit(self):
        self.assertEqual(livepage.State().learn(0.0)["digits"], [None] * 4)
        st = self.state()
        st.status_ran = livepage.ecuframe.STATUS_LOST_S + 1
        self.assertIsNone(st.learn(0.0)["digits"][2])


    def test_the_trim_waiting_for_a_stand_is_not_amber(self):
        # the owner, 28/12/2026: amber is what is not ready; driving, the trim is
        path = os.path.join(os.path.dirname(os.path.abspath(livepage.__file__)), "livepage.html")
        with open(path, encoding="utf-8") as f:
            page = f.read()
        self.assertIn('i == 2 && trimHeld(why) ? "warn"', page)
        self.assertIn('!why.some(w => w == "stopped" || w == "rpm" || w == "speed")', page)
        st = self.state()
        st.rpm, st.speed = 2400.0, 80.0
        self.assertIn("speed", st._trim_why())


class TheFirstStand(unittest.TestCase):
    """Whether the drive's first stand may begin, in the header (the owner,
    28/12/2026): `standready.py`'s rule over the page's own frames -- the oil
    at 90 C, band 1, the converter's test by the ECU's own bit. Beside
    Learn, no digit of it."""

    def setUp(self):
        self.st, self.t, self.n = livepage.State(), 0.0, 0
        self.st.caught_up = True

    def drive(self, seconds, rpm=2400, load=50, oil=95, band=1, done=False):
        for _ in range(round(seconds / 0.1)):
            self.t += 0.1
            self.n += 1
            ms, q, v = round(self.t * 1000), rpm * 4, round(60 / 0.005)
            for cid, data in (
                    (0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, 30, 0, 0))),
                    (0x1A0, bytes((0, 0x40, v & 0xFF, v >> 8, 0, 0, 0, 0))),
                    (0x420, bytes((0, 0, 0, oil + 60, 0, 0, 0, 0))),
                    (m59bus.FAST, m59bus.encode(m59bus.FAST, self.n, dict(loop=1))),
                    (m59bus.CYL, m59bus.encode(m59bus.CYL, self.n, dict(band=band))),
                    (m59bus.REST, m59bus.encode(m59bus.REST, self.n,
                                                dict(page=0, load=load * 100))),
                    (m59bus.REST, m59bus.encode(m59bus.REST, self.n, dict(
                        page=3, evap_state=0x80 if done else 0)))):
                self.st.feed(canlog.Frame(ms, cid, data), self.t)
        self.st.host_at, self.st.t_at = 1000.0 + self.t, self.t
        return self.st.snapshot(self.t)["stand"]

    def test_nothing_with_the_engine_stopped(self):
        self.assertIsNone(livepage.State().snapshot(0.0)["stand"])

    def test_wait_names_what_it_waits_for(self):
        a = self.drive(30, oil=87, band=0)
        self.assertEqual((a["word"], a["waits"]), ("WAIT", ["oil", "band1", "test"]))
        self.assertEqual((a["oil"], a["band1"], a["test"], a["go_at"]), (87.0, False, "open", None))
        self.assertTrue(29 <= a["seconds"] <= 30, a["seconds"])
        a = self.drive(10, oil=91)
        self.assertEqual((a["word"], a["waits"]), ("WAIT", ["test"]))

    def test_minutes_in_the_window_are_no_report_and_the_ecus_bit_is(self):
        a = self.drive(300)
        self.assertEqual((a["word"], a["test"]), ("WAIT", "open"))
        self.assertTrue(298 <= a["seconds"] <= 300, a["seconds"])
        a = self.drive(5, done=True)
        self.assertEqual((a["word"], a["waits"], a["test"]), ("GO", [], "done"))
        self.assertTrue(298 <= a["seconds"] <= 300, a["seconds"])
        self.assertAlmostEqual(a["test_min"], 5.0, delta=0.1)
        # the green bar goes by the moment it turned, on the laptop's clock
        self.assertAlmostEqual(a["go_at"], 1000.0 + 300.1, delta=1.2)

    def test_a_new_start_begins_anew(self):
        self.drive(30)
        self.assertEqual(self.drive(5, done=True)["word"], "GO")
        self.t += 60.0
        a = self.drive(3)
        self.assertEqual((a["word"], a["test"], a["go_at"]), ("WAIT", "open", None))
        self.assertTrue(a["seconds"] <= 3 and a["trip_s"] <= 3, a)

    def test_it_is_no_digit_of_learn(self):
        self.drive(30)
        self.assertEqual(len(self.st.snapshot(self.t)["learn"]["digits"]), 4)

    def test_the_page_says_what_the_tool_says_of_a_capture(self):
        path = os.path.join(idledips.FIXTURES, "123_tel9r10tune3_z1.txt")
        frames = canlog.parse_file(path)
        st, t0 = livepage.State(), frames[0].ts_ms
        for f in frames:
            st.feed(f, (f.ts_ms - t0) / 1000.0)
        now = (frames[-1].ts_ms - t0) / 1000.0
        a, b = st.stand(now), standready.state(path)
        self.assertEqual(a["word"], standready.verdict(b)[0])
        self.assertEqual((a["test"], a["oil"], a["band1"]),
                         (b["test"]["state"], b["oil"], b["band1"]))
        self.assertEqual(a["seconds"], round(b["test"]["seconds"]))
        self.assertAlmostEqual(a["test_min"], (b["test"]["at"] - b["trip"][0]) / 60, delta=0.05)
        self.assertEqual(a["driven_s"], round(b["driven"]))

    def test_the_ecus_tests_left_are_beside_it(self):
        """Readiness in words (`readiness.py`; F10 and F23): the tests left
        since the last write or clearing, in the page's state and header."""
        st = livepage.State()
        self.assertIsNone(st.snapshot(0.0)["tests"])
        for n, ready in enumerate((0x6D, 0x09, 0x00)):
            st.feed(canlog.Frame(1000 * n, m59bus.REST, m59bus.encode(
                m59bus.REST, n, dict(page=3, ready=ready))), float(n))
            got = st.snapshot(float(n))["tests"]
            self.assertEqual((got["byte"], got["of"]), (ready, 5))
        self.assertEqual((got["done"], got["left"]), (5, []))
        st.feed(canlog.Frame(9000, m59bus.REST, m59bus.encode(
            m59bus.REST, 9, dict(page=3, ready=0x09))), 9.0)
        got = st.snapshot(9.0)["tests"]
        self.assertEqual((got["done"], got["cs"], got["en"]),
                         (3, ["kat", "sek. vzduch"], ["converter", "sec. air"]))
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        for piece in ('<span id="tests"></span>', 'html("tests", testsText(s.tests));',
                      "const testsText = ts =>", "ts[LANG].join"):
            self.assertIn(piece, page)
        self.assertLess(page.index('id="stand"'), page.index('id="tests"'))
        words = page[page.index("const T = {"):page.index("}[LANG];")]
        for text in words.split("\n  en: "):
            for word in ("tsl:", "tsleft:", "tstip:"):
                self.assertIn(word, text)

    def test_the_page_has_the_line_the_bar_and_each_word_in_both_languages(self):
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        for piece in ('<span id="stand"></span>', 'html("stand", standText(s.stand));',
                      '<div id="gbanner" class="bannerbox"></div>', "T.goalert"):
            self.assertIn(piece, page)
        self.assertLess(page.index('id="learn"'), page.index('id="stand"'))
        words = page[page.index("const T = {"):page.index("}[LANG];")]
        for text in words.split("\n  en: "):
            for word in ("stl:", "stword:{GO:", "WAIT:", '"NOT ENOUGH":', "sttest:", "stoil:",
                         "stdone:", "stbefore:", "sttip:", "stdriven:", "goalert:"):
                self.assertIn(word, text)


class WhatIsNoLongerHeard(unittest.TestCase):
    """The audit's X04.2 and X04.3."""

    def test_after_a_minute_of_other_frames_nothing_old_stands_as_now(self):
        st, t = livepage.State(), 0.0
        window = TheTrimsWindow()
        for k in range(300):
            t = k / 50.0
            window.stand(st, t)
            st.feed(canlog.Frame(0, 0x480, bytes((0, 0, k & 0xFF, 0, 0, 0, 0, 0))), t)
        s = st.snapshot(t)
        self.assertEqual((s["catch"] is None, s["fuel"] is None, s["misf_min"], s["silent"]),
                         (False, False, [0] * 4, False))
        self.assertNotIn(None, s["rough_avg"])
        sampled = st.rough_hist[-1][0]
        for k in range(610):                      # another unit's frames alone
            st.feed(canlog.Frame(0, 0x520, bytes(8)), t + k / 10.0)
        self.assertEqual(st.rough_hist, type(st.rough_hist)())       # never the last ones again
        self.assertLessEqual(sampled, t)
        s = st.snapshot(t + 61)
        for name in ("rpm", "speed", "fuel", "fuel_min", "catch", "ih", "band1", "lambda",
                     "closed", "shares"):
            self.assertIsNone(s[name], name)
        for name in ("rough", "rough_avg", "misf_min", "knocks_min"):
            self.assertEqual(s[name], [None] * 4, name)
        self.assertFalse(s["silent"])
        self.assertTrue(st.snapshot(t + 70)["silent"])

    def test_a_line_no_frame_can_be_made_of_is_counted_and_read_past(self):
        good = TheKey.running(0, 20000)
        st = TheKey.follow(self, good + ["t6B08"] + TheKey.running(20010, 28000))
        self.assertEqual((st.unread, st.dead), (1, None))
        self.assertEqual(st.damage["malformed"], 1)
        self.assertAlmostEqual(st.t_at, 27.99, delta=0.01)

    def test_a_reader_broken_off_is_said(self):
        st = livepage.State()
        with mock.patch.object(livepage, "follow", side_effect=RuntimeError("no disk")), \
                mock.patch("builtins.print"):
            with self.assertRaises(RuntimeError):
                livepage.reader("x", st, threading.Event())
        self.assertEqual(st.snapshot(0.0)["dead"], "RuntimeError: no disk")

    def test_the_adapters_clock_turns_at_its_own_period(self):
        """60,001 ms, not 60,000 (the audit's D01.1): ten turns, ten ms."""
        wrap = canlog.TIMESTAMP_WRAP_MS
        lines = [f"t28080000800C00000000{t % wrap:04X}" for t in range(0, 10 * wrap, 500)]
        st = TheKey.follow(self, lines)
        self.assertAlmostEqual(st.t_at, (len(lines) - 1) * 0.5, places=6)



class TheFaultsTile(unittest.TestCase):
    """A fault in the engine's memory takes the temperatures' tile: each
    record with the ECU's own freeze frame of it (release 14 on; *the
    owner*, 27/12/2026), one after the other every five seconds."""
    SLOT = bytes.fromhex("07 58 01 01 28 00 b0 80 7c 80 80 12 98 0f 00 80")
    OTHER = bytes.fromhex("15 58 01 01 30 00 b4 84 80 80 80 12 20 0d 00 00")

    def state(self, release=14):
        self.st, self.t = livepage.State(), 0.0
        self.st.feed(canlog.Frame(0, 0x6B2, bytes(m59tel.state6(
            (129, 138, 130, 127), m59tel.SRC_IMAGE, release, 0, True))), 0.0)

    def page(self, **fields):
        self.t += 0.36
        self.st.feed(canlog.Frame(round(self.t * 1000), m59bus.REST, bytes(
            (m59bus.FAULT_PAGE << 4 | 3,)) + m59tel.encode2(5, fields)[1:]), self.t)

    def record(self, i, n, code, entry):
        head = dict(faults=n, fault_i=i)
        self.page(**head, fault_part=0, fault_code=code, fault_state=0x41, fault_obd=1, fault_count=1)
        self.page(**head, fault_part=1, first_time=3, first_a=10, first_b=20)
        self.page(**head, fault_part=2, fault_entry=entry, last_time=3, last_a=10, last_b=20)

    def slot(self, s, slot, n, held):
        for c in range(4):
            self.page(faults=n, fault_i=0, fault_part=3, slot=s, chunk=c, slots=held, thrown=0,
                      slot_bytes=slot[5 * c:5 * c + 5] if c < 3 else slot[15:])

    def shown(self):
        return self.st.snapshot(self.t)["records"]

    def test_a_record_gets_its_frame_once_read_twice_alike(self):
        self.state()
        self.record(0, 1, 0x1240, 0x07)
        self.slot(0, self.SLOT, 1, 1)
        (r,) = self.shown()
        self.assertEqual((r["code"], r["freeze"], r["freeze_state"]), ("P1240", None, "wait"))
        self.slot(0, self.SLOT, 1, 1)
        (r,) = self.shown()
        self.assertEqual(r["freeze_state"], "read")
        self.assertEqual(r["freeze"], {"rpm": 998, "load": r["freeze"]["load"], "coolant": 84,
                                       "lambda": 0.0, "adapt": -3.1, "speed_raw": 0, "confirmed": True})
        self.assertEqual(r["freeze"]["load"], round(
            40 * livepage.busframes.LOAD_OF_AIR / 998 / 100))

    def test_each_record_its_own_and_one_the_ecu_keeps_none_for(self):
        self.state()
        for _ in range(2):
            self.record(0, 3, 0x1240, 0x07)
            self.record(1, 3, 0x0304, 0x15)
            self.record(2, 3, 0x0327, 0x6A)          # the knock sensor's: no slot is made for it
            self.slot(0, self.OTHER, 3, 2)           # a misfire's is brought to the front
            self.slot(1, self.SLOT, 3, 2)
        a, b, c = self.shown()
        self.assertEqual((a["freeze"]["rpm"], a["freeze"]["confirmed"]), (998, True))
        self.assertEqual((b["freeze"]["rpm"], b["freeze"]["confirmed"]), (840, False))
        self.assertEqual((c["freeze"], c["freeze_state"]), (None, "none"))

    def test_an_image_before_release_14_sends_none_and_an_empty_memory_drops_them(self):
        self.state(release=13)
        self.record(0, 1, 0x1240, 0x07)
        self.assertEqual(self.shown()[0]["freeze_state"], "none")
        self.state()
        for _ in range(2):
            self.record(0, 1, 0x1240, 0x07)
            self.slot(0, self.SLOT, 1, 1)
        self.assertEqual(self.shown()[0]["freeze_state"], "read")
        self.page(faults=0, fault_i=0xFF, cleared=1)
        self.assertEqual((self.shown(), self.st.freeze()), ([], ({}, "empty")))

    def test_a_slot_replaced_is_never_shown_mixed(self):
        """The audit's A023.2: two rounds of one fault's frame, then another's
        in its place -- nothing of the first stands beside the second's."""
        self.state()
        for _ in range(2):
            self.record(0, 1, 0x1240, 0x07)
            self.slot(0, self.SLOT, 1, 1)
        self.assertEqual(self.shown()[0]["freeze"]["rpm"], 998)
        for _ in range(2):
            for _ in range(2):                       # a record is taken as it comes
                self.record(0, 1, 0x0304, 0x15)
            self.assertIsNone(self.shown()[0]["freeze"])
            self.slot(0, self.OTHER, 1, 1)
        (r,) = self.shown()
        self.assertEqual((r["code"], r["freeze"]["rpm"], r["freeze"]["confirmed"]), ("P0304", 840, False))

    def test_a_new_code_never_stands_with_the_old_ones_frame(self):
        """The audit's A024.1: the tile after every part, one lost or none."""
        for lost in (None, 0, 1, 2):
            self.state()
            for _ in range(2):
                self.record(0, 1, 0x1240, 0x07)
                self.slot(0, self.SLOT, 1, 1)
            head = dict(faults=1, fault_i=0)
            parts = (dict(fault_part=0, fault_code=0x0304, fault_state=0x41, fault_obd=1, fault_count=1),
                     dict(fault_part=1, first_time=3, first_a=10, first_b=20),
                     dict(fault_part=2, fault_entry=0x15, last_time=3, last_a=10, last_b=20))
            seen = []
            for turn in range(3):
                for k, part in enumerate(parts):
                    if turn or k != lost:
                        self.page(**head, **part)
                        seen += [(r["code"], r["freeze"] and r["freeze"]["rpm"]) for r in self.shown()]
                for c in range(4):
                    self.page(**head, fault_part=3, slot=0, chunk=c, slots=1, thrown=0,
                              slot_bytes=self.OTHER[5 * c:5 * c + 5] if c < 3 else self.OTHER[15:])
                    seen += [(r["code"], r["freeze"] and r["freeze"]["rpm"]) for r in self.shown()]
            self.assertLessEqual(set(seen), {("P1240", 998), ("P1240", None), ("P0304", None), ("P0304", 840)},
                                 lost)
            self.assertEqual(seen[-1], ("P0304", 840))

    def test_an_entry_is_joined_only_to_the_code_of_its_own_pass(self):
        """The audit's A025.1: a code whose entry was never heard, then
        another record whose code's page is lost twice -- the tile after
        every page, and the new record's own pair in the end."""
        def turn(other, lost=()):
            slot = self.OTHER if other else self.SLOT
            parts = [dict(fault_part=0, fault_code=0x0304 if other else 0x1240, fault_state=0x41,
                          fault_obd=1, fault_count=1),
                     dict(fault_part=1, first_time=3, first_a=10, first_b=20),
                     dict(fault_part=2, fault_entry=0x15 if other else 0x07, last_time=3,
                          last_a=10, last_b=20)]
            parts += [dict(fault_part=3, slot=0, chunk=c, slots=1, thrown=0,
                           slot_bytes=slot[5 * c:5 * c + 5] if c < 3 else slot[15:]) for c in range(4)]
            for k, part in enumerate(parts):
                if k in lost:
                    self.t += 0.36                # the page's time passes all the same
                    continue
                self.page(faults=1, fault_i=0, **part)
                seen.extend((r["code"], r["freeze"] and r["freeze"]["rpm"]) for r in self.shown())

        self.state()
        seen = []
        turn(False, lost={2})
        turn(True, lost={0})
        turn(True, lost={0})
        self.assertEqual(set(seen), {("P1240", None)})
        turn(True)
        turn(True)
        self.assertLessEqual(set(seen), {("P1240", None), ("P0304", None), ("P0304", 840)})
        self.assertEqual(seen[-1], ("P0304", 840))

    def test_a_record_with_no_slot_is_told_from_one_awaited(self):
        self.state()
        self.record(0, 1, 0x0327, 0x6A)
        self.assertEqual(self.shown()[0]["freeze_state"], "wait")
        for _ in range(2):
            self.record(0, 1, 0x0327, 0x6A)
        self.assertEqual(self.shown()[0]["freeze_state"], "none")

    def test_the_page_gives_the_temperatures_tile_to_it_and_turns_every_five_seconds(self):
        with open(os.path.join(livepage.HERE, "livepage.html"), encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn('<div class="panel r1 w2" id="p_fault"></div>\n  <div class="panel r1 w2" id="p_temps">', page)
        self.assertIn('$("p_temps").style.display = n ? "none" : "";', page)
        self.assertIn("const FAULT_TURN_MS = 5000;", page)
        self.assertIn("records[Math.floor(at / FAULT_TURN_MS) % n]", page)
        self.assertIn("faultTile(s.records);", page)
        for lang in ("cs", "en"):
            for key in ("fzhead", "fzwait", "fznone", "fzrpm", "fzadapt"):
                self.assertEqual(page.count(f"{key}:"), 2, key)


if __name__ == "__main__":
    unittest.main()
