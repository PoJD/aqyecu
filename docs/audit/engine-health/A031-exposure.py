"""Recheck D21's exposure denominators on 156–161. Run with NumPy and sibling canfuel.
Uses the lab's temporary cache. Set LAB_TABLES to a fresh directory to rebuild it.
"""
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lab"))
import pulls
import m59img
import m59tune


def main():
    captures = range(156, 162)
    d = pulls.gather(captures)
    n, rpm, load, throttle = (d[k] for k in ("capture", "rpm", "load", "throttle"))
    steps = np.column_stack([d[f"own{c}"] for c in range(1, 5)]) / .75
    hits = np.column_stack([d[f"knock{c}"] for c in range(1, 5)])
    assert np.isfinite(load).all() and np.array_equal(steps, steps.round())
    active = (steps != 0).any(axis=1)
    assert np.array_equal(active, (steps > 0).any(axis=1))
    first = steps[:, 0] != 0
    cells = m59img.own_tune(18)[1]
    # Alternative projection on the same row means, using R18's defaults throughout.
    projected = np.array([any(m59tune.cyl_step(cells, c, int(r / 40), int(a))
                              for c in range(1, 5)) for r, a in zip(rpm, load)])

    def seconds(mask):
        return float(np.count_nonzero(mask) * pulls.ROW_S)

    low, light = rpm < 3400, load < 120
    below, part = throttle < pulls.FLOOR, throttle < 150  # row minima
    print(len(n), "in-gear rows. Seconds: all, rpm <3400, A6 <120, min throttle <205, <150")
    for label, rows, expected in (
        ("any cylinder", active, (792, 9.5, 3, 136.5, 15.5)),
        ("any, no cut", active & (d["cut"] == 0), (792, 9.5, 3, 136.5, 15.5)),
        ("cylinder 1", first, (784.5, 7.5, 3, 131.5, 15)),
        ("R18 projection", projected, (788.5, 6, 3, 136.5, 15.5)),
    ):
        result = tuple(seconds(rows & band) for band in (rows, low, light, below, part))
        print(label, result, "by capture", [seconds(rows & (n == i)) for i in captures])
        assert result == expected

    assert not hits[active & (low | light | part)].any()
    assert tuple(hits[active & below].sum(axis=0)) == (2, 1, 2, 2)
    extra = active & ~first
    assert (n[extra] == 160).all() and (steps[extra] == [0, -1, 0, 1]).all()
    assert not hits[extra].any() and seconds(extra) == 7.5
    assert not (projected & ~active).any() and (n[active & ~projected] == 156).all()
    for capture, start in ((159, 1340.750), (160, 493.250), (161, 781.756)):
        (j,) = np.flatnonzero((n == capture) & (abs(d["t"] - start) < .0001))
        print(capture, start, "rpm, A6, min throttle, steps",
              round(float(rpm[j]), 2), round(float(load[j]), 2),
              int(throttle[j]), steps[j].astype(int).tolist())


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    main()
