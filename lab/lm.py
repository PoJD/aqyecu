#!/usr/bin/env python3
"""A small transformer that foretells the next token: on this repository's
own text, then the same code on the warm idle cut into tokens.

Step 5 of docs/proposals.md's F15 (the owner's, 25/12/2026: a small language
model of his own, for the learning of it). Steps 2 to 4 learnt a *mean* --
the air, the speed, the work of a burn -- and step 5's first network how the
burn's scatter goes with its conditions. A language model is another kind of
thing: **it answers with a distribution over what comes next, and a
sequence is drawn from it**, one token at a time, each draw fed back in. The
idle's grade is scatter -- the weak strokes, the falls, the slow swing --
and a model of the mean idles smooth. What is asked here: does a model of
the next token, taught on nothing but the half turns' own order, idle as
rough as the car?

**The model** (`Gpt`) is the one of every language model since 2017, small:
each token becomes a row of numbers (its *embedding*), its place in the
sequence another row added to it; a *block* lets every place look back over
the places before it (*attention*: a place asks a question, every earlier
place holds a key and a value, and the place takes the values whose keys
fit its question -- `HEADS` such questions at once) and then works on what
it gathered (two layers of an ordinary network); after `LAYERS` blocks a
last layer says how likely each token is to come next. Nothing in it knows
what a token is. Here in `numpy`, as it runs; the teaching is PyTorch's
(`teach.py --lm`).

    text   bytes for tokens (256): taught on nine tenths of the repository's
           own .md and .py, scored in bits a character on the files left
           out (`held_file()`), beside the counted rivals -- how often a
           character followed the one, two ... six before it.
    idle   **a half turn of the crank is a token**: its speed less the half
           turn's before, in halves of an rpm from -16 to +16 (`TOKENS`,
           65). Beside it, added to its row: the speed against the mean of
           the `CONTEXT` half turns before it (`LEVELS`, -20 to +20 rpm:
           where the idle stands, which a regulated speed comes back from)
           and the cylinder whose half turn comes next. `CONTEXT` 96 half
           turns are looked back over, 3.6 s. No condition is given -- no
           mixture, no spark, no setting: **what the stop is like it has to
           read from the half turns before**, as a language model reads a
           style from a page.

**The rivals of the idle's model**, on the very same half turns:

    each    the cylinder's own histogram over the captures taught on:
            nothing known of this stop
    own     the stop's own histogram, the cylinder's last `OWN` half turns:
            its level known, no order
    line    the mean foretold by a line in the twelve steps before (least
            squares, a cylinder its own level), the spread the stop's own
            over the last `OWN` -- a bell round it: **a model of the mean
            with the right spread**
    table   how often each step came by the cylinder and the mean that line
            foretold: the line with the shape the steps really have

**What is scored** (`score()`; the rules are `lab/README.md`'s, *A small
language model*, written before a capture after its weights is read):

    L1  the likelihood of the half turn that came, nats a half turn, the
        model's over each rival's.
    L2  **the draw**: every `EVERY` half turns of a stop the model is shown
        the `CONTEXT` before and left to idle `DRAWN` half turns by itself,
        `DRAWS` times; the same figures of the draw and of what the car did
        next (`idletwin.figures()`: IdleHealth, the steps' scatter, the
        falls over 10 rpm, the weak strokes, the slow swing), beside the
        line's draw, the own histogram's draw, and "the last minute again".

    python lab/lm.py idle [score | draw 146 --at 600] [--write]
    python lab/lm.py text [--say "the idle"]
    python lab/teach.py --lm idle --write       # the teaching, PyTorch's
    python lab/teach.py --lm text               # ... of the text's: its score kept, its weights not

`lab/idle-lm.json` keeps the idle's model (its weights as 16-bit floats in
base64: 33,000 numbers) and both scores."""
import argparse
import base64
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import strokes  # noqa: E402
import tables  # noqa: E402

sys.path.insert(1, os.path.join(tables.ROOT, "tools"))
import idletwin  # noqa: E402

KEPT = os.path.join(HERE, "idle-lm.json")

