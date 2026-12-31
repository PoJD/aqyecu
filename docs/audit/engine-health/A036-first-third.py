#!/usr/bin/env python3
"""A036.7–8: independent first-third saved-summary audit, 1eb1b191.

Run at the repo root of the pinned revision (or supply its root directory).
The three public source files are pinned by Git blob SHA. No imports from the
repository, no execution of lab code, no real image, raw trace or simulation.
Only saved rounded counts/estimates and scoring can be verified.
"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path
from math import isfinite

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
pinned = {
    "lab/beside.py": "6506dd75ed67dea59a76c04ca808d7791a1012f7",
    "lab/beside.json": "434611cc954ab1bfc749ca8360bba105ec6b7d02",
    "ecu/tel_releases.json": "5699a3e25b8181f65828eb8c9ac6e8a8cad885b4",
}


def read(path):
    raw = (root / path).read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert blob == pinned[path], (path, blob, "wrong revision")
    return raw.decode("utf-8")


# Read numeric constants, never execute the source module.
wanted = {"FLOOR", "TIMES", "LEAST_S", "SPARK_OFF", "BAND", "BURNS",
          "SURE", "STEP", "DIFFER", "SPEED_OFF", "MORE"}
constants = {}
for stmt in ast.parse(read("lab/beside.py")).body:
    if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
        target = stmt.targets[0]
        if isinstance(target, ast.Name) and target.id in wanted:
            constants[target.id] = ast.literal_eval(stmt.value)
        elif isinstance(target, ast.Tuple):
            if all(isinstance(t, ast.Name) and t.id in wanted for t in target.elts):
                constants.update(zip((t.id for t in target.elts),
                                     ast.literal_eval(stmt.value)))
assert constants.keys() == wanted
assert constants == {
    "FLOOR": {"load": .3, "cap": .5, "lam": .3, "front": .01},
    "TIMES": 1.5, "LEAST_S": 30., "SPARK_OFF": .4, "BAND": 400,
    "BURNS": 50, "SURE": 3., "STEP": 80., "DIFFER": .9,
    "SPEED_OFF": .2, "MORE": 2,
}

r = json.loads(read("lab/beside.json"))["19 20 166 1/3"]
registry = json.loads(read("ecu/tel_releases.json"))
for label, release in (("before", 19), ("after", 20)):
    image_ref = r[label]
    assert image_ref["release"] == release
    assert image_ref["sha256"] == registry[str(release)]["sha256"]
    assert re.fullmatch(r"[a-f0-9]{64}", image_ref["sha256"])
    print(label, release, "registry SHA-256", image_ref["sha256"])
assert (r["capture"], r["every"], r["skip"], r["pieces"], r["piece_s"]) == (166, 3, 0, 47, 30)
assert r["tune"] is None
passed = {}

# B0: only nonidentity of control windows; scatter is a separate count.
n, total = r["differ"]
assert 0 <= n <= total == r["pieces"]
passed["B0"] = n >= constants["DIFFER"] * total
assert r["scattered"] == [0, 0, 0]
print("B0", r["differ"], "needed", constants["DIFFER"] * total,
      "reported scattered", r["scattered"])

# B1: candidate has no reset and no new or excess fault.
faults = r["faults"]
assert len(faults) == len(r["resets"]) == 3
assert all(isinstance(v, int) and 0 < v <= total for f in faults for v in f.values())
before_max = {f: max(faults[0].get(f, 0), faults[2].get(f, 0)) for f in faults[1]}
passed["B1"] = r["resets"][1] == 0 and all(
    before_max[f] > 0 and count <= before_max[f] + constants["MORE"]
    for f, count in faults[1].items())
print("B1 faults", faults, "resets", r["resets"], "candidate control maxima", before_max)

# B2: this forecast is spark-only, so all 20 cell comparisons are unexcepted.
expected = "3 full 5880-6600 load 117- = -1.5"
assert r["expected"] == [expected]
states = {"standing", "part", "full", "let go", "open"}
assert r["cells"].keys() == states
margins = []
seconds_by_state = {}
for state, cells in r["cells"].items():
    assert cells.keys() == constants["FLOOR"].keys()
    for cell, (seconds, signed, actual, own_signed, own) in cells.items():
        assert seconds > constants["LEAST_S"] + .5  # seconds stored as integer
        assert seconds_by_state.setdefault(state, seconds) == seconds
        assert all(isfinite(x) for x in (signed, actual, own_signed, own))
        assert actual >= abs(signed) and own >= abs(own_signed)
        margin = constants["TIMES"] * own + constants["FLOOR"][cell] - actual
        margins.append((margin, state, cell))
assert len(margins) == 20
assert abs(sum(seconds_by_state.values()) - r["piece_s"] * total) <= len(states) * .5
# Both means rounded to 0.001: conservative threshold-margin error <= .00125.
assert all(abs(margin) > .00125 for margin, *_ in margins)
passed["B2"] = min(margins)[0] > 0
print("B2", len(margins), "cells, smallest margin", min(margins))


def shared(text):
    """Parse saved per-speed summaries and recompute count and rounded contrast."""
    m = re.fullmatch(r"(\d+) burns in common of (\d+/\d+/\d+); (.+)", text)
    assert m, text
    n, runs, detail = m.groups()
    n = int(n)
    runs = list(map(int, runs.split("/")))
    bins = {}
    for entry in detail.split(", "):
        m = re.fullmatch(r"(\d+): (\d+/\d+/\d+) ([+-]\d+\.\d)", entry)
        assert m, entry
        rpm, counts, delta = m.groups()
        rpm = int(rpm)
        k = tuple(map(int, counts.split("/")))
        assert rpm not in bins and rpm % int(constants["STEP"]) == 0 and min(k) >= 1
        bins[rpm] = k, float(delta)
    weights = {rpm: min(k) for rpm, (k, _) in bins.items()}
    assert n == sum(weights.values()) >= constants["BURNS"]
    assert n <= min(runs)
    assert all(sum(k[j] for k, _ in bins.values()) <= runs[j] for j in range(3))
    rounded = sum(weights[rpm] * delta for rpm, (_, delta) in bins.items()) / n
    return n, runs, bins, rounded


# B3: each 400-rpm band is matched by minimum count across all three runs
# in *each* 80-rpm bin; no use of per-run totals as interchangeable weights.
bands = {}
for line in r["every_band"]:
    m = re.fullmatch(r"(\d) (.+?) (\d+): ([+-]\d+\.\d{3}) \((\d+\.\d{3})\), (.+)", line)
    assert m, line
    cylinder, state, lo, delta, err, detail = m.groups()
    cylinder, lo, delta, err = int(cylinder), int(lo), float(delta), float(err)
    assert cylinder in range(1, 5) and state in states and lo % constants["BAND"] == 0
    key = cylinder, state, lo
    assert key not in bands and isfinite(delta) and isfinite(err) and err >= 0
    n, runs, bins, rounded = shared(detail)
    assert all(lo <= rpm < lo + constants["BAND"] for rpm in bins)
    # Per-speed deltas printed to one decimal; band delta to three.
    assert abs(delta - rounded) <= .0505 + 1e-10
    threshold = constants["SPARK_OFF"] + constants["SURE"] * err
    margin = threshold - abs(delta)
    # Difference and err rounded to 0.001: margin uncertainty <= .002.
    assert abs(margin) > .002, "ambiguous threshold under rounding"
    bands[key] = (margin, n, delta, err, threshold, runs, rounded)
assert len(bands) == r["bands"] == 148
flags = [key for key, vals in bands.items() if vals[0] < 0]
passed["B3"] = not flags
assert sorted(flags) == sorted((b["cylinder"], b["state"], b["rpm"]) for b in r["named"])
closest = min(bands, key=lambda key: bands[key][0])
print("B3", len(bands), "bands, flags", flags, "matched count range",
      min(v[1] for v in bands.values()), max(v[1] for v in bands.values()))
print("B3 closest", closest, "margin/n/delta/err/threshold/runs/rounded",
      bands[closest])

# B4 RMS endpoint-speed difference; B5 stored count of full-load/lean holes.
actual, own = r["speed_end"]
threshold = constants["TIMES"] * own + constants["SPEED_OFF"]
assert abs(threshold - actual) > .00125
passed["B4"] = actual <= threshold
assert len(r["holes"]) == 3 and all(isinstance(v, int) and v >= 0 for v in r["holes"])
passed["B5"] = r["holes"][1] <= max(r["holes"][0], r["holes"][2])
print("B4", actual, "<=", threshold, "B5 holes", r["holes"])

# B6: forecast on its separate domain; 80-rpm bins may straddle its boundary.
assert len(r["foretold"]) == 1
desc, cylinder, goal, n, delta, detail = r["foretold"][0]
assert (desc, cylinder, goal) == (expected, 3, -1.5)
matched, runs, bins, rounded = shared(detail)
assert matched == n
assert all(rpm < 6600 and rpm + constants["STEP"] > 5880 for rpm in bins)
assert isfinite(delta) and abs(delta - rounded) <= .0505 + 1e-10
margin = constants["SPARK_OFF"] - abs(delta-goal)
assert abs(margin) > .0005
passed["B6"] = margin >= 0
print("B6", delta, "goal", goal, "matched", matched, "runs", runs,
      "rounded bin contrast", rounded, "margin", margin)

assert set(passed.keys()) == set(r["rules"].keys())
for rule, decision in passed.items():
    assert decision == (r["rules"][rule] == "holds"), rule
# No flags and no named repeats, so the ordinary all-hold branch of passed()
# is applicable; the B3-exception branch is not used.
assert not r["named"] and not r.get("again")
assert all(passed.values()) == r["passed"] == True
print("PASSED all B0–B6, as stored; desk W2 separate:",
      *(c["rules"]["W2"] for c in r["car"]))
print("Summary check only; no raw traces, independently computed SE, images or vehicle.")
