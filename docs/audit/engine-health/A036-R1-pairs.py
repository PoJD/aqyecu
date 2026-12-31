"""A036.7–9 round 1. Run from the repository root with python3 -IB.
Read-only. Only public functions and synthetic data, no images or drive simulation.
"""
import io
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path("lab").resolve()))
import beside as b
import drive
from test_beside import burns

STATE = np.full(3000, drive.STATES.index("open"))


def trace(low, high, angles, front=0.0):
    got = {k: np.zeros(len(STATE)) for k in (*b.FLOOR, "v")}
    got["front"][0] = front
    got["rpm"] = np.where(np.arange(len(STATE)) < low * 5, 2440, 2680)
    j = np.arange(low + high)
    got["burns"] = np.column_stack((j * 0.05 + 0.001, np.full(len(j), 2),
                                    np.where(j < low, *angles), np.ones(len(j))))
    return got


def row(*runs):
    return STATE, *((g, 0, []) for g in runs)


def initial(*runs):
    rows = [row(*runs)]
    told = b.tell(rows)
    bands, _ = b.sparks(told["burns"], [])
    found = dict(capture=166, piece_s=30, skip=0, every=1, expected=[],
                 named=b.named(rows, bands), rules=b.judge(told))
    assert found["rules"]["B0"] == "holds"
    return found, bands


def repeat(found, old, new):
    # Substitute synthetic traces only at the data boundary. No workers or files.
    def back(pool, work):
        for got, *_ in work:
            yield None, None, got, 0, []
    with patch.object(b, "ProcessPoolExecutor"), \
         patch.object(drive, "pieces", return_value=([(None, 0, 3000)], {})), \
         patch.object(drive, "state_of", return_value=STATE), patch.object(drive, "back", back):
        return b.again(old, new, found, draws=8, jobs=1, out=io.StringIO())


def controls():
    car = drive.make(mixture=False)
    for quiet in (True, False):
        count = 0
        for seed in range(1, 19):
            e = car(seed)
            e.free, e.quiet = True, quiet
            hits = sum(e.scatter(i % 4) != (0., 0.) for i in range(100))
            assert e.scattered == hits
            count += hits
        assert count == (0 if quiet else 1800)
        print("quiet", quiet, "nonzero scatter", count, "/1800")
    x = trace(50, 50, (12, 12))
    z = trace(50, 50, (12, 12), 0.01)
    for n in (8, 9):
        told = b.tell([row(x, x, z)] * n + [row(x, x, x)] * (10 - n))
        held = b.judge(told)["B0"] == "holds"
        assert told["differ"] == [n, 10] and held == (n == 9)
        assert np.array_equal(told["burns"][0], told["burns"][2])
        print("B0", n, "/10 changed by one front sample, holds", held)
    return told


def repeats():
    for m in (1, 2):
        x = trace(20 * m, 60 * m, (12, 18))
        y = trace(60 * m, 20 * m, (15, 21))
        f, bands = initial(x, y, trace(20 * m, 60 * m, (12, 18), 0.01))
        assert len(bands) == m - 1
        assert b.passed(f["rules"]) == (m == 1)
        if m == 2:
            assert bands[0].burns == 80 and bands[0].deg == 3.
            band = f["named"][0]
            assert band["pieces"][0][0] == 0
            assert b.one_draw(b.burns_of(STATE, x), b.burns_of(STATE, y), band, []) == (80, 3.)
            out, = repeat(f, x, y)
            assert out["answer"] == b.STANDS and out["differences"] == [3.] * 8
            assert not b.passed(f["rules"], [band], [out])
        print("B3 +3/+3, common", 40 * m, "bands", len(bands), "initial", f["rules"]["B3"])
    a = burns((20, 2440, 12), (60, 2680, 18))
    c = burns((60, 2440, 15), (20, 2680, 21))
    assert b.one_draw(a, c, band, []) == (40, 3.)
    c[c[:, 3] == 2680, 1] = 18.001
    spec = "2 open 2400-2480 = +3"
    n, d = b.one_draw(a, c, band, [(spec, b.expectation(spec))])
    assert n == 20 and np.isclose(d, 0.001)
    for n in (9, 10):
        small = burns((n, 2440, 12))
        assert b.one_draw(small, small, band, []) == (n, None if n == 9 else 0.)
    for data in ([], [0.], [0., np.nan], [0.] * 7, [None] * 8, [0.] * 8 + [None] * 2):
        assert b.answer(data)[2] == b.UNTOLD
    assert b.answer([0.] * 9 + [None])[2] == b.LEVEL
    x = trace(50, 50, (12, 12))
    y = trace(50, 50, (15, 9))
    f, (band,) = initial(x, y, trace(50, 10, (12, 12), 0.01))
    assert (band.burns, band.deg, band.err) == (60, 2., 0.)
    assert band.bins == [(2400, [50, 50, 50], 3.), (2640, [50, 50, 10], -3.)]
    assert not b.passed(f["rules"])
    # Preserve the initial weights as a positive control.
    control = repeat(f, trace(50, 10, (12, 12)), trace(50, 10, (15, 9)))
    assert control[0]["differences"] == [2.] * 8 and control[0]["answer"] == b.STANDS
    again = repeat(f, x, y)
    item, = again
    assert item["burns"] == [100] * 8 and item["differences"] == [0.] * 8
    assert item["answer"] == b.LEVEL and b.passed(f["rules"], f["named"], again)
    assert not b.passed(f["rules"], f["named"], [dict(item, cylinder=4)])
    print("B3 +3/-3", band.bins, "initial", band.deg, "eight repeats", item["deg"], item["answer"], "PASSED")


def forecast(told):
    spec = "3 full 5880-6600 load 117- = -1.5"
    expect = [(spec, b.expectation(spec))]
    def c3(*groups):
        return burns(*groups, cylinder=3, state="full", load=120)
    x = c3((50, 6000, 24))
    y = c3((1, 6000, 22.5), (49, 6120, 24))
    z = c3((1, 6000, 24), (49, 6280, 24))
    for base, new, control, n in [(x, y, x, 1), (z, y, z, 1),
                                  (x, c3((50, 6000, 22.5)), c3((49, 6000, 24), (1, 6280, 24)), 49),
                                  (x, c3((50, 6000, 22.5)), x, 50)]:
        data = dict(told, burns=[base, new, control])
        _, (got,) = b.sparks(data["burns"], expect)
        assert got[3:6] == (n, -1.5 if n == 50 else None, [50]*3)
        ok = b.passed(b.judge(data, expect))
        assert ok == (n == 50)
        print("B6", b.shared(n, *got[5:]), "passed", ok)


if __name__ == "__main__":
    told = controls()
    repeats()
    forecast(told)
