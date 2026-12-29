"""Read-only A031.1 replay on f9c3575, with canfuel 498b784a alongside.
Run from the root with python3 -I docs/audit/engine-health/A032-idle.py.
Only the specified 0x6B6 pages are omitted, in memory. All pedal frames survive.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("tools").resolve()))
import idleair as air


class Prior(air.Track):
    """15d6377's behavior between slow pages, with its four-second gap limit."""
    def engine(self, rpm_q4, throttle):
        self.rpm_q4, self.throttle = rpm_q4, throttle

    def speed(self, mmh):
        self.speed_mmh = mmh


def replay(n):
    path, = Path("test/fixtures").glob(f"{n}_*_z1.txt")
    # Open intervals in adapter milliseconds, both endpoints kept.
    cases = {"intact": (air.Track(), 0, 0), "prior": (Prior(), 0, 0)}
    if n == 159:
        cases.update({
            "original_gap": (air.Track(), 711650, 721650),
            "one_page": (air.Track(), 690451, 691251),
            "long_gap": (air.Track(), 690451, 695250),
            "prior_long": (Prior(), 690451, 695250),
            "prior_one": (Prior(), 690451, 691251),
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
        assert confirmed["prior"] == confirmed["intact"] == 37.433
    if n == 158:
        current = cases["intact"][0]
        assert not current.learnt and current.basis == "fresh" and confirmed["intact"] is None
    if n == 159:
        print("above-rest pedal samples", len(pedal), "first/last ms", pedal[0][0], pedal[-1][0],
              "max", max(v for _, v in pedal), "threshold", air.THROTTLE_REST)
        assert confirmed["prior"] == confirmed["intact"] == 721.650
        assert omitted["original_gap"] == 24 and confirmed["original_gap"] == 732.049
        assert omitted["one_page"] == 1 and omitted["long_gap"] == 10
        assert confirmed["prior_one"] == confirmed["prior_long"] == 705.650
        assert confirmed["one_page"] == 721.650 and confirmed["long_gap"] == 725.649


def edges():
    """One interruption between pages, just before a verdict in either direction."""
    # The limits themselves are still idle. A 0x1A0 with status 0x41 is ignored.
    engine = (0x280, "00 00 80 0C 00 26 00 00")  # 800 rpm, throttle 38
    speed = (0x1A0, "00 40 14 00 00 00 00 00")   # raw 20, at the tracker limit
    tests = {
        "pedal": (0x280, "00 00 80 0C 00 27 00 00"),
        "stopped": (0x280, "00 00 00 00 00 26 00 00"),
        "moving": (0x1A0, "00 40 15 00 00 00 00 00"),
        "ignored": (0x1A0, "00 41 15 00 00 00 00 00"),
    }
    for event, pulse in tests.items():
        for learnt in (False, True):
            tr = air.Track()
            tr.image(18)

            def send(ms, cid, hexdata):
                air.feed(tr, ms / 1000, air.canlog.Frame(ms, cid, bytes.fromhex(hexdata)))

            send(0, *engine)
            send(0, *speed)
            send(0, 0x288, "00 B2 00 00 00 00 00 00")
            good = "20 00 80 00 78 26 00 00"
            low = "20 FF 7B 00 78 26 00 00"
            # Confirm first for the revocation cases, then go one count below -1024.
            due = 90400 if learnt else 30000
            for ms in range(0, due, 400):
                send(ms, 0x6B6, low if learnt and ms > 30000 else good)
            assert tr.learnt == learnt
            send(due - 300, *pulse)
            if event != "ignored":
                assert tr.hold == event and tr.since is None and not tr.recent
                assert tr.inside is None and tr.below is None and tr.learnt == learnt
            send(due - 200, *engine)
            send(due - 100, *speed)
            expected = due if event == "ignored" else due + (80000 if learnt else 30000)
            for ms in range(due, expected + 1, 400):
                send(ms, 0x6B6, low if learnt else good)
                assert tr.learnt == (learnt if ms < expected else not learnt)
    print("8 transition checks passed")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    edges()
    for capture in (148, 158, 159):
        replay(capture)
