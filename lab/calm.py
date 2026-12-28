#!/usr/bin/env python3
"""A calmer warm idle, looked for by simulation: the idle's twin with the
burn's scatter as the recordings taught it.

`tools/idletwin.py` knows the ECU's rules and an engine fitted to this
car, with one figure for the burn's scatter; `burn.py`'s network knows how
that scatter goes with the mixture of the moment. Here the two run
together (`idletwin.run()`'s `luck`): at every burn of the twin the
network is asked what this cylinder's scatter and its chance of a weak
stroke are worth at the controller's value just then, and the twin's burn
is drawn that much wider and falls that much oftener. So a rule that moves
the mixture -- the front probe's threshold, the lambda loop's swing, its
hold -- is answered with what the mixture does to the burn as well, which
the twin alone cannot say.

**What is judged** (the owner's four, 26/12/2026): the ECU's misfire
counts, the scatter, `IdleHealth` and the weak strokes a thousand.

* *The weak strokes* are few -- five in a thousand half turns -- and an
  hour of the twin tells two rules apart by no less than a tenth. So they
  are **reckoned, not counted**: the twin gives where the controller
  stood at every burn under the rule, the network what a burn there is
  worth, and the mean of that over the rule's burns against today's is
  the answer. The same with each of the seventeen networks taught
  without one capture is its doubt.
* *The misfires* are the ECU's counts by `Counted`: the chance that it
  counts a half turn, by how far under its forecast it fell and whose it
  was, read off 474 counts in 221 warm standing minutes; counted on the
  twin's own half turns, so with its noise.
* *The scatter, `IdleHealth`, the slow swing* are `idletwin.figures()`'s
  on the twin's speed, two hours of it for a rule.

**How the twin's two knobs are set.** The network says ratios of the
spread and of the weak strokes; the twin has the burn's own scatter and
the share of its falls. `Knobs` measures on the twin itself what each knob
does to each figure and solves for the pair that moves the twin's spread
and weak strokes as the network says.

**What it cannot say**: anything the network was not taught. The
injection's end earlier is the ECU's own alternation's to say
(`tools/abtest.py` on `137` and `138`): the network has one order of each,
and they point opposite ways. A cylinder's own fuel is the trim's replay's
(`ecu/cylfuel.py trim`): the trim moves it by the roughness it has just
measured, which is no experiment. **And the twin's front probe is not this
car's**: `--probe` prints the car's.

    python lab/calm.py [--write]             # the candidates and their combinations against release 12's rules
    python lab/calm.py --only NAME...        # some of them
    python lab/calm.py --probe               # the front probe as the stops hold it: its plateau, its crossings

Needs `lab/burn-net.json`, the half turns' tables (`strokes.py`) and for
`--probe` the passes' (`tables.py`)."""
import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import burn  # noqa: E402
import tables  # noqa: E402

sys.path.insert(1, os.path.join(tables.ROOT, "tools"))
import idletwin  # noqa: E402

KEPT = os.path.join(HERE, "calm.json")
#: Release 12's rules at the idle (`ecu/README.md`, *The idle's settings*).
TODAY = dict(fresh=0.23, tooth=0.23, cap=4.6)
#: The front probe's rich voltage at this car's warm idle over the twin's
#: 90 mV: the stops' own (0.67 V; the twin's 730 mV is a new probe's).
PROBE_SPAN = 580.0
#: The grid the network's answers are kept on for the twin: the controller
#: against its level, %.
DEV = np.round(np.arange(-5.0, 5.01, 0.1), 2)
#: Rows of the recordings the answers are averaged over, a cylinder.
SAMPLE = 1500
SECONDS, SEEDS = 2400, (1, 2, 3)
#: How far under its forecast a half turn fell, rpm: the edges `Counted` keeps the ECU's counts by.
DEPTHS = (6.0, 8.0, 10.0, 12.0, 15.0)


