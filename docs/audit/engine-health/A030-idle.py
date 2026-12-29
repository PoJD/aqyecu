"""Read-only follow-up on 4d2d606 with canfuel 498b784a alongside.
Run from the root using python3 -I docs/audit/engine-health/A030-idle.py.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path("tools").resolve()))
import idleair
import idledips
import livepage


def replay(n):
    path, = Path("test/fixtures").glob(f"{n}_*_z1.txt")
    normal, gap = livepage.State(), livepage.State()
    converter = idledips.TelTrack()
    digits, kept, omitted = set(), [], 0
    for t, frame in idleair.frames(path):
        cid, d = frame.can_id, frame.data
        page = cid == 0x6B6 and d[0] >> 4 == 2
        if not page and cid not in (0x280, 0x288, 0x1A0, 0x6B2):
            continue
        normal.feed(frame, t)
        if n == 159:
            if page and 711.650 < t < 721.650:
                omitted += 1
            else:
                gap.feed(frame, t)
        if not page:
            continue
        a = normal.air
        coolant = None if a.coolant is None else 75 * a.coolant - 4800
        converter._air(d, a.since is not None, coolant)
        digits.add(converter.learn() // 100 % 10)
        if n == 159 and 711.650 <= t <= 721.650:
            kept.append(t)
    print(n, "changes", normal.air.changes, "converter digits", sorted(digits))
    assert digits == {2}
    if n == 158:
        assert normal.air.state()["reset"] and normal.learn(t)["digits"][1] == 1
        assert normal.air.basis == "fresh" and not normal.air.learnt
    else:
        for state in (normal, gap):
            assert [row[0] for row in state.air.changes if row[1:3] == (True, "idle")] == [721.65]
            assert state.learn(t)["digits"][1] == 2
        assert len(kept) - omitted == 2
        print("159 in-band pages", len(kept), "omitted in simulated gap", omitted,
              "gap verdict changes", gap.air.changes)
        assert normal.air.word == -2755 and 2755 - 2048 == 707


if __name__ == "__main__":
    replay(158)
    replay(159)