#: The idle's tokens: a step in halves of an rpm, -EDGE..+EDGE of them.
HALF, EDGE = 0.5, 32
TOKENS = 2 * EDGE + 1
#: The speed against the mean of the half turns before, whole rpm, -LEVEL..+LEVEL.
LEVEL = 20
LEVELS = 2 * LEVEL + 1
CONTEXT = 96
#: The idle's model: the width of a row, the blocks, the questions a block.
WIDTH, LAYERS, HEADS = 32, 2, 4
#: The text's.
TEXT_CONTEXT, TEXT_WIDTH, TEXT_LAYERS, TEXT_HEADS = 128, 128, 4, 4
#: Taught on, and developed on (`lab/README.md`: no blind figure).
TAUGHT = tuple(range(120, 143))
DEVELOPED = (144, 145, 146)
#: The rivals: the half turns of a cylinder an own histogram looks back
#: over, how much of `each` is mixed into it, the steps the line reads.
OWN, PRIOR, ORDERS = 100, 20.0, 12
#: L1: half turns for a capture's voice. L2: a prompt every so many half
#: turns, the half turns drawn (a minute), the draws.
VOICE, EVERY, DRAWN, DRAWS = 5000, 1600, 1600, 2
FIGURES = ("health", "step", "falls", "weak", "swing")


# --- the model, as it runs --------------------------------------------------------------

def _norm(x, g, b):
    m = x.mean(-1, keepdims=True)
    v = ((x - m) ** 2).mean(-1, keepdims=True)
    return (x - m) / np.sqrt(v + 1e-5) * g + b


def _gelu(x):
    return 0.5 * x * (1.0 + np.tanh(math.sqrt(2.0 / math.pi) * (x + 0.044715 * x ** 3)))


class Gpt:
    """A decoder-only transformer over `w`, {name: array}: `tok` (tokens,
    width), `pos` (context, width), `extra0`.. (rows added for what stands
    beside a token), `b0.`..: a block's `ln1`, `qkv`, `proj`, `ln2`, `fc`,
    `out`; `ln`, `head`."""

    def __init__(self, w, heads):
        self.w, self.heads = {k: np.asarray(v, dtype=np.float64) for k, v in w.items()}, heads
        self.layers = sum(1 for k in w if k.endswith(".qkv.w"))
        self.context, self.width = self.w["pos"].shape

    def numbers(self):
        return int(sum(v.size for v in self.w.values()))

    def __call__(self, tokens, extras=(), last=False):
        """The logits of the token after each place, (rows, places,
        tokens); with `last` of the last place alone, (rows, tokens)."""
        w, h = self.w, self.heads
        rows, places = tokens.shape
        x = w["tok"][tokens] + w["pos"][:places]
        for k, e in enumerate(extras):
            x = x + w[f"extra{k}"][e]
        mask = np.triu(np.full((places, places), -1e9), 1)
        for i in range(self.layers):
            b = f"b{i}."
            only = last and i == self.layers - 1
            y = _norm(x, w[b + "ln1.g"], w[b + "ln1.b"])
            qkv = y @ w[b + "qkv.w"] + w[b + "qkv.b"]
            q, k, v = (a.reshape(rows, places, h, -1).transpose(0, 2, 1, 3) for a in np.split(qkv, 3, -1))
            if only:
                q, x = q[:, :, -1:], x[:, -1:]
            att = q @ k.transpose(0, 1, 3, 2) / math.sqrt(k.shape[-1]) + (mask[-1:] if only else mask)
            att = np.exp(att - att.max(-1, keepdims=True))
            att /= att.sum(-1, keepdims=True)
            y = (att @ v).transpose(0, 2, 1, 3).reshape(rows, -1, self.width)
            x = x + y @ w[b + "proj.w"] + w[b + "proj.b"]
            y = _norm(x, w[b + "ln2.g"], w[b + "ln2.b"])
            x = x + _gelu(y @ w[b + "fc.w"] + w[b + "fc.b"]) @ w[b + "out.w"] + w[b + "out.b"]
        x = _norm(x, w["ln.g"], w["ln.b"]) @ w["head.w"] + w["head.b"]
        return x[:, -1] if last else x

    def to_json(self):
        out = {}
        for name, v in self.w.items():
            out[name] = {"shape": list(v.shape), "f2": base64.b64encode(v.astype("<f2").tobytes()).decode()}
        return {"heads": self.heads, "weights": out}

    @classmethod
    def from_json(cls, kept):
        w = {name: np.frombuffer(base64.b64decode(v["f2"]), dtype="<f2").astype(np.float64).reshape(v["shape"])
             for name, v in kept["weights"].items()}
        return cls(w, kept["heads"])

    @classmethod
    def kept(cls, path=KEPT):
        with open(path, encoding="utf-8") as fh:
            return cls.from_json(json.load(fh)["net"])


def log_softmax(x):
    x = x - x.max(-1, keepdims=True)
    return x - np.log(np.exp(x).sum(-1, keepdims=True))


# --- the idle as tokens --------------------------------------------------------------------

