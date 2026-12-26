#!/usr/bin/env python3
"""The burn's scatter by its conditions: a network over every warm standing
half turn.

Step 5 of docs/proposals.md's F15. The idle's twin has the burn's scatter as
one figure, the same whatever the mixture (`ecu/m59loop.py`'s `sigma`,
`fall`; `tools/idletwin.py`: "what an image does to the burn itself it can
only be told"). This is the part a recording *can* teach: 353,000 half
turns of warm standing idle (`strokes.py`), each with what the ECU said
round it, and for each a network's answer to **how much does a half turn
like this one scatter**:

    asked   the cylinder; its fuel factor against the four's mean and the
            image's own four (the lambda loop takes the four's sum back,
            so only that is the cylinder's own); the lambda controller
            where the burn's fuel was reckoned, against its own level; the
            idle's setting -- the crank's last tooth heard, the
            injection's end earlier
    says    the spread of "what no forecast has" (rpm); the chance of a
            weak stroke (8 rpm under its forecast) and of a fall (10 rpm
            under the half turn before) -- `idletwin.py`'s own figures

**It is asked only what moves inside a stop.** The first network was given
the intake air, the oil, the supply, the time stood and the rest as well:
23 stops are 23 days' worth of those, and on a capture it had not seen it
foretold worse than no network at all (`burn-net.json`, `first`). So every
five minutes of every stop have a level of their own, which the teaching
fits and throws away (`teach.py`'s `BurnModule`), and the network is left
what differs between half turns of the same five minutes: the lambda
controller swings once in 1.4 s, the trim steps a cylinder's fuel every
39 s, the ECU sets one setting against another block by block. Those are
experiments, and their answers are the engine's.

It is **not given the spark**: at the idle the stabiliser sets it by the
speed, and step 3 learnt what a network makes of that. What the spark's
level does to the burn stays the twin's line over twenty images.

    python lab/burn.py score [--tables DIR]     # each capture by the network taught without it
    python lab/burn.py inside                   # what moves inside a stop, read without a network
    python lab/burn.py learnt                   # what the kept network says of each input
    python lab/burn.py ask --mixture 0.5 --factor 2=+1 --early 30      # the same half turns, a condition other
    python lab/teach.py --burn [--write]        # the teaching, PyTorch's

`lab/burn-net.json` keeps the network, the seventeen taught without one
capture each (an answer's own doubt) and what they were held to."""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import net as netlib  # noqa: E402
import strokes  # noqa: E402
import tables  # noqa: E402

sys.path.insert(1, os.path.join(tables.ROOT, "tools"))
sys.path.insert(2, os.path.join(tables.ROOT, "ecu"))
import idletwin  # noqa: E402
import m59try  # noqa: E402

KEPT = os.path.join(HERE, "burn-net.json")
FEATURES = ("cyl1", "cyl2", "cyl3", "cyl4", "rel", "lam", "tooth", "early")
#: What the first network was given as well, and the kept one is not: a
#: stop's or a day's own, of which the recordings hold too few.
SLOW = ("intake", "oil", "coolant", "supply", "stood", "air", "evap", "reg")
SIZES = (len(FEATURES), 8, 3)
ANSWERS = ("spread", "weak", "fall")
#: The image's own four on cylinders 1 to 4 (release 12's), against their mean.
OWN = (-4.0, -1.0, 5.0, 0.0)
#: Half turns the lambda controller's own level is taken over (15 s).
LEVEL = 401
#: Half turns before the burn at which the controller is read: where its
#: fuel was reckoned (the weak strokes go with it most at two to four).
FUEL_AT = 3
#: A page not heard is taken as it last stood, this many half turns at most.
HELD = 133
#: Half turns that share a level (five minutes).
BLOCK = 8000
#: What a block's own rate of weak strokes is drawn towards its capture's by, half turns.
DRAWN = 500.0


