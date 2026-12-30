#!/usr/bin/env python3
"""The teaching of `engine.py`'s model: PyTorch's.

`net.py` found the error's slope by every weight by hand. Here the same is
done by PyTorch (`loss.backward()`), through every one of a window's
hundreds of calls of the cell in a row: the miss at the last pass depends
on every weight through every call before it. Nothing else is new -- the
weights start random, a step is taken against the slope (Adam), thousands
of times.

**Two ways to teach a model that is fed its own answers**, and the first is
the lesson:

* *one pass ahead*: at every pass the cell is shown the measured speed and
  asked for the next. It learns "as before, nearly" -- right to 0.4 %, and
  of no use let go, for it was never shown what its own mistakes look like.
* *running free* (the kept one): after `SHOWN` passes the cell gets its own
  speed back, as it will be used, and the miss counted is the one that has
  added up by then. First on windows of 3 s, then of 10 s (`STAGES`).

**The windows are drawn by how lively they are** (`drawn()`): two thirds
of the passes are a calm standing idle, where there is little to learn.

    python lab/teach.py [--write] [--seed N] [--tables DIR]     # a quarter of an hour of four processors
    python lab/teach.py --one-pass                               # the first way, for its row in the score: never kept

The model is handed to `engine.py` as plain numbers (`export()`), and
checked there: the same windows through `numpy`'s arithmetic have to give
what PyTorch's gave."""
import argparse
import json
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import airnet  # noqa: E402
import burn  # noqa: E402
import crank  # noqa: E402
import engine  # noqa: E402
import gru  # noqa: E402
import lm  # noqa: E402
import tables  # noqa: E402
import net as netlib  # noqa: E402

#: (passes in a window, the stride, times through the windows, windows a
#: step, the step's length): the short windows first.
STAGES = ((300, 150, 12, 64, 3e-3), (1000, 500, 8, 32, 1e-3))
#: Passes of each window in which the cell is shown the measured speed.
SHOWN = 50
#: The answers' size while the weights are small: the air's addition to step
#: 2's logarithm, the speed's step a pass. Folded into the weights kept.
AIR_STEP, SPEED_STEP = 0.3, 0.1


class Still(torch.nn.Module):
    """Step 2's network, as PyTorch runs it: fixed, not taught again."""

    def __init__(self, air):
        super().__init__()
        f = lambda v: torch.tensor(np.asarray(v, dtype=np.float32))     # noqa: E731
        n = air.net
        self.W0, self.b0, self.W1, self.b1 = f(n.W[0]), f(n.b[0]), f(n.W[1]), f(n.b[1])
        self.xm, self.xs, self.ym, self.ys = f(n.x_mean), f(n.x_spread), f(n.y_mean), f(n.y_spread)
        self.low, self.high = f(air.low), f(air.high)

    def forward(self, plate, rpm, intake):
        x = torch.stack([plate, rpm, intake], 1)
        x = (torch.minimum(torch.maximum(x, self.low), self.high) - self.xm) / self.xs
        return (torch.tanh(x @ self.W0.T + self.b0) @ self.W1.T + self.b1)[:, 0] * self.ys[0] + self.ym[0]


class Module(torch.nn.Module):
    """`engine.Engine`, as PyTorch runs and teaches it."""

    def __init__(self, inputs, scales, air, width=engine.WIDTH):
        super().__init__()
        self.cell = torch.nn.GRUCell(2 + inputs, width)
        self.head = torch.nn.Linear(width, 2)
        torch.nn.init.zeros_(self.head.weight)
        torch.nn.init.zeros_(self.head.bias)
        self.ym, self.ys = (torch.tensor(np.asarray(v, dtype=np.float32)) for v in scales[4:6])
        self.still = Still(air)

    def run(self, y, x, closed, steady, free_from):
        """`engine.Engine.run()`: `x` scaled already."""
        h = torch.zeros(len(y), self.cell.hidden_size)
        speed, out = y[:, 0, 1], []
        for t in range(x.shape[1]):
            still = self.still(steady[:, t, 0], torch.exp(speed), steady[:, t, 1])
            h = self.cell(torch.cat([((speed - self.ym[1]) / self.ys[1])[:, None],
                                     ((still - self.ym[0]) / self.ys[0])[:, None], x[:, t]], 1), h)
            o = self.head(h)
            nxt = speed + SPEED_STEP * o[:, 1]
            out.append(torch.stack([still + AIR_STEP * o[:, 0], nxt], 1))
            speed = y[:, t + 1, 1] if t + 1 < free_from else torch.where(closed[:, t + 1], y[:, t + 1, 1], nxt)
        return torch.stack(out, 1)


def tensors(w, scales):
    x_mean, x_spread, low, high = scales[:4]
    f = lambda v: torch.tensor(np.asarray(v, dtype=np.float32))         # noqa: E731
    return (f(w["y"]), f((np.clip(w["x"], low, high) - x_mean) / x_spread), torch.tensor(w["closed"]), f(w["steady"]),
            torch.tensor(w["asked"]))


def drawn(w):
    """How often each window is drawn: a calm standing idle once, a window
    in a gear, off the idle or with the plate moving up to four times."""
    busy = w["closed"].mean(1) + (np.exp(w["y"][:, :, 1]) > engine.CALM_RPM).mean(1) + (w["steady"][:, :, 0].std(1) > 0.3)
    return torch.tensor(1.0 + 3.0 * np.minimum(busy, 1.0))


def missed(got, y, asked):
    """The mean square of the miss in per cent: the air's, the speed's."""
    m = asked[:, 1:].float()
    return ((((got - y[:, 1:]) * 100.0) ** 2) * m).sum(dim=(0, 1)) / m.sum(dim=(0, 1)).clamp(min=1)


