#!/usr/bin/env python3
"""A network with a memory: one cell, called pass after pass.

Step 3 of docs/proposals.md's F15. `net.py`'s network answers from what it
is shown now and nothing else: the same inputs, the same answer. An engine
does not work so -- the manifold is still filling, the crank is still
gathering speed. A network for it needs **a memory**, and the plainest way
to give it one:

    the cell is called once a pass;
    beside its inputs `x` it is handed a row of numbers `h`, the state;
    it hands back a new `h`, and is given that one at the next call.

Nobody says what the numbers in `h` mean. The training finds out what is
worth remembering, as it finds every other weight.

The cell here is a GRU (a "gated recurrent unit", Cho and others, 2014),
the smallest kind in common use. With the old state `h` and the inputs `x`
it works out three rows, each as wide as `h`, each one of `net.py`'s layers
(weighted sums, then a bend):

    r = s(Wx[r] x + bx[r] + Wh[r] h + bh[r])           how much of each number of the old state to look at
    z = s(Wx[z] x + bx[z] + Wh[z] h + bh[z])           how much of each to keep as it is
    n = tanh(Wx[n] x + bx[n] + r * (Wh[n] h + bh[n]))  what to write in its place
    h' = z * h + (1 - z) * n

`s` is the bend that runs from 0 to 1 (the sigmoid), so `r` and `z` are
taps: at 1 a number of the state is kept whole, at 0 it is written over.
**A number whose `z` stays near 1 is carried through hundreds of calls**,
which is how a cell called every 10 ms remembers what happened seconds ago.

This file is the cell's arithmetic and nothing else, in `numpy`: what the
tests and a simulator need to *run* a cell whose weights were learnt
elsewhere. **The learning is PyTorch's** (`engine.py fit`): the slopes by
every weight through hundreds of calls in a row are the same chain rule as
`net.py`'s `slopes()`, carried back through every call (*backpropagation
through time*), and writing that by hand once more would teach nothing new.
`test_gru.py` holds this arithmetic to PyTorch's own cell where PyTorch is
installed.

    python lab/gru.py        # a cell by hand: a state that keeps a number, and one that lets it go"""
import sys

import numpy as np


def s(v):
    """The bend from 0 to 1."""
    return 1.0 / (1.0 + np.exp(-v))


class Cell:
    """A GRU cell. `Wx` (3 x width, inputs), `Wh` (3 x width, width), `bx`
    and `bh` (3 x width): the rows of `r`, then `z`, then `n` -- PyTorch's
    own order and names (`weight_ih`, `weight_hh`, `bias_ih`, `bias_hh`)."""

    def __init__(self, Wx, Wh, bx, bh):
        self.Wx, self.Wh, self.bx, self.bh = (np.asarray(v, dtype=np.float64) for v in (Wx, Wh, bx, bh))
        self.width = self.Wh.shape[1]
        assert self.Wx.shape[0] == self.Wh.shape[0] == len(self.bx) == len(self.bh) == 3 * self.width

    def start(self, rows=1):
        """A state that remembers nothing."""
        return np.zeros((rows, self.width))

    def step(self, x, h):
        """The state after one call: `x` (rows, inputs), `h` (rows, width)."""
        w = self.width
        a = x @ self.Wx.T + self.bx
        b = h @ self.Wh.T + self.bh
        r = s(a[:, :w] + b[:, :w])
        z = s(a[:, w:2 * w] + b[:, w:2 * w])
        n = np.tanh(a[:, 2 * w:] + r * b[:, 2 * w:])
        return z * h + (1.0 - z) * n

    def weights(self):
        return sum(v.size for v in (self.Wx, self.Wh, self.bx, self.bh))

    def to_json(self, digits=5):
        def short(v):
            return np.vectorize(lambda u: float(f"{u:.{digits}g}"))(v).tolist()
        return {"Wx": short(self.Wx), "Wh": short(self.Wh), "bx": short(self.bx), "bh": short(self.bh)}

    @classmethod
    def from_json(cls, kept):
        return cls(kept["Wx"], kept["Wh"], kept["bx"], kept["bh"])


def by_hand():
    """A cell of one number, its weights set by hand: `x[0]` is what to
    write, `x[1]` says when (1: write now, 0: keep what you have)."""
    big = 20.0
    #        r: look at nothing     z: keep unless told to write     n: the first input
    Wx = [[0.0, 0.0], [0.0, -2 * big], [1.0, 0.0]]
    Wh = [[0.0], [0.0], [0.0]]
    bx = [-big, big, 0.0]
    bh = [0.0, 0.0, 0.0]
    return Cell(Wx, Wh, bx, bh)


def main(argv=None):
    cell = by_hand()
    h = cell.start()
    print("a cell of one number, set by hand: it writes x[0] when x[1] is 1 and keeps it otherwise")
    print("  call   x[0]  x[1]   the state after")
    for k, (value, write) in enumerate([(0.5, 1), (-0.9, 0), (0.3, 0), (0.8, 0), (-0.4, 1), (0.9, 0), (0.1, 0)], 1):
        h = cell.step(np.array([[value, write]], dtype=float), h)
        print(f"  {k:4d}  {value:5.2f}  {write:4d}   {h[0, 0]:7.4f}" + ("   written: tanh(%.2f)" % value if write else "   kept"))
    print("nobody sets these weights by hand in a real cell: the training finds them, and what the numbers of the state mean with them")
    return 0


if __name__ == "__main__":
    sys.exit(main())
