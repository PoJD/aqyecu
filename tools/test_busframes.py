"""busframes.py and the readers behind it: a `...-tel9` image's frames,
0x6B4, 0x6B5 and 0x6B6.

No capture holds them yet (23/12/2026). `reframed()` makes one: a piece of a
capture of the older frames with the cells the ECU showed in them sent again
as release 10 would send them, by `m59bus.encode()` -- which
`ecu/test_m59bus.py` holds against the code's own bytes. The figures the
readers give on the two are then set beside each other."""
import bisect
import contextlib
import io
import os
import statistics
import sys
import tempfile
import unittest

import busframes
import canlog
import ecuclear
import ecuframe
import livepage
import m59bus
import m59tel
import m59tune
from canlog import Frame

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "..", "test", "fixtures")


def ignitions(frames):
    """The ECU's cylinder counter at every 0x6B0: read on page 0 and in
    0x6B3, between them counted on by 0x280's engine speed. The older
    frames show it every 40 ms; 0x6B4 brings it with every pass."""
    out, phase, rpm, last = [], 0.0, 0.0, None
    for f in frames:
        if last is not None:
            phase += min(max(f.ts_ms - last, 0), 100) * rpm / 30000.0
        last = f.ts_ms
        seen = None
        if f.can_id == 0x280 and len(f.data) >= 4:
            rpm = (f.data[2] | f.data[3] << 8) / 4.0
        elif f.can_id == m59tel.CAN_ID and len(f.data) == 8:
            _, page, got = m59tel.decode(f.data)
            seen = got.get("cyl")
        elif f.can_id == m59tel.CAN_ID4 and len(f.data) == 8:
            seen = m59tel.decode_probe(f.data)[3]
        if seen is not None:
            off = (seen + 0.5 - phase + 2) % 4 - 2       # to the middle of that turn
            phase += max(off - 0.45, 0) + min(off + 0.45, 0)
        if f.can_id == m59tel.CAN_ID and len(f.data) == 8:
            out.append(int(phase % 4))
    return out


def every_pass(frames):
    """(the front probe's byte, the lambda controller's word) at every
    0x6B0: the probe from 0x6B3's six passes, the word -- on two pages of
    four -- drawn straight between two readings of one ramp."""
    at = [f.ts_ms / 1000.0 for f in frames if f.can_id == m59tel.CAN_ID and len(f.data) == 8]
    ring, _ = ecuframe.probe_ring(ecuframe.read_probe("", frames))
    base = frames[0].ts_ms / 1000.0
    seen = [(t + base, v) for _, t, v, _ in ring]
    word = [(f.ts_ms / 1000.0, m59tel.decode(f.data)[2]["lambda"]) for f in frames
            if f.can_id == m59tel.CAN_ID and len(f.data) == 8 and f.data[0] & 3 > 1]
    fronts, words = [], []
    st, wt = [t for t, _ in seen], [t for t, _ in word]
    for t in at:
        k = bisect.bisect_left(st, t - 0.005)
        near = [x for x in seen[max(k - 1, 0):k + 2] if abs(x[0] - t) < 0.015]
        fronts.append(min(near, key=lambda x: abs(x[0] - t))[1] if near else None)
        k = bisect.bisect_right(wt, t)
        if not k:
            words.append(0)
            continue
        (ta, a), (tb, b) = word[k - 1], word[min(k, len(word) - 1)]
        ramp = 0 < tb - ta < 0.05 and abs(b - a) < 60
        words.append(round(a + (b - a) * (t - ta) / (tb - ta)) if ramp else a)
    return zip(fronts, words)


