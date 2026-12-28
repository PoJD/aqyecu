"""readiness.py: the ECU's own tests in words.

- the byte: which tests are left, the page's state, the phrase in both
  languages -- all run, none run (as a write or a clearing leaves it), some;
- a capture's rows: the byte as it changes, each test as it closes, a
  clearing that opens them again, the lines `ecuframe.py --faults` prints;
- the three places that say it: `ecuframe.report_faults()`, `ecuclear.py`'s
  listening (its own test) and the live page's state and header
  (`test_livepage.py`); `catscan.py`'s first line is made of the same
  (`test_catscan.py`, on `130` and `146`)."""
import collections
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "ecu")]

import ecuframe  # noqa: E402
import readiness  # noqa: E402

Row = collections.namedtuple("Row", "t fields page", defaults=(6,))


class TheByte(unittest.TestCase):
    def test_a_write_leaves_this_ecus_five(self):
        self.assertEqual(readiness.FRESH, 0x6D)
        self.assertEqual(readiness.left(0x6D), [0, 2, 3, 5, 6])
        self.assertEqual(len(readiness.TESTS), 8)
        self.assertTrue(all(len(t) == 4 for t in readiness.TESTS))

    def test_what_a_page_shows(self):
        self.assertIsNone(readiness.state(None))
        self.assertEqual(readiness.state(0x09), {
            "byte": 9, "of": 5, "done": 3, "left": [0, 3], "cs": ["kat", "sek. vzduch"],
            "en": ["converter", "sec. air"], "fresh": False})
        self.assertEqual(readiness.state(0x00)["done"], 5)
        self.assertTrue(readiness.state(0x6D)["fresh"])
        self.assertEqual(readiness.state(0x6D)["done"], 0)

    def test_in_words(self):
        self.assertEqual(readiness.words(0x00), "readiness 00: all 5 of the ECU's tests have run")
        self.assertEqual(readiness.words(0x01),
                         "readiness 01: 4 of the ECU's 5 tests have run; left: the converter's")
        self.assertEqual(readiness.words(0x6D),
                         "readiness 6D: none of the ECU's 5 tests has run yet (as a write or a "
                         "clearing leaves it); left: the converter's, the tank's venting's, the "
                         "secondary air's, the probes', the probes' heaters'")
        self.assertEqual(readiness.words(None), "readiness not heard")
        self.assertEqual(readiness.words(0x08, "cs"),
                         "připravenost 08: proběhlo 4 z 5 testů jednotky; zbývá: sekundární vzduch")
        self.assertEqual(readiness.words(0x00, "cs"),
                         "připravenost 00: všech 5 testů jednotky proběhlo")
        self.assertIn("žádný z 5 testů jednotky ještě neproběhl", readiness.words(0x6D, "cs"))
        self.assertEqual(readiness.words(None, "cs"), "připravenost neslyšena")


class ACapture(unittest.TestCase):
    SECOND = [Row(0.5, {"ready": 0x6D}), Row(1.0, {"ready": 0x6D}), Row(2.0, {}),
              Row(109.0, {"ready": 0x65}), Row(831.0, {"ready": 0x01}),
              Row(900.0, {"ready": 0x01}), Row(1500.0, {"ready": 0x00})]

    def test_each_test_as_it_closes(self):
        seen = readiness.changes(self.SECOND)
        self.assertEqual(seen, [(0.5, 0x6D), (109.0, 0x65), (831.0, 0x01), (1500.0, 0x00)])
        self.assertEqual(readiness.closings(seen),
                         [(109.0, 3, True), (831.0, 2, True), (831.0, 5, True), (831.0, 6, True),
                          (1500.0, 0, True)])
        lines = readiness.lines(self.SECOND)
        self.assertIn("at the start, 0 s: readiness 6D: none of the ECU's 5 tests", lines[0])
        self.assertEqual(lines[1].split(), "109 s closed: the secondary air's".split())
        self.assertIn("closed: the tank's venting's, the probes', the probes' heaters'", lines[2])
        self.assertEqual(lines[-1], "at the end: readiness 00: all 5 of the ECU's tests have run")

    def test_a_clearing_opens_them_again(self):
        second = [Row(1.0, {"ready": 0x08}), Row(40.0, {"ready": 0x6D})]
        self.assertEqual(readiness.closings(readiness.changes(second)),
                         [(40.0, 0, False), (40.0, 2, False), (40.0, 5, False), (40.0, 6, False)])
        lines = readiness.lines(second)
        self.assertIn("OPEN AGAIN (a clearing): the converter's, the tank's venting's, the probes', "
                      "the probes' heaters'", lines[1])
        self.assertIn("none of the ECU's 5 tests has run yet", lines[-1])

    def test_a_capture_without_the_byte_and_one_that_never_changes(self):
        self.assertEqual(readiness.lines([Row(1.0, {}), Row(2.0, {"air": 3})]), [])
        still = readiness.lines([Row(1.0, {"ready": 0x08}), Row(9.0, {"ready": 0x08})])
        self.assertEqual(still, ["at the start, 1 s: readiness 08: 4 of the ECU's 5 tests have "
                                 "run; left: the secondary air's"])


class InTheFaultReport(unittest.TestCase):
    def test_ecuframes_fault_report_says_it(self):
        """`93`, a capture of a clearing over CAN, the engine stopped: the
        memory empty, and the byte as the clearing left it."""
        path = os.path.join(os.path.dirname(HERE), "test", "fixtures", "93_wot4tel3clear_z1.txt")
        out = io.StringIO()
        self.assertTrue(ecuframe.report_faults("93", ecuframe.read_both(path)[2], out))
        text = out.getvalue().splitlines()
        at = next(i for i, x in enumerate(text) if "the ECU's own tests since the last clearing" in x)
        self.assertIn("readiness 6D: none of the ECU's 5 tests has run yet", text[at + 1])


if __name__ == "__main__":
    unittest.main()
