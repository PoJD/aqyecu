"""Tests for flash_m59.py against a fake ecuflash (no cable, no ECU).

The fake prints the words the real tool prints (ecuflash/Program.cs) and,
for a calibration read, writes the first 48 KB of the image named in
FAKE_ECU_IMAGE: what an ECU holding that image would return.
"""

import hashlib
import json
import os
import stat
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flash_m59  # noqa: E402
import m59img  # noqa: E402
from test_m59img import synthetic  # noqa: E402

FAKE = r'''#!{python}
import os, sys
args = sys.argv[1:]
log = os.environ["FAKE_LOG"]
open(log, "a").write(" ".join(args) + "\n")
mode = os.environ.get("FAKE_MODE", "ok")
if args[:3] == ["kwp", "read", "cal"]:
    out = args[-1]
    data = open(os.environ["FAKE_ECU_IMAGE"], "rb").read()[:0xC000]
    open(out, "wb").write(data)
    sys.stderr.write("Calibration read succeeded. 49152 bytes, 0x0000-0xBFFF.\n")
elif args[:3] == ["kwp", "write", "full"]:
    if os.environ.get("FAKE_COUNTS"):
        sys.stderr.write("First wake flash: requesting 0x1A 0x9C.\n")
        sys.stderr.write("First wake flash: 0x1A 0x9C answer: "
                         + os.environ["FAKE_COUNTS"] + ".\n")
    if mode in ("ok", "both", "won") or os.environ.get("FAKE_ERASED"):
        sys.stderr.write("First wake flash: erasing 0 through 3FFFF.\n")
    if mode == "ok":
        sys.stderr.write("Writing ECU flash memory succeeded.\n")
    elif mode == "fail":
        sys.stderr.write("FAILURE at erase. no answer\n")
        sys.exit(1)
    elif mode == "both":
        sys.stderr.write("Writing ECU flash memory succeeded.\n")
        sys.stderr.write("FAILURE at verify. no answer\n")
    elif mode == "won":
        sys.stderr.write("Writing ECU flash memory succeeded.\n")
        sys.stderr.write("Cancelled. Nothing was erased.\n")
    elif mode == "silent":
        sys.stderr.write("connecting...\n")
    else:
        sys.stderr.write("Cancelled. Nothing was erased.\n")
        sys.exit(1)
elif args[:2] == ["kwp", "info"] and os.environ.get("FAKE_COUNTS"):
    sys.stderr.write("Flash status 1A 9C: " + os.environ["FAKE_COUNTS"] + "\n")
else:
    sys.stderr.write("fake ecuflash\n")
'''


