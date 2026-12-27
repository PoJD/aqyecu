"""E07. From the pinned aqyecu root, python3 -IB /absolute/path/E07.py.
Use only checked public source fragments and synthetic tables. No ECU image.
"""
import ast
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace


def source(path, expected):
    data = Path(path).read_bytes()
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == expected
    return data.decode()


# E01 established inheritance. Extract only the numeric definitions needed here.
img = ast.parse(source("ecu/m59img.py", "21971dfef9a93eeef75b768bbdd7afe0b2c56f44"))
sm = ast.parse(source("ecu/sparkmap.py", "db74cbec30b215882d3228506e228d133eacdc0c"))
entry, = json.loads(source("ecu/spark_recipes.json",
                           "a24e70bc340b50ae286866642f27693b9cea17e5")).values()
d = {}
for node in img.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        key = node.targets[0].id
        if key in {"SPARK_MAP_RPM", "SPARK_MAP_LOAD", "AIR_SPARK_RPM",
                   "AIR_SPARK_POINTS", "AIR_SPARK_NEUTRAL", "WOT_STEPS", "WOT2_STEPS"}:
            d[key] = eval(compile(ast.Expression(node.value), "m59img", "eval"), d)
m = SimpleNamespace(**d)
names = {"_between", "lookup", "angle", "curve_at", "air_steps"}
env = dict(math=math, m59img=m, RPM=m.SPARK_MAP_RPM, LOAD=m.SPARK_MAP_LOAD,
           AIR_RPM=m.AIR_SPARK_RPM, NEUTRAL=60, STEP_DEG=0.75)
exec(compile(ast.Module([f for f in sm.body if isinstance(f, ast.FunctionDef)
                         and f.name in names], []), "sparkmap", "exec"), env)
# WOT3 replaces 5000 only. WOT4 removes that row. No inference of other bytes.
rows = [[0] * 16 for _ in range(16)]
for rpm, (loads, old, steps) in m.WOT2_STEPS.items():
    if rpm == 5000:
        continue
    for a, v, s in zip(loads, old, steps):
        rows[m.SPARK_MAP_RPM.index(rpm)][m.SPARK_MAP_LOAD.index(a)] = v + s
    print(rpm, loads, steps)
air = [[30] * 8 for _ in range(8)]  # neutral lower rows for illustration only
for t, (old, new) in entry["air"]["5000"].items():
    assert old == 30
    air[-1][[round(p) for p in m.AIR_SPARK_POINTS].index(int(t))] = new
print("last row", air[-1])


def exact(t):
    x = m.AIR_SPARK_POINTS
    t = min(max(t, x[0]), x[-1])
    i = next(k for k in range(7) if x[k + 1] >= t)
    w = Fraction(t - x[i]) / Fraction(x[i + 1] - x[i])
    return 30 - air[-1][i] + w * (air[-1][i] - air[-1][i + 1])


for rpm in (4000, 4040, 4500, 4800, 5000, 5600, 6520, 6600):
    for raw in range(256):
        t = 0.75 * raw - 48
        share = Fraction(min(rpm - 4000, 1000), 1000)
        assert env["air_steps"](air, rpm, t) == -math.ceil(exact(t) * share)
print("8 x 256 cases matched")
for t in (9.75, 10.5, 12, 16, 20.25, 25, 35, 39.75, 40, 40.5, 50.25, 60, 75, 90):
    print(t, env["air_steps"](air, 5600, t))
cv = ([640, 2000, 4000, 6000], [30, 31, 32, 33])
base = env["angle"](rows, cv, 5600, 140)
print("5600 A6 140", base, base + 0.75 * env["air_steps"](air, 5600, 40.5))
print("5900 A6 120", env["lookup"](rows, 5900, 120), "original", (66+73)/2)
# H/open.md:3714. Illustrative one-sided 95% bound under a constant Poisson rate.
print("0 in 18 s, upper per 10 s", -math.log(.05)*10/18)
