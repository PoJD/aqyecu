"""ecufuel.py: the idle's four bytes chosen over CAN before the start.

No adapter and no car here: the port is a made-up USBtin on a bus whose
ECU sends 0x280 every 10 ms and 0x6B2 every 16th burst, and takes a
request as `m59tel._fuel` does (ecu/README.md, *The idle's four bytes
chosen over CAN*; `ecu/test_m59tel.py` runs the patch's own bytes on the
same requests). Its clock is the port's own: every read is 10 ms.
"""
import contextlib
import io
import os
import tempfile
import unittest

import ecuframe
import ecufuel
import m59tel

OWN = (130, 136, 134, 128)               # cyl2860's idle, in the firing order


def line(ms, can_id, data):
    return f"t{can_id:03X}8{bytes(data).hex().upper()}{ms % 60000:04X}"


class Port:
    """The ECU before the start, as `_fuel` is written."""

    def __init__(self, rpm=0.0, sends=True, takes=True, refuses=False, version=5):
        self.rpm, self.sends, self.takes, self.refuses = rpm, sends, takes, refuses
        self.version = version
        self.flags, self.taken, self.four, self.accepted = m59tel.STATUS, 0, OWN, 0
        self.ms, self.k, self.now, self.narrow = 1000, 0, False, False
        self.sent, self.pending = [], b""

    def clock(self):
        return self.ms / 1000.0

    def write(self, data):
        self.sent.append(bytes(data))
        if not data.startswith(b"t"):
            return
        if self.refuses:
            self.pending += b"\x07"
            return
        self.pending += b"z\r"
        d = bytes.fromhex(data[5:21].decode())
        if not self.takes or self.rpm or int(data[1:4], 16) != m59tel.CLEAR_ID \
                or d[0] != m59tel.FUEL_KEY:
            return
        op, four, number = d[1], tuple(d[2:6]), d[6]
        self.taken, self.now = number, True
        if number == 0:
            self.flags |= m59tel.REJECTED
        elif number == self.accepted:
            pass
        elif op == m59tel.FUEL_RESTORE:
            self.flags, self.four, self.accepted = m59tel.STATUS, OWN, number
        elif op == m59tel.FUEL_SET and not self.narrow and all(
                m59tel.FUEL_LOW <= b <= m59tel.FUEL_HIGH for b in four):
            self.flags = m59tel.STATUS | m59tel.ACTIVE
            self.four, self.accepted = four, number
        else:
            self.flags |= m59tel.REJECTED

    def flush(self):
        pass

    def status(self):
        data = bytearray(m59tel.state3(
            self.four, active=bool(self.flags & m59tel.ACTIVE), taken=self.taken,
            accepted=self.accepted, rejected=bool(self.flags & m59tel.REJECTED)))
        data[0] = (data[0] & 0x0F) | self.version << 4
        return data

    def read(self, n):
        self.ms += 10
        k, self.k = self.k, self.k + 1
        q = int(self.rpm * 4)
        out = [line(self.ms, 0x280, (0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0))]
        if self.sends and not self.rpm and (k % 16 == 0 or self.now):
            out.append(line(self.ms + 2, m59tel.CAN_ID3, self.status()))
            self.now = False
        data, self.pending = self.pending + "".join(x + "\r" for x in out).encode(), b""
        return data


def run(port, op=None, four=None, confirm=True, expect=None):
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "fuel_z1.txt")
        code = ecufuel.session(port, op, four, confirm, path, out=out, clock=port.clock,
                               expect=expect)
    return code, out.getvalue()


SET = {1: 132, 3: 138, 4: 134, 2: 126}


