#!/usr/bin/env python3
"""The third round: the kept models on every capture from `147` to `164`,
by rules written before a score was read (30/12/2026, *the owner*: what is
left of docs/proposals.md's F15, all that can be done).

`held.py` has the first two rounds (`136`-`142`, `143`-`146`) and the
rules; this is the same weights, frozen by the same digests, on what was
recorded since -- **releases 16, 17 and 18, none of which a model saw a
pass of** -- and the knock's rivals that the last round asked for.

**None of it is blind to the project.** Every capture was read by the tools
the day it was driven, and the documents hold its knocks by cylinder and by
the evening's full throttle (`docs/engine-health/refuted.md` D21). No
weight, no input and no constant here was chosen on them, but for the two
heat lines, whose *form* came from `91`-`161` (that is why they are asked of
`162` and `164` alone), and the kept knock line's use of a cylinder's own
spark, which was written before release 16's drives (`lab/README.md`, *Step
7*).

    air     A1' as written (`held.air_next()`): the 41 weights against a map
            read between its points.
    speed   S1 as written (`held.gains()`), on `NEXT3`. **The lively cells
            want three captures with a voice**; `144` and `146` had one in
            the last round, and where `NEXT3` alone has fewer than three
            they are read with those two beside it, said so.
            S3 (the cell's calm idle within twice "nothing changes") with
            the condition the last round left to be written: a calm pass is
            *inside what the cell was shown* with the intake air inside what
            it learnt from **and the learnt idle air (055.3) off the value a
            write leaves** -- `8000`, release 18's `7800` (`fresh()`).
    touch   S2 as written: `154`'s touches and whatever others there are.
    burn    B1' as written (a gain over its own doubt), B2 beside it. The
            network left `calm.py` for the line on the last round; asked
            again because the rule said "the captures after `146`".
    idle    the transformer (`lm.py`): L1 and L2 as written, the first blind
            score of either.
    pull    P1 and P3 as written on the pulls of `NEXT3`; P2 (the top) with
            every pull that reaches over 6,000 rpm since `136`, as written.
    knock   K1 to K3 of the kept line, as written, on `NEXT3`, a cylinder's
            spark the common one and its own step.
            KL  **the line with the load** (`knock.LOAD_USE`) fitted to
                every capture to `146`: "knows the charge" if it passes K1
                here where the kept line does not. *It was to be frozen
                before release 16's drive and was not*: it is fitted now, to
                those captures alone, by code that has not changed since,
                no number of it chosen; what that is worth is less than a
                freeze in time, and is said wherever it is read.
            KH  **the heat**: three lines fitted to `91`-`161` -- the three
                conditions; those and the full throttle the evening had made
                (`knock.hot()`); those and the oil -- asked of `162` and
                `164`, 17 minutes of full throttle in one evening on one
                setting but for a step of cylinder 3. A heat *foretells*
                where its gain in the counts' likelihood over the three
                conditions' line is over nought on both captures and over
                all, and over its own doubt (the spread of that gain over
                the `knock.DRAWS` fits on the captures drawn anew, the same
                draw for both lines); *is against it* where the gain is
                under nought by as much on the same terms; else *nothing is
                shown*. **Known before the rule**: the evening's hot part
                knocked no more than its cool one ("It holds hot"), so
                "foretells" is not expected, and eleven knocks will not
                carry much either way.

    python lab/third.py freeze [--write]        # the knock's rivals fitted (lab/knock-rivals.json)
    python lab/third.py air | speed | touch | burn | idle | pull | knock [--tables DIR]
    python lab/third.py all [--write]           # every part; --write: lab/held-third.json

`numpy` alone."""
import argparse
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import crank  # noqa: E402
import engine  # noqa: E402
import held  # noqa: E402
import knock as knocklib  # noqa: E402
import lm  # noqa: E402
import pull as pulllib  # noqa: E402
import pulls as pullslib  # noqa: E402
import tables  # noqa: E402

