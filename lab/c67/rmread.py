import sys, json, glob, math, collections
S = sys.argv[1]
caps = {}
for p in glob.glob(S + "/rm_*.json"):
    if p.endswith("rm_list.txt"): continue
    d = json.load(open(p)); caps[d["name"]] = d
def era(s):
    r = s["release"]
    return "r6-9" if r <= 9 else "r10-11" if r <= 11 else "r12" if r == 12 else "r13" if r == 13 else "r14"
spans = []
for n, d in caps.items():
    for s in d["spans"]:
        if min(s["k"]) < 20: continue
        s["cap"] = n; s["era"] = era(s); spans.append(s)
print("captures", sorted(caps), "spans", len(spans), "minutes %.0f" % (sum(s["dur"] for s in spans) / 60))
EV_MIN = 60 / 0.151            # evaluations a minute at the warm idle (720 deg)
def agg(sel, title):
    if not sel: return
    k = [sum(s["k"][i] for s in sel) for i in range(4)]
    mins = sum(s["dur"] for s in sel) / 60
    tot = sum(sum(s["sum"]) for s in sel) / sum(k)
    mean = [sum(s["sum"][i] for s in sel) / k[i] - tot for i in range(4)]
    sd = [math.sqrt(sum(s["sq"][i] for s in sel) / k[i] - (sum(s["sum"][i] for s in sel) / k[i]) ** 2) for i in range(4)]
    g2 = [100 * sum(s["ge2"][i] for s in sel) / k[i] for i in range(4)]
    g4 = [1000 * sum(s["ge4"][i] for s in sel) / k[i] for i in range(4)]
    mf = [sum(s["misf"][i] for s in sel) for i in range(4)]
    by = [sum(s["four"][i] * s["k"][i] for s in sel) / k[i] for i in range(4)]
    f = lambda v, p: " / ".join(p % x for x in v)
    print(f"{title:28s} {mins:6.1f} min | bytes {f(by,'%.1f')} | mean {f(mean,'%+.2f')} | sd {f(sd,'%.2f')} | >=2 % {f(g2,'%.1f')} | >=4 /1000 {f(g4,'%.2f')} | misf {f(mf,'%d')} = /min {f([m/mins for m in mf],'%.2f')} sum {sum(mf)/mins:.2f}")
print("\n== by era (cylinders 1 / 2 / 3 / 4)")
for e in ("r6-9", "r10-11", "r12", "r13", "r14"):
    agg([s for s in spans if s["era"] == e], e)
    agg([s for s in spans if s["era"] == e and s["src"] == "IMAGE"], e + " trim on (IMAGE)")
    agg([s for s in spans if s["era"] == e and s["src"] != "IMAGE"], e + " four held")
print("\n== by capture")
for n in sorted(caps): agg([s for s in spans if s["cap"] == n], n)
def table(sel, key, title, bins):
    print(f"\n== {title}")
    for i in range(4):
        rows = collections.OrderedDict()
        for s in sel:
            b = bins(key(s, i))
            r = rows.setdefault(b, [0, 0, 0, 0, 0.0])
            r[0] += s["k"][i]; r[1] += s["misf"][i]; r[2] += s["ge3"][i]; r[3] += s["ge2"][i]; r[4] += s["sum"][i] - sum(s["sum"]) / 4 * s["k"][i] / (sum(s["k"]) / 4)
        print(f"  cylinder {i+1}: " + " | ".join(f"{b}: {r[0]/EV_MIN:.0f} min, misf {r[1]} = {r[1]/(r[0]/EV_MIN):.2f}/min, >=3 {1000*r[2]/r[0]:.1f}/1000, >=2 {100*r[3]/r[0]:.1f} %, mean {r[4]/r[0]:+.2f}" for b, r in sorted(rows.items()) if r[0] > 5 * EV_MIN))
