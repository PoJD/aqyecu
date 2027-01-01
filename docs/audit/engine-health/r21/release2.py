"""A037 round 2. Run python3 -B from 49efcd2b root. Public records only."""
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

sys.path.insert(0, "ecu")
import preflash as gate

ecu = Path("ecu")
reg = json.loads((ecu / "tel_releases.json").read_text())
r = reg["21"]
assert r["commit"] == "236b0bcb681ed16902c15e27c59044674a7cc1fe"
# SHA-256 of public files independently fetched at the registered commit.
for file, digest in (
    ("tune_recipes.json", "af9d1cd2221420b4ae82053b47828e37fe500cd7fd8f83875267b23ab7673044"),
    ("tel9_code.json", "85b8011f6a4208eebac09f80267a27e7199bdc8d6df6011d2f5fa4b7e50e1cc0"),
    ("m59img.py", "6b75102324225b99848b80a82dd368a5cb994e0389952c47dae1a3fd4c8d4c55"),
):
    assert sha256((ecu / file).read_bytes()).hexdigest() == digest
recipe = json.loads((ecu / "tune_recipes.json").read_text())[r["recipe"]]
assert (recipe["from"], recipe["code"]) == (reg["20"]["recipe"], 11)
assert recipe["maps"]["cut_wait"] == {"2": [60, 40], "3": [60, 40], "4": [50, 40]}
print("A037.3e registered recipe, freeze and builder match")

key = "44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0"
v = gate.verdicts()[key]
assert key == r["sha256"] and v["recipe"] == r["recipe"]
assert v["before"] == reg["20"]["sha256"] == "816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62"
assert gate.refusal(key) is None and v["format"] == 21 and v["passed"] is True
rows = v["checks"]
assert [c["check"] for c in rows] == [n for n, _, _ in gate.CHECKS]
assert len(rows) == len({c["check"] for c in rows}) == 83
assert all(c["run"] is True and c["passed"] is True and c["words"] for c in rows)
assert [len(c["evidence"]) for c in rows[57:61]] == [4] * 4
print("A037.3d all 83 distinct checks recorded as run and passed")

# Only cylinder 3's step is retained per point. Raw slot reads are not stored.
points = re.findall(r"(\d,\d{3}) at (\d+) ([+-]\d+)", rows[55]["words"])
assert len(points) == 16
for i, (rpm, load, step) in enumerate(points):
    speed = int(rpm.replace(",", ""))
    assert speed == (5600, 6000, 6200, 6400)[i // 4]
    assert 110 <= int(load) <= 138 and (i % 4 == 0 or int(points[i - 1][1]) < int(load))
    base = (2 * ((int(load) - 110) * 128 // 28) + 64) // 128
    assert int(step) == -base - 2 * (speed >= 5880)
print("16 top steps consistent with measured loads and set 1")

times = re.findall(r"(\d,\d{3}) in (\d) at (\d): (\d+) of 256 a pass(?:, the cut at ([.\d]+) s)?", rows[56]["words"])
assert len(times) == len(gate.PACE_RUNS) == 13 and gate.CUT_BY == 2
for (rpm, pace, gear), (r, g, p, share, cut) in zip(gate.PACE_RUNS, times):
    assert (rpm, pace, gear) == (int(r.replace(",", "")), int(p), int(g))
    assert int(share) == gate.y.pace_share(pace, rpm // 40)
    assert (0 < float(cut) <= gate.CUT_BY) if rpm >= 1900 else (rpm == 1600 and not cut)
seconds = [float(t[-1]) if t[-1] else None for t in times]
assert seconds == [1.31, 1.46, 1.63, None, None, 1.11, 1.11, 1.37, 1.56, 1.73, 1.73, 1.73, 1.63]
print("11 timed cases at most 1.73 s, two exempt at 1600 rpm")
