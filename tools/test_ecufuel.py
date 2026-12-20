"""ecufuel.py: the idle's four bytes chosen over CAN before the start.

No adapter and no car here: the port is a made-up USBtin on a bus whose
ECU sends 0x280 every 10 ms and 0x6B2 every 16th burst, and takes a
request as `m59tel._fuel` does (ecu/README.md, *The idle's four bytes
chosen over CAN*; `ecu/test_m59tel.py` runs the patch's own bytes on the
same requests). Its clock is the port's own: every read is 10 ms.
"""
import io
import os
import tempfile
import unittest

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
        self.assertIn("before: 1=130 3=136 4=134 2=128 (the image's own), version 5", text)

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
        self.assertIn("after:  1=132 3=138 4=134 2=126 (a request's, request 1 "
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
        self.assertIn("after:  1=130 3=136 4=134 2=128 (the image's own, request 1 "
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
        port = Port(version=6)
        code, text = run(port, m59tel.FUEL_SET, SET)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("0x6B2 says version 6, not 5", text)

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


if __name__ == "__main__":
    unittest.main()