class Session(unittest.TestCase):
    def test_it_listens_and_says_what_the_ecu_will_use(self):
        port = Port()
        code, text = run(port, confirm=False)
        self.assertEqual((code, port.sent), (0, []))
        self.assertIn("before: 1=130 2=128 3=136 4=134 (the image's own), version 5", text)

    def test_listening_with_an_expectation_says_whether_it_holds(self):
        """The audit's A013.4: listening's nought alone says nothing of
        the four; with --expect it does."""
        own = dict(zip((1, 3, 4, 2), OWN))
        code, text = run(Port(), confirm=False, expect=("own", own))
        self.assertEqual(code, 0)
        self.assertIn("AS EXPECTED: the image's own four, not active", text)
        code, text = run(Port(), confirm=False, expect=("set", own))
        self.assertEqual(code, 1)
        self.assertIn("NOT AS EXPECTED: not active", text)
        port = Port()
        port.flags, port.four, port.accepted = (m59tel.STATUS | m59tel.ACTIVE,
                                                (132, 138, 134, 126), 1)
        code, text = run(port, confirm=False, expect=("own", own))
        self.assertEqual(code, 1)
        self.assertIn("NOT AS EXPECTED: active", text)
        code, text = run(port, confirm=False, expect=("set", SET))
        self.assertEqual((code, port.sent), (0, []))
        code, text = run(port, confirm=False, expect=("set", own))
        self.assertEqual(code, 1)
        self.assertIn("NOT AS EXPECTED: the four are 1=132", text)

    def test_nothing_is_sent_without_the_confirmation(self):
        port = Port()
        code, text = run(port, m59tel.FUEL_SET, SET, confirm=False)
        self.assertEqual((code, port.sent), (0, []))
        self.assertIn("nothing sent (no --confirm); with it: t6B88460184"
                      "8A867E0100", text)

    def test_a_set_is_accepted_in_the_firing_order(self):
        port = Port()
        code, text = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual(code, 0)
        self.assertEqual(port.sent, [ecufuel.frame(m59tel.FUEL_SET, (132, 138, 134, 126), 1)
                                     + b"\r"])
        self.assertEqual(port.four, (132, 138, 134, 126))
        self.assertIn("after:  1=132 2=126 3=138 4=134 (a request's, request 1 "
                      "accepted last)", text)
        self.assertIn("ACCEPTED: the ECU will use these four from the start", text)

    def test_the_next_number_follows_the_one_accepted_last(self):
        port = Port()
        port.accepted, port.taken = 255, 255
        code, _ = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual((code, port.accepted), (0, 1))       # never 0, never 255 again
        port.accepted, port.taken = 7, 9
        code, _ = run(port, m59tel.FUEL_RESTORE)
        self.assertEqual((code, port.accepted, port.four), (0, 8, OWN))

    def test_a_restore_gives_the_images_own_back(self):
        port = Port()
        run(port, m59tel.FUEL_SET, SET)
        code, text = run(port, m59tel.FUEL_RESTORE)
        self.assertEqual(code, 0)
        self.assertEqual(port.sent[-1], ecufuel.frame(m59tel.FUEL_RESTORE, (), 2) + b"\r")
        self.assertIn("ACCEPTED: the image's own four are back", text)

    def test_a_refusal_is_said_so(self):
        port = Port()
        port.narrow = True                   # an ECU that would take none of these
        code, text = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual((code, port.taken, port.accepted), (1, 1, 0))
        self.assertIn("after:  1=130 2=128 3=136 4=134 (the image's own, request 1 "
                      "refused)", text)
        self.assertIn("REFUSED: the ECU took the request and refused it", text)

    def test_an_ecu_that_does_not_take_it_is_said_so(self):
        port = Port(takes=False)
        code, text = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual((code, len(port.sent)), (1, 1))
        self.assertIn("NOT TAKEN IN: 0x6B2 as before", text)

    def test_never_with_the_engine_turning(self):
        port = Port(rpm=820.0)               # 0x6B2 stops at the start
        code, text = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("NOT SENT: no 0x6B2 on the bus", text)
        status = m59tel.status3(m59tel.state3(OWN))
        self.assertIn("the engine is turning (820 /min)", ecufuel.refusal(status, 3, 820.0))
        self.assertIn("no 0x280", ecufuel.refusal(status, 3, None))
        self.assertIsNone(ecufuel.refusal(status, 3, 0.0))

    def test_never_to_an_image_without_the_status(self):
        port = Port(sends=False)
        code, text = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("NOT SENT: no 0x6B2", text)

    def test_never_to_another_version(self):
        port = Port(version=7)
        code, text = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("0x6B2 says version 7, not 5 or 6", text)

    def test_the_adapters_refusal_is_reported(self):
        port = Port(refuses=True)
        code, text = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual(code, 1)
        self.assertIn("the adapter: REFUSED it (BEL)", text)
        self.assertIn("NOT TAKEN IN", text)


