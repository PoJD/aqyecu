"""ecuclear.py: the one frame this repository ever sends on the bus.

No adapter and no car here: the port is a made-up USBtin on a bus whose
ECU sends its two frames every 10 ms (`m59tel.encode()` / `encode2()`, the
layouts `ecu/test_m59tel.py` holds to the patch's own bytes) and clears as
ecu/README.md, *The fault memory cleared over CAN*, says the image does.
Its clock is the port's own: every read is 10 ms of the bus.
"""
import io
import os
import tempfile
import unittest
from unittest import mock

import ecuclear
import ecuframe
import m59tel

KNOCK = dict(faults=1, fault_i=0, fault_code=0x0327, fault_state=0x01,
             fault_obd=0, fault_count=1)


def line(ms, can_id, data):
    return f"t{can_id:03X}8{bytes(data).hex().upper()}{ms % 60000:04X}"


class Port:
    def __init__(self, records=0, count=0, rpm=0.0, second=True, takes=True,
                 dies=False, refuses=False, seldom=1):
        self.records, self.count, self.rpm, self.seldom = records, count, rpm, seldom
        self.second, self.takes, self.dies, self.refuses = second, takes, dies, refuses
        self.add, self.mul, self.ready = -6, 131, 0x00
        self.ms, self.k = 1000, 0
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
        if self.dies:
            self.second = False
        key = b"t6B88" + b"CLRFAULT".hex().upper().encode() + b"\r"
        if self.takes and data == key and not self.rpm:
            self.records, self.count = 0, self.count + 1
            self.add, self.mul, self.ready = 0, 128, 0x6D

    def flush(self):
        pass

    def read(self, n):
        self.ms += 10
        k, self.k = self.k, self.k + 1
        q = int(self.rpm * 4)
        out = [line(self.ms, 0x280, (0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0)),
               line(self.ms + 2, m59tel.CAN_ID, m59tel.encode(
                   k & 15, dict(adapt_add=self.add, adapt_mul=self.mul)))]
        if self.second:
            fields = {5: KNOCK if self.records else
                      dict(faults=0, fault_i=255, cleared=self.count),
                      6: dict(ready=self.ready)}.get(k & 7, {})
            if k & 7 == 5 and (k >> 3) % self.seldom:       # the adapter lost this fault page
                fields = None
            if fields is not None:
                out.append(line(self.ms + 3, m59tel.CAN_ID2, m59tel.encode2(k & 15, fields)))
        data, self.pending = self.pending + "".join(x + "\r" for x in out).encode(), b""
        return data


def run(port, confirm=True, **over):
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "clear_z1.txt")
        code = ecuclear.session(port, confirm, path, out=out, clock=port.clock, **over)
        second = ecuframe.read_both(path)[2] if os.path.getsize(path) else []
    return code, out.getvalue(), second