def teach(module, w, scales, times, batch, rate, shown=SHOWN, out=sys.stdout):
    y, x, closed, steady, asked = tensors(w, scales)
    often = drawn(w)
    steps = times * ((len(y) + batch - 1) // batch)
    adam = torch.optim.Adam(module.parameters(), lr=rate)
    slower = torch.optim.lr_scheduler.CosineAnnealingLR(adam, steps, eta_min=rate / 20)
    began = time.time()
    for k in range(times):
        order = torch.multinomial(often, len(y), replacement=True)
        total, n = torch.zeros(2), 0
        for i in range(0, len(y), batch):
            j = order[i:i + batch]
            miss = missed(module.run(y[j], x[j], closed[j], steady[j], shown), y[j], asked[j])
            adam.zero_grad()
            miss.sum().backward()
            torch.nn.utils.clip_grad_norm_(module.parameters(), 1.0)
            adam.step()
            slower.step()
            total += miss.detach()
            n += 1
        print(f"    through {k + 1} of {times}: the miss, rms %: the air {(total[0] / n) ** 0.5:.2f}, the speed "
              f"{(total[1] / n) ** 0.5:.2f}   {time.time() - began:.0f} s", file=out, flush=True)
    return module


def export(module, scales, air):
    """The taught module as `engine.Engine`, the answers' sizes folded in."""
    g = lambda p: p.detach().numpy().astype(np.float64)                 # noqa: E731
    cell = gru.Cell(g(module.cell.weight_ih), g(module.cell.weight_hh), g(module.cell.bias_ih), g(module.cell.bias_hh))
    size = np.array([AIR_STEP, SPEED_STEP])
    return engine.Engine(cell, g(module.head.weight) * size[:, None], g(module.head.bias) * size, *scales, air)


def learn(tables_dir=None, seed=1, one_pass=False, out=sys.stdout):
    """(the model as `engine.Engine`, the columns learnt from, the scales)."""
    torch.manual_seed(seed)
    torch.set_num_threads(THREADS)
    air = airnet.Air.kept()
    cols = engine.of(engine.learnt_from(), tables_dir)
    scales = engine.scales_of(cols)
    module = Module(len(engine.ORDERS) + len(engine.GIVEN), scales, air)
    print(f"{sum(len(c['y']) for c in cols):,} passes in {len(cols)} series of captures "
          f"{', '.join(map(str, engine.learnt_from()))}; {sum(p.numel() for p in module.parameters()):,} weights", file=out)
    for length, stride, times, batch, rate in STAGES[:1] if one_pass else STAGES:
        w = engine.windows(cols, length, stride)
        print(f"  {len(w['y']):,} windows of {length * engine.PASS_S:g} s, "
              + ("the measured speed shown throughout" if one_pass else f"free after {SHOWN * engine.PASS_S:g} s"), file=out)
        teach(module, w, scales, times, batch, rate, shown=10 ** 9 if one_pass else SHOWN, out=out)
    model = export(module, scales, air)
    w = engine.windows(cols[:3], 400, 4000)                             # the handing over, checked
    theirs = module.run(*tensors(w, scales)[:4], SHOWN).detach().numpy()
    off = float(np.abs(model.run(w, SHOWN) - theirs).max()) * 100.0
    print(f"  handed to numpy: the same {len(w['y'])} windows differ by {off:.3f} % at most", file=out)
    if off > 0.5:
        raise SystemExit("the model as numpy runs it is not the one PyTorch taught")
    return model, cols, scales


# --- the two other ways of teaching step 3's cell (lab/causes.py) ---------------------------------------------------

#: As `STAGES`, from the kept cell's weights and not from chance ones.
ALSO_STAGES = ((300, 200, 6, 64, 1e-3), (1000, 700, 4, 32, 4e-4))


def loaded(model):
    """A kept `engine.Engine` as a `Module` to teach on: `export()` undone."""
    scales = (model.x_mean, model.x_spread, model.low, model.high, model.y_mean, model.y_spread)
    module = Module(len(engine.ORDERS) + len(engine.GIVEN), scales, model.steady)
    size = np.array([AIR_STEP, SPEED_STEP])
    f = lambda v: torch.tensor(np.asarray(v, dtype=np.float32))         # noqa: E731
    with torch.no_grad():
        c = model.cell
        for p, v in ((module.cell.weight_ih, c.Wx), (module.cell.weight_hh, c.Wh), (module.cell.bias_ih, c.bx), (module.cell.bias_hh, c.bh),
                     (module.head.weight, model.W / size[:, None]), (module.head.bias, model.b / size)):
            p.copy_(f(v).reshape(p.shape))
    return module, scales


def also(way, tables_dir=None, seed=1, out=sys.stdout):
    """The kept cell taught on, by one of `causes.WAYS`; `engine.Engine`."""
    import causes
    torch.manual_seed(seed)
    torch.set_num_threads(THREADS)
    rng = np.random.default_rng(seed)
    kept = engine.Engine.kept()
    module, scales = loaded(kept)
    cols = engine.of(engine.learnt_from(), tables_dir)
    more = engine.of(causes.ORDERED, tables_dir) if way == "orders" else []
    law = crank.Crank.kept() if way == "law" else None
    for length, stride, times, batch, rate in ALSO_STAGES:
        w = engine.windows(cols + more, length, stride)
        if law is not None:                             # every window as recorded, and once more with an order nobody answered
            again, good = causes.simulated(w, law, rng, SHOWN)
            print(f"  an order nobody answered in {int(good.sum()):,} of {len(good):,} windows", file=out, flush=True)
            w = {k: np.concatenate([w[k], again[k][good]]) for k in w}
        print(f"  {len(w['y']):,} windows of {length * engine.PASS_S:g} s", file=out, flush=True)
        teach(module, w, scales, times, batch, rate, out=out)
    model = export(module, scales, kept.steady)
    w = engine.windows(cols[:3], 400, 4000)
    theirs = module.run(*tensors(w, scales)[:4], SHOWN).detach().numpy()
    if np.abs(model.run(w, SHOWN) - theirs).max() * 100.0 > 0.5:
        raise SystemExit("the model as numpy runs it is not the one PyTorch taught")
    return model


def also_main(args):
    import causes
    model = also(args.also, args.tables, args.seed)
    if args.write:
        path = causes.WAYS[args.also]
        learnt = engine.learnt_from() + (list(causes.ORDERED) if args.also == "orders" else [])
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"what": f"step 3's cell taught on, the way \"{args.also}\" of lab/causes.py", "learnt_from": learnt, "seed": args.seed,
                       "engine": model.to_json()}, fh, indent=1)
            fh.write("\n")
        print(f"kept: {path}, {os.path.getsize(path):,} bytes")
    return 0


# --- step 4: the crank's law written, the burn learnt -------------------------------------------------------------