KEPT = os.path.join(HERE, "held-third.json")
RIVALS = os.path.join(HERE, "knock-rivals.json")
#: Every capture from `147` to `164`: the engine runs on each.
NEXT3 = tuple(range(147, 165))
#: The last round's two with a voice in the lively cells.
LIVELY_BEFORE = (144, 146)
#: What the load's line and the heat's are fitted to, and what the heat's are asked of.
TO_146 = pulllib.TAUGHT + pulllib.HELD
TO_161 = TO_146 + tuple(n for n in NEXT3 if n <= 161)
HEAT_ON = (162, 164)
#: The transformer's weights as committed 28/12/2026, and the rivals' as
#: `freeze --write` fitted them 30/12/2026 (`digests()`).
FROZEN = {"idle": "e869abaa54c91602953550e02d5d378b4f1bf66f555e9c5e8f69466602d02d99",
          "rivals": "c666fb1866f27be2cfde091ac9282f6e45193728412f262677b717a3c009b98b"}
#: The learnt idle air's page comes every 400 ms or so: a value older than this says nothing.
WORD_OLD_S = 5.0


# --- the knock's rivals ------------------------------------------------------------------------

LINES = {"load": (TO_146, knocklib.LOAD_USE), "three": (TO_161, knocklib.USE),
         "made": (TO_161, knocklib.MADE_USE), "oil": (TO_161, knocklib.OIL_USE)}


def freeze(tables_dir=None, write=False, out=sys.stdout):
    """The four lines fitted, each with its draws -- the same captures drawn
    for the three that are compared with each other."""
    kept = {"what": "lab/third.py freeze: the knock's rivals, fitted before the third round's score was read", "lines": {}}
    for name, (captures, use) in LINES.items():
        r = knocklib.hot(knocklib.rows(captures, tables_dir), tables_dir)
        make = lambda: knocklib.Line(use=use)                                                      # noqa: E731,B023
        line = make().fit(r)
        w = knocklib.doubt(r, make, knocklib.DRAWS)
        caps = sorted(int(c) for c in np.unique(r["capture"]))
        kept["lines"][name] = {"captures": caps, "seconds": float((r["cyl"] == 0).sum() * r["s"]),
                               "knocks": [int(r["k"][r["cyl"] == i].sum()) for i in range(4)],
                               "line": {"w": [round(float(v), 6) for v in line.w], "ridge": line.ridge, "use": list(use)},
                               "draws": [[round(float(v), 4) for v in row] for row in w]}
        lo, hi = np.exp(np.percentile(w, 5, axis=0)), np.exp(np.percentile(w, 95, axis=0))
        print(f"{name}: {kept['lines'][name]['seconds']:.0f} s of pulls in {len(caps)} captures, knocks "
              f"{' / '.join(map(str, kept['lines'][name]['knocks']))}; the rate x "
              + ", ".join(f"{np.exp(line.w[4 + j]):.2f} ({lo[4 + j]:.2f} to {hi[4 + j]:.2f}) {CONDITIONS[c]}" for j, c in enumerate(use)),
              file=out)
    if write:
        with open(RIVALS, "w", encoding="utf-8") as fh:
            json.dump(kept, fh)
            fh.write("\n")
        print(f"kept: {os.path.relpath(RIVALS)}, {digests()['rivals']}", file=out)
    return kept


CONDITIONS = {0: "a 1,000 rpm", 1: "a degree", 2: "10 degC of intake air", 4: "5 of A6", 5: "an e-fold of the full throttle made", 6: "5 degC of oil"}


def digests():
    """{"idle": the transformer's weights', "rivals": the four lines'}: SHA-256."""
    with open(lm.KEPT, encoding="utf-8") as fh:
        idle = json.load(fh)["net"]
    out = {"idle": hashlib.sha256(json.dumps(idle, sort_keys=True).encode()).hexdigest(), "rivals": None}
    if os.path.isfile(RIVALS):
        with open(RIVALS, encoding="utf-8") as fh:
            lines = json.load(fh)["lines"]
        out["rivals"] = hashlib.sha256(json.dumps([[lines[n]["line"], lines[n]["draws"]] for n in LINES], sort_keys=True).encode()).hexdigest()
    return out


def frozen(which):
    got = digests()
    if got[which] is None or got[which] != FROZEN[which]:
        raise SystemExit(f"lab/third.py: '{which}' is not what was frozen for this score ({str(got[which])[:12]} for "
                         f"{str(FROZEN[which])[:12]})")


