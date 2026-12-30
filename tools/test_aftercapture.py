"""aftercapture.py: the routine after a captured session, in one run.

Only its own small parts are held here; every figure it prints is another
tool's, tested there.
"""
import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

import aftercapture as ac


class Parts(unittest.TestCase):
    def test_a_fixture_by_its_number(self):
        path = ac.fixture("91")
        self.assertEqual(os.path.basename(path), "91_wot3tel2b_z1.txt")
        self.assertEqual(ac.number(path), "91")

    def test_a_number_no_fixture_has_is_refused(self):
        with self.assertRaises(SystemExit):
            ac.fixture("999")

    def test_the_groups_a_log_name_carries(self):
        self.assertEqual(ac.groups("x/vcds-wot3tel2b-014-003-020.csv"),
                         ["014", "003", "020"])
        self.assertEqual(ac.groups("vcds-wot3tel2-start-014-003-020-2.csv"),
                         ["014", "003", "020"])
        self.assertEqual(ac.groups("vcds-wot3tel2-end-adaptations-032-055.csv"),
                         ["032", "055"])

    def test_only_a_log_with_a_field_of_the_frame_is_set_against_it(self):
        """A session on an image with 0x6B0 logs only what the frame lacks
        (003; the owner, 19/12/2026): `ecuframe.py --vcds` on that log
        alone finds nothing to compare and exits 1."""
        logs = ["vcds-x-003.csv", "vcds-x-014-003-020.csv",
                "vcds-x-end-adaptations-032-055.csv", "vcds-x-004-055.csv"]
        self.assertEqual(ac.frame_logs(logs), logs[1:3])

    def test_with_the_second_frame_003_and_004_are_held_too(self):
        """0x6B1 (a recipe ending in -tel3) carries 003, 004, 055 and the
        rest: every log of such a session has a field to hold."""
        logs = ["vcds-x-003.csv", "vcds-x-014-003-020.csv",
                "vcds-x-end-adaptations-032-055.csv", "vcds-x-004-055.csv",
                "vcds-x-001.csv"]
        self.assertEqual(ac.frame_logs(logs, second=True), logs[:4])

    def test_the_frame_is_found_only_where_it_is(self):
        self.assertTrue(ac.has_frame(ac.fixture("90")))
        self.assertFalse(ac.has_frame(ac.fixture("88")))
        self.assertFalse(ac.has_frame(ac.fixture("90"), ac.ECU_FRAME2))

    def test_half_a_frame_is_not_the_frame(self):
        """The audit's X04.4."""
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x_z1.txt")
            for line, is_one in (("t6B08", False), ("t6B08001122", False),
                                 ("t6B0800112233445566771A2B99", False),
                                 ("t6B0800112233445566771A2B", True), ("t6B080011223344556677", True)):
                with open(path, "w", encoding="ascii") as f:
                    f.write("# x\n" + line + "\n")
                self.assertEqual(ac.has_frame(path), is_one, line)

    def test_a_capture_with_no_cut_wants_no_count(self):
        """The audit's D02.2: the table of the cuts leaves a nought out."""
        out = io.StringIO()
        ac.step_register(ac.fixture("96"), type("A", (), {"write": False}), out)
        self.assertNotIn("MISSING", out.getvalue())
        self.assertIn("no overrun cut in it", out.getvalue())

    def test_the_session_logs_come_from_changecheck(self):
        logs, prefixes = ac.session_logs("91")
        names = [os.path.basename(x) for x in logs]
        self.assertIn("vcds-wot3tel2b-014-003-020.csv", names)
        self.assertIn("vcds-wot3tel2-end-adaptations-032-055.csv", names)
        self.assertNotIn("vcds-wot3tel2-202-033-036.csv", names)

    def test_registration_says_what_is_there(self):
        out = io.StringIO()

        class A:
            write = False
        ac.step_register(ac.fixture("88"), A, out)
        text = out.getvalue()
        self.assertNotIn("MISSING", text)
        self.assertIn("overrun cuts 25", text)


