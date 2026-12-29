"""Reproduce the R18 onset curve and check two below-floor examples.
Run from the root with NumPy and canfuel alongside. Uses the lab's temporary cache.
"""
import sys
from pathlib import Path
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("lab").resolve()))
import pulls
import tables
import idleair
import m59img
import m59tune


def boundary():
    cells = m59img.own_tune(18)[1]

    def steps(rpm, a6):
        return tuple(m59tune.cyl_step(cells, c, rpm // 40, a6) for c in range(1, 5))

    for rpm in (3240, 3280, 3360, 3400, 3600, 3720, 3760, 3800, 4000):
        first = [next((a for a in range(256) if steps(rpm, a)[0] == k), None) for k in (1, 2)]
        print(rpm, "first A6 for +1 and +2", first)
    assert steps(3400, 120) == (0, 0, 0, 0)
    for rpm, a6 in ((3280, 135), (3360, 130), (3400, 128), (3720, 120), (4000, 117)):
        assert steps(rpm, a6) == (1, -1, 0, 1) and steps(rpm, a6 - 1)[0] == 0


def example(n, start, count):
    d = pulls.table_of(n)
    selected = (d["t"] >= start - .0001) & (d["t"] < start + count * .5 - .0001)
    times = d["t"][selected]
    assert len(times) == count and np.allclose(times, start + .5 * np.arange(count), rtol=0, atol=.0001)
    for c, value in enumerate((1, -1, 0, 1), 1):
        assert np.all(d[f"own{c}"][selected] == .75 * value)
        assert not d[f"knock{c}"][selected].any()
    throttle = []
    for t, frame in idleair.frames(tables.find(n)):
        if t >= times[-1] + .5:
            break
        if t >= times[0] and frame.can_id == 0x280:
            throttle.append(frame.data[5])
    rpm, load = d["rpm"][selected], d["load"][selected]
    print(n, times, "rpm", rpm, "A6", load, "throttle", min(throttle), max(throttle))
    assert max(throttle) < pulls.FLOOR
    if n == 159:
        assert max(rpm) < 3400
    else:
        assert max(load) < 120


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    boundary()
    example(159, 1340.750, 1)
    example(161, 781.756, 6)
