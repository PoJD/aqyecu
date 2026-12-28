"""standready.py: whether a drive's first long stand may begin.

- the verdict on made-up readings: GO only with the oil at 90 C, band 1
  learnt and the converter's test reported; each of the three missing alone
  is a WAIT that names it; a reading the capture does not carry is NOT
  ENOUGH; the one line in both languages;
- the rule frame by frame (`Track`, the live page's too) on made-up frames:
  the seconds counted inside the test's window alone and no further than
  the report, a trip begun with the bit set, a new start beginning anew,
  the minutes driven;
- `123` (release 10, 23/12/2026): the report at 262 s and the seconds in
  the window by then, held to `catscan.py`'s own reading of the capture;
- `146` (release 15, 28/12/2026) at 785 s, where its half hour of standing
  began: the oil at 87 C and the converter's test 52 s into its window --
  WAIT, twice over; band 1 learnt 25 s before;
- `144` (release 14, 27/12/2026) at 1,984 s, where its warm stop began: GO,
  the test reported 14 minutes before, the oil at 95 C."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "ecu")]

import canlog      # noqa: E402
import catscan     # noqa: E402
import ecuframe    # noqa: E402
import m59bus      # noqa: E402
import standready  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(HERE), "test", "fixtures")


def reading(oil=95.0, band1=True, band1_at=400.0, test="done", seconds=150.0):
    trip = (40.0, 1240.0)
    entry = None if test is None else {
        "trip": trip, "state": test, "at": 900.0 if test == "done" else None,
        "seconds": seconds, "parts": []}
    return {"t": 1240.0, "oil": oil, "oil_at": 800.0 if oil and oil >= 90 else None,
            "band1": band1, "band1_at": band1_at, "trip": trip, "test": entry,
            "driven": 15 * 60.0}


class Verdict(unittest.TestCase):

    def test_go_with_all_three(self):
        self.assertEqual(standready.verdict(reading()), (standready.GO, []))
        self.assertEqual(standready.verdict(reading(test="before"))[0], standready.GO)

    def test_each_of_the_three_alone_is_a_wait_that_names_it(self):
        for change, name in ((dict(oil=89.0), "the oil"), (dict(band1=False), "band 1"),
                             (dict(test="open", seconds=52.0), "the converter's test")):
            self.assertEqual(standready.verdict(reading(**change)),
                             (standready.WAIT, [name]), change)

    def test_the_oil_at_90_is_enough(self):
        self.assertEqual(standready.verdict(reading(oil=90.0))[0], standready.GO)

    def test_all_three_missing_are_all_named(self):
        word, waits = standready.verdict(reading(oil=87.0, band1=False, test="open"))
        self.assertEqual((word, waits), (standready.WAIT,
                                         ["the oil", "band 1", "the converter's test"]))

    def test_a_reading_not_carried_is_not_enough(self):
        for change in (dict(oil=None), dict(band1=None), dict(test=None)):
            self.assertEqual(standready.verdict(reading(**change))[0],
                             standready.NOT_ENOUGH, change)
        s = reading()
        s["trip"] = None
        self.assertEqual(standready.verdict(s)[0], standready.NOT_ENOUGH)


class Line(unittest.TestCase):

    def test_a_go(self):
        text = standready.line(reading())
        self.assertTrue(text.startswith("GO -- the oil 95 °C, band 1 learnt at 400 s, "
                                        "the converter's test reported at 900 s, "
                                        "14.3 min in"), text)
        self.assertTrue(text.endswith("driven 15.0 min of the trip's 20.0 -- "
                                      "the first stand may begin"), text)

    def test_a_wait_says_what_is_wanted(self):
        text = standready.line(reading(oil=87.0, test="open", seconds=52.0))
        self.assertIn("WAIT -- the oil 87 °C (90 and over wanted)", text)
        self.assertIn("the converter's test NOT reported, 52 s in its window", text)
        self.assertTrue(text.endswith("no long stand yet"), text)

    def test_band_1_learnt_from_the_first_frame_has_no_second(self):
        self.assertIn(", band 1 learnt, ", standready.line(reading(band1_at=None)))
        self.assertIn("band 1 NOT learnt", standready.line(reading(band1=False)))

    def test_not_enough_gives_no_word_on_the_stand(self):
        text = standready.line(reading(test=None))
        self.assertTrue(text.startswith("NOT ENOUGH -- "), text)
        self.assertNotIn("stand", text.split("; ")[-1])

    def test_czech(self):
        text = standready.line(reading(oil=87.0, test="open", seconds=52.0), "cs")
        self.assertTrue(text.startswith("ČEKAT -- olej 87 °C (chce 90 a víc), "
                                        "band 1 naučen v 400 s, "
                                        "test katalyzátoru NEDOBĚHL, 52 s v jeho okně"), text)
        self.assertIn("ujeto 15,0 min z 20,0 min od startu", text)
        self.assertTrue(standready.line(reading(), "cs").startswith("MŮŽEŠ -- olej 95 °C"))


class FrameByFrame(unittest.TestCase):

    def setUp(self):
        self.k, self.t, self.n = standready.Track(), 0.0, 0

    def run_for(self, seconds, rpm=2400, load=50, kmh=60, oil=95, band=1, done=False,
                loop=1):
        """Frames ten times a second: the engine, the road, the oil, and the
        ECU's own with the load, the loop, band 1 and the test's bit."""
        for _ in range(round(seconds / 0.1)):
            self.t += 0.1
            self.n += 1
            q, v = rpm * 4, round(kmh / 0.005)
            for cid, data in ((0x280, bytes((0, 0, q & 0xFF, q >> 8, 0, 30, 0, 0))),
                              (0x1A0, bytes((0, 0x40, v & 0xFF, v >> 8, 0, 0, 0, 0))),
                              (0x420, bytes((0, 0, 0, oil + 60, 0, 0, 0, 0)))):
                self.k.frame(canlog.Frame(round(self.t * 1000), cid, data), self.t)
            for cid, values in ((m59bus.FAST, dict(loop=loop)), (m59bus.CYL, dict(band=band)),
                                (m59bus.REST, dict(page=0, load=load * 100)),
                                (m59bus.REST, dict(page=3, evap_state=0x80 if done else 0))):
                f = canlog.Frame(round(self.t * 1000), cid, m59bus.encode(cid, self.n, values))
                for fields in standready.cells_of(f, self.k.rpm):
                    self.k.cells(fields, self.t)
        return self.k.read()

    def test_the_seconds_are_those_inside_the_tests_window(self):
        s = self.run_for(20)
        self.assertEqual(s["test"]["state"], "open")
        self.assertAlmostEqual(s["test"]["seconds"], 20, delta=0.3)
        for outside in (dict(rpm=4000), dict(rpm=1500), dict(load=20), dict(load=100),
                        dict(loop=0)):
            s = self.run_for(10, **outside)
            self.assertAlmostEqual(s["test"]["seconds"], 20, delta=0.5, msg=outside)
        self.assertEqual(standready.verdict(s), (standready.WAIT, ["the converter's test"]))

    def test_the_report_is_the_ecus_bit_and_ends_the_count(self):
        self.run_for(30)
        s = self.run_for(20, done=True)
        self.assertEqual(s["test"]["state"], "done")
        self.assertAlmostEqual(s["test"]["at"], 30.1, delta=0.05)
        self.assertAlmostEqual(s["test"]["seconds"], 30, delta=0.3)
        self.assertEqual(standready.verdict(s), (standready.GO, []))

    def test_a_long_time_in_the_window_is_no_report(self):
        s = self.run_for(400)
        self.assertEqual((s["test"]["state"], standready.verdict(s)[0]),
                         ("open", standready.WAIT))

    def test_a_trip_met_with_the_bit_set_reported_before_the_capture(self):
        s = self.run_for(5, done=True)
        self.assertEqual(s["test"]["state"], "before")
        self.assertEqual(standready.verdict(s)[0], standready.GO)

    def test_a_new_start_begins_anew(self):
        self.run_for(30)
        self.run_for(5, done=True)
        self.t += 60.0                          # the key off and on
        s = self.run_for(3)
        self.assertEqual(s["test"]["state"], "open")
        self.assertAlmostEqual(s["test"]["seconds"], 3, delta=0.3)
        self.assertAlmostEqual(s["driven"], 3, delta=0.3)
        self.assertAlmostEqual(s["trip"][1] - s["trip"][0], 2.9, delta=0.2)

    def test_the_oil_band_1_and_the_minutes_driven(self):
        s = self.run_for(10, oil=87, band=0, kmh=0)
        self.assertEqual((s["oil"], s["oil_at"], s["band1"], s["driven"]), (87.0, None, False, 0.0))
        s = self.run_for(10, oil=90)
        self.assertAlmostEqual(s["oil_at"], 10.1, delta=0.05)
        self.assertAlmostEqual(s["band1_at"], 10.1, delta=0.05)
        self.assertAlmostEqual(s["driven"], 10, delta=0.3)

    def test_the_oil_wavering_a_degree_at_90_stays_reached(self):
        self.run_for(5, oil=87, done=True)
        self.assertEqual(standready.verdict(self.run_for(2, oil=89, done=True))[1], ["the oil"])
        self.assertEqual(standready.verdict(self.run_for(2, oil=90, done=True))[0], standready.GO)
        for oil in (89, 90, 88):
            s = self.run_for(2, oil=oil, done=True)
            self.assertEqual(standready.verdict(s)[0], standready.GO, oil)
        self.assertIn("the oil 88 °C,", standready.line(s))
        s = self.run_for(2, oil=87, done=True)
        self.assertEqual(standready.verdict(s), (standready.WAIT, ["the oil"]))
        self.assertIn("the oil 87 °C (90 and over wanted)", standready.line(s))

    def test_with_the_engine_stopped_there_is_no_trip(self):
        self.run_for(10)
        self.t += 30.0
        self.k.frame(canlog.Frame(round(self.t * 1000), 0x280, bytes(8)), self.t)
        s = self.k.read()
        self.assertEqual((s["trip"], s["test"]), (None, None))
        self.assertEqual(standready.verdict(s)[0], standready.NOT_ENOUGH)


class Capture(unittest.TestCase):

    def test_123_the_report_and_its_seconds_are_catscans(self):
        path = os.path.join(FIXTURES, "123_tel9r10tune3_z1.txt")
        mine = standready.state(path)["test"]
        rows, bursts, second = ecuframe.read_both(path)
        theirs = catscan.the_test(rows, second, bursts, ())[-1]
        self.assertEqual((mine["state"], theirs["state"]), ("done", "done"))
        self.assertAlmostEqual(mine["at"], theirs["at"], delta=0.01)
        self.assertTrue(260 <= mine["at"] <= 264, mine["at"])
        self.assertAlmostEqual(mine["seconds"], theirs["seconds"], delta=2.0)


    def test_146_stood_with_the_oil_at_87_and_the_test_open(self):
        s = standready.state(os.path.join(FIXTURES, "146_tel9r15drive_z1.txt"), until=785)
        self.assertEqual(standready.verdict(s),
                         (standready.WAIT, ["the oil", "the converter's test"]))
        self.assertEqual(s["oil"], 87.0)
        self.assertTrue(755 <= s["band1_at"] <= 765, s["band1_at"])
        self.assertTrue(45 <= s["test"]["seconds"] <= 60, s["test"]["seconds"])
        self.assertTrue(4.5 * 60 <= s["driven"] <= 5.5 * 60, s["driven"])

    def test_144_began_its_warm_stop_with_all_three(self):
        s = standready.state(os.path.join(FIXTURES, "144_tel9r14drive_z1.txt"), until=1984)
        self.assertEqual(standready.verdict(s), (standready.GO, []))
        self.assertEqual(s["oil"], 95.0)
        self.assertEqual(s["test"]["state"], "done")
        self.assertTrue(1100 <= s["test"]["at"] <= 1125, s["test"]["at"])


if __name__ == "__main__":
    unittest.main()
