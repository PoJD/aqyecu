#!/usr/bin/env python3
"""The knock at full throttle as a rate: knocks a second by the cylinder,
the engine speed, the spark and the intake air -- and from it each
cylinder's limit, the spark the four can carry through a pull, and what the
recordings hold of a cylinder's own fuel.

Step 7 of docs/proposals.md's F15, the knock's frontier as a model (26/12:
"the ECU's own knocks by the engine speed, the spark and the intake air as
a rate"), taken up 28/12/2026 for C69 as the owner widened it that day:
**the knock control's retard by cylinder is what is watched in a pull**,
it has stood mostly on 2 and 3, the spark of all four was set by it -- so
find the fuel, a cylinder's own if need be, that brings the four to their
limit together, and the spark over the whole of a pull that then stands
on it (C69 closed on the answer, C72 taken: docs/engine-health/plan.md,
*Release 16*).

**A row is half a second of a pull and one cylinder** (`pulls.py`'s rows at
full throttle from `LOWEST` rpm, a second and more into the pull): how
many knocks the ECU's own control counted on that cylinder (`knock1-4`:
a step of its retard, a stored value put back is none), and the conditions
-- the engine speed, the spark the ECU ordered before any cylinder's own
retard (`spark_all`, degrees before the dead centre), the intake air, and
what the cylinder was fed (`pulls.fuel()`, % over 1.0). **The retard is the
knocks and the control's own arithmetic**: a knock is 3.0 degCA on its
cylinder (4.5 between 2,520 and 5,000 rpm) given back 0.75 every 2.3 s
(`retard_area()`), so a rate is a mean retard, and no second model is
taught for it.

**The models**, each a rate in knocks a second:

* *one rate a cylinder* -- no condition known: what every other is set against;
* *a table* -- a rate a cylinder in each stretch of engine speed the spark
  map's rows are read on (`BANDS`; `knockbus.py`'s way), a cell with little
  in it leaning on the cylinder's own rate;
* *the line* (kept) -- the logarithm of the rate a straight line in the
  engine speed, the spark and the intake air, a level a cylinder: seven
  numbers. A degree of spark and a degree of intake air each multiply the
  rate; the cylinders' levels, over the spark's slope, are how many degrees
  their limits stand apart;
* the line with the fuel too, and with a slope by the engine speed of each
  cylinder's own; *a network* -- the same inputs through four neurons.

All are fitted by the likelihood of the counts (Poisson's). **Knocks are
few** -- thirty-five in the 1,250 s taught on --, so every figure has a
doubt, found by fitting again on the captures drawn anew (`doubt()`; the
kept file holds the 200 fits and every answer is given with where nine of
ten of them put it), and a model's worth is the likelihood it gives pulls
it never saw (`teach()`: each capture by the models fitted without it;
`held.py knock`: the captures held from the teaching).

**What the rows cannot say**, and every answer says where it is asked:

* **the fuel.** It moved once at full throttle, on cylinders 1 and 2 at
  release 9 (+3.1 %) -- a step in time, 3 and 4 the only control; the line
  with the fuel in it foretells unseen captures worse than the line
  without. `fuel_step()` reads what that one step did, on the knocks and
  on the knock sensor's level (026: the noise of each cylinder's own
  burns, which rises with the spark some 3.5 % a degree and can be read
  every half second, where a knock comes once a minute);
* **the top.** Above 5,900 rpm the taught captures hold under a minute,
  none of it knocking; what the top did on the original's spark is in the
  VCDS logs of before 17/12, no row here (`TOP_ON_FILE`);
* **a spark far from the one carried.** At each engine speed the pulls
  carried a few degrees of spark (the images' own and the search over
  CAN's steps); `Kept.outside()` names an answer the line was carried on
  for.

    python lab/knock.py rows                 # the seconds and the knocks there are, by engine speed
    python lab/knock.py teach [--write]      # the models, each capture by the one taught without it; the line's numbers and their doubt
    python lab/knock.py limit [--intake C...] [--knocks N]   # the spark at his limit through a pull, each cylinder's own beside it
    python lab/knock.py ask --rpm 6200 --spark 31.25 --intake 10   # the knocks a 10 s there, and the mean retard they are
    python lab/knock.py weigh CAPTURE...     # a drive's pulls beside the line: counted, foretold, the steps to the limit
    python lab/knock.py fuel                 # the fuel's one step on file: the knocks and the sensor's level, before and after
    python lab/knock.py rough                # the ECU's roughness by the knock control's retard, cylinder by cylinder

`numpy` alone."""
import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import net as netlib  # noqa: E402
import pull  # noqa: E402
import pulls  # noqa: E402