#: Step 4's teaching: (passes in a window, the stride, times through, windows a step, the step's length).
#: The processor's threads PyTorch may take: all of them, or `LAB_THREADS`.
THREADS = int(os.environ.get("LAB_THREADS") or os.cpu_count() or 1)
CRANK_STAGES = ((300, 100, 10, 32, 1e-2), (600, 200, 8, 16, 3e-3))


class CrankModule(torch.nn.Module):
    """`crank.Crank`, as PyTorch runs and teaches it: the same law, the
    network of `crank.SIZES` its only weights."""

    def __init__(self, q, air, x_mean, x_spread, seed=1, most=None):
        super().__init__()
        torch.manual_seed(seed)
        self.q, self.most = q, crank.WORK_MOST if most is None else most
        self.hidden = torch.nn.Linear(crank.SIZES[0], crank.SIZES[1])
        self.out = torch.nn.Linear(crank.SIZES[1], crank.SIZES[2])
        torch.nn.init.zeros_(self.out.weight)           # it starts as the twin
        torch.nn.init.zeros_(self.out.bias)
        self.xm, self.xs = (torch.tensor(np.asarray(v, dtype=np.float32)) for v in (x_mean, x_spread))
        self.low, self.high = (500.0, -20.0), (7000.0, 120.0)           # what it is shown: set before it is taught
        self.still = Still(air)

    @staticmethod
    def away(rpm, coolant):
        """`crank.away()`: the twin stands inside its own range."""
        fast = torch.clamp((rpm - crank.IDLE_TOP) / crank.AWAY_RPM, 0.0, 1.0)
        cold = torch.clamp((crank.WARM_FROM - coolant) / crank.AWAY_COOL, 0.0, 1.0)
        return fast + cold - fast * cold

    def burn(self, rpm0, coolant0):
        """(the work a mg, the loss, how far outside the twin's range the pass itself is)."""
        rpm, coolant = torch.clamp(rpm0, self.low[0], self.high[0]), torch.clamp(coolant0, self.low[1], self.high[1])
        z = (torch.stack([torch.log(rpm), coolant], 1) - self.xm) / self.xs
        o = self.out(torch.tanh(self.hidden(z)))
        g = self.away(rpm, coolant)
        return self.q["work"] * torch.exp(self.most * torch.tanh(o[:, 0]) * g), crank.LOSS_J * o[:, 1] * g, self.away(rpm0, coolant0)

    def step(self, rpm, p, flow, spark, cut, coolant, load=0.0):
        q = self.q
        m = torch.clamp(q["mg_kpa"] * (p - q["p_res"]), min=1.0)
        a, loss, out = self.burn(rpm, coolant)
        late = torch.clamp(q["adv0"] - spark, min=0.0)
        bend = torch.clamp(1.0 - q["bend"] * torch.clamp(spark - q["bend0"], min=0.0) ** 2, min=0.0)
        turn = torch.exp(-0.5 * q["cs"] * late * late) * (1.0 - (1.0 - out) * (1.0 - bend))        # `crank.share()`
        burn = a * torch.clamp(m - q["m0"], min=0.0) * turn * (cut < 0.5)
        gained = (q["still"] + q["by_p"] * p + burn - loss - load
                  - math.pi * (q["fric"] + q["fric_slope"] * (rpm - q["fric_rpm"])))
        w = rpm * math.pi / 30.0
        p = p + crank.PASS_S * (flow * 1e3 - w / math.pi * m) * q["kpa_mg"]
        w = w + crank.PASS_S * gained / (math.pi * q["J"])
        return torch.clamp(w * 30.0 / math.pi, crank.RPM_LOW, crank.RPM_HIGH), torch.clamp(p, crank.P_LOW, crank.P_HIGH)

    def run(self, y, x, closed, steady, free_from, find_load=True):
        """`crank.Crank.run()`: `x` raw."""
        q = self.q
        rpm = torch.exp(y[:, 0, 1])
        p = torch.clamp(torch.exp(y[:, 0, 0]) * 1e3 * 30.0 / rpm / q["mg_kpa"] + q["p_res"], crank.P_LOW, crank.P_HIGH)
        out, load, lacks, shown = [], torch.zeros(len(y)), torch.zeros(len(y)), torch.zeros(len(y))
        for t in range(x.shape[1]):
            still = self.still(steady[:, t, 0], rpm, steady[:, t, 1])
            nxt, p = self.step(rpm, p, torch.exp(still), x[:, t, crank.SPARK], x[:, t, crank.CUT], x[:, t, crank.COOLANT], load)
            out.append(torch.stack([still, torch.log(nxt)], 1))
            given = torch.exp(y[:, t + 1, 1])
            if t + 1 < free_from:                       # the load nobody told it of, found in what it is shown
                own = ~closed[:, t] & ~closed[:, t + 1]
                lacks, shown = lacks + torch.where(own, nxt - given, torch.zeros(())), shown + own
                if find_load and t + 2 == free_from:
                    found = lacks / torch.clamp(shown, min=1) * math.pi / 30.0 / crank.PASS_S * math.pi * q["J"]
                    load = torch.where(shown >= crank.LOAD_SHOWN, torch.clamp(found, -crank.LOAD_MOST, crank.LOAD_MOST), torch.zeros(()))
                rpm = given
            else:
                rpm = torch.where(closed[:, t + 1], given, nxt)
        return torch.stack(out, 1)

    def export(self, air):
        g = lambda v: v.detach().numpy().astype(np.float64)             # noqa: E731
        n = netlib.Net(crank.SIZES)
        n.W, n.b = [g(self.hidden.weight), g(self.out.weight)], [g(self.hidden.bias), g(self.out.bias)]
        n.x_mean, n.x_spread = g(self.xm), g(self.xs)
        return crank.Crank(self.q, crank.Burn(n, self.q["work"], self.most), air, self.low, self.high)


def crank_tensors(w):
    f = lambda v: torch.tensor(np.asarray(v, dtype=np.float32))         # noqa: E731
    return f(w["y"]), f(w["x"]), torch.tensor(w["closed"]), f(w["steady"]), torch.tensor(w["asked"])


