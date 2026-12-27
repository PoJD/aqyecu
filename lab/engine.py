#!/usr/bin/env python3
"""An engine with a memory: the air and the engine speed, pass after pass.

Step 3 of docs/proposals.md's F15. Step 2's network knows the air of a
steady state. This one is called once a pass, 10 ms, with a memory
(`gru.py`), and is asked for what the engine does next:

    what it is given, each pass
      the ECU's orders, of this pass       the spark, the lambda controller, whether the loop is
                                           closed, whether the injection is cut (`ORDERS`)
      the driver's, the road's, the        the plate, whether the driveline is closed, the road
      weather's, of the next pass          speed, the coolant, the intake air, the supply (`GIVEN`)
      the engine speed                     its own answer of the pass before -- or the road's,
                                           while the driveline is closed
    what it answers, for the next pass
      the air                              step 2's steady answer for that plate, speed and intake
                                           air, and what the memory adds to it
      the engine speed                     a step from the speed it was given

**The engine speed is the engine's own only while the driveline is open**
(`series.py`): standing, the clutch down, out of gear. In a gear the road
turns the engine, the speed is given, and the model is not asked for it.

**Running free.** One pass ahead, "the same as a pass ago" is all but right
and says nothing. A model of an engine is of use when it is let go: after a
second in which it is shown the measured speed (the memory fills), it gets
its own answer back, pass after pass, and what it is off by adds up. The
score is that: 30 s at a time on drives it never saw, the miss by how long
ago the speed was last given to it (`judge()`).

**Beside it, on the same passes** (`score`): *nothing changes* (the air and
the speed as last given), *a line* (the air a weighted sum of the inputs,
the speed's step another, both least squares one pass ahead, then run free
the same way), *step 2's network* with the measured speed (the air alone,
no memory), the kept cell *with its memory wiped* before every pass, and the
same cell *taught one pass ahead only* (as `teach.py --one-pass` scored it).

**What an input the model never saw move does** (`ac`): on no capture it
learnt from was the A/C's compressor on; through half of `132`, one of the
four it is held to, it is. So the compressor is not an input -- a column that was 0 throughout
and is 1 one day multiplies whatever weight the training left on it -- and
its passes are scored apart. Every other input is held to the range it was
shown in, as step 2's (`low`, `high`).

**What it knows of cause** (`nudge`): the recordings are of an engine the
ECU holds -- a speed that sags is answered with spark and air within a
stroke, so in every recording more spark stands beside a speed that was
low. A network learns what foretells, not what causes. `nudge` asks the
kept model what the ECU never did: the same warm idle again with the spark
3 deg earlier and nothing answering, and reads which way the speed goes
(the twin's figures say up, some 10 rpm a degree: `twin_says()`). **The
kept model says down**, by the stabiliser's own line read backwards
(`regulator()`; `lab/README.md`, *Step 3*): it is no engine to put under an
ECU's program.

    python lab/engine.py score [--tables DIR]         # the kept model and its rivals on the four held-out captures
    python lab/engine.py run 132 --at 600 [--seconds 30] [--csv FILE]   # one free run beside the car
    python lab/engine.py nudge [--spark 3] [--plate 0.434]
    python lab/teach.py [--write]                     # the learning, PyTorch's (a quarter of an hour of four processors)

`lab/engine-net.json` keeps the model: the cell, the two answers' weights,
the scales, the range shown, step 2's network as it stood, and the score."""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import airnet  # noqa: E402
import gru  # noqa: E402
import net as netlib  # noqa: E402
import series  # noqa: E402
import tables  # noqa: E402

KEPT = os.path.join(HERE, "engine-net.json")
#: The ECU's, of the pass; the driver's, the road's and the weather's, of the
#: next. `lplate` is the plate's logarithm: a degree at the idle is not a
#: degree at half throttle.
ORDERS = ("spark", "lam", "loop", "cut")
GIVEN = ("plate", "lplate", "closed", "kmh", "coolant", "intake", "supply")
#: The captures held out, step 2's.
TEST = airnet.TEST
#: Captures with no series: the engine never ran six seconds on end.
STOPPED = (117, 118, 131, 133)
#: The cell's width: the numbers it hands itself from pass to pass.
WIDTH = 32
#: A free run: passes with the measured speed shown first, passes judged.
WARM, FREE = 100, 3000
#: The miss by how long ago the speed was last given, passes.
SINCE = ((0, 100), (100, 500), (500, 3000))
#: Under this engine speed, standing, the idle is calm; the rest of the open
#: driveline is lively -- arrivals, changes of gear, the clutch slipping.
CALM_RPM, STANDING_KMH = 1000.0, 3.0
PASS_S = tables.PASS_S


