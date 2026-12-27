"""Offline R6 fixture and calibration check. Run from pinned aqyecu root."""
import ast
import cmath
import csv
import functools
import math
import os
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, "ecu")
import m59tel


def subset(path, names):
    # Load pure routines and constants without importing log adapters.
    tree = ast.parse(Path(path).read_text())
    tree.body = [n for n in tree.body if
                 (isinstance(n, ast.FunctionDef) and n.name in names.split())
                 or (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                     and n.targets[0].id in names.split())]
    scope = dict(globals(), HERE="tools")
    exec(compile(tree, path, "exec"), scope)
    return SimpleNamespace(**{key: scope[key] for key in names.split()})


p = subset("tools/probecyl.py", "TABLE FUEL_TABLE COVER_SLACK_S CALIBRATED_ON "
           "fuel_spans held_bytes from_bytes table_rows fit _solve _log_residuals")
e = subset("tools/ecuframe.py", "PASS_S PROBE_COUNTER probe_ring STATUS_LOST_S held_spans")
t = m59tel
codes = []
for mode, base in [(t.tel7, t.tel6), (t.tel8, functools.partial(t.tel8, ring=False))]:
    checks = t.checks_tel7(base=base, mode=mode)
    assert all(ok for _, ok in checks)
    with mode():
        codes.append(t.build_ring()[1])
    print(mode.__name__, len(checks), len(codes[-1]))
print("different byte offsets", [i for i, (a, b) in enumerate(zip(*codes)) if a != b])

with t.tel8():
    ecu = t.Ecu6(t.place(second=True), t.desk_maps())
    ecu.burst()
    frames = []
    for k in range(20):
        ecu.run(burst=k % 16, cells={t.PROBE: 96 + k, t.SCAN: (t.SCAN_TABLE[0] +
                                       4 * (2 + k)) % 256, t.CYL_REG: k % 4})
        if (t.CTL1_6, 0xE6) in ecu.last:
            c, six, pos, _ = t.decode_probe(bytes(ecu.can[t.DATA6+i] for i in range(8)))
            frames.append(SimpleNamespace(t=k / 100, counter=c, six=six, place=pos))
for seq in (frames, frames[:2] + frames[3:]):
    ring, fig = e.probe_ring(seq)
    print(fig, len(ring), "before origin", sum(r[1] < 0 for r in ring))
    assert all(raw == 96 + n - 3 for n, _, raw, _ in ring if n >= 3)

rows = p.table_rows()
with open(p.TABLE) as f:
    data = list(csv.DictReader(f))
assert len(rows) == len(data) == len(set((d["cap"], d["t0"]) for d in data))
for d, (cap, four) in zip(data, p.CALIBRATED_ON, strict=True):
    a = float(d["t0"])
    b = a + 60 * float(d["min"])
    assert int(d["cap"]) == cap and tuple(int(d["f"+i]) for i in "1342") == four
    assert (a, b, four) in p.fuel_spans(cap)
print(len(rows), len(set(f for _, f in p.CALIBRATED_ON)), len(set(x for _, _, x, _ in rows)), sum(int(d["pairs"]) for d in data))
for group in [rows[:7], rows[:7][:5] + rows[6:7], rows,
              [r for r in rows if r[0] not in (100, 113)], rows[-7:]]:
    g, own, _ = p.fit([(x, y) for _, _, x, y in group])
    print(len(group), round(abs(g)*1000, 3), round(math.degrees(cmath.phase(g)), 3),
          round(own.real, 3), round(own.imag, 3))

A, B = (128, 138, 134, 128), (128, 139, 134, 128)
both = [(0, 300, A), (300, 600, B)]
print([p.held_bytes(both, a, b) for a, b in [(0, 600), (0, 300), (300, 600)]])
for seconds in [6, 7]:
    end = 600 + seconds
    statuses = [(s, dict(source="TEMP", four=B if 300 <= s < 300 + seconds else A))
                for s in range(end + 1)]
    spans = [(a, b, v["four"]) for a, b, v in e.held_spans(statuses, 0, end)]
    kept = [(a, b, v) for a, b, v in spans if b-a >= 240]
    print(seconds, p.held_bytes(spans, 0, end), p.held_bytes(kept, 0, end))
