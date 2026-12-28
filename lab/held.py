#!/usr/bin/env python3
"""The kept models held to captures none of them saw: what is scored, beside
what, and what the score decides -- written before the score was read.

The independent audit's A019 (`docs/engine-health/audit-responses.md`): the
four captures `airnet.TEST` names were held out of every teaching, **and every
choice of steps 2 to 4 was made in view of their score** -- the compressor's
flag, the teaching run free, the bound on the burn's work, the clutch's
passes, the load found in the first second. They are what the models were
developed on. A blind figure wants captures that came after the weights, a
rule for reading it written first, and rivals on the very same passes.

**Frozen** (`FROZEN`): the weights as committed -- step 2's on 25/12/2026 at
19:56, step 3's at 21:29, step 4's on 26/12 at 00:10, step 5's at 01:44 --
by the SHA-256 of what a model runs on. Another weight and nothing is scored.

**The captures** (`NEW`): `136`, `137` and `138` (release 12, reached the
repository 26/12 at 00:18) and `140`, `141` and `142` (release 13, an image
no model saw a pass of). `139` has no engine running. Step 5 was taught on
`136` to `138`, so its are `NEW_BURN`, release 13's three. **Read of them
before** (and so no part of the score below): `road.py` weighed step 4's
torque in gear at full throttle on `136` and `137`; `calm.py --probe` read
the front probe on `136` to `138`; `abtest.py` read the orders of `137`,
`138`, `141` and `142`.

**Everything here is a replay**: a model is fed what the ECU ordered on the
recording, and on a recording the orders are the ECU's answer to the car.
That says how a model follows a drive, never what another program would get
from it (`lab/README.md`, *Step 3*: "it learnt the regulator"). The closed
loop is `desk.py`'s -- an image's own program given the foot alone -- and
needs the owner's image.

    air     step 2: the kept 41 weights beside a quadratic, a map, and a map
            with the intake air (the same three inputs), all fitted to the
            rows the network learnt from; by capture, by the plate (idle,
            part throttle, open), inside and outside what those rows span;
            a cell under 100 rows is shown and has no voice.
            A1  "better than a map of the same inputs" stands for a region
                where the network's median is the lower on all the captures
                with a voice there but one at the most (three at least) and
                its 90th percentile over all their rows is not the higher.
            A2  the 41 weights stay unless a network of 353 (3-16-16-1), six
                starts each, has every capture's median -- each capture one
                voice -- lower in the mean by more than the small one's own
                range from start to start.
            **Read after the score, and no part of A1** (`air_after()`): the
            network beside a map read between its points, as the ECU reads
            one of its own (`airnet.MapLines`). A1's rival answers one value
            over a whole cell; this one was thought of when the score was
            in, and is the rival of the next round's rule.
    speed   steps 3 and 4: free runs of 30 s after a second shown the
            measured speed, every 30 s of every series, the clutch's passes
            the road's (`crank.own()`); on the same passes *nothing changes*
            (persistence), *a line*, step 3's cell, the written law with the
            twin's own burn (the physics, nothing learnt) and with the burn
            learnt (the hybrid). The miss of the engine's own speed by how
            long ago it was last given: 0-1, 1-5 and 5-30 s, and at 1, 5 and
            30 s (within a tenth; over all the captures only, a capture
            has too few passes there); calm and lively apart; the
            compressor's passes apart; by capture. Counted beside it: the passes forced
            (the road's), free and scored, free and lost by the adapter
            (fed a filled row, never scored).
            S1  one model *gains on* another in a cell where its median is
                the lower on two thirds of the captures with 300 scored
                passes of it, three at least, and its 90th percentile over
                all of them is no more than a tenth over the other's. Else
                nothing is shown, either way.
            S2  the standing touches of the accelerator (`crank.touches()`),
                each model let go a second before the foot: the hybrid's
                reading of a touch holds if the median miss of its peak is
                under both the cell's and the untaught law's, on three
                touches at least.
    burn    step 5: the kept network on each capture's own levels -- every
            five minutes of a stop and every cylinder its own, **fitted on
            the capture scored: the network foretells no level, and any use
            that wants a new stop's level is none of its** -- against no
            condition known (the learnt part off: a gain of nought) and
            against *a line in the controller alone* (three numbers, fitted
            to the captures the network learnt from). The likelihood's gain
            in thousandths of a nat a half turn for the spread, the weak
            strokes and the falls; the seventeen networks taught without one
            capture give its doubt.
            B1  an answer *holds on stops it never saw* where its gain is
                over nought on two of the three captures and over all their
                half turns.
            B2  the network *is worth its 107 weights* for an answer where
                its gain is over the line's on two of the three and over all.
    order   `142`'s order, link by link and never as one figure: the probe's
            answer (the controller's mean, B less A, beside the crossings'
            and the twin's probe), the weak strokes and the steadiness for
            that shift (the network's, and nought with the learnt part off),
            each with its error over the pairs of blocks (the standard
            error; two of them are the interval `abtest.py` prints). Two
            rivals are *told apart* where they lie more than two errors
            from each other, one inside two errors of what was read and
            the other not; else the link is *not told apart*, and is said
            so.

    pull    step 7 (28/12/2026): the torque at full throttle learnt on the
            road (`pull.py`'s kept network) on the pulls of `DRIVE`, beside
            the ECU's own figure, step 4's law and the curve by the engine
            speed, the last fitted to the rows the network learnt from. A
            pull is one voice; a capture has one with 20 s of pulls.
            P1  one model *gains on* another where the median size of its
                pulls' misses is the lower on two thirds of the captures
                with a voice, three at least, and the 90th of a hundred
                over all their pulls is no more than a tenth over the
                other's (S1's rule, a pull for a pass). Else nothing is
                shown, either way.
            P2  a model *holds the top* where, over the pulls that hold a
                second at 5,000 to 5,600 rpm and a second over 6,000 (the
                road's slope is in both and leaves their difference), its
                fall less the road's is in the mean within two of its
                standard errors of nought and within 8 Nm, on five pulls
                at least; it *misses the top* where the mean is further
                than two errors; else nothing is shown.
            P3  the kept network *foretells a pull let go* where, of ten
                pulls of 4 s and more at the least, half have the speed
                gained after 4 s within a tenth of the car's own.
    knock   step 7: the knock's rate at full throttle (`knock.py`'s kept
            line) on the same captures' pulls from 3,800 rpm, beside one
            rate a cylinder and a table by the engine speed, both fitted
            to the rows the line learnt from. A capture has a voice with
            40 s of such pulls.
            K1  the line *knows the conditions* where its gain in the
                counts' likelihood over one rate a cylinder is over nought
                over all the rows and on two thirds of the captures with
                a voice, three at least.
            K2  it *is worth more than the table* by the same rule
                against the table.
            K3  it *counts right* -- the four together, and each cylinder
                -- where the knocks counted lie inside nine tenths of what
                it foretold: the count's chances by each of its 200 fits
                on the captures drawn anew, put together.
            **The fuel has no rule**: every one of these captures fed the
            four alike at full throttle; nothing in them can score it.
            **Known of these captures when the rules were written**: every
            one was read by the project's tools the day it was driven, and
            the documents say of `136` "17 knocks in 175 s in cold air";
            the roughness's contrasts by pair were tabulated over them
            (and are no part of the score). No weight, no input and no
            constant of `pull.py` or `knock.py` was chosen on them. The
            first pulls recorded after the weights are release 16's.

    python lab/held.py air | speed | touch | burn | order [CAPTURE...] [--tables DIR]
    python lab/held.py pull | knock | drive [--write]   # step 7's two parts; drive: both, --write: lab/held-drive.json
    python lab/held.py all [--write]            # every part on its new captures; --write: lab/held.json
    python lab/held.py next [--write]           # the next round: `NEXT`, by the rules the first score left
                                                # (A1' against the map read between its points, S3 at a calm
                                                # idle inside the intake air learnt, B1' by the doubt, B2
                                                # again); --write: lab/held-next.json
    python lab/held.py speed --developed        # the same reading of the four the models were developed on

`lab/held-drive.json` keeps what `drive --write` found: step 7's score of
28/12/2026, read once the rules above and the two frozen files were on
`main` (`058115b`), and found again figure for figure by a second run.
**Read after that score, and no part of K1 to K3** (`knock_after()`): the
line with the load `A6` beside its three conditions -- `136` knocked three
times what the kept line foretold, on the largest charge on file. It is
the rival of the next round, written in `lab/README.md`, *Step 7*, before
release 16's pulls are read.

`lab/held.json` keeps what `all --write` found: the score of 27/12/2026,
read once the rules above were on `main` (`ecc1819`), and found again
figure for figure by a second run. `lab/README.md`, *The score*, reads it;
*The next round* there is the rule for the captures after `142`, written
before one of them is read (A1 against the map read between its points, B1
over its own doubt, the cell's calm idle held to twice "nothing changes")."""
import argparse
import hashlib
import io
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import airnet  # noqa: E402
import burn as burnlib  # noqa: E402
import crank  # noqa: E402
import engine  # noqa: E402
import knock as knocklib  # noqa: E402
import pull as pulllib  # noqa: E402
import pulls as pullslib  # noqa: E402
import strokes  # noqa: E402
import tables  # noqa: E402