def token(step):
    return (np.clip(np.round(np.asarray(step) / HALF), -EDGE, EDGE) + EDGE).astype(np.int64)


def level(rpm):
    """Each half turn's speed against the mean of the `CONTEXT` up to it,
    as `LEVELS` knows it."""
    rpm = np.asarray(rpm, dtype=np.float64)
    total = np.concatenate([[0.0], np.cumsum(rpm)])
    n = np.minimum(np.arange(1, len(rpm) + 1), CONTEXT)
    mean = (total[1:] - total[np.arange(1, len(rpm) + 1) - n]) / n
    return (np.clip(np.round(rpm - mean), -LEVEL, LEVEL) + LEVEL).astype(np.int64)


def stretches(table):
    """A capture's half turns as stretches that follow each other unbroken:
    [{"capture", "stop", "rpm", "cyl" (0..3), "step", "tok", "lev"}], each
    of `CONTEXT` + 2 half turns at the least."""
    out = []
    if not len(table["t"]):
        return out
    rpm, step = table["rpm"].astype(np.float64), table["step"].astype(np.float64)
    key = table["capture"].astype(np.int64) * 1000 + table["stop"].astype(np.int64)
    whole = ~np.isnan(rpm) & ~np.isnan(step) & ~np.isnan(table["cyl"])
    cut = np.flatnonzero((key[1:] != key[:-1]) | ~whole[1:] | ~whole[:-1]) + 1
    for a, b in zip(np.concatenate([[0], cut]), np.concatenate([cut, [len(rpm)]])):
        if b - a < CONTEXT + 2 or not whole[a]:
            continue
        r = rpm[a:b]
        out.append({"capture": int(table["capture"][a]), "stop": int(table["stop"][a]), "rpm": r,
                    "cyl": table["cyl"][a:b].astype(np.int64) - 1, "step": step[a:b], "tok": token(step[a:b]), "lev": level(r)})
    return out


def of(captures, tables_dir=None):
    """`stretches()` of every capture named that has any."""
    found = strokes.of(list(captures), tables_dir)
    return [s for n in sorted(found) for s in stretches(found[n])]


def windows(st):
    """A stretch as the model is asked: (tokens, levels, the next half
    turn's cylinder, the token that came), each (places,), place t the half
    turn t asked for t + 1."""
    return st["tok"][:-1], st["lev"][:-1], st["cyl"][1:], st["tok"][1:]


def said(model, st, batch=256):
    """The model's log-likelihood of each half turn of a stretch from its
    `CONTEXT`-th on, given the `CONTEXT` before: (the place in the stretch,
    the log-likelihood). Every half turn is asked with a whole context."""
    tok, lev, cyl, came = windows(st)
    at = np.arange(CONTEXT - 1, len(tok))
    out = np.empty(len(at))
    for a in range(0, len(at), batch):
        rows = at[a:a + batch]
        idx = rows[:, None] - np.arange(CONTEXT - 1, -1, -1)[None]
        lp = log_softmax(model(tok[idx], (lev[idx], cyl[idx]), last=True))
        out[a:a + batch] = lp[np.arange(len(rows)), came[rows]]
    return at + 1, out


# --- the rivals ------------------------------------------------------------------------------------

class Each:
    """The cylinder's own histogram over the half turns taught on."""
    name = "each cylinder's histogram, the taught captures'"

    def __init__(self, sts):
        self.p = np.ones((4, TOKENS))
        for s in sts:
            np.add.at(self.p, (s["cyl"], s["tok"]), 1.0)
        self.p /= self.p.sum(1, keepdims=True)

    def said(self, st):
        return np.log(self.p[st["cyl"], st["tok"]])

    def to_json(self):
        return [[round(float(v), 6) for v in row] for row in self.p]


class Own:
    """The stop's own histogram: the cylinder's `OWN` half turns before,
    `PRIOR` half turns of `each` mixed in."""
    name = "the stop's own histogram, no order"

    def __init__(self, each):
        self.each = each

    def table(self, st):
        """(half turns, tokens): what it says of each half turn, from the
        cylinder's own before it."""
        p = np.empty((len(st["tok"]), TOKENS))
        for c in range(4):
            at = np.flatnonzero(st["cyl"] == c)
            hot = np.zeros((len(at) + 1, TOKENS))
            hot[np.arange(1, len(at) + 1), st["tok"][at]] = 1.0
            total = np.cumsum(hot, 0)
            k = np.arange(len(at))
            counts = total[k] - total[np.maximum(k - OWN, 0)]
            p[at] = (counts + PRIOR * self.each.p[c]) / (counts.sum(1, keepdims=True) + PRIOR)
        return p

    def said(self, st):
        return np.log(self.table(st)[np.arange(len(st["tok"])), st["tok"]])


