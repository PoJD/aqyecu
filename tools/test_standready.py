"""standready.py: whether a drive's first long stand may begin.

- the verdict on made-up readings: GO only with the oil at 90 C, band 1
  learnt and the converter's test reported; each of the three missing alone
  is a WAIT that names it; a reading the capture does not carry is NOT
  ENOUGH; the one line in both languages;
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


class Capture(unittest.TestCase):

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
