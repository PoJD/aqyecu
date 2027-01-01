"""ecutune.py: a request of the tuning over CAN.

No adapter and no car here: the port is a made-up USBtin on a bus whose ECU
sends 0x6B2, 0x6B4, 0x6B5 and 0x6B6 as release 10 does (`m59bus.encode()`)
and takes a request by the rules `ecu/m59tune.py` holds its code to. Its
clock is the port's own: every read is 10 ms of the bus."""
import contextlib
import io
import json
import os
import tempfile
import unittest

import busframes
import canlog
import ecuframe
import ecutune
import m59bus
import m59tel
import m59tune

RELEASE = 10
NAMES = m59tune.cell_names(20)             # (from 21 on the pace and three spare cells: `test_the_pace`)
FULL4000 = NAMES.index("full 4000")
with open(ecutune.RECIPES, encoding="utf-8") as _f:
    SETS = m59tune.sets_of(next(iter(json.load(_f).values()))["sets"], 20)


def status(release):
    """0x6B2, format 6: the image's own four, set B."""
    b = bytes((m59tel.STATUS6, release, 128, 138, 134, 128, 0))
    return b + bytes((m59tel.crc8(b),))


def line(ms, can_id, data):
    return f"t{can_id:03X}{len(data)}{bytes(data).hex().upper()}{ms % 60000:04X}"


class Port:
    def __init__(self, cells=None, kind=m59tune.DEFAULT, rpm=0.0, kmh=0.0, release=RELEASE,
                 new=True, takes=True, corrupt=False, dies=False):
        self.cells = [0] * m59tune.CELLS
        for name, v in (cells or {}).items():
            self.cells[NAMES.index(name)] = v
        self.kind, self.base, self.number, self.refused = kind, 0, 0, False
        self.rpm, self.kmh, self.release = rpm, kmh, release
        self.new, self.takes, self.corrupt, self.dies = new, takes, corrupt, dies
        self.ms, self.k, self.turn = 1000, 0, 0
        self.sent, self.pending = [], b""

    def clock(self):
        return self.ms / 1000.0

    def flush(self):
        pass

    def record(self):
        r = m59tune.record(self.cells, self.kind, self.release, self.number, self.base,
                           self.refused)
        return r[:-1] + bytes((r[-1] ^ 1,)) if self.corrupt else r

    def write(self, data):
        self.sent.append(bytes(data))
        self.pending += b"z\r"
        if self.dies:
            self.new = False
        if not self.takes or not data.startswith(b"t6B88"):
            return
        req = bytes.fromhex(data[5:21].decode())
        if req[0] != m59tune.KEY or m59tel.crc8(req[:7]) != req[7]:
            return
        op, a, b, self.number = req[1], req[2], req[3], req[6]
        step = b - 256 if b > 127 else b
        self.refused = bool(self.kmh > 0.5 or self.rpm > 1200)
        if op == m59tune.OP_CELL:
            least, most = m59tune.limits(a)
            self.refused |= not least <= step <= most or abs(step - self.cells[a]) > 1
            if not self.refused:
                self.cells[a], self.kind = step, m59tune.TEMP
        elif op == m59tune.OP_LOAD and not self.refused:
            self.cells, self.kind, self.base = list(SETS[a]), m59tune.TEMP, a
        elif op == m59tune.OP_KEEP and not self.refused:
            self.kind = m59tune.KEPT

    def read(self, n):
        self.ms += 10
        k, self.k = self.k, self.k + 1
        q, v = int(self.rpm * 4), round(self.kmh / 0.005)
        out = [line(self.ms, 0x280, (0, 0, q & 0xFF, q >> 8, 0, 0, 0, 0)),
               line(self.ms, 0x1A0, (0, 0x40, v & 0xFF, v >> 8, 0, 0, 0, 0))]
        if not k % 16:
            out.append(line(self.ms, m59tel.CAN_ID3, status(self.release)))
        if self.new:
            out.append(line(self.ms, m59bus.FAST, m59bus.encode(m59bus.FAST, k & 15, {})))
            out.append(line(self.ms, m59bus.CYL, m59bus.encode(m59bus.CYL, k & 15, {})))
            rest, nought = m59bus.due(k & 15)
            if rest and not nought:
                self.turn = self.turn % m59bus.LAST_PAGE + 1
                if self.turn != m59bus.FAULT_PAGE:
                    r = self.record()
                    out.append(line(self.ms, m59bus.REST, m59bus.encode(
                        m59bus.REST, k & 15,
                        {"page": self.turn, **{f"tune{i}": r[i] for i in range(14)}})))
        data, self.pending = self.pending + "".join(x + "\r" for x in out).encode(), b""
        return data