def rivals():
    """{name: (the line, its draws)}."""
    with open(RIVALS, encoding="utf-8") as fh:
        lines = json.load(fh)["lines"]
    return {n: (knocklib.Line.from_json(d["line"]), [knocklib.Line.from_json(d["line"], w) for w in d["draws"]])
            for n, d in lines.items()}


def heat_rule(gain, voices, spread):
    """KH: `gain` over all the rows, `voices` {capture: its gain}, `spread`
    the gain's over the draws."""
    if len(voices) < 2:
        return "too few captures"
    if gain > spread and all(v > 0 for v in voices.values()):
        return "foretells"
    if gain < -spread and all(v < 0 for v in voices.values()):
        return "is against it"
    return "nothing is shown"


def knock(tables_dir=None, out=sys.stdout):
    found = {"kept": held.knock(NEXT3, tables_dir, out)}
    frozen("rivals")
    lines = rivals()
    taught = knocklib.rows(TO_146, tables_dir)
    r = knocklib.hot(knocklib.rows(NEXT3, tables_dir), tables_dir)
    base = knocklib.Rate().fit(taught)
    line = lines["load"][0]
    d = 1000.0 * (knocklib.likelihood(r, line.predict(r)) - knocklib.likelihood(r, base.predict(r)))
    voices = {int(c): round(float(d[r["capture"] == c].mean()), 3) for c in np.unique(r["capture"])
              if (r["capture"] == c).sum() / 4 * r["s"] >= knocklib.VOICE_S}
    verdict = held.knock_gains(float(d.mean()), voices)
    told = line.predict(r) * r["s"]
    found["load"] = {"gain": round(float(d.mean()), 3), "captures": {str(c): v for c, v in voices.items()}, "k1": list(verdict),
                     "counted": [int(r["k"][r["cyl"] == i].sum()) for i in range(4)],
                     "foretold": [round(float(told[r["cyl"] == i].sum()), 2) for i in range(4)],
                     "knows_the_charge": verdict[0] == "holds" and found["kept"]["k1"][0] != "holds"}
    print(f"  KL  the line with the load, fitted to {TO_146[-1]}: {d.mean():+.3f} thousandths of a nat a row over one rate a cylinder, "
          f"over nought on {verdict[1]} of {verdict[2]} captures -- {verdict[0]}; "
          + ("it knows the charge" if found["load"]["knows_the_charge"] else "not shown to know the charge")
          + f"; counted {' / '.join(map(str, found['load']['counted']))}, foretold {' / '.join(f'{v:.1f}' for v in found['load']['foretold'])}", file=out)
    h = knocklib.take(r, np.isin(r["capture"], HEAT_ON))
    ref, refs = lines["three"]
    of_ref = knocklib.likelihood(h, ref.predict(h))
    found["heat"] = {"seconds": float((h["cyl"] == 0).sum() * h["s"]), "knocks": [int(h["k"][h["cyl"] == i].sum()) for i in range(4)],
                     "made_s": [round(float(h["made"].min())), round(float(h["made"].max()))],
                     "foretold_three": round(float((ref.predict(h) * h["s"]).sum()), 2)}
    print(f"  KH  {', '.join(f'`{c}`' for c in HEAT_ON)}: {found['heat']['seconds']:.0f} s from {knocklib.LOWEST:,.0f} rpm, the evening's full throttle "
          f"{found['heat']['made_s'][0]} to {found['heat']['made_s'][1]} s; {int(h['k'].sum())} knocks counted, {found['heat']['foretold_three']:.1f} by the three conditions", file=out)
    for name in ("made", "oil"):
        line, draws = lines[name]
        d = 1000.0 * (knocklib.likelihood(h, line.predict(h)) - of_ref)
        over = [1000.0 * float(np.mean(knocklib.likelihood(h, a.predict(h)) - knocklib.likelihood(h, b.predict(h)))) for a, b in zip(draws, refs)]
        voices = {int(c): round(float(d[h["capture"] == c].mean()), 3) for c in HEAT_ON}
        verdict = heat_rule(float(d.mean()), voices, float(np.std(over)))
        told = float((line.predict(h) * h["s"]).sum())
        found["heat"][name] = {"gain": round(float(d.mean()), 3), "spread": round(float(np.std(over)), 3),
                               "captures": {str(c): v for c, v in voices.items()}, "foretold": round(told, 2), "verdict": verdict}
        print(f"      with {'the full throttle made' if name == 'made' else 'the oil'}: {told:.1f} foretold; {d.mean():+.3f} +-{np.std(over):.3f} over the three "
              f"conditions ({', '.join(f'{c}: {v:+.3f}' for c, v in voices.items())}) -- {verdict}", file=out)
    return found


