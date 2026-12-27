"""Recompute paired effects using the pinned aqyecu block reader."""
import glob

import abtest
import numpy as np
from scipy.stats import t


def interval(x, level):
    half = t.ppf((1 + level) / 2, len(x)-1) * x.std(ddof=1) / np.sqrt(len(x))
    return np.round([x.mean()-half, x.mean()+half], 3).tolist()


est = []
for num in ("135", "137", "138", "141", "142"):
    path, = glob.glob(f"test/fixtures/{num}_*.txt")
    pairs, seen, _ = abtest.pairs_of(path)
    print(num, seen)
    for group in sorted(set(p["order"] for p in pairs)):
        ps = [p for p in pairs if p["order"] == group]
        print("order", group, "settings", ps[0]["a"], ps[0]["b"],
              "verdict", abtest.judged(abtest.differences(ps))[0])
        for key in ("steps", "health", "falls10", "rpm", "spark", "lambda", "misf", "swing"):
            rows = [p for p in ps if key in p["got"]]
            if len(rows) < 2:
                continue
            x = np.array([p["got"][key] for p in rows])
            a, b = x.mean(axis=0)
            d = (x[:, 1]-x[:, 0]) * (100/a if key == "steps" else 1)
            n = len(d)
            print(key, n, "A B delta", np.round([a, b, d.mean()], 4),
                  "95%", interval(d, .95))
            if key == "steps":
                print("90%", interval(d, .90), "halves",
                      np.round([part.mean() for part in np.array_split(d, 2)], 3))
                print("below 30 C", sum(p["intake"] is not None and
                                       p["intake"] < 30 for p in rows))
                for size in (2, 4):
                    if n % size == 0 and n >= 2*size:
                        blocks = d.reshape(-1, size).mean(axis=1)
                        print("group", size, "90%", interval(blocks, .90))
    assert len(seen) == 1
    n = int(num)
    ps = [p for p in pairs if "steps" in p["got"] and "health" in p["got"]]
    print("unpaired blocks", n, sorted(set(range(64)) - {b for p in ps for b in p["blocks"]}))
    if n not in (138,141,142): continue
    for lo,hi in [(0,100),(0,30),(30,45),(45,100)]:
        rows=[p for p in ps if p["intake"] is not None and lo <= p["intake"] < hi]
        if len(rows)<2: continue
        a,b = np.array([p["got"]["steps"] for p in rows]).T
        x=(b-a)*100/a.mean()
        h=np.array([v-u for p in rows for u,v in [p["got"]["health"]]])
        def stats(y):
            return np.round([y.mean(),t.ppf(.975,len(y)-1)*y.std(ddof=1)/np.sqrt(len(y))],3)
        print(lo,hi,len(x),stats(x),stats(h))
        if hi==100 and lo==0:
            print("order",*[np.mean([v for p,v in zip(rows,x) if (p['blocks'][0]<p['blocks'][1])==flag]) for flag in [True,False]])
            if n in (138,141): est.append((x.mean(), x.var(ddof=1)/len(x)))
v,w=np.array(est).T
print("fixed", np.average(v,weights=1/w),1.96/np.sqrt((1/w).sum()))
