#!/usr/bin/env python3
"""What an image costs the ECU (budgets.py): the README's table held to the
gate's verdicts, so that every release has to put its figures there (*the
owner*, 26/12/2026). No ECU image: `tel_releases.json` and `preflash.json`."""

import contextlib
import io
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budgets as b    # noqa: E402
import preflash as p   # noqa: E402


def budget(**more):
    out = {"flash": {"size": 262144, "changed": 8677, "erased": 84011, "erased_original": 92391,
                     "left": {"3": 652, "7": 7, "8": 0, "9": 9005}},
           "passes": [{"rpm": 4500, "load": "a light load", "now": 11.19, "was": 10.48, "may": 11.28},
                      {"rpm": 5500, "load": "full throttle", "now": 11.8, "was": 11.2, "may": 13.89},
                      {"rpm": 6150, "load": "full throttle at the car's own load", "now": 11.84, "was": 11.23,
                       "may": 12.03}],
           "bus": {"frames": [656.3, 400.0], "own": 6.09, "factory": 9.62,
                   "ours": {"6B2": 6.2, "6B4": 100.0, "6B5": 100.0, "6B6": 50.0}}, "cpu": [2.78, 2.32],
           "loop": [83.1, 55.2], "loop_original": [83.2, 55.4],
           "stack_original": 0x4E2, "ram": {"cells": 71, "given": 51, "outside": 0, "of": 128}, "stack": 0x4DA,
           "limits": {"bus": 8.0, "cpu": 4.0, "pass": 0.8, "stack": 0x49D, "stack_top": 0x500}}
    out.update(more)
    return out


def made(*numbers, without=()):
    """(the releases, the verdicts) of releases `numbers`, each weighed but
    those in `without`."""
    releases = {str(n): {"sha256": f"{n:064x}"} for n in numbers}
    verdicts = {f"{n:064x}": {"passed": True, "checks": [{}] * 58,
                              **({} if n in without else {"budget": budget(stack=0x4E0 - n)})} for n in numbers}
    return releases, verdicts


class TheTable(unittest.TestCase):
    def test_the_newest_three_beside_the_original_and_the_limits(self):
        lines = b.block(*made(10, 11, 12, 13)).split("\n")
        self.assertEqual(lines[0], "|  | the original | release 11 | release 12 | release 13 | the limit the gate holds |")
        self.assertEqual(lines[1], "|---|---|---|---|---|---|")
        end = lines.index("")
        self.assertEqual(end, 13)                                       # eleven rows under the two of the head
        rows = {r.split(" | ")[0].lstrip("| "): [c.strip(" |") for c in r.split(" | ")[1:]] for r in lines[2:end]}
        self.assertEqual(rows["**Program memory** — flash in use, of 262,144 bytes"],
                         ["169,753", "178,133", "178,133", "178,133", ""])
        self.assertEqual(rows["… erased flash left"], ["92,391", "84,011", "84,011", "84,011", ""])
        self.assertEqual(rows["… the least room left under a bank's bound, bytes"][1:],
                         ["0 in bank 8, 7 in bank 7"] * 3 + ["none at or past the bound"])
        self.assertEqual(rows["**RAM** — the kept window's bytes laid out for our cells, of 128"],
                         ["0", "71", "71", "71", "no other byte of it given a value"])
        self.assertEqual(rows["… the stack at its deepest, bytes"], ["30", "43", "44", "45", "99"])
        self.assertEqual(rows["**Processor** — what the interrupts leave the main loop, at the idle / at 6,150 rpm "
                              "and full throttle"], ["83 % / 55 %"] * 4 + [""])
        self.assertEqual(rows["… of its time in our own code, there"],
                         ["0", "2.8 % / 2.3 %", "2.8 % / 2.3 %", "2.8 % / 2.3 %", "4 %"])
        self.assertEqual(rows["… a pass of the main loop at 4,500 rpm and a light load, the point nearest its limit"],
                         ["10.48 ms"] + ["11.19 ms"] * 3 + ["11.28 ms"])
        self.assertEqual(rows["**Bus** — the ECU's frames a second, at the idle"], ["400", "656", "656", "656", ""])
        self.assertEqual(rows["… their share of the bus's 500 kbit/s"],
                         ["9.6 %", "15.7 %", "15.7 %", "15.7 %", "the original's and 8 %"])
        words = "\n".join(lines[end:])
        self.assertIn("among its 58 checks", words)
        self.assertIn("Release 13's nearest stands 0.09 ms under what it may be.", words)
        self.assertIn("release 13's own frames a second: 0x6B2 6, 0x6B4 100, 0x6B5 100, 0x6B6 50.", words)
        self.assertIn("with release 13 the bus stands at about 28 %", words)

    def test_a_pass_with_a_retard_held_is_said_not_weighed_where_it_was_not(self):
        """Release 18's nearest point is one the gate asks of no release before it: a
        cell of "10 ms" there would be a measurement nobody made."""
        point = {"rpm": 6150, "load": "full throttle, a retard held at 15.00 deg, its own tuning"}
        self.assertEqual(b.at([], point), "not weighed")
        self.assertEqual(b.at([{**point, "now": 11.98}], point), "11.98 ms")
        self.assertEqual(b.at([], {"rpm": 6150, "load": "full throttle"}), "10 ms")

    def test_the_pass_nearest_its_limit_is_the_one_shown(self):
        passes = budget()["passes"]
        self.assertEqual(b.nearest(passes)["rpm"], 4500)
        self.assertIsNone(b.nearest([]))
        self.assertEqual(b.at(passes[1:], passes[0]), "10 ms")          # a release that kept the loop's 10 ms there
        releases, verdicts = made(13)
        verdicts[releases["13"]["sha256"]]["budget"]["passes"] = []
        self.assertEqual(len(b.table(b.budgets(releases, verdicts))), 12)   # no pass over 10 ms: no row for one

    def test_a_release_the_gate_has_not_weighed_is_missing(self):
        self.assertIsNone(b.missing(*made(12, 13)))
        self.assertEqual(b.missing(*made(12, 13, without=(13,))), 13)
        self.assertIsNone(b.missing(*made(12, 13, without=(12,))))      # an older one's verdict may be an older format's
        self.assertIn("release 12 |", b.block(*made(12, 13, without=(13,))))
        self.assertIn("No release has been weighed", b.block(*made(13, without=(13,))))

    def test_a_failed_verdict_is_not_shown(self):
        releases, verdicts = made(12, 13)
        verdicts[releases["13"]["sha256"]]["passed"] = False
        self.assertEqual([n for n, _, _ in b.budgets(releases, verdicts)], [12])


