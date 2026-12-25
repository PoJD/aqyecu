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
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import airnet  # noqa: E402
import engine  # noqa: E402
import gru  # noqa: E402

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
    torch.set_num_threads(os.cpu_count() or 1)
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--write", action="store_true", help="keep the model as lab/engine-net.json")
    ap.add_argument("--one-pass", action="store_true", help="the first way: its row is added to the kept score")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--tables", help="where the tables are kept (LAB_TABLES, else a temporary directory)")
    args = ap.parse_args(argv)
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