class Parts(unittest.TestCase):
    def test_the_bytes_are_all_four_in_the_range(self):
        self.assertEqual(ecufuel.parse_set(["1=132", "3=138", "4=134", "2=126"]), SET)
        for bad in (["1=132", "3=138", "4=134"], ["1=132", "3=138", "4=134", "4=126"],
                    ["1=123", "3=138", "4=134", "2=126"], ["1=132", "3=141", "4=134", "2=126"],
                    ["5=132", "3=138", "4=134", "2=126"], ["1=x", "3=138", "4=134", "2=126"],
                    ["1132", "3=138", "4=134", "2=126"]):
            with self.assertRaises(ValueError, msg=bad):
                ecufuel.parse_set(bad)

    def test_the_frame_is_the_request_on_the_images_identifier(self):
        f = ecufuel.frame(m59tel.FUEL_SET, (132, 138, 134, 126), 3)
        self.assertEqual(f, b"t6B884601848A867E0300")
        self.assertEqual(ecufuel.frame(m59tel.FUEL_RESTORE, (), 4), b"t6B8846020000000004" b"00")

    def test_the_verdicts(self):
        s = lambda four, active, taken, accepted, rejected=False: m59tel.status3(  # noqa: E731
            m59tel.state3(four, active, taken, accepted, rejected))
        before = s(OWN, False, 0, 0)
        v = lambda after, n=1, four=(132, 138, 134, 126): ecufuel.verdict(  # noqa: E731
            before, after, n, four)[0]
        self.assertEqual(v(s((132, 138, 134, 126), True, 1, 1)), "accepted")
        self.assertEqual(v(s(OWN, False, 1, 1), four=None), "accepted")
        self.assertEqual(v(s(OWN, False, 1, 0, True)), "refused")
        self.assertEqual(v(before), "not taken in")
        self.assertEqual(v(None), "no answer")
        self.assertEqual(v(s((132, 138, 134, 127), True, 1, 1)), "odd")
        self.assertEqual(ecufuel.verdict(before, s((132, 138, 134, 126), True, 1, 1),
                                         1, (132, 138, 134, 126), same=1)[0], "odd")
        bad = bytearray(m59tel.state3((132, 138, 134, 126), True, 1, 1))
        bad[7] ^= 1
        self.assertEqual(v(m59tel.status3(bad)), "odd")


class Port6(Port):
    """A `...-tel6` ECU (ecu/README.md, *The idle's four bytes saved*) as
    its rules are written: the status every 16th burst, before the start
    and with the engine running (locked then); a request dropped on a
    wrong CRC or the number 0, re-answered on the number processed last,
    refused while locked or out of range, else taken -- SET for this key
    cycle, SAVE kept, RESTORE deleting it. `ecu/test_m59tel.py` runs the
    image's own code on the same requests."""

    def __init__(self, rpm=0.0, locked=False, saved=None, takes=True, refuses=False,
                 release=0x2A, commit=True):
        super().__init__(rpm=rpm, takes=takes, refuses=refuses)
        self.locked, self.release, self.commit = locked or bool(rpm), release, commit
        self.saved = saved
        self.source = m59tel.SRC_SAVED if saved else m59tel.SRC_IMAGE
        self.four, self.number, self.rejected = saved or OWN, 0, False

    def write(self, data):
        self.sent.append(bytes(data))
        if not data.startswith(b"t"):
            return
        if self.refuses:
            self.pending += b"\x07"
            return
        self.pending += b"z\r"
        d = bytes.fromhex(data[5:21].decode())
        if not self.takes or int(data[1:4], 16) != m59tel.CLEAR_ID \
                or d[0] != m59tel.FUEL_KEY or m59tel.crc8(d[:7]) != d[7] or d[6] == 0:
            return
        op, four, number = d[1], tuple(d[2:6]), d[6]
        self.now = True
        if number == self.number:
            return
        self.number, self.rejected = number, True
        lo, hi = m59tel.FUEL_LOW, m59tel.FUEL_HIGH
        fine = (all(lo <= b <= hi for b in four)
                and m59tel.SUM_LOW <= sum(four) <= m59tel.SUM_HIGH)
        if self.locked:
            return
        if op == m59tel.OP_SET and fine:
            self.source, self.four = m59tel.SRC_TEMP, four
        elif op == m59tel.OP_SAVE and fine and self.commit:
            self.source, self.four, self.saved = m59tel.SRC_SAVED, four, four
        elif op == m59tel.OP_RESTORE and four == (0, 0, 0, 0) and self.commit:
            self.source, self.four, self.saved = m59tel.SRC_IMAGE, OWN, None
        else:
            return
        self.rejected = False

    def status(self):
        return m59tel.state6(self.four, self.source, self.release, self.number,
                             self.locked, self.rejected)

    def read(self, n):
        self.ms += 10
        k, self.k = self.k, self.k + 1
        q = int(self.rpm * 4)
        out = [line(self.ms, 0x280, (0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0))]
        if k % 16 == 0 or self.now:
            out.append(line(self.ms + 2, m59tel.CAN_ID3, self.status()))
            self.now = False
        data, self.pending = self.pending + "".join(x + "\r" for x in out).encode(), b""
        return data