def _stretches(table):
    key = table["capture"].astype(np.int64) * 1000 + table["stop"].astype(np.int64)
    edges = np.flatnonzero(np.diff(key)) + 1
    return key, list(zip(np.concatenate(([0], edges)), np.concatenate((edges, [len(key)]))))


def _rolling(v, n):
    """The mean of the `n` values round each one, NaN left out; the ends on
    what there is."""
    known = ~np.isnan(v)
    s = np.concatenate(([0.0], np.cumsum(np.where(known, v, 0.0))))
    c = np.concatenate(([0], np.cumsum(known)))
    i = np.arange(len(v))
    a, b = np.maximum(i - n // 2, 0), np.minimum(i + n // 2 + 1, len(v))
    with np.errstate(invalid="ignore", divide="ignore"):
        return (s[b] - s[a]) / (c[b] - c[a])


def _held(v, most=HELD):
    """`v` with what was not heard as it last stood, `most` rows at the most."""
    out = v.copy()
    last = np.where(~np.isnan(v), np.arange(len(v)), -1)
    np.maximum.accumulate(last, out=last)
    ok = (last >= 0) & (np.arange(len(v)) - last <= most)
    out[ok] = v[last[ok]]
    return out


def features(table):
    """The half turns as the network is asked of them: {x: (n, inputs),
    slow: (n, `SLOW`), off, weak, fall, ok (the rows with every input and
    an answer), key (the stretch), block (five minutes of it), stretch (its
    number), capture, cyl, factor, evap}."""
    n = len(table["t"])
    key, parts = _stretches(table)
    f = {name: np.full(n, np.nan) for name in FEATURES}
    g = lambda name: table[name].astype(np.float64)                         # noqa: E731
    cyl = table["cyl"].astype(int)
    for c in (1, 2, 3, 4):
        f[f"cyl{c}"] = (cyl == c).astype(np.float64)
    f["rel"] = g("factor") - sum(g(f"factor{c}") for c in (1, 2, 3, 4)) / 4.0 - np.array(OWN)[cyl - 1]
    setting = g("setting")
    block, stretch, evap = np.zeros(n, dtype=np.int64), np.zeros(n, dtype=np.int64), np.full(n, np.nan)
    blocks = 0
    for k, (a, b) in enumerate(parts):
        s = slice(a, b)
        lam = g("lam")[s]
        f["lam"][s] = np.concatenate((np.full(FUEL_AT, np.nan), lam[:-FUEL_AT])) - _rolling(lam, LEVEL)
        evap[s] = _held(g("evap_duty")[s])
        st = _held(setting[s])
        if np.isnan(st).all():                      # to release 11 no page says it: none of it is in the image
            st = np.zeros(b - a)
        known = ~np.isnan(st)
        gain, teeth = np.full(b - a, np.nan), np.full(b - a, np.nan)
        gain[known] = (st[known].astype(int) & 3) > 0
        teeth[known] = [m59try.TEETH[int(v) >> 3 & 7] for v in st[known]]
        f["tooth"][s], f["early"][s] = gain, teeth
        pieces = max(round((b - a) / BLOCK), 1)
        block[s] = blocks + np.minimum(np.arange(b - a) * pieces // (b - a), pieces - 1)
        blocks += pieces
        stretch[s] = k
    x = np.stack([f[name] for name in FEATURES], 1)
    slow = np.full((n, len(SLOW)), np.nan)
    for a, b in parts:
        s = slice(a, b)
        slow[s] = np.stack([_held(g("intake")[s]), g("oil")[s], g("coolant")[s], _held(g("supply")[s]),
                            np.log10(g("since")[s] + 10.0), _rolling(g("air")[s], 64), evap[s], _held(g("idle_reg")[s])], 1)
    off, step = g("off"), g("step")
    ok = ~np.isnan(x).any(1) & ~np.isnan(slow).any(1) & ~np.isnan(off) & ~np.isnan(step)
    return dict(x=x, slow=slow, off=off, factor=g("factor"), evap=evap, weak=(off < -idletwin.WEAK).astype(np.float64),
                fall=(step < -idletwin.FALL).astype(np.float64), ok=ok, key=key, block=block, stretch=stretch,
                capture=table["capture"].astype(int), cyl=cyl)


class Burn:
    """The network's three answers for rows of `FEATURES`, each **against
    a level it does not know**: (the spread of what no forecast has; the
    chance of a weak stroke; of a fall) as a ratio is asked of them --
    `ratios()` -- and never as they stand."""

    name = "the burn's network"

    def __init__(self, net):
        self.net = net

    def __call__(self, x):
        o = self.net.predict(x)
        return np.exp(o[:, 0]), np.exp(o[:, 1]), np.exp(o[:, 2])

    def weights(self):
        return self.net.weights()

    @classmethod
    def kept(cls, path=KEPT):
        with open(path, encoding="utf-8") as fh:
            return cls(netlib.Net.from_json(json.load(fh)["net"]))

    @classmethod
    def left(cls, path=KEPT):
        """{capture: the network taught without it}."""
        with open(path, encoding="utf-8") as fh:
            return {int(c): cls(netlib.Net.from_json(d)) for c, d in json.load(fh)["left"].items()}


class Level:
    """The rival that knows no condition: every half turn alike."""

    name = "no condition known"

    def __call__(self, x):
        one = np.ones(len(x))
        return one, one, one


def within(answers, f, rows):
    """The answers set on each five minutes' own level, cylinder by
    cylinder: (the spread, the weak strokes' chance, the falls'), each
    with the block's own mean -- a block's rate drawn towards its
    capture's, so that a block without a weak stroke has a chance still."""
    sd, weak, fall = (np.ones(len(rows)) * a for a in answers)
    out = [np.full(len(rows), np.nan) for _ in range(3)]
    group = f["block"] * 4 + f["cyl"] - 1
    index = np.flatnonzero(rows)
    order = index[np.argsort(group[index], kind="stable")]
    edges = np.flatnonzero(np.diff(group[order])) + 1
    by_capture = {}
    for c in np.unique(f["capture"][index]):
        for cyl in (1, 2, 3, 4):
            m = index[(f["capture"][index] == c) & (f["cyl"][index] == cyl)]
            by_capture[c, cyl] = (f["weak"][m].mean(), f["fall"][m].mean())
    for i in np.split(order, edges):
        out[0][i] = sd[i] * np.sqrt(np.mean((f["off"][i] / sd[i]) ** 2))
        usual = by_capture[f["capture"][i[0]], f["cyl"][i[0]]]
        for k, (name, said) in enumerate((("weak", weak), ("fall", fall)), 1):
            rate = (f[name][i].sum() + DRAWN * usual[k - 1]) / (len(i) + DRAWN)
            out[k][i] = np.minimum(said[i] / said[i].mean() * rate, 0.5)
    return out


def likelihood(answers, f, rows):
    """How unlikely the rows are by the answers, per row: the spread's
    (Gaussian), the weak strokes' and the falls' (two-way). Lower is better."""
    sd, weak, fall = (a[rows] for a in answers)
    off, w, fl = f["off"][rows], f["weak"][rows], f["fall"][rows]
    eps = 1e-9
    two = lambda p, y: -np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps))        # noqa: E731
    return float(np.mean(np.log(sd) + 0.5 * (off / sd) ** 2)), float(two(weak, w)), float(two(fall, fl))