KEPT = os.path.join(HERE, "knock-line.json")
TAUGHT, HELD = pull.TAUGHT, pull.HELD
CYLINDERS = pulls.CYLINDERS
#: Under this engine speed no pull on file knocks at full throttle (234 s
#: of the taught ones, none), and the fuel maps' rows part: not read.
LOWEST = 3800.0
#: The stretches the table reads (`knockbus.GEAR_BANDS`' from `LOWEST`).
BANDS = (3800.0, 4300.0, 4800.0, 5300.0, 5900.0, 7000.0)
#: Where the line's inputs are nought: 5,000 rpm, 22 degrees, 15 degC, 3.1 %
#: (132), a load `A6` of 140.
CENTRE = (5000.0, 22.0, 15.0, 3.125, 140.0)
SCALE = (1000.0, 1.0, 10.0, 1.0, 5.0)
INPUTS = ("rpm, a 1,000", "spark, a degree", "intake air, a 10 degC", "fuel, a per cent", "the load A6, a 5")
#: How hard the line's slopes and levels are held to nought and to the mean
#: level (a cylinder that never knocked has no level of its own without it).
RIDGE = 0.5
#: The conditions the kept line reads -- `rows()`' columns: the engine speed,
#: the spark, the intake air. The fuel (3) is left out of it: a line with it
#: foretold the captures it was not fitted to worse than one without
#: (`teach()`), and what the fuel's one step on file says is `fuel_step()`'s.
USE = (0, 1, 2)
#: The line with the load `A6` beside them: thought of once the held
#: captures' score was in (`136` knocked three times what the kept line
#: foretold), better than the kept one on the taught captures with one left
#: out in turn, and the rival of the next round (`held.knock_after()`).
LOAD_USE = (0, 1, 2, 4)
#: The owner's limit, knocks a 10 s (docs/engine-health/refuted.md D21).
LIMIT = 0.3
#: The stretches of engine speed `limit()` answers by and the kept file says
#: the carried spark of.
EDGES = tuple(float(v) for v in range(3800, 6701, 300))
#: A stretch with less than this of pulls is not held, nor a spark further
#: than `REACH` degrees outside what its rows carried.
THIN_S, REACH = 20.0, 1.5
#: A capture has a voice in a model's worth with this much of pulls.
VOICE_S = 40.0
#: The fits on the captures drawn anew that give the kept line its doubt.
DRAWS = 200
#: The knock control gives back 0.75 degCA of a knock's retard every so many
#: seconds (2.1 to 2.5 at every speed; ecu/README.md, *Knock control*).
GIVE_S = 2.3
#: The fuel's one step at full throttle on file: the last capture before it
#: (`pulls.FED`) and the cylinders it moved.
LAST_BEFORE, STEPPED = 115, (1, 2)
#: The top on the spark it had before the cap of 17/12/2026, as the VCDS
#: logs of then hold it (refuted.md D21, *The whole map by cell*; cylinders
#: by the code's fields): (what, the spark 003.4 showed there, seconds,
#: knocks, the intake air).
TOP_ON_FILE = (("the original's rows", 31.5, 90.0, 16, "5-10"), ("the rows 1.5 deg over it (`gate`)", 33.0, 27.0, 12, "5-10"),
               ("the cap, 29 deg (`wot3`, `87`)", 30.75, 31.0, 0, "9"))


#: The evenings (30/12/2026): each one's first capture -- a new one where a
#: hundred minutes and more lie between a capture's end and the next one's
#: start, by the recorder's host clock (from `98`) and the fixtures' README
#: before it. A drive with no capture is in none of them.
EVENINGS = (90, 92, 97, 98, 102, 104, 115, 116, 117, 131, 133, 136, 139, 143, 146, 147, 155, 162)
#: The two of `hot()`, behind `rows()`' five: the logarithm of 1 + the
#: seconds of full throttle over 3,000 rpm the evening had made before the
#: row over `MADE_S`, less `MADE_AT`; the oil, a 5 degC, from `OIL_AT`.
MADE_S, MADE_AT, MADE_RPM, OIL_AT, OIL_BY = 30.0, 2.0, 3000.0, 102.0, 5.0
MADE_USE, OIL_USE = (0, 1, 2, 5), (0, 1, 2, 6)


def rows(captures, kept=None):
    """{x: (n, 5) the conditions less `CENTRE` over `SCALE` -- the engine
    speed, the spark, the intake air, the cylinder's fuel, the load --,
    cyl: (n,) 0 to 3, k: (n,) the knocks, capture, pull, t, oil, s: the
    seconds a row}: a row a cylinder and half a second, where the first
    four are known (a load not heard stands at the centre). **The spark is
    the cylinder's**: the common one and its own step (`pulls.py`'s
    `own1-4`, release 16 on; nought before it), no knock retard."""
    t = pull.rows(captures, kept)
    fed = (pulls.fuel(t) / 128.0 - 1.0) * 100.0
    ok = (t["rpm"] >= LOWEST) & ~np.isnan(t["spark_all"]) & ~np.isnan(t["intake"]) & ~np.isnan(fed).any(axis=1)
    load = np.nan_to_num(t["load"], nan=CENTRE[4])
    x, cyl, k, cap, pl, at, oil = [], [], [], [], [], [], []
    for i, c in enumerate(CYLINDERS):
        cond = np.stack([t["rpm"][ok], t["spark_all"][ok] + t[f"own{c}"][ok], t["intake"][ok], fed[ok, i], load[ok]], axis=1)
        x.append((cond - CENTRE) / SCALE)
        cyl.append(np.full(ok.sum(), i))
        k.append(t[f"knock{c}"][ok])
        cap.append(t["capture"][ok])
        pl.append(t["pull"][ok])
        at.append(t["t"][ok])
        oil.append(t["oil"][ok])
    return {"x": np.concatenate(x), "cyl": np.concatenate(cyl), "k": np.concatenate(k),
            "capture": np.concatenate(cap), "pull": np.concatenate(pl), "t": np.concatenate(at), "oil": np.concatenate(oil),
            "s": pulls.ROW_S}


def made(capture, kept=None):
    """(the seconds, sorted, of a capture's half seconds of full throttle
    over `MADE_RPM`, those its evening's captures before it had made)."""
    first = max(e for e in EVENINGS if e <= capture)

    def hard(n):
        t = pulls.table_of(n, kept)
        return np.sort(t["t"][pulls.full(t, 0.0) & (t["rpm"] > MADE_RPM)]) if len(t["t"]) else np.zeros(0)
    return hard(capture), pulls.ROW_S * sum(len(hard(n)) for n in pulls.captures(first, capture - 1))


