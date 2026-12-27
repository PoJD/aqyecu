"""Offline R6 reporting regressions. Run in pinned aqyecu with sibling canfuel."""
import ast
import collections
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
from types import SimpleNamespace as NS

root = Path.cwd()
sibling = root.parent / "canfuel"
os.environ["CANFUEL"] = str(sibling)
sys.path.insert(0, str(root / "tools"))
import fixturecache as fc
import canlog
import aftercapture
import displaylog

summary = json.loads((root / "test/fixtures/summary.json").read_text())
h = hashlib.sha256()
for name in ("fixturesummary.py", "canlog.py", "coastscan.py"):
    h.update(name.encode() + b"\0" + (sibling / "tools" / name).read_bytes() + b"\0")
assert h.hexdigest() == summary["fingerprint"]
def counts(lo):
    rows = [e["facts"] for k, e in summary["fixtures"].items()
            if k.split("_")[0].isdigit() and lo <= int(k.split("_")[0]) <= 114]
    return len(rows), sum(e["frames"] for e in rows), sum(e["ids"]["6B2"][0] for e in rows)
print("stored files, frames, statuses", counts(104), counts(109))
assert counts(104) == (11, 5499652, 59264)
assert counts(109) == (6, 2936615, 31670)
assert displaylog.reading("adapt1", -100.78) == "-100.78"
assert displaylog.reading("adapt1", -100.8) == ""

# Extract reporting classes only. No server, worker threads or device code.
src = (root / "tools/livepage.py").read_text()
tree = ast.parse(src)
tree.body = [n for n in tree.body if
             isinstance(n, ast.ClassDef) and n.name in ("Grade", "State", "TrimWindow")
             or isinstance(n, ast.FunctionDef) and n.name == "follow"
             or isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
             and n.targets[0].id in ("CYLS", "WINDOW_S", "STANDSTILL_KMH",
                                      "RUNNING_RPM", "STOP_MIN", "SERVER_ID")]
# Seed already decoded state. Identity scaling and no-op unrelated frame decoding.
replay = NS(Decoded=NS, Compute=NS, decode=lambda *_: None)
m59tel = NS(CAN_ID=0x6B0, CAN_ID2=0x6B1, TRIM_SETTLE=32, TRIM_REACH=4,
            scaled=lambda k, v: v, cylconfig=lambda _: 5555)
ecuframe = NS(trims=lambda _: True, STATUS_LOST_S=5)
idledips = NS(CylTrack=lambda: NS(dev=[None]*4), CYL_UNKNOWN=None)
RELEASES = {}
own_four = lambda _: None
_page_mtime = lambda: 0
framecheck = NS(check=lambda *a, **kw: dict.fromkeys(("malformed","rRT","twice","odd"), []))
exec(compile(tree, "livepage.py", "exec"))
s = State()
s.status = dict(version=6, release=6, source="IMAGE", whole=True, four=(128,138,134,128))
s.status_at, s.status_ran, s.rpm, s.speed, s.band1 = 0, 6, 800, 0, True
s.f0.update(band1=1, counting=0, rough1=1, rough2=2, rough3=3, rough4=4, **{"lambda": 1})
s.catch_hist.append((0, 0))
s.grade.steps.append((0, 4))
s.flow_hist.append((0, 2))
s.compute.flow_lh = 2
s.misf_rises[1].append(0)
s.knock_rises[1].append(0)
for t in range(62):
    s.feed(canlog.Frame(1000*t, 0x520, bytes(8)), t)
a = s.snapshot(61)
assert a["four"]["lost"] and a["four"]["trim"] and not s._trim_holds()
s.f0["counting"] = 1
assert s._trim_holds()
print("61s", {k:a[k] for k in ("catch","ih_min","fuel_min","rough_avg","misf_min","knocks_min")})
assert (a["catch"], a["ih_min"], a["fuel_min"], a["rough_avg"]) == (1,50,2,[1,2,3,4])
assert sum(a["misf_min"] + a["knocks_min"]) == 0

with tempfile.TemporaryDirectory() as td:
    fc.FIXTURES = os.path.normcase(os.path.abspath(td))
    f = Path(td) / "sample.txt"
    f.write_text("t6B08\nt280101\n")
    checks = iter((False, True))
    stop = NS(is_set=lambda: next(checks))
    for call in (lambda: follow(f, s, stop), lambda: fc.parse_file(f, strict=True)):
        try:
            call()
        except canlog.LogFormatError:
            continue
        raise AssertionError("expected malformed frame")
    assert aftercapture.has_frame(f)
    frames = fc.parse_file(f)
    assert len(frames) == 1 and frames[0].can_id == 0x280
    frames.clear()
    stamp = f.stat().st_mtime_ns
    f.write_text("t6B08\nt280102\n")
    os.utime(f, ns=(stamp, stamp))
    byte = lambda **kw: fc.parse_file(f, **kw)[0].data[0]
    assert byte() == 1 and byte(fix_doubled=True) == 2
    os.utime(f, ns=(stamp, stamp + 2000000000))
    assert byte() == 2
    print("malformed prefix accepted, follow and strict raised, cache bytes 1/2/2")
