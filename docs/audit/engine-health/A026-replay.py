"""From aqyecu f3bc697 with canfuel bc510a3 alongside, run from the root.
Synthetic observations only. The last case describes the reviewed implementation.
"""
from pathlib import Path
import runpy
import sys

sys.dont_write_bytecode = True
fixture = runpy.run_path(str(Path(__file__).with_name("A025-replay.py")))
lp, page, displayed = (fixture[k] for k in ("lp", "page", "displayed"))


def losses():
    fixture["established"]()
    # Partial A then two B rounds. Vary all nine record pages, keep the slots.
    for mask in range(512):
        x = lp.TheFaultsTile()
        x.state()
        for turn in range(4):
            for k in range(7):
                if turn < 3 and k < 3 and mask & (1 << (3*turn + k)):
                    x.t += .36
                    continue
                page(x, turn != 0, k)
                for code, rpm in displayed(x):
                    assert rpm in (None, {"P0304": 840, "P1240": 998}[code]), mask
            if turn == 2 and mask == 76:  # (0,2), (1,0), (2,0)
                print("A025.1", round(x.t, 2), displayed(x))
                assert displayed(x) == [("P1240", None)]
        assert displayed(x) == [("P0304", 840)], mask
    print("Three rounds of record losses: 512/512, recovery in first intact round")


def receiver():
    y = lp.TheTuning()
    y.setUp()
    y.st.feed(lp.canlog.Frame(0, 0x6B2, bytes(lp.m59tel.state6(
        (129, 138, 130, 127), lp.m59tel.SRC_IMAGE, 14, 0, True))), 0.0)
    y.record(release=14)
    y.put(lp.m59bus.REST, page=9, trial_now=49, trial_block=0)
    return y


def sample(y, rpm, frames, expected):
    for _ in range(frames):
        y.engine(rpm, 55 if rpm else 0)
    s = y.st.snapshot(y.t)
    t, law = s["tune"], s["law"]
    print(round(y.t, 2), rpm, t["age"], law["age"], t["lost"], law["lost"])
    assert (t["lost"], law["lost"]) == expected
    return t


def running():
    print("seconds rpm tuning_age setting_age tuning_lost setting_lost")
    y = receiver()
    prev = 0
    for frame in (101, 501, 981, 1001):
        t = sample(y, 2300, frame-prev, (frame > 101,)*2)
        assert t["fuel_step"] == [1, 2, -1, -2]
        prev = frame
    y.record(release=14)
    sample(y, 2300, 1, (False, True))
    y.put(lp.m59bus.REST, page=9, trial_now=49, trial_block=0)
    sample(y, 2300, 1, (False, False))


def thresholds():
    y = receiver()
    y.engine(800, 55)
    start = y.st.engine_since
    assert start is not None
    for heard in (y.st.tune_at, y.st.trial_at):
        assert not y.st._unread(heard, start + 5)
        assert y.st._unread(heard, start + 5.001)
    y.engine(0, 0)
    for heard in (y.st.tune_at, y.st.trial_at):
        assert not y.st._unread(heard, heard + 30)
        assert y.st._unread(heard, heard + 30.001)
    print("Strict thresholds for both readers: 5 s running, 30 s stopped")


def restart():
    y = receiver()
    stamps = y.st.tune_at, y.st.trial_at
    print("No tuning or idle-setting page after initial pair")
    sample(y, 2300, 201, (True, True))
    sample(y, 0, 1, (False, False))
    sample(y, 0, 850, (True, True))
    t = sample(y, 800, 1, (False, False))
    assert t["age"] > 30 and t["record"]["kind"] == "TEMP"
    sample(y, 800, 165, (False, False))
    sample(y, 800, 3, (True, True))
    assert stamps == (y.st.tune_at, y.st.trial_at)


if __name__ == "__main__":
    losses()
    running()
    thresholds()
    restart()
