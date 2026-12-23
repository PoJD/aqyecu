#!/usr/bin/env python3
"""The frames designed anew (m59bus.py, frames.md; `...-tel9`): the desk's
checks as tests, the older design's own checks run on this one's code, and
frames.md against the layout. No ECU image."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m59bus as b   # noqa: E402
import m59tel as t   # noqa: E402


class TheFrames(unittest.TestCase):
    def test_every_check(self):
        for what, ok in b.checks():
            self.assertTrue(ok, what)

    def test_what_is_no_frame(self):
        self.assertIsNone(b.decode(0x6B0, bytes(8)))
        self.assertIsNone(b.decode(b.FAST, bytes(7)))
        self.assertIsNone(b.decode(b.REST, bytes((0x91, *bytes(7)))))
        self.assertEqual(b.decode(b.CYL, bytes(8))["cylinder"], 1)
        with self.assertRaises(ValueError):
            b.encode(b.REST, 0, {"page": b.FAULT_PAGE})

    def test_a_frame_by_hand(self):
        d = b.decode(b.FAST, bytes((0xA5, 0x34, 0x12, 9, 60, 128, 0xCD, 0x80)))
        self.assertEqual(d, {"counter": 5, "cyl": 2, "nocount": 0, "loop": 1,
                             "maf": 0x1234, "plate": 9, "spark": 60, "front": 128,
                             "lambda": 0x80CD})
        d = b.decode(b.CYL, bytes((0x92, 0xFF, 0xFF, 3, 4, 5, 0, 138)))
        self.assertEqual((d["cylinder"], d["counter"], d["batch"], d["band"],
                          d["rough"], d["factor"]), (3, 2, 1, 1, -1, 138))

    def test_the_document_has_every_field(self):
        with open(os.path.join(HERE, "frames.md"), encoding="utf-8") as f:
            text = f.read()
        for ln in b.layout().splitlines():
            self.assertIn(ln.rstrip(), text)

    def test_the_older_images_are_not_touched(self):
        with t.tel8():
            was = t.place(second=True)
        with t.tel9():
            t.place(second=True)
        with t.tel8():
            self.assertEqual(was, t.place(second=True))
        self.assertFalse(t._TEL9)


class TheOlderChecks(unittest.TestCase):
    """The four kept, the requests and the trim are `...-tel8`'s: its own
    checks on this design's code."""

    def held(self, checks):
        with t.target():
            for what, ok in checks(None, t.tel9):
                self.assertTrue(ok, what)

    def test_the_four_saved(self):
        self.held(t.checks_tel6)

    def test_the_trim(self):
        self.held(t.checks_tel8)

    def test_the_trims_target(self):
        self.held(t.checks_target)


if __name__ == "__main__":
    unittest.main()
