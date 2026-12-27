"""Run from the root at f6a53a7, with canfuel bc510a3 alongside.

Synthetic frames through the live reader. The last two tests assert the
observations at the reviewed revision. Change them when testing a fix.
"""
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, "tools")
import test_livepage as lp


def page(x, b, k):
    """One position in a one-record, one-slot round. Use A024's two fixtures."""
    if k == 0:
        data = dict(fault_part=0, fault_code=0x0304 if b else 0x1240,
                    fault_state=65, fault_count=1, fault_obd=1)
    elif k == 1:
        data = dict(fault_part=1, first_time=3, first_a=10, first_b=20)
    elif k == 2:
        data = dict(fault_part=2, fault_entry=21 if b else 7,
                    last_time=3, last_a=10, last_b=20)
    else:
        pos = (k - 3) * 5
        data = dict(fault_part=3, slot=0, chunk=k - 3, slots=1, thrown=0,
                    slot_bytes=(x.OTHER if b else x.SLOT)[pos:pos+5])
    x.page(faults=1, fault_i=0, **data)


def displayed(x):
    return [(r["code"], r["freeze"] and r["freeze"]["rpm"]) for r in x.shown()]


def established():
    for mask in range(128):
        x = lp.TheFaultsTile()
        x.state()
        for turn in range(5):
            for k in range(7):
                if turn == 2 and (mask >> k) & 1:
                    x.t += .36
                    continue
                page(x, turn >= 2, k)
                for code, rpm in displayed(x):
                    assert rpm in (None, {"P0304": 840, "P1240": 998}[code]), mask
            if turn == 1:
                assert displayed(x) == [("P1240", 998)]
        assert displayed(x) == [("P0304", 840)], mask
    print("Established A to B, first B round loss masks passed: 128/128")


def incomplete():
    def attempt(losses):
        x = lp.TheFaultsTile()
        x.state()
        for turn in range(3):
            for k in range(7):
                if (turn, k) in losses:
                    x.t += .36
                else:
                    page(x, turn > 0, k)
        return x

    lost = {(0, 2), (1, 0), (2, 0)}
    x = attempt(lost)
    print("A025.1", round(x.t, 2), displayed(x))
    assert displayed(x) == [("P1240", 840)]
    for restore in sorted(lost):
        assert ("P1240", 840) not in displayed(attempt(lost - {restore}))
    page(x, True, 0)
    print("Next code", round(x.t, 2), displayed(x))
    assert displayed(x) == [("P0304", None)]


def age():
    y = lp.TheTuning()
    y.setUp()
    y.st.feed(lp.canlog.Frame(0, 0x6B2, bytes(lp.m59tel.state6(
        (129, 138, 130, 127), lp.m59tel.SRC_IMAGE, 14, 0, True))), 0.0)
    y.record(release=14)
    y.put(lp.m59bus.REST, page=9, trial_now=49, trial_block=0)
    for k in range(1001):
        y.engine(2300, 55)
        if k in (100, 500, 980, 1000):
            s = y.st.snapshot(y.t)
            t, law = s["tune"], y.st.law(y.t)
            print("A025.2", round(y.t, 2), s["rpm"], t["lost"], law["lost"], t["fuel_step"])
            assert t["lost"] == law["lost"] == (k == 1000)
            assert t["fuel_step"] == [1, 2, -1, -2]


if __name__ == "__main__":
    established()
    incomplete()
    age()
