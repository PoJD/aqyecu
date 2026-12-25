#!/usr/bin/env python3
"""A network by hand: weighted sums, a bend between them, and the slope of
the error by every weight.

Step 2 of docs/proposals.md's F15 (*the owner*, 25/12/2026: to see the
matrices once, with nothing hidden in a library). `numpy` is used for one
thing only, a table of numbers times a table of numbers; nothing here
learns by itself.

**What a network is.** A regression's line is `y = w x + b`: a weighted sum
of the inputs and a constant. A *neuron* is that sum with a bend put behind
it, `tanh(w x + b)`: near nought it is the line, far out it flattens at -1
and +1. A *layer* is several neurons reading the same inputs, each with
weights of its own -- the weights of a layer make a table `W`, a row a
neuron and a column an input, and the whole layer is one line,

    out = tanh(in @ W.T + b)

The next layer reads the first one's outputs as its inputs; the last one
has no bend and its sum is the answer. That is all of `forward()`. A sum
of bends, each put where its weights say, can follow any smooth curve:
what a line cannot.

**What learning is.** The *error* is the mean of (answer - truth) squared
over the rows shown. Every weight has a *slope*: by how much the error
would grow if that weight grew a little. Move every weight a small step
against its slope and the error falls; do it some thousands of times.
`slopes()` finds all of them in one pass from the answer back to the
input -- the chain rule, a layer at a time -- which is what is called
backpropagation. `slopes_by_differences()` finds the same numbers the slow
way, each weight nudged in turn, and the two have to agree: the test of
every line of `slopes()`.

**What it does not know.** Only the rows it was shown. Between them it
bends smoothly; beyond them it flattens, whatever the engine does there.

The inputs and the answers are brought to a mean of nought and a spread of
one before the network sees them (`fit_scales()`), and the answers back
after it: weights that start small then start in the right country,
whatever the units.

    python lab/net.py        # the check of the slopes, and a bend learnt: 13 weights on y = x^2"""
import json
import sys

import numpy as np


class Net:
    """`sizes`: the inputs, each layer's neurons, the answers -- (3, 16, 1)
    is three inputs, a layer of sixteen neurons and one answer."""

    def __init__(self, sizes, seed=0):
        rng = np.random.default_rng(seed)
        self.sizes = tuple(sizes)
        # a row a neuron, a column an input; small, and smaller the more inputs a neuron sums
        self.W = [rng.normal(0.0, 1.0 / np.sqrt(n_in), (n_out, n_in))
                  for n_in, n_out in zip(sizes, sizes[1:])]
        self.b = [np.zeros(n_out) for n_out in sizes[1:]]
        self.x_mean, self.x_spread = np.zeros(sizes[0]), np.ones(sizes[0])
        self.y_mean, self.y_spread = np.zeros(sizes[-1]), np.ones(sizes[-1])

    # --- the units ---------------------------------------------------------

    def fit_scales(self, x, y):
        """Take the inputs' and the answers' mean and spread from the rows
        to be learnt from (never from the test's)."""
        self.x_mean, self.x_spread = x.mean(0), x.std(0) + 1e-12
        self.y_mean, self.y_spread = y.mean(0), y.std(0) + 1e-12

    def scaled(self, x, y=None):
        z = (x - self.x_mean) / self.x_spread
        return z if y is None else (z, (y - self.y_mean) / self.y_spread)

    def predict(self, x):
        """The answer in the answers' own unit, for rows in the inputs'."""
        return self.forward(self.scaled(np.atleast_2d(x))) * self.y_spread + self.y_mean

    # --- forward: from the inputs to the answer ------------------------------

    def forward(self, z):
        """The answer for scaled rows `z`; what every layer gave is kept,
        for `slopes()` needs it on its way back."""
        self.gave = [z]
        last = len(self.W) - 1
        for k, (W, b) in enumerate(zip(self.W, self.b)):
            z = z @ W.T + b                 # every neuron's weighted sum, all rows at once
            if k < last:
                z = np.tanh(z)              # the bend
            self.gave.append(z)
        return z

    # --- backward: the slope of the error by every weight --------------------

    def slopes(self, z, want):
        """(the error, its slope by every W, by every b) on scaled rows.

        From the end: the error's slope by the answer is 2 (answer - truth)
        / how many. Through a layer's sum, a weight's slope is that times
        the input the weight multiplied; the input's own slope is that
        times the weight -- so the slope is handed back a layer. Through a
        bend it is multiplied by the bend's own slope, 1 - tanh^2."""
        got = self.forward(z)
        miss = got - want
        error = float(np.mean(miss ** 2))
        d = 2.0 * miss / miss.size
        dW, db = [None] * len(self.W), [None] * len(self.W)
        for k in reversed(range(len(self.W))):
            if k < len(self.W) - 1:
                d = d * (1.0 - self.gave[k + 1] ** 2)
            dW[k] = d.T @ self.gave[k]
            db[k] = d.sum(0)
            d = d @ self.W[k]
        return error, dW, db

    def error(self, z, want):
        return float(np.mean((self.forward(z) - want) ** 2))

    # --- kept in a file ------------------------------------------------------

    def weights(self):
        """How many numbers were learnt."""
        return sum(W.size + b.size for W, b in zip(self.W, self.b))

    def to_json(self):
        r = lambda a: [round(float(v), 6) for v in np.ravel(a)]   # noqa: E731
        return {"sizes": list(self.sizes),
                "x_mean": r(self.x_mean), "x_spread": r(self.x_spread),
                "y_mean": r(self.y_mean), "y_spread": r(self.y_spread),
                "W": [[r(row) for row in W] for W in self.W], "b": [r(b) for b in self.b]}

    @classmethod
    def from_json(cls, d):
        net = cls(d["sizes"])
        net.W = [np.array(W, dtype=np.float64) for W in d["W"]]
        net.b = [np.array(b, dtype=np.float64) for b in d["b"]]
        for name in ("x_mean", "x_spread", "y_mean", "y_spread"):
            setattr(net, name, np.array(d[name], dtype=np.float64))
        return net

    def save(self, path, **more):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({**more, "net": self.to_json()}, fh, indent=1)
            fh.write("\n")

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as fh:
            return cls.from_json(json.load(fh)["net"])