def hot(r, kept=None):
    """`rows()` with the evening's heat behind its five conditions: what
    full throttle the evening had made before each row, and the oil (one
    not heard stands at `OIL_AT`)."""
    s = np.zeros(len(r["k"]))
    for c in np.unique(r["capture"]):
        hard, before = made(int(c), kept)
        m = r["capture"] == c
        s[m] = before + pulls.ROW_S * np.searchsorted(hard, r["t"][m] - 1e-6)
    more = np.stack([np.log1p(s / MADE_S) - MADE_AT, (np.nan_to_num(r["oil"], nan=OIL_AT) - OIL_AT) / OIL_BY], axis=1)
    return dict(r, x=np.hstack([r["x"][:, :5], more]), made=s)


def take(r, m):
    return {k: (v[m] if isinstance(v, np.ndarray) else v) for k, v in r.items()}


def likelihood(r, rate):
    """The logarithm of the counts' likelihood, row by row, with `rate`
    knocks a second foretold."""
    mu = np.maximum(rate * r["s"], 1e-12)
    k = r["k"]
    return k * np.log(mu) - mu - np.array([math.lgamma(v + 1) for v in k])


class Rate:
    """One rate a cylinder, a tenth of a knock put to each so that a
    cylinder that never knocked is not foretold never to."""
    name = "one rate a cylinder"

    def fit(self, r):
        self.rate = np.array([(r["k"][r["cyl"] == i].sum() + 0.1) / max((r["cyl"] == i).sum() * r["s"], 1e-9) for i in range(4)])
        return self

    def predict(self, r):
        return self.rate[r["cyl"]]


class Table(Rate):
    """A rate a cylinder and a stretch of `BANDS`, each cell leaning on
    the cylinder's own rate by `lean` seconds of it."""
    name = "a table by the engine speed"

    def __init__(self, lean=40.0):
        self.lean = lean

    def _band(self, r):
        rpm = r["x"][:, 0] * SCALE[0] + CENTRE[0]
        return np.clip(np.searchsorted(BANDS, rpm, side="right") - 1, 0, len(BANDS) - 2)

    def fit(self, r):
        Rate.fit(self, r)
        b = self._band(r)
        self.cells = np.zeros((4, len(BANDS) - 1))
        for i in range(4):
            for j in range(len(BANDS) - 1):
                m = (r["cyl"] == i) & (b == j)
                self.cells[i, j] = (r["k"][m].sum() + self.lean * self.rate[i]) / (m.sum() * r["s"] + self.lean)
        return self

    def predict(self, r):
        return self.cells[r["cyl"], self._band(r)]


class Line(Rate):
    """log(rate) = a level a cylinder + a slope by each condition of `use`
    (+ for each condition of `own` what a cylinder's slope stands off the
    common one); fitted by Newton's steps on the counts' likelihood, held
    by `ridge`."""
    name = "the line"

    def __init__(self, ridge=RIDGE, use=USE, own=()):
        self.ridge, self.use, self.own, self.w = ridge, tuple(use), tuple(own), None

    def _design(self, r):
        n, u = len(r["k"]), len(self.use)
        A = np.zeros((n, 4 + u + 4 * len(self.own)))
        A[np.arange(n), r["cyl"]] = 1.0
        A[:, 4:4 + u] = r["x"][:, self.use]
        for j, col in enumerate(self.own):
            A[np.arange(n), 4 + u + 4 * j + r["cyl"]] = r["x"][:, col]
        return A

    def fit(self, r):
        A, k = self._design(r), r["k"]
        w = np.zeros(A.shape[1])
        w[:4] = math.log((k.sum() + 0.4) / (len(k) * r["s"]))
        P = np.eye(len(w)) * self.ridge
        C = np.zeros_like(P)
        C[:4, :4] = 0.25                    # the levels are held to their own mean, not to nought
        P = P - self.ridge * C
        for _ in range(60):
            mu = np.exp(np.clip(A @ w, -30, 5)) * r["s"]
            g = A.T @ (k - mu) - P @ w
            H = A.T @ (A * mu[:, None]) + P
            step = np.linalg.solve(H, g)
            w = w + step
            if np.abs(step).max() < 1e-9:
                break
        self.w = w
        return self

    def predict(self, r):
        return np.exp(np.clip(self._design(r) @ self.w, -30, 5))

    def slope(self, col):
        """The common slope by condition `col` (0 where the line has none)."""
        return float(self.w[4 + self.use.index(col)]) if col in self.use else 0.0

    def to_json(self):
        return {"w": [round(float(v), 6) for v in self.w], "ridge": self.ridge, "use": list(self.use),
                "own": list(self.own), "centre": list(CENTRE), "scale": list(SCALE)}

    @classmethod
    def from_json(cls, d, w=None):
        line = cls(d["ridge"], d["use"], d.get("own", ()))
        line.w = np.array(d["w"] if w is None else w, dtype=np.float64)
        return line

    @classmethod
    def kept(cls, path=KEPT):
        with open(path) as f:
            return cls.from_json(json.load(f)["line"])


