# warm standing idle, cut into spans of one status (four, source): per cylinder
# the byte, the roughness's mean / sd / tail and the ECU's counts; and what the
# other cylinders' roughness reads in the evaluation of a count
import sys, os, json, bisect, collections
sys.path[:0] = ["tools", "ecu"]
import canlog, ecuframe, m59tel, misfthreshold as mt
path, name, out = sys.argv[1:4]
frames = canlog.parse_file(path)
t0 = frames[0].ts_ms
speed, clt = [], mt.coolant(frames, t0)
for f in frames:
    d = f.data
    if f.can_id == 0x1A0 and len(d) >= 4 and d[1] & 0x40 and not d[1] & 0x03:
        speed.append(((f.ts_ms - t0) / 1000.0, (d[2] | d[3] << 8) * 0.005))
rows, bursts, second = ecuframe.read_both(path, frames)
seen = [(t, s) for t, s in ecuframe.fuel_status(path, frames) if s and s.get("version") == 6 and s.get("whole")]
del frames
allrows = sorted(list(rows) + list(second), key=lambda r: r.t)
intake = [(t, m59tel.scaled2("intake", v)) for t, v in ecuframe.series(allrows, "intake")]
law = ecuframe.series(allrows, "trial_now")
# the evaluations, fractional units
if ecuframe.busframes.is_new(rows):
    ev = [(t, {c: v / 256.0 for c, (_, v) in r.items()}) for t, _, r, _ in ecuframe.evaluations_by_batch(rows)]
    ev = [(t, r if all(abs(x) < 100 for x in r.values()) else {c: (x if x < 128 else x - 256) for c, x in r.items()}) for t, r in ev]
else:
    e8 = mt.evaluations(rows, bursts, clt)
    ev = None
evals = mt.evaluations(rows, bursts, clt)          # whole units, the conditions
counts = mt.rises(rows)
counted, unmatched = mt.match(evals, counts)
# fractional roughness per evaluation: raw words by time
raw = {c: ecuframe.series(rows, f"rough{c}") for c in (1, 2, 3, 4)}
rawt = {c: [t for t, _ in raw[c]] for c in raw}
def frac(c, t):
    i = bisect.bisect_right(rawt[c], t + 0.045) - 1
    if i < 0: return None
    v = raw[c][i][1]
    return (v - 65536 if v >= 32768 else v) / 256.0
def at(series, t):
    i = bisect.bisect_right([x[0] for x in series], t) - 1 if False else None
st = [x[0] for x in speed]; it = [x[0] for x in intake]; lt = [x[0] for x in law]; sn = [x[0] for x in seen]
def last(ts, ser, t, d=None):
    i = bisect.bisect_right(ts, t) - 1
    return ser[i][1] if i >= 0 else d
spans = []; cur = None
near = collections.defaultdict(lambda: [0, 0.0])     # (counted cyl, other cyl, lag) -> n, sum
order = (1, 3, 4, 2)
hist = collections.defaultdict(int)                  # (cyl, unit, counted)
for i, e in enumerate(evals):
    ok = (e.warm and e.counting and e.band and 600 < e.rpm < 1000
          and (last(st, speed, e.t, 9) or 0) <= 0.1)
    s = last(sn, seen, e.t) if ok else None
    if s is None or e.t - sn[bisect.bisect_right(sn, e.t) - 1] > 2.0:
        cur = None; continue
    c1, c3, c4, c2 = s["four"]
    key = (s["source"], c1, c2, c3, c4, s["release"], last(lt, law, e.t, -1))
    if cur is None or cur["key"] != key or e.t - cur["t1"] > 3.0 or e.t - cur["t0"] > 120.0:
        cur = {"key": key, "t0": e.t, "t1": e.t, "n": 0, "intake": [], "idle0": e.t if cur is None or e.t - cur["t1"] > 3.0 else cur["idle0"],
               "sum": {c: 0.0 for c in order}, "sq": {c: 0.0 for c in order}, "k": {c: 0 for c in order},
               "ge2": {c: 0 for c in order}, "ge3": {c: 0 for c in order}, "ge4": {c: 0 for c in order}, "misf": {c: 0 for c in order}}
        spans.append(cur)
    cur["t1"] = e.t; cur["n"] += 1
    v = last(it, intake, e.t)
    if v is not None: cur["intake"].append(v)
    for c in order:
        x = frac(c, e.t)
        if x is None: continue
        cur["sum"][c] += x; cur["sq"][c] += x * x; cur["k"][c] += 1
        cur["ge2"][c] += x >= 2; cur["ge3"][c] += x >= 3; cur["ge4"][c] += x >= 4
        hit = (i, c) in counted
        cur["misf"][c] += hit
        hist[(c, min(12, max(-3, int(x // 1))), int(hit))] += 1
        if hit:
            for lag in (-1, 0, 1):
                j = i + lag
                if 0 <= j < len(evals) and abs(evals[j].t - e.t) < 0.5:
                    for o in order:
                        y = frac(o, evals[j].t)
                        if y is not None:
                            near[(c, o, lag)][0] += 1; near[(c, o, lag)][1] += y
res = {"name": name, "unmatched": unmatched, "spans": [
    {"src": s["key"][0], "four": s["key"][1:5], "release": s["key"][5], "law": s["key"][6], "t0": round(s["t0"], 1),
     "dur": round(s["t1"] - s["t0"], 1), "into": round(s["t0"] - s["idle0"], 1), "n": s["n"],
     "intake": round(sum(s["intake"]) / len(s["intake"]), 1) if s["intake"] else None,
     **{k: [s[k][c] for c in (1, 2, 3, 4)] for k in ("sum", "sq", "k", "ge2", "ge3", "ge4", "misf")}}
    for s in spans if s["n"] >= 20],
    "near": {f"{a}{b}{l}": v for (a, b, l), v in near.items()},
    "hist": {f"{c},{u},{h}": n for (c, u, h), n in hist.items()}}
json.dump(res, open(out, "w"))
tot = [sum(s["misf"][i] for s in res["spans"]) for i in range(4)]
print(name, "spans", len(res["spans"]), "min", round(sum(s["dur"] for s in res["spans"]) / 60, 1), "misf", tot, "unmatched", unmatched)
