#!/usr/bin/env python3
"""A new image against the one before it, on a drive the car has made.

*The owner*, 30/12/2026: the learnt engine's first standing use. The gate
(`ecu/preflash.py`) holds an image to its own rules at the points it
knows; this puts **two images on the same recorded drive** -- the same foot,
gears, air and hills, piece by piece (`drive.py`) -- and asks whether the
new one does anything on it that nobody foretold. It is the step behind the
gate, no part of it: it needs `numpy`, the engine is a learnt one, and a
write is refused by the gate's verdict alone.

    python lab/beside.py run BEFORE AFTER 166 [--expect "3 full 5880-6600 load 117- = -1.5"] [--expect "part lam"]
        [--every 3] [--skip 0] [--jobs 4] [--tune "20: full 4000=-1"] [--write]
    python lab/beside.py again BEFORE AFTER "19 20 166 1/3+1" [--draws 8]      # every band B3 named there
    python lab/beside.py show                    # what is kept: lab/beside.json

**How far two runs lie apart by nothing** is measured each time: the
image before is run twice, on two draws. **A draw is another start and no
scatter of the burns** (the audit's A036.7; "two draws of the burns'
scatter" was written here until then, and is not so): the engine of a drive
is quiet, every burn the mean one, and a draw's number moves only the air mass
meter's noise at the idle the program is begun at. From there each run meets
the pieces with its slow loops, its controller and its crank a little
elsewhere. A program a few instructions longer meets its burns a moment
later too, so what the new image does is read against that. **What a
burn's own scatter would do to the two is not asked**; the burns with one are
counted in every run (`scattered`), and so are the pieces in which the
draws did differ (B0).

**The rule** (`judge()`; written 30/12/2026 with two pieces of `166` seen on
releases 19 and 20 and no whole drive; the audit's A036 in it from 31/12/2026: B0, what B3 and B6 count,
`again`):

    B0  there is a yardstick: the image before's two runs differ in nine pieces of ten and more (that they
        differ, and no more: how far chance goes is B3's `chance()`)
    B1  it ran: no reset, and no fault filed which the image before does not file on the same drive (nor
        one of its own in three pieces more)
    B2  the load, its cap, the lambda controller and the front probe, in each state of the drive of half a
        minute and more: the mean size of the difference no more than one and a half times the image
        before's against itself, and `FLOOR` over it
    B3  the spark as each cylinder got it, by state and by 400 rpm, held at the same engine speeds (80 rpm by
        80 rpm, each weighed by the burns **all three runs** have there), fifty burns in common and more: within `SPARK_OFF`
        of the image before's, over `SURE` times what chance leaves of a band's mean: how far a piece's own
        mean lies from the same piece's on another draw, over every band of that state (`chance()`), by the
        pieces the band is made of
    B4  the road speed at a piece's end: within the same one and a half times and 0.2 km/h
    B5  no hole: the load at full throttle 10 of `A6` under both runs of the image before for 0.3 s, or the
        controller at -10 % and under for 0.3 s there (refuted.md D29), no oftener than in the image before
    B6  what was foretold is there: every `--expect` found, a spark's within `SPARK_OFF`, on fifty burns and more
        in common as in B3 -- fewer is "not enough" and no yes. Its engine speed and load are the ones the desk's
        10 ms rows have at the burn, not the ones the program decided by: at the edge of a rule the two part

`--expect` is what the image's changelog says it moves, **written before the
run**: a cylinder's spark (`CYLINDER STATE RPM-RPM [load FROM-TO] = DEG`; `all`
for the four) or a state's cell (`STATE CELL`). A difference foretold is no fault;
one foretold and not found is. PASSED: all six; else each that is not, by name.

**A band B3 names is asked again**: `again` runs every piece it comes from on
eight more draws of both images (`--draws 16` goes on from those) and makes **the same figure
of each draw** -- the same engine speeds against each other, each by what it weighed when the band was
named (the audit's A036.8a), what was foretold left out,
nothing rounded --, the two images of a draw against each other. Three answers
(`answer()`): **it stands**, the difference over `SPARK_OFF` by twice its error; **level**, under it by
as much; else **not told**, and more draws are asked for. Only level lets B3 pass: too few
draws, or too few burns in common, are "not told" and no level (the audit's A036.8; until 31/12/2026 the
repeat took the mean of the whole band, on three pieces, rounded, and passed whatever did not stand). A shift's
spark hangs on the instant it falls on -- one piece of
`166` ends at 8.7 or at 17.4 deg, on either image. Of the other rules nothing
is asked again by itself: another third of the drive is `--skip 1`. *B3 and
`again` are of 31/12/2026, behind the first whole drive*: until then B3's
yardstick was the band's own difference on the one other draw, and by that
release 19 did not pass beside itself.

Some 45 minutes of four processors for one piece in three of a drive like
`166`. `BEFORE` and `AFTER` are the owner's images with the side file beside
them, never the repository's; only figures are kept."""
import argparse
import datetime
import hashlib
import json
import os
import pickle
import re
import sys
from collections import namedtuple
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import drive  # noqa: E402
import tables  # noqa: E402

