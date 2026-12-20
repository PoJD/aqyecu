#!/usr/bin/env python3
"""A012. Read-only, from aqyecu's root with the pinned canfuel beside it.
python3 -I /path/to/A012-replay.py [--original /private/original.bin] [86 87 ... 97]
Numbers are cylinder order 1,2,3,4 unless stated. No vehicle or network I/O.
"""
import argparse
from bisect import bisect_left
from collections import Counter
import hashlib
from pathlib import Path
import statistics
import sys
sys.dont_write_bytecode = True
ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / sub) for sub in ("tools", "ecu")]
import canlog, cylfuel, cylscan, ecuframe, knockbus, m59img, tipinscan

PHYS = (1, 2, 3, 4)
CURRENT = "cyl2860-adv8-swing6-throttle-gate-wot4-tel4"
PREVIOUS = CURRENT.replace("cyl2860", "fuel34b")


def q4(d, digits=2):
    return " ".join(f"{d[c]:.{digits}f}" for c in PHYS)


def forecast():
    # Keep 97 out of both the fit and its anchor, including when re-running later.
    stops = cylfuel.load_stops()
    hist = [s for s in stops if int(s["cap"]) < 97]
    held, = [s for s in stops if s["cap"] == "97"]
    before, after = [cylfuel.idle_of(k) for k in (PREVIOUS, CURRENT)]
    assert all(held[f"f{c}"] == after[c] for c in PHYS)
    def predict(sample):
        return cylfuel.predict(cylfuel.fit(sample), sample, before, after)
    p = predict(hist)
    print("history", len(hist), "anchor", p["n"], "old", q4(p["base_level"]),
          "pred", q4(p["level"]), "observed", q4({c:held[f"d{c}"] for c in PHYS}))
    print("fuel relative to mean", q4(cylfuel.after_loop(before)), "to", q4(cylfuel.after_loop(after)))
    print("weak forecast (geometric, +0.5)", q4(p["base_rate"]), "to", q4(p["rate"]))
    samples = [predict([s for s in hist if s["cap"] != k]) for k in sorted({s["cap"] for s in hist})]
    for key in ("base_level", "level"):
        print("omit one entire historical capture", key, "min/max",
              *(q4({c:f(p[key][c] for p in samples) for c in PHYS}) for f in (min, max)))


def overlay(rows, x, y, b):
    # Independent reference, only for flat low rows and unchanged original axes.
    if x <= 25:
        return b
    if x >= 37:
        return cylfuel.at(rows, 40*x, y)
    # Row 1480 must retain the fractional load interpolation.
    axis = cylfuel.LOAD
    y = max(axis[0], min(axis[-1], y))
    j = max(0, bisect_left(axis, y)-1)
    left, right = rows[2][j:j+2]
    frac = abs(right-left) * 256 * (y-axis[j]) // (axis[j+1]-axis[j])
    top = left*256 + (frac if right >= left else -frac)
    q = abs(top-b*256)*(x-25)//12
    return (b*256 + (q if top >= b*256 else -q))//256


def verify_model(maps):
    assert cylfuel.RPM[:3] == (800, 1000, 1480)
    # The second tuple is a host-only permutation to expose swapped indices.
    for values in ((130,128,136,134), (128,130,134,136)):
        assert tuple(dict(zip(PHYS, values))[c] for c in cylfuel.CYL) == (values[0],values[2],values[3],values[1])
        for c,b in zip(PHYS, values):
            rows = maps[c]
            want = [[b]*8, [b]*8] + [list(row) for row in rows[2:]]
            for x in range(256):
                for y in range(256):
                    ref = cylfuel.at(want, x*40, y)
                    assert overlay(rows,x,y,b) == ref, (c,x,y,b,ref)
                    if x>=37:
                        assert ref == cylfuel.at(rows,x*40,y)
        print("overlay vs materialized map", values, "passed", 4*256*256, "scalar comparisons")


