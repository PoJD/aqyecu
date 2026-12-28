#!/usr/bin/env python3
"""Tests for displaylog.py -- the display's drive summaries.

What is held: the album page's items are read with their local time; the
data file round-trips; drives are compared before and after a moment, the
short ones left out, the shift in drive-to-drive noise.
"""

from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from unittest import mock

import displaylog as dl


class AlbumTest(unittest.TestCase):

    def test_items(self):
        data = [None, [["id1", ["https://x/a", 1, 1], 1795669503915, "h", 3600000],
                       ["id2", ["https://x/b", 1, 1], 1795669512145, "h", 3600000]]]
        html = ("<script>AF_initDataCallback({key: 'ds:1', hash: '2', data:"
                + json.dumps(data) + ", sideChannel: {}});</script>")
        got = dl.block_items(dl.album_block(html))
        self.assertEqual(got[0], ("2026-11-26 06:05:03", "https://x/a"))
        self.assertEqual(len(got), 2)

    def test_every_page_of_the_album_is_read(self):
        """The share page holds the oldest 300 items: on 23/12/2026 the
        drive's last twenty stood on the next page."""
        item = lambda n, ms: [n, [f"https://x/{n}", 1, 1], ms, "h", 3600000]  # noqa: E731
        first = ("<script>AF_initDataCallback({key: 'ds:1', hash: '2', data:"
                 + json.dumps([None, [item("a", 1795669503915)], "TOKEN"])
                 + ", sideChannel: {}});</script>")
        second = ")]}'\n\n" + json.dumps([["wrb.fr", dl.PAGE_CALL, json.dumps(
            [None, [item("b", 1795669512145)], ""]), None], ["di", 5]]) + "\n25\n[]"
        asked = []

        class Answer(io.BytesIO):
            def geturl(self):
                return "https://photos.google.com/share/NAME?key=KEY"

        def opened(url, data=None, timeout=None):
            asked.append(data)
            return Answer((second if data else first).encode())

        with mock.patch.object(dl.urllib.request, "urlopen", opened):
            got = dl.album("https://short/link")
        self.assertEqual([u for _, u in got], ["https://x/a", "https://x/b"])
        self.assertEqual(len(asked), 2)
        sent = json.loads(dl.urllib.parse.parse_qs(asked[1].decode())["f.req"][0])
        self.assertEqual(json.loads(sent[0][0][1]), ["NAME", "TOKEN", None, "KEY"])


class DataTest(unittest.TestCase):

    def test_round_trip_and_compare(self):
        rows = []
        for i, h in enumerate([60, 62, 58, 61, 59, 60, 63]):
            rows.append({"time": f"2026-11-0{i + 1} 10:00", "drv_min": "12",
                         "drv_health": str(h)})
        for i, h in enumerate([45, 47, 44]):
            rows.append({"time": f"2026-11-2{i} 10:00", "drv_min": "12",
                         "drv_health": str(h)})
        rows.append({"time": "2026-11-25 10:00", "drv_min": "2",
                     "drv_health": "99"})                 # too short: left out
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.csv")
            dl.save(rows, path)
            back = dl.load(path)
        self.assertEqual(len(back), len(rows))
        bm, bn, am, an, z = dl.compare(back, "2026-11-15")["drv_health"]
        self.assertEqual((bm, bn, am, an), (60.0, 7, 45.0, 3))
        self.assertLess(z, -dl.Z_MOVED)