def judge(f, left, out=sys.stdout):
    """Each capture answered by the network that never saw it (`left`,
    {capture: Burn}), on each five minutes' own level, against that level
    alone: {capture: the three likelihoods' gain, a thousandth of a nat a
    half turn} -- what the network knows of the half turns inside five
    minutes of a stop it was not taught on."""
    n = len(f["off"])
    said = [np.ones(n) for _ in range(3)]
    for c, model in left.items():
        rows = f["ok"] & (f["capture"] == c)
        if rows.any():
            for k, a in enumerate(model(f["x"][rows])):
                said[k][rows] = a
    rows = f["ok"] & np.isin(f["capture"], list(left))
    mine, rival = within(said, f, rows), within(Level()(f["x"]), f, rows)
    by = {}
    print("each capture by the network taught without it, on each five minutes' own level, against that level alone: "
          "the likelihood's gain, a thousandth of a nat a half turn (the spread | weak strokes | falls)", file=out)
    for c in sorted(left):
        own = rows & (f["capture"] == c)
        if not own.any():
            continue
        la, lb = likelihood(mine, f, own), likelihood(rival, f, own)
        by[int(c)] = [round(1000 * (y - x), 2) for x, y in zip(la, lb)]
        print(f"  {c}: {int(own.sum()):7,} half turns   {by[c][0]:+6.2f} | {by[c][1]:+6.2f} | {by[c][2]:+6.2f}", file=out)
    la, lb = likelihood(mine, f, rows), likelihood(rival, f, rows)
    whole = [round(1000 * (y - x), 2) for x, y in zip(la, lb)]
    better = [int(sum(v[k] > 0 for v in by.values())) for k in range(3)]
    print(f"  all: {int(rows.sum()):,} half turns   {whole[0]:+6.2f} | {whole[1]:+6.2f} | {whole[2]:+6.2f};  "
          f"better on {better[0]}, {better[1]} and {better[2]} of {len(by)} captures", file=out)
    return {"gain": whole, "better_on": better, "captures": len(by), "by_capture": by}