def _erf(x):
    """Abramowitz and Stegun's 7.1.26, to 1.5e-7."""
    s, x = np.sign(x), np.abs(x)
    t = 1.0 / (1.0 + 0.3275911 * x)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
    return s * y


class Line:
    """The mean of the next step a line in the `ORDERS` before, a cylinder
    its own level; the spread the stop's own misses of that line over the
    last `OWN` x 4 half turns; a bell cut into the tokens."""
    name = "a line in the twelve steps before, the stop's own spread"

    def __init__(self, sts=None, k=None, sd=None):
        if sts is not None:
            X, y = zip(*(self._rows(s) for s in sts))
            X, y = np.concatenate(X), np.concatenate(y)
            k = np.linalg.lstsq(X, y, rcond=None)[0]
            sd = float(np.std(y - X @ k))
        self.k, self.sd = np.asarray(k, dtype=np.float64), float(sd)

    @staticmethod
    def _rows(st):
        step = st["step"]
        n = len(step) - ORDERS
        X = np.zeros((n, ORDERS + 4))
        for j in range(ORDERS):
            X[:, j] = step[ORDERS - 1 - j:ORDERS - 1 - j + n]
        X[np.arange(n), ORDERS + st["cyl"][ORDERS:]] = 1.0
        return X, step[ORDERS:]

    def mean_sd(self, st):
        """(the mean foretold, the spread) of each half turn; the first
        `ORDERS` have the cylinder's level alone."""
        X, y = self._rows(st)
        mean = np.concatenate([self.k[ORDERS + st["cyl"][:ORDERS]], X @ self.k])
        miss2 = (st["step"] - mean) ** 2
        total = np.concatenate([[0.0], np.cumsum(miss2)])
        k = np.arange(len(miss2))
        a = np.maximum(k - 4 * OWN, 0)
        n = k - a
        sd = np.sqrt((total[k] - total[a] + PRIOR * self.sd ** 2) / (n + PRIOR))
        return mean, sd

    @staticmethod
    def bell(mean, sd):
        """(rows, tokens): a bell round `mean` cut at the tokens' edges.
        **The bus gives the speed in quarters of an rpm** and `token()`
        rounds a quarter to the even token beside it, so an even token
        holds three of the quarters and an odd one a single one."""
        k = np.arange(-EDGE, EDGE)                          # the edge over token k: 3/8 rpm over an even one, 1/8 over an odd
        edges = k * HALF + np.where(k % 2 == 0, 0.375, 0.125)
        z = (edges[None] - np.asarray(mean)[:, None]) / (np.asarray(sd)[:, None] * math.sqrt(2.0))
        cdf = np.concatenate([np.zeros((len(z), 1)), 0.5 * (1.0 + _erf(z)), np.ones((len(z), 1))], 1)
        return np.maximum(np.diff(cdf, axis=1), 1e-12)

    def said(self, st):
        p = self.bell(*self.mean_sd(st))
        return np.log(p[np.arange(len(p)), st["tok"]])

    def to_json(self):
        return {"k": [round(float(v), 5) for v in self.k], "sd": round(self.sd, 4)}


class Table:
    """Counted, not taught: how often each token came by the cylinder and
    the mean the line foretold, in halves of an rpm (`MEANS`), over the
    captures taught on; `PRIOR` half turns of the cylinder's histogram
    mixed in. What the line knows, with the shape the steps really have."""
    name = "a table by the cylinder and the line's mean"
    MEANS = 16

    def __init__(self, each, line, sts=None, p=None):
        self.each, self.line, self.p = each, line, p
        if sts is not None:
            n = np.zeros((4, 2 * self.MEANS + 1, TOKENS))
            for s in sts:
                np.add.at(n, (s["cyl"], self._row(s), s["tok"]), 1.0)
            n += PRIOR * each.p[:, None]
            self.p = n / n.sum(2, keepdims=True)

    def _row(self, st):
        mean, _ = self.line.mean_sd(st)
        return (np.clip(np.round(mean / HALF), -self.MEANS, self.MEANS) + self.MEANS).astype(np.int64)

    def said(self, st):
        return np.log(self.p[st["cyl"], self._row(st), st["tok"]])

    def to_json(self):
        return {"shape": list(self.p.shape), "f2": base64.b64encode(np.log(self.p).astype("<f2").tobytes()).decode()}

    @classmethod
    def from_json(cls, each, line, kept):
        p = np.exp(np.frombuffer(base64.b64decode(kept["f2"]), dtype="<f2").astype(np.float64).reshape(kept["shape"]))
        return cls(each, line, p=p / p.sum(2, keepdims=True))


