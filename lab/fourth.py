#!/usr/bin/env python3
"""The kept models on the first captures behind release 19's write -- the
fourth round (30/12/2026): what is asked, by rules written while no such
capture exists. **Blind**: no weight, form or limit below was chosen on one.

    python lab/fourth.py freeze [--write]           # the knock's two lines on everything to `164`: lab/knock-next.json
    python lab/fourth.py knock | calm CAPTURE...    # K1'', K3'', KO; S3''
    python lab/held.py speed | touch | burn CAPTURE...   # S1, S2, B2, as they were

**The knock's line fitted anew** (`lab/knock-next.json`). The kept one was
taught on `90` to `132`, in which every cylinder had one spark, and foretold
27 knocks of `147` to `164` where 72 came: a tenth of cylinder 4's, a
quarter of 1's. Two lines on every capture to `164`, each cylinder's row at
its own spark:

    again   the engine speed, the spark, the intake air
    own     the same, and each cylinder's own slope by the spark

    K1''  `again` over one rate a cylinder (both on the captures to `164`): as K1 -- over nought in all
          and on two thirds of the captures with a voice, three at least
    K3''  the count inside nine chances of ten of what `again` foretells: the four together, and 1, 2, 3
          and 4 each by itself; a cylinder outside is said, and does not undo the four
    KO    a cylinder's own slope is worth its numbers where `own` is over `again` by the same count

**S3'' asks of a warm idle**: a calm pass is inside what the cell was shown
with the intake air inside its range, the learnt idle air off a write's word
*and the coolant at 80 degC and over*. The third round had it over on `162`
alone, and every one of those passes was at 48 to 73 degC; the same
capture's warm idle at the end is missed by 0.6 %.

**B1' is not asked again**: written for three captures as "all but one", it
let one of fourteen be wrong. In its place B1'': over its own doubt on two
thirds of the captures, three at least, and over all of them."""
import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import burn as burnlib  # noqa: E402
import crank  # noqa: E402
import engine  # noqa: E402
import held  # noqa: E402
import knock as knocklib  # noqa: E402
import third  # noqa: E402

KEPT = os.path.join(HERE, "knock-next.json")
TO_164 = third.TO_146 + third.NEXT3
LINES = {"again": ((0, 1, 2), ()), "own": ((0, 1, 2), (1,))}
#: The two lines' weights and draws as `freeze --write` fitted them 30/12/2026.
FROZEN = "d5f92e061f824ad103e2945d1810e61a3228b6b91ab516655d8935c083b1b621"
WARM_C = 80.0


def digest():
    with open(KEPT, encoding="utf-8") as fh:
        lines = json.load(fh)["lines"]
    return hashlib.sha256(json.dumps([[lines[n]["line"], lines[n]["draws"]] for n in LINES], sort_keys=True).encode()).hexdigest()


def freeze(tables_dir=None, write=False, out=sys.stdout):
    r = knocklib.rows(TO_164, tables_dir)
    base = knocklib.Rate().fit(r)
    caps = sorted(int(c) for c in np.unique(r["capture"]))
    kept = {"what": "lab/fourth.py freeze: the knock's lines on everything to 164, fitted before release 19 had driven", "captures": caps,
            "seconds": float((r["cyl"] == 0).sum() * r["s"]), "knocks": [int(r["k"][r["cyl"] == i].sum()) for i in range(4)],
            "rate": [round(float(v), 8) for v in base.rate], "lines": {}}
    print(f"{kept['seconds']:.0f} s of pulls in {len(caps)} captures, knocks {' / '.join(map(str, kept['knocks']))}", file=out)
    for name, (use, own) in LINES.items():
        make = lambda: knocklib.Line(use=use, own=own)                                             # noqa: E731,B023
        line, w = make().fit(r), knocklib.doubt(r, make, knocklib.DRAWS)
        kept["lines"][name] = {"line": line.to_json(), "draws": [[round(float(v), 4) for v in row] for row in w]}
        lo, hi = np.exp(np.percentile(w, 5, axis=0)), np.exp(np.percentile(w, 95, axis=0))
        said = ", ".join(f"{math.exp(line.w[4 + j]):.2f} ({lo[4 + j]:.2f} to {hi[4 + j]:.2f}) {third.CONDITIONS[c]}" for j, c in enumerate(use))
        level = " / ".join(f"{10 * math.exp(line.w[i]):.3f}" for i in range(4))
        print(f"{name}: knocks a 10 s at 5,000 rpm, 22 deg, 15 degC: {level}; x {said}", file=out)
        if own:
            by = line.w[4 + use.index(1)] + line.w[4 + len(use):]
            print("  a degree, by cylinder: x " + " / ".join(f"{math.exp(v):.2f}" for v in by), file=out)
        told = line.predict(r) * r["s"]
        print("  on what it was fitted to, by cylinder: " + " / ".join(f"{told[r['cyl'] == i].sum():.1f}" for i in range(4)), file=out)
    if write:
        with open(KEPT, "w", encoding="utf-8") as fh:
            json.dump(kept, fh)
            fh.write("\n")
        print(f"kept: {os.path.relpath(KEPT)}, {digest()}", file=out)
    return kept


def said(captures):
    old = sorted(set(captures) & set(TO_164)) or [c for c in captures if c < 165]
    if old:
        raise SystemExit(f"the fourth round is blind: {', '.join(map(str, old))} was there when it was written")


