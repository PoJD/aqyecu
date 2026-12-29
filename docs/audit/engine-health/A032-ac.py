"""Offline gate test for legacy 0x6B1 at f9c3575. Synthetic replay plus a scan of legacy fixtures."""
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("tools").resolve()))
import idleair as air


class OnState(air.Track):
    """Control ending an idle as soon as page 1 shows the A/C on."""
    def states(self, c5):
        super().states(c5)
        if c5 & air.AC_ON:
            self._left("ac")


def check(track, switch, gap):
    track.engine(3200, 30)
    track.speed(0)
    track.temperature(air.WARM_RAW)
    for n in range(750):
        # Page 1 every 80 ms, page 2 ten milliseconds later.
        window = 300 <= n < 310
        on = switch and window
        words = dict(idle_reg=air.RESET - 100, idle_learnt=air.RESET - 2048)
        if n < 200:
            words = dict(idle_reg=air.RESET - 2400, idle_learnt=air.RESET)
        for page, data in ((1, dict(idle_c5=0x67 if on else 0x26)), (2, words)):
            if window and gap and page == 2:
                continue
            ms = n * 80 + page * 10
            payload = air.m59tel.encode2((8 * n + page) % 16, data)
            frame = air.canlog.Frame(ms, air.m59tel.CAN_ID2, payload)
            air.feed(track, ms / 1000, frame)
    assert track.changes[0][1:3] == (False, "fresh")
    return next(t for t, learnt, basis, *_ in track.changes if learnt and basis == "idle")


def recorded():
    # Only the order of the two page types matters here. Match SLCAN data
    # directly to avoid decoding unrelated traffic across the 25 old files.
    episodes = []
    total = 0
    for n in range(92, 117):
        path, = Path("test/fixtures").glob(f"{n}_*_z1.txt")
        current = None
        for match in re.finditer(rb"t6[Bb]18([0-9A-Fa-f]{16})", path.read_bytes()):
            data = bytes.fromhex(match[1].decode())
            page = data[0] & 7
            if page == 1:
                total += 1
                if data[6] & air.AC_ON:
                    if current is None:
                        current = [n, 0, False]
                        episodes.append(current)
                    current[1] += 1
                else:
                    current = None
            if page == 2 and current is not None:
                current[2] = True
    print("Page 1 count", total, "A/C episodes [capture, on pages, saw page 2]", episodes)
    assert total == 315778 and episodes == [[99, 1342, True]]


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    for switch in (False, True):
        for gap in (False, True):
            seen = check(air.Track(), switch, gap)
            control = check(OnState(), switch, gap)
            print("A/C on", switch, "missing page 2s", 10 * gap, "current", seen, "control", control)
            assert seen == (54.82 if switch and not gap else 30.02)
            assert control == (54.82 if switch else 30.02)
    recorded()
