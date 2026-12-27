"""Offline R6 factor bounds. Run from the pinned aqyecu root."""
import ast
import itertools
import json
from pathlib import Path

recipe = "cylb-adv8-swing6-throttle-gate-wot4-air-tel8"
maps = json.loads(Path("ecu/cyl_recipes.json").read_text())[recipe]["maps"]
rows = [maps[c] for c in "1342"]
base = tuple(r[0][0] for r in rows)
assert all(row == [b]*8 for r,b in zip(rows,base) for row in r[:2])
print("idle", base, "relative %", [round(400*b/sum(base)-100,3) for b in base])
print("upper rows", [(min(v), max(v)) for r in rows for v in [sum(r[2:], [])]])
states = [s for s in itertools.product(*(range(max(b-4,124),min(b+4,140)+1)
                                         for b in base)) if sum(s)==sum(base)]
print("legal IMAGE", len(states), [(min(v),max(v)) for v in zip(*states)])
# Extract only the published arithmetic for an independent cross-check.
names = {"_seek", "_along", "_steps", "ecu_lookup"}
tree = ast.parse(Path("ecu/cylfuel.py").read_text())
tree.body = [f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in names]
ns = {}
exec(compile(tree, "ecu/cylfuel.py", "exec"), ns)
axes = (ns["_steps"]([20,25,37,50,75,100]),ns["_steps"]([36,43,50,60,70,90,110,130]))

def interp(a,b,k,n):
    return a + (1 if b >= a else -1)*(abs(b-a)*k//n)

def row_word(row,y):
    # 1480 rpm, outer load held.
    axis = [36,43,50,60,70,90,110,130]
    for i,(l,h) in enumerate(zip(axis,axis[1:])):
        if y <= h:
            return interp(row[i]*256,row[i+1]*256,max(0,y-l),h-l)
    return row[-1]*256

loads = {}
for y in range(256):
    loads.setdefault(tuple(row_word(r[2],y) for r in rows),y)
out = {}
checks = 0
for word,y in loads.items():
    for x in range(26,37):
        by = {}
        for i,col in enumerate(zip(*states)):
            for b in set(col):
                v = interp(b*256,word[i],x-25,12)//256
                table = [[b]*8]*2 + rows[i][2:]
                assert v == ns["ecu_lookup"](*axes,table,x,y)
                checks += 1
                by[i,b] = v
        def values(s):
            return tuple(by[i,b] for i,b in enumerate(s))
        ref = values(base)
        for s in states:
            val = values(s)
            out.setdefault(sum(val)-sum(ref),(x*40,y,s,val,ref))
            if x==30 and y==0 and s==(129,137,134,128):
                print("1200 rpm, A6=0",s,val,ref)
print("distinct row tuples",len(loads),"lookup checks",checks)
for d in sorted(out):
    print("sum delta vs B",d,"first witness",out[d])
