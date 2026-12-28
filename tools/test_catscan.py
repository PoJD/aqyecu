"""catscan.py: the catalytic converter from the two probes.

- the rule on made-up windows: where a window stands (`kind`), when the rear
  probe follows the front (`follows`), an idle that lets it through from
  some minute on and one that never does (`stops`), and the driving after
  such an idle -- quiet again, or full throttle first (`back`);
- the readiness byte as it closes (`readiness`);
- the ECU's own test: its window by the code's two curves (`in_test`), a
  trip (`trips`), when the test reported in it (`reported`), the seconds
  inside the window and the rear probe there, cut at a long idle
  (`the_test`);
- `130` (release 10, 23/12/2026): a standing idle of sixteen minutes in
  which the rear probe begins to follow the front; `123`: the test reported
  four minutes into a drive; `146` (release 15, 28/12/2026, P0422 after
  it): not reported by the capture's end, and most of its seconds in the
  window behind half an hour of idling, the rear probe swinging there."""
import collections
import io
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "ecu")]

import catscan  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(HERE), "test", "fixtures")
W = catscan.WINDOW_S


def idle(t, rear_swing, front_swing=0.58, rear=0.5):
    return catscan.Window(t, 790, 810, 28, 31, True, 31, rear, rear_swing, front_swing)


def load(t, rear_swing, a6=(40, 60), loop=True, front_swing=0.63):
    return catscan.Window(t, 2100, 2400, a6[0], a6[1], loop, a6[1], 0.58,
                          rear_swing, front_swing)


class Rule(unittest.TestCase):

    def test_where_a_window_stands(self):
        self.assertEqual(catscan.kind(idle(0, 0.02)), "idle")
        self.assertEqual(catscan.kind(load(0, 0.02)), "load")
        self.assertIsNone(catscan.kind(load(0, 0.02, loop=False)))
        self.assertIsNone(catscan.kind(load(0, 0.02, a6=(40, 130))))
        # an engine speed that leaves the band inside the window is neither
        w = idle(0, 0.02)._replace(rpm_hi=1250)
        self.assertIsNone(catscan.kind(w))

    def test_the_rear_probe_follows_only_with_a_swing_of_its_own(self):
        self.assertTrue(catscan.follows(idle(0, 0.60)))
        self.assertFalse(catscan.follows(idle(0, 0.20)))
        # 0.3 V against a front probe swinging 0.8 V is under half of it
        self.assertFalse(catscan.follows(idle(0, 0.32, front_swing=0.8)))

    def test_an_idle_that_goes_out(self):
        ws = [idle(i * W, 0.02) for i in range(90)]            # six minutes quiet
        ws += [idle((90 + i) * W, 0.60) for i in range(60)]    # then four following
        (t0, t1, at, share), = catscan.stops(ws)
        self.assertEqual((t0, t1), (0.0, 150 * W))
        self.assertEqual(at, 90 * W)
        self.assertEqual(share, 1.0)

    def test_a_few_windows_are_not_the_converter_gone_out(self):
        ws = [idle(i * W, 0.60 if i in (20, 21, 22, 40) else 0.02) for i in range(100)]
        (_, _, at, share), = catscan.stops(ws)
        self.assertIsNone(at)
        self.assertEqual(share, 0.0)

    def test_a_short_idle_is_no_stop_and_a_touch_of_the_pedal_does_not_end_one(self):
        self.assertEqual(catscan.stops([idle(i * W, 0.6) for i in range(30)]), [])
        ws = [idle(i * W, 0.02) for i in range(100) if i not in (50, 51)]
        (t0, t1, _, _), = catscan.stops(ws)
        self.assertEqual((t0, t1), (0.0, 100 * W))
        # a gap of half a minute does
        ws = [idle(i * W, 0.02) for i in range(120) if not 50 <= i < 58]
        self.assertEqual(len(catscan.stops(ws)), 2)

    def test_the_driving_after(self):
        drive = [load(1000 + i * W, 0.65 if i < 12 else 0.05) for i in range(40)]
        seconds, first = catscan.back(drive, 1000, float("inf"))
        self.assertEqual((seconds, first), (12 * W, None))
        # full throttle before it has quietened
        drive = [load(1000 + i * W, 0.65) for i in range(10)]
        drive += [load(1040 + i * W, 0.02, a6=(125, 138), loop=False) for i in range(5)]
        drive += [load(1060 + i * W, 0.02) for i in range(20)]
        seconds, first = catscan.back(drive, 1000, float("inf"))
        self.assertIsNone(seconds)
        self.assertEqual(first, ("full throttle", 1040.0))
        # never quiet, and the next idle came
        drive = [load(1000 + i * W, 0.65) for i in range(10)]
        self.assertEqual(catscan.back(drive, 1000, 1040.0),
                         (None, ("the next idle", 1040.0)))
        self.assertEqual(catscan.back(drive, 1000, float("inf")),
                         (None, ("the capture's end", 1040.0)))

    def test_readiness_as_it_closes(self):
        Row = collections.namedtuple("Row", "t fields")
        second = [Row(0.5, {"ready": 0x6D}), Row(1.0, {"ready": 0x6D}), Row(2.0, {}),
                  Row(109.0, {"ready": 0x65}), Row(831.0, {"ready": 0x01})]
        self.assertEqual(catscan.readiness(second),
                         [(0.5, 0x6D), (109.0, 0x65), (831.0, 0x01)])