def changed(f, mixture=0.0, factor=None, early=None, tooth=None):
    """`f`'s rows with a condition other: the mixture `mixture` % richer at
    every burn (the lambda controller that much higher against its level);
    `factor` {cylinder: steps more}; the injection's end `early` teeth
    earlier; the last tooth heard or not."""
    x = f["x"].copy()
    at = FEATURES.index
    x[:, at("lam")] += mixture
    for c, steps in (factor or {}).items():                 # its own rows a step up, less the mean's quarter on all four
        x[:, at("rel")] += steps * (x[:, at(f"cyl{c}")] - 0.25)
    for name, value in (("early", early), ("tooth", tooth)):
        if value is not None:
            x[:, at(name)] = value
    return x


def ratios(model, f, rows, x):
    """What the rows come to with the inputs `x` against as they are, by
    `model`: (the spread's ratio, the weak strokes', the falls'). The
    spread's in the mean square, the chances' in the mean."""
    was, then = model(f["x"][rows]), model(x[rows])
    return (float(np.sqrt(np.mean((then[0] / was[0]) ** 2))), float(np.mean(then[1] / was[1])),
            float(np.mean(then[2] / was[2])))


def ask(models, f, rows=None, out=sys.stdout, **changes):
    """What the half turns `rows` would come to with `changes`
    (`changed()`), by each of `models` -- the kept one first, then the ones
    taught with a capture left out, whose spread is the answer's own
    doubt. Returns {answer: (the change %, its sd over the models)}."""
    rows = f["ok"] if rows is None else rows
    x = changed(f, **changes)
    got = np.array([[100 * (r - 1) for r in ratios(m, f, rows, x)] for m in models])
    words = {"spread": "what no forecast has", "weak": "weak strokes", "fall": "falls over 10 rpm"}
    found = {}
    for k, name in enumerate(ANSWERS):
        others = got[1:, k]
        sd = float(np.sqrt(np.sum((others - others.mean()) ** 2) * (len(others) - 1) / len(others))) if len(others) > 1 else float("nan")
        found[name] = (float(got[0, k]), sd)
        print(f"  {words[name]:22} {got[0, k]:+6.1f} %" + ("" if np.isnan(sd) else f" +- {sd:.1f}"), file=out)
    return found