def run6(port, op=None, four=None, confirm=True, expect=None, persistent=False,
         unshown=False, release=None):
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "fuel_z1.txt")
        code = ecufuel.session(port, op, four, confirm, path, out=out, clock=port.clock,
                               expect=expect, persistent=persistent, unshown=unshown,
                               release=release)
    return code, out.getvalue()


A = {1: 128, 2: 130, 3: 136, 4: 134}     # the brief's A, by cylinder: 1254
F = {1: 130, 2: 128, 3: 128, 4: 130}     # its F: 3 ten steps from B, a 1 for it


class Session6(unittest.TestCase):
    """The audit's tel6 brief, *Acceptance example*, on the made-up ECU."""

    def test_it_listens_and_says_the_source_and_the_display(self):
        code, text = run6(Port6())
        self.assertEqual(code, 0)
        self.assertIn("before: 1=130 2=128 3=136 4=134 IMAGE (the display shows 7535), "
                      "release 42, format 6", text)

    def test_the_acceptance_example(self):
        port = Port6()
        code, text = run6(port, "save", A, persistent=True)
        self.assertEqual(code, 0, text)
        self.assertEqual(port.sent, [ecufuel.frame(m59tel.OP_SAVE, (128, 136, 134, 130), 1)
                                     + b"\r"])
        self.assertIn("SAVE 1=128 2=130 3=136 4=134: the display shows 5735", text)
        self.assertIn("ACCEPTED: saved in the ECU", text)
        # overnight: a new key cycle, nothing sent
        port = Port6(saved=port.saved)
        self.assertEqual(run6(port, expect=("saved", A))[0], 0)
        code, text = run6(port, "set", F, unshown=True)
        self.assertEqual(code, 0, text)
        self.assertIn("the SAVED 1=128 2=130 3=136 4=134 comes back at the next key-on", text)
        self.assertIn("1=130 2=128 3=128 4=130 TEMP, request 1 processed last "
                      "(the display shows 7511, a 1 or a 9 in it for a byte more "
                      "than 4 steps from B's (no number to the converter's 9.0))", text)
        port = Port6(saved=port.saved)             # the next key cycle: A again
        self.assertEqual(run6(port, expect=("saved", A))[0], 0)
        code, text = run6(port, "restore", persistent=True)
        self.assertEqual(code, 0, text)
        self.assertIn("a RESTORE changes every later start", text)
        self.assertIn("1=130 2=128 3=136 4=134 IMAGE, request 1 processed last "
                      "(the display shows 7535), release 42", text)
        port = Port6(saved=port.saved)
        self.assertEqual(run6(port, expect=("image", None))[0], 0)

    def test_a_persistent_operation_needs_its_own_word(self):
        for op, four in (("save", A), ("restore", None)):
            port = Port6()
            code, text = run6(port, op, four)
            self.assertEqual((code, port.sent), (2, []))
            self.assertIn("needs --persistent besides --confirm", text)
        port = Port6()
        code, text = run6(port, "save", A, confirm=False, persistent=True)
        self.assertEqual((code, port.sent), (0, []))
        self.assertIn("nothing sent (no --confirm)", text)

    def test_never_while_locked_or_turning(self):
        port = Port6(locked=True)
        code, text = run6(port, "set", F)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("LOCKED", text)
        port = Port6(rpm=820.0)
        code, text = run6(port, "set", F)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("the engine is turning (820 /min)", text)
        # listening while it runs: read, for the display and the log alone
        code, text = run6(Port6(rpm=820.0, saved=(128, 136, 134, 130)))
        self.assertEqual(code, 0, text)
        self.assertIn("SAVED, LOCKED", text)

    def test_the_combined_limit_and_the_display(self):
        port = Port6()
        code, text = run6(port, "set", {1: 140, 2: 140, 3: 140, 4: 140})
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("add up to 560, outside 496 to 544", text)
        odd = {1: 129, 2: 128, 3: 132, 4: 134}
        code, text = run6(port, "set", odd)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("WARNING: 1=129 2=128 3=132 4=134 -- the display shows 6515, a 1 or a 9 "
                      "in it", text)
        self.assertIn("the display will not name it while it is in force", text)
        self.assertIn("needs --unshown", text)
        code, text = run6(port, "set", odd, unshown=True)
        self.assertEqual(code, 0, text)
        self.assertIn("ACCEPTED", text)

    def test_refused_not_taken_in_and_a_format_5_operation(self):
        port = Port6(commit=False)            # the record did not read back
        code, text = run6(port, "save", A, persistent=True)
        self.assertEqual(code, 1)
        self.assertIn("REFUSED: the ECU took the request and refused it", text)
        port = Port6(takes=False)
        code, text = run6(port, "set", F, unshown=True)
        self.assertEqual(code, 1)
        self.assertIn("NOT TAKEN IN", text)
        port = Port()                         # a -tel5 image keeps nothing
        code, text = run(port, "save", A)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("SAVE is a -tel6 image's", text)

    def test_an_expectation_of_the_other_format_is_refused(self):
        code, text = run6(Port6(), expect=("own", A))
        self.assertEqual(code, 2)
        self.assertIn("--expect own is for a format 5 status, this one is 6", text)
        code, text = run(Port(), expect=("image", None))
        self.assertEqual(code, 2)
        code, text = run6(Port6(saved=(128, 136, 134, 130)), expect=("temp", A))
        self.assertEqual(code, 1)
        self.assertIn("NOT AS EXPECTED: the source is SAVED", text)
        self.assertEqual(ecufuel.parse_expect(["saved", "1=128", "2=130", "3=136", "4=134"]),
                         ("saved", A))
        self.assertEqual(ecufuel.parse_expect(["image"]), ("image", None))
        for bad in (["image", "1=128"], ["kept"]):
            with self.assertRaises(ValueError):
                ecufuel.parse_expect(bad)

    def test_the_verdicts(self):
        st = lambda four, src, number=0, rejected=False, release=0x2A: m59tel.status6(  # noqa: E731
            m59tel.state6(four, src, release, number, False, rejected))
        st6 = lambda *a, **k: dict(st(*a, **k), version=6)  # noqa: E731
        before = st6(OWN, m59tel.SRC_IMAGE)
        wire = (130, 128, 130, 128)
        v = lambda after, n=2, op=m59tel.OP_SET: ecufuel.verdict6(  # noqa: E731
            before, after, n, op, 1, None if op == m59tel.OP_RESTORE else wire)[0]
        self.assertEqual(v(st6(wire, m59tel.SRC_TEMP, 1)), "accepted")
        self.assertEqual(v(st6(wire, m59tel.SRC_SAVED, 1), op=m59tel.OP_SAVE), "accepted")
        self.assertEqual(v(st6(OWN, m59tel.SRC_IMAGE, 1), op=m59tel.OP_RESTORE), "accepted")
        self.assertEqual(v(st6(wire, m59tel.SRC_TEMP, 1), n=1), "unknown")
        self.assertEqual(v(st6(wire, m59tel.SRC_TEMP, 1, release=7)), "unknown")
        self.assertEqual(v(st6(wire, m59tel.SRC_SAVED, 1)), "unknown")   # SET, said SAVED
        self.assertEqual(v(st6(OWN, m59tel.SRC_IMAGE, 1, True)), "refused")
        self.assertEqual(v(before), "not taken in")
        self.assertEqual(v(None), "no answer")
        self.assertEqual(v(st6((130, 128, 130, 130), m59tel.SRC_TEMP, 1)), "unknown")

    def test_no_verdict_on_a_status_nothing_vouches_for(self):
        """The audit's X05.1: an old status with its CRC wrong, one alone,
        or another release's read "not taken in", and one of another format
        broke the report off."""
        st6 = lambda release=6: dict(m59tel.status6(  # noqa: E731
            m59tel.state6(OWN, m59tel.SRC_IMAGE, release, 0, False, False)), version=6)
        before = st6()
        v = lambda after, n=2: ecufuel.verdict6(  # noqa: E731
            before, after, n, m59tel.OP_SET, 1, (130, 128, 130, 128))[0]
        self.assertEqual(v(st6()), "not taken in")
        self.assertEqual(v(dict(st6(), whole=False)), "unknown")
        self.assertEqual(v(st6(), n=1), "unknown")
        self.assertEqual(v(st6(release=7)), "unknown")
        five = m59tel.status3(m59tel.state3(OWN, False, 0, 0))
        self.assertEqual(v(five), "unknown")
        self.assertIn("version 5", ecufuel.words6(five, 2, 0.0))
        self.assertEqual(ecufuel.verdict(five, before, 1, None)[0], "odd")

    def test_the_frames(self):
        f = ecufuel.frame(m59tel.OP_SET, (130, 128, 130, 128), 10)
        self.assertEqual(f, b"t6B88" + m59tel.request6(m59tel.OP_SET, (130, 128, 130, 128),
                                                       10).hex().upper().encode())
        self.assertEqual(f[5:9], b"4661")
        r = ecufuel.frame(m59tel.OP_RESTORE, None, 3)
        self.assertEqual(r[9:17], b"00000000")


