#!/usr/bin/env python3
"""The trim's target, asked of the warm stops already driven: with another
one, how many misfires would the ECU have counted?

    python lab/target.py 140 141 142 144 145 --target 1=-0.4 2=-0.2 3=-0.1
    python lab/target.py 140 ... --target 1=-0.3 2=-0.2 3=-0.1 --target level
    python lab/target.py 146 147 148 --target 1=-0.3 3=-0.3     # release 15's stops, release 14's target
    python lab/target.py 140 ... --grid                         # the fewest counts over a grid of targets

Release 15's target was chosen by this (27/12/2026;
docs/engine-health/evidence.md S3, *The trim's target by the counts*).

**What it does.** Every evaluation of the ECU's roughness at a warm standing
idle, with the idle's four bytes in force at it (0x6B2). One recorded at r
under the bytes b is read as r - KAPPA (b' - b) under b', the four's mean
taken off; the trim's own rule (`cylfuel.trim_step`) runs on the evaluations
so moved, from the image's centre; a count is one of `COUNT` units and over at
the idle's load, weighed by the burn's own answer to its fuel (`PHI`; 0 turns
it off). Each target is set against the capture's own image's, replayed the
same way, never against the car's count: what the replay gets wrong is in
both. The range is the resampling of blocks of five minutes.

**What it cannot say.** That a count answers its cylinder's fuel alone, as
the slopes have it; what the intake air does (the table by it is there to be
looked at); the seat. The stops with an order of the idle's settings or the
four held are replayed as if the trim had run.

A capture is a fixture's number or a path. Reading one takes up to a minute;
what was read is kept in `LAB_TABLES` (else the temporary directory).
"""
import argparse
import bisect
import collections
import functools
import glob
import hashlib
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "ecu"), os.path.join(HERE, "..", "tools")]
import canlog  # noqa: E402
import cylfuel  # noqa: E402
import ecuframe  # noqa: E402
import m59img  # noqa: E402
import m59tel  # noqa: E402
import misfthreshold  # noqa: E402
import tables  # noqa: E402

CY = (1, 2, 3, 4)
#: Units of mean roughness a step of a cylinder's own fuel takes off:
#: `cylfuel.py model`'s level a per cent of fuel on the 59 warm stops `55` to
#: `142`, a step 0.78 %, `ROUGH_POINTS` a unit. Frozen, so that a table made
#: again is the same table.
KAPPA = {c: s * 0.78125 / cylfuel.ROUGH_POINTS for c, s in {1: 1.93, 2: 2.43, 3: 2.04, 4: 1.72}.items()}
#: What a step of fuel does to a cylinder's deep strokes beside that shift, as
#: a weight exp(-PHI) a step: assumed the same for the four, not fitted here.
PHI = 0.11
COUNT, LOAD = 4.0, 36.0             # the ECU's threshold at the warm idle, and the load it is read under
PERIOD = 0.1515                     # seconds between evaluations at the idle
GAP, LEAST, SETTLE = 3.0, 200, 32   # a stop's break, s; its fewest evaluations; those before the first window
BLOCK_S, DRAWS = 300, 4000
SHAPE = 1                           # of what is kept; a new one reads the captures again

Image = collections.namedtuple("Image", "rule centre target")
Rule = collections.namedtuple("Rule", "window dead far reach")      # cylfuel.trim_rule()'s, in units


@functools.lru_cache(None)
def image(release):
    """The trim of a released image: its rule, its own four and its target."""
    with open(os.path.join(HERE, "..", "ecu", "tel_releases.json"), encoding="utf-8") as f:
        entry = json.load(f).get(str(release))
    own = m59img.own_idle(release)
    if entry is None or own is None or m59img.RECIPES[entry["recipe"]].get("trim") is None:
        raise ValueError(f"release {release} is not a trimming image of tel_releases.json")
    target = m59img.RECIPES[entry["recipe"]].get("target") or {}
    return Image(Rule(*cylfuel.trim_rule(release)), dict(zip((1, 3, 4, 2), own)), whole(target))


def whole(target):
    return {c: float(target.get(c, 0.0)) for c in CY}


def parse(specs):
    """--target's C=UNITS ..., or `level`."""
    if list(specs) == ["level"]:
        return whole({})
    target = cylfuel.parse_target(specs)
    m59tel.target_data(target)              # refuses what an image could not hold
    return whole(target)


