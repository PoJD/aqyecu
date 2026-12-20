"""Offline checks for PoJD/aqyecu 6d239c5. Run from repository root with Python 3.
No adapter or device access. An optional private original is read into memory only.
"""
import argparse
from bisect import bisect_left
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import math
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path.cwd() / d) for d in ("tools", "ecu")]
import canlog, changecheck as cc, cylfuel as cf, cylscan as cy, ecuframe as ef
import knockbus, m59img, m59tel, pairscan, swellscan, tipinscan

RECIPE = "cyl2860-adv8-swing6-throttle-gate-wot4-tel"
SETS = {"base": (130,136,134,128), "A": (128,136,134,130), "B": (128,138,134,128)}
CYL = (1,2,3,4)
HASHES = ("8f975bc14054b18e9020b6d57188d6b90eb2da4441faeca32acf78fbc37d4f33",
          "31da0f4436161b47a7e6c2fd44d4797f9f5942cf9ddd5be4bb1318c2a9feca3e")


def grid(task):
    name, low, high, old, new = task
    values = SETS[name]
    active = name != "base"
    state = m59tel.state3(values, active, int(active), int(active))
    reference = bytearray(old)
    if active:
        for c, v in zip(cf.CYL, values):
            i = m59img.CYL_FUEL_MAPS[c] + m59img.CYL_FUEL_HEAD
            reference[i:i + 2*len(cf.LOAD)] = bytes([v]) * (2*len(cf.LOAD))
    reference = bytes(reference)
    for x in range(low, high):
        for y in range(256):
            result = cf.run_site(new, x, y, state=state)
            target = cf.run_site(reference, x, y)
            if result != target:
                raise ValueError((name, x, y, result, target))
    return (high-low)*256


def images(path, jobs):
    orig = Path(path).read_bytes()
    if sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        raise ValueError("Wrong original")
    old, new = [m59img.shaped(orig, RECIPE+s)[0] for s in "45"]
    if tuple(sha256(b).hexdigest() for b in (old,new)) != HASHES:
        raise ValueError("Unexpected image")
    assert tuple(cf.CYL) == (1,3,4,2) and cf.maps_of(old) == cf.maps_of(new)
    print("Both hashes and maps match. Differing bytes", sum(a!=b for a,b in zip(old,new)))
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for name in SETS:
            tasks = [(name, x, x+8, old, new) for x in range(0,256,8)]
            print(name, sum(pool.map(grid,tasks)), "matching four-cylinder vectors", flush=True)


def scoring():
    rows = [r for r in cc.load() if int(r["cap"]) <= 97]
    stops = [s for s in cf.load_stops() if int(s["cap"]) <= 97]
    fit = cf.fit(stops)
    base = dict(zip(cf.CYL, SETS["base"]))
    prior = ["86","87","88","91","94"]
    print("97 reference", [cc.compare(rows,"97",f"d{c}",prior)["before"] for c in CYL])
    for name in ("A","B"):
        p = cf.predict(fit, stops, base, dict(zip(cf.CYL, SETS[name])))
        print(name, p["from"], "weak rate change %",
              100*(sum(p["rate"].values())/sum(p["base_rate"].values())-1))
        changes = {f"d{c}":p["level"][c]-p["base_level"][c] for c in CYL}
        if name == "B":
            changes["weak3"] = p["rate"][3]-p["base_rate"][3]
        for k in (("d1","d2") if name == "A" else ("d1","d3","weak3")):
            scale = math.sqrt(2)*cc.noise(rows,k)
            z = changes[k]/scale
            print(k, "delta, threshold, z", *(round(x,3) for x in
                  (changes[k], cc.Z_MOVED*scale, z)), cc.outcome(1 if z>0 else -1,z))


def attribution():
    # In-memory observations only. No transport, requests, ECU, or modified log.
    at_rest = canlog.Frame(0,0x280,bytes(8))
    running = canlog.Frame(100,0x280,bytes([0,0,128,12,0,0,0,0]))
    def status(ms, name):
        return canlog.Frame(ms,ef.CAN_ID3,m59tel.state3(SETS[name],True,1,1))
    for label, obs in [
        ("prior only",[at_rest,status(40,"A"),running]),
        ("late only",[at_rest,running,status(200,"A")]),
        ("conflict",[at_rest,status(40,"A"),running,status(200,"B")])]:
        print(label, ef.selection("offline", frames=obs))
        ef.report_selection("offline",frames=obs)


def replay():
    path, = Path("test/fixtures").glob("97_*_z1.txt")
    path = str(path)
    if ef.capture_id(path)[0] != "97" or ef.telemetry(path)[0] != "tel4":
        raise ValueError("Check fixture 97 and its summary")
    frames = canlog.parse_file(path)
    data = cy.read(path,frames)
    r = pairscan.longest_stop(data)
    if not r.named or r.T[-1]-r.T[1] < 1500:
        raise ValueError("Need a named 25-minute stop")
    t = r.T[1]
    pool = cc.idle_part(swellscan.Capture(path,frames,unnamed=True))
    print("Pooled minutes, C2",pool["idle_min"],pool["d2"])
    print("wheel 25 min",pairscan.rates(data,run=r,seconds=1500))
    rows, bursts, second = ef.read_both(path,frames)
    rises = ef.misfires(rows)
    print("5th gear 4800-5300 seconds",knockbus.Drive(tipinscan.read(path,frames)).seconds().get((4800,5),0))
    print("fault counts",sorted({z.records for z in ef.fault_log(second) if z.index is None}))
    for lo,hi in ((0,300),(900,1200),(1200,1500),(0,1500)):
        i,j = (bisect_left(r.T,t+k) for k in (lo,hi))
        d = cy.deviation(r,i,j)
        w,n = cy.weak(r,i,j)
        print(lo,hi,"C2",round(d[2],4),"weak/opportunities",
              *(f"{w[c]}/{n[c]}" for c in CYL),"pairs per 1000",
              *(round(1000*(w[c]+w[e])/(n[c]+n[e]),4) for c,e in [(1,4),(2,3)]),
              "ECU",*(sum(v for s,v in rises[c] if t+lo<=s<t+hi) for c in CYL))
    for lag in (1,5):
        solo = {k:[v for v in data[k] if v[0]>=t+lag] for k in ("e","fuel","oil","ac")}
        solo["file"] = "99_crop_z1.txt"
        run = pairscan.longest_stop(solo)
        print("Crop",lag,"named",run.named,"pairs",cc.pair_part(solo))
        try:
            print(pairscan.rates(solo))
        except pairscan.Unreadable as exc:
            print(exc)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--images-only", action="store_true")
    args = parser.parse_args()
    if args.images_only and not args.original:
        parser.error("--images-only requires --original")
    if args.original:
        images(args.original, args.jobs)
    if not args.images_only:
        scoring()
        attribution()
        replay()