class Counted:
    """The chance that the ECU counts a misfire for a half turn, by its
    cylinder and how far under its forecast it fell: off the recordings,
    each count given to the cylinder's deepest half turn of the two
    seconds before it."""

    def __init__(self, table, f):
        self.rate = np.zeros((4, len(DEPTHS) + 1))
        key, parts = burn._stretches(table)
        off, cyl = f["off"], f["cyl"]
        hit = np.zeros(len(off))
        for a, b in parts:
            for c in (1, 2, 3, 4):
                d = np.diff(burn._held(table[f"misf{c}"][a:b].astype(np.float64), 10 ** 9))
                for i in np.flatnonzero((d > 0) & (d < 50)):
                    j = np.arange(max(a + i - 60, a), a + i + 2)
                    own = j[(cyl[j] == c) & ~np.isnan(off[j])]
                    if len(own):
                        hit[own[np.argmin(off[own])]] += d[i]
        self.counts, self.minutes = float(hit.sum()), sum((table["t"][b - 1] - table["t"][a]) / 60 for a, b in parts)
        known = ~np.isnan(off)
        band = np.digitize(-off, DEPTHS)
        for c in (1, 2, 3, 4):
            for k in range(len(DEPTHS) + 1):
                m = known & (cyl == c) & (band == k)
                self.rate[c - 1, k] = hit[m].sum() / max(m.sum(), 1)

    def a_minute(self, off, cyl, minutes):
        """The counts a minute the half turns `off` (rpm off their
        forecast) of cylinders `cyl` would come to."""
        off, cyl = np.asarray(off), np.asarray(cyl, dtype=int)
        return float(self.rate[cyl - 1, np.digitize(-off, DEPTHS)].sum() / minutes)


class Knobs:
    """What the twin's two knobs -- the burn's scatter and its falls'
    share -- do to its spread and its weak strokes, measured on the twin,
    and the pair that moves both as asked."""

    def __init__(self, rule, engine, seconds=600, seeds=(1, 2)):
        def of(a, b):
            runs = [[(r[2], r[1]) for r in idletwin.run(rule, seconds, s, engine=engine, luck=lambda c, x: (a, b))]
                    for s in seeds]
            g = idletwin.figures(runs)
            return math.log(g["scatter"]), math.log(g["weak"])
        up, down = of(1.1, 1.0), of(0.9, 1.0)
        more, fewer = of(1.0, 1.3), of(1.0, 0.7)
        la, lb = math.log(1.1 / 0.9), math.log(1.3 / 0.7)
        self.m = np.array([[(up[0] - down[0]) / la, (more[0] - fewer[0]) / lb],
                           [(up[1] - down[1]) / la, (more[1] - fewer[1]) / lb]])
        self.inverse = np.linalg.inv(self.m)

    def pair(self, spread, weak):
        """(the scatter's factor, the falls' share's) for ratios of the
        spread and of the weak strokes (arrays)."""
        want = np.stack([np.log(spread), np.log(weak)])
        a, b = np.tensordot(self.inverse, want, 1)
        return np.exp(np.clip(a, -1.0, 1.0)), np.exp(np.clip(b, -2.0, 2.0))


class Said:
    """What a network says of a burn of each cylinder with the controller
    at each value of `DEV`, against the same cylinder as the recordings
    have it: the spread's ratio (squared) and the weak strokes'."""

    def __init__(self, model, f, seed=1):
        rng = np.random.default_rng(seed)
        at = burn.FEATURES.index
        self.spread2, self.weak = np.ones((4, len(DEV))), np.ones((4, len(DEV)))
        base = burn.changed(f, tooth=1.0, early=0.0)
        for c in (1, 2, 3, 4):
            rows = np.flatnonzero(f["ok"] & (f["cyl"] == c))
            rows = rng.choice(rows, min(SAMPLE, len(rows)), replace=False)
            was = model(base[rows])
            x = np.repeat(base[rows][None], len(DEV), 0)                 # (grid, rows, inputs)
            x[:, :, at("lam")] = DEV[:, None]
            sd, weak, _ = (v.reshape(len(DEV), -1) for v in model(x.reshape(-1, x.shape[-1])))
            self.spread2[c - 1] = np.mean(sd ** 2, 1) / np.mean(was[0] ** 2)
            self.weak[c - 1] = weak.mean(1) / was[1].mean()

    @staticmethod
    def where(ctl, level):
        return np.clip(np.round((np.asarray(ctl) - level - DEV[0]) * 10).astype(int), 0, len(DEV) - 1)

    def reckoned(self, cyl, ctl, level):
        """(the spread's ratio, the weak strokes') over burns of cylinders
        `cyl` with the controller at `ctl` %."""
        i = self.where(ctl, level)
        c = np.asarray(cyl, dtype=int) - 1
        return float(np.sqrt(self.spread2[c, i].mean())), float(self.weak[c, i].mean())


class Luck:
    """`idletwin.run()`'s `luck` from what a network said: for a cylinder
    and the controller's value, what the burn's scatter and its falls'
    share are multiplied by."""

    def __init__(self, said, knobs, level=0.0):
        self.level = level
        self.wider, self.oftener = knobs.pair(np.sqrt(said.spread2), said.weak)

    def __call__(self, cylinder, now):
        i = min(max(int(round((now - self.level - DEV[0]) * 10)), 0), len(DEV) - 1)
        return self.wider[cylinder - 1, i], self.oftener[cylinder - 1, i]


