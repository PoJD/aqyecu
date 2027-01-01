"""A037 round 2. Inject the saved desk timings into synthetic reader traces."""
import json
import re
from pathlib import Path

import liftscan
from test_liftscan import drive

sha = "44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0"
gate = json.loads(Path("ecu/preflash.json").read_text())[sha]
dash, = [c for c in gate["checks"] if c["check"] == "the dashpot's pace at a release"]
times = re.findall(r"2,050 in 3 at (\d): [^;]*?the cut at (\d\.\d+) s", dash["words"])
assert times == [("0", "1.37"), ("1", "1.56"), ("2", "1.73")]


def inject(step, when, hold):
    rows, loss = drive(gear=3, kmh=2050 / liftscan.revmatch.RATIOS[3])
    for i, row in enumerate(rows):
        tick = round((row[0] - 2) * 100)
        if tick >= 0:
            rows[i] = (*row[:2], 35 if tick < hold else 60,
                       0 if when <= tick < hold else 30, *row[4:])
    result, = liftscan.releases(rows, loss, pace=[(1.9, step), (2.1, step)])
    assert result["pace"] == step and result["gear"] == 3
    assert result["kind"] == "gear" and liftscan.planned([result])
    return result


for hold in (150, 220):
    sample = [inject(int(p), round(float(t) * 100), hold) for p, t in times]
    cuts = [None if r["cut"] is None else round(r["cut"], 2) for r in sample]
    assert cuts == ([1.37, None, None] if hold == 150 else [1.37, 1.56, 1.73])
    assert len({r["kick"] for r in sample}) == 1
    sample.append(inject(2, 999, 230))
    summary = liftscan._cuts(sample)
    assert ("2 let go under" in summary) == (hold == 150)
    assert "1 longer and none" in summary
    assert ("latest 1.37" if hold == 150 else "latest 1.73") in summary
    print(hold / 100, cuts, summary)