def teach_crank(module, w, times, batch, rate, shown=SHOWN, out=sys.stdout):
    y, x, closed, steady, asked = crank_tensors(w)
    often = drawn(w)
    steps = times * ((len(y) + batch - 1) // batch)
    adam = torch.optim.Adam(module.parameters(), lr=rate)
    slower = torch.optim.lr_scheduler.CosineAnnealingLR(adam, steps, eta_min=rate / 20)
    began = time.time()
    for k in range(times):
        order = torch.multinomial(often, len(y), replacement=True)
        total, n = 0.0, 0
        for i in range(0, len(y), batch):
            j = order[i:i + batch]
            # no load found for it while it is taught: what the law lacks is the network's to learn
            got = module.run(y[j], x[j], closed[j], steady[j], shown, find_load=False)
            miss = missed(got, y[j], asked[j])[1]
            adam.zero_grad()
            gently(got, y[j], asked[j]).backward()
            torch.nn.utils.clip_grad_norm_(module.parameters(), 1.0)
            adam.step()
            slower.step()
            total += float(miss.detach())
            n += 1
        print(f"    through {k + 1} of {times}: the speed's miss, rms %: {(total / n) ** 0.5:.2f}   {time.time() - began:.0f} s",
              file=out, flush=True)
    return module


def gently(got, y, asked, at=10.0):
    """The speed's miss as the crank's network is taught on it: its square
    while small, in proportion past `at` per cent -- a clutch nobody told
    of is a miss of a half, and squared it would be all there is to learn."""
    m = asked[:, 1:, 1].float()
    e = (got[:, :, 1] - y[:, 1:, 1]) * 100.0 / at
    return ((torch.sqrt(1.0 + e * e) - 1.0) * m).sum() / m.sum().clamp(min=1)


#: The network is asked up to the engine speed this many of its passes are over.
SHOWN_OVER = 500
#: A window with the engine under this, rpm, holds a start: the manifold is
#: full then, which the law's first pass does not know. Not taught on.
A_START = 600.0


def teaches(w):
    """The windows of `w` the network can learn from: some pass of the
    engine's own speed outside the twin's range (`crank.away()`), and no
    start."""
    rpm, asked = np.exp(w["y"][:, 1:, 1]), w["asked"][:, 1:, 1]
    out = crank.away(rpm, w["x"][:, :, crank.COOLANT]) > 0
    keep = (asked & out).any(1) & ~(asked & (rpm < A_START)).any(1)
    return {k: v[keep] for k, v in w.items()}


def learn_crank(tables_dir=None, seed=1, stages=CRANK_STAGES, out=sys.stdout, most=None):
    """(the model as `crank.Crank`, the columns learnt from)."""
    torch.set_num_threads(THREADS)
    air = airnet.Air.kept()
    cols = crank.of(engine.learnt_from(), tables_dir)
    # what the network is shown: the speed and the coolant of the passes whose speed is the engine's own
    own = np.concatenate([np.column_stack([c["y"][1:, 1], c["x"][:, crank.COOLANT]])[c["asked"][1:, 1]] for c in cols])
    low, high = np.percentile(own, 0.5, axis=0), np.percentile(own, 99.5, axis=0)
    high[0] = np.sort(own[:, 0])[-SHOWN_OVER]           # off the idle the passes are few: up to where 5 s of them are over
    module = CrankModule(crank.written(), air, own.mean(0), own.std(0), seed, most)
    module.low, module.high = (math.exp(low[0]), float(low[1])), (math.exp(high[0]), float(high[1]))
    print(f"{len(own):,} passes with the speed the engine's own, in {len(cols)} series of captures "
          f"{', '.join(map(str, engine.learnt_from()))}; {sum(p.numel() for p in module.parameters() if p.requires_grad):,} weights",
          file=out)
    off = crank.away(np.exp(own[:, 0]), own[:, 1])
    print(f"  outside the twin's own range, where the network is asked: {int((off > 0).sum()):,} of them, "
          f"{int((np.exp(own[:, 0]) > crank.IDLE_TOP + crank.AWAY_RPM).sum()) * engine.PASS_S:.0f} s over "
          f"{crank.IDLE_TOP + crank.AWAY_RPM:,.0f} rpm and {int((own[:, 1] < crank.WARM_FROM).sum()) * engine.PASS_S:.0f} s colder "
          f"than {crank.WARM_FROM:g} degC", file=out)
    for length, stride, times, batch, rate in stages:
        every = engine.windows(cols, length, stride)
        w = teaches(every)
        print(f"  {len(w['y']):,} of {len(every['y']):,} windows of {length * engine.PASS_S:g} s hold a pass outside the twin's "
              f"range and no start; free after {SHOWN * engine.PASS_S:g} s", file=out)
        teach_crank(module, w, times, batch, rate, out=out)
    model = module.export(air)
    w = engine.windows(cols[:3], 400, 4000)                             # the handing over, checked
    with torch.no_grad():
        theirs = module.run(*crank_tensors(w)[:4], SHOWN).numpy()
    off = float(np.abs(model.run(w, SHOWN) - theirs).max()) * 100.0
    print(f"  handed to numpy: the same {len(w['y'])} windows differ by {off:.3f} % at most", file=out)
    if off > 0.5:
        raise SystemExit("the model as numpy runs it is not the one PyTorch taught")
    return model, cols


def crank_main(args):
    began = time.time()
    model, cols = learn_crank(args.tables, args.seed, most=args.work_most)
    held = crank.of(engine.TEST, args.tables)
    w = engine.windows(held, engine.WARM + engine.FREE, engine.FREE)
    rivals = [engine.Nothing(), engine.Steady(model.air), engine.Engine.kept(), crank.Crank.twin(model.air, model.q), model]
    scores = {m.name: engine.judge(m, w) for m in rivals}
    engine.table(scores)
    engine.table(scores, ac=True)
    crank.learnt(model)
    found = crank.nudges(model, args.tables, cols=held)
    touched = crank.touch(rivals[2:], cols=held)
    print(f"{time.time() - began:.0f} s")
    if args.write:
        kept = {"what": "docs/proposals.md F15, step 4: the crank's law written, the burn learnt",
                "learnt_from": engine.learnt_from(), "tested_on": list(engine.TEST), "seed": args.seed,
                "weights": model.weights(), "runs": int(len(w["y"])),
                "score": {name: engine.as_rows(s) for name, s in scores.items()}, "nudge": found, "touch": touched,
                "crank": model.to_json()}
        with open(crank.KEPT, "w", encoding="utf-8") as fh:
            json.dump(kept, fh, indent=1)
            fh.write("\n")
        print(f"kept: {crank.KEPT}, {os.path.getsize(crank.KEPT):,} bytes")
    return 0


# ---- step 5: the burn's scatter by its conditions (lab/burn.py) -------------
#: Steps of Adam over all the rows at once, the first rate (a twentieth at
#: the end), and what a weight's size costs (the answers stay smooth).
BURN_STEPS, BURN_RATE, BURN_DECAY = 800, 0.02, 3e-4


class BurnModule(torch.nn.Module):
    """`burn.Burn`'s network: three answers (the logs of the spread, of the
    weak strokes' chance and of the falls'), **each on a level of its own
    for every five minutes of a stop and for every cylinder of a stop**
    (`block`, `own`), which are learnt beside the network and not kept: a
    day's own level is nothing the network is to explain. `slow`: the
    first network, with no such levels and the day's conditions among its
    inputs."""

    def __init__(self, xm, xs, level, blocks=0, stretches=0):
        super().__init__()
        n_in, hidden, n_out = len(xm), burn.SIZES[1], burn.SIZES[2]
        self.hidden, self.out = torch.nn.Linear(n_in, hidden), torch.nn.Linear(hidden, n_out)
        self.register_buffer("xm", xm)
        self.register_buffer("xs", xs)
        self.block = torch.nn.Parameter(torch.zeros(blocks, n_out)) if blocks else None
        self.own = torch.nn.Parameter(torch.zeros(stretches * 4, n_out)) if blocks else None
        with torch.no_grad():                       # it begins as the level: no condition known
            self.out.weight.mul_(0.1)
            self.out.bias.copy_(torch.tensor(level))

    def forward(self, x, block=None, own=None):
        o = self.out(torch.tanh(self.hidden((x - self.xm) / self.xs)))
        return o if self.block is None else o + self.block[block] + self.own[own]

    def export(self):
        g = lambda v: v.detach().numpy().astype(np.float64)             # noqa: E731
        n = netlib.Net((len(self.xm),) + tuple(burn.SIZES[1:]))
        n.W, n.b = [g(self.hidden.weight), g(self.out.weight)], [g(self.hidden.bias), g(self.out.bias)]
        n.x_mean, n.x_spread = g(self.xm), g(self.xs)
        return burn.Burn(n)


def teach_burn(f, rows, seed=1, steps=BURN_STEPS, slow=False):
    """`burn.Burn` taught on `rows` of `burn.features()`: every half turn's
    own likelihood -- how far off its forecast it came for the spread said,
    whether it was weak and whether it fell for the chances said."""
    torch.manual_seed(seed)
    t = lambda v: torch.tensor(np.asarray(v, dtype=np.float32))         # noqa: E731
    x = t(np.hstack([f["x"][rows], f["slow"][rows]]) if slow else f["x"][rows])
    off, weak, fall = t(f["off"][rows]), t(f["weak"][rows]), t(f["fall"][rows])
    level = [math.log(float(off.std())), math.log(float(weak.mean())), math.log(float(fall.mean()))]
    if slow:
        module, where = BurnModule(x.mean(0), x.std(0) + 1e-6, level), ()
    else:
        block = np.unique(f["block"][rows], return_inverse=True)[1]
        own = np.unique(f["stretch"][rows] * 4 + f["cyl"][rows] - 1, return_inverse=True)[1]
        module = BurnModule(x.mean(0), x.std(0) + 1e-6, level, int(block.max()) + 1, int(own.max()) // 4 + 1)
        where = (torch.tensor(block), torch.tensor(own))
    weights = [p for n, p in module.named_parameters() if n.endswith("weight")]
    rest = [p for n, p in module.named_parameters() if not n.endswith("weight")]
    adam = torch.optim.AdamW([{"params": weights, "weight_decay": BURN_DECAY}, {"params": rest, "weight_decay": 0.0}],
                             lr=BURN_RATE)
    slower = torch.optim.lr_scheduler.CosineAnnealingLR(adam, steps, eta_min=BURN_RATE / 20)
    two = torch.nn.functional.binary_cross_entropy
    for _ in range(steps):
        o = module(x, *where)
        p, q = torch.exp(o[:, 1]).clamp(max=0.5), torch.exp(o[:, 2]).clamp(max=0.5)
        loss = (o[:, 0] + 0.5 * (off * torch.exp(-o[:, 0])) ** 2).mean() + two(p, weak) + two(q, fall)
        adam.zero_grad()
        loss.backward()
        adam.step()
        slower.step()
    return module.export()


def burn_first(f, captures, seed, out=sys.stdout):
    """The first network's score: the day's conditions among its inputs and
    no level of a stop's own; each capture by the network taught without
    it, against each cylinder's own level over the other captures."""
    gain, rows_all = np.zeros(3), 0
    better = np.zeros(3, dtype=int)
    for c in captures:
        there, others = f["ok"] & (f["capture"] == c), f["ok"] & (f["capture"] != c)
        model = teach_burn(f, others, seed, slow=True)
        mine = [np.ones(len(there)) for _ in range(3)]
        for k, a in enumerate(model(np.hstack([f["x"][there], f["slow"][there]]))):
            mine[k][there] = np.minimum(a, 0.5) if k else a
        rival = [np.ones(len(there)) for _ in range(3)]
        for cyl in (1, 2, 3, 4):
            m, here = others & (f["cyl"] == cyl), there & (f["cyl"] == cyl)
            rival[0][here], rival[1][here], rival[2][here] = f["off"][m].std(), f["weak"][m].mean(), f["fall"][m].mean()
        d = 1000 * (np.array(burn.likelihood(rival, f, there)) - np.array(burn.likelihood(mine, f, there)))
        gain += d * there.sum()
        rows_all += there.sum()
        better += d > 0
    gain = [round(float(v), 2) for v in gain / rows_all]
    print(f"the first network ({', '.join(burn.FEATURES[4:] + burn.SLOW)}; no level of a stop's own), each capture by "
          f"the one taught without it, against each cylinder's level over the others: {gain[0]:+.2f} | {gain[1]:+.2f} | "
          f"{gain[2]:+.2f} a thousandth of a nat a half turn; better on {better[0]}, {better[1]} and {better[2]} of "
          f"{len(captures)} captures", file=out)
    return {"inputs": list(burn.FEATURES[4:] + burn.SLOW), "gain": gain, "better_on": [int(v) for v in better],
            "captures": len(captures)}


def burn_main(args):
    began = time.time()
    torch.set_num_threads(THREADS)
    table, f = burn.load(args.tables)
    captures = sorted(set(f["capture"][f["ok"]].tolist()))
    print(f"{int(f['ok'].sum()):,} warm standing half turns with every input, of {len(f['ok']):,}, in captures "
          f"{', '.join(map(str, captures))}")
    first = burn_first(f, captures, args.seed)
    print(f"  {time.time() - began:.0f} s", flush=True)
    left = {c: teach_burn(f, f["ok"] & (f["capture"] != c), args.seed) for c in captures}
    whole = teach_burn(f, f["ok"], args.seed)
    score = burn.judge(f, left)
    found = burn.inside(f, table)
    said = burn.learnt([whole] + [left[c] for c in captures], f)
    print(f"{time.time() - began:.0f} s")
    if args.write:
        nets = [whole.net.to_json()] + [left[c].net.to_json() for c in captures]
        r = lambda v: None if v is None else [round(float(x), 3) for x in v]          # noqa: E731
        kept = {"what": "docs/proposals.md F15, step 5: the burn's scatter by its conditions, a warm standing half turn a row",
                "learnt_from": captures, "half_turns": int(f["ok"].sum()), "weights": whole.weights(), "seed": args.seed,
                "inputs": list(burn.FEATURES),
                "answers": ["the spread", "the weak strokes' chance", "the falls'", "each the log of a ratio"],
                "score": score, "first": first, "inside": {k: [r(v[0]), r(v[1])] for k, v in found.items() if v is not None},
                "learnt": said, "net": "@net0@", "left": {str(c): f"@net{k + 1}@" for k, c in enumerate(captures)}}
        text = json.dumps(kept, indent=1)
        for k, n in enumerate(nets):                # a network a line: they are not read by eye
            text = text.replace(f'"@net{k}@"', json.dumps(n, separators=(",", ":")))
        with open(burn.KEPT, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        print(f"kept: {burn.KEPT}, {os.path.getsize(burn.KEPT):,} bytes")
    return 0


# --- step 5, the language model (lab/lm.py) --------------------------------------------------

#: (steps, rows a step, the step's length) of the idle's model and the text's.
LM_IDLE, LM_TEXT = (4000, 64, 3e-3), (2000, 64, 1e-3)


class Block(torch.nn.Module):
    """One block of `lm.Gpt`, named as its weights are kept."""

    def __init__(self, width, heads):
        super().__init__()
        self.heads = heads
        self.ln1, self.ln2 = torch.nn.LayerNorm(width), torch.nn.LayerNorm(width)
        self.qkv, self.proj = torch.nn.Linear(width, 3 * width), torch.nn.Linear(width, width)
        self.fc, self.out = torch.nn.Linear(width, 4 * width), torch.nn.Linear(4 * width, width)

    def forward(self, x, mask):
        rows, places, width = x.shape
        q, k, v = (a.reshape(rows, places, self.heads, -1).transpose(1, 2) for a in self.qkv(self.ln1(x)).chunk(3, -1))
        att = torch.softmax(q @ k.transpose(-1, -2) / math.sqrt(k.shape[-1]) + mask, -1)
        x = x + self.proj((att @ v).transpose(1, 2).reshape(rows, places, width))
        return x + self.out(torch.nn.functional.gelu(self.fc(self.ln2(x)), approximate="tanh"))


class GptT(torch.nn.Module):
    """`lm.Gpt` as PyTorch teaches it."""

    def __init__(self, tokens, context, width, layers, heads, extras=()):
        super().__init__()
        self.tok, self.pos = torch.nn.Embedding(tokens, width), torch.nn.Embedding(context, width)
        self.extras = torch.nn.ModuleList(torch.nn.Embedding(n, width) for n in extras)
        self.blocks = torch.nn.ModuleList(Block(width, heads) for _ in range(layers))
        self.ln, self.head, self.heads = torch.nn.LayerNorm(width), torch.nn.Linear(width, tokens), heads
        for m in self.modules():
            if isinstance(m, torch.nn.Embedding):
                torch.nn.init.normal_(m.weight, std=0.02)

    def forward(self, tokens, extras=()):
        places = tokens.shape[1]
        x = self.tok(tokens) + self.pos.weight[:places]
        for table, e in zip(self.extras, extras):
            x = x + table(e)
        mask = torch.triu(torch.full((places, places), -1e9), 1)
        for b in self.blocks:
            x = b(x, mask)
        return self.head(self.ln(x))

    def export(self):
        """`lm.Gpt`'s weights: a Linear's as (in, out)."""
        g = lambda t: t.detach().double().numpy()                                    # noqa: E731
        w = {"tok": g(self.tok.weight), "pos": g(self.pos.weight), "ln.g": g(self.ln.weight), "ln.b": g(self.ln.bias),
             "head.w": g(self.head.weight).T, "head.b": g(self.head.bias)}
        for k, table in enumerate(self.extras):
            w[f"extra{k}"] = g(table.weight)
        for i, b in enumerate(self.blocks):
            for name in ("ln1", "ln2"):
                w[f"b{i}.{name}.g"], w[f"b{i}.{name}.b"] = g(getattr(b, name).weight), g(getattr(b, name).bias)
            for name in ("qkv", "proj", "fc", "out"):
                w[f"b{i}.{name}.w"], w[f"b{i}.{name}.b"] = g(getattr(b, name).weight).T, g(getattr(b, name).bias)
        return lm.Gpt(w, self.heads)


def teach_lm(module, rows_of, steps, rate, out=sys.stdout, every=500):
    """Adam on the next token's cross-entropy at every place, the step's
    length falling to nought along a cosine; `rows_of(k)` gives step k's
    (tokens, extras, what came)."""
    opt = torch.optim.AdamW(module.parameters(), lr=rate, weight_decay=0.01)
    began, mean = time.time(), None
    for k in range(steps):
        for g in opt.param_groups:
            g["lr"] = rate * (0.5 * (1 + math.cos(math.pi * k / steps)) if k >= 100 else (k + 1) / 100)
        tokens, extras, came = rows_of(k)
        loss = torch.nn.functional.cross_entropy(module(tokens, extras).flatten(0, 1), came.flatten())
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(module.parameters(), 1.0)
        opt.step()
        mean = loss.item() if mean is None else 0.98 * mean + 0.02 * loss.item()
        if (k + 1) % every == 0:
            print(f"  step {k + 1:5d}: {mean:.4f} nats a token, {time.time() - began:.0f} s", file=out, flush=True)
    return module


def lm_batches(sts, seed):
    """(step k's rows of the idle's half turns, (steps, batch, rate))."""
    rng = np.random.default_rng(seed)
    parts = [tuple(torch.tensor(v) for v in lm.windows(s)) for s in sts]
    share = np.array([len(p[0]) - lm.CONTEXT for p in parts], dtype=np.float64)
    share /= share.sum()
    steps, batch, rate = LM_IDLE

    def rows_of(_):
        which = rng.choice(len(parts), batch, p=share)
        cut = [[], [], [], []]
        for w in which:
            a = int(rng.integers(0, len(parts[w][0]) - lm.CONTEXT + 1))
            for j in range(4):
                cut[j].append(parts[w][j][a:a + lm.CONTEXT])
        tok, lev, cyl, came = (torch.stack(c) for c in cut)
        return tok, (lev, cyl), came

    return rows_of, LM_IDLE


def lm_idle(args):
    began = time.time()
    torch.set_num_threads(THREADS)
    torch.manual_seed(args.seed)
    sts = lm.of(lm.TAUGHT, args.tables)
    captures = sorted({s["capture"] for s in sts})
    n = sum(len(s["tok"]) for s in sts)
    print(f"{n:,} warm standing half turns in {len(sts)} stretches of captures {', '.join(map(str, captures))}", flush=True)
    rows_of, (steps, _, rate) = lm_batches(sts, args.seed)
    module = GptT(lm.TOKENS, lm.CONTEXT, lm.WIDTH, lm.LAYERS, lm.HEADS, (lm.LEVELS, 4))
    teach_lm(module, rows_of, args.steps or steps, rate)
    model = module.export()
    each = lm.Each(sts)
    line = lm.Line(sts)
    net = lm.Gpt.from_json(model.to_json())            # as it is kept: 16-bit floats
    kept = {"what": "docs/proposals.md F15, step 5: a small transformer that foretells the next half turn of the warm "
                    "standing idle as a token (lab/lm.py)",
            "learnt_from": captures, "half_turns": n, "seed": args.seed, "numbers": net.numbers(),
            "tokens": f"a half turn's speed less the one before, {lm.HALF} rpm a token, {-lm.EDGE * lm.HALF:g} to "
                      f"{lm.EDGE * lm.HALF:g}; beside it the speed against the {lm.CONTEXT} before and the next cylinder",
            "rivals": {"each": each.to_json(), "line": line.to_json(), "table": lm.Table(each, line, sts).to_json()},
            "net": net.to_json()}
    print(f"{net.numbers():,} numbers; {time.time() - began:.0f} s", flush=True)
    kept["developed"] = lm.score(lm.DEVELOPED, args.tables, kept=kept, model=net)
    print(f"{time.time() - began:.0f} s")
    if args.write:
        if os.path.isfile(lm.KEPT):
            with open(lm.KEPT, encoding="utf-8") as fh:
                was = json.load(fh)
            if "text" in was:
                kept["text"] = was["text"]
        lm.write(kept)
    return 0


#: The larger one: (width, layers, heads), six times the kept one's numbers.
LARGER = (64, 4, 4)
#: What it has to beat the kept one by, nats a half turn over all, besides two thirds of the captures.
LARGER_NATS = 0.01


def lm_larger(args):
    """A larger transformer on the half turns the kept one was taught on,
    set against it on the third round's captures; its weights stay beside
    the tables, its score in `lab/idle-lm-larger.json`."""
    import third
    began = time.time()
    torch.set_num_threads(THREADS)
    torch.manual_seed(args.seed)
    rows_of, _ = lm_batches(lm.of(lm.TAUGHT, args.tables), args.seed)
    width, layers, heads = LARGER
    module = GptT(lm.TOKENS, lm.CONTEXT, width, layers, heads, (lm.LEVELS, 4))
    teach_lm(module, rows_of, args.steps or LM_IDLE[0], LM_IDLE[2] / 2)
    model = lm.Gpt.from_json(module.export().to_json())
    with open(os.path.join(tables.directory(args.tables), "idle-lm-larger.json"), "w", encoding="utf-8") as fh:
        json.dump(model.to_json(), fh)
    with open(lm.KEPT, encoding="utf-8") as fh:
        small = lm.Gpt.from_json(json.load(fh)["net"])
    sts, mine, other = lm.of(third.NEXT3, args.tables), {}, {}
    for st in sts:
        for net, to in ((model, mine), (small, other)):
            at, got = lm.said(net, st)
            to.setdefault(st["capture"], []).append(got)
    by = {c: {"half_turns": sum(map(len, mine[c])), "the transformer": round(float(np.concatenate(mine[c]).mean()), 4),
              "kept": round(float(np.concatenate(other[c]).mean()), 4)} for c in mine}
    every = [np.concatenate([x for v in d.values() for x in v]) for d in (mine, other)]
    by["all"] = {"half_turns": len(every[0]), "the transformer": round(float(every[0].mean()), 4), "kept": round(float(every[1].mean()), 4)}
    verdict, higher, voices = lm.gains(by, "kept")
    more = by["all"]["the transformer"] - by["all"]["kept"]
    found = {"what": "a larger transformer of the idle's half turns against the kept one (lab/teach.py --lm larger)", "size": list(LARGER),
             "numbers": model.numbers(), "against": small.numbers(), "learnt_from": list(lm.TAUGHT), "seed": args.seed,
             "likelihood": by, "gains": [verdict, higher, voices], "more": round(more, 4),
             "worth_it": verdict == "gains" and more >= LARGER_NATS}
    print(f"{model.numbers():,} numbers for {small.numbers():,}: {by['all']['the transformer']:.4f} nats a half turn for {by['all']['kept']:.4f}, "
          f"the higher on {higher} of {voices}: {'worth its numbers' if found['worth_it'] else 'not worth its numbers'}; {time.time() - began:.0f} s")
    if args.write:
        with open(os.path.join(HERE, "idle-lm-larger.json"), "w", encoding="utf-8") as fh:
            json.dump(found, fh, indent=1)
            fh.write("\n")
    return 0


def lm_text(args):
    began = time.time()
    torch.set_num_threads(THREADS)
    torch.manual_seed(args.seed)
    taught, held = lm.corpus()
    print(f"{len(taught):,} characters to learn from, {len(held):,} left out (one file in ten)", flush=True)
    data = torch.tensor(np.frombuffer(taught, dtype=np.uint8).astype(np.int64))
    rng = np.random.default_rng(args.seed)
    steps, batch, rate = LM_TEXT
    T = lm.TEXT_CONTEXT

    def rows_of(_):
        at = rng.integers(0, len(data) - T - 1, batch)
        rows = torch.stack([data[a:a + T + 1] for a in at])
        return rows[:, :-1], (), rows[:, 1:]

    module = GptT(256, T, lm.TEXT_WIDTH, lm.TEXT_LAYERS, lm.TEXT_HEADS)
    teach_lm(module, rows_of, args.steps or steps, rate)
    model = module.export()
    sample = held[:args.held] if args.held else held
    bits = {}
    for order in (0, 1, 2, 3, 4, 5):
        bits[f"counted, the {order} before"] = round(lm.Counted(taught, order).bits(sample), 3)
        print(f"  counted, the {order} before: {bits[f'counted, the {order} before']:.3f} bits a character", flush=True)
    bits["the transformer"] = round(lm.text_bits(model, sample), 3)
    print(f"  the transformer ({model.numbers():,} numbers, {T} characters looked back over): {bits['the transformer']:.3f}")
    said = {begin: lm.say(model, begin, 240, args.seed) for begin in ("The idle ", "Cylinder 3 ", "def ")}
    for text in said.values():
        print("  > " + text.replace("\n", "\n    "))
    path = os.path.join(tables.directory(args.tables), "text-lm.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"net": model.to_json()}, fh)
    print(f"its weights, outside the repository: {path}; {time.time() - began:.0f} s")
    if args.write:
        with open(lm.KEPT, encoding="utf-8") as fh:
            kept = json.load(fh)
        kept["text"] = {"what": "the same transformer on the repository's own .md and .py, a byte a token; scored on the files "
                                "left out, one in ten by name (lm.held_file)",
                        "taught_characters": len(taught), "scored_characters": len(sample), "numbers": model.numbers(),
                        "context": T, "steps": args.steps or steps, "bits": bits, "said": said}
        lm.write(kept)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--lm", choices=("idle", "text", "larger"), help="step 5's language model (lab/lm.py): the idle's, kept as "
                    "lab/idle-lm.json, a larger one's (its score alone, lab/idle-lm-larger.json), or the text's, whose score alone is kept there")
    ap.add_argument("--also", choices=("law", "orders", "again"), help="step 3's kept cell taught on, by a way of lab/causes.py")
    ap.add_argument("--steps", type=int, help="with --lm: the steps taken")
    ap.add_argument("--held", type=int, help="with --lm text: the characters of the held files scored (all)")
    ap.add_argument("--write", action="store_true", help="keep the model as lab/engine-net.json")
    ap.add_argument("--one-pass", action="store_true", help="the first way: its row is added to the kept score")
    ap.add_argument("--crank", action="store_true", help="step 4: the written law's burn (lab/crank.py), kept as lab/crank-net.json")
    ap.add_argument("--work-most", type=float, help="with --crank: how far the work a mg may be taken from the twin's, "
                    f"as a power of e ({crank.WORK_MOST:g}; 0: the loss alone is learnt)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--tables", help="where the tables are kept (LAB_TABLES, else a temporary directory)")
    ap.add_argument("--burn", action="store_true", help="step 5: the burn's scatter by its conditions (lab/burn.py), "
                    "kept as lab/burn-net.json")
    args = ap.parse_args(argv)
    if args.lm:
        return {"idle": lm_idle, "text": lm_text, "larger": lm_larger}[args.lm](args)
    if args.also:
        return also_main(args)
    if args.crank:
        return crank_main(args)
    if args.burn:
        return burn_main(args)
    began = time.time()
    model, cols, scales = learn(args.tables, args.seed, args.one_pass)
    model.name = "the cell, taught one pass ahead" if args.one_pass else engine.Engine.name
    w = engine.windows(engine.of(engine.TEST, args.tables), engine.WARM + engine.FREE, engine.FREE)
    rivals = [engine.Nothing(), engine.Line(cols, scales), engine.Steady(model.steady), model]
    scores = {m.name: engine.judge(m, w) for m in rivals}
    engine.table(scores)
    engine.table(scores, ac=True)
    print(f"{time.time() - began:.0f} s")
    if args.one_pass:
        found = engine.nudges(model, args.tables)
        if os.path.isfile(engine.KEPT):
            with open(engine.KEPT, encoding="utf-8") as fh:
                kept = json.load(fh)
            kept["score"][model.name] = engine.as_rows(scores[model.name])
            kept["nudge_one_pass"] = found
            with open(engine.KEPT, "w", encoding="utf-8") as fh:
                json.dump(kept, fh, indent=1)
                fh.write("\n")
            print(f"its row is in {engine.KEPT}; the model itself is not kept")
        return 0
    found = engine.nudges(model, args.tables)
    if args.write:
        kept = {"what": "docs/proposals.md F15, step 3: the air and the engine speed a pass ahead, with a memory",
                "learnt_from": engine.learnt_from(), "tested_on": list(engine.TEST), "seed": args.seed,
                "passes": int(sum(len(c["y"]) for c in cols)), "weights": model.weights(),
                "runs": int(len(w["y"])), "score": {name: engine.as_rows(s) for name, s in scores.items()},
                "nudge": found, "engine": model.to_json()}
        with open(engine.KEPT, "w", encoding="utf-8") as fh:
            json.dump(kept, fh, indent=1)
            fh.write("\n")
        print(f"kept: {engine.KEPT}, {os.path.getsize(engine.KEPT):,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
