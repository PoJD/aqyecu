#!/usr/bin/env python3
"""faultwords.py: every code the ECU can file has its words, and the
list is held to an image's fault table."""
import io
import os
import sys
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))

import ecuframe  # noqa: E402
import faultwords  # noqa: E402
import m59tel  # noqa: E402


def image(codes):
    """An image whose fault table gives `codes` and, in every entry
    left, the table's own filler (0x8423: no P-code)."""
    data = bytearray(0x8000)
    codes = sorted(codes)
    for entry in range(m59tel.CODES_N):
        at = m59tel.CODES + 5 * entry
        code = codes[entry] if entry < len(codes) else 0x8423
        data[at] = code >> 8
        data[at + 1:at + 5] = bytes([code & 0xFF]) * 4
    return bytes(data)


class Words(unittest.TestCase):
    def test_the_list_is_the_99_codes_and_each_is_a_code_of_vcds(self):
        self.assertEqual(len(faultwords.WORDS), 99)
        self.assertEqual(sum(1 for c in faultwords.WORDS if c < 0x1000), 45)
        for code, said in faultwords.WORDS.items():
            self.assertIsNotNone(faultwords.vag_number(code), f"{code:04X}")
            self.assertTrue(said and said == said.strip(), f"{code:04X}")
            self.assertNotIn(", record", said)   # `_fault_line` is cut there
        self.assertEqual(len(set(faultwords.WORDS.values())), 99)
        self.assertLessEqual(faultwords.UNSURE, set(faultwords.WORDS))

    def test_the_words_of_the_codes_this_car_has_filed(self):
        for code, said in (
                (0x1240, "injector of cylinder 4 (N33): open circuit"),
                (0x1216, "injector of cylinder 4 (N33): short to positive"),
                (0x1213, "injector of cylinder 1 (N30): short to positive"),
                (0x0300, "misfire: random, or several cylinders"),
                (0x0304, "misfire: cylinder 4"),
                (0x0327, "knock sensor 1 (G61): signal too low"),
                (0x0137, "lambda probe after the catalyst (bank 1, probe 2): "
                         "voltage too low"),
                (0x0141, "lambda probe after the catalyst (bank 1, probe 2): "
                         "heater circuit fault"),
                (0x0118, "coolant temperature sensor (G62): signal too high"),
                (0x1328, "knock control, cylinder 4: control limit reached")):
            self.assertEqual(faultwords.words(code), said)
        self.assertIsNone(faultwords.words(0x2181))
        self.assertIsNone(faultwords.words(0x8423))

    def test_the_code_our_own_images_file(self):
        self.assertEqual(set(faultwords.OURS), {0x0016})
        self.assertFalse(set(faultwords.OURS) & set(faultwords.WORDS))
        # what the ECU saw, and the belt as the first thing to look at, not as found (A036.1)
        self.assertRegex(faultwords.words(0x0016), "out of its place against the crank .*belt may have jumped, or .* look at the belt")
        self.assertEqual(faultwords.vag_number(0x0016), 16400)
        # an image of ours holds it, the original does not: the list fits both
        self.assertEqual(faultwords.against_table(image({*faultwords.WORDS, 0x0016})), ([], []))

    def test_an_unsure_code_says_so(self):
        self.assertEqual(faultwords.UNSURE, {0x1560, 0x1660})
        for code in faultwords.UNSURE:
            self.assertTrue(faultwords.words(code).endswith(
                "(by public lists, not verified for this ECU)"))

    def test_vcds_number_is_ecuframes(self):
        self.assertIs(ecuframe.vag_number, faultwords.vag_number)
        self.assertEqual(faultwords.vag_number(0x1240), 17648)
        self.assertEqual(faultwords.code_of("P1240"), 0x1240)
        self.assertEqual(faultwords.code_of("p0327"), 0x0327)
        self.assertEqual(faultwords.code_of("17648"), 0x1240)
        self.assertEqual(faultwords.code_of("16711"), 0x0327)
        for text in ("99999", "P12", "x", "P12G0"):
            self.assertIsNone(faultwords.code_of(text), text)


class Table(unittest.TestCase):
    def test_the_list_against_an_images_table(self):
        whole = image(faultwords.WORDS)
        self.assertEqual(faultwords.table_codes(whole), set(faultwords.WORDS))
        self.assertEqual(faultwords.against_table(whole), ([], []))
        codes = set(faultwords.WORDS) - {0x1240} | {0x0100}
        self.assertEqual(faultwords.against_table(image(codes)),
                         ([0x0100], [0x1240]))

    def test_each_of_an_entrys_four_kinds_is_a_code(self):
        data = bytearray(image(()))
        data[m59tel.CODES:m59tel.CODES + 5] = bytes((0x12, 0x40, 0x40, 0x28, 0x16))
        self.assertEqual(faultwords.table_codes(bytes(data)),
                         {0x1240, 0x1228, 0x1216})


class Main(unittest.TestCase):
    def run_main(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = faultwords.main(list(argv))
        return code, out.getvalue()

    def test_the_whole_list_and_a_code(self):
        code, text = self.run_main()
        self.assertEqual((code, len(text.splitlines())), (0, 99))
        code, text = self.run_main("P1240", "16711")
        self.assertEqual(text.splitlines(), [
            "P1240  17648  injector of cylinder 4 (N33): open circuit",
            "P0327  16711  knock sensor 1 (G61): signal too low"])
        self.assertEqual(self.run_main("P0100")[1],
                         "P0100  16484  not a code this ECU's table holds\n")

    def test_the_image_check(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "image.bin")
            with open(path, "wb") as f:
                f.write(image(faultwords.WORDS))
            code, text = self.run_main("--image", path)
            self.assertEqual((code, text), (
                0, "99 codes in the image's table, each with its words\n"))
            with open(path, "wb") as f:
                f.write(image(set(faultwords.WORDS) - {0x1240} | {0x0100}))
            code, text = self.run_main("--image", path)
            self.assertEqual(code, 1)
            self.assertIn("P0100: in the image's table, no words here", text)
            self.assertIn("P1240: words here, not in the image's table", text)


if __name__ == "__main__":
    unittest.main()