def knock(captures, tables_dir=None, out=sys.stdout, rows=None):
    """K1'', K3'' and KO on the pulls of `captures`."""
    said(captures)
    if digest() != FROZEN:
        raise SystemExit("lab/fourth.py: lab/knock-next.json is not what was frozen for this round")
    with open(KEPT, encoding="utf-8") as fh:
        kept = json.load(fh)
    r = rows or knocklib.rows(captures, tables_dir)
    lines = {n: knocklib.Line.from_json(d["line"]) for n, d in kept["lines"].items()}
    base = knocklib.Rate()
    base.rate = np.array(kept["rate"])
    like = {"rate": knocklib.likelihood(r, base.predict(r)), **{n: knocklib.likelihood(r, m.predict(r)) for n, m in lines.items()}}
    voiced = [int(c) for c in np.unique(r["capture"]) if (r["capture"] == c).sum() / 4 * r["s"] >= knocklib.VOICE_S]
    found = {"seconds": float((r["cyl"] == 0).sum() * r["s"]), "knocks": [int(r["k"][r["cyl"] == i].sum()) for i in range(4)]}
    for rule, a, b in (("K1''", "again", "rate"), ("KO", "own", "again")):
        d = 1000.0 * (like[a] - like[b])
        voices = {c: float(d[r["capture"] == c].mean()) for c in voiced}
        found[rule] = (round(float(d.mean()), 3),) + held.knock_gains(float(d.mean()), voices)
        print(f"{rule}: {found[rule]}", file=out)
    draws = [knocklib.Line.from_json(kept["lines"]["again"]["line"], w) for w in kept["lines"]["again"]["draws"]]
    every, told = np.array([m.predict(r) for m in draws]) * r["s"], lines["again"].predict(r) * r["s"]
    found["K3''"] = {}
    for name, m in [("the four", np.ones(len(r["k"]), dtype=bool))] + [(f"cylinder {i + 1}", r["cyl"] == i) for i in range(4)]:
        ok, few, many = held.count_inside(int(r["k"][m].sum()), every[:, m].sum(axis=1))
        found["K3''"][name] = {"counted": int(r["k"][m].sum()), "foretold": round(float(told[m].sum()), 2), "few": round(few, 4),
                               "many": round(many, 4), "inside": ok}
        print(f"K3'' {name}: {int(r['k'][m].sum())} counted, {told[m].sum():.1f} foretold: {'inside' if ok else 'OUTSIDE'}", file=out)
    return found


def warm_inside(captures, span, tables_dir=None, read=None):
    """`third.calm_inside()` with the coolant's condition: {capture: [calm passes, the share inside]}."""
    a, b = next((a, b) for band, a, b in held.BANDS if held.S3_CELL.endswith(band))
    out = {}
    for n in captures:
        w = engine.windows(crank.of([n], tables_dir), engine.WARM + engine.FREE, engine.FREE)
        if not len(w["y"]):
            continue
        _, asked, kind, since = engine.missed(engine.Nothing(), w)
        mine = asked[..., 1] & kind[..., 1] & ~kind[..., 2] & (since > a) & (since <= b)
        air, new = w["steady"][..., 1][mine], third.fresh(w["t"][:, 1:][mine], *(read or third.words)(n))
        ok = (air >= span[0]) & (air <= span[1]) & ~new & (w["x"][..., crank.COOLANT][mine] >= WARM_C)
        out[int(n)] = [int(mine.sum()), round(float(ok.mean()), 3) if mine.any() else None]
    return out


def calm(captures, tables_dir=None, out=sys.stdout, asked=True):
    """S3''."""
    if asked:
        said(captures)
    held.frozen(["engine"])
    models = [engine.Nothing(), engine.Engine.kept()]
    by = {}
    for n in captures:
        w = engine.windows(crank.of([n], tables_dir), engine.WARM + engine.FREE, engine.FREE)
        if len(w["y"]):
            by[int(n)] = {m.name: {k: held._cell(v) for k, v in held.speed_cells(*engine.missed(m, w)).items()} for m in models}
    got = held.calm_rule(by, warm_inside(captures, held.shown_intake(tables_dir), tables_dir), models[1].name, models[0].name)
    for k, v in got.items():
        print(f"S3'' {k}: {v}", file=out)
    return got


def burn_rule(net, doubt, captures):
    """B1'': {answer: "holds" | "does not hold" | "too few captures"} of `held.burn()`'s figures."""
    out = {}
    for k, answer in enumerate(burnlib.ANSWERS):
        over = sum(net[c][k] > doubt[c][k] for c in captures)
        out[answer] = ("too few captures" if len(captures) < held.CAPTURES else "holds" if net["all"][k] > doubt["all"][k]
                       and over >= math.ceil(held.SHARE * len(captures) - 1e-9) else "does not hold")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("part", choices=("freeze", "knock", "calm"))
    ap.add_argument("captures", nargs="*", type=int)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--tables")
    a = ap.parse_args(argv)
    if a.part == "freeze":
        freeze(a.tables, a.write)
    elif not a.captures:
        raise SystemExit("name the captures")
    else:
        (knock if a.part == "knock" else calm)(a.captures, a.tables)
    return 0


if __name__ == "__main__":
    sys.exit(main())