class Network(Rate):
    """The same conditions and the cylinder through `hidden` neurons: the
    logarithm of the rate. Taught on the same likelihood -- the slope by
    the answer is (the rate foretold - the count), which `net.py`'s own
    slopes give when the answer asked for is set that far off."""
    name = "a network, 8-4-1"

    def __init__(self, hidden=4, passes=300, rate=0.01, decay=1e-3, seed=0):
        self.hidden, self.passes, self.rate, self.decay, self.seed = hidden, passes, rate, decay, seed

    def _inputs(self, r):
        z = np.zeros((len(r["k"]), 8))
        z[:, :4] = r["x"][:, :4]
        z[np.arange(len(z)), 4 + r["cyl"]] = 1.0
        return z

    def fit(self, r):
        z, k = self._inputs(r), r["k"][:, None]
        n = netlib.Net((8, self.hidden, 1), seed=self.seed)
        n.b[-1][:] = math.log((k.sum() + 0.4) / (len(k) * r["s"]))
        rng = np.random.default_rng(self.seed)
        groups = n.W + n.b
        mean, size, steps = [np.zeros_like(a) for a in groups], [np.zeros_like(a) for a in groups], 0
        for _ in range(self.passes):
            order = rng.permutation(len(z))
            for i in range(0, len(z), 512):
                b = order[i:i + 512]
                o = n.forward(z[b])
                want = o - 0.5 * (np.exp(np.clip(o, -30, 5)) * r["s"] - k[b])
                _, dW, db = n.slopes(z[b], want)
                steps += 1
                for j, (a, g) in enumerate(zip(groups, dW + db)):
                    g = g + self.decay * a if j < len(n.W) else g
                    mean[j] = 0.9 * mean[j] + 0.1 * g
                    size[j] = 0.999 * size[j] + 0.001 * g * g
                    a -= self.rate * (mean[j] / (1 - 0.9 ** steps)) / (np.sqrt(size[j] / (1 - 0.999 ** steps)) + 1e-8)
        self.net = n
        return self

    def predict(self, r):
        return np.exp(np.clip(self.net.forward(self._inputs(r))[:, 0], -30, 5))


def gain(r, model, base):
    """A model's gain in the likelihood over `base`, thousandths of a nat
    a row (half a second of a cylinder)."""
    return 1000.0 * float(np.mean(likelihood(r, model.predict(r)) - likelihood(r, base.predict(r))))


def left_out(r, make):
    """(the model's rate, the base's) for every row, each capture by the
    models fitted without it."""
    rate, base = np.zeros(len(r["k"])), np.zeros(len(r["k"]))
    for c in np.unique(r["capture"]):
        m = r["capture"] == c
        rest = take(r, ~m)
        rate[m] = make().fit(rest).predict(take(r, m))
        base[m] = Rate().fit(rest).predict(take(r, m))
    return rate, base


def doubt(r, make, draws=200, seed=0):
    """A model's numbers fitted again on the captures drawn anew, `draws`
    times: (draws, numbers)."""
    rng = np.random.default_rng(seed)
    caps = np.unique(r["capture"])
    where = {c: np.flatnonzero(r["capture"] == c) for c in caps}
    out = []
    for _ in range(draws):
        idx = np.concatenate([where[c] for c in rng.choice(caps, len(caps))])
        out.append(make().fit(take(r, idx)).w)
    return np.array(out)


def condition(rpm, spark, intake, fuel=(CENTRE[3],) * 4, load=CENTRE[4]):
    """`rows()`' shape for one condition asked of all four cylinders."""
    x = np.array([[(rpm - CENTRE[0]) / SCALE[0], (spark - CENTRE[1]) / SCALE[1], (intake - CENTRE[2]) / SCALE[2],
                   (f - CENTRE[3]) / SCALE[3], (load - CENTRE[4]) / SCALE[4]] for f in fuel])
    return {"x": x, "cyl": np.arange(4), "k": np.zeros(4), "s": pulls.ROW_S}


def digest(path=KEPT):
    """The SHA-256 of what the kept line answers with: its numbers and the
    fits on the captures drawn anew that give their doubt."""
    with open(path) as f:
        d = json.load(f)
    return hashlib.sha256(json.dumps([d["line"], d["draws"]], sort_keys=True).encode()).hexdigest()


def spans(r):
    """What the rows learnt from span, condition by condition: (low, high)
    in their own units -- the 1st and the 99th of a hundred."""
    return [(float(np.percentile(r["x"][:, j], 1) * SCALE[j] + CENTRE[j]),
             float(np.percentile(r["x"][:, j], 99) * SCALE[j] + CENTRE[j])) for j in range(4)]


def carried(r, edges=EDGES):
    """[(rpm from, rpm to, seconds, the spark's 5th and 95th of a hundred)]:
    the spark the rows carried in each stretch of engine speed."""
    one = r["cyl"] == 0
    rpm = r["x"][one, 0] * SCALE[0] + CENTRE[0]
    spark = r["x"][one, 1] * SCALE[1] + CENTRE[1]
    out = []
    for a, b in zip(edges, edges[1:]):
        m = (rpm >= a) & (rpm < b)
        out.append((float(a), float(b), float(m.sum() * r["s"]),
                    float(np.percentile(spark[m], 5)) if m.sum() >= 4 else None,
                    float(np.percentile(spark[m], 95)) if m.sum() >= 4 else None))
    return out