# --- a series as what the model is fed and asked ---------------------------------

def columns(s):
    """A series as arrays, a row a pass:

    y       (T, 2)    the logarithms of the air and of the engine speed
    x       (T-1, n)  the orders of pass t and what is given of pass t + 1, raw
    steady  (T-1, 2)  the plate and the intake air of pass t + 1: step 2's inputs beside the speed
    asked   (T, 2)    where each answer is scored: heard, and for the speed the driveline open
    closed  (T,)
    kind    (T, 3)    standing; the calm idle; the A/C's compressor on"""
    lplate = np.log(np.maximum(s["plate"], 0.4))
    got = dict(s, lplate=lplate)
    y = np.stack([np.log(np.maximum(s["air"], 0.3)), np.log(s["rpm"])], 1)
    x = np.stack([got[n][:-1] for n in ORDERS] + [got[n][1:].astype(np.float64) for n in GIVEN], 1)
    closed = s["closed"].astype(bool)
    standing = np.nan_to_num(s["kmh"]) < STANDING_KMH
    return {"y": y, "x": x, "steady": np.stack([s["plate"][1:], s["intake"][1:]], 1),
            "asked": np.stack([s["air_heard"], s["rpm_heard"] & ~closed], 1), "closed": closed,
            "kind": np.stack([standing, standing & (s["rpm"] < CALM_RPM), s["ac"] > 0], 1), "t": s["t"]}


def windows(cols, length, stride):
    """Every window of `length` passes, `stride` apart, of a list of
    `columns()`: {name: (windows, length (+ 1), ...)}. A window has one row
    more of `y`, `asked`, `closed`, `kind` and `t` than of `x`: the pass it
    starts from."""
    out = {k: [] for k in ("y", "x", "steady", "asked", "closed", "kind", "t")}
    for c in cols:
        for a in range(0, len(c["y"]) - length - 1, stride):
            for k in ("y", "asked", "closed", "kind", "t"):
                out[k].append(c[k][a:a + length + 1])
            out["x"].append(c["x"][a:a + length])
            out["steady"].append(c["steady"][a:a + length])
    return {k: np.stack(v) if v else np.zeros((0,)) for k, v in out.items()}


def of(captures, tables_dir=None):
    """`columns()` of every series of the captures named."""
    return [columns(s) for n in captures for s in series.of(str(n), tables_dir)]


def learnt_from():
    """The captures learnt from: release 10's and 11's that are not the
    test's and have the engine running (on `STOPPED` it never does)."""
    return [n for ns in tables.RELEASES.values() for n in ns if n not in TEST and n not in STOPPED]


# --- the model, as numpy runs it ------------------------------------------------

