#!/usr/bin/env python3
"""Every fault code this ECU can file, in words -- kept here, read with
no network and no VCDS.

**The ECU sends no text.** A fault's record holds the number of the test
that filed it and its state; the P-code is the entry's five bytes in the
image's table at 0x79EE, and VCDS's five-digit number is that code
counted another way (`vag_number` below; `ecu/README.md`, *VCDS's
fault reading, traced*). **The words VCDS prints beside it are VCDS's
own data, in its installation** -- not the label file's, which holds the
measuring blocks only -- and they are Ross-Tech's, never copied here.

So the words below are **this project's own**, one line for each of the
99 P-codes the table at 0x79EE holds (45 P0, 54 P1; its four other
byte pairs are no P-code and VCDS has no number for them). Where they
come from:

    P0xxx   the generic OBD-II meaning of the code, with VW's name for
            the part where this engine has one
    P1xxx   VW's own fault table for the 2.0 l Motronic of the Golf Mk4
            (the same family of control unit), read 19/12/2026; the
            tank leak pump's five (P1471-P1476, a part this car does
            not have) from public lists of VW's codes that agree

**`OURS` is the one code this project's own images add** (P0016, from
release 20 on: `ecu/README.md`, *A fault for a moved camshaft*); it is in
no original's table and not among the 99.

`UNSURE` are the two whose meaning no source for this ECU gave: their
line says so wherever it is printed.

`ecuframe.py` prints these words beside every record of the fault page
(`--faults`, the report, `ecuclear.py`'s lines), and VCDS's own text
beside them for a code VCDS has read off this car (the saved fault
readings).

    python tools/faultwords.py                  # the whole list
    python tools/faultwords.py P1240 16711      # a code, or VCDS's number
    python tools/faultwords.py --image ORIGINAL # the list against the image's table; exit 1 unless they are the same codes

**The cylinders are the engine's own** (injector N30 is cylinder 1's,
N33 cylinder 4's, as VW names them; VCDS's Czech text for 17648 says
N34).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))

import m59tel  # noqa: E402

_PROBE1 = "lambda probe before the catalyst (bank 1, probe 1)"
_PROBE2 = "lambda probe after the catalyst (bank 1, probe 2)"
_PROBE = (("voltage too low", "voltage too high", "response too slow",
           "no activity", "heater circuit fault"))
_INJECTOR = "injector of cylinder {} (N3{})"
_LEAK_PUMP = "tank leak detection pump"

#: {the ECU's code, BCD as the table holds it (0x1240 is P1240): words}
WORDS = {
    0x0102: "air mass meter (G70): signal too low",
    0x0103: "air mass meter (G70): signal too high",
    0x0112: "intake air temperature sensor (G42): signal too low",
    0x0113: "intake air temperature sensor (G42): signal too high",
    0x0116: "coolant temperature sensor (G62): signal implausible",
    0x0117: "coolant temperature sensor (G62): signal too low",
    0x0118: "coolant temperature sensor (G62): signal too high",
    0x0120: "throttle position sensor (G69): circuit fault",
    0x0121: "throttle position sensor (G69): signal implausible",
    0x0122: "throttle position sensor (G69): signal too low",
    **{0x0131 + i: f"{_PROBE1}: {what}" for i, what in enumerate(_PROBE)},
    **{0x0137 + i: f"{_PROBE2}: {what}" for i, what in enumerate(_PROBE[:3])},
    0x0140: f"{_PROBE2}: {_PROBE[3]}",
    0x0141: f"{_PROBE2}: {_PROBE[4]}",
    0x0171: "mixture, bank 1: too lean",
    0x0172: "mixture, bank 1: too rich",
    0x0300: "misfire: random, or several cylinders",
    **{0x0300 + n: f"misfire: cylinder {n}" for n in (1, 2, 3, 4)},
    0x0321: "engine speed sensor (G28): signal implausible",
    0x0322: "engine speed sensor (G28): no signal",
    0x0327: "knock sensor 1 (G61): signal too low",
    0x0332: "knock sensor 2 (G66): signal too low",
    0x0341: "camshaft position sensor (G40): signal implausible",
    0x0411: "secondary air system: incorrect flow",
    0x0422: "main catalyst, bank 1: efficiency below the threshold",
    0x0440: "tank venting system: fault",
    0x0442: "tank venting system: small leak",
    0x0455: "tank venting system: large leak",
    0x0501: "vehicle speed signal: implausible",
    0x0506: "idle control: engine speed lower than asked",
    0x0507: "idle control: engine speed higher than asked",
    0x0510: "closed throttle (idle) switch (F60): fault",
    0x0560: "supply voltage: implausible",
    0x0562: "supply voltage: too low",
    0x0563: "supply voltage: too high",
    0x0605: "control unit: memory (ROM) error",

    0x1127: "mixture adaptation, bank 1 (the factor): too rich",
    0x1128: "mixture adaptation, bank 1 (the factor): too lean",
    0x1176: "lambda correction after the catalyst, bank 1: control limit reached",
    **{0x1213 + i: _INJECTOR.format(i + 1, i) + ": short to positive" for i in range(4)},
    **{0x1225 + i: _INJECTOR.format(i + 1, i) + ": short to earth" for i in range(4)},
    **{code: _INJECTOR.format(i + 1, i) + ": open circuit"
       for i, code in enumerate((0x1237, 0x1238, 0x1239, 0x1240))},
    0x1300: "misfire recognised, the reason: lack of fuel",
    **{0x1325 + i: f"knock control, cylinder {i + 1}: control limit reached"
       for i in range(4)},
    0x1386: "control unit defective",
    0x1410: "tank venting valve (N80): short to positive",
    0x1420: "secondary air inlet valve (N112): electrical fault in the circuit",
    0x1421: "secondary air inlet valve (N112): short to earth",
    0x1422: "secondary air inlet valve (N112): short to positive",
    0x1425: "tank venting valve (N80): short to earth",
    0x1426: "tank venting valve (N80): open circuit",
    0x1450: "secondary air system: short to positive",
    0x1451: "secondary air system: short to earth",
    0x1452: "secondary air system: open circuit",
    0x1471: f"{_LEAK_PUMP}: short to positive",
    0x1472: f"{_LEAK_PUMP}: short to earth",
    0x1473: f"{_LEAK_PUMP}: open circuit",
    0x1475: f"{_LEAK_PUMP}: malfunction, signal circuit open",
    0x1476: f"{_LEAK_PUMP}: malfunction, too little vacuum",
    0x1500: "fuel pump relay (J17): electrical fault in the circuit",
    0x1502: "fuel pump relay (J17): short to positive",
    0x1523: "crash signal from the airbag control unit",
    0x1543: "throttle valve drive's angle sender (G187): signal too low",
    0x1544: "throttle valve drive's angle sender (G187): signal too high",
    0x1558: "throttle valve drive (G186): electrical fault in the circuit",
    0x1560: "maximum engine speed exceeded",
    0x1565: "throttle valve control part (J338): lower stop not reached",
    0x1570: "engine control unit blocked (the immobiliser)",
    0x1579: "throttle valve control part (J338): adaptation not started",
    0x1580: "throttle valve drive, bank 1: malfunction",
    0x1582: "idle speed adaptation: limit reached",
    0x1609: "crash shut-off was triggered",
    0x1612: "engine control unit incorrectly coded",
    0x1626: "data bus, drive: no message from the gearbox control unit",
    0x1636: "data bus, drive: no message from the airbag control unit",
    0x1649: "data bus, drive: no message from the ABS control unit",
    0x1650: "data bus, drive: no message from the instrument cluster",
    0x1660: "coolant fan control 1: short to earth",
}

#: The codes whose words no source for this ECU gave: P1560 by public
#: lists of VW's codes alone, P1660 by one for later control units.
#: the codes our own images file beside the ECU's (the original's table does not hold
#: them; `m59try.fault_tables()`): from release 20, the camshaft out of step with the crank (the audit's A036.1: no
#: code says of what)
OURS = {
    0x0016: "the camshaft (G40) out of its place against the crank (G28): the toothed belt may "
            "have jumped, or a wheel or a sender moved -- look at the belt before driving on "
            "(this project's own fault, release 20 on)",
}
UNSURE = frozenset((0x1560, 0x1660))
UNSURE_NOTE = "by public lists, not verified for this ECU"


def words(code):
    """The words for the ECU's `code` (BCD: 0x1240 is P1240), None for a
    code the list does not hold. An `UNSURE` code's say so."""
    said = WORDS.get(code, OURS.get(code))
    if said is not None and code in UNSURE:
        said += f" ({UNSURE_NOTE})"
    return said


