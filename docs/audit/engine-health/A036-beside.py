#!/usr/bin/env python3
"""A036, R19/R20. From the root: python3 -IB docs/audit/engine-health/A036-beside.py [--capture]

Read-only. Requires NumPy and the usual canfuel sibling. The two hashes
are checked against the public ledger only. --capture reads fixture 166
without a table cache. No images, inference or simulated drive required.
"""
import argparse
import ast
import inspect
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch
import warnings

import numpy as np

sys.path.insert(0, str(Path("lab").resolve()))
import beside as b
import drive
import tables

SPEC = "3 full 5880-6600 load 117- = -1.5"
EXPECTED = [(SPEC, b.expectation(SPEC))]


def records():
    releases = json.loads(Path(b.RELEASES).read_text(encoding="utf-8"))
    kept = b.kept()
    for suffix in ("", "+1"):
        key = "19 20 166 1/3" + suffix
        f = kept[key]
        for side, n in (("before", "19"), ("after", "20")):
            assert f[side] == dict(release=int(n), sha256=releases[n]["sha256"])
        assert b.key(f) == key and f["expected"] == [SPEC] and f["tune"] is None
        assert f["passed"] and b.passed(f["rules"], f.get("again", []))
        assert all(drive.judge(c) == c["rules"] for c in f["car"])
        # Check what can be recovered from rounded summaries. Only eight bands retained.
        old, new, ref = f["faults"]
        assert f["resets"] == [0, 0, 0]
        assert all(max(old.get(k, 0), ref.get(k, 0)) >= max(1, count - b.MORE)
                   for k, count in new.items())
        for cells in f["cells"].values():
            for name, (sec, _, diff, _, own) in cells.items():
                assert sec >= b.LEAST_S and diff <= b.TIMES * own + b.FLOOR[name]
        assert f["speed_end"][0] <= b.TIMES * f["speed_end"][1] + b.SPEED_OFF
        assert f["holes"] == [0, 0, 0]
        (text, cyl, want, n, got), = f["foretold"]
        assert (text, cyl, want) == (SPEC, 3, -1.5) and n >= b.BURNS and abs(got - want) <= b.SPARK_OFF
        flags = [(c, s, lo) for c, s, lo, _, d, err in f["furthest"] if abs(d) > b.SPARK_OFF + b.SURE * err]
        assert flags == [(x["cylinder"], x["state"], x["rpm"]) for x in f["named"]]
        print(key, f["pieces"], "pieces, C3 n/delta", n, got, "B3", flags, "of 8 shown /", f["bands"],
              "W2 full-load MAE", [c["cells"]["full"]["load"][2] for c in f["car"]])
        for item in f.get("again", []):
            assert {k: item[k] for k in ("cylinder", "state", "rpm", "pieces")} in f["named"]
            x, y = np.array(item["means"])
            assert np.isfinite([x, y]).all()
            assert len(x) == len(y) == item["draws"] == 16
            for cut in (slice(6), slice(6, None), slice(None)):
                d, se, stands = b.stands(x[cut], y[cut])
                dif = (y-x)[cut]
                print(f"{len(dif):2} draws: delta {d:+.5f}, SE {se:.5f}, paired SE "
                      f"{dif.std(ddof=1)/np.sqrt(len(dif)):.5f}, cutoff {b.SPARK_OFF+b.SURE*se:.5f}")
            assert (round(d, 2), round(se, 2), stands) == (item["deg"], item["err"], item["stands"])


def scatter():
    # Read the actual settings, then call the same engine class. No ECU or model
    # inference needed. Only the scatter control is changed in the positive control.
    src = ast.parse(inspect.getsource(drive.begin) + "\n" + inspect.getsource(drive.drive))
    quiet = [ast.literal_eval(n.value) for n in ast.walk(src) if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Attribute) and t.attr == "quiet" for t in n.targets)]
    still = [ast.literal_eval(n.value) for n in ast.walk(src) if isinstance(n, ast.keyword) and n.arg == "still"]
    assert quiet == still == [True]
    car = drive.make(object())
    assert car.scatter is drive.m59loop.Engine.scatter
    for flag in (quiet[0], False):
        count = 0
        for seed in range(1, 19):
            e = car(seed)
            e.free, e.quiet = True, flag
            count += sum(e.scatter(i % 4) != (0., 0.) for i in range(100))
        assert count == (0 if flag else 1800)
        print("Car with quiet", flag, "nonzero scatter", count, "/ 1800")