KEPT = os.path.join(HERE, "beside.json")
RELEASES = os.path.join(tables.ROOT, "ecu", "tel_releases.json")
#: The cells of B2 and what each may differ by over its yardstick; the times of the yardstick.
FLOOR = {"load": 0.3, "cap": 0.5, "lam": 0.3, "front": 0.01}
TIMES, LEAST_S = 1.5, 30.0
#: B3, deg: over the image before's own difference; the band, rpm; the burns wanted.
SPARK_OFF, BAND, BURNS = 0.4, 400, 50
SURE = 3.0                      # B3: errors of a band's mean, over some 150 bands a drive
STEP = 80.0                     # the engine speeds held against each other inside a band, rpm
#: `again`: the draws it wants, a draw's burns in common, the errors its answer wants.
DRAWS, DRAW_BURNS, TWICE = 8, 10, 2.0
DIFFER = 0.9                    # B0
SPEED_OFF = 0.2
#: One band of B3: the burns all three runs have in common, the new image's less the one before's, one error of it by
#: chance, the burns of each run before the matching, and speed by speed (rpm, each run's burns, the difference).
Band = namedtuple("Band", "cylinder state rpm burns deg err runs bins")
#: B5: the hole in the load, A6; the controller carried lean, %; for this long, s.
HOLE, LEAN, HELD_S = 10.0, -10.0, 0.3
MORE = 2                        # pieces more with a fault the image before files too


def expectation(text):
    """One `--expect`: {"cell", "state"} or {"cylinders", "state", "rpm", "load", "deg"}."""
    words = text.split()
    if words[-1] in FLOOR and " ".join(words[:-1]) in drive.STATES:
        return {"state": " ".join(words[:-1]), "cell": words[-1]}
    m = re.fullmatch(r"(all|[1-4]) (standing|part|full|let go|open) (\d+)-(\d*)(?: load (\d*)-(\d*))? = ([+-]?[\d.]+)", text.strip())
    if not m:
        raise SystemExit(f"not an expectation: {text!r}")
    return {"cylinders": (1, 2, 3, 4) if m[1] == "all" else (int(m[1]),), "state": m[2], "rpm": (float(m[3]), float(m[4] or 1e9)),
            "load": (float(m[5] or 0), float(m[6] or 1e9)), "deg": float(m[7])}


def burns_of(state, got, piece=0):
    """(n, 6): each burn of a run behind its start -- the cylinder, the
    spark, the state, the engine speed and the load it came at, its piece."""
    b = got["burns"]
    b = b[b[:, 0] >= 0]
    i = np.minimum((b[:, 0] / drive.PASS_S).astype(int), len(state) - 1)
    out = np.column_stack([b[:, 1], b[:, 2], state[i], got["rpm"][i], got["load"][i], np.full(len(b), piece)])
    return out[~np.isnan(out).any(axis=1)]


def held(flag, least=HELD_S):
    """How many stretches of `flag` last `least` seconds."""
    f = np.concatenate([[0], np.asarray(flag, dtype=int), [0]])
    d = np.diff(f)
    return int(((np.flatnonzero(d == -1) - np.flatnonzero(d == 1)) * drive.PASS_S >= least - 1e-9).sum())


