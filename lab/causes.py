#!/usr/bin/env python3
"""The two other ways of teaching step 3's cell what follows from what
(`docs/proposals.md` F15; 30/12/2026).

`engine.py`'s cell learnt from recordings alone, and learnt the regulator:
asked for a spark 3 deg earlier with nothing answering, it has the speed
fall. Both ways here start from the kept cell and teach it on, the
recordings it learnt from beside something new:

* `law`     **sparks and plates nobody answers, simulated.** A recorded
  window is run free on step 4's engine twice, as recorded and with the
  spark, the plate or both moved for a stretch of it by a chance amount;
  what the second run has more than the first is put on the recording's own
  air and speed, and the orders are moved with it (`simulated()`). The rest of the
  window stays the car's.
* `orders`  **the car's own stops in which the ECU changed its idle's
  setting block by block** (`ORDERED`): there the spark went by the speed
  under two laws in turn, so no one law read backwards fits both.

* `again`   **the control, thought of when the score of the two was in**: the
  same teaching on, on the recordings the kept cell learnt from and nothing
  else. What `orders` gains and this does not is the orders' and the later
  captures'; what both gain is only more teaching.

    python lab/teach.py --also law | orders | again [--write]   # the teaching: PyTorch's
    python lab/causes.py [--write]                       # the rules below, read; kept in lab/causes.json

**The rules, written before either was taught** (`TESTED`: held-out
captures neither learns from; the figures of a nudge as `engine.nudges()`):

    C1  the cause: with the spark 3 deg earlier and nothing answering the speed is up a second on and
        six seconds on, each on nine runs of ten, and six seconds on by 15 to 45 rpm (the twin says 30)
    C2  the price: at the calm idle and on the engine's own lively speed, by how long ago the speed was
        given, the median miss is no more than a tenth over the kept cell's, or 0.1 %, whichever is more
    C3  the same on 147 to 164, a capture a voice, by `held.py`'s rule: loses to the kept cell in no cell

C3's captures were recorded after every weight here learnt from, but their
score for the kept cell had been read when this was written: they are no
blind test, and a way that holds all three is asked again on what is
recorded from now on. **C1 for `law` says that the cell took in what it was
taught and nothing of the engine**: the cause is step 4's, and step 4's
stands on the twin's figures."""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine  # noqa: E402

KEPT = os.path.join(HERE, "causes.json")
WAYS = {"law": os.path.join(HERE, "engine-net-law.json"), "orders": os.path.join(HERE, "engine-net-orders.json"),
        "again": os.path.join(HERE, "engine-net-again.json")}
#: The stops with an order of two settings, and what is left of `engine.TEST` without the one of them in it.
ORDERED = (135, 137, 141, 142, 144, 145)
TESTED = tuple(n for n in engine.TEST if n not in ORDERED)
#: How far a spark, deg, and a plate, deg, are moved at the most.
SPARK_MOST, PLATE_MOST = 6.0, 0.8
#: The cells of C2 and C3, and C1's and C2's limits.
CELLS = tuple(f"{kind} {band}" for kind in ("calm", "lively") for band in ("0-1 s", "1-5 s", "5-30 s"))
UP_ON, UP_BY, DEARER, DEARER_PCT = 0.9, (15.0, 45.0), 1.1, 0.1

_X = engine.ORDERS + engine.GIVEN
SPARK, PLATE, LPLATE, CUT = (_X.index(n) for n in ("spark", "plate", "lplate", "cut"))


def moved(w, rng, free_from):
    """(the spark's, the plate's) movement, deg, (windows, passes): begun at a
    chance pass behind `free_from`, held to a chance later one or to the end,
    the spark's on two windows of three, the plate's on two of three. Nothing
    is moved while the driveline is closed or the fuel is cut, nor before."""
    n, length = w["x"].shape[:2]
    t = np.arange(length)[None]
    start = rng.integers(free_from, length - 50, n)[:, None]
    end = np.where(rng.random(n) < 0.5, length, start[:, 0] + rng.integers(50, length, n))[:, None]
    on = (t >= start) & (t < end)
    which = rng.integers(0, 3, n)[:, None]
    held = np.maximum.accumulate(w["closed"][:, 1:] | (w["x"][:, :, CUT] > 0.5), axis=1)
    on = on & ~held
    return (on * (which != 1) * rng.uniform(-SPARK_MOST, SPARK_MOST, n)[:, None],
            on * (which != 0) * rng.uniform(-PLATE_MOST, PLATE_MOST, n)[:, None])


def changed(w, spark, plate):
    """`w`'s orders with the movement on them: (x, steady)."""
    x, steady = w["x"].copy(), w["steady"].copy()
    x[:, :, SPARK] += spark
    steady[:, :, 0] = np.where(plate != 0, np.maximum(steady[:, :, 0] + plate, 0.5), steady[:, :, 0])
    x[:, :, PLATE] = np.where(plate != 0, steady[:, :, 0], x[:, :, PLATE])
    x[:, :, LPLATE] = np.where(plate != 0, np.log(np.maximum(steady[:, :, 0], 0.4)), x[:, :, LPLATE])
    return x, steady