class Kept:
    """The kept line with the fits that give its doubt and what its rows
    held: what `ask()`, `limit()` and `weigh()` answer from."""

    def __init__(self, d):
        self.d = d
        self.line = Line.from_json(d["line"])
        self.draws = [Line.from_json(d["line"], w) for w in d["draws"]]

    @classmethod
    def read(cls, path=KEPT):
        with open(path) as f:
            return cls(json.load(f))

    def rates(self, c):
        """(the rate, its 5th and 95th of a hundred over the draws), knocks
        a second, for each row of `c`."""
        every = np.array([m.predict(c) for m in self.draws])
        return self.line.predict(c), np.percentile(every, 5, axis=0), np.percentile(every, 95, axis=0)

    def spark_at(self, rpm, intake, limit=LIMIT, cylinder=None):
        """(the spark at which the four -- or one `cylinder`, 1 to 4 --
        would be counted `limit` knocks a 10 s, its 5th and 95th of a
        hundred over the draws): the line turned round."""
        def turned(m):
            b = m.slope(1) / SCALE[1]
            if b <= 1e-6:
                return math.inf                # a fit whose rate does not rise with the spark has no limit
            rate = m.predict(condition(rpm, CENTRE[1], intake))
            rate = rate.sum() if cylinder is None else rate[CYLINDERS.index(cylinder)]
            return CENTRE[1] + math.log(limit / 10.0 / rate) / b
        every = np.array([turned(m) for m in self.draws])
        return turned(self.line), float(np.percentile(every, 5)), float(np.percentile(every, 95))

    def outside(self, rpm, spark, intake):
        """What of a condition the rows learnt from do not hold: names."""
        sp = self.d["spans"]
        out = [name for name, v, (lo, hi) in (("the engine speed", rpm, sp[0]), ("the intake air", intake, sp[2])) if not lo <= v <= hi]
        for a, b, sec, lo, hi in self.d["carried"]:
            if a <= rpm < b:
                if lo is None or sec < THIN_S:
                    out.append(f"under {THIN_S:.0f} s at that engine speed")
                elif not lo - REACH <= spark <= hi + REACH:
                    out.append(f"the spark there ({lo:.1f} to {hi:.1f} carried)")
                break
        else:
            out.append("no row at that engine speed")
        return out


def report_rows(captures, out=sys.stdout):
    r = rows(captures)
    one = r["cyl"] == 0
    rpm = r["x"][:, 0] * SCALE[0] + CENTRE[0]
    print(f"{one.sum() * r['s']:.0f} s of pulls from {LOWEST:,.0f} rpm in {len(np.unique(r['capture']))} captures; knocks on "
          f"cylinders 1 / 2 / 3 / 4: " + " / ".join(str(int(r['k'][r['cyl'] == i].sum())) for i in range(4)), file=out)
    for a, b in zip(BANDS, BANDS[1:]):
        m = (rpm >= a) & (rpm < b)
        sec = (m & one).sum() * r["s"]
        kn = [int(r["k"][m & (r["cyl"] == i)].sum()) for i in range(4)]
        sp = r["x"][m & one, 1] * SCALE[1] + CENTRE[1]
        print(f"  {a:5,.0f}-{b:5,.0f} rpm: {sec:5.0f} s, knocks {' / '.join(map(str, kn))}"
              + (f", {sum(kn) / sec * 10:.2f} a 10 s; the spark {np.mean(sp):.1f} deg ({np.percentile(sp, 5):.1f} to {np.percentile(sp, 95):.1f})"
                 if sec else ""), file=out)
    return r


def teach(write=False, out=sys.stdout, draws=DRAWS):
    r = rows(TAUGHT)
    print(f"taught on {(r['cyl'] == 0).sum() * r['s']:.0f} s of pulls in {len(np.unique(r['capture']))} captures, "
          f"{int(r['k'].sum())} knocks; each capture by the models fitted without it, the gain over one rate a cylinder", file=out)
    found = {}
    makes = (("table", Table), ("line", Line), ("line, the fuel too", lambda: Line(use=(0, 1, 2, 3))),
             ("line, a cylinder's own slope by the engine speed", lambda: Line(own=(0,))),
             ("line, the load too", lambda: Line(use=LOAD_USE)),
             ("line, the engine speed alone", lambda: Line(use=(0,))), ("network", Network))
    for name, make in makes:
        rate, base = left_out(r, make)
        d = 1000.0 * (likelihood(r, rate) - likelihood(r, base))
        each = {int(c): float(d[r["capture"] == c].mean()) for c in np.unique(r["capture"]) if (r["capture"] == c).sum() >= 4 * VOICE_S / r["s"]}
        found[name] = {"gain": round(float(d.mean()), 3), "better_on": int(sum(v > 0 for v in each.values())), "of": len(each)}
        print(f"  {name:50s} {d.mean():+7.3f} thousandths of a nat a row; better on {found[name]['better_on']} of {len(each)} captures with {VOICE_S:.0f} s",
              file=out)
    line = Line().fit(r)
    w = doubt(r, Line, draws)
    lo, hi = np.percentile(w, 5, axis=0), np.percentile(w, 95, axis=0)
    print("  the line, fitted to them all (a number, and where nine of ten fits on the captures drawn anew put it):", file=out)
    for i, c in enumerate(CYLINDERS):
        print(f"    cylinder {c} at the centre: {math.exp(line.w[i]) * 10:.3f} knocks a 10 s ({math.exp(lo[i]) * 10:.3f} to {math.exp(hi[i]) * 10:.3f})",
              file=out)
    for j, col in enumerate(line.use):
        print(f"    {INPUTS[col]}: the rate x {math.exp(line.w[4 + j]):.2f} ({math.exp(lo[4 + j]):.2f} to {math.exp(hi[4 + j]):.2f})", file=out)
    if write:
        facts = {"what": "lab/knock.py: knocks a second at full throttle, the logarithm a line in the conditions",
                 "taught": list(TAUGHT), "held": list(HELD), "seconds": float((r["cyl"] == 0).sum() * r["s"]),
                 "knocks": [int(r["k"][r["cyl"] == i].sum()) for i in range(4)], "left_out": found,
                 "spans": [[round(a, 2), round(b, 2)] for a, b in spans(r)],
                 "carried": [[a, b, sec, None if lo_ is None else round(lo_, 2), None if hi_ is None else round(hi_, 2)]
                             for a, b, sec, lo_, hi_ in carried(r)],
                 "line": line.to_json(), "draws": [[round(float(v), 4) for v in row] for row in w]}
        with open(KEPT, "w") as f:
            json.dump(facts, f, indent=1)
            f.write("\n")
        print(f"  kept in {os.path.relpath(KEPT, os.path.dirname(HERE))}: {digest()}", file=out)
    return found, line