def reframed(frames, release=10, tune=None):
    """`frames` with 0x6B0, 0x6B1 and 0x6B3 taken out and 0x6B4, 0x6B5 and
    0x6B6 put in: at every 0x6B0 the cells as the older frames last showed
    them. `air` goes back as `CD6E`, of its own size."""
    tune = tune or bytes(14)
    out, cells, faults, turn, low = [], {}, bytes((0, 0xFF, 0, 0, 0, 0, 0)), 0, 0
    turns, passes = iter(ignitions(frames)), every_pass(frames)
    for f in frames:
        if f.can_id == m59tel.CAN_ID2:
            page = f.data[0] & 7 if len(f.data) == 8 else None
            if page is None:
                continue
            _, page, got = m59tel.decode2(f.data)
            if page == 5:
                faults = bytes(f.data[1:])
                continue
            cells.update(got)
            low = got.get("run_lo", low)
            if "run_hi" in got:
                cells["run_time"] = got["run_hi"] << 8 | low
            continue
        if f.can_id == m59tel.CAN_ID4:
            continue
        if f.can_id != m59tel.CAN_ID:
            out.append(f)
            continue
        if len(f.data) != 8:
            continue
        counter, _, got = m59tel.decode(f.data)
        cells.update(got)
        cells["maf"] = cells.get("air", 0)
        cells["nocount"] = int(not cells.get("counting", True))
        cells["loop"], cells["cyl"] = 1, next(turns)
        front, cells["lambda"] = next(passes)
        cells["front"] = cells.get("front", 0) if front is None else front

        def put(can_id, values):
            out.append(Frame(f.ts_ms, can_id, m59bus.encode(can_id, counter, values)))
        put(m59bus.FAST, cells)
        c = (counter & 3) + 1
        put(m59bus.CYL, {"rough": cells.get(f"rough{c}", 0), "misf": cells.get(f"misf{c}", 0),
                         "retard": cells.get(f"retard{c}", 0), "factor": 128,
                         "knock": cells.get(f"knock_s{m59bus.place_of(c)}", 0) << 3,
                         "batch": cells.get("batch", 0), "band": int(cells.get("band1", False))})
        rest, nought = m59bus.due(counter)
        if not rest:
            continue
        if nought:
            put(m59bus.REST, {**cells, "page": 0, "load": 100 * cells.get("load", 0)})
            continue
        turn = turn % m59bus.LAST_PAGE + 1
        if turn == m59bus.FAULT_PAGE:
            out.append(Frame(f.ts_ms, m59bus.REST,
                             bytes((turn << 4 | counter,)) + faults))
        else:
            put(m59bus.REST, {**cells, "page": turn,
                              **{f"tune{k}": tune[k] for k in range(14)}})
    return out


def piece(name, t0, t1):
    """A fixture's frames from t0 to t1 seconds."""
    frames = canlog.parse_file(os.path.join(FIXTURES, name))
    a = frames[0].ts_ms
    return [f for f in frames if t0 <= (f.ts_ms - a) / 1000.0 < t1]


def write(frames, path):
    """The frames as an adapter's `_z1` log."""
    with open(path, "w", encoding="ascii") as f:
        for x in frames:
            f.write(f"t{x.can_id:03X}{len(x.data)}{x.data.hex().upper()}"
                    f"{int(x.ts_ms) % 60000:04X}\n")


