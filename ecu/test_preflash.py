#!/usr/bin/env python3
"""The gate before a write (preflash.py; README.md, *The gate before a
write*): the verdicts kept and what refuses one. No ECU image: the checks
themselves need the owner's, and are run on the very image to be written."""

import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cylfuel         # noqa: E402
import preflash as p   # noqa: E402
import sparkmap        # noqa: E402

SHA = "ab" * 32


def verdict(**more):
    return {"format": p.FORMAT, "passed": True,
            "checks": [{"check": n, "passed": True, "words": ""} for n, _, _ in p.CHECKS], **more}


class TheVerdict(unittest.TestCase):
    def why(self, v):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({SHA: v} if v else {}, f)
        self.addCleanup(os.unlink, f.name)
        return p.refusal(SHA, f.name)

    def test_a_whole_passed_one_lets_the_image_be_written(self):
        self.assertIsNone(self.why(verdict()))

    def test_none_and_no_file_refuse(self):
        self.assertIn("no verdict", self.why(None))
        self.assertIn("no verdict", p.refusal(SHA, os.path.join(tempfile.gettempdir(), "no such.json")))

    def test_one_of_older_checks_refuses(self):
        self.assertIn("run them again", self.why(verdict(format=p.FORMAT - 1)))

    def test_a_failed_check_refuses_whatever_the_sum_says(self):
        v = verdict()
        v["checks"][3]["passed"] = False
        self.assertIn("did not pass", self.why(v))
        self.assertIn("did not pass", self.why(verdict(passed=False)))

    def test_a_check_left_out_refuses(self):
        v = verdict()
        v["checks"].pop()
        self.assertIn("leaves checks out", self.why(v))


class TheStored(unittest.TestCase):
    def test_every_verdict_kept_is_of_a_released_image(self):
        with open(os.path.join(p.HERE, "tel_releases.json"), encoding="utf-8") as f:
            text = f.read()
        for sha, v in p.verdicts().items():
            self.assertIn(sha, text)
            self.assertEqual(v["passed"], all(c["passed"] for c in v["checks"]))


class TheProcessorStopped(unittest.TestCase):
    def test_an_image_that_does_not_start_fails_every_check(self):
        got = p.judge(b"\xFF" * 0x40000, b"\xFF" * 0x40000)
        self.assertEqual({n for n, ok, _ in got if not ok}, {n for n, _, _ in p.CHECKS})


class TheComparison(unittest.TestCase):
    A = ((80.0,) * 4, (8000.0,) * 4, 90)

    def test_apart(self):
        b = ((80.0, 80.0, 81.5, 80.0), (8000.0, 8160.0, 8000.0, 8000.0), 90)
        self.assertEqual(p.apart(self.A, b), (1.5, 0.020000000000000018))
        self.assertEqual(p.apart(self.A, ((80.0,) * 3, (1.0,) * 4, 0)), (999.0, None))
        self.assertIsNone(p.apart(self.A, ((80.0,) * 4, (0.0,) * 4, 90))[1])
        self.assertEqual(p.apart(((80.0,) * 4, (0.0,) * 4, 9), ((80.0,) * 4, (0.0,) * 4, 9)), (0.0, 0.0))

    def test_a_scattered_point_has_to_meet_once(self):
        far = ((82.0,) * 4, (8000.0,) * 4, 90)
        self.assertIsNone(p.nearest([self.A, far], [far]))
        self.assertEqual(p.nearest([self.A], [far])[0], 2.0)


class ByTheMaps(unittest.TestCase):
    """`--changes maps`: the reading of the image before moved by what the
    two images' maps say, each cylinder by its own."""
    OLD = {"fuel": {1: 128, 2: 128, 3: 138, 4: 134}, "spark": 20, "air": 0}
    NEW = {"fuel": {1: 131, 2: 127, 3: 136, 4: 134}, "spark": 22, "air": -1}

    def moved(self, plate, pulse=8000.0):
        x = ((80.0,) * 4, (pulse,) * 4, 90, 91)
        with mock.patch.multiple(sparkmap, air_grid=lambda i: i["air"], grid=lambda i: i["spark"],
                                 air_steps=lambda g, rpm, c: g, lookup=lambda g, rpm, a6: g), \
                mock.patch.multiple(cylfuel, maps_of=lambda i: i["fuel"], at=lambda rows, rpm, a6: rows):
            return x, p.as_maps(self.OLD, self.NEW, (3000, 850, plate), x, x)

    def test_each_cylinder_by_its_own_map(self):
        """The latches' order is 1, 2, 3, 4 and not the ECU's firing order."""
        _, got = self.moved(p.OPEN)
        self.assertEqual([round(8 * v) for v in got[1]],
                         [round(64000 * f) for f in (131 / 128, 127 / 128, 136 / 138, 1.0)])

    def test_the_spark_is_the_main_maps_with_the_plate_open_alone(self):
        x, got = self.moved(p.OPEN)
        self.assertEqual(got[0], (80.0 - sparkmap.STEP_DEG,) * 4)       # two steps earlier, one off by the air
        self.assertEqual(self.moved(p.SHUT)[1][0], (80.0 + sparkmap.STEP_DEG,) * 4)
        self.assertEqual(self.moved(p.SHUT, 0.0)[1][0], (80.0,) * 4)            # the fuel cut: no map in it
        self.assertEqual(p.as_maps(self.OLD, self.NEW, (3000, 850, p.OPEN), (x[0][:3], *x[1:]), x)[0], x[0][:3])


class TheImage(unittest.TestCase):
    def test_what_is_ours(self):
        orig = b"\xff" * 0x40000
        img = bytearray(orig)
        img[0x23000:0x23004] = b"\x01\xff\x02\x03"   # an erased byte inside a code is the code's
        i = p.Image(img, orig)
        self.assertEqual([k for k in range(0x40000) if i.own[k]], [0x23000, 0x23001, 0x23002, 0x23003])
        self.assertFalse(i.sends)
        self.assertEqual(p.requests(i, 1), [])

    def test_the_original_is_never_held_up_by_it(self):
        import flash_m59
        with open(flash_m59.__file__, encoding="utf-8") as f:
            self.assertIn("if sha != m59img.ORIGINAL_SHA256:", f.read())


if __name__ == "__main__":
    unittest.main()
