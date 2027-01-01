"""firstlook.py: the new frames' check before the first start.

Made-up captures of a `...-tel9` image (`m59bus.encode()`) with every cell
where it stands with the engine stopped, or at an idle. The cells' ranges themselves
were held to real captures put into the new frames when the tool was made
(`99`, `101`, `104`, `116` GO at the idle; ecu/frames.md)."""
import collections
import contextlib
import io
import os
import tempfile
import unittest

import firstlook
import m59bus
import m59tel
import m59tune
from test_ecutune import line, status

RELEASE = 10
REST = {"maf": 40, "plate": 13, "spark": 96, "front": 125, "lambda": 0x8000, "nocount": 1,
        "factor": 128, "spark_all": 96, "rear": 123, "altitude": 115, "intake": 130,
        "supply": 172, "adapt_mul": 128, "rear_term": -2, "idle_reg": 0x8000,
        "idle_learnt": 0x8000, "idle_c5": 38, "evap_state": 36, "ready": 109,
        "heat_front": 20, "heat_rear": 20, "cat_count": 25}
IDLE = {**REST, "maf": 45, "plate": 4, "spark": 80, "front": 120, "lambda": 32000, "nocount": 0,
        "loop": 1, "rough": -300, "knock": 18, "cap": 14000, "spark_all": 79, "supply": 190,
        "idle_set": 80, "idle_reg": 29000, "ready4": 192, "heat_front_on": 27, "evap_state": 110}
IDLE["load"] = round(45 * firstlook.busframes.LOAD_OF_AIR / 800)
FIRED = {1: 128, 2: 128, 3: 138, 4: 134}


def fault_page(k, thrown=0):
    return bytes((m59bus.FAULT_PAGE << 4 | k & 15, 0, 0xFF, 0, thrown, 0, 0, 0))


def capture(seconds=24.0, cells=None, rpm=0.0, pedal=True, release=RELEASE, tune=None,
            four=None, source=None, pages=None, older=False, every=1, start=0.0, turns=True, thrown=0,
            base=0, kind=m59tune.DEFAULT):
    """The lines of `seconds` at 100 passes a second: `start` of them with
    the engine stopped, then at `rpm`."""
    last = m59bus.last_page(release)
    pages = range(last + 1) if pages is None else pages
    record = m59tune.record(tune or [0] * m59tune.CELLS, kind, release, 0, base, False)
    out, turn, ignitions, came = [], 0, 0.0, {}
    for k in range(int(seconds * 100)):
        ms, running = 1000 + 10 * k, rpm and k >= start * 100
        c = dict(IDLE if running else REST, **(cells or {}))
        if running:
            ignitions += rpm / 3000.0
            c["cyl"] = int(ignitions) & 3 if turns else 0
        floor = pedal and not running and 1000 <= k < 1300
        if floor:
            c["plate"] = 210
        q = int((rpm if running else 0) * 4)
        out.append(line(ms, 0x280, (0, 0, q & 0xFF, q >> 8, 0, 221 if floor else 35, 0, 0)))
        out.append(line(ms, 0x1A0, (0, 0x40, 0, 0, 0, 0, 0, 0)))
        if not k % 16:
            s = bytearray(status(release))
            s[2:6] = bytes(four or firstlook.m59img.own_idle(release) or s[2:6])
            s[0] |= source if source is not None else m59tel.SRC_TEMP if four else 0
            s[7] = m59tel.crc8(bytes(s[:7]))
            out.append(line(ms, m59tel.CAN_ID3, s))
        if k % every:
            continue
        if older:
            out.append(line(ms, m59tel.CAN_ID, (k & 15, 0, 0, 0, 0, 0, 0, 0)))
        out.append(line(ms, m59bus.FAST, m59bus.encode(m59bus.FAST, k & 15, c)))
        cylinder = (k & 3) + 1
        if running and "factor" not in (cells or {}):
            c["factor"] = FIRED[cylinder]
        out.append(line(ms, m59bus.CYL, m59bus.encode(m59bus.CYL, k & 15, c)))
        rest, nought = m59bus.due(k & 15)
        if not rest:
            continue
        if not nought:
            turn = turn % last + 1
        page = 0 if nought else turn
        if page not in pages:
            continue
        came[page] = came.get(page, 0) + 1         # a slot after the other, a pair after the other
        turns_ = {"knock_at": c.get("knock_at", 0) & 0xFC | came[page] & 3, "teeth_at": came[page] & 1}
        out.append(line(ms, m59bus.REST, fault_page(k, thrown) if page == m59bus.FAULT_PAGE else
                        m59bus.encode(m59bus.REST, k & 15, {
                            **c, **turns_, "page": page, **{f"tune{i}": record[i] for i in range(14)}})))
    return out


