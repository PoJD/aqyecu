#!/usr/bin/env python3
"""The frames designed anew (m59bus.py, frames.md; `...-tel9`): the desk's
checks as tests, the older design's own checks run on this one's code, and
frames.md against the layout. No ECU image."""

import json
import os
import sys
import tempfile
import unittest
from unittest import mock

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
        self.assertIsNone(b.decode(b.REST, bytes((0xE1, *bytes(7)))))      # page 14: none (13 from release 20)
        self.assertEqual(b.decode(b.CYL, bytes(8))["cylinder"], 1)
        with self.assertRaises(ValueError):
            b.encode(b.REST, 0, {"page": b.FAULT_PAGE})

    def test_page_11(self):
        # the knock control's counts and the camshaft's edge (release 19)
        d = b.decode(b.REST, bytes((0xB3, 41 << 2 | 2, 7, 1, 3, 0x34, 0x12, 177)))
        self.assertEqual((d["page"], d["knock_slot"], d["knock_cylinder"], d["cam_ref"]), (11, 2, 4, 119))
        self.assertEqual((d["knock_ref"], d["knock_level"], d["knock_put"], d["knock_judged"], d["cam_edge"]),
                         (7, 1, 3, 0x1234, 177))
        self.assertEqual(b.FAR_PAGES, (b.FAULT_PAGE, b.KNOCK_PAGE, b.TEETH_PAGE, b.HEARD_PAGE))

    def test_page_12(self):
        # the crank's teeth on the fuel cut (release 19): a pair a frame, the sums signed
        d = b.decode(b.REST, bytes((0xC3, 0x03, 0xFE, 0xFF, 0x34, 0x12, 200, 201)))
        self.assertEqual((d["page"], d["teeth_pair"], d["teeth_cut"]), (12, 1, 1))
        self.assertEqual(b.TEETH_PAIRS[d["teeth_pair"]], (3, 2))
        self.assertEqual((d["teeth_first"], d["teeth_second"], d["teeth_first_n"], d["teeth_second_n"]),
                         (-2, 0x1234, 200, 201))
        d = b.decode(b.REST, bytes((0xC3, 0x00, *bytes(6))))
        self.assertEqual((b.TEETH_PAIRS[d["teeth_pair"]], d["teeth_cut"]), ((1, 4), 0))
        # the pairs are the cylinder counter's 0 and 2, 1 and 3: the same teeth a revolution apart
        self.assertEqual([tuple(b.t.FIRING[k] for k in (p, p + 2)) for p in (0, 1)], list(b.TEETH_PAIRS))

    def test_page_13(self):
        # how loud each decided knock was (release 20): the last two, with their numbers
        d = b.decode(b.REST, bytes((0xD3, (64 & 63) << 2 | 3, 30, 20, (65 & 63) << 2 | 1, 25, 24, 65)))
        self.assertEqual((d["page"], b.heard(d)), (13, [(64, 2, 30, 20), (65, 3, 25, 24)]))
        # the count turned over; an entry the boot left at nought; one alone since the boot
        d = b.decode(b.REST, bytes((0xD3, 63 << 2, 30, 20, 0, 25, 24, 0)))
        self.assertEqual(b.heard(d), [(255, 1, 30, 20), (0, 1, 25, 24)])
        self.assertEqual(b.heard(b.decode(b.REST, bytes((0xD3, *bytes(7))))), [])
        self.assertEqual(b.heard(b.decode(b.REST, bytes((0xD3, 0, 0, 0, 1 << 2 | 2, 9, 8, 1)))), [(1, 4, 9, 8)])

    def test_the_pages_by_the_release(self):
        """Release 11 sends the image's own four and the scan's place; those before it do
        not. Release 16 sends the converter's test on page 10, and a page then comes
        round every 400 ms."""
        self.assertEqual([b.last_page(r) for r in (10, 11, 15, 16, 18, 19, 20, 255)], [8, 9, 9, 10, 10, 12, 13, 13])
        self.assertEqual([b.page_ms(r) for r in (10, 15, 16, 19, 20)], [320, 360, 400, 480, 520])
        d = b.decode(b.REST, bytes((0xA3, 98, 110, 0xC4, 0x09, 0x80, 7, 9)))
        self.assertEqual((d["page"], d["cat_mean"], d["cat_temp"], d["cat_count"],
                          d["cat_state"], d["cat_rear"], d["cat_model"]),
                         (10, 98, 110, 2500, 0x80, 7, 9))
        d = b.decode(b.REST, bytes((0x90, 131, 136, 134, 127, 0xA2, 0, 0)))
        self.assertEqual((d["page"], [d[f"own{c}"] for c in (1, 2, 3, 4)]), (9, [131, 127, 136, 134]))

    def test_the_scans_place(self):
        at = b.t.SCAN_TABLE[0] & 0xFF
        ages = [b.scan_age(at + 4 * k) for k in range((b.t.SCAN_TABLE[1] - b.t.SCAN_TABLE[0]) // 4)]
        self.assertTrue(all(a is not None and 0 <= a <= 9 for a in ages), ages)
        for bad in (at + 1, at - 4 & 0xFF, at + 4 * len(ages) & 0xFF):
            self.assertIsNone(b.scan_age(bad), bad)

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

    def test_the_document_says_how_often_each_comes(self):
        """frames.md, *How often each comes round*, against `page_ms()` and `last_page()`."""
        with open(os.path.join(HERE, "frames.md"), encoding="utf-8") as f:
            text = f.read().split("### How often each comes round")[1].split("**b0 of the three**")[0]
        rows = {c[0].strip(): [x.strip() for x in c[1:]] for c in
                (line.strip("|\n ").split("|") for line in text.splitlines() if line.startswith("|"))}
        each = [b.page_ms(r) for r in (10, 15, 18, 19, 20)]
        self.assertEqual(rows["`0x6B6`, the last page"], [str(b.last_page(r)) for r in (10, 15, 18, 19, 20)])
        self.assertEqual(rows["each page from 1 on"], [f"{ms} ms" for ms in each])
        self.assertEqual(rows["page 6: a fault's record, three parts"], [f"{3 * ms / 1000:.2f} s" for ms in each])
        self.assertEqual(rows["page 6: a freeze frame, four parts (from release 14)"][1:],
                         [f"{4 * ms / 1000:.2f} s" for ms in each[1:]])
        self.assertEqual(rows["page 11: the knocks, each cylinder"][3:], [f"{4 * ms / 1000:.2f} s" for ms in each[3:]])
        self.assertEqual(rows["page 12: the compression, each pair"][3:], [f"{2 * ms / 1000:.2f} s" for ms in each[3:]])
        self.assertEqual(rows["page 13: how loud, two knocks"], ["—", "—", "—", "—", f"{each[4]} ms"])

    def test_the_older_images_are_not_touched(self):
        with t.tel8():
            was = t.place(second=True)
        with t.tel9():
            t.place(second=True)
        with t.tel8():
            self.assertEqual(was, t.place(second=True))
        self.assertFalse(t._TEL9)


class TheCodeKept(unittest.TestCase):
    """What `freeze()` refuses to keep: release 13's second build was kept
    with bank 8's code five bytes over its bound (26/12/2026)."""

    def frozen(self, code):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(b, "image_code", lambda: code):
            path = os.path.join(d, "kept.json")
            n = b.freeze(1, path)
            with open(path, encoding="utf-8") as f:
                return n, json.load(f)

    def test_a_banks_bound(self):
        import m59tune
        self.assertEqual(b.END, m59tune.END)
        self.assertEqual([b.bound(k) for k in (3, 7, 8, 9)], [0x0FFF8, 0x1FFF8, b.END, 0x27FF8])

    def test_code_under_its_bound_is_kept(self):
        code = {a: (0xFF, 1) for a in range(b.END - 4, b.END)}
        code.update({a: (0xFF, 2) for a in range(0x1FFF0, 0x1FFF8)})
        n, kept = self.frozen(code)
        self.assertEqual((n, sorted(kept["1"])), (12, ["1FFF0", "23FEC"]))

    def test_code_past_it_is_not(self):
        for at, lim in ((b.END, b.END), (0x1FFF8, 0x1FFF8), (0x27FFF, 0x27FF8)):
            with self.assertRaisesRegex(ValueError, f"code at 0x{at:05X}, at or past its bank's bound 0x{lim:05X}"):
                self.frozen({at: (0xFF, 1)})

    def test_two_parts_on_one_byte_are_not(self):
        parts = [(0x23000, b"\x01\x02\x03\x04", {}), (0x23003, b"\x05", {})]
        with mock.patch.object(t, "placed", lambda *a, **k: parts), \
                mock.patch.object(t, "build_wrap", lambda: (None, b"")):
            with self.assertRaisesRegex(ValueError, "two parts on 0x23003"):
                b.image_code()
        with mock.patch.object(t, "placed", lambda *a, **k: parts[:1]), \
                mock.patch.object(t, "build_wrap", lambda: (None, b"")):
            self.assertEqual(sorted(b.image_code()), [0x23000, 0x23001, 0x23002, 0x23003])

    def test_the_source_as_it_stands_is_kept_whole(self):
        code = b.image_code()
        self.assertFalse([a for a in code if a >= 0xC000 and a >= b.bound(a >> 14)])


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