def images(path):
    orig = Path(path).read_bytes()
    assert hashlib.sha256(orig).hexdigest() == m59img.ORIGINAL_SHA256
    old, new = (m59img.shaped(orig, name)[0] for name in (PREVIOUS, CURRENT))
    for name, image in ((PREVIOUS, old), (CURRENT, new)):
        assert not m59img.verify(orig, image, 0, recipe=name)
        print(name, hashlib.sha256(image).hexdigest())
    print("changed ignition cells", sum(old[i] != new[i] for _, start, nr, nc, _ in
          m59img.IGN_TABLES for i in range(start, start + nr * nc)))
    print("tail of bank 5", len(new[0x14000:0x18000]) -
          len(new[0x14000:0x18000].rstrip(b'\xff')))
    maps = cylfuel.maps_of(new)
    print("idle", [maps[c][0][0] for c in PHYS])
    for c in PHYS:
        assert len(set(maps[c][0] + maps[c][1])) == 1
    verify_model(maps)
    oldmap = cylfuel.factory(old)
    # A masked original-path cylinder rounds AFTER the interpolated lookup.
    # Compare against the actual predecessor, including the transition.
    mask = old[m59img.CYL_MASK]
    counts = Counter()
    for x in range(256):
        for y in range(256):
            even = cylfuel.at(oldmap, x*40, y) & ~1
            prev = tuple(even if (mask >> i) & 1 else 128 for i in range(4))
            now = tuple(cylfuel.at(maps[c], x*40, y) for c in cylfuel.CYL)
            zone = "low" if x <= 25 else "blend" if x < 37 else "upper"
            counts[zone, max(abs(a-b) for a,b in zip(now,prev))] += 1
    print("all points by zone and maximum absolute change", sorted(counts.items()))
    print("off", cylfuel.run_site(new,20,30,running=False))
    for rpm, load in [(800, 30), (1040, 30), (1240, 30), (1440, 30),
                      (1480, 30), (5000, 100), (5000, 130)]:
        print("emulated 1/3/4/2", rpm, load,
              *(cylfuel.run_site(i, rpm//40, load) for i in (old,new)))


def windows(data, rows, bursts):
    runs = [r for r in cylscan.idle_runs(data) if r.named and
            r.T[-1]-r.T[1] >= 240 and (cylscan._at(data["oil"], r.T[1]) or 0) >= cylscan.WARM_OIL_C]
    rises = ecuframe.misfires(rows)
    for r in runs:
        t = r.T[1]
        length = r.T[-1] - t
        print("stop", round(t,3), round(length,3), "oil", cylscan._at(data["oil"],t))
        intervals = [(0,length),(0,300),(0,1200),(300,600),(600,900),(900,1200),(0,1500),(1200,1500),
                     (length-300,length)]
        for lo,hi in intervals:
            if lo < 0 or hi > length:
                continue
            start, end = t+lo, t+hi
            if hi == length:
                end = r.T[-1] + 1e-6
            i, j = bisect_left(r.T,start), bisect_left(r.T,end)
            d = cylscan.deviation(r,i,j)
            w, n = cylscan.weak(r,i,j)
            print(f"  {lo/60:.2f}..{hi/60:.2f} min  level {q4(d)}  weak {q4(w,0)} / {sum(n.values())}"
                  f"  per 1000 {1000*sum(w.values())/sum(n.values()):.3f}",end="")
            print("  pairs 14/23", *(round(1000*(w[a]+w[b])/(n[a]+n[b]),3) for a,b in [(1,4),(2,3)]), end="")
            if rows:
                # Detect counter rises on the continuous trace, then slice events.
                hits = {c:sum(delta for s,delta in rises[c] if start<=s<end) for c in PHYS}
                part = [v for v in rows if start <= v.t < end]
                f = ecuframe.figures(part,[(a,b) for a,b in bursts if start<=a<end])
                lp = ecuframe.lambda_loop(part,start,end)
                if lp:
                    print(f"  loop med/sd {lp['mean']:.3f}/{lp['sd']:.3f}",end="")
                rough = {c:statistics.fmean(f["rough"][c]) for c in PHYS}
                print(f"  ECU {q4(hits,0)}  count {f['counting']:.4f}  rough {q4(rough)}",end="")
            print()


def capture(cap):
    path, = (ROOT / "test" / "fixtures").glob(f"{cap}_*_z1.txt")
    path = str(path)
    frames = canlog.parse_file(path)
    rows, bursts, second = ecuframe.read_both(path,frames)
    print("capture",cap,"frames",len(frames),"6B0/6B1",len(rows),len(second),
          "band 1",ecuframe.band_learnt(rows))
    if cap in (85,86,87,88,91,94,97):
        windows(cylscan.read(path,frames),rows,bursts)
        drive = knockbus.Drive(tipinscan.read(path,frames))
        pulls, proxy = knockbus.scan(knockbus.read(path,frames))
        events = ecuframe.knocks(rows)
        if events:
            print("event types", Counter((e[1],e[3]) for e in events))
        times = [k[0] for k in events if k[3]=="knock"] if rows else [k[0] for k in proxy]
        placed, groups = knockbus.by_gear(drive,times)
        print("pulls",len(pulls),"proxy events",len(proxy),"ECU rises",len(events),
              "put back",sum(k[3]=="put back" for k in events))
        print("gear 5, 4800-5300",round(drive.seconds().get((4800,5),0),3),
              "s, events",len(groups.get((4800,5),[])))
        print("all (band, gear), seconds, events",
              [(k,round(v,1),len(groups.get(k,[]))) for k,v in sorted(drive.seconds().items())
               if k[0] >= 4300])
        print("events within first second of throttle",
              [(round(t,3),g,round(s,3)) for t,r,g,s in placed if s is not None and s<1])
    if second:
        print("fault count timeline",[(round(z.t,2),z.records) for z in ecuframe.fault_log(second) if z.index is None])
        pages = [r for r in second if r.page==6]
        print("page 6 samples",len(pages))
    if cap==93:
        ecuframe.report_faults(Path(path).name,second,bursts=bursts)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--original")
    p.add_argument("captures",nargs="*",type=int)
    args=p.parse_args()
    forecast()
    if args.original:
        images(args.original)
    for cap in args.captures or ([] if args.original else [91,94,97]):
        capture(cap)