def ask(rpm, spark, intake, out=sys.stdout, path=KEPT):
    """The kept line's knocks a 10 s on each cylinder at a condition, with
    its doubt, and whether the rows learnt from hold that condition."""
    kept = Kept.read(path)
    rate, lo, hi = (v * 10 for v in kept.rates(condition(rpm, spark, intake)))
    every = np.array([m.predict(condition(rpm, spark, intake)).sum() * 10 for m in kept.draws])
    print(f"{rpm:,.0f} rpm, the spark {spark:.2f} deg, the intake air {intake:.0f} C (knocks a 10 s; nine of ten fits):", file=out)
    for i, cyl in enumerate(CYLINDERS):
        print(f"  cylinder {cyl}: {rate[i]:6.2f}  ({lo[i]:.2f} to {hi[i]:.2f}); the knock control's mean retard for it "
              f"{rate[i] / 10 * retard_area(rpm):.2f} degCA", file=out)
    print(f"  all four: {rate.sum():.2f}  ({np.percentile(every, 5):.2f} to {np.percentile(every, 95):.2f}); his limit {LIMIT}", file=out)
    outside = kept.outside(rpm, spark, intake)
    if outside:
        print(f"  ** NOT HELD by the rows learnt from -- {'; '.join(outside)}: the line carried on, a guess", file=out)
    return rate, lo, hi, outside


def retard_area(rpm):
    """What one knock costs its cylinder, degCA x s: the step (3.0 degCA,
    4.5 between 2,520 and 5,000 rpm) given back 0.75 degCA every `GIVE_S`
    (ecu/README.md, *Knock control*)."""
    steps = 6 if 2520 <= rpm < 5000 else 4
    return 0.75 * GIVE_S * steps * (steps + 1) / 2


def limit(intakes=(5.0, 15.0, 25.0), rpms=None, out=sys.stdout, path=KEPT, level=LIMIT):
    """The spark at which the four would be counted `level` knocks a 10 s,
    by the engine speed and the intake air, and each cylinder's own."""
    kept = Kept.read(path)
    rpms = rpms or [a for a, b, *_ in kept.d["carried"]] + [kept.d["carried"][-1][1]]
    print(f"the spark at which the knock control would count {level} knocks a 10 s on the four together, degrees before the dead "
          f"centre (where nine of ten fits put it)", file=out)
    print("     rpm   carried      " + "".join(f"{f'in air of {a:.0f} C':24s}" for a in intakes) + "each cylinder's own limit less the four's, 1 / 2 / 3 / 4", file=out)
    found = []
    for rpm in rpms:
        had = next(((lo, hi, sec) for a, b, sec, lo, hi in kept.d["carried"] if a <= rpm < b), (None, None, 0.0))
        cells, row = [], {"rpm": rpm}
        for air in intakes:
            s, lo, hi = kept.spark_at(rpm, air, level)
            mark = "*" if kept.outside(rpm, s, air) else " "
            cells.append(f"{s:5.1f}{mark}({lo:4.1f} to {hi:4.1f})      ")
            row[air] = (s, lo, hi, mark == "*")
        own = [kept.spark_at(rpm, intakes[0], level, c)[0] - row[intakes[0]][0] for c in CYLINDERS]
        row["own"] = own
        found.append(row)
        print(f"  {rpm:6,.0f}   " + (f"{had[0]:4.1f}-{had[1]:4.1f}" if had[0] is not None else "    -    ") + "    " + "".join(cells)
              + " / ".join(f"{v:+.1f}" for v in own), file=out)
    print("  * the line carried on past what the rows learnt from hold (the engine speed, the intake air, or the spark more than "
          f"{REACH:.1f} deg off what was carried there): a guess", file=out)
    print("  a cylinder's own limit: the spark at which it alone would be counted that many; the cylinders' slopes are one, so "
          "they stand as far apart at every speed", file=out)
    return found