# --- L1: the likelihood ----------------------------------------------------------------------------

def likelihood(model, rivals, sts):
    """{capture: {"half_turns", name: nats a half turn}} and under "all",
    over the half turns asked with a whole context."""
    got = {}
    for st in sts:
        at, mine = said(model, st)
        row = got.setdefault(st["capture"], {"half_turns": 0, "the transformer": 0.0, **{r.name: 0.0 for r in rivals}})
        row["half_turns"] += len(at)
        row["the transformer"] += float(mine.sum())
        for r in rivals:
            row[r.name] += float(r.said(st)[at].sum())
    names = ["the transformer"] + [r.name for r in rivals]
    total = {"half_turns": sum(r["half_turns"] for r in got.values())}
    for name in names:
        total[name] = sum(r[name] for r in got.values())
    got["all"] = total
    return {c: {"half_turns": r["half_turns"], **{n: round(r[n] / max(r["half_turns"], 1), 4) for n in names}}
            for c, r in got.items()}


def gains(found, rival, voice=VOICE):
    """L1: ("gains" | "does not gain" | "too few captures", the captures on
    which the transformer's likelihood is the higher, those with a voice)."""
    voices = [c for c, r in found.items() if c != "all" and r["half_turns"] >= voice]
    higher = sum(found[c]["the transformer"] > found[c][rival] for c in voices)
    if len(voices) < 3:
        return "too few captures", higher, len(voices)
    need = math.ceil(2.0 / 3.0 * len(voices) - 1e-9)
    ok = higher >= need and found["all"]["the transformer"] > found["all"][rival]
    return ("gains" if ok else "does not gain"), higher, len(voices)


# --- L2: the draw ------------------------------------------------------------------------------------

def _advance(rpm, steps, hist):
    """The speeds after `steps`, and the levels, given each row's last
    `CONTEXT` speeds `hist` (rows, CONTEXT), which is moved on."""
    new = rpm + steps
    hist[:, :-1] = hist[:, 1:]
    hist[:, -1] = new
    lev = (np.clip(np.round(new - hist.mean(1)), -LEVEL, LEVEL) + LEVEL).astype(np.int64)
    return new, lev


def draw(model, st, at, n=DRAWN, draws=DRAWS, seed=1):
    """The model left to idle from each place of `at` in a stretch, shown
    the `CONTEXT` half turns before: (prompts x draws, n) speeds."""
    rng = np.random.default_rng(seed)
    at = np.repeat(np.asarray(at), draws)
    idx = at[:, None] - np.arange(CONTEXT, 0, -1)[None]
    tok, lev, hist = st["tok"][idx].copy(), st["lev"][idx].copy(), st["rpm"][idx].copy()
    cyl = st["cyl"][np.minimum(idx + 1, len(st["cyl"]) - 1)].copy()
    order = _order(st)
    whose = np.array([order[int(c)] for c in st["cyl"][at - 1]])        # the cylinder of the half turn drawn first
    cyl[:, -1] = whose
    rpm, out = st["rpm"][at - 1].copy(), np.empty((len(at), n))
    for k in range(n):
        p = np.exp(log_softmax(model(tok, (lev, cyl), last=True)))
        new = (p.cumsum(1) > rng.random((len(at), 1))).argmax(1)
        rpm, lv = _advance(rpm, (new - EDGE) * HALF, hist)
        out[:, k] = rpm
        tok, lev, cyl = np.roll(tok, -1, 1), np.roll(lev, -1, 1), np.roll(cyl, -1, 1)
        whose = np.array([order[int(c)] for c in whose])
        tok[:, -1], lev[:, -1], cyl[:, -1] = new, lv, whose
    return out


def _order(st):
    """{a cylinder: the one whose half turn follows it}, as the stretch has it."""
    return {int(a): int(b) for a, b in zip(st["cyl"][:4], st["cyl"][1:5])}


