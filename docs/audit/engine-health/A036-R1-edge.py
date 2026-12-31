#!/usr/bin/env python3
"""A036.1 and A036.2 at f549d0f5. Run from the repository root with python3 -IB.
Public page assembly, one synthetic RAM record and simulated frame times.
No original image, factory filing, real restart or vehicle connection.
"""
import json
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path("ecu").resolve()))
import m59bus as bus
import m59tel as t
import preflash as pf

ENTRY = 0x56
RECORD = bytes.fromhex("5651510006442801141e3412fefefefe")


def pages(record, edge):
    """Build the actual message objects. One burst every nominal 10 ms."""
    with t.tel9(), t.target():
        ecu = t.Ecu6(t.place(second=True), t.desk_maps())
        ecu.burst()
        ecu.can[t.SHOWN] = 0xFF
        end = t.FAULTS + len(record)
        cells = {**t.freeze_cells(()), t.CAM_EDGE: edge, t.CAM_REF + 1: 105,
                 t.FAULTS_END: end & 255, t.FAULTS_END + 1: end >> 8,
                 **{t.FAULTS + i: v for i, v in enumerate(record)}}
        frames = []
        for k in range(3 * 4 * bus.LAST_PAGE):
            ecu.burst(cells=cells)
            if bus._asked(ecu, bus.REST):
                d = bus._bytes(ecu, bus.REST)
                if d[0] >> 4 in (6, 11):
                    frames.append((k * bus.PASS_MS, d))
        return frames


class Replay:
    """Expose the trace to the gate at its own polling intervals."""
    def __init__(self, record, frames):
        self.time, self.sent, self.trace = 0, [], frames
        self.can = SimpleNamespace(r=bytearray(256))
        self.m = bytearray(65536)
        end = t.FAULTS + len(record)
        self.m[t.FAULTS:end] = record
        self.m[t.FAULTS_END:t.FAULTS_END + 2] = end.to_bytes(2, "little")

    def run(self, seconds):
        self.time += seconds
        self.sent = [(ms / 1000, bus.REST, d) for ms, d in self.trace if ms / 1000 <= self.time]


def check(trace, record=RECORD, present=True):
    result = pf.on_page(Replay(record, trace), ENTRY)
    return result, pf.unlike(result, ENTRY, 1, present, (20.5, 30))


def in_band():
    # Simulate the factory return only, exactly as in the original public replay.
    old = runpy.run_path("docs/audit/engine-health/A036-belt.py")
    ecu = old["rig"](pf.y._parts())
    look = old["look"]
    assert [look(ecu, 120) for _ in range(25)] == [None] * 24 + [1]
    assert all(look(ecu, 105, rpm=20, faults=2) is None for _ in range(750))
    assert ecu.m[0xC0F9] & 1 and look(ecu, 105, rpm=20) == 0
    print("750 in-band observations at 105 degrees with C0F8 bit 1 set, HEAL only after it clears")


def main():
    in_band()
    sha = json.loads(Path("ecu/tel_releases.json").read_text())["20"]["sha256"]
    print("R20", pf.refusal(sha))
    normal = pages(RECORD, 161)
    print("ms and payload", [(ms, d.hex()) for ms, d in normal])
    got, errors = check(normal)
    assert not errors and got["edges"] == [123, 123] and got["present"] == 6
    healed = bytes.fromhex("5611") + RECORD[2:]
    got, errors = check(pages(healed, 155), healed, False)
    assert not errors and got["edges"] == [105, 105]
    print("Seeded late / present and home / sporadic accepted")
    # Probe the same comparisons used for a restart. No restart is executed.
    changed = healed[:10] + b"\x35" + healed[11:]
    got, errors = check(pages(changed, 0), changed, False)
    assert not errors and got["edges"] == [0, 0] and got["first_time"] == 0x1235
    print("Accepted matching RAM and bus after first_time changed from 0x1234 to 0x1235")
    p6 = [i for i, (_, d) in enumerate(normal) if d[0] >> 4 == 6]
    assert len(p6) == 3
    for omit in p6:
        assert check(normal[:omit] + normal[omit + 1:])[1]
    assert check([normal[i] for i in p6])[1]
    print("Rejected each missing part and missing page 11")
    passed = []
    for part, i in enumerate(p6):
        for byte in range(3, 8):
            for bit in range(8):
                trial = normal.copy()
                ms, original = normal[i]
                d = bytearray(original)
                d[byte] ^= 1 << bit
                trial[i] = ms, bytes(d)
                if not check(trial)[1]:
                    passed.append((part, byte, bit))
    print("Accepted single-bit payload changes out of 120", passed)
    assert passed == [(1, 7, bit) for bit in range(8)]
    zero = [(ms, d[:1] + b"\x00" + d[2:]) if i in p6 else (ms, d)
            for i, (ms, d) in enumerate(normal)]
    got, errors = check(zero)
    assert not errors and got["faults"] == 0 and got["fault_count"] == 1
    print("Accepted 0 records in all headers with filing count 1")
    delayed = [normal[i] for i in p6] + [(2330, next(d for _, d in normal if d[0] >> 4 == 11))]
    got, errors = check(delayed)
    assert not errors and got["edges"] == [123]
    print("Only page 11 after last part, accepted gap in ms", 2330 - delayed[-2][0])


if __name__ == "__main__":
    main()