class Engine:
    """The kept model. Everything a call needs is here; nothing is learnt."""
    name = "the cell, taught running free"

    def __init__(self, cell, W, b, x_mean, x_spread, low, high, y_mean, y_spread, steady):
        f = lambda v: np.asarray(v, dtype=np.float64)       # noqa: E731
        self.cell, self.W, self.b = cell, f(W), f(b)
        self.x_mean, self.x_spread, self.low, self.high = f(x_mean), f(x_spread), f(low), f(high)
        self.y_mean, self.y_spread = f(y_mean), f(y_spread)
        self.steady = steady

    def weights(self):
        return self.cell.weights() + self.W.size + self.b.size

    def inside(self, x):
        """Which rows of raw inputs stand inside what the model was shown."""
        return np.all((x >= self.low) & (x <= self.high), axis=-1)

    def start(self, rows=1):
        return self.cell.start(rows)

    def step(self, h, speed, x, steady):
        """One pass: the state `h` (rows, width), the logarithm of the
        engine speed as given (rows,), the raw inputs `x` (rows, n) and
        step 2's two (rows, 2). Returns the new state, and the logarithms of
        the air and of the engine speed of the next pass."""
        still = np.log(self.steady.predict(np.column_stack([steady[:, 0], np.exp(speed), steady[:, 1]]))[:, 0])
        z = np.column_stack([(speed - self.y_mean[1]) / self.y_spread[1], (still - self.y_mean[0]) / self.y_spread[0],
                             (np.clip(x, self.low, self.high) - self.x_mean) / self.x_spread])
        h = self.cell.step(z, h)
        o = h @ self.W.T + self.b
        return h, still + o[:, 0], speed + o[:, 1]

    def run(self, w, free_from=WARM, change=None, forget=False):
        """The windows `w` foretold: (windows, length, 2), the logarithms of
        the air and the speed of passes 1 to length. To `free_from` the
        speed given is the measured one; from then on the model's own,
        except where the driveline is closed. `change(t, x, steady)`, if
        given, may alter a pass's inputs before they are used; `forget`
        wipes the memory before every pass."""
        y, closed = w["y"], w["closed"]
        h, speed, out = self.start(len(y)), y[:, 0, 1].copy(), []
        for t in range(w["x"].shape[1]):
            x, steady = w["x"][:, t], w["steady"][:, t]
            if change is not None:
                x, steady = change(t, x, steady)
            h, air, nxt = self.step(self.start(len(y)) if forget else h, speed, x, steady)
            out.append(np.stack([air, nxt], 1))
            speed = y[:, t + 1, 1].copy() if t + 1 < free_from else np.where(closed[:, t + 1], y[:, t + 1, 1], nxt)
        return np.stack(out, 1)

    def to_json(self):
        r = lambda a: [float(f"{v:.6g}") for v in np.ravel(a)]      # noqa: E731
        return {"orders": list(ORDERS), "given": list(GIVEN), "width": self.cell.width,
                "cell": self.cell.to_json(), "W": [r(row) for row in self.W], "b": r(self.b),
                "x_mean": r(self.x_mean), "x_spread": r(self.x_spread), "low": r(self.low), "high": r(self.high),
                "y_mean": r(self.y_mean), "y_spread": r(self.y_spread),
                "steady": {"net": self.steady.net.to_json(), "low": r(self.steady.low), "high": r(self.steady.high)}}

    @classmethod
    def from_json(cls, d):
        if tuple(d["orders"]) != ORDERS or tuple(d["given"]) != GIVEN:
            raise SystemExit("the kept model was taught other inputs than this code feeds: teach it again (lab/teach.py)")
        steady = airnet.Air(netlib.Net.from_json(d["steady"]["net"]), d["steady"]["low"], d["steady"]["high"])
        return cls(gru.Cell.from_json(d["cell"]), d["W"], d["b"], d["x_mean"], d["x_spread"], d["low"], d["high"],
                   d["y_mean"], d["y_spread"], steady)

    @classmethod
    def kept(cls, path=KEPT):
        with open(path, encoding="utf-8") as fh:
            return cls.from_json(json.load(fh)["engine"])


# --- its rivals -------------------------------------------------------------------

class Nothing:
    """Nothing changes: the air as it was when the run was let go, the
    speed as it was when last given."""
    name = "nothing changes"

    def run(self, w, free_from=WARM, change=None):
        y, closed = w["y"], w["closed"]
        out = np.repeat(y[:, free_from:free_from + 1], w["x"].shape[1], axis=1)
        out[:, :free_from] = y[:, :free_from]
        speed = y[:, free_from, 1].copy()
        for t in range(free_from, w["x"].shape[1]):
            speed = np.where(closed[:, t + 1], y[:, t + 1, 1], speed)
            out[:, t, 1] = speed
        return out