def look(lines, *args, release=RELEASE):
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "a_z1.txt")
        with open(path, "w", encoding="ascii") as f:
            f.write("\n".join(lines) + "\n")
        with contextlib.redirect_stdout(out):
            code = firstlook.main([path, "--release", str(release), *args])
    text = out.getvalue()
    return code, text, [x.split()[1:3] for x in text.splitlines() if x.startswith("  NO ")]


class BeforeTheStart(unittest.TestCase):
    def test_every_field_has_its_rule(self):
        names = {f.name for f in (*m59bus.FAST_FIELDS, *m59bus.CYL_FIELDS)}
        names |= {n for bits in m59bus.HIGH.values() for n, _, _ in bits if n != "page"}
        for page, fields in m59bus.REST_PAGES.items():
            if page != m59bus.FAULT_PAGE and page not in m59bus.TUNE_PAGES:
                names |= {f.name for f in fields if f.kind != "spare"}
        self.assertEqual(names, set(firstlook.CELLS))

    def test_all_in_place(self):
        code, text, wrong = look(capture())
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("GO for the first start", text)
        self.assertIn("as a write or a battery off leaves it", text)
        self.assertIn("the memory empty", text)

    def test_release_11_sends_its_own_four_and_the_scans_place(self):
        """Page 9: the image's own idle bytes, held to its recipe's maps."""
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(11)))
        self.assertEqual(own, {"own1": 131, "own2": 127, "own3": 136, "own4": 134})
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF}
        code, text, wrong = look(capture(cells=good, release=11), release=11)
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("0 to 9 came", text)
        for what, cells in {"own3": {**good, "own3": 138}, "scan": {**good, "scan": 1}}.items():
            code, text, wrong = look(capture(cells=cells, release=11), release=11)
            self.assertEqual((code, [w[0] for w in wrong]), (1, [what]), text)
        # an image to release 10 sends none, and page 9 missing on 11 is no GO
        code, text, wrong = look(capture(cells=good, release=11, pages=range(9)), release=11)
        self.assertNotEqual(code, 0)

    def test_release_12_runs_a_setting_by_itself(self):
        """The one its recipe names and none kept; with `--setting` the one
        kept since the write, a 0 too, and why the last order ended may be
        that request's."""
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(12)))
        after = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": 1}
        for cells, args, no in (
                ({}, (), []), ({"trial_now": 0}, (), ["trial_now"]),
                ({"trial_kept": 0x81}, (), ["trial_kept"]), ({"trial_block": 8}, (), ["trial_block"]),
                ({"trial_block": 16}, (), ["trial_block"]),
                ({"trial_now": 0, "trial_kept": 0x80, "trial_block": 8}, ("--setting", "0"), []),
                ({"trial_now": 0, "trial_kept": 0x80}, ("--setting", "0"), []),
                ({}, ("--setting", "0"), ["trial_kept", "trial_now"]),
                ({"trial_kept": 0x81}, ("--setting", "tooth48"), []),
                ({"trial_kept": 0x81, "trial_block": 16}, ("--setting", "tooth48"), ["trial_block"])):
            code, text, wrong = look(capture(cells={**after, **cells}, release=12), *args, release=12)
            self.assertEqual((code, [w[0] for w in wrong]), (1 if no else 0, no), (cells, args, text))

    def test_release_14_says_the_trims_thrown_windows(self):
        """The empty fault page's fifth byte: the windows the trim threw away
        since the start. None is a GO; one is not, before a first start."""
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(14)))
        self.assertEqual(own, {"own1": 129, "own2": 127, "own3": 138, "own4": 130})
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": 49}
        code, text, wrong = look(capture(cells=good, release=14), release=14)
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("0 thrown away since the start", text)
        code, text, wrong = look(capture(cells=good, release=14, thrown=2), release=14)
        self.assertEqual(code, 1, text)
        self.assertIn("2 thrown away since the start: its sums did not fit their check", text)
        # release 13 has no such byte, and says nothing of it
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(13)))
        code, text, wrong = look(capture(cells={**good, **own}, release=13), release=13)
        self.assertEqual((code, wrong), (0, []), text)
        self.assertNotIn("thrown", text)

    def test_release_19_has_the_teeths_sums_at_nought_before_the_start(self):
        """Page 12's sums are nought from the boot: one that is not, before the first
        start, is no GO -- the RAM they stand in did not answer."""
        self.assertEqual(m59bus.last_page(19), 12)
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(19)))
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": firstlook.m59img.own_setting(19)}
        num, cells = firstlook.m59img.own_tune(19)
        code, text, wrong = look(capture(cells=good, release=19, tune=list(cells), base=num), release=19)
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("0x6B6 page 12", text)
        code, text, wrong = look(capture(cells={**good, "teeth_first": 255}, release=19, tune=list(cells),
                                         base=num), release=19)
        self.assertEqual((code, wrong), (1, [["teeth_first", "255"]]), text)

    def test_release_20_has_no_knock_before_the_start(self):
        """Page 13's ring is nought from the boot, and nothing is decided with the engine still."""
        self.assertEqual(m59bus.last_page(20), 13)
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(20)))
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": firstlook.m59img.own_setting(20)}
        num, cells = firstlook.m59img.own_tune(20)
        code, text, wrong = look(capture(cells=good, release=20, tune=list(cells), base=num), release=20)
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("0x6B6 page 13", text)
        code, text, wrong = look(capture(cells={**good, "heard_n": 3}, release=20, tune=list(cells),
                                         base=num), release=20)
        self.assertEqual((code, wrong), (1, [["heard_n", "3"]]), text)

    def test_release_21_is_looked_at_as_20(self):
        """The dashpot's pace stands at nought before the first start, and off it is NO GO."""
        self.assertEqual(m59bus.last_page(21), 13)
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(21)))
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": firstlook.m59img.own_setting(21)}
        num, cells = firstlook.m59img.own_tune(21)
        code, text, wrong = look(capture(cells=good, release=21, tune=list(cells), base=num), release=21)
        self.assertEqual(code, 0, text)
        paced = list(cells)
        paced[12] = 1
        code, text, wrong = look(capture(cells=good, release=21, tune=paced, base=num), release=21)
        self.assertEqual(code, 1, text)
        self.assertIn("pace +1", text)

    def test_release_19_wants_every_slot_and_both_pairs(self):
        """The audit's A035.5: a page that brings one thing a time has to have brought each."""
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(19)))
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": firstlook.m59img.own_setting(19)}
        num, cells = firstlook.m59img.own_tune(19)
        lines = capture(cells=good, release=19, tune=list(cells), base=num)
        for page, keep in ((0xB, 0xFC), (0xC, 0xFE)):          # the slot, the pair: held at 0 in every frame
            held = [ln[:7] + f"{int(ln[7:9], 16) & keep:02X}" + ln[9:] if ln.startswith(f"t6B68{page:X}") else ln
                    for ln in lines]
            self.assertNotEqual(held, lines)
            code, text, wrong = look(held, release=19)
            self.assertEqual(code, 1, text)
            self.assertIn(f"NO  page {page}", text)

    def test_release_16_sends_the_converters_test_and_its_cylinders_cells_at_nought(self):
        """Page 10 has to come, the count of the converter's test inside the code's bounds;
        a cylinder's own spark off nought before the first start is no GO."""
        self.assertEqual(m59bus.last_page(16), 10)
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(16)))
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": firstlook.m59img.own_setting(16)}
        code, text, wrong = look(capture(cells=good, release=16), release=16)
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("0x6B6 page 10", text)
        code, text, wrong = look(capture(cells={**good, "cat_count": 2600}, release=16), release=16)
        self.assertEqual((code, wrong), (1, [["cat_count", "2600"]]), text)
        code, text, wrong = look(capture(cells=good, release=16, pages=range(10)), release=16)
        self.assertEqual(code, 2, text)                                   # the page did not come: not enough heard
        step = [0] * m59tune.CELLS
        step[m59tune.cell_of("cyl", 4)] = 1
        code, text, wrong = look(capture(cells=good, release=16, tune=step), release=16)
        self.assertEqual(code, 1, text)
        self.assertIn("cyl 4 +1", text)

    def test_release_17_stands_on_its_own_set_before_the_first_start(self):
        """Each cylinder's own spark is the image's default there: the record has to be
        that numbered set, the image's own and no other -- nought is no GO, as a cell
        off nought is on release 16, and so is the same four asked for over CAN."""
        num, cells = firstlook.m59img.own_tune(17)
        self.assertEqual((num, {n: v for n, v in zip(m59tune.cell_names(17), cells) if v}),
                         (1, {"cyl 1": 3, "cyl 2": -2, "cyl 3": -1, "cyl 4": 2}))
        self.assertEqual(firstlook.m59img.own_tune(16), (0, (0,) * m59tune.CELLS))
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(17)))
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": firstlook.m59img.own_setting(17)}
        code, text, wrong = look(capture(cells=good, release=17, tune=list(cells), base=num), release=17)
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("cyl 1 +3", text)
        off = list(cells)
        off[m59tune.cell_of("cyl", 4)] += 1
        for what, kw in (("nought", {}), ("set 0", dict(tune=list(cells))), ("a step off", dict(tune=off, base=num)),
                         ("asked for", dict(tune=list(cells), base=num, kind=m59tune.TEMP)),
                         ("kept", dict(tune=list(cells), base=num, kind=m59tune.KEPT))):
            with self.subTest(what):
                code, text, wrong = look(capture(cells=good, release=17, **kw), release=17)
                self.assertEqual((code, [w[:2] for w in wrong]), (1, [["the", "tuning"]]), text)
                self.assertIn("the image's own is set 1: cyl 1 +3, cyl 2 -2, cyl 3 -1, cyl 4 +2", text)

    def test_release_18_stands_on_its_own_set_and_its_own_idle_air(self):
        """Release 18: cylinder 1 a step back in the image's own set, and the learnt
        idle air's word behind a write the recipe's, 7800 -- four of the ECU's steps
        under nought --, where every image before it leaves 8000."""
        num, cells = firstlook.m59img.own_tune(18)
        self.assertEqual((num, {n: v for n, v in zip(m59tune.cell_names(18), cells) if v}),
                         (1, {"cyl 1": 2, "cyl 2": -2, "cyl 3": -1, "cyl 4": 2}))
        self.assertEqual([firstlook.m59img.own_air(r) for r in (11, 17, 18)], [0x8000, 0x8000, 0x7800])
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(18)))
        good = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": firstlook.m59img.own_setting(18)}
        for word, fresh in ((0x7800, True), (0x8000, False), (0x7600, False)):
            with self.subTest(word=hex(word)):
                code, text, wrong = look(capture(cells={**good, "idle_learnt": word}, release=18,
                                                 tune=list(cells), base=num), release=18)
                self.assertEqual((code, wrong), (0, []), text)
                self.assertEqual("as a write or a battery off leaves it" in text, fresh, text)
        code, text, wrong = look(capture(cells=good, release=18, tune=list(firstlook.m59img.own_tune(17)[1]),
                                         base=num), release=18)
        self.assertEqual((code, [w[:2] for w in wrong]), (1, [["the", "tuning"]]), text)
        self.assertIn("the image's own is set 1: cyl 1 +2, cyl 2 -2, cyl 3 -1, cyl 4 +2", text)

    def test_every_record_of_the_tuning_has_to_be_the_images_own(self):
        """The audit's A029.6: the last record alone agreed with release 18, the 54
        before it carried release 17's cylinder 1, and the look said GO."""
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(18)))
        cells = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "idle_learnt": 0x7800,
                 "trial_now": firstlook.m59img.own_setting(18)}

        def lines(release):
            num, tune = firstlook.m59img.own_tune(release)
            return capture(cells=cells, release=18, tune=list(tune), base=num)
        other, right = lines(17), lines(18)
        self.assertEqual(len(other), len(right))
        last = max(i for i, (a, b) in enumerate(zip(other, right)) if a != b)
        third = len(right) // 3
        for what, mixed, want in (("all right", right, 0), ("the last alone right", other[:last] + right[last:], 1),
                                  ("all of the other", other, 1),
                                  ("the last alone wrong", right[:last - 5] + other[last - 5:], 1),
                                  ("the middle wrong", right[:third] + other[third:2 * third] + right[2 * third:], 1)):
            with self.subTest(what):
                code, text, wrong = look(mixed, release=18)
                self.assertEqual(code, want, text)
                self.assertEqual([w[:2] for w in wrong], [["the", "tuning"]] if want else [], text)
        self.assertIn("54 of 55 records so, from ", look(other[:last] + right[last:], release=18)[1])

    def test_every_status_has_to_name_the_release(self):
        """The audit's A030.3: releases 17 and 18 share the idle's four, so 136 statuses of
        the one with a last one of the other said GO."""
        own = dict(zip(("own1", "own3", "own4", "own2"), firstlook.m59img.own_idle(18)))
        cells = {**own, "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "idle_learnt": 0x7800,
                 "trial_now": firstlook.m59img.own_setting(18)}
        num, tune = firstlook.m59img.own_tune(18)
        lines = capture(cells=cells, release=18, tune=list(tune), base=num)
        spoken = capture(release=17)
        at = [i for i, line in enumerate(lines) if line.startswith("t6B2")]
        self.assertTrue(all(spoken[i].startswith("t6B2") for i in at))
        for what, which, want in (("none", [], 0), ("all but the last", at[:-1], 1), ("the last", at[-1:], 1),
                                  ("one in the middle", at[len(at) // 2:len(at) // 2 + 1], 1), ("all", at, 1)):
            with self.subTest(what):
                mixed = list(lines)
                for i in which:
                    mixed[i] = spoken[i]
                code, text, wrong = look(mixed, release=18)
                self.assertEqual(code, want, text)
                self.assertEqual([w[:2] for w in wrong], [["0x6B2", "release"]] if want else [], text)
                self.assertEqual("statuses of another, the first 17 at " in text, 0 < len(which) < len(at))

    def test_the_first_key_takes_the_images_own_four_alone(self):
        """The audit's A023.1: SAVED holds the trim off though the numbers be
        the image's, and four a step off are not what a write leaves."""
        own = firstlook.m59img.own_idle(14)           # the firing order: 129 / 138 / 130 / 127
        cells = {**dict(zip(("own1", "own3", "own4", "own2"), own)),
                 "scan": m59tel.SCAN_TABLE[0] + 12 & 0xFF, "trial_now": 49}
        moved = (130, 138, 130, 126)
        for four, source, args, code in (
                (own, m59tel.SRC_IMAGE, (), 0), (own, m59tel.SRC_SAVED, (), 1),
                (moved, m59tel.SRC_IMAGE, (), 1), (moved, m59tel.SRC_IMAGE, ("--later",), 0),
                (own, m59tel.SRC_SAVED, ("--later",), 1),
                ((137, 138, 130, 119), m59tel.SRC_IMAGE, ("--later",), 1)):
            got, text, wrong = look(capture(cells=cells, release=14, four=four, source=source), *args, release=14)
            self.assertEqual((got, [w[0] for w in wrong]), (code, ["0x6B2"] if code else []), (four, source, args, text))
        self.assertIn("the recipe's are 1=129, 2=127, 3=138, 4=130",
                      look(capture(cells=cells, release=14, four=moved, source=m59tel.SRC_IMAGE), release=14)[1])

    def test_the_pedal_not_pressed_is_not_a_go(self):
        code, text, wrong = look(capture(pedal=False))
        self.assertEqual((code, wrong), (2, []))
        self.assertIn("NOT ENOUGH HEARD for the first start: plate moves", text)

    def test_what_is_out_of_place(self):
        for what, kw in {
                "maf": dict(cells={"maf": 40 << 8}),            # its bytes turned round
                "lambda": dict(cells={"lambda": 0x0080}),
                "spark_tune": dict(cells={"spark_tune": -1}),
                "altitude": dict(cells={"altitude": 0}),
                "loop": dict(cells={"loop": 1}),
                "rough 1": dict(cells={"rough": 5}),
                "factor 1": dict(cells={"factor": 131}),
                "the tuning": dict(tune=[-1] + [0] * (m59tune.CELLS - 1)),
                "0x6B2 the": dict(four=(130, 138, 134, 128)),
                "0x6B2 release": dict(release=9),
                "older frames": dict(older=True),
                "0x6B6 pages": dict(seconds=64.0, pages=(0, 1, 2, 3, 4, 6, 7, 8)),
                "plate moves": {}}.items():
            with self.subTest(what):
                lines = capture(**kw)
                if what == "plate moves":
                    lines = [shut(x) for x in lines]
                code, text, wrong = look(lines)
                self.assertEqual(code, 1, text)
                self.assertIn(what.split(), [w[:len(what.split())] for w in wrong], text)
                self.assertIn("NO GO for the first start", text)

    def test_a_page_too_seldom_in_the_first_half_minute_is_listened_on_for(self):
        """`143`, 27/12/2026, at 25 s: page 9 four times, and a NO GO that
        was the tool's. Under a minute it is not enough heard."""
        code, text, wrong = look(capture(pages=(0, 1, 2, 3, 4, 6, 7, 8)))
        self.assertEqual((code, wrong), (2, []), text)
        self.assertIn("NOT ENOUGH HEARD for the first start: 0x6B6 pages", text)
        self.assertIn("listen on", text)

    def test_the_positioners_pass_after_a_write_is_not_the_pedal(self):
        """The plate open by itself in the first seconds of the first
        ignition after a write, the pedal at rest (`143`: to 24 deg at 2.2 to
        3.0 s): no NO GO; the same ten seconds later is one."""
        def swept(lines, a, b):
            out = []
            for x in lines:
                if x.startswith("t6B4") and a <= (int(x[-4:], 16) - 1000) / 1000.0 < b:
                    d = bytearray.fromhex(x[5:21])
                    d[3] = 55
                    x = x[:5] + d.hex().upper() + x[21:]
                out.append(x)
            return out
        code, text, wrong = look(swept(capture(), 1.7, 3.0))
        self.assertEqual((code, wrong), (0, []), text)
        code, text, wrong = look(swept(capture(), 6.0, 7.3))
        self.assertEqual(code, 1, text)
        self.assertIn(["plate", "moves"], wrong, text)

    def test_the_first_key_after_a_write_on_the_car(self):
        """`143`, the first capture begun before the first ignition after a
        write, to its start: the look said NO GO twice at the car and both
        were the tool's. At 25 s not enough heard, by a minute and at the
        end GO."""
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test", "fixtures",
                            "143_tel9r14first_z1.txt")
        with open(path, encoding="ascii") as fh:
            lines = fh.read().splitlines()

        def to(seconds):                    # the filtered capture holds some 540 lines a second
            return lines[:1 + 540 * seconds]
        code, text, wrong = look(to(25), release=14)
        self.assertEqual((code, wrong), (2, []), text)
        for seconds in (70, 115):
            code, text, wrong = look(to(seconds), release=14)
            self.assertEqual((code, wrong), (0, []), text)
            self.assertIn("as a write or a battery off leaves it", text)

    def test_half_the_passes(self):
        code, text, wrong = look(capture(every=2))
        self.assertEqual(code, 1, text)

    def lost(self, rest_sent):
        """The adapter missing every third 0x6B5, and 0x6B6 wherever the
        0x6B5 before it came; the ECU sending 0x6B6 on `rest_sent` of eight."""
        out, k, came, due = [], 0, True, 0
        for x in capture(40.0):
            if x.startswith("t6B5"):
                k += 1
                came = k % 3 != 0
                if not came:
                    continue
            if x.startswith("t6B6"):
                due += 1
                if due * 5 % 8 >= rest_sent or came and due % 11:
                    continue
            out.append(x)
        return look(out)

    def test_the_adapter_losing_the_third_frame_is_not_the_ecu(self):
        code, text, no = self.lost(8)
        self.assertEqual((code, no), (0, []), text)

    def test_an_ecu_that_leaves_it_out_is_still_found(self):
        code, _, no = self.lost(2)
        self.assertEqual(code, 1)
        self.assertIn(["0x6B6", "rate"], no)

    def on_one_pass(self, drop, seconds=40.0, counter=3):
        """A capture less the frames of one pass of the sixteen that
        `drop(name, n)` names: the n-th 0x6B4, 0x6B5 or 0x6B6 of that pass."""
        out, k, n = [], -1, collections.Counter()
        for x in capture(seconds):
            k += x.startswith("t280")
            if k & 15 == counter and x[1:4] in ("6B4", "6B5", "6B6"):
                n[x[1:4]] += 1
                if drop(x[1:4], n[x[1:4]]):
                    continue
            out.append(x)
        return look(out)

    def test_the_pass_that_sends_the_status_too_is_held_to_its_own_0x6B4(self):
        """The adapter catching a third of all three frames on one pass: the
        pass behind 0x6B2 (`146`: 0x6B6 at 0.39 of its mean there, 0x6B4 as
        short). Not the ECU's."""
        code, text, no = self.on_one_pass(lambda name, n: n % 3 != 0)
        self.assertEqual((code, no), (0, []), text)

    def test_a_pass_the_ecu_leaves_0x6B6_out_of_is_still_found(self):
        code, text, no = self.on_one_pass(lambda name, n: name == "6B6")
        self.assertEqual((code, no), (2, []), text)
        self.assertIn("on pass 3 of the sixteen", text)
        self.assertIn("listen on", text)
        code, text, no = self.on_one_pass(lambda name, n: name == "6B6", seconds=70.0)
        self.assertEqual(code, 1, text)
        self.assertIn(["0x6B6", "rate"], no)

    def test_release_15s_first_key_on_the_car(self):
        """`146`, 28/12/2026: NO GO at 31 and at 37 s at the car, 0x6B6 "too
        seldom" on the pass behind 0x6B2, and GO at 53 s. Each is a GO."""
        for seconds in (31, 37, 53):
            code, text, wrong = look(head("146_tel9r15drive_z1.txt", seconds), release=15)
            self.assertEqual((code, wrong), (0, []), text)

    def test_too_little(self):
        self.assertEqual(look(capture(seconds=6))[0], 2)
        self.assertEqual(look([line(1000 + 10 * k, 0x280, bytes(8)) for k in range(2000)])[0], 2)


def head(name, seconds):
    """A fixture's lines to `seconds` by the adapter's own clock."""
    out, t, last = [], 0.0, None
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test", "fixtures", name)
    with open(path, encoding="ascii") as fh:
        for x in fh:
            x = x.rstrip("\n")
            if x.startswith("t"):
                ts = int(x[5 + 2 * int(x[4]):9 + 2 * int(x[4])], 16)
                t += 0 if last is None else (ts - last) % 60000 / 1000
                last = ts
                if t > seconds:
                    break
            out.append(x)
    return out


def shut(text):
    """The line with 0x6B4's plate shut, whatever the pedal does."""
    if not text.startswith("t6B4"):
        return text
    d = bytearray.fromhex(text[5:21])
    d[3] = 13
    return text[:5] + d.hex().upper() + text[21:]


class TheFirstIdle(unittest.TestCase):
    def test_all_in_place(self):
        code, text, wrong = look(capture(40, rpm=800, start=5), "--idle")
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("GO for the first drive", text)

    def test_what_is_out_of_place(self):
        for what, kw in {"cyl counts": dict(turns=False), "maf": dict(cells={"maf": 22}),
                         "factor 2": dict(cells={"factor": 134}),
                         "spark_tune": dict(cells={"spark_tune": 1}),
                         "maf to": dict(cells={"load": 6000})}.items():
            with self.subTest(what):
                code, text, wrong = look(capture(40, rpm=800, start=5, **kw), "--idle")
                self.assertEqual(code, 1, text)
                self.assertIn(what.split(), [w[:len(what.split())] for w in wrong], text)

    def test_the_first_start_on_the_car(self):
        """`119`, whole and to its first quarter of a minute of idle: the air
        of `4E`'s own size, and the factors of a cold idle over 1,000 rpm."""
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "test", "fixtures", "119_tel9r10idle1_z1.txt")
        with open(path, encoding="ascii") as fh:
            lines = fh.read().splitlines()
        for part in (lines, lines[:len(lines) * 6 // 10]):
            code, text, no = look(part, "--idle")
            self.assertEqual((code, no), (0, []), text)

    def test_the_controller_off_the_loop_is_a_tests_own(self):
        """The secondary air's test at a first idle ramps the controller to
        +30 % off the loop (`146`); on the loop the same is a NO GO."""
        ramp = [x for x in capture(40, rpm=800, start=5, cells={"lambda": 42000, "loop": 0})]
        calm = capture(40, rpm=800, start=5)
        mixed = [b if len(calm) // 2 <= i < len(calm) * 6 // 10 and b.startswith("t6B4") else a
                 for i, (a, b) in enumerate(zip(calm, ramp))]
        code, text, wrong = look(mixed, "--idle")
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("off the loop", text)
        code, text, wrong = look(capture(40, rpm=800, start=5, cells={"lambda": 42000}), "--idle")
        self.assertEqual(code, 1, text)
        self.assertIn(["lambda"], [w[:1] for w in wrong], text)

    def test_release_15s_first_idle_on_the_car(self):
        """`146`: a hot start, the secondary air's test 15 to 19 s after it,
        and a NO GO at the car that was the tool's."""
        code, text, wrong = look(head("146_tel9r15drive_z1.txt", 130), "--idle", release=15)
        self.assertEqual((code, wrong), (0, []), text)
        self.assertIn("off the loop", text)
        self.assertIn("30.3 %", text)

    def test_no_idle_yet(self):
        self.assertEqual(look(capture(24), "--idle")[0], 2)


if __name__ == "__main__":
    unittest.main()