rel = lambda s, i: s["four"][i] - sum(s["four"]) / 4
late = [s for s in spans if s["release"] >= 12]
early = [s for s in spans if s["release"] <= 9]
def bybyte(x): return int(x)
table(late, lambda s, i: s["four"][i], "releases 12-14: each cylinder by its own byte", bybyte)
table(early, lambda s, i: s["four"][i], "releases 6-9: each cylinder by its own byte", bybyte)
table([s for s in spans if s["src"] != "IMAGE"], lambda s, i: s["four"][i], "the four held (no trim): by its own byte", bybyte)
def rb(x): return "%+.1f" % (math.floor(x * 2) / 2 / 2 * 2)
mr = lambda s, i: s["sum"][i] / s["k"][i] - sum(s["sum"]) / sum(s["k"])
def mb(x): return "<-0.3" if x < -0.3 else "-0.3..-0.1" if x < -0.1 else "-0.1..0.1" if x < 0.1 else "0.1..0.3" if x < 0.3 else ">0.3"
# does a span's own mean roughness say anything of its counts? (the mean with the counted evaluations in it, so only the direction)
table(late, mr, "releases 12-14: by the span's own mean roughness less the four's", mb)
# the Poisson line: log rate = a + b * (byte less the four's mean), per cylinder
def poisson(sel, i, what="misf"):
    xs = [rel(s, i) for s in sel]; ys = [s[what][i] for s in sel]; ns = [s["k"][i] for s in sel]
    mx = sum(x * n for x, n in zip(xs, ns)) / sum(ns)
    a, b = math.log(max(1, sum(ys)) / sum(ns)), 0.0
    for _ in range(60):
        mu = [n * math.exp(a + b * (x - mx)) for x, n in zip(xs, ns)]
        g0 = sum(y - m for y, m in zip(ys, mu)); g1 = sum((y - m) * (x - mx) for y, m, x in zip(ys, mu, xs))
        h00 = sum(mu); h01 = sum(m * (x - mx) for m, x in zip(mu, xs)); h11 = sum(m * (x - mx) ** 2 for m, x in zip(mu, xs))
        det = h00 * h11 - h01 * h01
        if det <= 0: return None
        a += (h11 * g0 - h01 * g1) / det; b += (h00 * g1 - h01 * g0) / det
    return b, math.sqrt(h00 / det), mx, sum(ys), min(xs), max(xs)
for title, sel in (("releases 12-14", late), ("releases 6-9", early), ("all", spans), ("the four held, all", [s for s in spans if s["src"] != "IMAGE"])):
    print(f"\n== a step of its own fuel (byte less the four's mean): {title}")
    for what in ("misf", "ge3", "ge2"):
        out = []
        for i in range(4):
            p = poisson(sel, i, what)
            out.append("  -  " if not p else f"{100*(math.exp(p[0])-1):+.0f} % (±{100*p[1]:.0f}) n={p[3]} x {p[4]:+.1f}..{p[5]:+.1f}")
        print(f"  {what:5s} a step richer: " + " | ".join(out))
print("\n== at a count of cylinder X: the mean roughness of each cylinder, the evaluation before / the same / after")
near = collections.defaultdict(lambda: [0, 0.0])
for d in caps.values():
    for k, (n, sm) in d["near"].items():
        a, b, lag = int(k[0]), int(k[1]), int(k[2:])
        near[(a, b, lag)][0] += n; near[(a, b, lag)][1] += sm
for a in (1, 2, 3, 4):
    print(f"  count on {a} (n={near[(a,a,0)][0]}): " + " | ".join(f"lag {lag:+d}: " + " / ".join(f"{near[(a,b,lag)][1]/max(1,near[(a,b,lag)][0]):+.2f}" for b in (1, 2, 3, 4)) for lag in (-1, 0, 1)))
print("\n== how often an evaluation of a unit is counted, by cylinder")
hist = collections.defaultdict(int)
for d in caps.values():
    for k, n in d["hist"].items(): hist[tuple(map(int, k.split(",")))] += n
for c in (1, 2, 3, 4):
    print(f"  cylinder {c}: " + " ".join(f"{u}:{hist[(c,u,1)]}/{hist[(c,u,0)]+hist[(c,u,1)]}" for u in range(1, 13)))
