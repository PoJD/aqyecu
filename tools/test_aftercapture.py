"""aftercapture.py: the routine after a captured session, in one run.

Only its own small parts are held here; every figure it prints is another
tool's, tested there.
"""
import io
import os
import unittest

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


if __name__ == "__main__":
    unittest.main()