class Line:
    """The air a weighted sum of the inputs and the speed; the speed's step
    another. Both by least squares on the passes learnt from, one pass
    ahead; then run free as the cell is."""
    name = "a line"

    def __init__(self, cols, scales):
        self.x_mean, self.x_spread, self.low, self.high, self.y_mean, self.y_spread = scales
        F, air, step, has_air, has_step = [], [], [], [], []
        for c in cols:
            F.append(self._rows(c["y"][:-1, 1], c["x"]))
            air.append(c["y"][1:, 0])
            step.append(c["y"][1:, 1] - c["y"][:-1, 1])
            has_air.append(c["asked"][1:, 0])
            has_step.append(c["asked"][1:, 1] & c["asked"][:-1, 1])
        F, air, step, has_air, has_step = map(np.concatenate, (F, air, step, has_air, has_step))
        self.for_air = np.linalg.lstsq(F[has_air], air[has_air], rcond=None)[0]
        self.for_step = np.linalg.lstsq(F[has_step], step[has_step], rcond=None)[0]
        self.numbers = self.for_air.size + self.for_step.size

    def _rows(self, speed, x):
        return np.column_stack([(speed - self.y_mean[1]) / self.y_spread[1],
                                (np.clip(x, self.low, self.high) - self.x_mean) / self.x_spread, np.ones(len(x))])

    def run(self, w, free_from=WARM, change=None):
        y, closed = w["y"], w["closed"]
        speed, out = y[:, 0, 1].copy(), []
        for t in range(w["x"].shape[1]):
            f = self._rows(speed, w["x"][:, t])
            nxt = np.clip(speed + f @ self.for_step, math.log(300.0), math.log(8000.0))
            out.append(np.stack([f @ self.for_air, nxt], 1))
            speed = y[:, t + 1, 1].copy() if t + 1 < free_from else np.where(closed[:, t + 1], y[:, t + 1, 1], nxt)
        return np.stack(out, 1)


class Forgetful:
    """The kept model with its memory wiped before every pass: what the
    same weights are worth without what they remember."""
    name = "the same cell, its memory wiped every pass"

    def __init__(self, model):
        self.model = model

    def run(self, w, free_from=WARM, change=None):
        return self.model.run(w, free_from, change, forget=True)


class Steady:
    """Step 2's network with the measured speed: the air alone, no memory."""
    name = "step 2's network, the measured speed"

    def __init__(self, air):
        self.air = air

    def run(self, w, free_from=WARM, change=None):
        y = w["y"]
        out = y[:, 1:].copy()
        rows = np.column_stack([w["steady"][..., 0].ravel(), np.exp(y[:, 1:, 1]).ravel(), w["steady"][..., 1].ravel()])
        out[..., 0] = np.log(self.air.predict(rows)[:, 0]).reshape(out.shape[:2])
        return out


# --- the score ----------------------------------------------------------------------

def missed(model, w, free_from=WARM):
    """What `judge()` counts, pass by pass, over the windows `w` each run
    free from `free_from`: (the miss (windows, passes, 2), the air's and the
    speed's, the difference of the logarithms times 100; asked, the same
    shape -- heard, after the run was let go, and for the speed the
    driveline open; kind (windows, passes, 3), `columns()`'; since
    (windows, passes), the passes since the speed was last given)."""
    got = model.run(w, free_from)
    miss = np.abs(got - w["y"][:, 1:]) * 100.0
    asked = w["asked"][:, 1:].copy()
    asked[:, :free_from] = False
    kind = w["kind"][:, 1:]
    given = w["closed"][:, 1:].copy()
    given[:, :free_from] = True
    since, run = np.zeros(given.shape, dtype=np.int32), np.zeros(len(given), dtype=np.int32)
    for t in range(given.shape[1]):
        run = np.where(given[:, t], 0, run + 1)
        since[:, t] = run
    return miss, asked, kind, since


def judge(model, w, free_from=WARM):
    """{what: (the median miss in per cent, its 90th percentile, passes)}
    over the windows `w`, each run free from `free_from`:

    ("air", "moving" | "standing")                      the air, every pass heard
    ("speed", "calm" | "lively", passes since given)    the engine speed with the driveline open,
                                                        by how long ago it was last given (`SINCE`)

    and the same with " A/C" after the kind for the passes with the
    compressor on. A miss is the difference of the logarithms, times 100."""
    miss, asked, kind, since = missed(model, w, free_from)
    out = {}

    def put(key, values):
        out[key] = ((round(float(np.median(values)), 2), round(float(np.percentile(values, 90)), 2), int(len(values)))
                    if len(values) else (None, None, 0))

    for ac in (False, True):
        tag = " A/C" if ac else ""
        for standing, name in ((False, "moving"), (True, "standing")):
            put(("air", name + tag), miss[..., 0][asked[..., 0] & (kind[..., 0] == standing) & (kind[..., 2] == ac)])
        for calm, name in ((True, "calm"), (False, "lively")):
            for a, b in SINCE:
                put(("speed", name + tag, a),
                    miss[..., 1][asked[..., 1] & (kind[..., 1] == calm) & (kind[..., 2] == ac) & (since > a) & (since <= b)])
    return out