def evaluations(path):
    """The capture's warm standing evaluations, a row each: t, the roughness
    r (n x 4, units), counted (n x 4), the bytes b (n x 4), the release, the
    intake air, the load. Cylinders 1, 2, 3, 4."""
    frames = canlog.parse_file(path)
    if not frames:
        raise ValueError(f"{path}: no frames")
    t0 = frames[0].ts_ms
    speed = [((f.ts_ms - t0) / 1000.0, (f.data[2] | f.data[3] << 8) * 0.005) for f in frames
             if f.can_id == 0x1A0 and len(f.data) >= 4 and f.data[1] & 0x40 and not f.data[1] & 0x03]
    rows, bursts, second = ecuframe.read_both(path, frames)
    status = [(t, s) for t, s in ecuframe.fuel_status(path, frames)
              if s and s.get("version") == 6 and s.get("whole")]
    evals = misfthreshold.evaluations(rows, bursts, misfthreshold.coolant(frames, t0))
    counted, _ = misfthreshold.match(evals, misfthreshold.rises(rows))
    every = sorted(list(rows) + list(second), key=lambda r: r.t)
    intake = [(t, m59tel.scaled2("intake", v)) for t, v in ecuframe.series(every, "intake")]
    raw = {c: ecuframe.series(rows, f"rough{c}") for c in CY}
    times = {k: [t for t, _ in v] for k, v in {**raw, "v": speed, "s": status, "i": intake}.items()}

    def last(key, series, t, none):
        i = bisect.bisect_right(times[key], t) - 1
        return series[i] if i >= 0 else (None, none)

    def rough(c, t):
        v = last(c, raw[c], t + 0.045, None)[1]
        return np.nan if v is None else (v - 65536 if v >= 32768 else v) / 256.0
    out = {k: [] for k in ("t", "r", "counted", "b", "release", "intake", "load")}
    for i, e in enumerate(evals):
        if not (e.warm and e.counting and e.band and 600 < e.rpm < 1000) or last("v", speed, e.t, 9.0)[1] > 0.1:
            continue
        at, s = last("s", status, e.t, None)
        if s is None or e.t - at > 2.0:
            continue
        four = dict(zip((1, 3, 4, 2), s["four"]))
        out["t"].append(e.t)
        out["r"].append([rough(c, e.t) for c in CY])
        out["counted"].append([(i, c) in counted for c in CY])
        out["b"].append([four[c] for c in CY])
        out["release"].append(s["release"])
        out["intake"].append(last("i", intake, e.t, np.nan)[1])
        out["load"].append(np.nan if e.load is None else e.load)
    got = {k: np.array(v, float) for k, v in out.items()}
    for k in ("r", "counted", "b"):
        got[k] = got[k].reshape(-1, 4)
    return got


def load(name):
    """`evaluations()` of a fixture's number or a path, kept under the file's
    size and name."""
    path = name
    if name.isdigit():
        found = glob.glob(os.path.join(HERE, "..", "test", "fixtures", f"{int(name):02d}_*.txt"))
        if len(found) != 1:
            raise ValueError(f"{name}: {len(found)} fixtures of that number")
        path = found[0]
    if not os.path.exists(path):
        raise ValueError(f"{path}: no such file")
    key = hashlib.sha256(f"{SHAPE} {os.path.abspath(path)} {os.path.getsize(path)}".encode()).hexdigest()[:12]
    kept = os.path.join(tables.directory(), f"target_{key}.npz")
    if os.path.exists(kept):
        with np.load(kept) as z:
            return {k: z[k] for k in z.files}
    e = evaluations(path)
    np.savez_compressed(kept, **e)
    return e


def moved(step, kappa=KAPPA):
    """The change of the four's mean roughness for bytes moved by `step`
    (... x 4): what is common to the four is not seen."""
    k = np.array([kappa[c] for c in CY])
    work = (step - step.mean(-1, keepdims=True)) * k
    return -(work - work.mean(-1, keepdims=True))


def allowed(four, img):
    return all(cylfuel.LOWEST <= four[c] <= cylfuel.HIGHEST
               and abs(four[c] - img.centre[c]) <= img.rule.reach for c in CY)


def begun(start, was, target, img, kappa=KAPPA):
    """The four a stop begins on under `target`, where the trim with the
    target `was` stood on `start`: the whole steps that move the means by the
    difference of the two best, the sum kept, within the image's reach."""
    want = np.array([target[c] - was[c] for c in CY])
    want -= want.mean()
    best = None
    for d in itertools.product(range(-5, 6), repeat=3):
        d += (-sum(d),)
        four = {c: start[c] + x for c, x in zip(CY, d)}
        if abs(d[3]) > 5 or not allowed(four, img):
            continue
        miss = float(((moved(np.array(d, float), kappa) - want) ** 2).sum())
        if best is None or miss < best[0]:
            best = miss, four
    return best[1] if best else dict(start)