def inside(f, table, out=sys.stdout):
    """What moves inside a stop, read with no network: each of them stop by
    stop, one against the other, and the stops' differences as one with
    their own error."""
    rows = f["ok"]
    at = FEATURES.index

    def paired(name, a, b, least=3000):
        d = []
        for k in np.unique(f["key"]):
            i, j = rows & (f["key"] == k) & a, rows & (f["key"] == k) & b
            if i.sum() >= least and j.sum() >= least:
                d.append((np.log(f["off"][j].std() / f["off"][i].std()) * 100, 1000 * (f["weak"][j].mean() - f["weak"][i].mean()),
                          1000 * (f["fall"][j].mean() - f["fall"][i].mean()), 1000 * f["weak"][i].mean()))
        d = np.array(d).reshape(len(d), 4)
        if len(d) < 2:
            if len(d):
                print(f"  {name:46}  1 stop : the spread {d[0, 0]:+5.1f} %, weak strokes {d[0, 1]:+5.2f} a thousand "
                      f"(of {d[0, 3]:.1f}), falls {d[0, 2]:+5.2f}", file=out)
                return d[0], None
            return None
        m, se = d.mean(0), d.std(0, ddof=1) / np.sqrt(len(d))
        print(f"  {name:46} {len(d):2d} stops: the spread {m[0]:+5.1f} +- {se[0]:.1f} %, weak strokes {m[1]:+5.2f} +- {se[1]:.2f} a thousand "
              f"(of {m[3]:.1f}), falls {m[2]:+5.2f} +- {se[2]:.2f}", file=out)
        return m, se

    found = {}
    lam = f["x"][:, at("lam")]
    print("inside a stop, the second against the first:", file=out)
    found["rich"] = paired("the controller over its level, against under", lam < 0, lam > 0)
    found["rich1"] = paired("... by 1 % and more, against under by 1 %", lam < -1, lam > 1)
    found["evap"] = paired("the tank's venting on, against off", f["evap"] == 0, f["evap"] > 0)
    order = np.nan_to_num(table["order"].astype(np.float64)) > 0
    setting = np.nan_to_num(table["setting"].astype(np.float64)).astype(int)
    for key, name, s0, s1 in (("tooth", "the last tooth heard, against not (135)", 0, 1),
                              ("early10", "the injection 10 teeth earlier (137)", 1, 25),
                              ("early30", "the injection 30 teeth earlier (138)", 1, 49)):
        found[key] = paired(name, order & (setting == s0), order & (setting == s1))
    print("a cylinder's own fuel a step up or down inside a stop, the 30 s after the step against the 30 s before -- no "
          "experiment: the trim feeds the cylinder that has just been the roughest, and a rough half minute is followed "
          "by a calmer one whatever is done:", file=out)
    own = f["factor"]
    every = []
    for c in (1, 2, 3, 4):
        d = []
        m = np.flatnonzero((f["cyl"] == c))
        moved = np.diff(own[m])
        for j in np.flatnonzero((moved != 0) & ~np.isnan(moved)):
            i = m[j + 1]
            a, b = m[max(j - 200, 0):j + 1], m[j + 1:j + 201]
            a, b = a[(f["key"][a] == f["key"][i]) & rows[a]], b[(f["key"][b] == f["key"][i]) & rows[b]]
            if len(a) >= 150 and len(b) >= 150 and np.all(own[a] == own[a[0]]) and np.all(own[b] == own[b[0]]):
                step = own[b[0]] - own[a[0]]
                d.append(((np.log(f["off"][b].std() / f["off"][a].std()) * 100) / step,
                          1000 * (f["weak"][b].mean() - f["weak"][a].mean()) / step))
        every += d
        d = np.array(d).reshape(len(d), 2)
        if len(d) >= 5:
            m_, se = d.mean(0), d.std(0, ddof=1) / np.sqrt(len(d))
            print(f"  cylinder {c}: {len(d):3d} steps; a step richer, its spread {m_[0]:+5.1f} +- {se[0]:.1f} %, "
                  f"its weak strokes {m_[1]:+5.2f} +- {se[1]:.2f} a thousand", file=out)
            found[f"step{c}"] = (m_, se)
    d = np.array(every).reshape(len(every), 2)
    if len(d) >= 5:
        m_, se = d.mean(0), d.std(0, ddof=1) / np.sqrt(len(d))
        print(f"  the four:   {len(d):3d} steps; a step richer, its spread {m_[0]:+5.1f} +- {se[0]:.1f} %, "
              f"its weak strokes {m_[1]:+5.2f} +- {se[1]:.2f} a thousand", file=out)
        found["step"] = (m_, se)
    return found


