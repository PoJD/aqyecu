"""`trimtrend.py`: the trim's four from drive to drive (F20, 28/12/2026)."""

import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trimtrend  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test", "fixtures")


def row(cap, when, release, setting, end, own, **more):
    r = {"cap": cap, "when": when, "release": str(release), "setting": setting, "order": "0",
         "min": "25.0", "reach": "6"}
    for i, c in enumerate(trimtrend.CYLS):
        r.update({f"own{c}": str(own[i]), f"e{c}": str(end[i]), f"m{c}": f"{end[i]:.2f}",
                  f"lo{c}": "0.0", f"hi{c}": "0.0"})
    r.update(more)
    return r


class Parts(unittest.TestCase):

    def test_the_status_s_four_by_cylinder(self):
        # 0x6B2 carries cylinders 1, 3, 4, 2
        self.assertEqual(trimtrend.natural((128, 138, 134, 127)), (128, 127, 138, 134))

    def test_a_display_note_with_the_four_bytes_is_a_row(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "display.csv")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write('time,note\n2026-12-27 01:45,"page 3 CylConfig 8158 (131 / 125 / 137 '
                         '/ 135 on 1 / 2 / 3 / 4, the one four)"\n'
                         '2026-12-27 09:00,"CylConfig 5555"\n')
            got = trimtrend.display_rows(p)
        self.assertEqual(len(got), 1)
        self.assertEqual([got[0][f"e{c}"] for c in trimtrend.CYLS], ["131", "125", "137", "135"])
        self.assertEqual((got[0]["when"], got[0]["number"], got[0]["cap"]),
                         ("2026-12-27 01:45", "8158", ""))

    def test_a_display_row_takes_the_image_of_the_capture_before_it(self):
        own = (128, 131, 137, 132)
        rows = [row("140", "2026-12-26 21:06", 13, "tooth48+early30", (131, 127, 139, 131), own)]
        shown = [{"when": "2026-12-27 01:45", "cap": "", "number": "8158",
                  "e1": "131", "e2": "125", "e3": "137", "e4": "135"},
                 {"when": "2026-12-20 10:00", "cap": "", "number": "5555",
                  "e1": "128", "e2": "128", "e3": "128", "e4": "128"}]
        got = trimtrend.merged(rows, shown)
        self.assertEqual([r["cap"] for r in got], ["140", ""])      # none before the first capture
        self.assertEqual(trimtrend.group(got[1]), ("13", "tooth48+early30"))
        self.assertEqual(got[1]["own2"], "131")

    def test_the_table_is_apart_by_image_and_setting(self):
        rows = [row("137", "2026-12-25 23:00", 12, "tooth48", (130, 128, 138, 134),
                    (131, 127, 136, 134), order="1"),
                row("140", "2026-12-26 21:06", 13, "tooth48+early30", (131, 127, 139, 131),
                    (128, 131, 137, 132), hi3="60.0")]
        out = io.StringIO()
        trimtrend.table(rows, [], out)
        text = out.getvalue()
        self.assertEqual(text.count("the image's own four"), 2)
        self.assertIn("release 13, the idle's setting tooth48+early30; the image's own four "
                      "128 / 131 / 137 / 132", text)
        self.assertIn("137*", text)                                  # an order ran in it
        self.assertIn("131 (+3) 127 (-4) 139 (+2) 131 (-1)", text)
        self.assertIn("hi  60", text)

    def test_the_figure_has_a_point_a_cylinder_and_a_ring_on_a_limit(self):
        own = (128, 131, 137, 132)
        rows = [row("140", "2026-12-26 21:06", 13, "tooth48+early30", (131, 127, 139, 131), own,
                    hi3="60.0"),
                row("141", "2026-12-27 12:00", 13, "tooth48+early30", (131, 127, 140, 130), own),
                row("144", "2026-12-27 22:00", 14, "tooth48+early30", (129, 128, 137, 131), own)]
        shown = [{"when": "2026-12-27 01:45", "cap": "", "number": "8158",
                  "e1": "131", "e2": "125", "e3": "137", "e4": "135"}]
        svg = trimtrend.render(rows, shown, "cs")
        self.assertTrue(svg.startswith("<svg") and svg.rstrip().endswith("</svg>"))
        self.assertEqual(svg.count('r="3.5"'), 16)                  # four rows, four cylinders
        self.assertEqual(svg.count('fill="#fcfcfb" stroke='), 4)    # the display's, hollow
        self.assertEqual(svg.count('r="7"'), 1)                     # cylinder 3 on its limit
        self.assertEqual(svg.count("<polyline"), 4)                 # release 13's alone: three points
        self.assertIn(">verze<", svg)
        self.assertEqual(svg.count("tooth48+early30"), 1)   # said once, where it changes
        self.assertIn(">MFD<", svg)

    def test_a_row_is_written_and_replaced(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.csv")
            new = {k: 0 for k in trimtrend.FIELDS}
            new.update(cap="140", when="2026-12-26 21:06", setting="tooth48", min=25.04, m1=131.256)
            rows = trimtrend.upsert([], new)
            rows = trimtrend.upsert(rows, dict(new, min=26.0))
            trimtrend.save(rows, p)
            got = trimtrend.load(p)
        self.assertEqual(len(got), 1)
        self.assertEqual((got[0]["min"], got[0]["m1"]), ("26.0", "131.26"))


class Capture(unittest.TestCase):

    def test_108_the_first_long_stop_on_a_trimming_image(self):
        """Release 6 on its own four, 128 / 128 / 138 / 134: forty minutes
        of warm standing idle, the trim taking from 3 and giving 4 to its
        reach of four steps."""
        r = trimtrend.measure(os.path.join(FIXTURES, "108_tel8r6trim_z1.txt"))
        self.assertEqual((r["cap"], r["release"], r["setting"], r["order"], r["reach"]),
                         ("108", 6, "-", 0, 4))
        self.assertEqual(r["when"], "2026-12-22 00:02")
        self.assertEqual([r[f"own{c}"] for c in trimtrend.CYLS], [128, 128, 138, 134])
        self.assertEqual([r[f"e{c}"] for c in trimtrend.CYLS], [129, 127, 134, 138])
        self.assertAlmostEqual(r["min"], 41.2, delta=0.3)
        self.assertAlmostEqual(r["lo3"], 38, delta=2)               # 3 on its lowest byte
        self.assertAlmostEqual(r["hi4"], 32, delta=2)               # 4 on its highest
        self.assertEqual((r["hi1"], r["lo4"]), (0.0, 0.0))

    def test_a_capture_without_a_trimming_image_gives_no_row(self):
        """`97`: a `-tel5` image, its four the recipe's; `114`: a trimming
        image with a SET standing (C14's stop 6), the trim off."""
        for name in ("97_cyl2860_z1.txt", "114_tel8r6c14b6_z1.txt"):
            self.assertIsNone(trimtrend.measure(os.path.join(FIXTURES, name)), name)

    def test_the_file_has_every_drive_s_row(self):
        rows = trimtrend.load()
        caps = {r["cap"] for r in rows}
        self.assertLessEqual({"108", "132", "140", "144", "146"}, caps)
        self.assertEqual([r["cap"] for r in rows],
                         [r["cap"] for r in sorted(rows, key=lambda r: (r["when"], int(r["cap"])))])
        for r in rows:
            for c in trimtrend.CYLS:
                self.assertTrue(124 <= int(r[f"e{c}"]) <= 140, r)
                self.assertLessEqual(abs(int(r[f"e{c}"]) - int(r[f"own{c}"])), int(r["reach"]), r)
        last = next(r for r in rows if r["cap"] == "146")
        self.assertEqual((last["release"], last["setting"]), ("15", "tooth48+early30"))


if __name__ == "__main__":
    unittest.main()