#: name: (the twin's rules other than today's, what the recordings hold of it)
CANDIDATES = {
    "the lambda loop's jump 20 -> 12": (dict(swing=(6, 12)), "the rule inside what the car drove (10/34, 6/20)"),
    "the lambda loop's jump 20 -> 8": (dict(swing=(6, 8)), "the rule a little outside what the car drove"),
    "the lambda loop's jump 20 -> 4 (C51)": (dict(swing=(6, 4)), "the rule outside what the car drove"),
    "the probe's threshold 435 -> 480 mV": (dict(threshold=480), "never driven"),
    "the probe's threshold 435 -> 500 mV": (dict(threshold=500), "never driven"),
    "the probe's threshold 435 -> 550 mV": (dict(threshold=550), "never driven"),
    "the probe's threshold 435 -> 600 mV": (dict(threshold=600), "never driven; 70 mV under the idle's plateau"),
    "the hold on the rich side, 20 updates": (dict(wait=20), "the loop's own rule; settled against 18/12 and 24/12"),
    "the hold on the rich side, 40 updates": (dict(wait=40), "the loop's own rule; settled against 18/12 and 24/12"),
}
#: Combinations: names of `CANDIDATES` taken together.
TOGETHER = (
    ("the lambda loop's jump 20 -> 8", "the probe's threshold 435 -> 500 mV"),
    ("the lambda loop's jump 20 -> 8", "the probe's threshold 435 -> 550 mV"),
    ("the lambda loop's jump 20 -> 4 (C51)", "the probe's threshold 435 -> 550 mV"),
    ("the lambda loop's jump 20 -> 4 (C51)", "the hold on the rich side, 20 updates"),
)
SHOWN = (("lam", "the mixture, % richer"), ("weak", "weak strokes, reckoned"), ("spread", "the spread, reckoned"),
         ("misf", "misfires a minute"), ("scatter", "what no forecast has, rpm"), ("health", "IdleHealth"),
         ("step", "half turn to half turn, rpm"), ("swing", "the slow swing, rpm"), ("turn", "the loop's turn, s"))


def _of(names):
    rule, held = {}, []
    for n in names:
        r, h = CANDIDATES[n]
        rule.update(r)
        held.append(h)
    return rule, "; ".join(held)


def measured(rule, luck, counted, engine, seconds=SECONDS, seeds=SEEDS):
    """The twin's figures of the idle by `rule` with the burn's `luck`,
    and where the controller stood at every burn: (figures, cylinders,
    the controller % as each burn's fuel was reckoned)."""
    runs, offs, cyls, ctl, turns, lam, at_burn, whose = [], [], [], [], [], [], [], []
    for s in seeds:
        rows = idletwin.run(rule, seconds, s, engine=engine, luck=luck)
        run = [(r[2], r[1]) for r in rows]
        flat = idletwin.levelled([v for v, _ in run], [c for _, c in run])
        _, off = idletwin.foretold([flat])
        runs.append(run)
        offs.append(np.array(off))
        cyls.append(np.array([c for _, c in run][idletwin.ORDERS:][:len(off)]))
        c = np.array([r[6] for r in rows])
        at_burn.append(c[:-3])                      # the burn of row k had its fuel reckoned at the end of row k - 3
        whose.append(np.array([r[1] for r in rows[3:]]))
        ctl.append(c.mean())
        lam.append(np.mean([1 / r[5] for r in rows]))
        mid = c - c.mean()
        up = np.flatnonzero((mid[:-1] < 0) & (mid[1:] >= 0))
        if len(up) > 2:
            t = np.array([r[0] for r in rows])
            turns.append(float(np.median(np.diff(t[up]))))
    g = idletwin.figures(runs)
    g["misf"] = counted.a_minute(np.concatenate(offs), np.concatenate(cyls), len(seeds) * seconds / 60)
    g["ctl"], g["lam"], g["turn"] = float(np.mean(ctl)), 100 * (float(np.mean(lam)) - 1), float(np.mean(turns)) if turns else float("nan")
    return g, np.concatenate(whose), np.concatenate(at_burn)


def lines(f):
    """The line in the controller alone, three numbers fitted to the half
    turns the network learnt from, and the same without each capture in
    turn: {"kept": the line, a capture: the line without it}. **It asks in
    the network's place since 28/12/2026**: on releases 13 to 15 the
    network's answers were no better than the line's, twice
    (`lab/README.md`, *The next round, scored*)."""
    import held
    found = {"kept": held.Controller.fitted(f, f["ok"])}
    for c in sorted(set(int(v) for v in f["capture"][f["ok"]])):
        found[c] = held.Controller.fitted(f, f["ok"] & (f["capture"] != c))
    return found


