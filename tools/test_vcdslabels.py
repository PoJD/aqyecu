#!/usr/bin/env python3
"""`vcdslabels.py`: a label file read from the reader's own copy.

The label itself is never in the repository; every line below is made up
in the file's format.
"""
import contextlib
import io
import os
import tempfile
import unittest

import vcdslabels

LABEL = """\
; a label in Ross-Tech's format, made up for the test
C0,Coding of the engine
C1,00000 - a manual gearbox

003,0,Basic function (the air)
003,1,Engine speed,,Specification: 740...820 /min
003,3,Throttle drive,angle sensor 1,for EPC (G187) | Specification: 0...6 deg
005,4,Load state,,Display range: idle/part throttle/open throttle
(WOT)/enrichment/overrun
; a comment that wraps
onto a second line
22,3,Cylinder 1 ignition,retard angle,Specification: 0.0...15.0 degCA
22,4,Cylinder 2 ignition,retard angle,Specification: 0.0...15.0 degCA
100,4,OBD state
"""


class Parsing(unittest.TestCase):
    def setUp(self):
        self.labels = vcdslabels.parse(LABEL)

    def test_a_field_is_its_two_names_and_the_rest(self):
        self.assertEqual(self.labels[("003", 1)],
                         vcdslabels.Label("Engine speed", "Specification: 740...820 /min"))
        self.assertEqual(self.labels[("003", 3)].name, "Throttle drive angle sensor 1")
        self.assertEqual(self.labels[("003", 0)].name, "Basic function (the air)")
        self.assertEqual(self.labels[("100", 4)], vcdslabels.Label("OBD state", ""))

    def test_a_group_is_three_digits_however_the_file_writes_it(self):
        self.assertIn(("022", 3), self.labels)
        self.assertNotIn(("22", 3), self.labels)

    def test_a_wrapped_line_continues_its_field_and_a_comments_does_not(self):
        self.assertEqual(self.labels[("005", 4)].note,
                         "Display range: idle/part throttle/open throttle "
                         "(WOT)/enrichment/overrun")
        self.assertEqual(len(self.labels), 7)      # no comment, no coding line

    def test_the_specification_and_the_line(self):
        self.assertEqual(vcdslabels.specification(self.labels[("003", 3)]), "0...6 deg")
        self.assertEqual(vcdslabels.specification(self.labels[("100", 4)]), "")
        self.assertEqual(vcdslabels.words(self.labels[("003", 1)]),
                         "Engine speed; 740...820 /min")
        self.assertEqual(vcdslabels.words(self.labels[("100", 4)]), "OBD state")
        self.assertTrue(vcdslabels.words(self.labels[("005", 4)])
                        .startswith("Load state; Display range: idle"))

    def test_the_czech_word_for_it(self):
        label = vcdslabels.parse("032,1,Lambda,,Specifikace: -10...+10 %\n")[("032", 1)]
        self.assertEqual(vcdslabels.specification(label), "-10...+10 %")


class TheCodeWins(unittest.TestCase):
    def test_the_cylinder_a_text_names(self):
        self.assertEqual(vcdslabels.cylinder("Cylinder 2 ignition"), 2)
        self.assertEqual(vcdslabels.cylinder("Válec 3 Zapalovani"), 3)
        self.assertEqual(vcdslabels.cylinder("valec 4"), 4)
        self.assertIsNone(vcdslabels.cylinder("Engine speed"))
        self.assertIsNone(vcdslabels.cylinder("knock control - cylinder 1 and cylinder 2"))

    def test_a_label_that_names_another_cylinder_than_the_code(self):
        labels = vcdslabels.parse(LABEL)
        self.assertIsNone(vcdslabels.disagrees(labels[("022", 3)], 1))
        self.assertEqual(vcdslabels.disagrees(labels[("022", 4)], 3), 2)
        self.assertIsNone(vcdslabels.disagrees(labels[("003", 1)], 3))
        self.assertIsNone(vcdslabels.disagrees(labels[("022", 4)], None))


class TheCopy(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def write(self, name, data):
        path = os.path.join(self.dir.name, name)
        with open(path, "wb") as f:
            f.write(data)
        return path

    def test_without_a_copy_there_is_none_and_nothing_fails(self):
        self.assertEqual(vcdslabels.load(environ={}), ({}, None))
        gone = os.path.join(self.dir.name, "gone.lbl")
        self.assertEqual(vcdslabels.load(environ={vcdslabels.ENV: gone}), ({}, None))

    def test_a_file_named_outright_that_is_not_there_is_an_error(self):
        with self.assertRaises(OSError):
            vcdslabels.load(os.path.join(self.dir.name, "gone.lbl"), environ={})

    def test_the_file_named_goes_before_the_environments(self):
        named = self.write("a.lbl", b"003,1,Named\n")
        env = self.write("b.lbl", b"003,1,Environment\n")
        environ = {vcdslabels.ENV: env}
        self.assertEqual(vcdslabels.load(named, environ)[0][("003", 1)].name, "Named")
        labels, where = vcdslabels.load(environ=environ)
        self.assertEqual((labels[("003", 1)].name, where), ("Environment", env))

    def test_a_windows_file_and_a_page_that_holds_the_label(self):
        text = "032,1,Lambda (volnoběh),vlastní,Specifikace: -10...+10 %\n"
        plain = vcdslabels.parse(text)
        self.assertEqual(vcdslabels.load(self.write("w.lbl", text.encode("cp1250")),
                                         {})[0], plain)
        page = ("<!DOCTYPE html><html><body><h1>a page</h1>\n<pre id=\"t\">"
                + text.replace("(", "&#40;") + "003,3,a &amp; b,,x &lt; 6\n</pre></body></html>")
        labels = vcdslabels.load(self.write("p.html", page.encode("utf-8")), {})[0]
        self.assertEqual(labels[("032", 1)], plain[("032", 1)])
        self.assertEqual(labels[("003", 3)], vcdslabels.Label("a & b", "x < 6"))

    def test_the_command_line(self):
        path = self.write("l.lbl", LABEL.encode("utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(vcdslabels.main(["--labels", path, "--group", "22"]), 0)
        self.assertIn("7 lines of 4 groups", out.getvalue())
        self.assertIn("022.4  Cylinder 2 ignition retard angle; 0.0...15.0 degCA",
                      out.getvalue())


if __name__ == "__main__":
    unittest.main()