def draw_line(line, st, at, n=DRAWN, draws=DRAWS, seed=1):
    """The line left to idle the same way: its mean and a draw of a bell of
    the spread the prompt's own misses have."""
    rng = np.random.default_rng(seed)
    mean, sd = line.mean_sd(st)
    order = _order(st)
    at = np.repeat(np.asarray(at), draws)
    steps = st["step"][at[:, None] - np.arange(1, ORDERS + 1)[None]].copy()       # the newest first
    whose = np.array([order[int(c)] for c in st["cyl"][at - 1]])
    rpm, spread, out = st["rpm"][at - 1].copy(), sd[at - 1], np.empty((len(at), n))
    for k in range(n):
        new = steps @ line.k[:ORDERS] + line.k[ORDERS + whose] + spread * rng.standard_normal(len(at))
        rpm = rpm + new
        out[:, k] = rpm
        steps = np.concatenate([new[:, None], steps[:, :-1]], 1)
        whose = np.array([order[int(c)] for c in whose])
    return out


def draw_own(own, st, at, n=DRAWN, draws=DRAWS, seed=1):
    """The stop's own histogram drawn from, each half turn by itself."""
    rng = np.random.default_rng(seed)
    table = own.table(st)
    order = _order(st)
    at = np.repeat(np.asarray(at), draws)
    rpm, out = st["rpm"][at - 1].copy(), np.empty((len(at), n))
    whose = np.array([order[int(c)] for c in st["cyl"][at - 1]])
    last = {c: np.flatnonzero(st["cyl"] == c) for c in range(4)}
    for k in range(n):
        rows = np.array([last[int(c)][np.searchsorted(last[int(c)], a, "right") - 1] for c, a in zip(whose, at - 1)])
        p = table[rows]
        new = (p.cumsum(1) > rng.random((len(at), 1))).argmax(1)
        rpm = rpm + (new - EDGE) * HALF
        out[:, k] = rpm
        whose = np.array([order[int(c)] for c in whose])
    return out


def figures(rpm, first):
    """`idletwin.figures()` of one run of speeds whose first half turn is
    cylinder `first` (0..3) in the firing order."""
    firing = (1, 3, 4, 2)
    k = firing.index(first + 1)
    g = idletwin.figures([[(float(v), firing[(k + j) % 4]) for j, v in enumerate(rpm)]])
    return [g[name] for name in FIGURES]


def drawn(model, line, own, sts, n=DRAWN, draws=DRAWS, every=EVERY, seed=1, out=None):
    """{capture: {"prompts", who: {figure: [the car's mean, who's mean]}}}:
    the car's next `n` half turns behind each prompt, and each model's draw
    from it; "the minute before" is the car's own `n` before the prompt."""
    got = {}
    for st in sts:
        at = np.arange(max(CONTEXT, n), len(st["rpm"]) - n, every)
        if not len(at):
            continue
        row = got.setdefault(st["capture"], {"prompts": 0, "rows": {}})
        row["prompts"] += len(at)
        rep = np.repeat(at, draws)
        runs = {"the car": [st["rpm"][a:a + n] for a in at], "the minute before": [st["rpm"][a - n:a] for a in at],
                "the transformer": draw(model, st, at, n, draws, seed), line.name: draw_line(line, st, at, n, draws, seed),
                own.name: draw_own(own, st, at, n, draws, seed)}
        for who, rs in runs.items():
            for j, r in enumerate(rs):
                a = (at if who in ("the car", "the minute before") else rep)[j]
                first = int(st["cyl"][a - n] if who == "the minute before" else st["cyl"][a])
                row["rows"].setdefault(who, []).append(figures(r, first))
        if out is not None:
            print(f"  {st['capture']} stop {st['stop']}: {len(at)} prompts", file=out, flush=True)
    found = {}
    for c, row in got.items():
        found[c] = {"prompts": row["prompts"],
                    **{who: [round(float(v), 3) for v in np.mean(np.array(rs), 0)] for who, rs in row["rows"].items()}}
    return found


def draw_rules(found, rival):
    """L2 on `drawn()`'s answer: {"grade": (verdict, captures inside, with
    a voice), "falls": (verdict, ...)} -- the grade *is the car's* where
    the draw's IdleHealth is within a tenth of the car's on two thirds of
    the captures (three at least); the falls where the draw's falls over
    10 rpm are within a half of the car's and nearer them than the
    rival's draw's, on two thirds."""
    caps = list(found)
    h, f = FIGURES.index("health"), FIGURES.index("falls")
    need = math.ceil(2.0 / 3.0 * len(caps) - 1e-9)
    grade = sum(abs(found[c]["the transformer"][h] / found[c]["the car"][h] - 1) <= 0.10 for c in caps)
    falls = 0
    for c in caps:
        car, mine, other = found[c]["the car"][f], found[c]["the transformer"][f], found[c][rival][f]
        falls += car > 0 and abs(mine / car - 1) <= 0.5 and abs(mine - car) < abs(other - car)
    few = len(caps) < 3
    return {"grade": ("too few captures" if few else "the car's" if grade >= need else "not the car's", int(grade), len(caps)),
            "falls": ("too few captures" if few else "the car's" if falls >= need else "not the car's", int(falls), len(caps))}