#: What `learnt()` asks: (name, the change for `changed()`).
ASKED = (("the mixture 1 % richer", dict(mixture=1.0)), ("the mixture 0.3 % richer", dict(mixture=0.3)),
         ("the mixture 1 % leaner", dict(mixture=-1.0)),
         ("cylinder 1 a step richer", dict(factor={1: 1.0})), ("cylinder 2 a step richer", dict(factor={2: 1.0})),
         ("cylinder 3 a step richer", dict(factor={3: 1.0})), ("cylinder 4 a step richer", dict(factor={4: 1.0})),
         ("the last tooth heard, against not", dict(tooth=1.0)),
         ("the injection's end 10 teeth earlier", dict(early=10.0)), ("the injection's end 30 teeth earlier", dict(early=30.0)))


def learnt(models, f, out=sys.stdout):
    """What the network says of each input, the others as they were: the
    same half turns with that one other, and the answer's spread over the
    networks taught without one capture. `tooth` and `early` against the
    rows with none of it."""
    print("the same half turns with one condition other (%, +- over the networks taught without one capture):", file=out)
    got = {}
    for name, change in ASKED:
        rows = f["ok"]
        base = f
        if "tooth" in change or "early" in change:
            base = dict(f, x=changed(f, tooth=0.0 if "tooth" in change else None, early=0.0 if "early" in change else None))
        x = changed(base, **change)
        r = np.array([[100 * (v - 1) for v in ratios(m, base, rows, x)] for m in models])
        others = r[1:]
        sd = np.sqrt(np.sum((others - others.mean(0)) ** 2, 0) * (len(others) - 1) / len(others)) if len(others) > 1 else np.full(3, np.nan)
        got[name] = [[round(float(v), 2) for v in r[0]], [round(float(v), 2) for v in sd]]
        print(f"  {name:38} the spread {r[0, 0]:+5.1f} +- {sd[0]:.1f},  weak strokes {r[0, 1]:+6.1f} +- {sd[1]:.1f},  "
              f"falls {r[0, 2]:+6.1f} +- {sd[2]:.1f}", file=out)
    return got


def load(tables_dir=None):
    """(the half turns' table of every capture, its features)."""
    table = strokes.joined(strokes.of(strokes.captures(), tables_dir))
    return table, features(table)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("score", help="each capture by the network taught without it")
    sub.add_parser("inside", help="what moves inside a stop, read without a network")
    sub.add_parser("learnt", help="what the kept network says of each input")
    p = sub.add_parser("ask", help="the same half turns with a condition other, by the kept network")
    p.add_argument("--mixture", type=float, default=0.0, help="%% richer at every burn")
    p.add_argument("--factor", nargs="*", default=[], metavar="C=STEPS", help="a cylinder's fuel factor, steps more")
    p.add_argument("--early", type=float, help="the injection's end, teeth earlier")
    p.add_argument("--tooth", type=float, help="the last tooth heard (1) or not (0)")
    for p in sub.choices.values():
        p.add_argument("--tables")
    a = ap.parse_args(argv)
    table, f = load(a.tables)
    models = [Burn.kept()] + list(Burn.left().values()) if a.cmd != "inside" else []
    if a.cmd == "score":
        judge(f, Burn.left())
    elif a.cmd == "inside":
        inside(f, table)
    elif a.cmd == "learnt":
        learnt(models, f)
    else:
        factor = {int(c): float(s) for c, s in (x.split("=") for x in a.factor)}
        ask(models, f, mixture=a.mixture, factor=factor, early=a.early, tooth=a.tooth)
    return 0


if __name__ == "__main__":
    sys.exit(main())
