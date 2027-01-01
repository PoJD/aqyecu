#!/usr/bin/env python3
"""The spark and the fuel tuned over CAN (m59tune.py; README.md, *The
correction, its cells and its limits*): the desk's checks as tests, the rules in Python. No ECU image."""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m59bus         # noqa: E402
import m59img         # noqa: E402
import m59tel as t    # noqa: E402
import m59tune as u   # noqa: E402


class TheCode(unittest.TestCase):
    def test_every_check(self):
        for what, ok in u.checks():
            self.assertTrue(ok, what)


class TheFoldBetweenTheCells(unittest.TestCase):
    """A correction folded into the main spark map (the audit's A034.3): at every cell of the map the spark is what
    the correction beside the map gave; between cells it stands a step off at some inputs, either way, never two."""

    def setUp(self):
        import random
        import sparkmap
        rnd = random.Random(19)
        # a map as the car's is: later with the load, a few steps apart cell to cell
        self.rows = [[70 - j * 2 + rnd.randint(-2, 2) + (i % 3) for j in range(len(sparkmap.LOAD))]
                     for i in range(len(sparkmap.RPM))]
        names = u.cell_names(18)
        self.cells = [0] * len(names)
        for k, v in (("full 4000", -2), ("full 4600", -1), ("full 5000", -1)):      # release 19's fold
            self.cells[names.index(k)] = v
        folded = u.fold_spark(self.rows, self.rows, self.cells)
        self.new = [list(r) for r in self.rows]
        for rpm, row in folded.items():
            for load, (_, now) in row.items():
                self.new[sparkmap.RPM.index(int(rpm))][sparkmap.LOAD.index(int(load))] = now

    def test_at_the_maps_own_cells_nothing_differs(self):
        self.assertEqual(u.fold_between(self.rows, self.new, self.cells), {0: 256})

    def test_between_them_a_step_either_way_and_never_two(self):
        got = u.fold_between(self.rows, self.new, self.cells, range(3000, 6201, 40), range(110, 151))
        self.assertEqual(sum(got.values()), 81 * 41)
        self.assertTrue(set(got) <= {-1, 0, 1}, got)
        self.assertTrue(got.get(-1) and got.get(1), got)       # both are met: it is no bias one way
        self.assertGreater(got[0], 0.8 * 81 * 41)

    def test_no_correction_folds_to_no_difference_anywhere(self):
        nought = [0] * len(self.cells)
        self.assertEqual(u.fold_spark(self.rows, self.rows, nought), {})
        self.assertEqual(u.fold_between(self.rows, self.rows, nought, range(3000, 6201, 40), range(110, 151)),
                         {0: 81 * 41})


