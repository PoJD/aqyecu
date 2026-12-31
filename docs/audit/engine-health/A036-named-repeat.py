#!/usr/bin/env python3
"""A036.8 saved named-weight repeat, independent public-ledger replay.

Usage: python3 -IB A036-named-repeat.py path/to/lab/beside.json
       python3 -IB A036-named-repeat.py path/to/lab/beside.json --expect-draws 12
       python3 -IB A036-named-repeat.py path/to/lab/beside.json --expect-draws 16
No lab imports, raw traces, images or simulation. Default is the pinned
eight-draw checkpoint at a7d32708972ecf120ed3e9a2dbaf0a317c4cadf3;
12 is the interim checkpoint at a42d19ccd4c2ae6f03c80bf9f10293991ee0b43e;
16 is the predeclared final reading, not the implementation's minimum.
"""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from statistics import mean

KEY = "19 20 166 1/3+1"
IDENTITY = (2, "open", 2400)
WEIGHTS = [[2400, 14], [2480, 15], [2560, 14], [2640, 13], [2720, 11]]
PIECES = [[0, 2.5], [14, 8.6], [15, 13], [21, 9.3], [22, 16.7],
          [28, 26.4], [29, 5.5], [30, 23], [31, 15.2], [33, 21.7],
          [34, 27.1], [36, 11.9], [38, 11], [40, 27.9], [41, 27.4]]
PREFIX_SHA256 = "e99768152c22c4a3201a9b4ceef676aa8027465ebf5fd804043547ad4440cb88"
PREFIX12_SHA256 = "e2f1afebe57e967ce55508ada1ebe47020d69d64989f4ffb9ff40cf611fde8a2"
MIN_DRAWS, MIN_BURNS, LIMIT, MULTIPLIER = 8, 10, 0.4, 2.0


def identity(b):
    return b["cylinder"], b["state"], b["rpm"]


def contrast(draws):
    per_speed = [[d[str(rpm)] for d in draws if str(rpm) in d]
                 for rpm, _ in WEIGHTS]
    if not all(per_speed):
        return None
    return sum(weight * mean(ds) for (_, weight), ds in zip(WEIGHTS, per_speed)) / 67


def check(ledger, expected):
    found = ledger[KEY]
    assert len(found["named"]) == len(found["again"]) == 1
    named, repeat = found["named"][0], found["again"][0]
    for b in (named, repeat):
        assert identity(b) == IDENTITY
        assert b["weights"] == WEIGHTS and b["pieces"] == PIECES
    source = next(s for s in found["every_band"] if s.startswith("2 open 2400:"))
    bins = re.findall(r";?\s*(\d+): (\d+)/(\d+)/(\d+) [+-]\d+\.\d+", source)
    assert [[int(rpm), min(map(int, (a, b, c)))] for rpm, a, b, c in bins] == WEIGHTS
    assert "67 burns in common" in source and "-3.125 (0.733)" in source
    burns, by_speed = repeat["burns"], repeat["by_speed"]
    assert repeat["draws"] == len(burns) == len(by_speed) == expected
    prefix = json.dumps([burns[:8], by_speed[:8]], sort_keys=True,
                        separators=(",", ":"), allow_nan=False)
    assert hashlib.sha256(prefix.encode()).hexdigest() == PREFIX_SHA256
    if expected >= 12:
        prefix12 = json.dumps([burns[:12], by_speed[:12]], sort_keys=True,
                              separators=(",", ":"), allow_nan=False)
        assert hashlib.sha256(prefix12.encode()).hexdigest() == PREFIX12_SHA256
    allowed = {str(rpm) for rpm, _ in WEIGHTS}
    for count, values in zip(burns, by_speed):
        assert isinstance(count, int) and count >= 0
        if values is None:
            assert count < MIN_BURNS
        else:
            assert count >= MIN_BURNS and values and set(values) <= allowed
            assert all(math.isfinite(x) for x in values.values())
    valid = [d for d in by_speed if d]
    support = [sum(str(rpm) in d for d in valid) for rpm, _ in WEIGHTS]
    error = None
    value = None
    answer = "not told"
    if len(valid) >= 2:
        omitted = [contrast(valid[:i] + valid[i+1:]) for i in range(len(valid))]
        if all(x is not None for x in omitted):
            value = contrast(valid)
            error = math.sqrt((len(valid)-1)/len(valid) *
                              sum((x-mean(omitted))**2 for x in omitted))
            if len(valid) >= max(MIN_DRAWS, .9*expected) and min(support) >= MIN_DRAWS:
                if abs(value)-MULTIPLIER*error > LIMIT:
                    answer = "it stands"
                elif abs(value)+MULTIPLIER*error <= LIMIT:
                    answer = "level"
    for field, calculated in (("deg", value), ("err", error)):
        if calculated is None:
            assert repeat[field] is None
        else:
            assert math.isclose(repeat[field], calculated, rel_tol=1e-12, abs_tol=1e-12)
    assert repeat["answer"] == answer
    assert [k for k, v in found["rules"].items() if v != "holds"] == ["B3"]
    assert found["passed"] == (answer == "level")
    print(f"{expected}/16 draws, {len(valid)} valid; paired burns {burns} "
          f"(total {sum(burns)}); per-speed draw support {support}")
    print(f"weighted contrast {value!r} deg, jackknife SE {error!r} deg; "
          f"stored repeat {answer}, B-rule ledger passed={found['passed']}")
    if value is not None:
        print(f"abs(d) +/- 2 SE: [{abs(value)-2*error:.8f}, {abs(value)+2*error:.8f}] deg")
    print("Final protocol reading" if expected == 16 else "INTERIM ONLY; no final protocol decision")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--expect-draws", type=int, choices=(8, 12, 16), default=8)
    args = parser.parse_args()
    check(json.loads(args.ledger.read_text(encoding="utf-8")), args.expect_draws)