class TheCells(unittest.TestCase):
    def row(self, can_id, rpm=None, counter=0, **cells):
        return busframes.fields_of(can_id, m59bus.encode(can_id, counter, cells), rpm)

    def test_every_pass_brings_the_air_the_spark_the_probe_and_the_controller(self):
        counter, page, one, two = self.row(
            m59bus.FAST, rpm=800.0, counter=9, maf=524, plate=4, spark=79, front=130,
            cyl=2, nocount=1, loop=1, **{"lambda": 0x8100})
        self.assertEqual((counter, page), (9, busframes.FAST))
        self.assertEqual(one, {"front": 130, "lambda": 0x8100, "cyl": 2, "loop": 1,
                               "counting": False})
        self.assertEqual((two["maf"], two["air"], two["plate"], two["spark"]),
                         (524, 524, 4, 79))
        self.assertEqual(m59tel.scaled2("air", 524), m59tel.scaled2("air", two["air"]))

    def test_the_load_before_the_cap_is_the_air_by_the_engine_speed(self):
        two = self.row(m59bus.FAST, rpm=3000.0, maf=1500)[3]
        self.assertAlmostEqual(two["load_raw"] * 3000.0 * 1.685e-5, two["air"], delta=0.1)
        self.assertNotIn("load_raw", self.row(m59bus.FAST, maf=9000)[3])

    def test_a_cylinder_a_pass_by_the_counter(self):
        for counter in range(16):
            c = counter % 4 + 1
            _, page, one, two = self.row(m59bus.CYL, counter=counter, rough=-300, misf=7,
                                         retard=4, knock=801, factor=131, batch=5, band=1)
            self.assertEqual(page, busframes.CYL)
            self.assertEqual(one, {f"rough{c}": -300, f"misf{c}": 7, f"retard{c}": 4,
                                   "batch": 5, "band1": True})
            p = (1, 3, 4, 2).index(c)
            self.assertEqual(two, {f"knock_s{p}": 100, f"factor{c}": 131})

    def test_the_load_the_maps_read_is_a_hundredth_of_the_word(self):
        _, page, one, two = self.row(m59bus.REST, page=0, load=3399, cap=15000, rear=90,
                                     spark_all=70, spark_tune=-2)
        self.assertEqual(page, busframes.PAGE)
        self.assertEqual((one["load"], one["load_word"], one["rear"]), (33, 3399, 90))
        self.assertEqual(two, {"cap": 15000, "spark_all": 70, "spark_tune": -2})

    def test_the_digits_vcds_shows_are_the_older_frames(self):
        two = self.row(m59bus.REST, page=2, idle_c5=0x41, idle_c4=0x02)[3]
        self.assertEqual(two["idle_state"], 7)
        two = self.row(m59bus.REST, page=3, loop_front=0x05, loop_rear=0x02,
                       heat_front_on=1)[3]
        self.assertEqual((two["loop1"], two["heat1"], two["heat2"]), (3, 1, 0))

    def test_page_9_is_the_images_own_four_and_the_scans_place(self):
        """Release 11's: by cylinder, and the probe's age by the scan's place."""
        at = m59tel.SCAN_TABLE[0] & 0xFF
        data = m59bus.encode(m59bus.REST, 3, dict(page=9, own1=131, own2=127, own3=136, own4=134,
                                                  scan=at + 4 * 13))
        self.assertEqual(data[1:5], bytes((131, 136, 134, 127)))
        self.assertEqual(busframes.scan_place(data), 13)
        self.assertEqual(m59bus.scan_age(at + 4 * 13), m59tel.probe_age(13))
        self.assertIsNone(busframes.scan_place(m59bus.encode(m59bus.REST, 3, dict(page=9, scan=1))))

        class Row:
            def __init__(self, own1):
                self.page = busframes.PAGE + m59bus.OWN_PAGE
                self.fields = dict(own1=own1, own2=127, own3=136, own4=134)
        self.assertEqual(busframes.own_four([Row(131), Row(131)]), [[131, 127, 136, 134]])
        self.assertEqual(len(busframes.own_four([Row(131), Row(130)])), 2)

    def test_the_probes_age_comes_from_the_nearest_page_9(self):
        """...within ecuframe.SCAN_S; a release 10 capture has none."""
        at = m59tel.SCAN_TABLE[0] & 0xFF

        def frames(place):
            out = []
            for k in range(300):
                out.append(Frame(10.0 * k, m59bus.FAST, m59bus.encode(m59bus.FAST, k & 15, {"front": 100})))
                if place is not None and k in (3, 39):
                    out.append(Frame(10.0 * k, m59bus.REST, m59bus.encode(
                        m59bus.REST, k & 15, dict(page=9, scan=at + 4 * place(k)))))
            return out
        rows = ecuframe.read_probe("made up", frames(lambda k: 14 if k == 3 else 16))
        self.assertEqual([r.place for r in rows[:21] + rows[22:40]], [14] * 21 + [16] * 18)
        self.assertEqual((rows[118].place, rows[125].place), (16, None))
        ring, _ = ecuframe.probe_ring(rows)
        self.assertEqual({a for _, _, _, a in ring}, {m59tel.probe_age(14), m59tel.probe_age(16), None})
        self.assertEqual({r.place for r in ecuframe.read_probe("made up", frames(None))}, {None})

    def test_the_fault_page_reads_as_the_older_one(self):
        old = bytes((5, 0, 0xFF, 2, 0, 0, 0, 0))
        page, fields = m59tel.decode2(old)[1:]
        got = busframes.fields_of(m59bus.REST, bytes((m59bus.FAULT_PAGE << 4 | 3,)) + old[1:])
        # the new page's fifth byte beside them: the trim's windows thrown away
        # (release 14 on; nought on every image before it)
        self.assertEqual((got[1], got[3]), (page, {**fields, "thrown": 0}))
        got = busframes.fields_of(m59bus.REST, bytes((m59bus.FAULT_PAGE << 4 | 3,)) + old[1:4] + b"\x02\0\0\0")
        self.assertEqual(got[3], {**fields, "thrown": 2})


