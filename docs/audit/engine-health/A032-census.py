"""Compare complete idle verdict histories before and after the A031.1 change.
Run from the root of f9c3575 with canfuel alongside and Python assertions enabled.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("tools").resolve()))
import idleair as air


class PageOnly(air.Track):
    """Previous gate sampling. Track.page still checks all gates at each page."""
    def engine(self, rpm_q4, throttle):
        self.rpm_q4, self.throttle = rpm_q4, throttle

    def speed(self, mmh):
        self.speed_mmh = mmh


def compare(n):
    path, = Path("test/fixtures").glob(f"{n}_*_z1.txt")
    old, new = PageOnly(), air.Track()
    for t, frame in air.frames(path):
        if frame.can_id in (0x280, 0x1A0, 0x288, air.m59tel.CAN_ID3, air.busframes.REST, air.m59tel.CAN_ID2):
            air.feed(old, t, frame)
            air.feed(new, t, frame)
    return n, [row[:3] for row in old.changes], [row[:3] for row in new.changes]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Enable assertions")
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(compare, range(92, 162)))
    for n, old, new in results:
        if old != new:
            print(n, old, "->", new)
    print("Compared", len(results), "captures")
    changed = {n: (old, new) for n, old, new in results if old != new}
    assert set(changed) == {134, 144}
    for n, first, before, after in ((134, 101.025, 1435.578, 1500.733),
                                     (144, 46.889, 763.608, 780.888)):
        expected = ([(first, False, "fresh"), (before, True, "idle")],
                    [(first, False, "fresh"), (after, True, "idle")])
        assert changed[n] == expected