# --- the engine's own speed --------------------------------------------------------------------

def word_values(release):
    """The learnt idle air's values that a write leaves."""
    sys.path.insert(1, os.path.join(tables.ROOT, "ecu"))
    import m59img
    own = m59img.own_air(release) if release is not None else None
    return {0x8000} | ({int(own)} if own is not None else set())


def words(capture):
    """(times, the learnt idle air's word, the values a write leaves) of a capture."""
    import canlog
    import ecuframe
    path = tables.find(capture)
    frames = canlog.parse_file(path)
    _, _, second = ecuframe.read_both(path, frames)
    got = [(r.t, r.fields["idle_learnt"]) for r in second if "idle_learnt" in r.fields]
    release = next((s["release"] for _, s in reversed(ecuframe.fuel_status(path, frames)) if s.get("whole")), None)
    return np.array([t for t, _ in got]), np.array([v for _, v in got]), word_values(release)


def fresh(t, times, values, left):
    """Which of the seconds `t` have the learnt idle air on a value a write
    leaves, as last heard; one not heard is taken as not."""
    if not len(times):
        return np.zeros(np.shape(t), dtype=bool)
    i = np.searchsorted(times, t, side="right") - 1
    ok = (i >= 0) & (t - times[np.maximum(i, 0)] <= WORD_OLD_S)
    return ok & np.isin(values[np.maximum(i, 0)], list(left))


def calm_inside(captures, span, tables_dir=None, read=words):
    """`held.calm_inside()` with the learnt idle air's condition: {capture:
    [calm passes, the share inside, the share of them on a write's word]}."""
    a, b = next((a, b) for band, a, b in held.BANDS if held.S3_CELL.endswith(band))
    out = {}
    for n in captures:
        w = engine.windows(crank.of([n], tables_dir), engine.WARM + engine.FREE, engine.FREE)
        if not len(w["y"]):
            continue
        _, asked, kind, since = engine.missed(engine.Nothing(), w)
        mine = asked[..., 1] & (kind[..., 1] == True) & (kind[..., 2] == False) & (since > a) & (since <= b)   # noqa: E712
        air, new = w["steady"][..., 1][mine], fresh(w["t"][:, 1:][mine], *read(n))
        ok = (air >= span[0]) & (air <= span[1]) & ~new
        out[int(n)] = [int(mine.sum()), round(float(ok.mean()), 3) if mine.any() else None,
                       round(float(new.mean()), 3) if mine.any() else None]
    return out


def speed(tables_dir=None, out=sys.stdout):
    found = held.speed(NEXT3, tables_dir, out)
    names = list(next(iter(found["by_capture"].values())))
    span = held.shown_intake(tables_dir)
    inside = calm_inside(found["captures"], span, tables_dir)
    s3 = held.calm_rule(found["by_capture"], {n: v[:2] for n, v in inside.items()}, names[2], names[0])
    found["S3"] = {"shown_intake_degC": [round(v, 1) for v in span], "inside": inside, "rule": s3}
    print(f"\nS3, the cell's calm idle within {held.S3_TIMES:.0f} times \"nothing changes\", asked where {100 * held.S3_SHOWN:.0f} % of the "
          f"calm passes stand in {span[0]:.0f} to {span[1]:.0f} degC and off a write's learnt idle air: {s3['S3']}", file=out)
    for n in found["captures"]:
        verdict, mine, other, share = s3[n]
        print(f"  {n}: {verdict}" + ("" if mine is None else f" -- the cell {mine:.1f} %, nothing changes {other:.1f} %")
              + ("" if share is None else f"; {100 * share:.0f} % of {inside[n][0]:,} inside, {100 * inside[n][2]:.0f} % on a write's word"), file=out)
    lively = [k for k in found["rules"] if k.startswith("lively")]
    short = [k for k in lively if any(v[0] == "too few captures" for v in found["rules"][k].values())]
    found["lively_with"] = None
    if short:
        print(f"\nthe lively cells with under {held.CAPTURES} voices ({', '.join(short)}), read with {', '.join(map(str, LIVELY_BEFORE))} beside them:", file=out)
        both = held.speed(LIVELY_BEFORE + NEXT3, tables_dir, out)
        found["lively_with"] = {"captures": both["captures"], "rules": {k: both["rules"][k] for k in short},
                                "equal": {m: {k: v[k] for k in short} for m, v in both["equal"].items()},
                                "by_capture": {n: {m: {k: c[k] for k in short} for m, c in by.items()} for n, by in both["by_capture"].items()}}
    return found


