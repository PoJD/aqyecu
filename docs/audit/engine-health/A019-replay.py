"""A019. Run with python3 -I from the reviewed aqyecu root. Stored scores only."""
from pathlib import Path
import json

air, burn = [json.loads(Path("lab", name + "-net.json").read_text())
             for name in ("air", "burn")]
train, test = map(set, (air["learnt_from"], air["tested_on"]))
assert train.isdisjoint(test)
print("air listed train and test IDs", len(train), sorted(test))
for model in ("a map", "the network"):
    score = air["score"][model]
    rows = [score[k]["rows"] for k in ("idle", "part throttle", "open")]
    n = sum(rows)
    assert n == score["all"]["rows"] == air["rows"]["tested"]
    print(model, rows, [round(100*x/n, 2) for x in rows], score["all"]["median_pct"])
s = burn["score"]
assert set(map(int, s["by_capture"])) == set(burn["learnt_from"])
assert len(s["by_capture"]) == s["captures"] == 17
wins = [sum(x > 0 for x in col) for col in zip(*s["by_capture"].values())]
assert wins == s["better_on"]
print("burn positive folds", wins, "of", s["captures"])