def weigh(captures, out=sys.stdout, path=KEPT, model=None):
    """Captures' pulls beside the kept line, by the stretch of engine
    speed: the seconds, the spark and the air they carried, the knocks
    counted and foretold, and how far the spark stood from the limit's."""
    kept = model or Kept.read(path)
    r = rows(captures)
    one = r["cyl"] == 0
    rpm = r["x"][:, 0] * SCALE[0] + CENTRE[0]
    rate = kept.line.predict(r)
    every = np.array([m.predict(r) for m in kept.draws])
    print(f"captures {', '.join(str(c) for c in sorted(set(r['capture'].astype(int))))}: {one.sum() * r['s']:.0f} s of pulls from "
          f"{LOWEST:,.0f} rpm; knocks counted (foretold), cylinders 1 / 2 / 3 / 4", file=out)
    found = []
    for a, b in list(zip(BANDS, BANDS[1:])) + [(BANDS[0], BANDS[-1])]:
        m = (rpm >= a) & (rpm < b)
        sec = (m & one).sum() * r["s"]
        if not sec:
            continue
        kn = [int(r["k"][m & (r["cyl"] == i)].sum()) for i in range(4)]
        told = [float(rate[m & (r["cyl"] == i)].sum() * r["s"]) for i in range(4)]
        total = every[:, m].sum(axis=1) * r["s"]
        sp = float(np.mean(r["x"][m & one, 1]) * SCALE[1] + CENTRE[1])
        air = float(np.mean(r["x"][m & one, 2]) * SCALE[2] + CENTRE[2])
        lim = kept.spark_at(float(np.mean(rpm[m & one])), air)[0]
        found.append({"from": a, "to": b, "s": sec, "spark": sp, "intake": air, "knocks": kn, "foretold": told,
                      "low": float(np.percentile(total, 5)), "high": float(np.percentile(total, 95)), "limit": lim})
        print(f"  {a:5,.0f}-{b:5,.0f} rpm: {sec:5.0f} s, the spark {sp:4.1f} deg in air of {air:3.0f} C; "
              + " / ".join(f"{k} ({t:.1f})" for k, t in zip(kn, told))
              + f"; all four {sum(kn)} ({sum(told):.1f}; {np.percentile(total, 5):.1f} to {np.percentile(total, 95):.1f}), "
              f"{sum(kn) / sec * 10:.2f} a 10 s; the limit's spark {lim:4.1f}: {(sp - lim) / 0.75:+.1f} steps", file=out)
    return found


# --- the fuel's one step on file ---------------------------------------------------------

def _ratio(k1, s1, k0, s0):
    """(a rate after over a rate before, its 5th and 95th of a hundred):
    half a knock put to each count."""
    est = math.log((k1 + 0.5) / s1) - math.log((k0 + 0.5) / s0)
    sd = math.sqrt(1.0 / (k1 + 0.5) + 1.0 / (k0 + 0.5))
    return math.exp(est), math.exp(est - 1.645 * sd), math.exp(est + 1.645 * sd)


def fuel_step(t, last_before=LAST_BEFORE, out=sys.stdout):
    """What the one step of the fuel at full throttle on file did -- from
    release 9 cylinders 1 and 2 are fed what 3 and 4 always were, 3.1 %
    more: each cylinder's knocks and seconds before and after, the rate's
    ratio, and the knock sensor's level on 1 and on 2 less the mean of 3
    and 4's, each capture one voice. `t`: `pull.rows()` of the captures."""
    t = {k: v[t["rpm"] >= LOWEST] for k, v in t.items()}
    before = t["capture"] <= last_before
    found = {"knocks": {}, "level": {}}
    print(f"the fuel at full throttle moved once on file: cylinders 1 and 2 from 128 to 132 (+3.1 %) between `{last_before}` and the "
          f"next capture; 3 and 4 stood on 132", file=out)
    print(f"  from {LOWEST:,.0f} rpm: {before.sum() * pulls.ROW_S:.0f} s before, {(~before).sum() * pulls.ROW_S:.0f} s after", file=out)
    for c in CYLINDERS:
        k0, k1 = int(t[f"knock{c}"][before].sum()), int(t[f"knock{c}"][~before].sum())
        s0, s1 = max(before.sum() * pulls.ROW_S, 1e-9), max((~before).sum() * pulls.ROW_S, 1e-9)
        found["knocks"][c] = (k0, k1) + _ratio(k1, s1, k0, s0)
        print(f"  cylinder {c} ({'+3.1 %' if c in STEPPED else 'no change'}): {k0} knocks before, {k1} after; the rate x "
              f"{found['knocks'][c][2]:.2f} ({found['knocks'][c][3]:.2f} to {found['knocks'][c][4]:.2f})", file=out)
    for c in STEPPED:
        ctrl = [x for x in CYLINDERS if x not in STEPPED]
        est = math.log(found["knocks"][c][2]) - np.mean([math.log(found["knocks"][x][2]) for x in ctrl])
        sd = math.sqrt(sum(1.0 / (k + 0.5) for k in found["knocks"][c][:2])
                       + sum(1.0 / (k + 0.5) for x in ctrl for k in found["knocks"][x][:2]) / len(ctrl) ** 2)
        found["knocks"][f"{c} against the two unchanged"] = (math.exp(est), math.exp(est - 1.645 * sd), math.exp(est + 1.645 * sd))
        print(f"  cylinder {c}'s ratio over the unchanged two's: x {math.exp(est):.2f} ({math.exp(est - 1.645 * sd):.2f} to "
              f"{math.exp(est + 1.645 * sd):.2f})", file=out)
    # the sensor's level: each stepped cylinder's less the unchanged two's, the engine speed's part taken out
    L = {c: np.log(np.maximum(t[f"level{c}"], 1e-3)) for c in CYLINDERS}
    ok = ~np.isnan(np.stack(list(L.values()), axis=1)).any(axis=1)
    band = np.floor(t["rpm"] / 300.0)
    slope = level_by_spark(t)
    for c in STEPPED:
        d = L[c] - (L[3] + L[4]) / 2.0
        for b in np.unique(band[ok]):
            m = ok & (band == b)
            d[m] -= d[m].mean()
        voice = {w: np.array([d[ok & (t["capture"] == cap) & (before == w)].mean() for cap in np.unique(t["capture"][ok & (before == w)])
                              if (ok & (t["capture"] == cap)).sum() >= 2 * VOICE_S / 4]) for w in (True, False)}
        if min(len(voice[True]), len(voice[False])) < 2:
            continue
        est = float(voice[False].mean() - voice[True].mean())
        sd = math.sqrt(voice[False].var(ddof=1) / len(voice[False]) + voice[True].var(ddof=1) / len(voice[True]))
        found["level"][c] = (est, sd, est / slope[c] if slope[c] else float("nan"), sd / slope[c] if slope[c] else float("nan"))
        print(f"  the knock sensor's level on cylinder {c} less 3 and 4's: {100 * est:+.1f} % (+-{100 * sd:.1f}; {len(voice[True])} captures "
              f"before, {len(voice[False])} after) -- as {abs(est / slope[c]):.1f} deg of spark {'later' if est / slope[c] < 0 else 'earlier'} "
              f"would move it (+-{sd / slope[c]:.1f})", file=out)
    return found


