"""ecutry.py: the idle's settings asked for over CAN.

No adapter and no car: `test_ecutune.py`'s made-up USBtin, its ECU given
release 12's settings by the rule `ecu/m59try.py` holds its code to
(`Order`), a pass at a read."""
import contextlib
import functools
import io
import os
import tempfile
import unittest
from unittest import mock

import ecutry
import ecutune
import m59bus
import m59img
import m59tel
import m59try
import m59tune
from test_ecutune import NAMES, line, status  # noqa: F401
from test_ecutune import Port as TunePort

RELEASE = 12
OWN = m59img.own_setting(RELEASE)              # tooth48, in force with none kept


class Port(TunePort):
    """Release 12 on the bus: the four bytes of the idle's setting beside
    the tuning's record."""

    def __init__(self, kept=None, own=OWN, shows=True, **kw):
        super().__init__(**{"release": RELEASE, **kw})
        self.shows = shows
        self.order = m59try.Order(self.release, (0, 0) if kept is None else m59try.pair(kept, self.release), own)

    def write(self, data):
        req = bytes.fromhex(data[5:21].decode()) if data.startswith(b"t6B88") else bytes(8)
        if req[1] not in (m59try.OP_TRY, m59try.OP_STAND, m59try.OP_RESTORE) or not self.takes:
            return super().write(data)
        self.sent.append(bytes(data))
        self.pending += b"z\r"
        self.new = not self.dies
        assert req[0] == m59tune.KEY and m59tel.crc8(req[:7]) == req[7]
        self.number = req[6]
        self.refused = bool(self.kmh > 0.5 or self.rpm > 1200)
        if not self.refused:
            self.refused = not self.order.request(*req[1:6], idle=bool(self.rpm))

    def read(self, n):
        self.order.step()
        out = super().read(n)
        now, block, left, kept = self.order.shown() if self.shows else (0, 0, 0, 0)
        got = []
        for ln in out.decode().split("\r"):
            d = bytes.fromhex(ln[5:21]) if ln.startswith("t6B68") else b"\xFF"
            if d[0] >> 4 == 2:
                ln = ln[:19] + f"{kept:02X}" + ln[21:]
            elif d[0] >> 4 == 5:
                ln = ln[:19] + f"{left:02X}" + ln[21:]
            elif d[0] >> 4 == m59bus.OWN_PAGE:
                ln = ln[:17] + f"{now:02X}{block:02X}" + ln[21:]
            got.append(ln)
        return "\r".join(got).encode()


class Sparse(Port):
    """The bus as the adapter caught it with the engine stopped (`133`): of
    0x6B6's frames one in `keep`, so a page comes round every second or two;
    and the ECU takes a request in `late` s behind the frame."""

    def __init__(self, keep=13, late=2.0, **kw):
        super().__init__(**kw)
        self.keep, self.seen, self.late, self.due = keep, 0, late, None

    def write(self, data):
        if data.startswith(b"t6B88"):
            self.sent.append(bytes(data))
            self.pending += b"z\r"
            self.due = (self.ms + 1000 * self.late, bytes(data))
        else:
            super().write(data)

    def read(self, n):
        if self.due and self.ms >= self.due[0]:
            sent, (_, data), self.due = len(self.sent), self.due, None
            super().write(data)
            del self.sent[sent:]
            self.pending = self.pending.replace(b"z\r", b"", 1)
        got = []
        for ln in super().read(n).decode().split("\r"):
            if ln.startswith("t6B68"):
                self.seen += 1
                if self.seen % self.keep:
                    continue
            got.append(ln)
        return "\r".join(got).encode()


class NoPageTwoYet(Port):
    """The first seconds of a listening in which the adapter catches no page
    2 of 0x6B6, the page that says what is kept (26/12/2026, 21:03:30)."""

    def __init__(self, deaf_s=10.0, **kw):
        super().__init__(**kw)
        self.deaf_ms = self.ms + 1000 * deaf_s

    def read(self, n):
        return "\r".join(ln for ln in super().read(n).decode().split("\r")
                         if not (self.ms < self.deaf_ms and ln.startswith("t6B68")
                                 and int(ln[5], 16) == 2)).encode()