def stops(t):
    cut = np.where(np.diff(t) > GAP)[0] + 1
    return [(int(a), int(b)) for a, b in zip(np.r_[0, cut], np.r_[cut, len(t)]) if b - a >= LEAST]


def replay(e, target, img=None, kappa=KAPPA, phi=PHI):
    """The capture under `target`: dict of counts (n x 4), four (n x 4), rough
    (n x 4), limit (n x 4, a byte at its reach or the range's end) and read (n:
    in a stop long enough), steps. `img`: the image it is replayed on, else
    the capture's own."""
    n = len(e["t"])
    out = {k: np.zeros((n, 4)) for k in ("counts", "four", "rough", "limit")}
    read, steps = np.zeros(n, bool), 0
    light = (np.nan_to_num(e["load"], nan=30.0) < LOAD)[:, None]
    for a, b in stops(e["t"]):
        own = image(int(e["release"][a]))
        on = img or own
        four = begun({c: int(e["b"][a, c - 1]) for c in CY}, own.target, target, on, kappa)
        total, size, i, need = np.zeros(4), 0, a, SETTLE
        while i < b:
            j = min(b, i + need)
            s = slice(i, j)
            now = np.array([four[c] for c in CY], float)
            step = now - e["b"][s]
            step = step - step.mean(1, keepdims=True)
            r = e["r"][s] + moved(step, kappa)
            out["counts"][s] = np.where((r >= COUNT) & light[s], np.exp(-phi * step), 0.0)
            out["four"][s], out["rough"][s] = now, r
            out["limit"][s] = [four[c] in (cylfuel.LOWEST, cylfuel.HIGHEST)
                               or abs(four[c] - on.centre[c]) >= on.rule.reach for c in CY]
            read[s] = True
            if need != SETTLE or size:                 # the first stretch only settles
                total += np.nansum(np.clip(r, -8, 8), 0)
                size += j - i
            if size >= on.rule.window:
                means = {c: total[c - 1] / size for c in CY}
                away = {c: four[c] - on.centre[c] for c in CY}
                move = cylfuel.trim_step(means, away, on.centre, on.rule.dead, on.rule.reach, target)
                if move:
                    k = cylfuel.trim_far(means, away, on.centre, move, on.rule.far, on.rule.reach, target)
                    four[move[0]] += k
                    four[move[1]] -= k
                    steps += 1
                total, size = np.zeros(4), 0
            i, need = j, on.rule.window
    return dict(out, read=read, steps=steps)