def as_rows(score):
    """`judge()`'s answer with keys a JSON file can hold."""
    return {" ".join(map(str, k)): list(v) for k, v in score.items()}


def from_rows(rows):
    """`as_rows()` back."""
    out = {}
    for k, v in rows.items():
        what, rest = k.split(" ", 1)
        if what == "speed":
            kind, since = rest.rsplit(" ", 1)
            out[(what, kind, int(since))] = tuple(v)
        else:
            out[(what, rest)] = tuple(v)
    return out


def table(scores, out=sys.stdout, ac=False):
    """Models side by side: {name: `judge()`'s}."""
    tag = " A/C" if ac else ""
    cell = lambda v: "      -     " if v[0] is None else f"{v[0]:5.1f} {v[1]:6.1f}"     # noqa: E731
    heads = ["air moving", "air standing"] + [f"{k} {a * PASS_S:g}-{b * PASS_S:g} s" for k in ("calm", "lively")
                                              for a, b in SINCE]
    print(f"{'the median miss and its 90th percentile, %' + (', the compressor on' if ac else ''):45s}"
          + "".join(f"{h:>16s}" for h in heads), file=out)
    for name, s in scores.items():
        cells = [s[("air", "moving" + tag)], s[("air", "standing" + tag)]]
        cells += [s[("speed", k + tag, a)] for k in ("calm", "lively") for a, _ in SINCE]
        skip = name.startswith("step 2")
        print(f"{name:45s}" + "".join(f"{cell(v) if not (skip and i > 1) else '':>16s}" for i, v in enumerate(cells)),
              file=out)
    first = next(iter(scores.values()))
    counts = [first[("air", "moving" + tag)][2], first[("air", "standing" + tag)][2]]
    counts += [first[("speed", k + tag, a)][2] for k in ("calm", "lively") for a, _ in SINCE]
    print(f"{'passes':45s}" + "".join(f"{c:>16,}" for c in counts), file=out)


def scales_of(cols):
    """The inputs' mean, spread and range and the answers' mean and spread,
    from the passes learnt from."""
    x = np.concatenate([c["x"] for c in cols])
    y = np.concatenate([c["y"] for c in cols])
    return x.mean(0), x.std(0) + 1e-9, x.min(0), x.max(0), y.mean(0), y.std(0)


def score(tables_dir=None, out=sys.stdout, more=None):
    """The kept model and its rivals on the held-out captures."""
    with open(KEPT, encoding="utf-8") as fh:
        kept = json.load(fh)
    model = Engine.from_json(kept["engine"])
    train = of(kept["learnt_from"], tables_dir)
    w = windows(of(kept["tested_on"], tables_dir), WARM + FREE, FREE)
    rivals = [Nothing(), Line(train, scales_of(train)), Steady(model.steady), Forgetful(model)] + list(more or []) + [model]
    scores = {m.name: judge(m, w) for m in rivals}
    for name, was in kept["score"].items():             # a model scored when it was taught and not kept
        if name not in scores:
            scores[name + " *"] = from_rows(was)
    print(f"{len(w['y'])} free runs of {FREE * PASS_S:.0f} s on {', '.join(map(str, kept['tested_on']))}, each after "
          f"{WARM * PASS_S:.0f} s shown the measured speed", file=out)
    table(scores, out)
    table(scores, out, ac=True)
    if any(name.endswith(" *") for name in scores):
        print("* as scored when it was taught: the model itself was not kept", file=out)
    return scores


# --- one run beside the car -----------------------------------------------------------