def args(*argv):
    """`ask_of()` of a command line."""
    pair = list(argv[1:3]) if argv[0] == "--try" else None
    ns = type("A", (), dict(stop=argv[0] == "--stop", stand=argv[1] if argv[0] == "--stand" else None,
                            restore=argv[0] == "--restore",
                            pair=pair, block=float(argv[3]) if len(argv) > 3 else ecutry.BLOCK_S,
                            blocks=int(argv[4]) if len(argv) > 4 else 64))
    return ecutry.ask_of(ns)


def run(port, ask=None, confirm=True, **kw):
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "try_z1.txt")
        code = ecutry.session(port, ask, confirm, path, out=out, clock=port.clock, **kw)
    return code, out.getvalue()


class TheRequests(unittest.TestCase):
    def test_an_order_is_asked_for_and_runs(self):
        port = Port(rpm=800.0)
        code, text = run(port, args("--try", "0", "tooth48", "5", "4"), running=True, release=12)
        self.assertEqual((code, len(port.sent)), (0, 1), text)
        self.assertEqual(port.sent[0], ecutune.frame(m59try.OP_TRY, 1, 0, 1, 2, 4) + b"\r")
        self.assertIn("setting tooth48; kept nothing, the image's own; no order since the key", text)
        self.assertIn("A 0 against B tooth48, 4 blocks of 5.1 s, 0.3 min", text)
        self.assertIn("ACCEPTED: an order runs: block 1, setting tooth48", text)

    def test_the_answer_is_waited_for_where_the_pages_come_seldom(self):
        """25/12/2026, the engine stopped: `--stand 0` said NO ANSWER of a
        request the ECU had taken -- 8 s behind the frame did not hold two
        readings alike of each page. The tool listens on until the answer
        is in, and no longer."""
        with mock.patch.object(ecutune, "LONGEST_S", 0.0):     # as it was: 8 s and no more
            code, text = run(Sparse(), args("--stand", "0"), persistent=True, release=12, listen_s=20.0)
        self.assertEqual(code, 1, text)
        self.assertIn("NO ANSWER", text)
        port = Sparse()
        code, text = run(port, args("--stand", "0"), persistent=True, release=12)
        self.assertEqual((code, len(port.sent)), (0, 1), text)
        self.assertIn("ACCEPTED: setting 0; kept 0", text)
        self.assertRegex(text, r"\(listened \d+ s for it\)")
        self.assertLess(port.ms / 1000.0, 2 * ecutune.LONGEST_S, text)
        # an answer in the first seconds is not waited behind
        port = Port()
        code, text = run(port, args("--stand", "0"), persistent=True, release=12)
        self.assertEqual(code, 0, text)
        self.assertNotIn("listened", text)
        self.assertLess(port.ms / 1000.0, 1 + 2 * ecutry.ecuclear.LISTEN_S + 0.5, text)
        # and an ECU gone silent is given up on: the longest listening, no more
        port = Sparse(dies=True)
        code, text = run(port, args("--stand", "0"), persistent=True, release=12)
        self.assertEqual(code, 1, text)
        self.assertIn("NO ANSWER", text)
        self.assertLess(port.ms / 1000.0, 1 + 2 * ecutune.LONGEST_S + 1, text)

    def test_nothing_is_sent_without_the_confirmation(self):
        port = Port(rpm=800.0)
        code, text = run(port, args("--try", "0", "tooth48"), confirm=False, running=True)
        self.assertEqual((code, port.sent), (0, []))
        self.assertIn("nothing sent (no --confirm); with it: t6B88547400010940", text)
        self.assertIn("64 blocks of 23.0 s, 24.6 min", text)
        port = Port(rpm=800.0)
        port.order.request(m59try.OP_TRY, 0, 1, 9, 64)
        for ask, kw in ((args("--stop"), {}), (args("--try", "1", "9"), {}), (None, {}),
                        (args("--stand", "1"), dict(persistent=True)),
                        (args("--stand", "0"), dict(persistent=True)), (None, dict(expect=OWN))):
            code, text = run(port, ask, confirm=False, running=True, release=12, **kw)
            self.assertEqual(port.sent, [], text)
            self.assertEqual("nothing sent (no --confirm)" in text, ask is not None, text)
        self.assertTrue(port.order.runs)

    def test_an_order_needs_the_engine_at_the_idle_and_the_word_for_it(self):
        ask = args("--try", "0", "1")
        for port, kw, why in ((Port(), {}, "the engine is not running"),
                              (Port(rpm=800.0), {}, "that needs --running"),
                              (Port(rpm=1500.0), dict(running=True), "not at the idle"),
                              (Port(rpm=800.0, kmh=5.0), dict(running=True), "the car is moving")):
            code, text = run(port, ask, **kw)
            self.assertEqual((code, port.sent), (2, []), text)
            self.assertIn(why, text)

    def test_stopping_what_runs(self):
        port = Port(rpm=800.0)
        code, text = run(port, args("--stop"), running=True)
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("no order runs", text)
        self.assertEqual(run(port, args("--try", "0", "5"), running=True)[0], 0)
        code, text = run(port, args("--stop"), running=True)
        self.assertEqual(code, 0, text)
        self.assertIn("ACCEPTED: setting tooth48; kept nothing, the image's own; stopped on request", text)
        # no order, and yet not the image's own: said so
        port = Port(own=0, rpm=800.0)
        self.assertEqual(run(port, args("--try", "0", "5"), running=True)[0], 0)
        code, text = run(port, args("--stop"), running=True)
        self.assertEqual(code, 1, text)
        self.assertIn("ODD", text)

    def test_one_setting_kept_needs_to_be_meant(self):
        port = Port()
        code, text = run(port, args("--stand", "tooth48"))
        self.assertEqual((code, port.sent), (2, []))
        self.assertIn("needs --persistent", text)
        code, text = run(port, args("--stand", "tooth48"), persistent=True)
        self.assertEqual((code, port.order.kept), (0, m59try.pair(1, RELEASE)), text)
        self.assertIn("ACCEPTED: setting tooth48; kept tooth48", text)
        code, text = run(port, args("--stand", "0"), persistent=True)
        self.assertEqual((code, port.order.kept), (0, m59try.pair(0, RELEASE)))
        self.assertIn("ACCEPTED: setting 0; kept 0; stopped on request", text)

    def test_a_nought_kept_stands_against_the_images_own(self):
        """And an order over it falls back to the nought, not to the image's."""
        self.assertEqual(OWN, 1)
        port = Port(rpm=800.0)
        self.assertEqual(run(port, args("--stand", "0"), running=True, persistent=True)[0], 0)
        self.assertEqual(run(port, args("--try", "0", "tooth48"), running=True)[0], 0)
        code, text = run(port, args("--stop"), running=True)
        self.assertEqual(code, 0, text)
        self.assertIn("ACCEPTED: setting 0; kept 0; stopped on request", text)

    def test_never_to_another_image(self):
        ask = args("--stand", "0")
        for port, kw, why in ((Port(release=13), dict(release=12), "names release 13, not 12"),
                              (Port(release=11), {}, "release 11 has no settings of the idle"),
                              (Port(new=False), {}, "no 0x6B6 on the bus"),
                              (Port(corrupt=True), {}, "the tuning's record is not whole")):
            code, text = run(port, ask, persistent=True, **kw)
            self.assertEqual((code, port.sent), (2, []), text)
            self.assertIn(why, text)

    def test_the_probes_threshold_only_to_an_image_that_has_it(self):
        """`rich500` and `rich550` are settings from release 13 on: to
        release 12, whose code would refuse them, nothing is sent."""
        self.assertEqual((m59try.parse("tooth48+early30+rich500"), m59try.parse("tooth48+early30+rich550")),
                         (113, 117))
        for ask in (args("--stand", "tooth48+rich500"), args("--try", "tooth48", "tooth48+rich550")):
            port = Port(rpm=800.0)
            code, text = run(port, ask, running=True, persistent=True)
            self.assertEqual((code, port.sent), (2, []), text)
            self.assertIn("release 12 has no tooth48+rich5", text)
            self.assertIn("a setting from release 13 on", text)
        # release 13 is asked, and takes it: an order of the image's own against 550 mV
        own = m59try.parse("tooth48+early30")
        port = Port(rpm=800.0, release=13, own=own)
        code, text = run(port, args("--try", "tooth48+early30", "tooth48+early30+rich550"),
                         running=True, release=13)
        self.assertEqual((code, len(port.sent)), (0, 1), text)
        self.assertIn("tooth48+early30+rich550", text)
        port = Port(rpm=800.0, release=13, own=own)
        code, text = run(port, args("--stand", "tooth48+early30+rich500"), running=True, persistent=True,
                         release=13)
        self.assertEqual((code, port.order.kept), (0, m59try.pair(113, 13)), text)

    def test_a_restore_is_the_images_own_whatever_it_is(self):
        """From release 13: the kept setting dropped, no setting named. An
        image before it is not asked -- its own is asked for by name."""
        own = m59try.parse("tooth48+early30")
        self.assertEqual(args("--restore")[:2], (m59try.OP_RESTORE, (0, 0, 0, 0)))
        for kept, rpm in ((0, 0.0), (1, 0.0), (0, 800.0), (117, 800.0), (None, 0.0)):
            port = Port(release=13, own=own, kept=kept, rpm=rpm)
            code, text = run(port, args("--restore"), running=bool(rpm), release=13)
            self.assertEqual((code, port.sent), (2, []), text)
            self.assertIn("needs --persistent", text)
            code, text = run(port, args("--restore"), running=bool(rpm), persistent=True, release=13)
            self.assertEqual((code, len(port.sent), port.order.kept), (0, 1, (0, 0)), text)
            self.assertEqual(bytes.fromhex(port.sent[0][5:21].decode())[:6],
                             bytes((m59tune.KEY, m59try.OP_RESTORE, 0, 0, 0, 0)))
            self.assertIn("ACCEPTED: setting tooth48+early30; kept nothing, the image's own", text)
        # in an order: it ends, and the image's own stands
        port = Port(release=13, own=own, kept=0, rpm=800.0)
        self.assertEqual(run(port, args("--try", "0", "tooth48"), running=True, release=13)[0], 0)
        code, text = run(port, args("--restore"), running=True, persistent=True, release=13)
        self.assertEqual((code, port.order.runs, port.order.now), (0, False, own), text)
        # release 12 has none: nothing sent, and its own named
        port = Port()
        code, text = run(port, args("--restore"), persistent=True, release=12)
        self.assertEqual((code, port.sent), (2, []), text)
        self.assertIn("release 12 has no RESTORE (release 13 on)", text)
        self.assertIn("--stand tooth48", text)
        # the car moving: refused by the ECU, and said so
        port = Port(release=13, own=own, kept=0, rpm=800.0, kmh=3.0)
        code, text = run(port, args("--restore"), running=True, persistent=True, release=13)
        self.assertNotEqual(code, 0, text)
        self.assertEqual(port.order.kept, m59try.pair(0, 13))

    def test_what_is_kept_is_not_said_before_it_is_heard(self):
        """26/12/2026, before release 13's first start: the line before a
        RESTORE said "kept nothing" of a kept `tooth48`. The listening had
        ended on two page 9 alike, before any page 2 -- the one that carries
        the kept setting -- was in, and none heard read as none kept. The
        tool listens on until one is."""
        own = m59try.parse("tooth48+early30")
        for deaf_s in (0.0, ecutry.ecuclear.LISTEN_S + 2):
            port = NoPageTwoYet(deaf_s=deaf_s, release=13, own=own, kept=1)
            code, text = run(port, args("--restore"), persistent=True, release=13)
            self.assertEqual((code, len(port.sent)), (0, 1), text)
            self.assertIn("setting tooth48; kept tooth48", text.split("sent ")[0], text)
            self.assertNotIn("kept nothing", text.split("sent ")[0], text)
            self.assertIn("ACCEPTED: setting tooth48+early30; kept nothing, the image's own", text)
        # the readings themselves: none before the first page 2 where the kept one is asked for
        import busframes
        import ecuframe
        port = NoPageTwoYet(deaf_s=1.5, release=13, own=own, kept=1)
        self.assertIsNone(ecutry.standing(dict(trials=[])))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "try_z1.txt")
            ecutune.heard(port, path, 3.0, port.clock, lambda s: False)
            second = ecuframe.read_both(path)[2]
        every, known = busframes.trials(second), busframes.trials(second, heard=True)
        self.assertLess(len(known), len(every))
        self.assertIsNone(every[0][1]["kept"])
        self.assertEqual({r["kept"] for _, r in known}, {1})

    def test_what_the_ecu_made_of_it_is_said_as_it_is(self):
        ask = args("--stand", "early10")
        for port, why in ((Port(takes=False), "NOT TAKEN IN"), (Port(dies=True), "NO ANSWER"),
                          (Port(shows=False), "ODD")):
            code, text = run(port, ask, persistent=True)
            self.assertEqual((code, len(port.sent)), (1, 1), text)
            self.assertIn(why, text)

        class Moves(Port):
            def write(self, data):
                self.kmh = 5.0
                super().write(data)
        code, text = run(Moves(rpm=800.0), args("--try", "0", "1"), running=True)
        self.assertEqual(code, 1)
        self.assertIn("REFUSED", text)

    def test_listening_with_what_should_stand(self):
        self.assertEqual(run(Port(), confirm=False, expect=OWN)[0], 0)
        self.assertEqual(run(Port(), confirm=False, expect=0)[0], 1)
        self.assertEqual(run(Port(kept=0), confirm=False, expect=0)[0], 0)
        self.assertEqual(run(Port(kept=2), confirm=False, expect=2)[0], 0)
        self.assertEqual(run(Port(kept=2), confirm=False, expect=OWN)[0], 1)
        self.assertEqual(run(Port(release=11), confirm=False, expect=0)[0], 1)

    def test_what_is_kept_is_held_too_where_it_is_asked(self):
        """The audit's A022.2: the image's own setting in force, with nothing
        kept and with a copy of it kept, both read AS EXPECTED."""
        own = m59try.parse("tooth48+early30")
        new = dict(release=13, own=own)
        for kept, asked, code, said in (
                (None, ecutry.ANY, 0, "AS EXPECTED\n"),
                (own, ecutry.ANY, 0, "AS EXPECTED -- and tooth48+early30 is kept"),
                (None, None, 0, "AS EXPECTED\n"),
                (own, None, 1, "NOT AS EXPECTED: kept tooth48+early30, not nothing"),
                (own, own, 0, "AS EXPECTED\n"),
                (None, own, 1, "NOT AS EXPECTED: kept nothing, the image's own, not tooth48+early30")):
            got, text = run(Port(kept=kept, **new), confirm=False, expect=own, kept=asked, release=13)
            self.assertEqual(got, code, text)
            self.assertIn(said, text)
        # another setting in force is not as expected whatever is kept, another image's neither
        self.assertEqual(run(Port(kept=1, **new), confirm=False, expect=own, kept=None)[0], 1)
        self.assertEqual(run(Port(**new), confirm=False, expect=own, kept=None, release=12)[0], 1)
        # an order running is not, and what is kept is not said before a page 2 is heard
        port = Port(rpm=800.0, **new)
        run(port, args("--try", "tooth48", "tooth48+early30"), running=True, release=13)
        self.assertEqual(run(port, confirm=False, expect=own, kept=None, release=13)[0], 1)
        deaf = NoPageTwoYet(deaf_s=ecutry.ecuclear.LISTEN_S + 2, kept=own, **new)
        code, text = run(deaf, confirm=False, expect=own, kept=None, release=13)
        self.assertEqual(code, 1, text)
        self.assertIn("NOT AS EXPECTED: kept tooth48+early30", text)
        self.assertNotIn("kept nothing", text)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            ecutry.main(["--kept", "none"])

    def test_what_is_no_setting_is_refused_at_the_line(self):
        for argv in (["--try", "0", "tooth50"], ["--try", "0", "128"], ["--stand", "early7"],
                     ["--stand", "rich600"], ["--try", "0", "half+rich500"],
                     ["--try", "0", "1", "--blocks", "7"], ["--try", "0", "1", "--blocks", "66"],
                     ["--try", "0", "1", "--block", "700"], ["--try", "0", "1", "--block", "0"],
                     ["--try", "0", "1", "--block", "-23"], ["--try", "0", "1", "--block", "nan"],
                     ["--try", "0", "1", "--blocks", "0"], ["--try", "0", "1", "--blocks", "-2"],
                     ["--try", "0"], ["--stand", "-1"], ["--stand", "256"], ["--confirm"],
                     ["--stop", "--stand", "0"], ["--try", "0", "1", "--stop"],
                     ["--expect", "0", "--confirm"], ["--stand", "0", "--confirm", "--persistent"]):   # for which image?
            with self.assertRaises(SystemExit) as got, contextlib.redirect_stderr(io.StringIO()):
                ecutry.main(argv)
            self.assertEqual(got.exception.code, 2, argv)      # (the line's own error, no port tried)

    def test_the_adapter_only_listens_without_the_confirmation(self):
        def line(*argv):
            port = Port(rpm=800.0)
            wire = mock.MagicMock()
            wire.serial.Serial.return_value.__enter__.return_value = port
            port.reset_input_buffer = lambda: None
            commands = []
            wire.command = lambda ser, cmd: commands.append(cmd)
            with mock.patch.object(ecutune, "usbtin_capture", wire), \
                    mock.patch.object(ecutune.time, "sleep"), \
                    mock.patch.object(ecutry, "session", functools.partial(
                        ecutry.session, clock=port.clock, out=io.StringIO())), \
                    contextlib.redirect_stdout(io.StringIO()) as said:
                code = ecutry.main([*argv, "--port", "COM9"])
            return code, commands, [w for w in port.sent if w != b"C\r"], said.getvalue()
        for argv in ([], ["--expect", "0"], ["--try", "0", "1", "--running"], ["--stop"],
                     ["--stand", "1", "--persistent"]):
            _, commands, sent, said = line(*argv)
            self.assertEqual((commands[-1], sent), (b"L", []), argv)
            self.assertNotIn(b"O", commands)
            self.assertIn("LISTEN ONLY", said)
        code, commands, sent, said = line("--try", "0", "1", "--running", "--confirm", "--release", "12")
        self.assertEqual((code, commands[-1], len(sent)), (0, b"O", 1), said)
        self.assertEqual(sent[0], ecutune.frame(m59try.OP_TRY, 1, 0, 1, 9, 64) + b"\r")

    def test_a_setting_by_its_number_or_its_words(self):
        for s in range(m59try.MOST):
            self.assertEqual(ecutry.setting(str(s)), s)
            self.assertEqual(ecutry.setting(m59try.words(s)), s)


if __name__ == "__main__":
    unittest.main()
