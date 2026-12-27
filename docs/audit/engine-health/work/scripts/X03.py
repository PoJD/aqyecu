"""Offline R6 TRI arithmetic and transcription checks. Run from pinned aqyecu."""
import csv
import runpy
from pathlib import Path

logger = runpy.run_path("tools/displaylog.py")
with Path("../mfd15/tri/S-AQY.TRI").open() as f:
    tri = {r[9]: r for r in csv.reader(f, delimiter=";") if len(r) >= 12}


def tile(name, raw):
    r = tri[name]
    return round(raw * float(r[10]) + float(r[11]), int(r[8]))


with Path("docs/engine-health/display.csv").open() as f:
    rows = list(csv.DictReader(f))
row = rows[-1]
assert len(rows) == 25 and row["time"] == "2026-12-22 03:43"
for digits, firing in [(5555, [128,138,134,128]), (7535, [130,136,134,128]),
                       (7427, [130,135,136,127])]:
    physical = [b + int(d) - 5 for b,d in zip([128,128,138,134], str(digits))]
    assert [physical[i] for i in [0,2,3,1]] == firing
    assert str(digits) in row["note"] and tile("CylConfig", digits+1) == digits
    print(digits, firing)
assert [tile("Learn", v) for v in (0,1,2,11,12)] == [-1,0,1,10,11]
assert tile("CylConfig", 0) == -1 and "Learn 11" in row["note"]
assert tile("Rough3", -50) == -0.5
assert tile("DrvWeakBy", 3) == float(row["weak_by"])
assert logger["reading"]("drv_retard", tile("DrvRetard",0)) == row["drv_retard"] == ""
for key,raw in [("Adapt1",121), ("Adapt2",138)]:
    assert tile(key,raw) == float(row[key.lower()])
    for v in (tile(key,0), -100.8):
        print(key, v, repr(logger["reading"](key.lower(),v)))
print("Adaptation entries below -100", sum(float(r[k] or 0)<-100 for r in rows
                                           for k in ("adapt1","adapt2")))