class Port8(Port6):
    """A `...-tel8` ECU (ecu/README.md, *The idle's bytes trimmed by the
    ECU*) as its rules are written: release 6, the ECU's own source
    carrying the four its trim has reached; FIX saves the image's own
    four, RESTORE gives them back to the trim; with the engine running a
    SET is taken -- the car standing (`moving` False) -- and every other
    request refused."""
    TRIMMED = (128, 139, 134, 127)                 # the firing order

    def __init__(self, rpm=0.0, moving=False, **kw):
        super().__init__(rpm=rpm, release=6, **kw)
        self.moving = moving
        if self.source == m59tel.SRC_IMAGE:
            self.four = self.TRIMMED

    def write(self, data):
        if data.startswith(b"t") and self.takes and not self.refuses:
            d = bytes.fromhex(data[5:21].decode())
            fine = (int(data[1:4], 16) == m59tel.CLEAR_ID and d[0] == m59tel.FUEL_KEY
                    and m59tel.crc8(d[:7]) == d[7] and d[6] not in (0, self.number))
            four = tuple(d[2:6])
            if fine and d[1] == m59tel.OP_FIX and not self.locked:
                self.sent.append(bytes(data))
                self.pending += b"z\r"
                self.now, self.number = True, d[6]
                self.rejected = four != (0, 0, 0, 0) or not self.commit
                if not self.rejected:
                    self.source, self.four, self.saved = m59tel.SRC_SAVED, OWN, OWN
                return
            if fine and self.rpm:
                # the running engine: a SET alone, whatever the lock says
                self.sent.append(bytes(data))
                self.pending += b"z\r"
                self.now, self.number = True, d[6]
                self.rejected = self.moving or not (d[1] == m59tel.OP_SET and all(
                    m59tel.FUEL_LOW <= b <= m59tel.FUEL_HIGH for b in four))
                if not self.rejected:
                    self.source, self.four = m59tel.SRC_TEMP, four
                return
        super().write(data)