def tell(rows):
    """The figures of `rows`, one a piece: (the state of each pass, the
    image before's run, the new one's, the image before's from another start),
    each run (its cells, resets, faults)."""
    size, ends = {}, [[], []]
    holes, burns, faults, resets = [0, 0, 0], ([], [], []), ({}, {}, {}), [0, 0, 0]
    scattered, differ = [0, 0, 0], 0
    for piece, (state, *runs) in enumerate(rows):
        full = state == drive.STATES.index("full")
        base, new, again = (r[0] for r in runs)
        differ += any(not np.array_equal(base[c], again[c], equal_nan=True) for c in FLOOR)
        for n, (got, r, f) in enumerate(runs):
            resets[n] += r
            scattered[n] += got.get("scattered", 0)
            for x in f:
                faults[n][str(x)] = faults[n].get(str(x), 0) + 1
            burns[n].append(burns_of(state, got, piece))
            holes[n] += held(full & (got["lam"] <= LEAN))
        holes[1] += held(full & (new["load"] < np.fmin(base["load"], again["load"]) - HOLE))
        holes[2] += held(full & (again["load"] < base["load"] - HOLE))
        holes[0] += held(full & (base["load"] < again["load"] - HOLE))
        for n, other in enumerate((new, again)):
            v = other["v"] - base["v"]
            ends[n].append(float(v[~np.isnan(v)][-1]) * 3.6)
            for c in FLOOR:
                d = other[c] - base[c]
                for k, s in enumerate(drive.STATES):
                    m = (state == k) & ~np.isnan(d)
                    if m.any():
                        x = size.setdefault((s, c), [[0, 0.0, 0.0], [0, 0.0, 0.0]])[n]
                        x[0] += int(m.sum())
                        x[1] += float(d[m].sum())
                        x[2] += float(np.abs(d[m]).sum())
    return {"size": size, "ends": ends, "holes": holes, "burns": [np.concatenate(b) for b in burns], "faults": faults, "resets": resets,
            "scattered": scattered, "differ": [differ, len(rows)]}


def _means(b, where):
    """{piece: (burns, their mean spark)}."""
    return {int(p): (int(w.sum()), float(b[w, 1].mean())) for p in np.unique(b[where, 5]) for w in [where & (b[:, 5] == p)]}


def chance(burns):
    """{state: how far a piece's mean spark in a band lies from the same
    piece's on another draw, deg}: the image before against itself, over
    every band and cylinder of the state, weighed by the burns."""
    out = {}
    base, again = burns[0], burns[2]
    for k in range(len(drive.STATES)):
        n = off = 0.0
        for lo in range(0, 7200, BAND):
            for c in (1, 2, 3, 4):
                a, b = (_means(x, (x[:, 0] == c) & (x[:, 2] == k) & (x[:, 3] >= lo) & (x[:, 3] < lo + BAND)) for x in (base, again))
                for p in a.keys() & b.keys():
                    m = min(a[p][0], b[p][0])
                    n += m
                    off += m * (a[p][1] - b[p][1]) ** 2
        out[k] = float(np.sqrt(off / n)) if n else 0.0
    return out


def sparks(burns, expected):
    """B3 and the sparks of B6: (the `Band`s, the foretold [(its text, the
    cylinder, deg, `_apart()`'s four)])."""
    told, left = [], [b.copy() for b in burns]
    for text, e in expected:
        for c in e.get("cylinders", ()):
            where = [_foretold(b, e, c) for b in left]
            told.append((text, c, e["deg"], *_apart(left, where)))
            left = [b[~w] for b, w in zip(left, where)]
    bands, off = [], chance(burns)
    for k, s in enumerate(drive.STATES):
        for lo in range(0, 7200, BAND):
            for c in (1, 2, 3, 4):
                where = [_band(b, c, s, lo) for b in left]
                n, d, runs, bins = _apart(left, where)
                if d is not None:
                    size = np.array([m for m, _ in _means(left[0], where[0]).values()], dtype=float)
                    bands.append(Band(c, s, lo, n, d, off[k] * float(np.sqrt((size ** 2).sum())) / size.sum(), runs, bins))
    return bands, told


def _foretold(b, e, c):
    """Which burns one `expectation()` is about, for cylinder `c`."""
    return ((b[:, 0] == c) & (b[:, 2] == drive.STATES.index(e["state"])) & (b[:, 3] >= e["rpm"][0]) & (b[:, 3] < e["rpm"][1])
            & (b[:, 4] >= e["load"][0]) & (b[:, 4] < e["load"][1]))


