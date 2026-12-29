"""Read-only A030.4 replay at 15d6377, with canfuel 498b784a alongside.
Run from the root with python3 -I docs/audit/engine-health/A031-idle.py.
Only the specified 0x6B6 pages are omitted, in memory. All pedal frames survive.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("tools").resolve()))
import idleair as air


class Prior(air.Track):
    def page(self, *args):
        self.at = None  # disable only the new inter-page gap comparison
        return super().page(*args)


class PedalControl(air.Track):
    def engine(self, rpm_q4, throttle):
        super().engine(rpm_q4, throttle)
        if throttle > air.THROTTLE_REST:
            self.since = None
            self.recent.clear()
            self._unread("pedal")


def replay(n):
    path, = Path("test/fixtures").glob(f"{n}_*_z1.txt")
    # Open intervals in adapter milliseconds, both endpoints kept.
    cases = {"intact": (air.Track(), 0, 0), "prior": (Prior(), 0, 0)}
    if n == 159:
        cases.update({
            "original_gap": (air.Track(), 711650, 721650),
            "one_page": (air.Track(), 690451, 691251),
            "long_gap": (air.Track(), 690451, 695250),
            "control_intact": (PedalControl(), 0, 0),
            "control_one": (PedalControl(), 690451, 691251),
        })
    omitted = dict.fromkeys(cases, 0)
    pedal = []
    for t, frame in air.frames(path):
        cid, d = frame.can_id, frame.data
        page = cid == 0x6B6 and d[0] >> 4 == 2
        if not page and cid not in (0x280, 0x288, 0x1A0, 0x6B2):
            continue
        ms = round(1000 * t)
        if n == 159 and cid == 0x280 and 690451 < ms < 691251 and d[5] > air.THROTTLE_REST:
            pedal.append((ms, d[5]))
        for name, (track, lo, hi) in cases.items():
            if page and lo < ms < hi:
                omitted[name] += 1
            else:
                air.feed(track, t, frame)
    confirmed = {}
    for name, (track, _, _) in cases.items():
        times = [t for t, ok, basis, *_ in track.changes if ok and basis == "idle"]
        confirmed[name] = times[0] if times else None
        print(n, name, "omitted", omitted[name], "first confirmed", confirmed[name])
    if n == 148:
        assert round(confirmed["prior"], 1) == 30.6 and confirmed["intact"] == 37.433
    if n == 158:
        current = cases["intact"][0]
        assert not current.learnt and current.basis == "fresh" and confirmed["intact"] is None
    if n == 159:
        print("above-rest pedal samples", len(pedal), "first/last ms", pedal[0][0], pedal[-1][0],
              "max", max(v for _, v in pedal), "threshold", air.THROTTLE_REST)
        assert confirmed["prior"] == confirmed["intact"] == 721.650
        assert omitted["original_gap"] == 24 and confirmed["original_gap"] == 732.049
        assert omitted["one_page"] == 1 and omitted["long_gap"] == 10
        assert confirmed["one_page"] == confirmed["long_gap"] == 705.650
        assert confirmed["control_one"] == confirmed["control_intact"] == 721.650


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    for capture in (148, 158, 159):
        replay(capture)