class Flash(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.orig = synthetic()
        p = mock.patch.object(m59img, "ORIGINAL_SHA256",
                              hashlib.sha256(self.orig).hexdigest())
        p.start()
        self.addCleanup(p.stop)
        p = mock.patch.object(flash_m59.preflash, "refusal", side_effect=lambda sha: self.why)
        self.why = None                     # what the desk's gate says of the image
        p.start()
        self.addCleanup(p.stop)
        self.origf = self.path("orig.bin", self.orig)
        self.z4, _ = m59img.stagez(self.orig, 4)
        self.z4f = self.path("z4.bin", self.z4)
        self.exe = os.path.join(self.d, "ecuflash")
        with open(self.exe, "w") as f:
            f.write(FAKE.format(python=sys.executable))
        os.chmod(self.exe, os.stat(self.exe).st_mode | stat.S_IEXEC)
        if os.name == "nt":                 # no `#!` there (WinError 193, 27/12/2026): a
            script = self.exe               # command file that hands the script to Python
            self.exe = script + ".cmd"
            with open(self.exe, "w") as f:
                f.write(f'@"{sys.executable}" "{script}" %*\n')
        self.calls = os.path.join(self.d, "calls.txt")
        os.environ["FAKE_LOG"] = self.calls
        os.environ["FAKE_ECU_IMAGE"] = self.origf
        os.environ["FAKE_MODE"] = "ok"
        for k in ("FAKE_COUNTS", "FAKE_ERASED"):
            os.environ.pop(k, None)

    def path(self, name, data):
        p = os.path.join(self.d, name)
        with open(p, "wb") as f:
            f.write(data)
        return p

    def flash(self, *args):
        with mock.patch("sys.stdout"):
            return flash_m59.main(["--exe", self.exe] + list(args))

    def called(self):
        return open(self.calls).read().splitlines() if os.path.exists(
            self.calls) else []

    def test_read_finds_the_original(self):
        out = os.path.join(self.d, "o")
        self.assertEqual(self.flash("read", "--orig", self.origf,
                                    "--out", out), 0)
        self.assertEqual(self.called()[0].split()[:6],
                         ["kwp", "read", "cal", "--slow", "-f", "-vv"])

    def test_read_tells_stagez_from_the_original(self):
        out = os.path.join(self.d, "o")
        os.environ["FAKE_ECU_IMAGE"] = self.z4f
        self.assertEqual(self.flash("read", "--orig", self.origf,
                                    "--out", out), 1)
        self.assertEqual(self.flash("read", "--orig", self.origf, "--out",
                                    out, "--expect", self.z4f), 0)

    def test_write_sends_the_verified_image(self):
        out = os.path.join(self.d, "o")
        self.assertEqual(self.flash("write", self.z4f, "--orig", self.origf,
                                    "--out", out, "--yes"), 0)
        call = self.called()[0].split()
        self.assertEqual(call[:5], ["kwp", "write", "full", "--layout",
                                    "29F200"])
        self.assertIn("-f", call)
        self.assertEqual(call[-1], self.z4f)

    def test_write_sends_a_shaped_image_only_with_its_recipe(self):
        steep, _ = m59img.shaped(self.orig, "steep")
        f = self.path("steep.bin", steep)
        out = os.path.join(self.d, "o")
        with self.assertRaises(SystemExit):
            self.flash("write", f, "--orig", self.origf, "--out", out,
                       "--yes")
        with self.assertRaises(SystemExit):
            self.flash("write", f, "--orig", self.origf, "--out", out,
                       "--recipe", "idle860-steep", "--yes")
        self.assertEqual(self.called(), [])
        self.assertEqual(self.flash("write", f, "--orig", self.origf,
                                    "--out", out, "--recipe", "steep",
                                    "--yes"), 0)
        self.assertEqual(self.called()[0].split()[-1], f)

    def test_write_reports_a_failure(self):
        os.environ["FAKE_MODE"] = "fail"
        out = os.path.join(self.d, "o")
        self.assertEqual(self.flash("write", self.origf, "--orig",
                                    self.origf, "--out", out, "--yes"), 1)

    def test_write_is_a_success_only_on_a_success_line_alone(self):
        """A failure beside it wins; a cancel beside it (`won`) is no
        verdict (the audit's E09.1)."""
        out = os.path.join(self.d, "o")
        for mode, rc in (("both", 1), ("cancel", 3), ("silent", 4), ("won", 4)):
            os.environ["FAKE_MODE"] = mode
            self.assertEqual(self.flash("write", self.origf, "--orig",
                                        self.origf, "--out", out, "--yes"),
                             rc, mode)

    def test_write_refuses_a_wrong_image_before_the_cable(self):
        bad = bytearray(self.z4)
        bad[0x9000] ^= 1
        badf = self.path("bad.bin", bytes(bad))
        out = os.path.join(self.d, "o")
        with self.assertRaises(SystemExit):
            self.flash("write", badf, "--orig", self.origf, "--out", out,
                       "--yes")
        with self.assertRaises(SystemExit):   # 4 steps is not 8 steps
            self.flash("write", self.z4f, "--orig", self.origf, "--out",
                       out, "--steps", "8", "--yes")
        with self.assertRaises(SystemExit):   # lowered is not raised
            self.flash("write", self.z4f, "--orig", self.origf, "--out",
                       out, "--advance", "--yes")
        self.assertEqual(self.called(), [])

    def test_write_refuses_what_the_desk_did_not_pass(self):
        self.why = "no verdict"
        out = os.path.join(self.d, "o")
        with self.assertRaises(SystemExit) as x:
            self.flash("write", self.z4f, "--orig", self.origf, "--out", out, "--yes")
        self.assertIn("no verdict", str(x.exception))
        self.assertEqual(self.called(), [])
        self.assertEqual(self.flash("write", self.origf, "--orig", self.origf, "--out", out, "--yes"), 0)

    def test_write_asks_first(self):
        out = os.path.join(self.d, "o")
        with mock.patch("builtins.input", return_value="no"):
            self.assertEqual(self.flash("write", self.z4f, "--orig",
                                        self.origf, "--out", out), 1)
        self.assertEqual(self.called(), [])



class Counts(Flash):
    """The ECU's count of its flash writes, the answer to 1A 9C (README, *The
    count of writes*): read from ecuflash's own lines, kept beside the logs,
    held to the last reading, and never a part of the write's verdict."""

    WRITE = ("First wake flash: requesting 0x1A 0x9C.\n"
             "First wake flash: 0x1A 0x9C answer: 9C 00 25 23 00 (flash status "
             "00 25 23 00 (attempts 37, successful 35)).\n")

    def kept(self, out):
        with open(os.path.join(out, flash_m59.COUNTS_FILE)) as f:
            return [json.loads(line) for line in f]

    def test_the_answer_is_read_in_both_of_the_tools_forms(self):
        got = flash_m59.counts_of(self.WRITE)
        self.assertEqual((got["status"], got["attempts"], got["successful"],
                          got["preconditions"]), (0, 37, 35, 0))
        got = flash_m59.counts_of("Flash status 1A 9C: 40 09 08 00 (attempts 9, successful 8)\n")
        self.assertEqual((got["status"], got["attempts"], got["successful"]), (0x40, 9, 8))
        # the last answer of an output with several
        got = flash_m59.counts_of(self.WRITE + self.WRITE.replace("25 23", "26 24"))
        self.assertEqual((got["attempts"], got["successful"]), (38, 36))

    def test_a_refused_a_short_and_a_missing_answer_are_said_as_that(self):
        for text in ("refused (RequestOutOfRange)", "9C 00 25 (short: 2 of 4 status bytes)",
                     "no data"):
            got = flash_m59.counts_of(f"First wake flash: 0x1A 0x9C answer: {text}.\n")
            self.assertEqual(got, {"answer": text})
            lines = flash_m59.counts_report(
                f"First wake flash: 0x1A 0x9C answer: {text}.\n", self.d, "x")
            self.assertIn("not read", lines[0])
            self.assertIn(text, lines[0])
        # an ecuflash that logs the request alone, as every one to 29/12/2026
        self.assertIsNone(flash_m59.counts_of("First wake flash: requesting 0x1A 0x9C.\n"))
        lines = flash_m59.counts_report("requesting 0x1A 0x9C.\n", self.d, "x")
        self.assertIn("not in this ecuflash's output", lines[0])
        # and none of those lines is one the write's watch takes for an error
        import writewatch
        self.assertIsNone(writewatch.ERROR.search(lines[0]))

    def test_a_reading_is_held_to_the_last_one_and_what_was_written_since(self):
        d = os.path.join(self.d, "c")
        os.makedirs(d)
        erase = "First wake flash: erasing 0 through 3FFFF.\n"
        first = flash_m59.counts_report(self.WRITE + erase, d, "a", erased=True, whole=True)
        self.assertIn("at this write's start: attempts 37, successful 35", first[0])
        self.assertIn("the first reading kept here", first[1])
        # a write that reached the erase and did not end whole, on an ecuflash
        # that logs no answer: it still counts toward the next reading
        flash_m59.counts_report(erase, d, "b", erased=True, whole=False)
        nxt = self.WRITE.replace("25 23", "27 24")          # 39 and 36
        lines = flash_m59.counts_report(nxt, d, "c", erased=True, whole=True)
        self.assertIn("attempts 39, successful 36", lines[0])
        self.assertIn("as the last reading has it", lines[1])
        self.assertIn("then 2 erased and 1 whole", lines[1])
        # a probe reads the same way, and a count that did not go up is said aloud
        lines = flash_m59.counts_report(
            "Flash status 1A 9C: 00 27 24 00 (attempts 39, successful 36)\n", d, "probe")
        self.assertIn("COUNT MISMATCH: 40 and 37 were to be read", lines[1])
        import writewatch
        self.assertTrue(writewatch.ERROR.search(lines[1]))
        self.assertEqual([r.get("attempts") for r in self.kept(d)], [37, None, 39, 39])

    def test_a_count_near_the_end_of_its_byte_is_said(self):
        lines = flash_m59.counts_report(
            "Flash status 1A 9C: 00 F0 EE 00 (attempts 240, successful 238)\n", self.d, "probe")
        self.assertIn("NEAR THE END OF ITS BYTE", lines[-1])
        lines = flash_m59.counts_report(self.WRITE, os.path.join(self.d), "x")
        self.assertNotIn("NEAR THE END", " ".join(lines))

    def test_a_write_keeps_its_reading_and_its_verdict_is_its_own(self):
        out = os.path.join(self.d, "o")
        os.environ["FAKE_COUNTS"] = "9C 00 25 23 00 (flash status 00 25 23 00 (attempts 37, successful 35))"
        self.assertEqual(self.flash("write", self.z4f, "--orig", self.origf,
                                    "--out", out, "--yes"), 0)
        os.environ["FAKE_MODE"] = "fail"                    # refused before the erase
        self.assertEqual(self.flash("write", self.z4f, "--orig", self.origf,
                                    "--out", out, "--yes"), 1)
        os.environ["FAKE_ERASED"] = "1"                     # failed behind it
        self.assertEqual(self.flash("write", self.z4f, "--orig", self.origf,
                                    "--out", out, "--yes"), 1)
        kept = self.kept(out)
        self.assertEqual([(r["attempts"], r["erased"], r["whole"]) for r in kept],
                         [(37, True, True), (37, False, False), (37, True, False)])
        self.assertEqual(kept[0]["sha256"], hashlib.sha256(self.z4).hexdigest())
        # the file gone bad, or the report itself failing: the verdict as it was
        with open(os.path.join(out, flash_m59.COUNTS_FILE), "a") as f:
            f.write("{cut\n")
        os.environ["FAKE_MODE"] = "ok"
        self.assertEqual(self.flash("write", self.z4f, "--orig", self.origf,
                                    "--out", out, "--yes"), 0)
        with mock.patch.object(flash_m59, "counts_report", side_effect=OSError("full")):
            self.assertEqual(self.flash("write", self.z4f, "--orig", self.origf,
                                        "--out", out, "--yes"), 0)
            os.environ["FAKE_MODE"] = "fail"
            self.assertEqual(self.flash("write", self.z4f, "--orig", self.origf,
                                        "--out", out, "--yes"), 1)

    def test_a_probe_reads_the_count_without_a_write(self):
        out = os.path.join(self.d, "p")
        os.environ["FAKE_COUNTS"] = "00 26 24 00 (attempts 38, successful 36)"
        self.assertEqual(self.flash("probe", "--out", out), 0)
        self.assertEqual([(r["what"], r["attempts"], r["successful"], r["erased"])
                          for r in self.kept(out)], [("probe", 38, 36, False)])


if __name__ == "__main__":
    unittest.main()