class AnOldDriveInTheNewFrames(unittest.TestCase):
    """Two minutes of `105`: the stop's own figures from the older frames
    and from the same cells sent as release 10 sends them."""

    @classmethod
    def setUpClass(cls):
        cls.old = piece("105_tel8r6idle_z1.txt", 0, 140)
        cls.new = reframed(cls.old)
        cls.a = ecuframe.read_both("", cls.old)
        cls.b = ecuframe.read_both("", cls.new)

    def test_no_older_frame_is_left_and_the_ones_of_the_design_are_there(self):
        ids = {f.can_id for f in self.new}
        self.assertFalse(ids & {m59tel.CAN_ID, m59tel.CAN_ID2, m59tel.CAN_ID4})
        self.assertLessEqual(set(m59bus.IDS), ids)

    def test_the_catch_is_counted_on_the_frame_of_every_pass(self):
        a, b = (ecuframe.caught(x[0], x[1]) for x in (self.a, self.b))
        self.assertEqual((a["frames"], a["lost"]), (b["frames"], b["lost"]))

    def test_the_figures_by_cylinder_are_the_same(self):
        a, b = (ecuframe.figures(x[0], x[1]) for x in (self.a, self.b))
        self.assertEqual(a["misf"], b["misf"])
        self.assertEqual(a["retard"], b["retard"])
        for c in ecuframe.CYLINDERS:
            self.assertAlmostEqual(statistics.fmean(a["rough"][c]),
                                   statistics.fmean(b["rough"][c]), delta=0.03)
            self.assertGreater(len(b["rough"][c]), 0.95 * len(a["rough"][c]))
        self.assertAlmostEqual(a["load"], b["load"], delta=1)
        self.assertAlmostEqual(statistics.fmean(a["lam"]), statistics.fmean(b["lam"]),
                               delta=0.15)

    def test_the_second_frames_cells_are_the_same(self):
        for name in ("air", "plate", "spark", "supply", "intake", "idle_reg", "cap",
                     "load_raw"):
            a, b = (statistics.fmean(v for _, v in ecuframe.series(x[2], name)[200:])
                    for x in (self.a, self.b))
            self.assertAlmostEqual(a, b, delta=0.02 * abs(a) + 0.5, msg=name)

    def test_the_lambda_loop_is_read_update_by_update(self):
        ring = ecuframe.probe_samples(ecuframe.read_probe("", self.new))[0]
        d = ecuframe.lambda_loop(self.b[0], 0, 139, ring=ring)
        self.assertEqual(d["ramp"], 5)
        self.assertAlmostEqual(d["per_update_ms"], 10.0, delta=0.1)
        self.assertGreater(len(d["lag10"]), 40)          # 16 of the jumps on the older frames

    def test_the_probes_samples_are_one_a_frame(self):
        probe = ecuframe.read_probe("", self.new)
        ring, fig = ecuframe.probe_ring(probe)
        self.assertEqual(len(ring), len(probe))
        self.assertEqual(fig["missing"], ecuframe.caught(*self.b[:2])["lost"])
        self.assertTrue(all(b[0] > a[0] for a, b in zip(ring, ring[1:])))

    def test_the_live_page_shows_the_same(self):
        shown = []
        for frames in (self.old, self.new):
            st = livepage.State()
            for f in frames:
                st.feed(f, (f.ts_ms - frames[0].ts_ms) / 1000.0)
            shown.append((st, st.snapshot((frames[-1].ts_ms - frames[0].ts_ms) / 1000.0)))
        (a, sa), (b, sb) = shown
        self.assertEqual(a.misf_prev, b.misf_prev)
        self.assertEqual(a.retard_max, b.retard_max)
        self.assertEqual((a.band1, a.faults_n), (b.band1, b.faults_n))
        for name in ("plate", "supply", "intake", "cap"):
            self.assertAlmostEqual(a.f1[name], b.f1[name], delta=40 if name == "cap" else 1)
        for x, y in zip(sa["rough_avg"], sb["rough_avg"]):
            self.assertAlmostEqual(x, y, delta=0.2)

    def test_the_trims_window_is_summed_by_the_frames_of_a_cylinder(self):
        w, taken = livepage.TrimWindow(), []
        t, batch, count = 0.0, 0, 0
        while not w.last and t < 200:
            for c in (1, 2, 3, 4):
                w.one(c, batch, {1: 100, 2: -200, 3: -100, 4: 300}[c], t, True)
                t += 0.0375
            batch, count = (batch + 1) % 8, count + 1
        self.assertAlmostEqual(count, w.N + w.SETTLE, delta=2)
        self.assertEqual({c: round(v, 2) for c, v in w.last.items()},
                         {1: 0.39, 2: -0.78, 3: -0.39, 4: 1.17})

    def test_the_clearing_reads_the_same_state(self):
        a, b = (ecuclear.state(*x) for x in (self.a, self.b))
        for k in ("speeds", "rpm", "records", "held", "count", "add", "mul", "ready"):
            self.assertEqual(a[k], b[k], k)
        self.assertIn("0x6B4", ecuclear.words(b))
        self.assertNotIn("0x6B1", ecuclear.words(b))

    def test_the_report_names_the_frames_and_prints_the_tuning(self):
        cells = [0] * m59tune.CELLS
        cells[1] = -2
        rec = m59tune.record(cells, kind=m59tune.KINDS.index("TEMP"), release=10, number=3)
        frames = reframed(self.old, tune=rec)
        for f in frames:                 # 0x6B2 names the release: a status of 10's
            if f.can_id == m59tel.CAN_ID3:
                break
        else:
            self.skipTest("no 0x6B2")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x_z1.txt")
            write(frames, path)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(ecuframe.main([path]), 0)
        text = out.getvalue()
        self.assertIn("0x6B4, the ECU's own frame of every pass", text)
        self.assertIn("0x6B5, a cylinder a pass", text)
        self.assertNotIn("0x6B0", text)
        release = ecuframe.fuel_status("", self.old)[0][1]["release"]
        got = busframes.tunings(ecuframe.read_both("", frames)[2], 10)
        self.assertEqual(got[0][1]["cells"][1], -2)
        self.assertIn("full 4000 -2", m59tune.words(got[0][1]))
        self.assertNotEqual(release, 10)
        self.assertIn("NOT WHOLE", text)            # its sum is release 10's, the capture 6's


if __name__ == "__main__" and len(sys.argv) == 3:      # a whole capture made anew, to try a tool on
    write(reframed(canlog.parse_file(sys.argv[1])), sys.argv[2])
elif __name__ == "__main__":
    unittest.main()