class TheCheckBeforeTheStart(unittest.TestCase):
    """Every request the ECU takes, in the order of docs/engine-health/plan.md's
    check before the first start, run on the code: the answers it is held to."""

    def test_the_requests_in_order(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tune_recipes.json")
        with open(path, encoding="utf-8") as f:
            sets = u.sets_of(next(iter(json.load(f).values()))["sets"], 20)
        set_a, saved = (128, 136, 134, 130), (128, 136, 134, 128)    # the firing order
        with t.tel9():
            d = u.Desk(sets)
            own = t.status6(d.ecu.burst() and d.ecu.status())["four"]

            def four(op, values, number):
                d.ecu.request(t.request6(op, values, number))
                d.ecu.burst()
                s = t.status6(d.ecu.status())
                self.assertTrue(s["whole"])
                return s["source"], s["four"], s["number"], s["rejected"]

            def key():
                d.ecu.boot()
                d.ecu.burst()
                s = t.status6(d.ecu.status())
                return s["source"], s["four"], d.read()

            r = d.ask(u.OP_CELL, u.cell_of("full", 4600), -1)
            self.assertEqual((r["kind"], r["refused"], sum(r["cells"])), ("TEMP", False, -1))
            r = d.ask(u.OP_LOAD, 1)
            self.assertEqual((r["kind"], r["refused"], tuple(r["cells"])), ("TEMP", False, sets[1]))
            r = d.ask(u.OP_KEEP)
            self.assertEqual((r["kind"], r["refused"], tuple(r["cells"])), ("KEPT", False, sets[1]))
            self.assertEqual(four(t.OP_SET, set_a, 1), ("TEMP", set_a, 1, False))
            self.assertEqual(four(t.OP_SAVE, saved, 2), ("SAVED", saved, 2, False))

            source, values, r = key()
            self.assertEqual((source, values), ("SAVED", saved))
            self.assertEqual((r["kind"], tuple(r["cells"])), ("KEPT", sets[1]))
            r = d.ask(u.OP_LOAD, 0)
            self.assertEqual((r["kind"], any(r["cells"])), ("TEMP", False))
            r = d.ask(u.OP_KEEP)
            self.assertEqual((r["kind"], any(r["cells"])), ("KEPT", False))
            self.assertEqual(four(t.OP_FIX, None, 3), ("SAVED", own, 3, False))
            self.assertEqual(four(t.OP_RESTORE, None, 4), ("IMAGE", own, 4, False))

            source, values, r = key()
            self.assertEqual((source, values), ("IMAGE", own))
            self.assertTrue(r["whole"] and not any(r["cells"]))


class TheRules(unittest.TestCase):
    def test_cells(self):
        n = [u.cell_of("full", r) for r in u.SPARK_FULL_RPM]
        n += [u.cell_of("part", r) for r in u.SPARK_PART_RPM]
        n += [u.cell_of("fuel", c, k) for c in (1, 2, 3, 4) for k in ("part", "low", "high")]
        self.assertEqual(n, list(range(u.CELLS)))
        self.assertEqual([u.cell_of("cyl", c) for c in (1, 2, 3, 4)],
                         [u.cell_of("fuel", c, "low") for c in (1, 2, 3, 4)])

    def test_a_cylinders_own_cell_by_the_release(self):
        """From release 16 the cell between a cylinder's two of fuel is its own spark: its
        name, its limits; an image before it has the fuel's there, as it was built."""
        new, old = u.cell_names(20), u.cell_names(15)
        self.assertEqual(u.cell_names(16), new)
        self.assertEqual([n for n in new if n not in old], ["cyl 1", "cyl 2", "cyl 3", "cyl 4"])
        self.assertEqual([n for n in old if n not in new], [f"fuel {c} low" for c in (1, 2, 3, 4)])
        for c in (1, 2, 3, 4):
            i = u.cell_of("cyl", c)
            self.assertEqual((new[i], old[i]), (f"cyl {c}", f"fuel {c} low"))
            self.assertEqual((u.limits(i), u.limits(i, 16), u.limits(i, 15)),
                             ((u.SPARK_LEAST, u.SPARK_MOST),) * 2 + (u.FUEL_FULL,))
        r = u.read(u.record({u.cell_of("cyl", 4): 3, 1: -1}, u.TEMP, 16), 16)
        self.assertIn("full 4000 -1, cyl 4 +3", u.words(r))
        self.assertIn("fuel 4 low +3", u.words(r, 15))

    def test_the_pace_and_the_spare_cells(self):
        """From release 21 the fuel's four cells at full throttle are the dashpot's pace and three
        that act on nothing."""
        new, old = u.cell_names(), u.cell_names(20)
        self.assertEqual(u.cell_names(21), new)
        self.assertEqual([(a, b) for a, b in zip(old, new) if a != b],
                         [("fuel 1 high", "pace"), ("fuel 2 high", "spare 2"), ("fuel 3 high", "spare 3"),
                          ("fuel 4 high", "spare 4")])
        self.assertEqual((new.index("pace"), u.cell_of("pace")), (u.PACE_CELL,) * 2)
        self.assertEqual(u.sets_of([{"why": "x", "pace": 2}])[1][u.PACE_CELL], 2)
        for bad in ({"pace": 3}, {"spare 2": 1}):
            with self.assertRaises(ValueError, msg=bad):
                u.sets_of([dict(bad, why="x")])
        self.assertEqual((u.named_as(21, 11), u.named_as(21, 10), u.named_as(20, 11)), (21, 20, 20))
        cells = [0] * u.CELLS
        cells[u.PACE_CELL] = 2
        self.assertEqual(u.fuel_word(128 << 8, cells, 1, 125, 150), 128 << 8)      # the pace is no fuel
        self.assertNotEqual(u.fuel_word(128 << 8, cells, 1, 125, 150, 20), 128 << 8)

    def test_a_cylinders_own_spark(self):
        cells = [0] * u.CELLS
        cells[u.cell_of("cyl", 1)], cells[u.cell_of("cyl", 2)] = 4, -6
        f = lambda c, rpm, load, fell=False: u.cyl_step(cells, c, rpm // u.RPM, load, fell)  # noqa: E731
        self.assertEqual([f(c, 5000, 160) for c in (1, 2, 3, 4)], [4, -6, 0, 0])
        self.assertEqual([f(1, rpm, 160) for rpm in (800, 3000, 3520, 4000, 6500)], [0, 0, 2, 4, 4])
        self.assertEqual([f(1, 5000, load) for load in (20, 110, 124, 138, 200)], [0, 0, 2, 4, 4])
        self.assertEqual((f(1, 5000, 160, True), f(2, 5000, 160, True)), (0, -6))
        # by slot, cylinders 1, 3, 4, 2; a step earlier is a negative byte
        self.assertEqual(u.cyl_bytes(cells, 125, 160), bytes((0xFC, 0, 0, 6)))
        self.assertEqual(u.cyl_bytes(cells, 125, 160, fell=True), bytes((0, 0, 0, 6)))
        self.assertEqual(u.cyl_bytes(cells, 20, 20), bytes(4))
        steps = [(i % 16) - 8 for i in range(u.CELLS)]
        self.assertEqual(u.unpack(u.pack(steps)), steps)

    def test_cylinder_3_at_the_top(self):
        cells = [0] * u.CELLS                       # release 19's and 20's own: 0 / -2 / -2 / 0
        cells[u.cell_of("cyl", 2)] = cells[u.cell_of("cyl", 3)] = -2
        at = lambda rpm, load, rel=None: [u.cyl_step(cells, c, rpm // u.RPM, load, release=rel)  # noqa: E731
                                          for c in (1, 2, 3, 4)]
        # where a pull runs over 5,900 rpm, A6 120 to 127, a cell of two is given as one
        self.assertEqual(at(6200, 124, 19), [0, -1, -1, 0])
        self.assertEqual(at(6200, 124), [0, -1, -3, 0])
        self.assertEqual(at(6200, 124, 20), at(6200, 124))
        # from release 21 by the cell, not by what it rounds to at the load
        self.assertEqual((at(6200, 112, 20), at(6200, 112, 21)), ([0] * 4, [0, 0, -2, 0]))
        self.assertEqual((at(6200, 109, 21), at(5840, 112, 21)), ([0] * 4, [0] * 4))
        self.assertEqual(at(6200, 150), [0, -2, -4, 0])
        self.assertEqual((at(5840, 124), at(5880, 124)), ([0, -1, -1, 0], [0, -1, -3, 0]))
        self.assertEqual(u.cyl_step([0] * u.CELLS, 3, 155, 150), 0)     # set 0 is the maps alone
        cells[u.cell_of("cyl", 3)] = 2              # a step earlier: as it is
        self.assertEqual(at(6200, 150)[2], 2)
        self.assertEqual(u.cyl_bytes(cells, 155, 150, release=20), bytes((0, 0xFE, 0, 2)))

    def test_a_row_moves_itself_and_the_way_to_its_neighbours(self):
        cells = [0] * u.CELLS
        cells[u.cell_of("full", 4000)] = -4
        at = lambda rpm, load=140: u.spark_step(cells, rpm // u.RPM, load)  # noqa: E731
        self.assertEqual([at(r) for r in (3000, 3480, 4000, 4320, 4600, 5000)],
                         [0, -2, -4, -2, 0, 0])
        self.assertEqual(at(4000, u.SPARK_FROM), 0)     # part throttle has its own
        self.assertEqual(at(4000, u.SPARK_FROM + u.SPARK_SPAN // 2), -2)
        self.assertEqual(at(4000, u.SPARK_FROM + u.SPARK_SPAN), -4)
        cells[u.cell_of("full", 6200)] = -2
        self.assertEqual((at(6200), at(6800)), (-2, -2))

    def test_the_guard_takes_what_was_added_alone(self):
        cells = [3] * 10 + [0] * 12
        self.assertEqual(u.spark_step(cells, 125, 140), 3)
        self.assertEqual(u.spark_step(cells, 125, 140, fell=True), 0)
        self.assertEqual(u.spark_step([-3] * 10 + [0] * 12, 125, 140, fell=True), -3)

    def test_the_fuel(self):
        cells = [0] * u.CELLS
        cells[u.cell_of("fuel", 2, "part")] = 2
        cells[u.cell_of("fuel", 2, "high")] = 4
        w = 128 << 8
        f = lambda c, rpm, load, rel=20: u.fuel_word(w, cells, c, rpm // u.RPM, load, rel) / 256  # noqa: E731
        self.assertEqual((f(2, 2400, 60, 21), f(2, 4000, 130, 21)), (130, 128))
        self.assertEqual([f(c, 2400, 60) for c in (1, 2, 3, 4)], [128, 130, 128, 128])
        self.assertEqual((f(2, 1480, 60), f(2, 2000, 60)), (128, 130))
        self.assertEqual((f(2, 3000, 130), f(2, 4000, 130)), (128, 132))
        self.assertEqual(u.fuel_word(139 << 8, cells, 2, 125, 130, 20), 140 << 8)

    def test_the_sets(self):
        d = u.data_bytes(((0,) * u.CELLS, u.unpack(u.pack({3: -1}))), 1)
        self.assertEqual(len(d), 12 + 2 + 22)
        self.assertLessEqual(u.DATA + 14 + u.MOST_SETS * u.CELL_BYTES, u.DATA_END)
        for bad in (dict(sets=(u.unpack(u.pack({3: -1})),)), dict(default=1),
                    dict(sets=((0,) * 22, u.unpack(u.pack({12: -1})))), dict(sets=()),
                    dict(sets=((0,) * 22, u.unpack(u.pack({11: -1}))), release=15)):
            with self.assertRaises(ValueError):
                u.data_bytes(**bad)
        u.data_bytes(((0,) * 22, u.unpack(u.pack({11: -1}))))       # a cylinder's spark, later


class TheImage(unittest.TestCase):
    """The `...-tel9` image form: m59img.py's recipes and the code kept."""

    BASE = "cylb-adv8-swing6-throttle-gate-wot4-air-target-closed-cut-tel8"

    def recipe(self, **more):
        return m59img.tune_recipe({"from": self.BASE, "release": 255, "code": 1, **more},
                                  dict(m59img.RECIPES))

    def test_the_last_version_kept_is_the_source(self):
        with open(m59img.TEL9_CODE, encoding="utf-8") as fh:
            last = max(json.load(fh), key=int)
        kept = m59img.tel9_code(last)
        built = m59bus.image_code()
        with t.tel9():
            old, new = t.wrap_call()
        call = {t.CYL_CALL + i: b for i, b in enumerate(new)}
        self.assertEqual({a: b for a, (_, b) in kept.items()},
                         {**{a: b for a, (_, b) in built.items()}, **call})
        self.assertEqual({a: v for a, v in kept.items() if a not in call}, built)

    def test_the_same_way_gives_the_older_design_m59img_keeps(self):
        out = {}
        with t.tel8(), t.target():
            for at, code, hk in t.placed(second=True, data=b""):
                out.update({at + i: b for i, b in enumerate(code)})
                for off, (_, new) in hk.items():
                    out.update({off + i: b for i, b in enumerate(new)})
            out.update({t.WRAP + i: b for i, b in enumerate(t.build_wrap()[1])})
        kept = {a: b for a, (_, b) in {**m59img.TELEMETRY4_CODE,
                                       **m59img.TELEMETRY8T_CODE}.items()}
        self.assertEqual({a: kept.get(a) for a in out}, out)
        self.assertEqual(set(kept) - set(out),
                         {a for a in kept if m59img.FUELSEL_CALL_AT <= a
                          < m59img.FUELSEL_CALL_AT + 3})

    def test_a_recipe_takes_the_frames_and_leaves_the_rest(self):
        base, r = m59img.RECIPES[self.BASE], self.recipe()
        for k in ("base", "rows", "idle", "remap", "cylfuel", "cells", "trim", "target"):
            self.assertEqual(r[k], base[k])
        self.assertEqual((r["fuelsave"], r["tune"]["default"]), (255, 0))
        self.assertEqual(r["tune"]["sets"], [(0,) * u.CELLS])
        ours = {**m59img.CYL_FUEL_CODE, **m59img.tel9_code(1)}
        self.assertEqual({a: v for a, v in r["code"].items() if a in ours}, ours)
        # beside it the base's own alone: the overrun's fuel cut
        self.assertEqual({a for a in r["code"] if a not in ours},
                         {a for a, (old, new) in base["code"].items()
                          if 0x21570 <= a < 0x21580})
        self.assertTrue(any(0x21570 <= a < 0x21580 for a in r["code"]))

    def test_what_it_refuses(self):
        for bad in (dict(release=10), dict(release=0), dict(code=99), dict(default=1),
                    dict(sets=[{"why": "nothing"}]), dict(sets=[{"fuel 5 part": 1}]),
                    dict(sets=[{"fuel 1 low": -1}]), dict(sets=[{"cyl 1": 1}]),
                    dict(code=6, sets=[{"fuel 1 low": 1}]),
                    dict(code=6, sets=[{"cyl 1": u.SPARK_MOST + 1}]),
                    dict(sets=[{"full 4000": u.SPARK_MOST + 1}]),
                    dict(sets=[{"full 4000": 1.5}])):
            with self.assertRaises(ValueError, msg=bad):
                self.recipe(**bad)
        self.assertEqual((u.named_as(255, 1), u.named_as(16, 6), u.named_as(15, 5),
                          u.named_as(255, None)), (15, 16, 15, 15))
        with self.assertRaises(ValueError):
            m59img.tune_recipe({"from": "cylb-adv8-swing6-throttle-gate-wot4-air-tel8",
                                "release": 255, "code": 1}, dict(m59img.RECIPES))
        rec = dict(m59img.RECIPES, x=self.recipe())
        maps = {str(c): [list(r) for r in rows] for c, rows in rec["x"]["cylfuel"].items()}
        with self.assertRaisesRegex(ValueError, "tel9"):
            m59img.cylfuel_recipe({"from": "x", "maps": maps}, rec)

    def test_the_idles_setting_it_runs_by_itself(self):
        """`stands`: 0, release 11's idle, where a recipe names none; named,
        "0" too, on an image that runs another; refused without the code."""
        self.assertEqual(self.recipe()["tune"]["stands"], 0)
        with self.assertRaisesRegex(ValueError, "no settings"):
            self.recipe(stands="tooth48")                   # version 1 of the code
        self.assertEqual(self.recipe(stands="0")["tune"]["stands"], 0)
        x = self.recipe(code=3, stands="tooth48")
        self.assertEqual(x["tune"]["stands"], 1)
        for bad in (1, None, "tooth47", "64"):
            with self.assertRaises(ValueError, msg=bad):
                self.recipe(code=3, stands=bad)
        on = dict(m59img.RECIPES, x=dict(x, fuelsave=254))
        entry = {"from": "x", "release": 255, "code": 3}
        with self.assertRaisesRegex(ValueError, "tooth48.*say `stands`"):
            m59img.tune_recipe(entry, on)
        for s, want in (("0", 0), ("tooth32+half", 6)):
            self.assertEqual(m59img.tune_recipe(dict(entry, stands=s), on)["tune"]["stands"], want)
        self.assertEqual([m59img.own_setting(n) for n in (6, 10, 11, 12, 250)], [0, 0, 0, 1, None])

    def test_the_trims_target_anew(self):
        """`target` (release 15, the owner, 27/12/2026): a recipe without it
        has its `from`'s, one with it that one whole -- a cylinder left out
        at nought, not at what `from` gave it -- and one that is no target,
        or stands too far apart, is refused."""
        was = m59img.RECIPES[self.BASE]["target"]
        self.assertEqual(was, {1: -0.3, 3: -0.3})
        self.assertEqual(self.recipe()["target"], was)
        new = self.recipe(target={"1": -0.4, "2": -0.2, "3": -0.1})
        self.assertEqual(new["target"], {1: -0.4, 2: -0.2, 3: -0.1})
        self.assertEqual(self.recipe(target={"2": -0.2})["target"], {2: -0.2})
        for bad in ({}, {"5": -0.1}, {"1": "x"}, {"1": True}, [1], {"1": -0.9, "2": 0.4}):
            with self.assertRaises(ValueError, msg=bad):
                self.recipe(target=bad)
        # the image's own bytes: the four words in the firing order, the
        # lowest target the largest word, and nothing else of the image
        r15 = m59img.RECIPES["cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target2-"
                             "closed-cut-cap-tooth-early-vent-warm-light-tel9"]
        r14 = m59img.RECIPES["cylh-adv8-swing6-jump8-throttle-gate-wot6-air2-target-"
                             "closed-cut-cap-tooth-early-vent-warm-light-tel9"]
        self.assertEqual((r14["target"], r15["target"]),
                         ({1: -0.3, 3: -0.3}, {1: -0.4, 2: -0.2, 3: -0.1}))
        self.assertEqual(t.target_data(r15["target"]).hex(), "66069a0100003303")
        self.assertEqual({k: v for k, v in r15.items() if k not in ("target", "fuelsave", "tune")},
                         {k: v for k, v in r14.items() if k not in ("target", "fuelsave", "tune")})
        self.assertEqual(r15["tune"], dict(r14["tune"]))

    def test_the_sets_by_name(self):
        n = u.cell_names(20)
        self.assertEqual((len(n), n[0], n[9], n[10], n[21]),
                         (u.CELLS, "full 3000", "part 5000", "fuel 1 part", "fuel 4 high"))
        s = u.sets_of([{"why": "x", "fuel 2 part": 2, "full 4000": -1}])
        self.assertEqual((s[1][u.cell_of("fuel", 2, "part")], s[1][u.cell_of("full", 4000)]),
                         (2, -1))

    def test_cells_of_the_maps_in_the_same_recipe(self):
        """One image that goes to the car is one recipe and one release."""
        cap = {"6240": {"40": [119, 160]}}
        r, plain = self.recipe(maps={"cap": cap}), self.recipe()
        moved = {a: v for a, v in r["cells"].items() if a not in plain["cells"]}
        self.assertEqual(moved, {a: (119, 160) for a in m59img.cap_cells(6240, 40)})
        self.assertEqual((r["fuelsave"], r["code"], r["tune"]), (255, plain["code"], plain["tune"]))
        for bad in ({}, {"cap": {"6240": {"40": [118, 160, 1]}}}, {"rows": {}},
                    {"cap": cap, "release": 3}):
            with self.assertRaises(ValueError, msg=bad):
                self.recipe(maps=bad)

    def test_a_found_correction_put_into_the_maps(self):
        """Release 11's: the shape the correction had over CAN, in whole steps."""
        r11 = [n for n, x in m59img.RECIPES.items() if x.get("tune") and x["fuelsave"] == 11][0]
        r, was = m59img.RECIPES[r11], m59img.RECIPES[self.BASE]
        self.assertEqual((r["tune"]["sets"], r["tune"]["default"]), ([(0,) * u.CELLS], 0))
        self.assertEqual({c: r["cylfuel"][c][0] for c in r["cylfuel"]},
                         {c: (v,) * 8 for c, v in {1: 131, 2: 127, 3: 136, 4: 134}.items()})
        names = u.cell_names(20)
        cells = [0] * u.CELLS
        for k, v in (("fuel 1 part", 3), ("fuel 2 part", 2), ("fuel 3 part", -1),
                     ("fuel 4 part", -4), ("fuel 1 high", 4), ("fuel 2 high", 4)):
            cells[names.index(k)] = v
        for c in (1, 2, 3, 4):
            self.assertEqual(r["cylfuel"][c][2], was["cylfuel"][c][2])     # 1,480 rpm: untouched
            for i, rpm in ((3, 2000), (4, 3000), (5, 4000)):
                for j, load in enumerate(m59img.CYL_FUEL_LOAD):
                    moved = r["cylfuel"][c][i][j] - was["cylfuel"][c][i][j]
                    part, _, high = cells[7 + 3 * c:10 + 3 * c]
                    if load <= 70:
                        self.assertEqual(moved, part, (c, rpm, load))
                    elif load >= 110:
                        self.assertEqual(moved, high if rpm == 4000 else 0, (c, rpm, load))
        # at 90, between the two, the four's sum is the exact one's to half a step
        for i, rpm in ((3, 2000), (4, 3000), (5, 4000)):
            moved = sum(r["cylfuel"][c][i][5] - was["cylfuel"][c][i][5] for c in (1, 2, 3, 4))
            self.assertIn(moved, ((0,) if rpm < 4000 else (4, 5)), rpm)
        maps = {c: [list(x) for x in rows] for c, rows in was["cylfuel"].items()}
        again = m59img.fuel_moved(maps, u.fold_fuel(maps, cells, {1: 131, 2: 127, 3: 136, 4: 134}))
        self.assertEqual({c: [list(x) for x in v] for c, v in again.items()},
                         {c: [list(x) for x in v] for c, v in r["cylfuel"].items()})

    def test_a_fuel_cell_that_is_not_as_it_says(self):
        maps = m59img.RECIPES[self.BASE]["cylfuel"]
        for bad in ({}, {"5": {}}, {"1": {"idle": [127, 131]}}, {"1": {"idle": [128, 141]}},
                    {"1": {"1000": {"36": [128, 129]}}}, {"1": {"2000": {"37": [128, 129]}}},
                    {"1": {"2000": {"36": [128]}}}):
            with self.assertRaises(ValueError, msg=bad):
                m59img.fuel_moved(maps, bad)

    def test_release_10s_first_set(self):
        """The four fed alike, in whole steps: no fuel together, at full throttle none less."""
        r = [x for x in m59img.RECIPES.values() if x.get("tune") and x["fuelsave"] == 10][0]
        self.assertEqual(r["tune"]["default"], 0)
        s = r["tune"]["sets"][1]
        self.assertEqual([s[u.cell_of("fuel", c, "part")] for c in (1, 2, 3, 4)], [1, 2, -1, -2])
        self.assertEqual([s[u.cell_of("fuel", c, "high")] for c in (1, 2, 3, 4)], [4, 4, 0, 0])
        self.assertFalse(any(s[:10]))


if __name__ == "__main__":
    unittest.main()