class Session8(unittest.TestCase):
    """A trimming image: the requests are the switch, a SET goes with the
    engine running."""
    B = {1: 128, 2: 128, 3: 138, 4: 134}

    def test_the_displays_number_by_the_release(self):
        """From release 11 5555 is the image's own four, to 10 set B's."""
        own = ecufuel.own_of(11)
        self.assertIsNone(ecufuel.own_of(10))
        self.assertEqual(own, (131, 136, 134, 127))
        self.assertIn("shows 5555", ecufuel.shown(own, 11))
        self.assertIn("shows 8435", ecufuel.shown(own, 10))
        self.assertIn("shows 5555", ecufuel.shown((128, 138, 134, 128), 10))
        self.assertIn("no number (a byte more than 4 steps from the image's own",
                      ecufuel.shown((131, 141, 134, 127), 11))
        self.assertEqual(ecufuel.shown((131, 140, 134, 127), 11), "the display shows 5595")
        self.assertIn("shows 5955, a 1 or a 9 in it for a byte more than 4 steps from the "
                      "image's own", ecufuel.shown((131, 136, 134, 132), 11))

    def test_the_release_says_it_trims(self):
        self.assertTrue(ecuframe.trims(ecuframe.status_of(Port8().status())))
        self.assertFalse(ecuframe.trims(ecuframe.status_of(Port6().status())))
        code, text = run6(Port8(), expect=("image", None))
        self.assertEqual(code, 0)
        self.assertIn("AS EXPECTED: IMAGE, 1=128 2=127 3=139 4=134", text)
        # the ECU's own four may be named, and are held to
        code, _ = run6(Port8(), expect=ecufuel.parse_expect(
            ["image", "1=128", "2=127", "3=139", "4=134"]))
        self.assertEqual(code, 0)
        code, text = run6(Port8(), expect=ecufuel.parse_expect(
            ["image", "1=128", "2=128", "3=138", "4=134"]))
        self.assertEqual(code, 1)
        self.assertIn("NOT AS EXPECTED: the four are 1=128 2=127 3=139 4=134", text)
        with self.assertRaises(ValueError):
            ecufuel.parse_expect(["fallback", "1=128", "2=128", "3=138", "4=134"])

    def test_fix_saves_the_images_own_and_needs_persistent(self):
        port = Port8()
        code, text = run6(port, "fix")
        self.assertEqual(code, 2)
        self.assertIn("NOT SENT: FIX changes later starts", text)
        self.assertFalse([d for d in port.sent if d.startswith(b"t")])
        code, text = run6(port, "fix", persistent=True)
        self.assertEqual(code, 0, text)
        sent, = [d for d in port.sent if d.startswith(b"t")]
        d = bytes.fromhex(sent[5:21].decode())
        self.assertEqual((d[0], d[1], d[2:6], d[6]),
                         (m59tel.FUEL_KEY, m59tel.OP_FIX, bytes(4), 1))
        self.assertEqual(m59tel.crc8(d[:7]), d[7])
        self.assertIn("note: a FIX changes every later start", text)
        self.assertIn("after:  1=130 2=128 3=136 4=134 SAVED", text)
        self.assertIn("ACCEPTED: the image's own four saved in the ECU", text)
        # not to an image that does not trim
        port = Port6()
        code, text = run6(port, "fix", persistent=True)
        self.assertEqual(code, 2)
        self.assertIn("NOT SENT: FIX is a -tel8 image's request", text)
        self.assertFalse([d for d in port.sent if d.startswith(b"t")])

    def test_the_switch_before_the_start(self):
        port = Port8()
        code, text = run6(port, "save", self.B, persistent=True, unshown=True)
        self.assertEqual(code, 0, text)
        self.assertIn("note: a SAVE changes every later start, until a RESTORE: the trim off",
                      text)
        self.assertIn("at every later key-on until a RESTORE, the trim off", text)
        code, text = run6(port, "restore", persistent=True)
        self.assertEqual(code, 0, text)
        self.assertIn("the trim running from them, what it had learnt forgotten", text)
        self.assertIn("ACCEPTED: the ECU's own again", text)
        code, text = run6(Port8(), "set", self.B, unshown=True)
        self.assertEqual(code, 0, text)
        self.assertIn("the ECU's own four, as its trim left them, come back at the next "
                      "key-on", text)
        self.assertIn("ACCEPTED: the ECU uses these four for this key cycle, the trim off",
                      text)

    def test_a_set_with_the_engine_running_needs_running(self):
        port = Port8(rpm=780.0)
        code, text = run6(port, "set", self.B, unshown=True)
        self.assertEqual(code, 2)
        self.assertIn("only before the start -- but a SET, with --running", text)
        self.assertFalse([d for d in port.sent if d.startswith(b"t")])
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            code = ecufuel.session(port, "set", self.B, True, os.path.join(tmp, "f_z1.txt"),
                                   out=out, clock=port.clock, unshown=True, running=True)
        text = out.getvalue()
        self.assertEqual(code, 0, text)
        self.assertIn("after:  1=128 2=128 3=138 4=134 TEMP, LOCKED", text)
        self.assertIn("ACCEPTED: the ECU uses these four for this key cycle", text)
        self.assertEqual(len([d for d in port.sent if d.startswith(b"t")]), 1)

    def test_a_set_with_the_car_moving_is_refused_by_the_ecu(self):
        port = Port8(rpm=1100.0, moving=True)
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            code = ecufuel.session(port, "set", self.B, True, os.path.join(tmp, "f_z1.txt"),
                                   out=out, clock=port.clock, unshown=True, running=True)
        text = out.getvalue()
        self.assertEqual(code, 1, text)
        self.assertIn("REFUSED: the ECU took the request and refused it", text)
        self.assertEqual(port.four, Port8.TRIMMED)

    def test_the_release_is_held_to(self):
        # the audit's A016.4: source, CRC and four alone do not say which
        # image answered
        code, text = run6(Port8(), expect=("image", None), release=6)
        self.assertEqual(code, 0, text)
        self.assertIn("release 6, the last two statuses alike", text)
        # release 5, which the audit's A017 held before its write: a line
        # written for it is not as expected of release 6, and sends nothing
        code, text = run6(Port8(), expect=("image", None), release=5)
        self.assertEqual(code, 1)
        self.assertIn("NOT AS EXPECTED: 0x6B2 names release 6, not 5", text)
        # nothing is sent to another image than the one named
        port = Port8()
        code, text = run6(port, "fix", confirm=True, persistent=True, release=5)
        self.assertEqual(code, 2)
        self.assertIn("NOT SENT: 0x6B2 names release 6, not 5: another image answers", text)
        self.assertFalse([d for d in port.sent if d.startswith(b"t")])
        port = Port8()
        code, text = run6(port, "fix", confirm=True, persistent=True, release=6)
        self.assertEqual(code, 0, text)
        # listening alone, no --expect: the release by itself
        code, text = run6(Port8(), release=3)
        self.assertEqual(code, 1)
        self.assertEqual(ecufuel.other_release(None, 6),
                         "no 0x6B2 on the bus: release 6 was asked for")
        st = ecuframe.status_of(Port8().status())
        self.assertIsNone(ecufuel.other_release(st, None))
        self.assertIsNone(ecufuel.other_release(st, 6))
        self.assertIn("CRC is wrong", ecufuel.other_release(dict(st, whole=False), 6))
        self.assertIn("format 5", ecufuel.other_release(
            ecuframe.status_of(m59tel.state3(Port8.TRIMMED)), 5))

    def test_what_running_refuses(self):
        def run(port, op, four=None, **kw):
            out = io.StringIO()
            with tempfile.TemporaryDirectory() as tmp:
                code = ecufuel.session(port, op, four, True, os.path.join(tmp, "f_z1.txt"),
                                       out=out, clock=port.clock, unshown=True,
                                       running=True, **kw)
            self.assertFalse([d for d in port.sent if d.startswith(b"t")])
            return code, out.getvalue()
        code, text = run(Port8(), "set", self.B)
        self.assertEqual(code, 2)
        self.assertIn("--running, and the engine is not turning", text)
        for port, op in ((Port8(rpm=780.0), "save"), (Port8(rpm=780.0), "restore"),
                         (Port6(rpm=780.0), "set")):
            code, text = run(port, op, self.B if op != "restore" else None, persistent=True)
            self.assertEqual(code, 2)
            self.assertIn("--running is for a SET to a -tel8 image", text)
        # a SAVE with the engine running, without --running: as on -tel6
        port = Port8(rpm=780.0)
        code, text = run6(port, "save", self.B, persistent=True, unshown=True)
        self.assertEqual(code, 2)
        self.assertIn("the engine is turning", text)
        self.assertNotIn("--running", text)


class TheLine(unittest.TestCase):
    def test_a_request_says_which_image_it_is_for(self):
        for argv in (["--set", "1=130", "2=130", "3=134", "4=134", "--confirm"], ["--restore", "--confirm", "--persistent"]):
            with self.assertRaises(SystemExit) as got, contextlib.redirect_stderr(io.StringIO()) as said:
                ecufuel.main(argv)
            self.assertEqual(got.exception.code, 2)
            self.assertIn("--release N", said.getvalue())


if __name__ == "__main__":
    unittest.main()