def besides(b, expected):
    """The burns nothing was foretold of."""
    out = np.ones(len(b), dtype=bool)
    for _, e in expected:
        for c in e.get("cylinders", ()):
            out &= ~_foretold(b, e, c)
    return b[out]


def _apart(burns, where, least=BURNS):
    """(the burns every run has in common, the second run's mean spark less
    the first's or None under `least` of them, each run's burns before the
    matching, [(rpm, each run's burns there, the difference)]): held at the same
    engine speeds, each `STEP` weighed by the fewest any run has there --
    so one burn of the new image never stands for fifty (the audit's A036.9)."""
    runs = [int(w.sum()) for w in where]
    cells = [{} for _ in burns]
    for cell, b, w in zip(cells, burns, where):
        for k, x in zip((b[w, 3] // STEP).astype(int), b[w, 1]):
            cell.setdefault(int(k), []).append(x)
    both = sorted(k for k in cells[0] if all(k in c for c in cells))
    bins = [(int(k * STEP), [len(c[k]) for c in cells], float(np.mean(cells[1][k]) - np.mean(cells[0][k]))) for k in both]
    n = np.array([min(b[1]) for b in bins], dtype=float)
    if n.sum() < least:
        return int(n.sum()), None, runs, bins
    return int(n.sum()), float((n * [b[2] for b in bins]).sum() / n.sum()), runs, bins


def judge(told, expected=()):
    """{rule: "holds" or what does not} of `tell()`'s figures."""
    out, (differ, of) = {}, told["differ"]
    out["B0"] = "holds" if differ >= DIFFER * of else f"does not hold: the older image's two runs are the same in {of - differ} pieces of {of}"
    was = {x: max(told["faults"][0].get(x, 0), told["faults"][2].get(x, 0)) for f in told["faults"] for x in f}
    new = [f"{x} in {n}" + (f" for {was[x]}" if was[x] else "") for x, n in sorted(told["faults"][1].items()) if not was[x] or n > was[x] + MORE]
    if told["resets"][1]:
        new.insert(0, f"{told['resets'][1]} resets")
    out["B1"] = "holds" if not new else "does not hold: " + ", ".join(new)
    foretold = {(e["state"], e["cell"]) for _, e in expected if "cell" in e}
    off, seen = [], set()
    for (s, c), (a, own) in told["size"].items():
        if a[0] * drive.PASS_S < LEAST_S:
            continue
        if a[2] / a[0] > TIMES * own[2] / own[0] + FLOOR[c]:
            seen.add((s, c))
            if (s, c) not in foretold:
                off.append(f"{c} {s} {a[2] / a[0]:.3g} for {own[2] / own[0]:.3g}")
    out["B2"] = "holds" if not off else "does not hold: " + ", ".join(off)
    bands, found = sparks(told["burns"], expected)
    off = [f"cylinder {b.cylinder} {b.state} {b.rpm}-{b.rpm + BAND} rpm {b.deg:+.2f}" for b in bands if off_it(b)]
    out["B3"] = "holds" if not off else "does not hold: " + ", ".join(off)
    mine, own = (float(np.sqrt(np.mean(np.square(x)))) for x in told["ends"])
    out["B4"] = "holds" if mine <= TIMES * own + SPEED_OFF else f"does not hold: {mine:.2f} km/h for {own:.2f}"
    out["B5"] = "holds" if told["holes"][1] <= max(told["holes"][0], told["holes"][2]) else f"does not hold: {told['holes'][1]} for {told['holes'][0]}, {told['holes'][2]}"
    off = [f"{t!r} cylinder {c}: " + (f"{d:+.2f}" if d is not None else f"{n} burns in common, not enough") for t, c, deg, n, d, *_ in found if d is None or abs(d - deg) > SPARK_OFF]
    off += [f"{s} {c}: no difference" for s, c in sorted(foretold - seen)]
    if expected:
        out["B6"] = "holds" if not off else "does not hold: " + ", ".join(off)
    return out


def off_it(band):
    """Whether B3 names this band."""
    return abs(band.deg) > SPARK_OFF + SURE * band.err


def _which(b):
    return b["cylinder"], b["state"], b["rpm"]


def passed(rules, named=(), again=()):
    """Whether every rule holds; B3 also where each band it `named` was
    asked again, itself and not another, and came out level."""
    left = [k for k, v in rules.items() if v != "holds"]
    said = {_which(a): a.get("answer") for a in again}
    return not left or (left == ["B3"] and len(named) == rules["B3"].count("cylinder") and all(said.get(_which(b)) == LEVEL for b in named))


def named(rows, bands):
    """[{the cylinder, state, engine speed of each band B3 names, every
    piece with burns of it: [its number, the seconds of it that are wanted],
    and `weights`: what each engine speed weighed in B3's figure}]."""
    burns, out = tell(rows)["burns"], []
    for b in filter(off_it, bands):
        until = {}
        for piece, (state, *runs) in enumerate(rows):
            for got, _, _ in runs[:2]:
                t = got["burns"][got["burns"][:, 0] >= 0]
                i = np.minimum((t[:, 0] / drive.PASS_S).astype(int), len(state) - 1)
                w = (t[:, 1] == b.cylinder) & (state[i] == drive.STATES.index(b.state)) & (got["rpm"][i] >= b.rpm) & (got["rpm"][i] < b.rpm + BAND)
                if w.any():
                    until[piece] = max(until.get(piece, 0.0), float(t[w, 0].max()) + 2.0)
        out.append({"cylinder": b.cylinder, "state": b.state, "rpm": b.rpm, "pieces": [[p, round(s, 1)] for p, s in sorted(until.items())],
                    "weights": [[rpm, min(n)] for rpm, n, _ in b.bins]})
    return out


def _band(b, c, s, lo):
    return (b[:, 0] == c) & (b[:, 2] == drive.STATES.index(s)) & (b[:, 3] >= lo) & (b[:, 3] < lo + BAND)


STANDS, LEVEL, UNTOLD = "it stands", "level", "not told"


def contrast(draws, weights):
    """B3's figure made of `draws`, [{engine speed: the difference there}]:
    every speed by what it weighed when the band was named, its difference
    the mean of the draws that have it. None where a speed has none: a
    figure without it would be another one (the audit's A036.8a)."""
    of = [[d[rpm] for d in draws if rpm in d] for rpm, _ in weights]
    if not weights or not all(of):
        return None
    return float(sum(n * np.mean(x) for (_, n), x in zip(weights, of)) / sum(n for _, n in weights))


def answer(draws, weights):
    """(the figure of all the draws, its error, the answer): `draws`
    `one_draw()`'s, [{engine speed: the difference} or None]. The error is
    by each draw left out in turn. Nothing is told under `DRAWS` of them,
    with more than one in ten without enough burns, or with an engine speed
    of the named figure in fewer than `DRAWS` of them."""
    x = [d for d in draws if d]
    apart = [contrast(x[:i] + x[i + 1:], weights) for i in range(len(x))]
    if len(x) < 2 or None in apart:
        return None, None, UNTOLD
    d, err = contrast(x, weights), float(np.sqrt((len(x) - 1) / len(x) * np.sum((np.array(apart) - np.mean(apart)) ** 2)))
    if len(x) < max(DRAWS, 0.9 * len(draws)) or min(sum(rpm in d_ for d_ in x) for rpm, _ in weights) < DRAWS:
        return d, err, UNTOLD
    return d, err, STANDS if abs(d) - TWICE * err > SPARK_OFF else LEVEL if abs(d) + TWICE * err <= SPARK_OFF else UNTOLD


def one_draw(before, after, band, expected):
    """One draw of a band asked again, `burns_of()` of each image: (the
    burns in common at the engine speeds the band was named by, {each
    speed: the difference there}, or None under `DRAW_BURNS` of them)."""
    two, speeds = [besides(b, expected) for b in (before, after)], {rpm for rpm, _ in band["weights"]}
    *_, bins = _apart(two, [_band(b, *_which(band)) & np.isin(b[:, 5], [p for p, _ in band["pieces"]]) for b in two])
    bins = [b for b in bins if b[0] in speeds]
    n = sum(min(k) for _, k, _ in bins)
    return n, {rpm: d for rpm, _, d in bins} if n >= DRAW_BURNS else None


def again(before, after, found, draws=DRAWS, jobs=4, tables_dir=None, out=sys.stdout):
    """Every band `found` names, every piece of it on `draws` more draws of
    both images; those kept already are gone on from."""
    capture, expected = found["capture"], [(t, expectation(t)) for t in found["expected"]]
    if any("weights" not in b or any(not isinstance(p, (list, tuple)) for p in b["pieces"]) for b in found["named"]):
        raise SystemExit("the bands were named by an older rule, without the pieces or the weights of the figure: `run` it anew first, then `again`")
    got = drive.pieces(capture, found["piece_s"], tables_dir, standing=5)[0][found["skip"]::found["every"]]
    want = {}
    for b in found["named"]:
        for p, s in b["pieces"]:
            want[p] = max(want.get(p, 0.0), s)
    had = {_which(b): b for b in found.get("again", ()) if "by_speed" in b}
    done = min([len(had[_which(b)]["by_speed"]) if _which(b) in had and had[_which(b)]["weights"] == b["weights"] else 0 for b in found["named"]])
    seeds, work = range(3 + done, 3 + max(draws, done)), []
    for seed in seeds:
        for image in (before, after):
            for p in sorted(want):
                s, a, b = got[p]
                work.append((image, capture, s, a, min(b, a + int(want[p] / drive.PASS_S)), True, seed, False, None))
    with ProcessPoolExecutor(jobs) as pool:
        ran = [burns_of(drive.state_of(x[0], x[1]), x[2], p) for x, p in zip(drive.back(pool, work), sorted(want) * 2 * len(seeds))]
    each = [np.concatenate(ran[i:i + len(want)]) for i in range(0, len(ran), len(want))]
    said = []
    for b in found["named"]:
        old = had[_which(b)] if done else {"by_speed": [], "burns": []}
        new = [one_draw(each[i], each[i + 1], b, expected) for i in range(0, len(each), 2)]
        burns, apart = old["burns"][:done] + [n for n, _ in new], [d and {int(k): x for k, x in d.items()} for d in old["by_speed"][:done]] + [d for _, d in new]
        d, err, how = answer(apart, b["weights"])
        said.append(dict(b, draws=len(apart), burns=burns, by_speed=[d_ and {str(k): x for k, x in d_.items()} for d_ in apart],
                         deg=d, err=err, answer=how))
        print(f"cylinder {b['cylinder']} {b['state']} {b['rpm']}-{b['rpm'] + BAND} rpm, {len(b['pieces'])} pieces on {len(apart)} more draws, "
              f"{min(burns)}-{max(burns)} burns in common: " + ("" if d is None else f"{d:+.2f} +- {err:.2f}, ") + how.upper(), file=out)
        print("   speed by speed, its weight, in how many draws, the difference: " + ", ".join(
            f"{rpm} {n} {len(x)}" + (f" {np.mean(x):+.2f}" if x else "") for rpm, n in b["weights"] for x in [[d_[rpm] for d_ in apart if d_ and rpm in d_]]), file=out)
    return said


def release_of(image):
    """(its SHA-256, the release's number or None)."""
    with open(image, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    with open(RELEASES, encoding="utf-8") as fh:
        for n, r in json.load(fh).items():
            if isinstance(r, dict) and r.get("sha256") == sha:
                return sha, int(n)
    return sha, None


def began(keep, work):
    """What `keep` holds of `work` already, one record a run in their order
    behind the first, which names them: a comparison broken off goes on from
    there. A file of other runs is refused, one with none begun."""
    if not keep:
        return []
    mine = [(release_of(w[0])[0], w[1], w[3], w[4], *w[5:]) for w in work]
    ran = []
    if not os.path.exists(keep):
        with open(keep, "wb") as fh:
            pickle.dump(mine, fh)
        return ran
    with open(keep, "rb") as fh:
        if pickle.load(fh) != mine:
            raise SystemExit(f"{keep} holds the runs of another comparison")
        whole = fh.tell()
        while True:
            try:
                x = pickle.load(fh)
            except (EOFError, pickle.UnpicklingError):
                break
            whole = fh.tell()
            ran.append((drive.way_of(work[len(ran)]), *x))
    os.truncate(keep, whole)                    # a record the break cut in two is run again
    return ran


def run(before, after, capture, expected=(), every=3, skip=0, piece=30.0, standing=5, jobs=4, tune=None, tables_dir=None, keep=None, out=sys.stdout):
    got, left = drive.pieces(capture, piece, tables_dir, standing=standing)
    left[f"{every - 1} pieces of {every}"] = piece * (len(got) - len(got[skip::every]))
    got = got[skip::every]
    work = [(image, capture, s, a, b, True, seed, False, t) for s, a, b in got for image, seed, t in ((before, 1, None), (after, 1, tune), (before, 2, None))]
    ran = began(keep, work)
    with ProcessPoolExecutor(jobs) as pool:
        for x in drive.back(pool, work[len(ran):]):
            ran.append(x)
            if keep:
                with open(keep, "ab") as fh:
                    pickle.dump(x[1:], fh)
            if len(ran) % 15 == 0:
                print(f"  {len(ran)} of {len(work)} runs", file=sys.stderr, flush=True)
    names = [release_of(before), release_of(after)]
    whole = []
    for n, (sha, release) in enumerate(names):
        print(f"\n--- {'before' if not n else 'after'}: release {release}, {sha[:12]}", file=out)
        whole.append(drive.gather(capture, piece, True, left, ran[n::3], len(got), out))
    rows = []
    for i in range(0, len(ran), 3):
        way, brake = ran[i][0], ran[i][1]
        rows.append((drive.state_of(way, brake), *((r[2], r[3], r[4]) for r in ran[i:i + 3])))
    told = tell(rows)
    rules = judge(told, expected)
    print(f"\n--- release {names[1][1]} beside {names[0][1]} on {capture}: the mean size of the difference, and the older image's against itself", file=out)
    print(f"  {'':8s}" + "".join(f"{s:>18s}" for s in drive.STATES), file=out)
    cells = {}
    for c in FLOOR:
        row = f"  {c:8s}"
        for s in drive.STATES:
            x = told["size"].get((s, c))
            if x:
                cells.setdefault(s, {})[c] = [round(x[0][0] * drive.PASS_S)] + [round(y[k] / y[0], 3) for y in x for k in (1, 2)]
            row += f"{'-' if not x else f'{x[0][2] / x[0][0]:.3g} for {x[1][2] / x[1][0]:.3g}':>18s}"
        print(row, file=out)
    bands, found = sparks(told["burns"], expected)
    print("  the spark by cylinder, deg: the new less the older (one error by chance), the bands furthest apart", file=out)
    furthest = sorted(bands, key=lambda b: -abs(b.deg))[:8]
    for b in furthest:
        print("    " + in_words(b), file=out)
    for t, c, deg, n, d, runs, bins in found:
        print(f"  foretold {t!r}, cylinder {c}: " + (f"{d:+.2f}, " if d is not None else "not enough, ") + shared(n, runs, bins), file=out)
    print(f"  the older image's two runs differ in {told['differ'][0]} pieces of {told['differ'][1]}; burns with a scatter of their own {told['scattered']}", file=out)
    print(f"  {len(bands)} bands; holes {told['holes']}; faults {told['faults']}; resets {told['resets']}", file=out)
    for k, v in rules.items():
        print(f"  {k} {v}", file=out)
    names_of = named(rows, bands)
    print("PASSED" if passed(rules, names_of) else "NOT PASSED", file=out)
    return {"before": {"release": names[0][1], "sha256": names[0][0]}, "after": {"release": names[1][1], "sha256": names[1][0]},
            "capture": capture, "piece_s": piece, "named": names_of, "every": every, "skip": skip, "pieces": len(got), "date": datetime.date.today().strftime("%d/%m/%Y"),
            "tune": tune and list(map(str, tune)), "expected": [t for t, _ in expected], "passed": passed(rules), "rules": rules,
            "cells": cells, "bands": len(bands), "furthest": [in_words(b) for b in furthest],
            "every_band": [f"{b.cylinder} {b.state} {b.rpm}: {b.deg:+.3f} ({b.err:.3f}), {shared(b.burns, b.runs, b.bins)}" for b in bands],
            "foretold": [[t, c, deg, n, d and round(d, 3), shared(n, runs, bins)] for t, c, deg, n, d, runs, bins in found],
            "scattered": told["scattered"], "differ": told["differ"],
            "speed_end": [round(float(np.sqrt(np.mean(np.square(x)))), 3) for x in told["ends"]],
            "holes": told["holes"], "faults": told["faults"], "resets": told["resets"], "car": whole}


def shared(n, runs, bins):
    """A matching in words: the burns in common, each run's before it, and speed by speed each run's and the difference."""
    return (f"{n} burns in common of {'/'.join(map(str, runs))}; " + ", ".join(f"{rpm}: {'/'.join(map(str, k))} {d:+.1f}" for rpm, k, d in bins)).rstrip("; ")


def in_words(b):
    return f"cylinder {b.cylinder} {b.state} {b.rpm}-{b.rpm + BAND} rpm {b.deg:+.2f} ({b.err:.2f}), {b.burns} burns in common of {'/'.join(map(str, b.runs))}"


def figure(b):
    """What a band asked again gave, in words; without two draws of enough burns it has no figure."""
    counted = f" on {b['draws']} draws" + (f" of {min(b['burns'])}-{max(b['burns'])} burns in common" if b.get("burns") else "")
    return ("no figure" if b["deg"] is None else f"{b['deg']:+.2f} +- {b['err']:.2f}") + counted + ", "


def kept(path=KEPT):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {}


def keep_all(everything, path=KEPT):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(everything, fh, indent=1)
        fh.write("\n")


def key(found):
    return (f"{found['before']['release']} {found['after']['release']} {found['capture']} 1/{found['every']}"
            + (f"+{found['skip']}" if found["skip"] else "") + (" tuned" if found["tune"] else ""))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="two images on one drive")
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("capture", type=int)
    p.add_argument("--expect", action="append", default=[], metavar='"3 full 5880-6600 = -1.5"')
    p.add_argument("--every", type=int, default=3)
    p.add_argument("--skip", type=int, default=0)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--tune", help="what is asked of AFTER over CAN: \"20: full 4000=-1\" -- from nought, the image's own set dropped first")
    p.add_argument("--tables")
    p.add_argument("--keep", help="a file for every run's own passes, outside the repository; one broken off goes on from it")
    p.add_argument("--write", action="store_true")
    p = sub.add_parser("again", help="the bands B3 named, on more draws")
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("key", help='the comparison kept: "19 20 166 1/3"')
    p.add_argument("--draws", type=int, default=DRAWS)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--tables")
    sub.add_parser("show", help="the comparisons kept")
    a = ap.parse_args(argv)
    if a.cmd == "show":
        for k, f in kept().items():
            print(f"{k}: {'PASSED' if f['passed'] else 'NOT PASSED'} ({f['date']}, {f['pieces']} pieces)"
                  + "".join(f"\n    {r} {v}" for r, v in f["rules"].items() if v != "holds")
                  + "".join(f"\n    asked again, cylinder {b['cylinder']} {b['state']} {b['rpm']} rpm: " + figure(b)
                            + (b["answer"].upper() if "answer" in b else "(by the rule before A036)") for b in f.get("again", ())))
        return 0
    if a.cmd == "again":
        everything = kept()
        found = everything[a.key]
        if [release_of(x)[0] for x in (a.before, a.after)] != [found[x]["sha256"] for x in ("before", "after")] or found["tune"]:
            raise SystemExit(f"{a.key} is of other images, or tuned")
        if not found["named"]:
            print("B3 named no band there")
            return 0
        found["again"] = again(a.before, a.after, found, a.draws, a.jobs, a.tables)
        found["passed"] = passed(found["rules"], found["named"], found["again"])
        keep_all(everything)
        print("PASSED" if found["passed"] else "NOT PASSED")
        return 0 if found["passed"] else 1
    expected = [(t, expectation(t)) for t in a.expect]
    for image in (a.before, a.after):
        drive.m59loop.owned(image)
    found = run(a.before, a.after, a.capture, expected, a.every, a.skip, jobs=a.jobs, tune=a.tune and drive.tuned(a.tune), tables_dir=a.tables, keep=a.keep)
    if a.write:
        everything = kept()
        everything[key(found)] = found
        keep_all(everything)
    return 0 if found["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
