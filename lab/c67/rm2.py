import sys, json, glob, math, collections
S = sys.argv[1]
spans = []
for p in glob.glob(S + "/rm_*.json"):
    d = json.load(open(p))
    for s in d["spans"]:
        if min(s["k"]) >= 20: s["cap"] = d["name"]; spans.append(s)
def line(sel, title):
    if not sel: return
    k = [sum(s["k"][i] for s in sel) for i in range(4)]; mins = sum(s["dur"] for s in sel) / 60
    tot = sum(sum(s["sum"]) for s in sel) / sum(k)
    mean = [sum(s["sum"][i] for s in sel) / k[i] - tot for i in range(4)]
    mf = [sum(s["misf"][i] for s in sel) for i in range(4)]
    g3 = [1000 * sum(s["ge3"][i] for s in sel) / k[i] for i in range(4)]
    by = [sum(s["four"][i] * s["k"][i] for s in sel) / k[i] for i in range(4)]
    f = lambda v, p: " / ".join(p % x for x in v)
    it = [s["intake"] for s in sel if s["intake"] is not None]
    print(f"{title:44s} {mins:5.1f} min intake {sum(it)/max(1,len(it)):4.0f} | {f(by,'%.1f')} | mean {f(mean,'%+.2f')} | >=3/1000 {f(g3,'%.1f')} | misf {f(mf,'%d')} = {f([m/mins for m in mf],'%.2f')} /min, sum {sum(mf)/mins:.2f}")
print("law bytes seen:", collections.Counter((s["cap"], s["law"] & 0x7F, s["law"] >> 7) for s in spans if s["release"] >= 12).most_common(40))
for cap in ("135", "137", "138", "141", "142"):
    for law in sorted({s["law"] & 0x7F for s in spans if s["cap"] == cap}):
        line([s for s in spans if s["cap"] == cap and s["law"] & 0x7F == law], f"{cap} setting {law}")
print()
for cap in ("136", "140", "today"):
    for lo, hi in ((-50, 20), (20, 30), (30, 45), (45, 99)):
        line([s for s in spans if s["cap"] == cap and s["intake"] is not None and lo <= s["intake"] < hi], f"{cap} intake {lo}..{hi}")
print()
late = [s for s in spans if s["release"] >= 13]
line(late, "releases 13-14 all"); line([s for s in late if s["law"] < 128], "releases 13-14, no order (trim free)"); line([s for s in late if s["law"] >= 128], "releases 13-14, an order (four frozen)")
print("\n2's byte less the four's mean, releases 12-14, by capture kind:")
for title, sel in (("r12-14 all", [s for s in spans if s["release"] >= 12]), ("r13-14", late)):
    rows = collections.defaultdict(lambda: [0.0, 0, 0, 0.0, 0])
    for s in sel:
        x = s["four"][1] - sum(s["four"]) / 4
        b = "<=-6" if x <= -6 else "-6..-5" if x <= -5 else "-5..-4" if x <= -4 else "-4..-3" if x <= -3 else ">-3"
        r = rows[b]; r[0] += s["dur"] / 60; r[1] += s["misf"][1]; r[2] += sum(s["misf"]); r[3] += s["sum"][1] - sum(s["sum"]) / 4; r[4] += s["k"][1]
    print(" ", title, " | ".join(f"{b}: {r[0]:.0f} min, 2: {r[1]/r[0]:.2f}/min, all four {r[2]/r[0]:.2f}/min, 2's mean {r[3]/r[4]:+.2f}" for b, r in sorted(rows.items())))