def _begin(tables_dir, network=False):
    table, f = burn.load(tables_dir)
    engine = {"probe_span": PROBE_SPAN}
    today = idletwin.rules(**TODAY)
    models = {"kept": burn.Burn.kept(), **burn.Burn.left()} if network else lines(f)
    _one.said = {k: Said(m, f) for k, m in models.items()}
    _one.knobs = Knobs(today, engine)
    _one.counted = Counted(table, f)
    _one.engine, _one.today = engine, today
    level = float(np.mean([np.mean([r[6] for r in idletwin.run(today, 300, s, engine=engine)]) for s in (1, 2)]))
    _one.luck = Luck(_one.said["kept"], _one.knobs, level)
    _one.level = level
    _one.base = measured(today, _one.luck, _one.counted, engine)


def _one(job):
    """A candidate's figures and today's (a process of its own keeps today's)."""
    name, names = job
    rule, held = _of(names)
    was, cyl0, ctl0 = _one.base
    got, cyl1, ctl1 = measured(idletwin.rules(**{**TODAY, **rule}), _one.luck, _one.counted, _one.engine)
    reckoned = {}
    for k, said in _one.said.items():
        a, b = said.reckoned(cyl0, ctl0, _one.level), said.reckoned(cyl1, ctl1, _one.level)
        reckoned[k] = (100 * (b[0] / a[0] - 1), 100 * (b[1] / a[1] - 1))
    return name, was, got, reckoned, held


def search(only=None, tables_dir=None, workers=4, out=sys.stdout, network=False):
    """Every candidate and combination against today, on the same luck.
    Returns {name: {figure: (the change, its doubt or None)}} -- the
    mixture's and the turn's change as they are, the rest in per cent."""
    names = {n: (n,) for n in CANDIDATES}
    names.update({" + ".join(t): t for t in TOGETHER})
    if only:
        names = {n: t for n, t in names.items() if any(o.lower() in n.lower() for o in only)}
    began = time.time()
    burn.load(tables_dir)                       # the tables made once, before four processes would each make them
    with ProcessPoolExecutor(min(workers, len(names)), initializer=_begin, initargs=(tables_dir, network)) as pool:
        done = list(pool.map(_one, names.items()))
    found, today = {}, None
    for name, was, got, reckoned, held in done:
        today = was
        row = {}
        for key, _ in SHOWN:
            if key in ("weak", "spread"):
                k = 1 if key == "weak" else 0
                others = np.array([v[k] for n, v in reckoned.items() if n != "kept"])
                sd = float(np.sqrt(np.sum((others - others.mean()) ** 2) * (len(others) - 1) / len(others)))
                row[key] = (float(reckoned["kept"][k]), sd)
            elif key in ("lam", "turn"):
                row[key] = (got[key] - was[key], None)
            else:
                row[key] = (100 * (got[key] / was[key] - 1), None)
        row["held"] = held
        found[name] = row
    print("today in the twin (release 12's rules, the burn as the stops have it): "
          + ", ".join(f"{words} {today[key]:.2f}" for key, words in SHOWN[3:8]) + f", weak strokes {today['weak']:.1f} a thousand",
          file=out)
    who = ("network", "networks") if network else ("line in the controller", "lines fitted")
    print("the mixture and the loop's turn as they change, the rest in per cent; weak strokes and the spread reckoned by the "
          f"{who[0]} over the twin's burns (± over the {who[1]} without one capture), the rest the twin's own", file=out)
    print(f"{'':76}" + "".join(f"{k:>12}" for k, _ in SHOWN), file=out)
    for name, row in found.items():
        cells = ""
        for key, _ in SHOWN:
            v, sd = row[key]
            cells += f"{v:+7.2f}" + (f"±{sd:<4.1f}" if sd is not None else "     ")
        print(f"{name[:74]:76}{cells}", file=out)
    print(f"{time.time() - began:.0f} s", file=out)
    found["today"] = {key: round(float(today[key]), 3) for key in ("misf", "weak", "falls", "scatter", "health", "step", "swing")}
    return found