Row = collections.namedtuple("Row", "t fields")


def drive(t0, seconds, rpm=2200, a6=50, rear=lambda t: 0.6, state=0x6F, loop=1):
    """Rows and bursts of `seconds` at one engine speed and load: the load
    and the loop 20 times a second, both probes with them, the test states'
    byte once a second."""
    rows, bursts = [], []
    for i in range(int(seconds * 20)):
        t = t0 + i / 20
        fields = {"load": a6, "loop": loop, "rear": rear(t),
                  "front": 0.1 + 0.7 * (int(t * 2) % 2)}
        if i % 20 == 0:
            fields["evap_state"] = state(t) if callable(state) else state
        rows.append(Row(t, fields))
        bursts.append((t, rpm))
    return rows, bursts


class Volts:
    """The probes as the made-up rows carry them: volts already."""

    def __enter__(self):
        self.kept = catscan.m59tel.SCALE
        catscan.m59tel.SCALE = {**self.kept, "rear": ("V", lambda v: v),
                                "front": ("V", lambda v: v)}

    def __exit__(self, *a):
        catscan.m59tel.SCALE = self.kept


class TheTest(unittest.TestCase):

    def test_the_window_is_the_codes(self):
        self.assertTrue(catscan.in_test(2200, 50))
        self.assertFalse(catscan.in_test(1700, 50))      # under 1,720 rpm
        self.assertTrue(catscan.in_test(1720, 50))
        self.assertFalse(catscan.in_test(3200, 50))
        self.assertFalse(catscan.in_test(2000, 36))      # the load has to be over the curve
        self.assertTrue(catscan.in_test(2000, 37))
        self.assertTrue(catscan.in_test(2000, 83))
        self.assertFalse(catscan.in_test(2000, 84))
        # between two points the curves are straight: 82 at 2,260 rpm
        self.assertTrue(catscan.in_test(2260, 81))
        self.assertFalse(catscan.in_test(2260, 83))
        # past the last point they stay
        self.assertTrue(catscan.in_test(3100, 79))
        self.assertFalse(catscan.in_test(3100, 80))

    def test_a_trip_is_the_engine_running(self):
        bursts = [(t, 0) for t in range(0, 30)] + [(t, 800) for t in range(30, 400)]
        bursts += [(t, 0) for t in range(400, 500)] + [(t, 800) for t in range(500, 560)]
        self.assertEqual(catscan.trips(bursts), [(30, 399)])     # a minute is no trip

    def test_when_it_reported(self):
        cells = [Row(float(t), {"evap_state": 0x6F if t < 300 else 0xEF}) for t in range(600)]
        self.assertEqual(catscan.reported(cells, 0, 599), ("done", 300.0))
        self.assertEqual(catscan.reported(cells, 0, 250), ("open", None))
        self.assertEqual(catscan.reported(cells, 400, 599), ("before", None))
        self.assertEqual(catscan.reported([Row(1.0, {"load": 40})], 0, 599), (None, None))

    def test_the_tests_own_figures_from_page_10(self):
        """Release 16 on: the count, the amplitude figure, the model's temperature and the
        running bit as the ECU sends them (0x6B6's page 10)."""
        page = [Row(100.0 + 0.4 * i, {"cat_count": min(25 + 5 * i, 2500), "cat_mean": 60 + i // 10,
                                      "cat_temp": min(60 + i, 160), "cat_state": 0x80 if 100 <= i < 400 else 0,
                                      "cat_rear": 3, "cat_model": 9}) for i in range(600)]
        o = catscan.own(page, 100, 340, at=300.0)
        self.assertEqual(o["count"], (25, 2500))
        self.assertEqual(o["at"], (2500, 110 / 256))
        self.assertAlmostEqual(o["mean"], 119 / 256)
        self.assertEqual(o["temp"], (catscan.temp_c(60), catscan.temp_c(160)))
        self.assertAlmostEqual(o["running"], 300 * 0.4, places=3)
        self.assertAlmostEqual(o["hot"], (600 - 40 - 1) * 0.4, places=3)       # 100 raw: 352 degC
        self.assertEqual(o["limit"], 115 / 256)
        said = catscan.own_words(o)
        self.assertIn("the count 25 to 2,500 of 2,500, running for 120 s", said)
        self.assertIn("at its report the amplitude figure 0.43 of the limit's 0.45, 0.46 at the trip's end", said)
        self.assertIn("OVER IT", catscan.own_words(catscan.own(page, 100, 340, at=339.0)))
        self.assertIsNone(catscan.own([Row(1.0, {"load": 40})], 0, 599))      # no such page: an older image
        import busframes
        import m59bus
        fields = busframes.fields_of(m59bus.REST, m59bus.encode(m59bus.REST, 3, {
            "page": m59bus.CAT_PAGE, "cat_mean": 97, "cat_temp": 131, "cat_count": 1234, "cat_state": 0x80,
            "cat_rear": 5, "cat_model": 7}))[3]
        self.assertEqual((fields["cat_count"], fields["cat_mean"], fields["cat_temp"], fields["cat_state"]),
                         (1234, 97, 131, 0x80))

    def test_the_seconds_in_the_window_and_the_rear_probe_there(self):
        # 60 s in the window with the rear probe still, an idle of five
        # minutes, 40 s in the window with the rear probe swinging, and the
        # test reports
        a, ba = drive(0, 60, rear=lambda t: 0.6)
        b, bb = drive(60, 300, rpm=800, a6=30)
        c, bc = drive(360, 60, rear=lambda t: 0.1 + 0.6 * (int(t) % 2),
                      state=lambda t: 0xEF if t >= 400 else 0x6F)
        with Volts():
            got, = catscan.the_test(a + b + c, [], ba + bb + bc,
                                    [(60.0, 360.0, None, 0.0)])
        self.assertEqual((got["state"], got["at"]), ("done", 400.0))
        self.assertAlmostEqual(got["seconds"], 100.0, delta=0.5)
        (first, s1, p1), (second, s2, p2) = got["parts"]
        self.assertIn("before the trip's first long idle", first)
        self.assertIn("behind the idle of 5 min that ended at 360 s", second)
        self.assertAlmostEqual(s1, 60.0, delta=0.5)
        self.assertAlmostEqual(s2, 40.0, delta=0.5)
        self.assertEqual((len(p1), len(p2)), (15, 10))   # whole pieces of 4 s
        self.assertTrue(all(r < 0.01 for _, r, _ in p1))
        self.assertTrue(all(r > 0.5 for _, r, _ in p2))

    def test_off_the_loop_and_out_of_the_window_nothing_is_counted(self):
        a, ba = drive(0, 130, loop=0)
        b, bb = drive(130, 130, rpm=3600)
        with Volts():
            got, = catscan.the_test(a + b, [], ba + bb, [])
        self.assertEqual((got["state"], got["seconds"]), ("open", 0))