def vag_number(code):
    """VCDS's five-digit number for a P0 or P1 code, None for another
    (`ecuframe.vag_number` is this)."""
    if code >> 12 > 1 or any((code >> s & 15) > 9 for s in (0, 4, 8)):
        return None
    return (0x4000 + 0x400 * (code >> 12) + 100 * (code >> 8 & 15)
            + 10 * (code >> 4 & 15) + (code & 15))


def code_of(text):
    """The ECU's code for `P1240`, `1240` after a P, or VCDS's `17648`;
    None for what is neither."""
    text = text.strip().upper()
    try:
        if text.startswith("P"):
            return int(text[1:], 16) if len(text) == 5 else None
        number = int(text)
    except ValueError:
        return None
    for code in range(0x2000):
        if vag_number(code) == number:
            return code
    return None


def table_codes(image):
    """Every P0 and P1 code the image's fault table can give (0x79EE:
    an entry's byte 0 the two high digits, each of its four others the
    two low ones for one kind of fault), as a set."""
    out = set()
    for entry in range(m59tel.CODES_N):
        row = image[m59tel.CODES + 5 * entry:m59tel.CODES + 5 * entry + 5]
        out.update(row[0] << 8 | low for low in row[1:])
    return {code for code in out if vag_number(code) is not None}


def against_table(image):
    """(codes of the table with no words, words with no code in the
    table), each sorted."""
    table = table_codes(image)
    return sorted(table - set(WORDS) - set(OURS)), sorted(set(WORDS) - table)


def line(code):
    said = words(code)
    vag = vag_number(code)
    return (f"P{code:04X}  " + ("no number of VCDS's" if vag is None else str(vag))
            + "  " + (said or "not a code this ECU's table holds"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("codes", nargs="*", metavar="CODE",
                    help="P1240, or VCDS's number 17648; none: the whole list")
    ap.add_argument("--image", metavar="ORIGINAL",
                    help="the ECU's original image: its fault table's codes "
                         "against this list (exit 1 unless they are the same)")
    a = ap.parse_args(argv)
    if a.image:
        with open(a.image, "rb") as f:
            missing, extra = against_table(f.read())
        for code in missing:
            print(f"P{code:04X}: in the image's table, no words here")
        for code in extra:
            print(f"P{code:04X}: words here, not in the image's table")
        if missing or extra:
            return 1
        print(f"{len(WORDS)} codes in the image's table, each with its words")
        return 0
    codes = sorted(WORDS)
    if a.codes:
        codes = [code_of(text) for text in a.codes]
        if None in codes:
            ap.error(f"not a code: {a.codes[codes.index(None)]}")
    for code in codes:
        print(line(code))
    return 0


if __name__ == "__main__":
    sys.exit(main())