KEPT = os.path.join(HERE, "held.json")
#: The captures recorded after steps 2 to 4's weights; after step 5's.
NEW = (136, 137, 138, 140, 141, 142)
NEW_BURN = (140, 141, 142)
ORDER = 142
#: What the models run on, by the SHA-256 of its JSON with the keys in order.
FROZEN = {"air": "efb69d978ffeeeb3e0af7e3f4b594263745871778b1e63820efbca9d92e4ed50",
          "engine": "d7605f3b0555fb65ba9f6555c0825bc2d068d5519f11e1e2f36e8c223a244ea7",
          "crank": "ebff67ac2d4135dfc5260bed28f453b9d69fdb2e91c01b0096f3aef014871c3f",
          "burn": "52cafaac16b98bce503981b645e54c612ba54fb9be14949af3164f97939ae55b"}
#: Step 7's: where its score is kept, the captures it is read on, and what
#: its two models run on (`pull.digest()`, `knock.digest()`).
#: The next round (`lab/README.md`, *The next round, written before any
#: capture after `142` is read*): every capture after `142` in which the
#: engine runs, in the order recorded, none left out for its score.
NEXT = (143, 144, 145, 146)
KEPT_NEXT = os.path.join(HERE, "held-next.json")
#: S3: the cell and its yardstick, the band, how far over it may stand, and
#: the share of a capture's calm passes there that has to lie inside the
#: intake air the cell was shown for the capture to be asked.
S3_CELL, S3_TIMES, S3_SHOWN = "calm 5-30 s", 2.0, 0.90
KEPT_DRIVE = os.path.join(HERE, "held-drive.json")
DRIVE = pulllib.HELD
FROZEN_DRIVE = {"pull": "139260c8845067f79644c5c79899fe50307ac65ba3da5fb723c65804dad15f8b", "knock": "5aa9eb106fffc65502c719fe0a0e02cee869d1c40c62989a2c53afdb83a4120f"}
#: P1: seconds of pulls for a capture's voice. P2: pulls at the least, and
#: how far the mean may stand off, Nm. P3: pulls at the least, the seconds a
#: pull is let go for, and the share of the speed gained.
PULL_VOICE_S, TOP_PULLS, TOP_NM, GO_PULLS, GO_S, GO_SHARE = 20.0, 5, 8.0, 10, 4.0, 0.10
#: K3: the share of what was foretold the count has to lie inside.
INSIDE = 0.90
#: Passes since the speed was last given: (name, over, to).
BANDS = (("0-1 s", 0, 100), ("1-5 s", 100, 500), ("5-30 s", 500, 3000),
         ("at 1 s", 90, 110), ("at 5 s", 450, 550), ("at 30 s", 2700, 3000))
KINDS = ("calm", "lively")
#: S1: scored passes of a cell for a capture to have a voice there; the
#: share of the captures, how many at the least, and the tail's allowance.
LEAST, SHARE, CAPTURES, TAIL = 300, 2.0 / 3.0, 3, 1.10
#: S2: touches at the least.
TOUCHES = 3
#: A1: captures with a voice at the least.
VOICES = 3
#: `order`: errors inside which two rivals are not told apart.
ERRORS = 2.0
#: What the image's own program had the controller's mean gain from 550 mV
#: on `m59loop.py`'s engine, % (ecu/README.md, *Release 13*; plan.md, 9).
DESK_550 = 0.42


# --- frozen ------------------------------------------------------------------------