def counterexamples():
    # Identical on all repeats. +3 deg in EACH common 80 rpm cell.
    # A shift in the cell mix cancels it in the unstandardized mean.
    state = np.full(3000, drive.STATES.index("open"))
    def trace(nlow, shift):
        t = np.arange(80) * 0.05 + 0.001
        hi = np.arange(80) >= nlow
        out = {k: np.zeros(len(state)) for k in (*b.FLOOR, "v")}
        out["rpm"] = np.where(np.arange(len(state)) >= nlow*5, 2680, 2440)
        out["burns"] = np.column_stack((t, np.full(80, 2), 12+6*hi+shift, np.ones(80)))
        return out
    old, new = trace(20, 0), trace(60, 3)
    rows = [(state, *((x, 0, []) for x in (old, new, old)))]
    told = b.tell(rows)
    rules = b.judge(told)
    named = b.named(rows, b.sparks(told["burns"], [])[0])
    found = dict(capture=166, piece_s=30, skip=0, every=1, named=named)
    def repeat(pool, work):
        for image, *_ in work:
            yield None, None, image, 0, []
    with patch.object(b, "ProcessPoolExecutor"), \
         patch.object(drive, "pieces", return_value=([(None, 0, 3000)], {})), \
         patch.object(drive, "state_of", return_value=state), patch.object(drive, "back", repeat):
        again = b.again(old, new, found, jobs=1, out=io.StringIO())
    assert rules["B3"].endswith("cylinder 2 open 2400-2800 rpm +3.00")
    assert again[0]["means"] == [[16.5] * 6] * 2 and b.passed(rules, again)
    print("Synthetic B3:", rules["B3"], "six identical repeats, delta", again[0]["deg"],
          "passed", b.passed(rules, again))
    # Test the verdict functions in isolation. No such input is in the saved record.
    for x, y in (([], []), ([12.], [15.]), ([12., 12.], [np.nan, 15.])):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)  # deliberate undefined sample variance
            d, se, stands = b.stands(x, y)
        trial = dict(again[0], means=[x, y], draws=len(x), deg=d, err=se, stands=stands)
        assert not np.isfinite(se) and not stands and b.passed(rules, [trial])
        print("Synthetic B3:", len(x), "draws, SE", se, "passed", b.passed(rules, [trial]))
    wrong = [dict(again[0], cylinder=4)]
    assert b.passed(rules, wrong)
    print("Synthetic B3: C4 repeat clears C2 flag", b.passed(rules, wrong))

    # Fifty qualifying burns per arm before matching. One shared candidate burn.
    def burns(rpm, spark):
        return np.column_stack([np.full(50, x) if np.isscalar(x) else x for x in
                                (3, spark, drive.STATES.index("full"), rpm, 120, 0)])
    candidate = burns([6000]+[6120]*49, [22.5]+[24]*49)
    for rpm, n in ((6000, 50), ([6000]+[6280]*49, 1)):
        base = burns(rpm, 24)
        data = dict(told, size={}, burns=[base, candidate, base])
        found = b.sparks(data["burns"], EXPECTED)[1][0]
        assert found[3:5] == (n, -1.5) and b.passed(b.judge(data, EXPECTED))
        print("Synthetic B6: 1 shared candidate burn, reported n", found[3],
              "passed", b.passed(b.judge(data, EXPECTED)))


def coverage():
    table = tables.build(tables.find(166))
    with patch.object(tables, "table_of", return_value=table):
        pieces, left = drive.pieces(166, 30, standing=5)
        print("Eligible", len(pieces), "omitted seconds", left)
        states = {}
        counts = np.zeros((3, 6), int)
        c2 = {}
        for i, (s, a, end) in enumerate(pieces):
            if id(s) not in states:
                way = drive.Way(s, 0, len(s["t"]))
                states[id(s)] = drive.state_of(way, drive.brakes(166, s["t"]))
            full = states[id(s)][a:end] == drive.STATES.index("full")
            rpm, load = s["rpm"][a:end], s["load"][a:end]
            top = full & (rpm >= 5880) & (rpm < 6600)
            if i % 3 == 1:
                opened = states[id(s)][a:end] == drive.STATES.index("open")
                n = (opened & (rpm >= 2400) & (rpm < 2800)).sum()
                if n:
                    c2[i // 3] = int(n)
            target = top & (load >= 117)
            warm = s["intake"][a:end] >= 20  # tools/tunestep.py WARM_C, input exposure only
            counts[i % 3] += [1, full.sum(), top.sum(), target.sum(),
                              (top & (load < 117)).sum(), (target & warm).sum()]
        named, = b.kept()["19 20 166 1/3+1"]["named"]
        assert counts[:, :5].tolist() == [[47, 18743, 2422, 2422, 0],
                                          [47, 24910, 1505, 1369, 136],
                                          [47, 25478, 1065, 1065, 0]]
        assert (sum(c2.get(p, 0) for p in named["pieces"]), sum(c2.values()), len(c2)) == (123, 458, 13)
        print("Skip 1, open 2400-2800 input rows on named pieces",
              sum(c2.get(p, 0) for p in named["pieces"]), "/", sum(c2.values()), "across", len(c2), "pieces")
        print("166 nominal 10 ms input rows by skip, not simulated burns")
        print("pieces, full, top, top load >=117, top load <117, top load >=117 intake >=20 C")
        print(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    args = parser.parse_args()
    records()
    scatter()
    counterexamples()
    if args.capture:
        coverage()
