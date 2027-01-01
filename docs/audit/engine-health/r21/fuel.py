"""A037 round 1. Run from repository root with PYTHONPATH=ecu:tools and python3 -B."""
import json
from pathlib import Path

import m59img
import liftscan as reader

releases = json.loads(Path("ecu/tel_releases.json").read_text())
assert releases["21"]["sha256"] == "44c4f586305c08a7fb5f5160d6fac9b9ecf9e2523eccff0bd6b0f306057499d0"
old, new = [m59img.RECIPES[releases[i]["recipe"]]["cells"] for i in ("20", "21")]
delta = {k: new.get(k) for k in old.keys() | new.keys() if old.get(k) != new.get(k)}
expected = {0xAE01: (60, 40), 0xAE02: (60, 40), 0xAE06: (60, 40),
            0xAE07: (60, 40), 0xAE0B: (50, 40), 0xAE0C: (50, 40)}
assert delta == {**expected, 0xA1F0: (12, 6), 0xA1F1: (14, 6)}
assert not expected.keys() & old.keys()
print("Warm wait change (ms), gears 2/3/4:", [(b-a)*20 for a,b in list(expected.values())[::2]])

# Illustrative timing inputs from the response, not ECU observations.
def read(held, when):
    row = {"held": held}
    n = 100
    v = [0.0] * 400
    v[n+79], v[n+108] = -60, 35
    b1 = [int(i < n + round(when * 100)) for i in range(len(v))]
    reader._in_gear(row, n, v, v, b1, v)
    return row["kick"], row["cut"]


for when in (1.39, 1.56, 1.73):
    short, long = read(1.5, when), read(2.2, when)
    assert short[0] == long[0] == 95
    assert round(long[1], 2) == when
    assert (round(short[1], 2) == when if when < 1.5 else short[1] is None)
    print("Injected cut, observed at 1.5 and 2.2 s holds:", when, short[1], long[1])