class NotKnownTest(unittest.TestCase):

    def test_the_display_s_not_known_is_left_out(self):
        """From the converter's 3.0 "not known" is a figure under the row's
        range: -1, -64.5 on the deviations. Not a reading; a real 0 is."""
        self.assertEqual(dl.reading("drv_health", -1.0), "")
        self.assertEqual(dl.reading("drv_knocks", -1.0), "")
        self.assertEqual(dl.reading("drv_weak", -64.5), "")
        self.assertEqual(dl.reading("drv_weak", -1.0), "-1")
        self.assertEqual(dl.reading("drv_knocks", 0.0), "0")
        self.assertEqual(dl.reading("drv_retard", 0.0), "0")
        self.assertEqual(dl.reading("drv_misf", None), "")
        for v in (-100.8, -100.78):               # one decimal or two (the audit's X03.1)
            self.assertEqual((dl.reading("adapt1", v), dl.reading("adapt2", v)), ("", ""))
        self.assertEqual(dl.reading("adapt1", -7.8), "-7.8")

    def test_version_3_0_s_rows(self):
        """3.0 as flashed (19/12): WeakBy's "not known" is -0.02, the
        retard's -0.75, DrvWeakCyl's 0; a real reading stays."""
        self.assertEqual(dl.reading("weak_by", -0.02), "")
        self.assertEqual(dl.reading("weak_by", 0.32), "0.32")
        self.assertEqual(dl.reading("drv_retard", -0.75), "")
        self.assertEqual(dl.reading("drv_retard", 3.0), "3")
        self.assertEqual(dl.reading("weak_cyl", 0.0), "")
        self.assertEqual(dl.reading("weak_cyl", 1.0), "1")
        self.assertEqual(dl.reading("adapt1", -100.8), "")
        self.assertEqual(dl.reading("drv_misf_ecu", 1.1), "1.1")

    def test_the_ecu_s_misfires_are_not_the_dips(self):
        """DrvMisf from 3.0 is compared only with DrvMisf from 3.0."""
        rows = [{"time": "2026-11-01 10:00", "drv_min": "12", "drv_misf": "7"},
                {"time": "2026-12-20 10:00", "drv_min": "12", "drv_misf_ecu": "1"}]
        got = dl.compare(rows, "2026-12-19")
        self.assertEqual(got["drv_misf"][:4], (7.0, 1, None, 0))
        self.assertEqual(got["drv_misf_ecu"][:4], (None, 0, 1.0, 1))
        self.assertEqual(set(dl.NOT_KNOWN) | {"time", "drv_min", "note"},
                         set(dl.FIELDS))

    def test_version_7_0_s_names(self):
        """DrvMisfIdle is 3.0's DrvMisf renamed; 7.0's DrvMisf, every
        misfire of the drive, has a column of its own and is not compared;
        the dips' option is refused on a drive since 3.0."""
        with mock.patch.object(dl, "load", lambda: []), \
                mock.patch.object(dl, "save") as kept:
            dl.main(["add", "--time", "2026-12-23 03:58", "--drv-misf-idle", "1.4",
                     "--drv-misf-all", "37"])
            row = kept.call_args[0][0][0]
            with self.assertRaises(SystemExit):
                dl.main(["add", "--time", "2026-12-23 03:58", "--drv-misf", "37"])
        self.assertEqual((row["drv_misf_ecu"], row["drv_misf_all"], row["drv_misf"]),
                         ("1.4", "37", ""))
        self.assertNotIn("drv_misf_all", [f[0] for f in dl.FIGURES])


class TheNeedOfFuel(unittest.TestCase):
    """`fuel_need()`: the display's two cells as one figure, beside the
    captures' two."""

    def test_the_sum_of_the_two_cells_and_the_captures_beside_it(self):
        def drive(time, minutes, one, two):
            return dict.fromkeys(dl.FIELDS, "") | {"time": time, "drv_min": minutes, "adapt1": one, "adapt2": two}
        rows = [drive("2026-12-20 10:00", "20", "-5.5", "7.0"), drive("2026-12-21 10:00", "20", "-6.25", "7.81"),
                drive("2026-12-21 12:00", "0", "-7", "3"),            # no warm idle: its controller is not known
                drive("2026-12-22 10:00", "20", "", "7.0"), drive("2026-12-23 10:00", "20", "-4.0", "6.0")]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "captures.csv")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("cap,date,map_need_idle,map_need_part\n1,2026-12-20,-0.8,5.0\n2,2026-12-23,1.0,\n3,2026-12-23,,\n")
            got = dl.fuel_need(rows, "2026-12-22 00:00", path)
        self.assertEqual([round(v, 2) for v in got["Adapt1 + Adapt2, the display"]], [1.53, 2, 2.0, 1])
        self.assertEqual(got["the need at the idle, the captures"], (-0.8, 1, 1.0, 1))
        self.assertEqual(got["the need at 10-19 g/s, the captures"], (5.0, 1, None, 0))


if __name__ == "__main__":
    unittest.main()