def run(port, ask=None, confirm=True, **kw):
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "tune_z1.txt")
        code = ecutune.session(port, ask, confirm, path, out=out, clock=port.clock, **kw)
        frames = canlog.parse_file(path) if os.path.getsize(path) else []
        port.shown = (busframes.tunings(ecuframe.read_both(path, frames)[2], port.release)
                      if frames else [])
    return code, out.getvalue()


class TheRequests(unittest.TestCase):
    def test_a_name_of_another_release_is_not_as_expected(self):
        """The audit's A037.3a: cell 12 is "pace" on release 21 and "fuel 1 high" before it. Asked for
        without --release, 20's fuel was answered AS EXPECTED to "pace=2"."""
        pace = ecutune.parse_cells("pace=2")
        self.assertEqual(list(pace), [m59tune.PACE_CELL])
        code, text = run(Port({"fuel 1 high": 2}, release=20), None, confirm=False, expect=pace)
        self.assertEqual(code, 1)
        self.assertIn("NOT AS EXPECTED: release 20 has no pace", text)
        code, text = run(Port({"fuel 1 high": 2}, release=20), None, confirm=False,
                         expect=ecutune.parse_cells("fuel 1 high=2", 20), release=20)
        self.assertEqual(code, 0, text)
        code, text = run(Port({"fuel 1 high": 2}, release=21), None, confirm=False, expect=pace)
        self.assertEqual(code, 0, text)
        code, text = run(Port(release=20), None, confirm=False, expect={})      # nought names no cell
        self.assertEqual(code, 0, text)

    def test_the_answer_has_to_be_the_same_releases(self):
        """A037.3b: another image's record of the same number and cells read ACCEPTED."""
        class Turned(Port):
            def write(self, data):
                super().write(data)
                self.release = 20
        code, text = run(Turned(release=21), ("cell", m59tune.PACE_CELL, 1), release=21)
        self.assertEqual(code, 1)
        self.assertIn("release 21 was asked and release 20 answers", text)

    def test_a_cell_moves_by_one_step_and_one_frame_goes_out(self):
        port = Port()
        code, text = run(port, ("cell", FULL4000, -1), release=10)
        self.assertEqual((code, len(port.sent)), (0, 1))
        self.assertEqual(port.sent[0], ecutune.frame(m59tune.OP_CELL, 1, FULL4000, -1) + b"\r")
        self.assertIn("before: release 10; the image's own, from set 0: every cell at nought", text)
        self.assertIn("full 4000 +0 -> -1", text)
        self.assertIn("ACCEPTED: for this key cycle, from set 0: full 4000 -1; request 1 last", text)
        self.assertEqual([r["cells"][FULL4000] for _, r in port.shown], [0, -1])

    def test_nothing_is_sent_without_the_confirmation(self):
        port = Port()
        code, text = run(port, ("cell", FULL4000, -1), confirm=False)
        self.assertEqual((code, port.sent), (0, []))
        self.assertIn("nothing sent (no --confirm); with it: t6B88547101FF0000", text)

    def test_two_steps_at_once_are_not_sent(self):
        for stands, step in ((0, -2), (-1, -1), (-2, 0)):
            port = Port({"full 4000": stands})
            code, text = run(port, ("cell", FULL4000, step))
            self.assertEqual((code, port.sent), (2, []))
            self.assertIn("a request moves it by one step", text)
        port = Port({"full 4000": 7})
        code, text = run(port, ("cell", FULL4000, 8))
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("full 4000 goes from -8 to +7", text)
        self.assertIn("NOT SENT: fuel 2 high goes from +0 to +7",
                      run(Port(), ("cell", NAMES.index("fuel 2 high"), -1), release=10)[1])

    def test_the_pace(self):
        """From release 21 the dashpot's pace, 0 to 2, and three cells that act on nothing."""
        port = Port(release=21)
        self.assertEqual(ecutune.parse_cells("pace=1", 21), {12: 1})
        code, text = run(port, ("cell", 12, 1), release=21)
        self.assertEqual((code, port.cells[12]), (0, 1))
        self.assertIn("pace +0 -> +1", text)
        code, text = run(port, ("cell", 12, 2), release=21)
        self.assertEqual((code, port.cells[12], len(port.sent)), (0, 2, 2))
        code, text = run(port, ("cell", 12, 3), release=21)
        self.assertEqual((code, len(port.sent)), (2, 2))
        self.assertIn("pace goes from +0 to +2", text)
        code, text = run(port, ("cell", 15, 1), release=21)
        self.assertEqual((code, len(port.sent)), (2, 2))
        self.assertIn("spare 2 acts on nothing in release 21", text)

    def test_a_numbered_set_and_back_to_nought(self):
        port = Port()
        code, text = run(port, ("load", 1))
        self.assertEqual((code, port.cells), (0, list(SETS[1])))
        self.assertIn("from set 1: fuel 1 part +1, fuel 1 high +4, fuel 2 part +2", text)
        code, text = run(port, ("load", 0))
        self.assertEqual((code, port.cells, port.number), (0, [0] * m59tune.CELLS, 2))
        code, text = run(port, ("load", 2))
        self.assertEqual((code, len(port.sent)), (2, 2))
        self.assertIn("release 10 has the sets 0 to 1", text)

    def test_a_keep_needs_to_be_meant(self):
        port = Port({"full 4000": -1}, kind=m59tune.TEMP)
        code, text = run(port, ("keep",))
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("needs --persistent", text)
        code, text = run(port, ("keep",), persistent=True)
        self.assertEqual((code, port.kind), (0, m59tune.KEPT))
        self.assertIn("ACCEPTED: kept over the key, from set 0: full 4000 -1", text)

    def test_the_engine_running_the_car_standing_at_the_idle(self):
        port = Port(rpm=800.0)
        code, text = run(port, ("cell", FULL4000, 1))
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("NOT SENT: the engine is running (800 /min): that needs --running", text)
        self.assertEqual(run(port, ("cell", FULL4000, 1), running=True)[0], 0)
        for odd, why in ((dict(rpm=1500.0), "the engine is not at the idle"),
                         (dict(rpm=800.0, kmh=20.0), "the car is moving (20.0 km/h)")):
            port = Port(**odd)
            code, text = run(port, ("cell", FULL4000, 1), running=True)
            self.assertEqual((code, port.sent), (2, []))
            self.assertIn(why, text)

    def test_never_to_another_image(self):
        port = Port(release=11)
        code, text = run(port, ("cell", FULL4000, 1), release=10)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("0x6B2 names release 11, not 10", text)
        port = Port(new=False)
        code, text = run(port, ("cell", FULL4000, 1))
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("no 0x6B6 on the bus", text)
        port = Port(corrupt=True)
        code, text = run(port, ("cell", FULL4000, 1))
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("the tuning's record is not whole", text)

    def test_what_the_ecu_made_of_it_is_said_as_it_is(self):
        code, text = run(Port(takes=False), ("cell", FULL4000, 1))
        self.assertEqual(code, 1)
        self.assertIn("NOT TAKEN IN", text)
        code, text = run(Port(dies=True), ("cell", FULL4000, 1))
        self.assertEqual(code, 1)
        self.assertIn("NO ANSWER", text)
        before = dict(release=10, records=[(0, m59tune.read(m59tune.record(release=10), 10))])
        after = dict(release=10, alike=3, records=[(1, m59tune.read(
            m59tune.record(release=10, number=1, refused=True), 10))])
        self.assertEqual(ecutune.verdict(before, after, m59tune.OP_CELL, 1, None)[0], "refused")
        self.assertEqual(ecutune.verdict(before, after, m59tune.OP_CELL, 2, None)[0], "odd")

    def test_listening_with_what_should_stand(self):
        port = Port({"full 4000": -1, "fuel 1 part": 2})
        want = ecutune.parse_cells("full 4000=-1, fuel 1  part = 2")
        self.assertEqual(run(port, confirm=False, expect=want)[0], 0)
        self.assertEqual(run(port, confirm=False, expect={})[0], 1)
        self.assertEqual(run(Port(), confirm=False, expect=ecutune.parse_cells("nought"))[0], 0)
        self.assertEqual(port.sent, [])


    def test_the_images_own_set_is_its_recipes_default(self):
        """Release 17 begins on set 1, each cylinder's own spark; to release 16 on nought."""
        names = m59tune.cell_names(17)
        self.assertEqual({names[i]: v for i, v in ecutune.own_cells(17).items()},
                         {"cyl 1": 3, "cyl 2": -2, "cyl 3": -1, "cyl 4": 2})
        self.assertEqual(ecutune.own_cells(16), {})
        self.assertIsNone(ecutune.own_cells(99))
        self.assertEqual(len(ecutune.numbered_sets(17)), 2)
    def test_a_cylinders_own_spark_is_release_16s_cell(self):
        """The cell between a cylinder's two of fuel: `cyl C` from release 16, `fuel C low`
        before it -- a name the image heard calls otherwise is not sent."""
        cyl3 = m59tune.cell_of("cyl", 3)
        self.assertEqual(ecutune.parse_cells("cyl 3=1", 16), {cyl3: 1})
        self.assertEqual(ecutune.parse_cells("fuel 3 low=1", 15), {cyl3: 1})
        for text, release in (("cyl 3=1", 15), ("fuel 3 low=1", 16), ("fuel 3 low=1", None)):
            with self.assertRaises(ValueError):
                ecutune.parse_cells(text, release)
        port = Port(release=16)
        code, text = run(port, ("cell", cyl3, 1), release=16)
        self.assertEqual((code, len(port.sent)), (0, 1))
        self.assertIn("cyl 3 +0 -> +1", text)
        self.assertIn("ACCEPTED: for this key cycle, from set 0: cyl 3 +1; request 1 last", text)
        port = Port(release=16)
        code, text = run(port, ("cell", cyl3, -8), release=16)      # a step of the spark's, not the fuel's
        self.assertIn("a request moves it by one step", text)
        port = Port(release=15)
        code, text = run(port, ("cell", cyl3, 1), confirm=False)    # named as the code stands, heard older
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("NOT SENT: on release 15 that cell is fuel 3 low", text)
        port = Port(release=15)
        code, text = run(port, ("cell", cyl3, 1), release=15)
        self.assertIn("fuel 3 low +0 -> +1", text)

    def test_a_name_that_is_no_cell_is_refused_at_the_line(self):
        for argv in (["--cell", "full 4100=1"], ["--cell", "full 4000=1, full 5000=1"],
                     ["--cell", "full 4000"], ["--confirm"], ["--load", "1", "--keep"],
                     ["--load", "1", "--confirm"]):                  # for which image?
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                ecutune.main(argv)


if __name__ == "__main__":
    unittest.main()