class TheReadme(unittest.TestCase):
    def test_it_is_cut_out_between_its_marks(self):
        self.assertEqual(b.in_readme(f"a\n{b.BEGIN}\n\nthe table\n\n{b.END}\nz"), "the table")
        self.assertIsNone(b.in_readme("no marks"))

    def test_the_readme_has_the_newest_releases_figures(self):
        """Red until a new release has been through the gate and `budgets.py
        --write` has put its figures into the README."""
        self.assertIsNone(b.missing(), "the newest release has no budget in its verdict: run the gate on it")
        with open(b.README, encoding="utf-8") as f:
            self.assertEqual(b.in_readme(f.read()), b.block(), "python3 ecu/budgets.py --write")

    def test_every_weighed_release_stands_under_the_gates_limits_as_they_are(self):
        for n, x, _ in b.budgets():
            self.assertLessEqual(x["bus"]["own"], p.BUS_CEILING, n)
            self.assertLessEqual(max(x["cpu"]), p.CPU_CEILING, n)
            self.assertGreaterEqual(x["stack"], p.stack_floor(), n)
            self.assertLessEqual(x["ram"]["cells"], x["ram"]["of"], n)
            self.assertEqual(x["ram"]["outside"], 0, n)
            self.assertTrue(all(y["now"] <= y["may"] for y in x["passes"]), n)
            self.assertTrue(all(v >= 0 for v in x["flash"]["left"].values()), n)

    def test_check_and_write(self):
        import tempfile
        releases, verdicts = made(12, 13)
        with tempfile.TemporaryDirectory() as d:
            readme = os.path.join(d, "README.md")
            with open(readme, "w", encoding="utf-8") as f:
                f.write(f"# a\n\n{b.BEGIN}\n\nold\n\n{b.END}\n\n## z\n")
            with mock.patch.object(b, "README", readme), \
                    mock.patch.object(b, "load", lambda path: releases if path == b.RELEASES else verdicts), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(b.main(["--check"]), 1)
                self.assertEqual(b.main(["--write"]), 0)
                self.assertEqual(b.main(["--check"]), 0)
                with open(readme, encoding="utf-8") as f:
                    text = f.read()
                self.assertTrue(text.startswith(f"# a\n\n{b.BEGIN}\n\n|  | the original | release 12 | release 13 |"))
                self.assertTrue(text.endswith(f"\n\n{b.END}\n\n## z\n"))
                del verdicts[releases["13"]["sha256"]]["budget"]
                self.assertEqual(b.main(["--check"]), 1)


if __name__ == "__main__":
    unittest.main()
