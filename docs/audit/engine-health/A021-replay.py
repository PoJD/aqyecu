"""A021. Run with Python 3 from the repository root at ddcf122. Offline only."""
import ast
import itertools
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path


def select(path, names, **scope):
    """Load only pure functions to avoid importing device and capture dependencies."""
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in names]
    assert len(tree.body) == len(names)
    exec(compile(tree, path, "exec"), scope)
    return scope


student = select("tools/abtest.py", ["student"], statistics=statistics)["student"]
for n in (5, 7, 13):
    print(n, "pairs, approximate 95% half-width", round(student(.95, n-1)*7/math.sqrt(n), 2))
a, b = 37, 31
assert a >= 30 and b-a <= -5 and min(a, b) >= 31
print("Both decision branches match", a, b)

m = select("ecu/m59tel.py", ["trim_near", "display_fours", "display_exact", "cylconfig"],
           itertools=itertools, FUEL_LOW=124, FUEL_HIGH=140, DISPLAY_REACH=4)
own = (128, 137, 132, 131)  # R13 firing order 1,3,4,2
groups = defaultdict(set)
for four in itertools.product(range(124, 141), repeat=4):
    delta = [v-c for v, c in zip(four, own)]
    if sum(delta) or max(map(abs, delta)) > 6:
        continue
    number = int("".join(str(min(9, max(1, 5+delta[i]))) for i in (0, 3, 1, 2)))
    assert m["cylconfig"](four, own) == number
    groups[number].add(four)

for number, group in groups.items():
    assert set(m["display_fours"](number, own, 6)) == group
print("Group sizes", Counter(map(len, groups.values())))
print("Unique, display_exact", Counter((len(g) == 1, m["display_exact"](f, own))
                                      for g in groups.values() for f in g))
print("Ambiguous digit sums", Counter(sum(map(int, str(k))) for k, g in groups.items()
                                      if len(g) > 1))
for k in (8158, 9515, 1918):
    print(k, sorted(groups[k]))