def simulated(w, law, rng, free_from=50):
    """The windows `w` with an order nobody answered in each, and what `law`
    (`crank.Crank`) says it did to the air and the speed on top of them.
    Where it would stall the engine or run it out of the law's range the
    window is left as recorded."""
    spark, plate = moved(w, rng, free_from)
    x, steady = changed(w, spark, plate)
    was = law.run(w, free_from)
    now = law.run(dict(w, x=x, steady=steady), free_from)
    more = now - was
    speed = np.exp(w["y"][:, 1:, 1] + more[..., 1])
    good = np.isfinite(more).all((1, 2)) & (speed.min(1) > 450.0) & (np.abs(more[..., 1]).max(1) < 0.5)
    good = good[:, None, None]
    y = w["y"].copy()
    y[:, 1:] += np.where(good, more, 0.0)
    return dict(w, x=np.where(good, x, w["x"]), steady=np.where(good, steady, w["steady"]), y=y), good[:, 0, 0]


def cause(nudge):
    """C1 of `engine.nudges()`'s `spark` with the share up a second on."""
    ok = (nudge["up_1s"] >= UP_ON and nudge["up_share"] >= UP_ON and UP_BY[0] <= nudge["rpm_6s"] <= UP_BY[1])
    return "holds" if ok else "does not hold"


def price(mine, kept):
    """C2 of two `engine.judge()`s: (the verdict, the cells over)."""
    over = [f"{k[1]} {k[2]}" for k, v in kept.items() if k[0] == "speed" and "A/C" not in k[1] and v[0] is not None
            and mine[k][0] > max(DEARER * v[0], v[0] + DEARER_PCT)]
    return ("holds" if not over else "does not hold: " + ", ".join(over)), over


def nudged(model, cols, out=sys.stdout):
    found = engine.nudges(model, cols=cols, captures=TESTED, out=out)
    w = engine.windows(cols, engine.WARM + 1000, 1000)
    calm = engine.calm_idle(w)
    at = engine.WARM + 200
    more = engine.nudge(model, {k: v[calm] for k, v in w.items()}, "spark", 3.0, at)
    found["spark"]["up_1s"] = round(float((more[:, at + 50:at + 150, 1].mean(1) > 0).mean()), 2)
    return found


def score(tables_dir=None, out=sys.stdout):
    import held
    import third
    models = {"kept": engine.Engine.kept(), **{n: engine.Engine.kept(p) for n, p in WAYS.items()}}
    cols = engine.of(TESTED, tables_dir)
    w = engine.windows(cols, engine.WARM + engine.FREE, engine.FREE)
    found = {"what": "the two other ways of teaching step 3's cell, by the rules of lab/causes.py", "tested_on": list(TESTED), "ways": {}}
    scores = {n: engine.judge(m, w) for n, m in models.items()}
    engine.table(scores, out)
    by, pool = {}, {n: {} for n in models}
    for capture in third.NEXT3:
        v = engine.windows(engine.of([capture], tables_dir), engine.WARM + engine.FREE, engine.FREE)
        if not len(v["y"]):
            continue
        by[capture] = {}
        for n, m in models.items():
            cells = {k: x for k, x in held.speed_cells(*engine.missed(m, v)).items() if k in CELLS}
            by[capture][n] = {k: held._cell(x) for k, x in cells.items()}
            for k, x in cells.items():
                pool[n].setdefault(k, []).append(x)
    pooled = {n: {k: held._cell(np.concatenate(x)) for k, x in each.items()} for n, each in pool.items()}
    found["pooled"] = pooled
    found["orders | again"] = {k: held.gains(by, pooled, "orders", "again", k) for k in CELLS}
    print("\norders against again: " + "; ".join(f"{k} {v[0]} ({v[1]} of {v[2]})" for k, v in found["orders | again"].items()), file=out)
    for n, m in models.items():
        print(f"\n{n}:", file=out)
        found["ways"][n] = {"score": engine.as_rows(scores[n]), "nudge": nudged(m, cols, out)}
        if n == "kept":
            continue
        c3 = {k: held.gains(by, pooled, n, "kept", k) for k in CELLS}
        found["ways"][n]["C1"] = cause(found["ways"][n]["nudge"]["spark"])
        found["ways"][n]["C2"] = price(scores[n], scores["kept"])[0]
        found["ways"][n]["C3"] = c3
        found["ways"][n]["C3_holds"] = not any(v[0] == "loses" for v in c3.values())
        print(f"  C1 {found['ways'][n]['C1']}; C2 {found['ways'][n]['C2']}; C3 {'holds' if found['ways'][n]['C3_holds'] else 'does not hold'}: " + "; ".join(f"{k} {v[0]} ({v[1]} of {v[2]})" for k, v in c3.items()), file=out)
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tables")
    ap.add_argument("--write", action="store_true", help="keep the verdicts as lab/causes.json")
    a = ap.parse_args(argv)
    found = score(a.tables)
    if a.write:
        with open(KEPT, "w", encoding="utf-8") as fh:
            json.dump(found, fh, indent=1)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
