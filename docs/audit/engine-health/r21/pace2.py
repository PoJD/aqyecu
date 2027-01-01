"""A037.2 at 49efcd2b. From the repository root with sibling canfuel, PYTHONPATH=tools:ecu python3 -B."""
import json
import re
import runpy
from pathlib import Path
from unittest.mock import patch

r1 = runpy.run_path("docs/audit/engine-health/r21/pace-r1.py")
old, ls, report = (r1[k] for k in ("old", "ls", "report"))
for name in ("cohort", "coverage", "flat"):
    r1[name]()

r, = ls.releases(*old["test"].drive())
rows = [dict(r, gear=g, pace=p, rpm=2200, kick=k+i) for p in (0, 1)
        for g, k in [(3, 100+50*p), (4, 100-25*p)] for i in (-1, 0, 1)]
assert "x 0.99" in report(rows).splitlines()[-2]
for j in range(0, 12, 3):
    for n in (1, 3):
        assert "not enough" in report(rows[:j]+rows[j+n:]).splitlines()[-2]
for g in (3, 4):
    assert "not enough" in report([dict(x, kick=50) if x["gear"] == g else x for x in rows]).splitlines()[-2]


def event(at, hold, before=4000, after=4000):
    # Shift the same 10 ms trace, keep b1 nonzero and reopen after hold ms.
    tune, Frame = old["tune"], old["Frame"]
    seq = [old["status"]()]
    seq += tune(at-before-40, 1) + tune(at+after-40, 1)
    for f in old["frames"](brake=False):
        data = bytearray(f.data)
        if f.can_id == 0x280:
            data[1] = max(1, data[1])
            if f.ts_ms >= 5000+hold:
                data[5] = 60
        seq.append(Frame(f.ts_ms+at-5000, f.can_id, bytes(data)))
    with patch.object(ls.canlog, "parse_file", return_value=sorted(seq, key=lambda x:x.ts_ms)), \
            patch.object(ls, "over", return_value=[(at/1000, 100.)]):
        (x,), ((step, _),) = ls.scan("synthetic")
    assert x["kind"] == "gear" and x["cut"] is None and x["pace"] == step
    return x


for a, b in [(4000, 4000), (4001, 4000), (4000, 4001)]:
    assert event(5000, 2200, a, b)["pace"] == (1 if max(a,b) <= 4000 else None)
# Observations on this pin, not the desired behaviour. In each pair only the origin changes.
for at, planned, short, pace in [(5000, True, False, 1), (6000, True, True, 1),
                                 (6530, False, False, 1), (5050, True, False, None)]:
    x, y = event(at, 1500), event(at, 2200)
    assert bool(ls.planned([x])) == planned and ("under" in ls._cuts([y])) == short
    assert x["pace"] == y["pace"] == pace
    judged = report(rows[:-1] + [dict(x, kick=76)]).splitlines()[-2]
    assert ("x 0.99" in judged) == (planned and pace == 1)
    print(at, x["held"], bool(ls.planned([x])), y["held"], ls._cuts([y]), "pace", y["pace"])
for h in (2190, 2210):
    assert ("under" in ls._cuts([event(6000, h)])) == (h < 2200)

sha = "44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0"
gate = json.loads(Path("ecu/preflash.json").read_text())[sha]
d, = [c for c in gate["checks"] if c["check"] == "the dashpot's pace at a release"]
assert gate["format"] == 21 and d["run"] and d["passed"]
cases = re.findall(r"([0-9,]+) in (\d) at (\d): \d+ of 256 a pass(?:, the cut at ([.\d]+) s)?", d["words"])
times = {(int(rpm.replace(",", "")), int(p), int(g)): float(t) if t else None for rpm,g,p,t in cases}
from preflash import PACE_RUNS
assert len(cases) == len(times) == 13 and set(times) == set(PACE_RUNS)
assert {k for k,t in times.items() if not t} == {(1600, 0, 4), (1600, 2, 4)}
timed = [t for k,t in times.items() if k[0] >= 1900]
assert len(timed) == 11 and min(timed) == 1.11 and max(timed) == 1.73
print("Saved desk times in seconds (rpm, pace, gear)", times)