def blocks(e, r):
    """The counts in blocks of five minutes, in order."""
    k = (e["t"] // BLOCK_S).astype(int)
    return [r["counts"][k == b].sum() for b in np.unique(k)]


def spread(was, now, draws=DRAWS):
    """The change of the counts, and the 90 % of its resamplings."""
    was, now = np.array(was), np.array(now)
    pick = np.random.default_rng(7).integers(0, len(was), (draws, len(was)))
    with np.errstate(all="ignore"):
        all_ = now[pick].sum(1) / was[pick].sum(1) - 1
        change = now.sum() / was.sum() - 1
    return change, *np.nanpercentile(all_, [5, 95])


def words(target):
    return " / ".join(f"{target[c]:g}" for c in CY)


def four(v, how):
    return " / ".join(format(x, how) for x in v)


def summary(es, rs):
    """The figures of one target over the captures."""
    read = np.concatenate([r["read"] for r in rs])
    put = {k: np.concatenate([r[k] for r in rs])[read] for k in ("counts", "four", "rough", "limit")}
    mean = np.nanmean(put["rough"], 0)
    return {"min": read.sum() * PERIOD / 60, "counts": put["counts"].sum(0), "four": put["four"].mean(0),
            "rough": mean - mean.mean(), "limit": put["limit"].sum(0) * PERIOD / 60,
            "steps": sum(r["steps"] for r in rs)}


def report(names, es, targets, img=None, phi=PHI, out=print):
    """The captures as recorded, their own target replayed, then each target."""
    out("cylinders 1 / 2 / 3 / 4, warm standing idle, the A/C and every load as they were")
    rs0 = [replay(e, own_of(e), img, phi=phi) for e in es]
    for n, e, r in zip(names, es, rs0):
        q = r["read"]
        out(f"  {os.path.basename(n)[:28]:28s} release {int(e['release'][0])}, {q.sum() * PERIOD / 60:.0f} min, intake "
            f"{np.nanmin(e['intake'][q]):.0f} to {np.nanmax(e['intake'][q]):.0f} degC: the ECU counted "
            f"{four(e['counted'][q].sum(0), '.0f')}; its own target replayed {four(r['counts'].sum(0), '.0f')}")
    was = [b for e, r in zip(es, rs0) for b in blocks(e, r)]

    def row(name, rs, change=""):
        s = summary(es, rs)
        out(f"{name:28s} counts {four(s['counts'], '.0f')} = {s['counts'].sum():.0f}, "
            f"{s['counts'].sum() / s['min']:.2f} a minute{change}\n"
            f"{'':28s} rests at {four(s['four'], '.1f')}, mean roughness {four(s['rough'], '+.2f')}, "
            f"minutes at a limit {four(s['limit'], '.0f')}, {s['steps']} steps")
        return s
    row("the images' own", rs0)
    result = []
    for t in targets:
        rs = [replay(e, t, img, phi=phi) for e in es]
        change, lo, hi = spread(was, [b for e, r in zip(es, rs) for b in blocks(e, r)])
        row(words(t), rs, f" ({100 * change:+.1f} %, 90 % of the resamplings {100 * lo:+.0f} to {100 * hi:+.0f})")
        for a, b in ((-40, 22), (22, 40), (40, 100)):
            w = sum(r["counts"][(e["intake"] >= a) & (e["intake"] < b)].sum() for e, r in zip(es, rs0))
            v = sum(r["counts"][(e["intake"] >= a) & (e["intake"] < b)].sum() for e, r in zip(es, rs))
            m = sum(((e["intake"] >= a) & (e["intake"] < b) & r["read"]).sum() for e, r in zip(es, rs)) * PERIOD / 60
            if m >= 5:
                out(f"{'':28s} intake " + (f"under {b}" if a < 0 else f"{a} and over" if b == 100 else f"{a} to {b}")
                    + f" degC, {m:.0f} min: {w:.0f} -> {v:.0f}")
        result.append((change, lo, hi))
    if sum(was) < 100:
        out(f"{sum(was):.0f} counts in all: chance alone moves so few by {100 / max(sum(was), 1) ** 0.5:.0f} % -- more stops first")
    return result


def own_of(e):
    return image(int(e["release"][0])).target


def grid(es, img=None, phi=PHI, out=print):
    """The targets with the fewest counts, cylinder 4 at nought, a tenth of a unit apart."""
    got = []
    for a, b, c in itertools.product(range(-6, 1), range(-4, 2), range(-4, 3)):
        t = {1: a / 10, 2: b / 10, 3: c / 10, 4: 0.0}
        got.append((sum(replay(e, t, img, phi=phi)["counts"].sum() for e in es), words(t)))
    got.sort()
    was = sum(replay(e, own_of(e), img, phi=phi)["counts"].sum() for e in es)
    out(f"the images' own target: {was:.0f} counts; the ten fewest of {len(got)} (a difference of a few per cent is chance):")
    for n, name in got[:10]:
        out(f"  {name:26s} {n:.0f}  ({100 * (n / was - 1):+.1f} %)")
    return got


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("captures", nargs="+", help="a fixture's number, or a path")
    p.add_argument("--target", nargs="+", action="append", default=[], metavar="C=UNITS",
                   help="a target, a cylinder left out at 0, or `level`; again for another")
    p.add_argument("--grid", action="store_true", help="the fewest counts over a grid (some minutes)")
    p.add_argument("--release", type=int, help="replayed on this image's rule and centre, not each capture's own")
    p.add_argument("--phi", type=float, default=PHI, help="the burn's own answer to a step of fuel (%(default)s)")
    a = p.parse_args(argv)
    if not a.target and not a.grid:
        p.error("say --target, or --grid")
    try:
        targets = [parse(t) for t in a.target]
        img = None if a.release is None else image(a.release)
        es = [load(c) for c in a.captures]
        for c, e in zip(a.captures, es):
            if not stops(e["t"]):
                raise ValueError(f"{c}: no warm standing idle of half a minute with 0x6B2's four")
            if len(set(e["release"])) > 1:
                raise ValueError(f"{c}: more than one release in it")
            image(int(e["release"][0]))
    except ValueError as err:
        p.error(str(err))
    if targets:
        report(a.captures, es, targets, img, a.phi)
    if a.grid:
        grid(es, img, a.phi)
    return 0


if __name__ == "__main__":
    sys.exit(main())