def one_run(capture, at, seconds, tables_dir=None, model=None):
    """A free run of `seconds` from `at` s of a capture: (t, the car's air
    and speed, the model's, the driveline closed), each a row a pass."""
    model = model or Engine.kept()
    n = WARM + int(round(seconds / PASS_S))
    for c in of([capture], tables_dir):
        a = int(np.searchsorted(c["t"], at)) - WARM
        if c["t"][0] <= at and a >= 0 and a + n + 1 <= len(c["y"]):
            w = {k: v[None, a:a + n + (0 if k in ("x", "steady") else 1)] for k, v in c.items()}
            got = model.run(w)[0]
            return w["t"][0, 1:], np.exp(w["y"][0, 1:]), np.exp(got), w["closed"][0, 1:]
    raise SystemExit(f"{capture}: no series holds {at:g} s with a second before it and {seconds:g} s after")


# --- what it knows of cause -----------------------------------------------------------

def twin_says(spark, by, rpm=795.0, flow=2.76):
    """rpm the idle would gain from `by` deg more spark with nothing
    answering, by the twin's figures (ecu/m59loop.py's `CAR`; *reasoned*):
    the air through the plate stays, so a faster engine draws less a stroke,
    and the speed settles where the burns' work is what it was -- the work
    by the charge `work x (charge - m0)`, by the spark `turned()`."""
    sys.path.insert(1, os.path.join(tables.ROOT, "ecu"))
    import m59loop
    charge = flow * 1e3 / (rpm / 30.0)                   # mg a burn
    m0 = m59loop.CAR["m0"]
    gain = m59loop.turned(spark + by) / m59loop.turned(spark)
    return rpm * charge / (m0 + (charge - m0) / gain) - rpm


def nudge(model, w, name, by, at=WARM + 200):
    """The windows run free twice: as recorded, and with the input `name`
    moved by `by` from pass `at` on, nothing else answering. Returns what
    the second run has more than the first, per cent: the air and the speed,
    (windows, passes)."""
    where = (ORDERS + GIVEN).index(name)

    def change(t, x, steady):
        if t < at:
            return x, steady
        x, steady = x.copy(), steady.copy()
        x[:, where] += by
        if name == "plate":
            steady[:, 0] += by
            x[:, (ORDERS + GIVEN).index("lplate")] = np.log(np.maximum(steady[:, 0], 0.4))
        return x, steady

    return (model.run(w, change=change) - model.run(w)) * 100.0


def calm_idle(w):
    """The windows that are a calm warm standing idle throughout, the A/C
    off and the coolant at 80 degC and over."""
    coolant = w["x"][..., (ORDERS + GIVEN).index("coolant")]
    return np.flatnonzero(w["kind"][..., 1].all(1) & ~w["kind"][..., 2].any(1) & (coolant.min(1) >= 80.0))


def regulator(w):
    """The ECU's idle stabiliser as calm idles `w` show it: degrees of spark
    for every rpm the speed stands over its stretch's mean (the slope of a
    line, each stretch less its own means), and how many passes it is of."""
    rpm = np.exp(w["y"][:, :-1, 1])
    spark = w["x"][:, :, ORDERS.index("spark")]
    rpm, spark = rpm - rpm.mean(1, keepdims=True), spark - spark.mean(1, keepdims=True)
    return float((rpm * spark).sum() / (rpm * rpm).sum()), int(rpm.size)