def slopes_by_differences(net, z, want, step=1e-6):
    """`Net.slopes()`'s answer the slow way: every weight nudged up and down
    in turn and the error read each time. Only for the check."""
    out = []
    for group in (net.W, net.b):
        got = []
        for a in group:
            g = np.zeros_like(a)
            for i in np.ndindex(a.shape):
                kept = a[i]
                a[i] = kept + step
                up = net.error(z, want)
                a[i] = kept - step
                down = net.error(z, want)
                a[i] = kept
                g[i] = (up - down) / (2 * step)
            got.append(g)
        out.append(got)
    return out


def train(net, x, y, passes=200, batch=256, rate=0.01, seed=0, rule="adam", watch=None):
    """Learn from rows `x` with answers `y`, in their own units; the error
    after every pass through the rows is returned, in scaled units.

    A pass shows every row once, `batch` at a time in a new order: the
    slopes from a few hundred rows are near enough to those from all, and
    the weights move many times a pass. `rule`:

    * `"plain"` -- `weight -= rate x slope`, the whole of the idea;
    * `"adam"` -- the same step, each weight's own: the slope averaged over
      the last steps, over the average size of that weight's slopes. A
      weight whose slopes are small and steady moves as far as one whose
      slopes are large and wild; it finds its way in far fewer passes.

    `watch(pass, error)` is called after each pass, if given."""
    rng = np.random.default_rng(seed)
    z, want = net.scaled(np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64))
    groups = net.W + net.b
    mean = [np.zeros_like(a) for a in groups]
    size = [np.zeros_like(a) for a in groups]
    steps, history = 0, []
    for p in range(passes):
        order = rng.permutation(len(z))
        for i in range(0, len(z), batch):
            rows = order[i:i + batch]
            _, dW, db = net.slopes(z[rows], want[rows])
            steps += 1
            for k, (a, g) in enumerate(zip(groups, dW + db)):
                if rule == "plain":
                    a -= rate * g
                    continue
                mean[k] = 0.9 * mean[k] + 0.1 * g
                size[k] = 0.999 * size[k] + 0.001 * g * g
                a -= rate * (mean[k] / (1 - 0.9 ** steps)) / (np.sqrt(size[k] / (1 - 0.999 ** steps)) + 1e-8)
        history.append(net.error(z, want))
        if watch:
            watch(p, history[-1])
    return history


def main(argv=None):
    rng = np.random.default_rng(1)
    net = Net((2, 5, 4, 1), seed=1)
    z, want = rng.normal(size=(7, 2)), rng.normal(size=(7, 1))
    _, dW, db = net.slopes(z, want)
    slow_W, slow_b = slopes_by_differences(net, z, want)
    worst = max(float(np.max(np.abs(a - b))) for a, b in zip(dW + db, slow_W + slow_b))
    print(f"the slopes of {net.weights()} weights, by the chain rule and by differences: "
          f"the largest difference {worst:.1e}")
    x = np.linspace(-2, 2, 200).reshape(-1, 1)
    y = x ** 2
    bend = Net((1, 4, 1), seed=0)
    bend.fit_scales(x, y)
    history = train(bend, x, y, passes=400, batch=32, rate=0.02)
    miss = float(np.sqrt(np.mean((bend.predict(x) - y) ** 2)))
    print(f"y = x^2 on -2..2 with {bend.weights()} weights: the error {history[0]:.3f} after the first pass, "
          f"{history[-1]:.5f} after the last; off by {miss:.3f} rms where y runs from 0 to 4")
    return 0 if worst < 1e-6 else 1


if __name__ == "__main__":
    sys.exit(main())