class ARowOfFigures(unittest.TestCase):
    """`series()`: what `changecheck.py` keeps of a capture (F23)."""

    def made(self):
        swing = lambda t: 0.5 + (0.3 if int(t * 2) % 2 else -0.3)  # noqa: E731
        parts = [drive(0, 300, state=lambda t: 0xEF if t >= 200 else 0x6F),
                 drive(300, 900, rpm=800, a6=30, state=0xEF,
                       rear=lambda t: swing(t) if t >= 660 else 0.5),
                 drive(1200, 120, state=0xEF, rear=lambda t: swing(t) if t < 1240 else 0.6)]
        return [r for p in parts for r in p[0]], [b for p in parts for b in p[1]]

    def test_the_figures_of_a_drive_an_idle_and_the_drive_off(self):
        rows, bursts = self.made()
        with Volts():
            got = catscan.series(rows, bursts, ())
        self.assertEqual(sorted(got), ["back_s", "idle10", "load_of", "load_v", "out_min",
                                       "test_follow", "test_min", "test_s", "test_v"])
        self.assertAlmostEqual(got["load_v"], 0.0)                  # quiet at a part load
        self.assertAlmostEqual(got["load_of"], 0.0)
        self.assertAlmostEqual(got["out_min"], 6.0, delta=0.1)      # 360 s into the idle
        self.assertAlmostEqual(got["idle10"], 40.0, delta=1.5)      # 240 s of its first 600
        self.assertAlmostEqual(got["back_s"], 40.0, delta=4.1)      # quiet 40 s after driving off
        self.assertAlmostEqual(got["test_min"], 200 / 60, delta=0.05)
        self.assertAlmostEqual(got["test_s"], 200.0, delta=1.5)
        self.assertAlmostEqual(got["test_v"], 0.0)
        self.assertEqual(got["test_follow"], 0.0)

    def test_only_an_idle_the_capture_drove_to_is_counted_in_minutes(self):
        """`112` to `114` (begun half an hour into a stand), `108` (a start
        in the middle of an evening's idling): the rear probe follows from
        the first window, and that is no converter that went out at once."""
        swing = lambda t: 0.5 + (0.3 if int(t * 2) % 2 else -0.3)  # noqa: E731
        rows, bursts = drive(0, 600, rpm=800, a6=30, state=0xEF, rear=swing)
        with Volts():
            self.assertEqual(catscan.series(rows, bursts, ()), {})
            # the same behind a start that is in the capture: still not driven to
            still = [Row(-5.0 + i / 20, {}) for i in range(20)]
            self.assertEqual(catscan.series(still + rows, [(-5.0, 0.0)] + bursts, ()), {})
            # and behind a minute's driving: counted
            before = drive(-60, 60, state=0xEF)
            got = catscan.series(before[0] + rows, before[1] + bursts, ())
        self.assertEqual((got["idle10"], got["out_min"]), (100.0, 0.0))

    def test_what_a_capture_cannot_give_is_left_out(self):
        with Volts():
            self.assertEqual(catscan.series([], [], ()), {})
            rows, bursts = drive(0, 60, state=0x6F)                 # a minute: no trip, no idle
            got = catscan.series(rows, bursts, ())
        self.assertEqual(sorted(got), ["load_of", "load_v"])