def nudges(model, tables_dir=None, spark=3.0, plate=0.434, captures=TEST, out=sys.stdout, cols=None):
    """What the model says of a spark and of a plate nobody answered."""
    w = windows(cols or of(captures, tables_dir), WARM + 1000, 1000)
    calm = calm_idle(w)
    w = {k: v[calm] for k, v in w.items()}
    at = WARM + 200
    rpm = float(np.exp(w["y"][:, at, 1]).mean())
    was = float(w["x"][:, at, ORDERS.index("spark")].mean())
    print(f"{len(calm)} calm warm idles of 10 s on {', '.join(map(str, captures))} ({rpm:.0f} rpm, the spark at {was:.1f} deg), "
          f"each run free twice: as recorded, and with one input moved from 2 s on", file=out)
    found = {}
    for name, by, unit in (("spark", spark, "deg"), ("plate", plate, "deg")):
        more = nudge(model, w, name, by, at)
        speed = lambda a, b: more[:, at + a:at + b, 1].mean(1) / 100.0 * rpm        # noqa: E731
        air = more[:, at + 100:at + 300, 0].mean(1)
        first, later = speed(50, 150), speed(400, 800)
        found[name] = {"by": by, "rpm_1s": round(float(first.mean()), 1), "rpm_6s": round(float(later.mean()), 1),
                       "up_share": round(float(np.mean(later > 0)), 2), "air_pct": round(float(air.mean()), 2)}
        print(f"  the {name} {by:+g} {unit}: the speed {first.mean():+.1f} rpm after a second "
              f"(the runs between {np.percentile(first, 10):+.1f} and {np.percentile(first, 90):+.1f}), "
              f"{later.mean():+.1f} after six; up on {100 * np.mean(later > 0):.0f} % of the runs; the air {air.mean():+.1f} %",
              file=out)
    says = twin_says(was, spark, rpm)
    found["twin_rpm"] = round(says, 1)
    print(f"  by the twin's figures {spark:+g} deg of spark there, nothing answering, is {says:+.0f} rpm (reasoned)", file=out)
    slope, n = regulator(w)
    found["recorded_deg_per_rpm"] = round(slope, 4)
    print(f"  in these recordings the ECU's stabiliser has the spark {-slope:.3f} deg earlier for every rpm the speed is down "
          f"({n:,} passes): read backwards, {1 / slope:+.1f} rpm a degree -- the model's {found['spark']['rpm_1s'] / spark:+.1f}",
          file=out)
    return found


def shown_run(capture, at, seconds, tables_dir=None, model=None, csv=None, out=sys.stdout):
    """One free run beside the car, some thirty lines of it."""
    t, car, model, closed = one_run(capture, at, seconds, tables_dir, model)
    t, car, model, closed = t[WARM:], car[WARM:], model[WARM:], closed[WARM:]
    if csv:
        with open(csv, "w", encoding="utf-8") as fh:
            fh.write("t,air,air_model,rpm,rpm_model,closed\n")
            for k in range(len(t)):
                fh.write(f"{t[k]:.2f},{car[k, 0]:.3f},{model[k, 0]:.3f},{car[k, 1]:.1f},{model[k, 1]:.1f},{int(closed[k])}\n")
    print(f"{capture} from {at:g} s, free for {seconds:g} s after a second shown the measured speed", file=out)
    print("      s   the car's air  the model's   the car's rpm  the model's   driveline", file=out)
    for k in range(0, len(t), max(1, len(t) // 30)):
        print(f"  {t[k] - at:5.1f}   {car[k, 0]:9.2f}     {model[k, 0]:9.2f}   {car[k, 1]:10.0f}    {model[k, 1]:9.0f}   "
              f"{'closed' if closed[k] else 'open'}", file=out)
    miss = np.abs(np.log(model / car)) * 100.0
    print(f"the median miss: the air {np.median(miss[:, 0]):.1f} %, the speed where the driveline is open "
          + (f"{np.median(miss[~closed, 1]):.1f} %" if (~closed).any() else "- (closed throughout)"), file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score", help="the kept model and its rivals on the held-out captures")
    p.add_argument("--tables")
    p = sub.add_parser("run", help="one free run beside the car")
    p.add_argument("capture")
    p.add_argument("--at", type=float, required=True, help="s from the capture's first frame")
    p.add_argument("--seconds", type=float, default=30.0)
    p.add_argument("--csv", help="every pass: t, the car's air and speed, the model's, the driveline")
    p.add_argument("--tables")
    p = sub.add_parser("nudge", help="what the model says of a spark and a plate nobody answered")
    p.add_argument("--spark", type=float, default=3.0)
    p.add_argument("--plate", type=float, default=0.434)
    p.add_argument("--tables")
    args = ap.parse_args(argv)
    if args.cmd == "score":
        score(args.tables)
    elif args.cmd == "nudge":
        nudges(Engine.kept(), args.tables, args.spark, args.plate)
    else:
        shown_run(args.capture, args.at, args.seconds, args.tables, csv=args.csv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
