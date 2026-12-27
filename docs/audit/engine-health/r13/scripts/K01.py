"""A020 K01. From aqyecu at 17795e0 run python3 -IB /absolute/path/K01.py."""
import ast
import collections
import itertools as it
import json
from pathlib import Path

ecu = Path("ecu")
def read(name):
    return json.loads((ecu / (name + ".json")).read_text())

releases = read("tel_releases")
recipes = read("cyl_recipes") | read("spark_recipes") | read("tune_recipes")
changelog = (ecu / "changelog.md").read_text()
code = read("tel9_code")
names = {r: releases[str(r)]["recipe"] for r in range(6, 14)}
for r, parent in zip(range(7, 14), (8, 6, 7, 9, 10, 11, 12)):
    row = releases[str(r)]
    rec = recipes[names[r]]
    assert rec["from"] == names[parent]
    assert row["sha256"][:8 if r == 8 else 64] in changelog.split(f"## Release {r} —")[1].split("## Release")[0]
    if r >= 10:
        assert rec["code"] == r - 9 and code[str(r - 9)]
    print(r, parent, row["commit"], row["sha256"][:8])
assert recipes[names[9]]["cut_load"] == 22
m11, m13 = (recipes[names[r]]["maps"] for r in (11, 13))
for x, (original, new) in m13["spark"]["5000"].items():
    assert m11["spark"]["5000"][x] == [original, new + 1]
for rpm in ("2000","3000","4000"):
    for load, step in (("36", 2), ("43", 1)):
        for cyl, change in (("1", -step), ("4", step)):
            x, y = m13["fuel"][cyl][rpm][load]
            assert y - x == change
# Extract only the pinned pure Python models. No project imports, device or image.
src = (ecu / "m59tel.py").read_text()
names_used = "target_data target_starts trim_rule trim_count trim_near trim_steps cylconfig Trim8".split()
ns = {"collections": collections}
for node in ast.parse(src).body:
    if getattr(node, "name", "") in names_used or (isinstance(node, ast.Assign) and
            node.lineno in {211,397,398,400,401,402,406,410,411,412,413,414,419,420,421,
                            480,2180,2181,2182,2183,2184,2807,2808}):
        exec(compile(ast.Module([node], []), "m59tel.py", "exec"), ns)
goal = ns["target_starts"](ns["target_data"]({int(k):v for k,v in recipes[names[8]]["target"].items()}))
assert goal == (1229,1229,0,0)
for release, own, window, thresholds, reach in [
    (10,(128,138,134,128),256,(1229,),4),
    (12,(131,136,134,127),256,(1229,3687),4),
    (13,(128,137,132,131),64,(2048,3687,5325),6)]:
    rule = ns["trim_rule"](release)
    assert (rule.window, rule.dead, rule.far, rule.reach) == (window,thresholds[0],thresholds[1:],reach)
    if release == 13:
        assert tuple([m13["fuel"][str(c)]["idle"][1] for c in (1,3,4,2)]) == own
    for v in range(-32768,32768):
        assert ns["trim_count"](v,rule) == (2048+max(-2032,min(v,2032)))//(window//16)
    def legal(f):
        return sum(f)==528 and all(124<=x<=140 and abs(x-y)<=reach for x,y in zip(f,own))
    states = []
    for f in it.product(range(124,141),repeat=4):
        assert ns["trim_near"](f,own,reach)==legal(f)
        if legal(f):
            states.append(f)
    counts = collections.Counter()
    for f in states:
        for i,j in it.permutations(range(4),2):
            for d in [t+b for t in thresholds for b in (-1,0,1)] + [65024]:
                sums = [256+d//2]*4
                sums[i], sums[j] = 256+d,256
                n = min(sum(d>=t for t in thresholds),140-f[i],f[j]-124,
                        own[i]+reach-f[i],f[j]-own[j]+reach)
                got = ns["trim_steps"](sums,f,own,rule=rule)
                assert got == ((i,j,n) if n else None)
                counts[n]+=1
    displays = collections.Counter(ns["cylconfig"](f,own) for f in states)
    print(release,len(states),dict(counts),len(displays),max(displays.values()))
    model = ns["Trim8"](own,start=goal,rule=rule)
    for _ in range(32+window//2):
        assert model.evaluation([0]*4) is None
    model.evaluation([0]*4,loop=False)
    assert model.n==128 and model.settle==0
    for _ in range(32+window//2):
        model.evaluation([0]*4)
    print("split window",model.n,model.sums,model.four)
    assert model.n==0
    for _ in range(window):
        model.evaluation([32767]*4)
    assert model.sums==[65535,65535,65280,65280]

# Hit the R13 boundary with constant words, using the same decoded windows.
# Both targeted cylinders have the same encoded target.
cns = {"TRIM_DEAD": .3, "TRIM_REACH": 4, "LOWEST":124, "HIGHEST":140, "CYL":ns["FIRING"]}
for node in ast.parse((ecu / "cylfuel.py").read_text()).body:
    if getattr(node,"name","") == "trim_step":
        exec(compile(ast.Module([node], []), "cylfuel.py", "exec"), cns)
words = (125,-2,100,100)
model = ns["Trim8"](own,start=goal,rule=rule)
for _ in range(32+64):
    move = model.evaluation(words)
assert move == (0,1)
means = dict(zip(ns["FIRING"],[w/256 for w in words]))
assert cns["trim_step"](means,dict.fromkeys(means,0),dict(zip(means,own)),.5,6,{1:-.3,3:-.3}) is None
print("R13 edge",model.sums,model.four)