class Session(unittest.TestCase):
    def test_the_frame_is_the_key_on_the_images_identifier(self):
        self.assertEqual(ecuclear.SEND, b"t6B88434C524641554C54")
        self.assertEqual(bytes.fromhex(ecuclear.SEND[5:].decode()), m59tel.CLEAR_KEY)
        self.assertEqual(int(ecuclear.SEND[1:4], 16), m59tel.CLEAR_ID)

    def test_nothing_is_sent_without_the_confirmation(self):
        port = Port(records=1)
        code, text, _ = run(port, confirm=False)
        self.assertEqual((code, port.sent), (0, []))
        self.assertIn("before: 1 record: P0327 (VCDS 16711)", text)
        self.assertIn("032 -4.7 % / +2.3 %, readiness 00; 0 /min", text)
        # the byte in words, on a line of its own (readiness.py)
        self.assertIn("\n        readiness 00: all 5 of the ECU's tests have run\n", text)
        self.assertIn("nothing sent (no --confirm)", text)
        self.assertEqual(port.records, 1)

    def test_a_record_is_cleared_and_the_frame_goes_out_once(self):
        port = Port(records=1)
        code, text, second = run(port)
        self.assertEqual(port.sent, [ecuclear.SEND + b"\r"])
        self.assertEqual(code, 0)
        self.assertIn("the adapter: took it", text)
        self.assertIn("after:  the memory empty, 1 cleared over CAN since the "
                      "ignition came on; 032 +0.0 % / +0.0 %, readiness 6D", text)
        self.assertIn("\n        readiness 6D: none of the ECU's 5 tests has run yet (as a write "
                      "or a clearing leaves it); left: the converter's", text)
        self.assertIn("CLEARED: 1 record before, the memory empty now, the count at 1", text)
        # what it heard is a capture the reader reads: the record, then the count
        self.assertEqual([c.count for c in ecuframe.clear_log(second)], [1])
        self.assertEqual([c.records for c in ecuframe.fault_log(second)
                          if c.index is None], [1, 0])

    def test_a_record_the_page_never_showed_is_not_cleared_unread(self):
        """The audit's X05.2: the page counts two and shows the first alone."""
        port = Port(records=1)
        fields = dict(KNOCK, faults=2)
        with mock.patch.dict(KNOCK, fields):
            code, text, _ = run(port)
            self.assertEqual((code, port.sent), (2, []))
            self.assertIn("NOT READ: record 2", text)
            self.assertIn("NOT SENT: record 2 of 2 was not read", text)
            self.assertGreaterEqual(port.clock(), ecuclear.LONGEST_S)       # it listened on
            port = Port(records=1)
            code, text, _ = run(port, unread_too=True)
            self.assertEqual((code, len(port.sent)), (0, 1))

    def test_a_fault_page_that_comes_seldom_is_listened_on_for(self):
        """27/12/2026, at the car on release 14: the default 8 s heard the
        fault page once, and the clearing was refused; --listen 25 --wait 20
        made it. The page once in 6 s here: listened on for, before the
        frame and after it, and cleared."""
        port = Port(records=1, seldom=75)
        code, text, _ = run(port)
        self.assertEqual((code, len(port.sent)), (0, 1), text)
        self.assertIn("CLEARED: 1 record before, the memory empty now", text)
        self.assertGreater(port.clock(), 2 * ecuclear.LISTEN_S)
        port = Port(seldom=75)
        self.assertEqual(run(port)[0], 0)

    def test_an_empty_memory_is_told_cleared_by_the_count_alone(self):
        port = Port(count=3)
        code, text, second = run(port)
        self.assertEqual(code, 0)
        self.assertIn("before: the memory empty, 3 cleared over CAN", text)
        self.assertIn("CLEARED: the memory was empty and is; the count went 3 -> 4", text)
        self.assertEqual([c.count for c in ecuframe.clear_log(second)], [3, 4])

    def test_an_ecu_that_does_not_take_it_is_said_so(self):
        for records in (0, 1):
            port = Port(records=records, takes=False)
            code, text, _ = run(port)
            self.assertEqual((code, len(port.sent)), (1, 1))
            self.assertIn("NOT TAKEN IN: the records and the count stand as before", text)

    def test_never_with_the_engine_turning(self):
        port = Port(records=1, rpm=820.0)
        code, text, _ = run(port)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("NOT SENT: the engine is turning (820 /min)", text)

    def test_never_to_an_image_without_the_second_frame(self):
        port = Port(second=False)
        code, text, _ = run(port)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("NOT SENT: no 0x6B1, nor 0x6B6, on the bus", text)

    def test_no_fault_page_after_it_is_no_answer(self):
        port = Port(records=1, dies=True)
        code, text, _ = run(port)
        self.assertEqual(code, 1)
        self.assertIn("NO ANSWER: no fault page read twice since the frame", text)

    def test_the_adapters_refusal_is_reported(self):
        port = Port(records=1, refuses=True)
        code, text, _ = run(port)
        self.assertEqual(code, 1)
        self.assertIn("the adapter: REFUSED it (BEL)", text)
        self.assertIn("NOT TAKEN IN", text)


class Parts(unittest.TestCase):
    S = dict(frames0=9, frames1=9, speeds=9, rpm=0.0, held={}, add=0.0, mul=0.0, ready=0)

    def s(self, records, count):
        return dict(self.S, records=records, count=count)

    def test_the_verdicts(self):
        v = lambda b, a: ecuclear.verdict(self.s(*b), self.s(*a))[0]  # noqa: E731
        self.assertEqual(v((2, None), (0, 1)), "cleared")
        self.assertEqual(v((0, 0), (0, 1)), "cleared")
        self.assertEqual(v((0, 255), (0, 0)), "cleared")       # the byte wraps
        self.assertEqual(v((0, 1), (0, 1)), "not taken in")
        self.assertEqual(v((2, None), (2, None)), "not taken in")
        self.assertEqual(v((2, None), (None, None)), "no answer")
        self.assertEqual(v((0, 1), (0, 3)), "odd")
        self.assertEqual(v((2, None), (1, None)), "odd")

    def test_what_refuses_the_frame(self):
        r = lambda **kw: ecuclear.refusal(dict(self.s(0, 0), **kw))  # noqa: E731
        self.assertIsNone(r())
        self.assertIn("no 0x6B1", r(frames1=0))
        self.assertIn("no 0x280", r(speeds=0, rpm=None))
        self.assertIn("turning", r(rpm=0.25))
        self.assertIn("not read twice", r(records=None))

    def test_listen_tells_the_adapters_answers_from_frames(self):
        class Fixed:
            def __init__(self):
                self.t, self.data = 0.0, [b"t2808000000000000000003E8\rz\rt6B0", b"8",
                                          b"00000000000000000400\r\x07", b""]

            def read(self, n):
                self.t += 0.01
                return self.data.pop(0) if self.data else b""

        port = Fixed()
        lines, answers = ecuclear.listen(port, 0.1, clock=lambda: port.t)
        self.assertEqual(lines, ["t2808000000000000000003E8", "t6B0800000000000000000400"])
        self.assertEqual(answers, ["z", "BEL"])


if __name__ == "__main__":
    unittest.main()