def probe(tables_dir=None, captures=(130, 132, 135, 136, 137, 138), out=sys.stdout):
    """The front probe at the warm standing idle, every pass: how high its
    rich half turns of the loop reach, and for a higher threshold how much
    later the controller would see rich, how much sooner lean, and how
    often not at all."""
    step = tables.PASS_S
    marks = (500, 550, 600, 650)
    later, sooner, peaks = {m: [] for m in marks}, {m: [] for m in marks}, []
    for c in captures:
        t = tables.table_of(tables.find(c), tables_dir)
        held = lambda v: v[np.maximum.accumulate(np.where(~np.isnan(v), np.arange(len(v)), 0))]      # noqa: E731
        rpm, loop, kmh, cool = (held(t[k].astype(np.float64)) for k in ("rpm", "loop", "kmh", "coolant"))
        mv = t["front"].astype(np.float64) * 1000
        ok = (kmh < 1) & (rpm > 700) & (rpm < 900) & (loop > 0) & (cool > 85) & ~np.isnan(mv)
        both = ok[1:] & ok[:-1]
        up = np.flatnonzero(both & (mv[:-1] < 435) & (mv[1:] >= 435))
        down = np.flatnonzero(both & (mv[:-1] >= 435) & (mv[1:] < 435))
        for a, k in zip(up, np.searchsorted(down, up)):
            if k < len(down) and down[k] - a < 300:
                peaks.append(np.max(mv[a:down[k] + 1]))
        for m in marks:
            for i in up:
                j = i + 1
                while j < min(i + 100, len(mv) - 1) and 435 <= mv[j] < m:
                    j += 1
                later[m].append((j - i - 1) * step if mv[j] >= m else np.nan)
            for i in down:
                j = i
                while j > max(i - 100, 0) and mv[j] < m:
                    j -= 1
                sooner[m].append((i - j) * step if mv[j] >= m else np.nan)
    ramp = 6 / 32768 * 100 / 0.01
    got = {"peaks": [float(v) for v in np.percentile(peaks, [5, 25, 50, 75, 95])]}
    print(f"the front probe over {len(peaks):,} rich half turns of the loop at the warm standing idle (captures "
          f"{', '.join(map(str, captures))}): they reach " + " / ".join(f"{v:.0f}" for v in got["peaks"])
          + " mV at their 5th / 25th / 50th / 75th / 95th percentile", file=out)
    for m in marks:
        a, b = np.array(later[m]), np.array(sooner[m])
        never = float(np.mean(np.isnan(a)))
        shift = ramp * (np.nanmean(a) + np.nanmean(b)) / 2
        got[m] = (never, float(np.nanmedian(a)), float(np.nanmedian(b)), float(shift))
        print(f"  a threshold of {m} mV: rich seen {1000 * np.nanmedian(a):.0f} ms later and lean {1000 * np.nanmedian(b):.0f} ms "
              f"sooner (the medians) -- by the crossings alone the mean {shift:+.2f} % richer; {100 * never:.0f} % of the "
              f"rich half turns never reach it", file=out)
    return got


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", nargs="+", help="candidates whose name holds one of these")
    ap.add_argument("--probe", action="store_true", help="the front probe as the stops hold it")
    ap.add_argument("--write", action="store_true", help="keep the answers as lab/calm.json")
    ap.add_argument("--network", action="store_true", help="the burn's network asked in the line's place, as to 28/12/2026; "
                                                           "never kept")
    ap.add_argument("--workers", type=int, default=min(os.cpu_count() or 1, 4))
    ap.add_argument("--tables")
    a = ap.parse_args(argv)
    if a.probe:
        probe(a.tables)
        return 0
    if a.write and (a.network or a.only):
        raise SystemExit("--write keeps every candidate as the line reckons it: `calm.py --write`")
    found = search(a.only, a.tables, a.workers, network=a.network)
    if a.write:
        r = lambda v: None if v is None else round(float(v), 2)             # noqa: E731
        kept = {"what": "docs/proposals.md F15, step 5: rules of the warm idle asked of the twin with the burn's scatter by "
                        "a line in the lambda controller, three numbers fitted to the stops (lab/calm.py; the network "
                        "asked to 28/12/2026); the mixture's and the turn's change as they are, the rest in per cent, "
                        "[the change, its doubt over the lines fitted without one capture]",
                "against": TODAY, "hours_of_the_twin_a_rule": len(SEEDS) * SECONDS / 3600, "today": found.pop("today"),
                "rules": {name: {k: ([r(v[0]), r(v[1])] if k != "held" else v) for k, v in row.items()}
                          for name, row in found.items()},
                "probe": {str(k): [r(x) for x in v] for k, v in probe(a.tables).items()}}
        with open(KEPT, "w", encoding="utf-8") as fh:
            json.dump(kept, fh, indent=1)
            fh.write("\n")
        print(f"kept: {KEPT}, {os.path.getsize(KEPT):,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
