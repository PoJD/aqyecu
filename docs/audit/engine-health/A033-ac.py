"""Recheck A032.2 at 2dfad2a with canfuel alongside. Read-only."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import runpy
import sys

sys.dont_write_bytecode = True
previous = runpy.run_path(str(Path(__file__).with_name("A032-ac.py")))
air, check = previous["air"], previous["check"]


class Before(air.Track):
    """The state handler at 1d2b48d."""
    def states(self, c5):
        self.c5 = c5


def compare(n):
    path, = Path("test/fixtures").glob(f"{n}_*_z1.txt")
    old, new = Before(), air.Track()
    pages = on = 0
    for t, frame in air.frames(path):
        if frame.can_id not in (0x280, 0x1A0, 0x288, air.m59tel.CAN_ID3, air.m59tel.CAN_ID2):
            continue
        if frame.can_id == air.m59tel.CAN_ID2 and frame.data[0] & 7 == 1:
            pages += 1
            on += bool(frame.data[6] & air.AC_ON)
        air.feed(old, t, frame)
        air.feed(new, t, frame)
    assert old.changes == new.changes and old.state() == new.state(), n
    return n, pages, on


def revoke(track, gap):
    """Start confirmed, then interrupt the sixty-second run below the band."""
    track.engine(3200, 30)
    track.speed(0)
    track.temperature(air.WARM_RAW)
    for n in range(2000):
        on = 875 <= n < 885
        for page in (1, 2):
            if on and page == 2 and gap:
                continue
            fields = dict(idle_c5=0x67 if on else 0x26, idle_learnt=air.RESET - 2048,
                          idle_reg=air.RESET - (100 if n < 500 else 1200))
            data = air.m59tel.encode2((8 * n + page) % 16, fields)
            ms = n * 80 + page * 10
            air.feed(track, ms / 1000, air.canlog.Frame(ms, air.m59tel.CAN_ID2, data))
            if on:
                assert track.learnt and track.basis == "idle"
    return next(t for t, learnt, basis, *_ in track.changes if not learnt and basis == "idle")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    for gap in (False, True):
        for switch in (False, True):
            old, new = (check(cls(), switch, gap) for cls in (Before, air.Track))
            print("Confirm, A/C", switch, "gap", gap, "before", old, "after", new)
            assert old == (54.82 if switch and not gap else 30.02)
            assert new == (54.82 if switch else 30.02)
        old, new = (revoke(cls(), gap) for cls in (Before, air.Track))
        print("Revoke, gap", gap, "before", old, "after", new)
        assert new == 150.82
        # A floating-point subtraction at 100.020 can defer the old verdict one page.
        assert (100.02 <= old <= 100.10) if gap else (old == new)
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(compare, range(92, 117)))
    assert sum(pages for _, pages, _ in results) == 315778
    assert [(n, on) for n, _, on in results if on] == [(99, 1342)]
    print(len(results), "unchanged histories and final states")
