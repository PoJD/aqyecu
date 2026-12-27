import unittest

from writewatch import Watch, lines_of

# The lines of a real write (ecu16, cyl2860), as ecuflash and flash_m59 print them.
LOG = (
    "Full write started. speed byte 0x50 (38400). It has not been sent.\n"
    "Slow init address send: 0x11 8N1, path=break-toggle, bit offset -0,6 ms.\n"
    + "".join(f"{p}% \r" for p in range(10, 101, 10))
    + "FTDI break slow init finished in 1795 ms, preceding echo bytes to ignore: 3.\n"
    "10 81 was refused with 7F 10 12. The session stays open.\n"
    "This erases 0 through 0x3FFFF and writes 262144 bytes.\n"
    "Slow init echo discard: success=True, requested=3, read=3, raw=[00 00 00].\n"
    "Received negative response for service ID: StartRoutineByLocalIdentifier, "
    "with response code: SecurityAccessDenied_SecurityAccessRequested\n"
    "Erase asked for security. The speed byte was already sent.\n"
    "OK. Security access granted. The speed byte goes out again.\n"
    "Erase complete.\n"
    "First wake flash: requesting download.\n0%  \r"
    + "".join(f"{p}%  \r" + (f"First wake flash transfer {p}%.\r" if p % 10 == 0 else "")
              for p in range(1, 101))
    + "First wake flash: requesting transfer exit.\n"
    "First wake flash checksum matched.\n"
    "Writing ECU flash memory succeeded.\n"
    "\nthe tool says the write SUCCEEDED.\n"
    "after the end\n"
)


def run(text, watch=None):
    w = watch or Watch()
    out = []
    for line in lines_of(text):
        out += w.feed(line)
        if w.done:
            break
    return w, out


def follow_file(text, from_start, grace=10.0):
    import contextlib, io, os, tempfile
    from writewatch import follow
    with tempfile.NamedTemporaryFile("w", delete=False, newline="") as f:
        f.write(text)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            follow(f.name, Watch(), from_start, poll=0.01, grace=grace)
    finally:
        os.unlink(f.name)
    return buf.getvalue().splitlines()


class TestWriteWatch(unittest.TestCase):
    def test_a_whole_write(self):
        w, out = run(LOG)
        self.assertTrue(w.done)
        progress = [e for e in out if e.startswith("transfer")]
        self.assertEqual(progress, [f"transfer {p} %" for p in range(0, 101, 5)])
        self.assertIn("OK. Security access granted. The speed byte goes out again.", out)
        self.assertIn("Erase complete.", out)
        self.assertIn("First wake flash checksum matched.", out)
        self.assertEqual(out[-1], "the tool says the write SUCCEEDED.")
        self.assertNotIn("after the end", out)

    def test_no_false_progress(self):
        # a percent sign anywhere but ecuflash's transfer line is not progress
        # nor the slow init's own 10 % ... 100 % bar, before the download
        _, out = run("0%  \rspeed 100% ok\nraw=[00 00 00] 20%\n10% \r20% \r100%\n")
        self.assertFalse([e for e in out if e.startswith("transfer")])

    def test_the_known_refusals_are_quiet(self):
        _, out = run(LOG.split("OK. Security")[0])
        self.assertEqual(out, [])

    def test_an_error_at_once(self):
        _, out = run("requesting download\nFirst wake flash transfer 40%.\rTimeout waiting for response\n")
        self.assertEqual(out, ["transfer 40 %", "Timeout waiting for response"])

    def test_a_failed_write_ends(self):
        w, out = run("\nThe tool says the write FAILED: no checksum\n")
        self.assertTrue(w.done)

    def test_exit_line_ends(self):
        w, _ = run("EXIT 1\n")
        self.assertTrue(w.done)

    def test_the_tools_own_log_ends_the_watch_and_says_so(self):
        """`ecuflash.log` has no verdict of flash_m59's (the audit's E09.2)."""
        log = LOG.split("the tool says the write")[0] + "[exit 0, not used]\n"
        for from_start in (True, False):
            out = follow_file(log, from_start=from_start, grace=0.05)
            self.assertIn("holds no verdict", out[-1])
        # the wrapper's verdict behind the line is still the end
        out = follow_file(log + "the tool says the write SUCCEEDED.\n", from_start=True)
        self.assertEqual(out[-1], "the tool says the write SUCCEEDED.")

    def test_re_armed_midway(self):
        w, out = run("requesting download\nFirst wake flash transfer 37%.\rFirst wake flash transfer 41%.\r"
                     "First wake flash transfer 42%.\r")
        self.assertEqual(out, ["transfer 37 %", "transfer 41 %"])

    def test_a_finished_log_from_the_file(self):
        out = follow_file(LOG, from_start=True)
        self.assertEqual(out[-1], "the tool says the write SUCCEEDED.")
        self.assertIn("transfer 50 %", out)
        # re-armed on a write that has ended: nothing is repeated, it returns
        self.assertEqual(follow_file(LOG, from_start=False), [])


if __name__ == "__main__":
    unittest.main()