def level_by_spark(t):
    """{cylinder: the knock sensor's level's rise a degree of spark, as a
    share of itself}: within a capture and 300 rpm, the intake air's part
    taken out beside it."""
    ok = ~np.isnan(t["spark_all"]) & ~np.isnan(t["intake"])
    for c in CYLINDERS:
        ok &= ~np.isnan(t[f"level{c}"])
    grp = t["capture"] * 100 + np.floor(t["rpm"] / 300.0)

    def demean(v):
        v = v.astype(np.float64).copy()
        for g in np.unique(grp[ok]):
            m = ok & (grp == g)
            v[m] -= v[m].mean()
        return v[ok]
    A = np.stack([demean(t["spark_all"]), demean(t["intake"])], axis=1)
    out = {}
    for c in CYLINDERS:
        co, *_ = np.linalg.lstsq(A, demean(np.log(np.maximum(t[f"level{c}"], 1e-3))), rcond=None)
        out[c] = float(co[0])
    return out


# --- the retard and the roughness --------------------------------------------------------

def rough_by_retard(t, draws=300, seed=0):
    """(B, its error): B[i, j] the units of the ECU's roughness cylinder
    `CYLINDERS[j]` reads more for a degree of the knock control's retard
    on `CYLINDERS[i]` -- rows of full throttle from `LOWEST`, within a
    capture and 300 rpm, all four retards at once; the error by the
    captures drawn anew. `t`: `pull.rows()`."""
    m = t["rpm"] >= LOWEST
    for c in CYLINDERS:
        m &= (t[f"seen{c}"] >= 1) & ~np.isnan(t[f"retard{c}"])
    t = {k: v[m] for k, v in t.items()}
    R = np.stack([t[f"retard{c}"] for c in CYLINDERS], axis=1).astype(np.float64)
    Y = np.stack([t[f"rough{c}"] for c in CYLINDERS], axis=1).astype(np.float64)
    held = (R > 0.05).sum(axis=0)
    grp = t["capture"] * 100 + np.floor(t["rpm"] / 300.0)
    for g in np.unique(grp):
        w = grp == g
        R[w] -= R[w].mean(axis=0)
        Y[w] -= Y[w].mean(axis=0)
    B, *_ = np.linalg.lstsq(R, Y, rcond=None)
    rng = np.random.default_rng(seed)
    caps = np.unique(t["capture"])
    where = {c: np.flatnonzero(t["capture"] == c) for c in caps}
    again = []
    for _ in range(draws):
        idx = np.concatenate([where[c] for c in rng.choice(caps, len(caps))])
        again.append(np.linalg.lstsq(R[idx], Y[idx], rcond=None)[0])
    return B, np.std(again, axis=0), int(m.sum()), held


def report_rough(captures, out=sys.stdout):
    t = pull.rows(captures)
    B, err, n, held = rough_by_retard(t)
    print(f"the ECU's roughness by the knock control's retard: {n * pulls.ROW_S:.0f} s of full throttle from {LOWEST:,.0f} rpm, within a "
          f"capture and 300 rpm", file=out)
    print("  units of roughness a degree of retard (+: reads weaker); a row the cylinder retarded, a column the cylinder read, 1 / 2 / 3 / 4", file=out)
    for i, c in enumerate(CYLINDERS):
        print(f"    retard on {c} ({held[i] * pulls.ROW_S:4.0f} s with any): " + "   ".join(f"{B[i, j]:+.2f} +-{err[i, j]:.2f}" for j in range(4)), file=out)
    return B, err


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("rows")
    p = sub.add_parser("teach")
    p.add_argument("--write", action="store_true")
    p = sub.add_parser("ask")
    p.add_argument("--rpm", type=float, required=True)
    p.add_argument("--spark", type=float, required=True)
    p.add_argument("--intake", type=float, default=10.0)
    p = sub.add_parser("limit")
    p.add_argument("--intake", type=float, nargs="+", default=[5.0, 15.0, 25.0])
    p.add_argument("--knocks", type=float, default=LIMIT, help="knocks a 10 s on the four together (his limit)")
    p = sub.add_parser("weigh")
    p.add_argument("captures", nargs="+", type=int)
    p = sub.add_parser("fuel")
    p.add_argument("captures", nargs="*", type=int)
    p = sub.add_parser("rough")
    p.add_argument("captures", nargs="*", type=int)
    args = ap.parse_args(argv)
    if args.cmd == "rows":
        report_rows(TAUGHT)
    elif args.cmd == "teach":
        teach(write=args.write)
    elif args.cmd == "ask":
        ask(args.rpm, args.spark, args.intake)
    elif args.cmd == "limit":
        limit(tuple(args.intake), level=args.knocks)
    elif args.cmd == "weigh":
        weigh(args.captures)
    elif args.cmd == "fuel":
        fuel_step(pull.rows(args.captures or TAUGHT))
    else:
        report_rough(args.captures or TAUGHT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