class NoVcdsLog(unittest.TestCase):
    """A session with no VCDS log (`95`: no line in changecheck's LOGS, the
    second frame kept): every step says what it leaves out, and the tools
    are only named, not run."""

    class A:
        write = True
        date = None
        until = None
        event_en = event_cs = None
        expect = before = record = None

    def steps(self, *names, **over):
        calls, out = [], io.StringIO()
        a = type("A", (self.A,), over)
        with mock.patch.object(ac, "run", lambda t, args, o: calls.append(args)):
            for n in names:
                getattr(ac, "step_" + n)(ac.fixture("95"), a, out)
        return out.getvalue(), calls

    def test_no_logs_line_is_no_fault(self):
        text, _ = self.steps("register", write=False)
        self.assertIn("none     its line in changecheck.py's LOGS", text)

    def test_the_fault_memory_is_the_frames(self):
        text, calls = self.steps("faults")
        self.assertIn("no VCDS reading: the memory, first and last, is the frame's", text)
        self.assertEqual([c[1:] for c in calls], [["--faults", ac.fixture("95")]])

    def test_what_wants_a_log_is_said(self):
        text, calls = self.steps("frame", "cylinders", "knock")
        self.assertIn("the frame held to none (left out)", text)
        self.assertIn("014 by cylinder: left out, no 014 log", text)
        self.assertIn("020 by cell: left out, no 020 log", text)
        self.assertFalse(any("--vcds" in c for c in calls))

    def test_the_learnt_air_is_asked_with_every_tenth_capture(self):
        """The owner, 30/12/2026: lab/health.py as a part of the reading;
        which captures are due it says itself."""
        def air(cap, spec=True, **over):
            calls, out = [], io.StringIO()
            with mock.patch.object(ac, "run", lambda t, args, o: calls.append(args)), \
                    mock.patch.object(ac.importlib.util, "find_spec", lambda name: spec or None):
                ac.step_air(ac.fixture(cap), type("A", (self.A,), over), out)
            return out.getvalue(), [c[1:] for c in calls]
        self.assertEqual(air("166")[1], [["due", "166", "--write"]])
        self.assertEqual(air("166", write=False)[1], [["due", "166"]])
        self.assertIn("LEFT OUT", air("166", spec=False)[0])
        self.assertIn("no 0x6B4", air("95")[0])

    def test_the_probe_is_read_where_the_frame_is(self):
        """F6: probecyl.py on every capture with 0x6B0, its table only
        with --write."""
        text, calls = self.steps("probe", write=False)
        self.assertEqual([c[1:] for c in calls],
                         [["--windows", "5", ac.fixture("95")]])
        text, calls = self.steps("probe")
        self.assertEqual(calls[0][-1], "--write")
        out, calls = io.StringIO(), []
        with mock.patch.object(ac, "run", lambda t, args, o: calls.append(args)):
            ac.step_probe(ac.fixture("88"), self.A, out)
        self.assertEqual(calls, [])
        self.assertIn("probe: no 0x6B0", out.getvalue())

    def test_the_converter_is_read_where_the_frame_carries_the_probes(self):
        """`catscan.py` with every capture that has the ECU's own frame
        (F23, 28/12/2026); `88` has none."""
        self.assertLess(ac.STEPS.index("knock"), ac.STEPS.index("converter"))
        self.assertLess(ac.STEPS.index("converter"), ac.STEPS.index("change"))
        for nn, want in (("132", True), ("95", True), ("88", False)):
            calls, out = [], io.StringIO()
            with mock.patch.object(ac, "run", lambda title, args, o: calls.append(args)):
                ac.step_converter(ac.fixture(nn), self.A, out)
            self.assertEqual([[os.path.basename(x) for x in c] for c in calls],
                             [["catscan.py", os.path.basename(ac.fixture(nn))]] if want else [])
            self.assertEqual("converter: no 0x6B0" in out.getvalue(), not want)

    def test_the_teeth_are_read_where_page_12_is(self):
        import tempfile
        self.assertFalse(ac.has_teeth(ac.fixture(164)))
        with tempfile.NamedTemporaryFile("w", suffix="_z1.txt", delete=False) as f:
            f.write("t6B68C102000000000000001234\n")
        self.addCleanup(os.remove, f.name)
        self.assertTrue(ac.has_teeth(f.name))

    def test_the_whole_range_is_read_where_the_frame_is(self):
        """`enginemap.py` with every capture that has the ECU's own frame
        (F9, 28/12/2026), its counts listed; `88` has none."""
        self.assertLess(ac.STEPS.index("converter"), ac.STEPS.index("range"))
        self.assertLess(ac.STEPS.index("range"), ac.STEPS.index("change"))
        for nn, want in (("132", True), ("95", True), ("88", False)):
            calls, out = [], io.StringIO()
            with mock.patch.object(ac, "run", lambda title, args, o: calls.append(args)):
                ac.step_range(ac.fixture(nn), self.A, out)
            self.assertEqual([[os.path.basename(x) for x in c] for c in calls],
                             [["enginemap.py", "--counts", os.path.basename(ac.fixture(nn))]]
                             if want else [])
            self.assertEqual("range: no 0x6B0" in out.getvalue(), not want)

    def test_the_wheels_constants_are_read_where_the_spark_is_sent(self):
        """0x6B4, a recipe ending in `-tel9`: what release 12's idle leans on."""
        for nn, want in (("132", True), ("95", False)):
            calls, out = [], io.StringIO()
            with mock.patch.object(ac, "run", lambda title, args, o: calls.append(args)):
                ac.step_wheel(ac.fixture(nn), self.A, out)
            self.assertEqual([[os.path.basename(x) for x in c] for c in calls],
                             [["abtest.py", os.path.basename(ac.fixture(nn)), "--wheel"]] if want else [])
            self.assertEqual("wheel: no 0x6B4" in out.getvalue(), not want)

    def test_the_probes_own_frame_is_reported_where_it_is(self):
        """`...-tel7`: 0x6B3 gets `ecuframe.py --probe`; a capture
        without it does not."""
        _, calls = self.steps("frame")
        self.assertFalse(any("--probe" in c for c in calls))
        with mock.patch.object(ac, "has_frame", lambda path, frame=ac.ECU_FRAME: True):
            _, calls = self.steps("frame")
        self.assertEqual(calls[-1][1:], ["--probe", ac.fixture("95")])
        self.assertEqual(ac.ECU_FRAME4, ("t6B3", "t6B4"))

    def test_a_tool_that_broke_off_is_named_at_the_end(self):
        for code, exit_ in (("raise TypeError('x')", 1), ("raise SystemExit(1)", 0), ("pass", 0)):
            out = io.StringIO()
            step = lambda path, a, o, c=code: ac.run("the probe", ["-c", c], out)  # noqa: E731
            with mock.patch.object(ac, "step_probe", step), \
                    contextlib.redirect_stdout(io.StringIO()) as said:
                self.assertEqual(ac.main(["95", "--only", "probe"]), exit_)
            last = said.getvalue().strip().splitlines()[-1]
            self.assertIn({"raise TypeError('x')": "the probe (BROKE OFF 1)",
                           "raise SystemExit(1)": "the probe (exit 1)", "pass": ": none"}[code], last)

    def test_add_wants_a_date(self):
        text, calls = self.steps("change")
        self.assertIn("add left out", text)
        self.assertFalse(any("add" in c for c in calls))
        text, calls = self.steps("change", date="2026-12-19")
        self.assertIn("--date", calls[0])

    def test_the_captures_own_clock_dates_it(self):
        """From 20/12/2026 the recorder notes the laptop's clock at the
        first frame; changecheck add takes the day from it."""
        import datetime
        import canlog
        when = datetime.datetime(2026, 12, 21, 8, 0, tzinfo=datetime.timezone.utc)
        with mock.patch.object(canlog, "host_clock", lambda p: when):
            text, calls = self.steps("change")
        self.assertNotIn("add left out", text)
        self.assertIn("add", calls[0])
        self.assertNotIn("--date", calls[0])


if __name__ == "__main__":
    unittest.main()