class Capture(unittest.TestCase):

    def test_123_the_test_reported_four_minutes_in(self):
        out = io.StringIO()
        catscan.report(os.path.join(FIXTURES, "123_tel9r10tune3_z1.txt"), out)
        line = next(x for x in out.getvalue().splitlines() if "reported at" in x)
        self.assertIn("reported at 262 s", line)
        seconds = float(line.split("in, ")[1].split(" s in its window")[0])
        self.assertTrue(130 <= seconds <= 160, line)

    def test_146_most_of_its_samples_behind_half_an_hour_of_idling(self):
        path = os.path.join(FIXTURES, "146_tel9r15drive_z1.txt")
        out = io.StringIO()
        catscan.report(path, out)
        text = out.getvalue().splitlines()
        line = next(x for x in text if "NOT reported" in x)
        self.assertTrue(120 <= float(line.split("; ")[1].split(" s in")[0]) <= 132, line)
        behind = next(x for x in text if "behind the idle of 32 min" in x)
        self.assertTrue(70 <= float(behind.split(": ")[1].split(" s in")[0]) <= 80, behind)
        self.assertGreater(float(behind.split("swing ")[1].split(" V")[0]), 0.4, behind)
        early = next(x for x in text if "ended at 396 s" in x)
        self.assertLess(float(early.split("swing ")[1].split(" V")[0]), 0.2, early)
        out = io.StringIO()
        catscan.now(path, out)
        self.assertIn("NOT reported", out.getvalue())
        self.assertIn("a long idle waits for it", out.getvalue())

    def test_130_the_rear_probe_follows_in_a_long_idle(self):
        out = io.StringIO()
        read = catscan.ecuframe.read_both(os.path.join(FIXTURES, "130_tel9r10spark4_z1.txt"))
        with mock.patch.object(catscan.ecuframe, "read_both", return_value=read):
            catscan.report("130_tel9r10spark4_z1.txt", out)
        # the same as a row of figures: no trip of the test's in it, and the
        # idle is the capture's first minutes, not one its driving came to
        got = catscan.series(*read)
        self.assertEqual(sorted(got), ["load_of", "load_v"])
        self.assertAlmostEqual(got["load_v"], 0.04, delta=0.005)
        text = out.getvalue()
        self.assertIn("open at the end: the secondary air's", text)
        line = next(x for x in text.splitlines() if "follows the front" in x)
        minutes = float(line.split("from ")[1].split(" min")[0])
        self.assertTrue(3.0 <= minutes <= 6.0, line)
        part = next(x for x in text.splitlines() if "at a part load" in x)
        self.assertLess(float(part.split("swing ")[1].split(" V")[0]), 0.10, part)


if __name__ == "__main__":
    unittest.main()