# --- the text ------------------------------------------------------------------------------------------

def held_file(path):
    """One file in ten is left out of the text's teaching, by its name."""
    return hashlib.sha1(path.encode()).digest()[0] % 10 == 0


def corpus():
    """(taught, held): the repository's own .md and .py as bytes, each file
    behind a line of its name."""
    names = subprocess.run(["git", "-C", tables.ROOT, "ls-files", "*.md", "*.py"], capture_output=True, text=True, check=True)
    taught, held = [], []
    for name in sorted(names.stdout.split()):
        if name.startswith("docs/audit/"):
            continue
        with open(os.path.join(tables.ROOT, name), "rb") as fh:
            (held if held_file(name) else taught).append(b"\n=== " + name.encode() + b" ===\n" + fh.read())
    return b"".join(taught), b"".join(held)


class Counted:
    """How often a character followed the `order` before it, each order
    leaning on the shorter one where it has seen little (Witten and
    Bell's way): the rival every language model has to beat first."""

    def __init__(self, text, order):
        self.order, self.name = order, f"counted, the {order} before"
        self.n = [{} for _ in range(order + 1)]
        for k in range(order + 1):
            table = self.n[k]
            for i in range(k, len(text)):
                ctx = text[i - k:i]
                row = table.get(ctx)
                if row is None:
                    row = table[ctx] = {}
                row[text[i]] = row.get(text[i], 0) + 1

    def bits(self, text):
        """Bits a character over `text`."""
        total = 0.0
        for i in range(len(text)):
            p = 1.0 / 256
            for k in range(min(self.order, i) + 1):
                row = self.n[k].get(text[i - k:i])
                if row:
                    seen, kinds = sum(row.values()), len(row)
                    p = (row.get(text[i], 0) + kinds * p) / (seen + kinds)
            total -= math.log2(p)
        return total / max(len(text), 1)


def text_bits(model, text, batch=64):
    """Bits a character of `text` by the model, each character asked with
    all the context there is up to the model's."""
    data = np.frombuffer(text, dtype=np.uint8).astype(np.int64)
    T = model.context
    total, n = 0.0, 0
    starts = list(range(0, len(data) - 1, T))
    for a in range(0, len(starts), batch):
        rows = [data[s:s + T + 1] for s in starts[a:a + batch]]
        whole = [r for r in rows if len(r) == T + 1]
        for group in ([np.stack(whole)] if whole else []) + [r[None] for r in rows if len(r) != T + 1 and len(r) > 1]:
            lp = log_softmax(model(group[:, :-1]))
            total -= float(np.take_along_axis(lp, group[:, 1:, None], 2).sum())
            n += group[:, 1:].size
    return total / max(n, 1) / math.log(2)


def say(model, begin, n=300, seed=1, warmth=0.8):
    """The text's model going on from `begin`, a draw a character."""
    rng = np.random.default_rng(seed)
    data = list(begin.encode())
    for _ in range(n):
        ctx = np.array(data[-model.context:], dtype=np.int64)[None]
        lp = log_softmax(model(ctx, last=True)[0] / warmth)
        data.append(int((np.exp(lp).cumsum() > rng.random()).argmax()))
    return bytes(data).decode("utf-8", "replace")


# --- the score ---------------------------------------------------------------------------------------------

def rivals_of(kept):
    each = Each([])
    each.p = np.array(kept["rivals"]["each"])
    line = Line(k=kept["rivals"]["line"]["k"], sd=kept["rivals"]["line"]["sd"])
    return each, Own(each), line, Table.from_json(each, line, kept["rivals"]["table"])