# --- the rest ----------------------------------------------------------------------------------------

def idle(tables_dir=None, out=sys.stdout):
    frozen("idle")
    return lm.score(NEXT3, tables_dir, out=out)


def pull(tables_dir=None, out=sys.stdout):
    found = held.pull(NEXT3, tables_dir, out)
    t = pulllib.rows(pulllib.HELD + NEXT3, tables_dir)
    t = {k: v[pulllib.known(t)] for k, v in t.items()}
    found["p2_since_136"] = {}
    for name, model in (("the ECU's own figure", pulllib.Said()), ("step 4's law", pulllib.Law()),
                        ("the curve", pulllib.kept_curve()), ("the network", pulllib.Torque.kept())):
        said = model.predict(t)
        ok = ~np.isnan(said - t["road"])
        off = [m - r for _, _, r, m in pulllib.top({k: v[ok] for k, v in t.items()}, said[ok])]
        found["p2_since_136"][name] = held.top_rule(off) + (len(off),)
        verdict, mean, err, n = found["p2_since_136"][name]
        print(f"  P2 since 136, {name}: {verdict}" + ("" if mean is None else f" -- {mean:+.1f} Nm") + ("" if err is None else f" +-{err:.1f}")
              + f" on {n} pulls", file=out)
    return found


def burn(tables_dir=None, out=sys.stdout):
    b = held.burn(NEXT3, tables_dir, out)
    b["rules_as_first_written"] = b["rules"]
    b["rules"] = held.burn_rules_next(b["the network"], b["doubt"], b[held.Controller.name], b["captures"])
    for answer, (b1, b2) in b["rules"].items():
        print(f"B1', B2 for {answer}: {b1}; {b2}", file=out)
    return b


PARTS = {"air": lambda t=None, out=sys.stdout: held.air_next(NEXT3, t, out), "speed": speed, "touch": lambda t=None, out=sys.stdout: held.touch(NEXT3, t, out), "burn": burn, "idle": idle, "pull": pull, "knock": knock}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("part", choices=tuple(PARTS) + ("all", "freeze", "weights"))
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--tables")
    a = ap.parse_args(argv)
    if a.part == "weights":
        for name, digest in digests().items():
            print(f"{name:8s}{digest}" + ("" if digest == FROZEN[name] else "   not the frozen one"))
        return 0
    if a.part == "freeze":
        freeze(a.tables, a.write)
        return 0
    if a.write and a.part != "all":
        raise SystemExit("--write keeps the whole score: `third.py all --write`")
    found = {"what": "the kept models on 147 to 164, by the rules written before the score was read (lab/third.py)",
             "frozen": {**held.FROZEN, **held.FROZEN_DRIVE, **FROZEN}, "captures": list(NEXT3)}
    for name, part in PARTS.items():
        if a.part in (name, "all"):
            print(f"\n=== {name}")
            found[name] = part(a.tables)
    if a.write:
        with open(KEPT, "w", encoding="utf-8") as fh:
            json.dump(found, fh, indent=1)
            fh.write("\n")
        print(f"kept: {os.path.relpath(KEPT)}, {os.path.getsize(KEPT):,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
