"""A036.2 at 33211fbe. Run from the repository root with python3 -IB.
Read the public verdict and reuse the original synthetic page generator.
"""
import json
from pathlib import Path
import runpy

old = runpy.run_path("docs/audit/engine-health/A036-R1-edge.py")
p, rec, read = old["pf"], old["RECORD"], old["check"]
sha = "816bfd3832a9dbfb6d5cd7fe93a76c42de80d37296b7d178a4985c78973f8f62"
releases = json.loads(Path("ecu/tel_releases.json").read_text())
saved = p.verdicts()[sha]
assert sha == releases["20"]["sha256"] and saved["recipe"] == releases["20"]["recipe"]
assert saved["before"] == releases["19"]["sha256"]
assert saved["format"] == p.FORMAT == 20 and p.refusal(sha) is None
names = [c["check"] for c in saved["checks"]]
assert names == [n for n, _, _ in p.CHECKS] and len(set(names)) == len(names) == 77
assert all(c["run"] is True and c["passed"] is True for c in saved["checks"])
name, = [n for n, f, _ in p.CHECKS if f is p.moved]
assert "16 times read, whole within 1.0 s" in saved["checks"][names.index(name)]["words"]
print("R20 recipe and hash, R19 predecessor, format 20, 77/77 run and passed, 16 reported reads")

frames = old["pages"](rec, 161)
base, errors = read(frames)
assert not errors and base["edges"] == [123, 123]
parts = [(ms, d) for ms, d in frames if d[0] >> 4 == 6]
assert [ms for ms, _ in parts] == [210, 730, 1250]
assert abs(base["span"] - 1.04) < 1e-6 and f"{base['span']:.1f}" == "1.0"
for part in parts:
    for bit in (*range(8, 16), *range(24, 64)):
        ms, data = part
        flip = bytearray(data)
        flip[bit // 8] ^= 1 << (bit % 8)
        trial = [(ms, bytes(flip)) if x == part else x for x in frames]
        assert read(trial)[1], (ms, bit)
zero = [(ms, data[:1] + b"\0" + data[2:] if data[0] >> 4 == 6 else data) for ms, data in frames]
assert read(zero)[1] and read(parts + [(2330, frames[1][1])])[1]
changed = bytes.fromhex("5611") + rec[2:10] + b"\x35" + rec[11:]
later, errors = read(old["pages"](changed, 0), changed, False)
assert not errors and p.the_same([("out", base), ("restart", later)]) == ["restart: first_time 1235 for 1234"]
print("Rejected 120 payload flips, 24 total-count flips, zero totals, late edge and changed filing time")


class Step(old["Replay"]):
    def run(self, seconds):
        super().run(seconds)
        if self.time >= change:
            self.m[p.t.FAULTS + 4] = 7


def accepted(value):
    trace = [(ms, d[:-1] + bytes([value]) if ms == 730 else d) for ms, d in frames]
    told = p.on_page(Step(rec, trace), p.t.BELT_ENTRY)
    return not p.unlike(told, p.t.BELT_ENTRY, p.t.BELT_LATE, True, (20.5, 30))


for change, allowed in ((0.705, [7]), (0.715, [6, 7])):
    assert [v for v in (6, 7, 8) if accepted(v)] == allowed
    print(f"RAM duration 6 to 7 at {change * 1000:.0f} ms, accepted at 730 ms", allowed)