def score(captures=DEVELOPED, tables_dir=None, draws=DRAWS, out=sys.stdout, kept=None, model=None):
    """L1 and L2 of the kept model on `captures`."""
    if kept is None:
        with open(KEPT, encoding="utf-8") as fh:
            kept = json.load(fh)
    model = model or Gpt.from_json(kept["net"])
    each, own, line, table = rivals_of(kept)
    sts = of(captures, tables_dir)
    like = likelihood(model, (each, own, line, table), sts)
    names = ["the transformer", each.name, own.name, line.name, table.name]
    print("L1, the likelihood of the half turn that came, nats a half turn (higher is better; each asked with a whole context)",
          file=out)
    print(f"{'':10s}{'half turns':>12s}" + "".join(f"{n[:30]:>32s}" for n in names), file=out)
    for c, row in like.items():
        print(f"{str(c):>10s}{row['half_turns']:>12,d}" + "".join(f"{row[n]:>32.4f}" for n in names), file=out)
    rules = {r.name: gains(like, r.name) for r in (each, own, line, table)}
    for name, (verdict, higher, voices) in rules.items():
        print(f"  the transformer against {name}: {verdict}, the higher on {higher} of {voices}", file=out)
    print(f"\nL2, the draw: every {EVERY} half turns the {CONTEXT} before shown and {DRAWN} drawn, {draws} times; the mean over a "
          f"capture's prompts of IdleHealth, the steps' scatter (rpm), the falls over 10 rpm and the weak strokes a thousand, "
          f"the slow swing (rpm)", file=out)
    found = drawn(model, line, own, sts, draws=draws, out=None)
    who = ["the car", "the minute before", "the transformer", line.name, own.name]
    for c, row in found.items():
        print(f"  {c}: {row['prompts']} prompts", file=out)
        for w in who:
            print(f"    {w[:52]:54s}" + "".join(f"{v:>10.2f}" for v in row[w]), file=out)
    l2 = draw_rules(found, line.name)
    print(f"  the grade: {l2['grade'][0]} ({l2['grade'][1]} of {l2['grade'][2]}); the falls: {l2['falls'][0]} "
          f"({l2['falls'][1]} of {l2['falls'][2]})", file=out)
    return {"captures": [c for c in like if c != "all"], "likelihood": like, "L1": rules, "drawn": found, "figures": list(FIGURES),
            "L2": l2}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="part", required=True)
    p = sub.add_parser("idle")
    p.add_argument("what", nargs="?", default="score", choices=("score", "draw"))
    p.add_argument("captures", nargs="*", type=int)
    p.add_argument("--at", type=int, default=3200, help="draw: the half turn of the capture's first stretch to go on from")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--write", action="store_true", help="score: keep it in lab/idle-lm.json as the developed captures' score")
    p.add_argument("--tables")
    p = sub.add_parser("text")
    p.add_argument("--say", help="go on from these words (the text's weights, where teach.py left them: LAB_TABLES)")
    p.add_argument("--seed", type=int, default=1, help="another seed, another going on from the same words")
    p.add_argument("--warmth", type=float, default=0.8, help="low keeps to the likeliest letters, 1 draws as taught, over it wanders")
    p.add_argument("--length", type=int, default=300, help="characters to go on for")
    a = ap.parse_args(argv)
    with open(KEPT, encoding="utf-8") as fh:
        kept = json.load(fh)
    if a.part == "text":
        if a.warmth <= 0:
            raise SystemExit("--warmth is over nought: 0.2 is already close to the likeliest letter each time")
        for name, bits in kept.get("text", {"bits": {}})["bits"].items():
            print(f"  {name:34s}{bits:6.3f} bits a character")
        if a.say:
            if hasattr(sys.stdout, "reconfigure"):          # a Windows console has not every letter it may draw
                sys.stdout.reconfigure(errors="replace")
            path = os.path.join(tables.directory(None), "text-lm.json")
            if not os.path.isfile(path):
                raise SystemExit(f"the text's weights are not kept in the repository: `teach.py --lm text` leaves them at {path}")
            print(say(Gpt.kept(path), a.say, a.length, a.seed, a.warmth))
        return 0
    if a.what == "draw":
        model = Gpt.from_json(kept["net"])
        st = of(a.captures or DEVELOPED[-1:], a.tables)[0]
        got = draw(model, st, [a.at], 64, 1, a.seed)[0]
        print(f"{st['capture']}, from its half turn {a.at}: the car's next 64 speeds, then the model's")
        print(" ".join(f"{v:.0f}" for v in st["rpm"][a.at:a.at + 64]))
        print(" ".join(f"{v:.0f}" for v in got))
        return 0
    found = score(a.captures or DEVELOPED, a.tables, kept=kept)
    if a.write:
        if a.captures:
            raise SystemExit("--write keeps the score of the captures developed on: `lm.py idle score --write`")
        kept["developed"] = found
        write(kept)
    return 0


def write(kept, path=KEPT):
    text = json.dumps({k: ("@net@" if k == "net" else v) for k, v in kept.items()}, indent=1)
    text = text.replace('"@net@"', json.dumps(kept["net"], separators=(",", ":")))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print(f"kept: {os.path.relpath(path)}, {os.path.getsize(path):,} bytes")


if __name__ == "__main__":
    sys.exit(main())