def _digest(part):
    return hashlib.sha256(json.dumps(part, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def weights():
    """{model: the SHA-256 of what it runs on}, from the kept files."""
    def read(name):
        with open(os.path.join(HERE, name), encoding="utf-8") as fh:
            return json.load(fh)
    b = read("burn-net.json")
    return {"air": _digest(read("air-net.json")["net"]), "engine": _digest(read("engine-net.json")["engine"]),
            "crank": _digest(read("crank-net.json")["crank"]), "burn": _digest([b["net"], b["left"]])}


def frozen(which):
    """Stops unless the kept weights of `which` are the frozen ones."""
    got = weights()
    for name in which:
        if got[name] != FROZEN[name]:
            raise SystemExit(f"lab/held.py: the kept weights of '{name}' are not the ones frozen for this score "
                             f"({got[name][:12]} for {FROZEN[name][:12]}): a model taught again wants captures of its own")


# --- step 2: the air ------------------------------------------------------------------

def air_rules(found, rival=None):
    """A1 and A2 on `airnet.held()`'s answer: {"A1": {region: (verdict,
    lower on, voices, the network's pooled 90th percentile, the rival's)},
    "A2": (verdict, the small one's mean, its range, the larger's mean)}.
    `rival`: another than the map of cells with the intake air (A1' has
    the map read between its points)."""
    rival, net = rival or airnet.MapIntake.name, airnet.Air.name
    a1 = {}
    for region, _, _ in airnet.REGIONS:
        lower, voices = found["lower_on"][region][rival]
        mine, other = found["pooled"][region][net][2], found["pooled"][region][rival][2]
        if voices < VOICES:
            verdict = "too few captures"
        else:
            verdict = "stands" if lower >= voices - 1 and mine <= other else "does not stand"
        a1[region] = (verdict, lower, voices, mine, other)
    out = {"A1": a1}
    if "starts" in found:
        small, larger = found["starts"]["small"], found["starts"]["larger"]
        spread = max(small) - min(small)
        better = float(np.mean(small) - np.mean(larger))
        out["A2"] = ("the larger one is taken" if better > spread else "the 41 weights stay",
                     round(float(np.mean(small)), 2), round(spread, 2), round(float(np.mean(larger)), 2))
    return out


def air(captures=NEW, tables_dir=None, starts=6, out=sys.stdout):
    frozen(["air"])
    found = airnet.held(captures, tables_dir, starts, out)
    found["rules"] = air_rules(found)
    print("\nA1, the network against a map with the intake air:", file=out)
    for region, (verdict, lower, voices, mine, other) in found["rules"]["A1"].items():
        tail = "" if mine is None else f", the 90th percentile over all rows {mine:.1f} against {other:.1f} %"
        print(f"  {region:14s} {verdict}: the lower median on {lower} of {voices} captures{tail}", file=out)
    if "A2" in found["rules"]:
        verdict, small, spread, larger = found["rules"]["A2"]
        print(f"A2: {verdict} -- the small network {small:.2f} % over its starts, {spread:.2f} between them; "
              f"the larger {larger:.2f} %", file=out)
    found["after_the_score"] = air_after(captures, tables_dir, out)
    return found


def air_after(captures=NEW, tables_dir=None, out=sys.stdout):
    """Read after the score, and no part of A1: the network beside a map
    read between its points, as the ECU reads one of its own
    (`airnet.MapLines`). A1's rival was the map of cells, which answers one
    value over a whole cell; at the idle the air is steep in the plate, and
    half a degree inside a cell is a tenth of it. {"rival", "numbers",
    "slope_pct_per_degC", "equal", "lower_on", "pooled", "by_capture"}."""
    models, rows = airnet.later_rivals(tables_dir)
    rival, net = models[0], models[-1]
    late = airnet.held(captures, tables_dir, 0, io.StringIO(), models=models, rows=rows)
    print(f"\nread after the score, no part of A1 -- {rival.name}, as the ECU reads a map of its own: "
          f"{rival.numbers} numbers, {100 * rival.slope:+.2f} % of the air a degC of intake air; "
          f"the median miss, every capture one voice", file=out)
    for region, _, _ in airnet.REGIONS:
        lower, voices = late["lower_on"][region][rival.name]
        mine, other = late["equal"][region][net.name], late["equal"][region][rival.name]
        if mine is None:
            continue
        print(f"  {region:14s} the network {mine:.2f} %, the map read between points {other:.2f} %: "
              f"the network the lower on {lower} of {voices} captures" + ("" if voices >= VOICES else " (too few)"), file=out)
    return {"what": "read after the score, no part of rule A1", "rival": rival.name, "numbers": rival.numbers,
            "slope_pct_per_degC": round(100 * rival.slope, 3), "equal": late["equal"], "lower_on": late["lower_on"],
            "pooled": late["pooled"],
            "by_capture": {n: {region: cells["both"] for region, cells in by.items()} for n, by in late["by_capture"].items()}}


# --- steps 3 and 4: the engine's own speed, let go ----------------------------------------

def speed_models(tables_dir=None):
    """Nothing changes, a line, step 3's cell, the written law with the
    twin's own burn, and with the burn learnt: the last two are the physics
    and the hybrid."""
    model = crank.Crank.kept()
    train = engine.of(engine.learnt_from(), tables_dir)
    physics = crank.Crank.twin(model.air, model.q)
    return [engine.Nothing(), engine.Line(train, engine.scales_of(train)), engine.Engine.kept(), physics, model]


def _cell(values):
    if not len(values):
        return [0, None, None]
    return [int(len(values)), round(float(np.median(values)), 2), round(float(np.percentile(values, 90)), 2)]


def speed_cells(miss, asked, kind, since):
    """{cell: the misses in it}: "air moving", "air standing", and for each
    of `KINDS` and `BANDS` "calm 0-1 s" ...; the same with " A/C" behind it
    for the passes with the compressor on."""
    out = {}
    for ac in (False, True):
        tag = " A/C" if ac else ""
        for standing, name in ((False, "moving"), (True, "standing")):
            out[f"air {name}{tag}"] = miss[..., 0][asked[..., 0] & (kind[..., 0] == standing) & (kind[..., 2] == ac)]
        for calm, name in ((True, "calm"), (False, "lively")):
            for band, a, b in BANDS:
                out[f"{name} {band}{tag}"] = miss[..., 1][asked[..., 1] & (kind[..., 1] == calm) & (kind[..., 2] == ac)
                                                           & (since > a) & (since <= b)]
    return out


def passes(asked, since, kind, free_from=engine.WARM):
    """What became of the passes after the shown second: {"all", "forced"
    (the speed the road's or the clutch's), "scored" (free and heard),
    "lost" (free, the adapter's loss filled in: fed, never scored), "ac"}."""
    after = np.zeros(since.shape, dtype=bool)
    after[:, free_from:] = True
    free = after & (since > 0)
    return {"all": int(after.sum()), "forced": int((after & (since == 0)).sum()), "scored": int((free & asked[..., 1]).sum()),
            "lost": int((free & ~asked[..., 1]).sum()), "ac": int((after & kind[..., 2]).sum())}


def gains(by, pooled, a, b, cell):
    """S1: ("gains" | "loses" | "nothing shown" | "too few captures", the
    captures on which `a`'s median is the lower, the captures with a voice)."""
    voices = [n for n in by if by[n][a][cell][0] >= LEAST]
    lower = sum(by[n][a][cell][1] < by[n][b][cell][1] for n in voices)
    higher = sum(by[n][a][cell][1] > by[n][b][cell][1] for n in voices)
    if len(voices) < CAPTURES:
        return "too few captures", lower, len(voices)
    need = math.ceil(SHARE * len(voices) - 1e-9)
    ta, tb = pooled[a][cell][2], pooled[b][cell][2]
    if lower >= need and ta <= TAIL * tb:
        return "gains", lower, len(voices)
    if higher >= need and tb <= TAIL * ta:
        return "loses", lower, len(voices)
    return "nothing shown", lower, len(voices)


def speed(captures=NEW, tables_dir=None, out=sys.stdout, models=None):
    """{"by_capture": {capture: {model: {cell: [passes, median, 90th
    percentile]}}}, "passes": {capture: `passes()`}, "pooled": {model:
    {cell: ...}}, "equal": {model: {cell: every capture one voice}}, "rules":
    {cell: {"a | b": `gains()`}}}."""
    frozen(["air", "engine", "crank"])
    models = models or speed_models(tables_dir)
    names = [m.name for m in models]
    nothing, line, cell, physics, hybrid = names
    by, counted, pool = {}, {}, {name: {} for name in names}
    for n in captures:
        w = engine.windows(crank.of([n], tables_dir), engine.WARM + engine.FREE, engine.FREE)
        if not len(w["y"]):
            continue
        by[int(n)] = {}
        for m in models:
            miss, asked, kind, since = engine.missed(m, w)
            cells = speed_cells(miss, asked, kind, since)
            by[int(n)][m.name] = {k: _cell(v) for k, v in cells.items()}
            for k, v in cells.items():
                pool[m.name].setdefault(k, []).append(v)
        counted[int(n)] = dict(passes(asked, since, kind), runs=int(len(w["y"])))
    pooled = {name: {k: _cell(np.concatenate(v)) for k, v in each.items()} for name, each in pool.items()}
    shown = [f"{kind} {band}" for kind in KINDS for band, _, _ in BANDS[:3]]      # the bands: a second named is too thin by capture
    equal = {name: {} for name in names}
    for name in names:
        for k in ["air moving", "air standing"] + shown:
            voices = [by[n][name][k][1] for n in by if by[n][name][k][0] >= LEAST]
            equal[name][k] = round(float(np.mean(voices)), 2) if voices else None
    pairs = ((cell, nothing), (cell, line), (hybrid, physics), (hybrid, cell), (hybrid, nothing), (physics, nothing))
    rules = {k: {f"{a} | {b}": gains(by, pooled, a, b, k) for a, b in pairs} for k in shown}
    found = {"captures": list(by), "by_capture": by, "passes": counted, "pooled": pooled, "equal": equal, "rules": rules}

    show = lambda c: "       -     " if c[1] is None else f"{c[1]:5.1f} {c[2]:6.1f} "                   # noqa: E731
    main = [f"{kind} {band}" for kind in KINDS for band, _, _ in BANDS[:3]]

    def table(title, cells_of, keys):
        wide = max(15, max(map(len, keys)) + 2)
        print(f"{title:46s}" + "".join(f"{k:>{wide}s}" for k in keys), file=out)
        for name in names:
            print(f"  {name:44s}" + "".join(f"{show(cells_of(name)[k]):>{wide}s}" for k in keys), file=out)
        print(f"  {'passes':44s}" + "".join(f"{cells_of(names[0])[k][0]:>{wide - 1},d} " for k in keys), file=out)

    print("every model fed the recorded orders (a replay); the median miss and its 90th percentile, %, of the engine's own "
          "speed by how long ago it was last given, the compressor off", file=out)
    for n in by:
        c = counted[n]
        share = lambda k: 100.0 * c[k] / max(c["all"], 1)                                  # noqa: E731
        print(f"\n{n}: {c['runs']} free runs of {engine.FREE * engine.PASS_S:.0f} s; of their passes {share('forced'):.0f} % forced "
              f"(the road's or the clutch's), {share('scored'):.0f} % free and scored, {share('lost'):.0f} % free and lost by the "
              f"adapter; the compressor on through {share('ac'):.0f} %", file=out)
        table("", lambda name: by[n][name], main)
    print("\nall the captures' passes together", file=out)
    table("", lambda name: pooled[name], ["air moving", "air standing"] + main)
    table("  ... and at the second named", lambda name: pooled[name], [f"{kind} {band}" for kind in KINDS for band, _, _ in BANDS[3:]])
    if any(pooled[names[0]].get(k + " A/C", [0])[0] for k in main):
        table("  ... the compressor on", lambda name: pooled[name], [k + " A/C" for k in ["air moving", "air standing"] + main])
    print(f"\nevery capture one voice (the mean of the captures' medians; a capture with under {LEAST} scored passes of a cell "
          f"has none there)", file=out)
    print(f"{'':46s}" + "".join(f"{k:>15s}" for k in main), file=out)
    for name in names:
        print(f"  {name:44s}" + "".join(f"{'-' if equal[name][k] is None else format(equal[name][k], '.1f'):>14s} " for k in main),
              file=out)
    print("\nS1, one model against another, cell by cell (the captures on which the first has the lower median, of those "
          "with a voice)", file=out)
    for a, b in pairs:
        print(f"  {a}  against  {b}", file=out)
        for k in shown:
            verdict, lower, voices = rules[k][f"{a} | {b}"]
            print(f"      {k:16s} {verdict:18s} {lower} of {voices}", file=out)
    return found


def touch(captures=NEW, tables_dir=None, out=sys.stdout):
    """The standing touches of the accelerator on `captures`, and S2."""
    frozen(["air", "engine", "crank"])
    model = crank.Crank.kept()
    rivals = [engine.Engine.kept(), crank.Crank.twin(model.air, model.q), model]
    got = crank.touch(rivals, list(captures), tables_dir, out)
    car = got["the car"]
    found = {"captures": list(captures), "touches": len(car), "the car": [round(t["peak"]) for t in car], "peak_miss_pct": {}}
    for m in rivals:
        found[m.name] = [round(t["peak"]) for t in got[m.name]]
        found["peak_miss_pct"][m.name] = (round(float(np.median([abs(g["peak"] / c["peak"] - 1) * 100
                                                                 for g, c in zip(got[m.name], car)])), 1) if car else None)
    if len(car) < TOUCHES:
        found["S2"] = "too few touches"
    else:
        miss = found["peak_miss_pct"]
        found["S2"] = "holds" if miss[model.name] < min(miss[rivals[0].name], miss[rivals[1].name]) else "does not hold"
    print(f"S2: {found['S2']} -- {len(car)} touches" + "".join(f"; {name} {v} %" for name, v in found["peak_miss_pct"].items()),
          file=out)
    return found


# --- step 5: the burn's scatter ---------------------------------------------------------------

class Controller:
    """The plainest rival that knows a condition: each answer a line in the
    lambda controller's place against its own level, three numbers."""
    name = "a line in the controller alone"
    #: The slopes tried: a coarse row, then a fine one round the best.
    COARSE, FINE = np.arange(-1.0, 0.5001, 0.05), np.arange(-0.05, 0.0501, 0.005)

    def __init__(self, slopes):
        self.slopes = [float(k) for k in slopes]

    def __call__(self, x):
        lam = x[:, burnlib.FEATURES.index("lam")]
        return tuple(np.exp(k * lam) for k in self.slopes)

    @classmethod
    def fitted(cls, f, rows):
        """The three slopes that make the rows likeliest, each by itself,
        on each five minutes' own level."""
        def best(tried):
            found = np.array([burnlib.likelihood(burnlib.within(said(f, cls([k] * 3), rows), f, rows), f, rows) for k in tried])
            return [tried[i] for i in found.argmin(0)]
        first = best(cls.COARSE)
        return cls([best(k + cls.FINE)[j] for j, k in enumerate(first)])


def said(f, model, rows):
    """A model's three answers for every half turn, one where it is not asked."""
    x = np.where(rows[:, None], f["x"], 0.0)
    return [np.where(rows, a, 1.0) for a in model(x)]


def burn_gain(f, model, rows, by):
    """{capture: the likelihood's gain over no condition known, thousandths
    of a nat a half turn (the spread, the weak strokes, the falls)}, and
    under "all" over every row; each capture on its own levels."""
    mine = burnlib.within(said(f, model, rows), f, rows)
    rival = burnlib.within(burnlib.Level()(f["x"]), f, rows)
    out = {}
    for c in list(by) + ["all"]:
        own = rows if c == "all" else rows & (f["capture"] == c)
        la, lb = burnlib.likelihood(mine, f, own), burnlib.likelihood(rival, f, own)
        out[c] = [round(1000 * (y - x), 3) for x, y in zip(la, lb)]
    return out


def burn_rules(net, line, captures):
    """B1 and B2, answer by answer: {answer: (B1, B2)}."""
    out = {}
    for k, answer in enumerate(burnlib.ANSWERS):
        over = sum(net[c][k] > 0 for c in captures)
        b1 = over >= len(captures) - 1 and len(captures) >= 3 and net["all"][k] > 0
        more = sum(net[c][k] > line[c][k] for c in captures)
        b2 = more >= len(captures) - 1 and len(captures) >= 3 and net["all"][k] > line["all"][k]
        out[answer] = ("holds" if b1 else "does not hold", "worth its weights" if b2 else "no more than the line")
    return out


def burn(captures=NEW_BURN, tables_dir=None, out=sys.stdout, learnt_from=None):
    frozen(["burn"])
    with open(burnlib.KEPT, encoding="utf-8") as fh:
        learnt_from = learnt_from or json.load(fh)["learnt_from"]
    ft = burnlib.features(strokes.joined(strokes.of(learnt_from, tables_dir)))
    line = Controller.fitted(ft, ft["ok"])
    f = burnlib.features(strokes.joined(strokes.of(list(captures), tables_dir)))
    rows = f["ok"]
    by = [int(c) for c in captures if (rows & (f["capture"] == c)).any()]
    net = burn_gain(f, burnlib.Burn.kept(), rows, by)
    others = np.array([[burn_gain(f, m, rows, by)[c] for c in by + ["all"]] for m in burnlib.Burn.left().values()])
    doubt = {c: [round(float(v), 3) for v in others[:, i].std(0)] for i, c in enumerate(by + ["all"])}
    rival = burn_gain(f, line, rows, by)
    found = {"captures": by, "half_turns": {c: int((rows & (f["capture"] == c)).sum()) for c in by},
             "line_slopes": line.slopes, "the network": net, "doubt": doubt, line.name: rival,
             "rules": burn_rules(net, rival, by)}
    print(f"the kept network on captures it was not taught on, each on its own levels (five minutes of a stop, a cylinder), "
          f"against no condition known: the likelihood's gain, a thousandth of a nat a half turn\n"
          f"{'':10s}{'half turns':>12s}" + "".join(f"{a + ', the network':>26s}{'a line in the controller':>26s}" for a in
                                                   ("the spread", "weak strokes", "falls")), file=out)
    for c in by + ["all"]:
        n = int(rows.sum()) if c == "all" else found["half_turns"][c]
        print(f"{str(c):>10s}{n:>12,d}" + "".join(f"{f'{net[c][k]:+.2f} +- {doubt[c][k]:.2f}':>26s}{rival[c][k]:>+26.2f}"
                                                  for k in range(3)), file=out)
    print(f"the line's slopes, the logarithm a per cent of the controller over its level (fitted to captures "
          f"{learnt_from[0]} to {learnt_from[-1]}): the spread {line.slopes[0]:+.3f}, weak strokes {line.slopes[1]:+.3f}, "
          f"falls {line.slopes[2]:+.3f}", file=out)
    for answer, (b1, b2) in found["rules"].items():
        print(f"B1, B2 for {answer}: {b1}; {b2}", file=out)
    return found


# --- the next round ------------------------------------------------------------------------------

def air_next(captures=NEXT, tables_dir=None, out=sys.stdout):
    """A1': the kept network beside the map read between its points with the
    intake air, as fitted for the first score (`airnet.later_rivals()`);
    the rule's words are A1's."""
    frozen(["air"])
    models, rows = airnet.later_rivals(tables_dir)
    rival = models[0]
    found = airnet.held(captures, tables_dir, 0, out, models=models, rows=rows)
    found["rival"] = rival.name
    found["rules"] = {"A1'": air_rules(found, rival.name)["A1"]}
    print(f"\nA1', the network against {rival.name}:", file=out)
    for region, (verdict, lower, voices, mine, other) in found["rules"]["A1'"].items():
        tail = "" if mine is None else f", the 90th percentile over all rows {mine:.1f} against {other:.1f} %"
        print(f"  {region:14s} {verdict}: the lower median on {lower} of {voices} captures{tail}", file=out)
    return found


def shown_intake(tables_dir=None):
    """(the lowest, the highest) intake air of the series the cell was taught on, degC."""
    air = np.concatenate([c["steady"][:, 1] for c in engine.of(engine.learnt_from(), tables_dir)])
    return float(air.min()), float(air.max())


def calm_inside(captures, span, tables_dir=None):
    """{capture: [the calm passes 5 to 30 s after the speed was given, the
    compressor off, free and scored; the share of them with the intake air
    inside `span`]}."""
    a, b = next((a, b) for band, a, b in BANDS if S3_CELL.endswith(band))
    out = {}
    for n in captures:
        w = engine.windows(crank.of([n], tables_dir), engine.WARM + engine.FREE, engine.FREE)
        if not len(w["y"]):
            continue
        _, asked, kind, since = engine.missed(engine.Nothing(), w)
        mine = asked[..., 1] & (kind[..., 1] == True) & (kind[..., 2] == False) & (since > a) & (since <= b)   # noqa: E712
        air = w["steady"][..., 1][mine]
        out[int(n)] = [int(mine.sum()), round(float(((air >= span[0]) & (air <= span[1])).mean()), 3) if mine.any() else None]
    return out


def calm_rule(by, inside, cell_name, nothing_name):
    """S3: {capture: (verdict, the cell's median, "nothing changes"', the
    share of its calm passes inside what the cell was shown)} and "S3":
    "holds" where the cell is within `S3_TIMES` "nothing changes" on every
    capture asked, "does not hold" on one that is not, "not asked" with no
    capture inside. A capture is asked with `LEAST` such passes and
    `S3_SHOWN` of them inside."""
    out, asked = {}, []
    for n in by:
        passes, share = inside.get(n, [0, None])
        mine, other = by[n][cell_name][S3_CELL][1], by[n][nothing_name][S3_CELL][1]
        if passes < LEAST or mine is None:
            verdict = "too few passes"
        elif share < S3_SHOWN:
            verdict = "not asked: outside what it was shown"
        else:
            verdict = "within" if mine <= S3_TIMES * other else "over"
            asked.append(verdict)
        out[n] = (verdict, mine, other, share)
    out["S3"] = "not asked" if not asked else "holds" if all(v == "within" for v in asked) else "does not hold"
    return out


def burn_rules_next(net, doubt, line, captures):
    """B1' and B2, answer by answer: {answer: (B1', B2)} -- B1' a gain over
    its own doubt on all the captures but one (three at least) and over
    all; B2 as `burn_rules()` has it."""
    out, was = {}, burn_rules(net, line, captures)
    for k, answer in enumerate(burnlib.ANSWERS):
        over = sum(net[c][k] > doubt[c][k] for c in captures)
        b1 = over >= len(captures) - 1 and len(captures) >= 3 and net["all"][k] > doubt["all"][k]
        out[answer] = ("holds" if b1 else "too few captures" if len(captures) < 3 else "does not hold", was[answer][1])
    return out


def next_round(captures=NEXT, tables_dir=None, write=False, out=sys.stdout):
    """The frozen models on the captures after `142`, by the rules written
    on 27/12/2026 before any of them was read: A1', S1, S2, S3, B1', B2."""
    found = {"what": "the kept models on the captures after 142, by the rules written before any was read (lab/held.py next; "
                     "lab/README.md, The next round)", "frozen": FROZEN, "captures": list(captures)}
    found["air"] = air_next(captures, tables_dir, out)
    print(file=out)
    found["speed"] = speed(captures, tables_dir, out)
    span = shown_intake(tables_dir)
    inside = calm_inside(found["speed"]["captures"], span, tables_dir)
    names = list(next(iter(found["speed"]["by_capture"].values()))) if found["speed"]["by_capture"] else []
    if names:
        s3 = calm_rule(found["speed"]["by_capture"], inside, names[2], names[0])
        found["speed"]["S3"] = {"shown_intake_degC": [round(span[0], 1), round(span[1], 1)], "inside": inside, "rule": s3}
        print(f"\nS3, the cell's calm idle 5 to 30 s on within {S3_TIMES:.0f} times \"nothing changes\", asked where "
              f"{100 * S3_SHOWN:.0f} % of a capture's calm passes stand inside the intake air it was shown "
              f"({span[0]:.0f} to {span[1]:.0f} degC):", file=out)
        for n in found["speed"]["by_capture"]:
            verdict, mine, other, share = s3[n]
            print(f"  {n}: {verdict}" + ("" if mine is None else f" -- the cell {mine:.1f} %, nothing changes {other:.1f} %")
                  + ("" if share is None else f", {100 * share:.0f} % of {inside[n][0]:,} passes inside"), file=out)
        print(f"  S3: {s3['S3']}", file=out)
    print(file=out)
    found["touch"] = touch(captures, tables_dir, out)
    print(file=out)
    found["burn"] = burn(captures, tables_dir, out)
    b = found["burn"]
    b["rules_as_first_written"] = b["rules"]
    b["rules"] = burn_rules_next(b["the network"], b["doubt"], b[Controller.name], b["captures"])
    for answer, (b1, b2) in b["rules"].items():
        print(f"B1', B2 for {answer}: {b1}; {b2}", file=out)
    if write:
        with open(KEPT_NEXT, "w", encoding="utf-8") as fh:
            json.dump(found, fh, indent=1)
            fh.write("\n")
        print(f"kept: {os.path.relpath(KEPT_NEXT)}, {os.path.getsize(KEPT_NEXT):,} bytes", file=out)
    return found


# --- 142's order, link by link ------------------------------------------------------------------

def told_apart(read, error, rivals):
    """({rival: its distance from what was read, in errors}, the pairs told
    apart: two rivals more than `ERRORS` errors from each other, one of
    them inside `ERRORS` errors of what was read and the other not -- the
    one inside named first)."""
    far = {name: abs(v - read) / error for name, v in rivals.items()}
    apart = [(a, b) for a in rivals for b in rivals
             if far[a] <= ERRORS < far[b] and abs(rivals[a] - rivals[b]) > ERRORS * error]
    return far, apart


def order(capture=ORDER, tables_dir=None, out=sys.stdout):
    """The probe's threshold tried on the car, read link by link beside
    what was foretold for it (`lab/calm.json`)."""
    frozen(["burn"])
    import abtest
    pairs, seen, _ = abtest.pairs_of(tables.find(capture))
    diff = abtest.differences(pairs)
    with open(os.path.join(HERE, "calm.json"), encoding="utf-8") as fh:
        calm = json.load(fh)
    rule = calm["rules"]["the probe's threshold 435 -> 550 mV"]
    lam = diff["lambda"]
    found = {"capture": int(capture), "pairs": lam[4], "links": {}}
    print(f"{capture}: {len(pairs)} pairs of blocks, B less A, each with its error over the pairs", file=out)

    def link(name, read, error, rivals, unit):
        far, apart = told_apart(read, error, rivals)
        found["links"][name] = {"read": round(read, 3), "error": round(error, 3), "rivals": {k: round(v, 3) for k, v in rivals.items()},
                                "errors_off": {k: round(v, 1) for k, v in far.items()}, "told_apart": [list(p) for p in apart]}
        print(f"  {name}: read {read:+.2f} +- {error:.2f} {unit}; "
              + "; ".join(f"{k} {v:+.2f} ({far[k]:.1f} errors off)" for k, v in rivals.items())
              + (" -- " + "; ".join(f"{a} stands and {b} does not" for a, b in apart) if apart else " -- not told apart"), file=out)

    link("the probe's answer: the controller's mean", lam[2], lam[3],
         {"the crossings alone": calm["probe"]["550"][3], "the twin's probe": rule["lam"][0],
          "the desk's probe, the image's own program": DESK_550}, "%")
    f = burnlib.features(strokes.table_of(capture, tables_dir))
    asked = burnlib.ask([burnlib.Burn.kept()] + list(burnlib.Burn.left().values()), f, out=open(os.devnull, "w"), mixture=lam[2])
    for key, answer, name in (("falls8", "weak", "the weak strokes for that shift (falls over 8 rpm)"),
                              ("steps", "spread", "the steadiness for that shift (the steps' scatter)")):
        a, _, d, se, _ = diff[key]
        link(name, 100 * d / a, 100 * se / a, {"the network": asked[answer][0], "no network": 0.0,
                                               "the network on the twin's probe": rule[answer][0]}, "%")
    for key in ("health", "misf", "swing"):
        a, _, d, se, _ = diff[key]
        link({"health": "IdleHealth", "misf": "the ECU's misfires", "swing": "the slow swing"}[key], 100 * d / a, 100 * se / a,
             {"the twin with the network, its own probe": rule[key][0], "nothing moves": 0.0}, "%")
    return found


# --- all of it ---------------------------------------------------------------------------------------

# --- step 7: the pulls and the knock -------------------------------------------------------

def weights_drive():
    """{model: the SHA-256 of what it runs on}, step 7's two."""
    return {"pull": pulllib.digest(), "knock": knocklib.digest()}


def frozen_drive(which):
    """Stops unless step 7's kept weights of `which` are the frozen ones."""
    got = weights_drive()
    for name in which:
        if got[name] != FROZEN_DRIVE[name]:
            raise SystemExit(f"lab/held.py: the kept weights of '{name}' are not the ones frozen for this score "
                             f"({got[name][:12]} for {FROZEN_DRIVE[name][:12]}): a model taught again wants captures of its own")


def pull_gains(sizes, a, b):
    """P1 for two models: `sizes` {model: {capture: [the size of each
    pull's miss]}}, every capture in it one with a voice. ("gains" |
    "loses" | "nothing shown" | "too few captures", the captures `a` is
    lower on, the captures)."""
    caps = sorted(set(sizes[a]) & set(sizes[b]))
    if len(caps) < CAPTURES:
        return "too few captures", 0, len(caps)
    lower = sum(np.median(sizes[a][c]) < np.median(sizes[b][c]) for c in caps)
    higher = sum(np.median(sizes[a][c]) > np.median(sizes[b][c]) for c in caps)
    ta = float(np.percentile(np.concatenate([sizes[a][c] for c in caps]), 90))
    tb = float(np.percentile(np.concatenate([sizes[b][c] for c in caps]), 90))
    need = math.ceil(SHARE * len(caps) - 1e-9)
    if lower >= need and ta <= TAIL * tb:
        return "gains", int(lower), len(caps)
    if higher >= need and tb <= TAIL * ta:
        return "loses", int(lower), len(caps)
    return "nothing shown", int(lower), len(caps)


def top_rule(off):
    """P2: `off` each pull's fall by the model less the road's, Nm.
    ("holds the top" | "misses the top" | "nothing shown" | "too few
    pulls", the mean, its standard error)."""
    off = np.asarray(off, dtype=np.float64)
    if len(off) < TOP_PULLS:
        return "too few pulls", (float(off.mean()) if len(off) else None), None
    mean, err = float(off.mean()), float(off.std(ddof=1) / math.sqrt(len(off)))
    if abs(mean) > 2 * err:
        return "misses the top", mean, err
    if abs(mean) <= TOP_NM:
        return "holds the top", mean, err
    return "nothing shown", mean, err


def go_rule(shares):
    """P3: `shares` each pull's speed gained by the model less the car's,
    over the car's. ("foretells a pull" | "does not" | "too few pulls",
    the median size)."""
    shares = np.abs(np.asarray(shares, dtype=np.float64))
    if len(shares) < GO_PULLS:
        return "too few pulls", (float(np.median(shares)) if len(shares) else None)
    return ("foretells a pull" if np.median(shares) <= GO_SHARE else "does not"), float(np.median(shares))


def pull(captures=DRIVE, tables_dir=None, out=sys.stdout):
    """Step 7's torque on the pulls of `captures`: {"captures", "seconds",
    "models": {name: `pull.figures()`}, "p1", "p2", "p3"}."""
    frozen_drive(["pull"])
    t = pulllib.rows(captures, tables_dir)
    t = {k: v[pulllib.known(t)] for k, v in t.items()}
    models = (("the ECU's own figure", pulllib.Said()), ("step 4's law", pulllib.Law()),
              ("the curve", pulllib.kept_curve()), ("the network", pulllib.Torque.kept()))
    found = {"captures": sorted(int(c) for c in np.unique(t["capture"])), "seconds": len(t["t"]) * pullslib.ROW_S, "models": {}}
    voiced = [int(c) for c in np.unique(t["capture"]) if (t["capture"] == c).sum() * pullslib.ROW_S >= PULL_VOICE_S]
    sizes, tops = {}, {}
    print(f"step 7, the torque at full throttle: {found['seconds']:.0f} s of pulls in captures "
          f"{', '.join(map(str, found['captures']))}; a voice ({PULL_VOICE_S:.0f} s) have {', '.join(map(str, voiced))}", file=out)
    for name, model in models:
        said = model.predict(t)
        miss = said - t["road"]
        ok = ~np.isnan(miss)
        f = pulllib.figures({k: v[ok] for k, v in t.items()}, model)
        found["models"][name] = f
        per = pulllib.by_pull({k: v[ok] for k, v in t.items()}, miss[ok])
        sizes[name] = {c: np.array([abs(p[5]) for p in per if p[0] == c]) for c in voiced}
        sizes[name] = {c: v for c, v in sizes[name].items() if len(v)}
        tops[name] = [m - r for _, _, r, m in pulllib.top({k: v[ok] for k, v in t.items()}, said[ok])]
        print(f"  {name:22s} the captures' mean miss {f['mean'] if f['mean'] is not None else float('nan'):+6.1f} Nm, apart "
              f"{f['apart'] if f['apart'] is not None else float('nan'):4.1f}; a pull {f['pull_rms']:4.1f} rms ({f['pulls']} pulls)", file=out)
    pairs = (("the network", "the curve"), ("the network", "step 4's law"), ("the network", "the ECU's own figure"),
             ("the curve", "step 4's law"), ("step 4's law", "the ECU's own figure"))
    found["p1"] = {f"{a} | {b}": pull_gains(sizes, a, b) for a, b in pairs}
    for pair, (verdict, lower, of) in found["p1"].items():
        print(f"  P1  {pair}: {verdict} (the lower median on {lower} of {of} captures)", file=out)
    found["p2"] = {name: top_rule(v) + (len(v),) for name, v in tops.items()}
    for name, (verdict, mean, err, n) in found["p2"].items():
        print(f"  P2  {name}: {verdict}" + (f" -- its fall less the road's {mean:+.1f} Nm" if mean is not None else "")
              + (f" +-{err:.1f}" if err is not None else "") + f" on {n} pulls", file=out)
    net = models[3][1]
    go = pulllib.gained(t, net, after=(GO_S,))
    shares = [(m - car) / car for _, _, _, car, m in go if car > 0.5]
    found["p3"] = go_rule(shares) + (len(shares),)
    print(f"  P3  the network {found['p3'][0]}" + (f": half the pulls within {100 * found['p3'][1]:.1f} % of the speed gained in "
                                                    f"{GO_S:.0f} s" if found["p3"][1] is not None else "") + f" ({len(shares)} pulls)", file=out)
    return found


def knock_gains(gain, voices):
    """K1 and K2: `gain` over all the rows, `voices` {capture: its gain}.
    ("holds" | "does not hold" | "too few captures", the captures it is
    over nought on, the captures)."""
    if len(voices) < CAPTURES:
        return "too few captures", int(sum(v > 0 for v in voices.values())), len(voices)
    over = int(sum(v > 0 for v in voices.values()))
    need = math.ceil(SHARE * len(voices) - 1e-9)
    return ("holds" if gain > 0 and over >= need else "does not hold"), over, len(voices)


def count_inside(counted, foretold, inside=INSIDE):
    """K3: whether `counted` knocks lie inside `inside` of what was
    foretold -- `foretold` the count's mean by each fit, the count's
    chances Poisson's by each and put together. (True | False, the chance
    of so few or fewer, of so many or more)."""
    foretold = np.maximum(np.asarray(foretold, dtype=np.float64), 1e-12)

    def upto(k):
        if k < 0:
            return 0.0
        terms = np.array([np.exp(-foretold + j * np.log(foretold) - math.lgamma(j + 1)) for j in range(int(k) + 1)])
        return float(terms.sum(axis=0).mean())
    few, many = upto(counted), 1.0 - upto(counted - 1)
    edge = (1.0 - inside) / 2.0
    return bool(few >= edge and many >= edge), few, many


def knock(captures=DRIVE, tables_dir=None, out=sys.stdout):
    """Step 7's knock on the pulls of `captures`: {"captures", "seconds",
    "knocks", "gain", "k1", "k2", "k3", "by_capture"}."""
    frozen_drive(["knock"])
    kept = knocklib.Kept.read()
    taught = knocklib.rows(knocklib.TAUGHT, tables_dir)
    r = knocklib.rows(captures, tables_dir)
    base, table = knocklib.Rate().fit(taught), knocklib.Table().fit(taught)
    like = {"line": knocklib.likelihood(r, kept.line.predict(r)), "rate": knocklib.likelihood(r, base.predict(r)),
            "table": knocklib.likelihood(r, table.predict(r))}
    caps = [int(c) for c in np.unique(r["capture"])]
    voiced = [c for c in caps if (r["capture"] == c).sum() / 4 * r["s"] >= knocklib.VOICE_S]
    one = r["cyl"] == 0
    found = {"captures": caps, "seconds": float(one.sum() * r["s"]),
             "knocks": [int(r["k"][r["cyl"] == i].sum()) for i in range(4)], "gain": {}, "by_capture": {}}
    print(f"step 7, the knock at full throttle: {found['seconds']:.0f} s of pulls from {knocklib.LOWEST:,.0f} rpm in captures "
          f"{', '.join(map(str, caps))}; knocks on cylinders 1 / 2 / 3 / 4: {' / '.join(map(str, found['knocks']))}", file=out)
    for rule, rival in (("k1", "rate"), ("k2", "table")):
        d = 1000.0 * (like["line"] - like[rival])
        voices = {c: float(d[r["capture"] == c].mean()) for c in voiced}
        found["gain"][rival] = {"all": round(float(d.mean()), 3), "captures": {str(c): round(v, 3) for c, v in voices.items()}}
        found[rule] = knock_gains(float(d.mean()), voices)
        print(f"  {rule.upper()}  the line over {'one rate a cylinder' if rival == 'rate' else 'the table by the engine speed'}: "
              f"{d.mean():+.3f} thousandths of a nat a row, over nought on {found[rule][1]} of {found[rule][2]} captures -- {found[rule][0]}",
              file=out)
    every = np.array([m.predict(r) for m in kept.draws]) * r["s"]
    told = kept.line.predict(r) * r["s"]
    found["k3"] = {}
    for name, m in [("the four", np.ones(len(r["k"]), dtype=bool))] + [(f"cylinder {c}", r["cyl"] == i) for i, c in enumerate(knocklib.CYLINDERS)]:
        counted = int(r["k"][m].sum())
        ok, few, many = count_inside(counted, every[:, m].sum(axis=1))
        found["k3"][name] = {"counted": counted, "foretold": round(float(told[m].sum()), 2),
                             "low": round(float(np.percentile(every[:, m].sum(axis=1), 5)), 2),
                             "high": round(float(np.percentile(every[:, m].sum(axis=1), 95)), 2),
                             "few": round(few, 4), "many": round(many, 4), "inside": ok}
        print(f"  K3  {name}: {counted} counted, {told[m].sum():.1f} foretold ({found['k3'][name]['low']:.1f} to "
              f"{found['k3'][name]['high']:.1f} by the fits) -- {'inside' if ok else 'OUTSIDE'}", file=out)
    for c in caps:
        m = r["capture"] == c
        sec = float((m & one).sum() * r["s"])
        found["by_capture"][str(c)] = {"seconds": sec, "knocks": [int(r["k"][m & (r["cyl"] == i)].sum()) for i in range(4)],
                                       "foretold": [round(float(told[m & (r["cyl"] == i)].sum()), 2) for i in range(4)],
                                       "spark": round(float(np.mean(r["x"][m & one, 1]) * knocklib.SCALE[1] + knocklib.CENTRE[1]), 2),
                                       "intake": round(float(np.mean(r["x"][m & one, 2]) * knocklib.SCALE[2] + knocklib.CENTRE[2]), 1)}
        f = found["by_capture"][str(c)]
        print(f"    {c}: {sec:4.0f} s, the spark {f['spark']:.1f} deg in air of {f['intake']:.0f} C; counted "
              f"{' / '.join(map(str, f['knocks']))}, foretold {' / '.join(f'{v:.1f}' for v in f['foretold'])}", file=out)
    return found


def knock_after(captures=DRIVE, tables_dir=None, out=sys.stdout):
    """Read after the score, and no part of K1 to K3: the line with the
    load `A6` beside its three conditions (`knock.LOAD_USE`), fitted to the
    rows the kept line learnt from -- thought of when the score was in,
    and the rival of the next round's rule."""
    taught = knocklib.rows(knocklib.TAUGHT, tables_dir)
    r = knocklib.rows(captures, tables_dir)
    base, line = knocklib.Rate().fit(taught), knocklib.Line(use=knocklib.LOAD_USE).fit(taught)
    d = 1000.0 * (knocklib.likelihood(r, line.predict(r)) - knocklib.likelihood(r, base.predict(r)))
    voices = {int(c): float(d[r["capture"] == c].mean()) for c in np.unique(r["capture"])
              if (r["capture"] == c).sum() / 4 * r["s"] >= knocklib.VOICE_S}
    told = line.predict(r) * r["s"]
    found = {"what": "read after the score, no part of rules K1 to K3: the line with the load A6 too, fitted to the taught rows",
             "use": list(knocklib.LOAD_USE), "slopes": [round(float(math.exp(v)), 3) for v in line.w[4:]],
             "gain": round(float(d.mean()), 3), "captures": {str(c): round(v, 3) for c, v in voices.items()},
             "as_k1_would_read": list(knock_gains(float(d.mean()), voices)),
             "foretold": {str(int(c)): round(float(told[r["capture"] == c].sum()), 2) for c in np.unique(r["capture"])},
             "counted": {str(int(c)): int(r["k"][r["capture"] == c].sum()) for c in np.unique(r["capture"])}}
    print(f"  read after the score (no part of K1 to K3): the line with the load too -- x {' / '.join(f'{v:.2f}' for v in found['slopes'])} "
          f"a 1,000 rpm / a degree / 10 degC / 5 of A6 -- {d.mean():+.3f} thousandths of a nat a row over one rate a cylinder, over "
          f"nought on {found['as_k1_would_read'][1]} of {found['as_k1_would_read'][2]} captures; counted (foretold): "
          + ", ".join(f"`{c}` {found['counted'][c]} ({found['foretold'][c]:.1f})" for c in found["counted"]), file=out)
    return found


def drive(tables_dir=None, write=False, out=sys.stdout):
    found = {"what": "step 7's kept models on the captures held from their teaching, by rules written first (lab/held.py)",
             "frozen": dict(FROZEN_DRIVE), "pull": pull(DRIVE, tables_dir, out), "knock": knock(DRIVE, tables_dir, out)}
    found["knock"]["after_the_score"] = knock_after(DRIVE, tables_dir, out)
    if write:
        with open(KEPT_DRIVE, "w", encoding="utf-8") as fh:
            json.dump(found, fh, indent=1)
            fh.write("\n")
        print(f"kept: {os.path.relpath(KEPT_DRIVE)}, {os.path.getsize(KEPT_DRIVE):,} bytes", file=out)
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("part", choices=("air", "speed", "touch", "burn", "order", "all", "next", "weights", "pull", "knock", "drive"))
    ap.add_argument("captures", nargs="*", type=int, help="the captures (each part's new ones)")
    ap.add_argument("--developed", action="store_true", help="the four captures the models were developed on")
    ap.add_argument("--starts", type=int, default=6, help="air: the starts of each network")
    ap.add_argument("--write", action="store_true", help="with all: keep what was found in lab/held.json")
    ap.add_argument("--tables", help="where the tables are kept (LAB_TABLES, else a temporary directory)")
    a = ap.parse_args(argv)
    named = tuple(a.captures) or (tuple(engine.TEST) if a.developed else None)
    if a.part == "weights":
        for name, digest in weights().items():
            print(f"{name:8s}{digest}" + ("" if digest == FROZEN[name] else "   not the frozen one"))
        for name, digest in weights_drive().items():
            print(f"{name:8s}{digest}" + ("" if digest == FROZEN_DRIVE[name] else "   not the frozen one"))
        return 0
    if a.part in ("pull", "knock", "drive"):
        if a.write and (a.part != "drive" or named):
            raise SystemExit("--write keeps the whole score of step 7's captures: `held.py drive --write`")
        if a.part == "drive":
            drive(a.tables, a.write)
        else:
            (pull if a.part == "pull" else knock)(named or DRIVE, a.tables)
        return 0
    if a.part == "next":
        if a.write and named:
            raise SystemExit("--write keeps the whole score of the next round's captures: `held.py next --write`")
        next_round(named or NEXT, a.tables, a.write)
        return 0
    found = {}
    if a.part in ("air", "all"):
        found["air"] = air(named or NEW, a.tables, a.starts)
    if a.part in ("speed", "all"):
        found["speed"] = speed(named or NEW, a.tables)
    if a.part in ("touch", "all"):
        found["touch"] = touch(named or NEW, a.tables)
    if a.part in ("burn", "all"):
        found["burn"] = burn(named or NEW_BURN, a.tables)
    if a.part in ("order", "all"):
        found["order"] = order(named[0] if named else ORDER, a.tables)
    if a.write:
        if a.part != "all" or named:
            raise SystemExit("--write keeps the whole score of the new captures: `held.py all --write`")
        kept = {"what": "the kept models on captures recorded after their weights, by rules written first (lab/held.py; "
                        "the audit's A019)", "frozen": FROZEN}
        kept.update(found)
        with open(KEPT, "w", encoding="utf-8") as fh:
            json.dump(kept, fh, indent=1)
            fh.write("\n")
        print(f"kept: {os.path.relpath(KEPT)}, {os.path.getsize(KEPT):,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
