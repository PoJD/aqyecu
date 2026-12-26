#!/usr/bin/env python3
"""The crank's law written, the burn learnt: an engine that answers a cause
the right way.

Step 4 of docs/proposals.md's F15, its first way. Step 3's cell learnt
everything, and learnt the ECU's regulator with it: an earlier spark that
nothing answers and it has the speed fall (`engine.py nudge`). Here what is
known of an engine is **written**, and a network learns only what is not:

    written (the twin's own figures, `ecu/m59loop.py`'s `CAR`, summed over a burn)
      the manifold      what comes through the plate fills it, what the cylinders draw empties it:
                        its pressure makes the charge of a burn, mg
      the crank         a burn's work, less the gas exchange, the compression and the friction,
                        is what the half turn gains or loses: J dw/dt = that / pi
      the spark         the share of the best work a spark gives: the twin's curve, which is the
                        car's own -- the idle's air on five images with five sparks, 9.6 to -4.4 deg;
                        its bend past 10.2 deg inside the twin's own range alone
      the fuel cut      a burn with no fuel gives no work
    learnt (a network of two inputs, the engine speed and the coolant, `Burn`)
      the work a mg     of the charge over the twin's threshold: the twin's 2.441 J, times what the
                        network says, 0.61 to 1.65 -- **more air is never less work**
      a loss            J a burn the twin's friction does not have, or has too much of: its change
                        with the speed and with a cold engine

**The network starts as the twin** (its last layer at nought) and is asked
only where the twin is not to be believed: over 900 rpm, or colder than
80 degC (`away()`). It is given nothing the ECU orders -- the spark and the
air reach the crank only through the written law.

**Why it is not asked at the warm idle.** The first network taught here
was: free at every speed, 42 weights, the law written round it. It took the
work of a mg down to a twentieth of the twin's and put a source of 50 to 78
J a burn in its place that depends on the speed alone -- an engine that
holds its speed whatever the air and the spark, +5 rpm for 3 deg of spark
where the law untaught gives +39. **A recording of a held idle rewards that
every time**: the ECU moves the air and the spark against loads the model
cannot see, so the model that follows the recording best is the one in
which they do nothing. At the idle the twin's figures stand instead: they
are from this car with one thing changed at a time. Off the idle nothing
holds the speed, and what the recordings say there is the engine's own: a
coast-down with the fuel cut and the driveline open loses 63 to 71 J a burn
at 1,600 to 2,700 rpm where the twin's friction, fitted at 750 to 900, has
102 to 143; a cold idle lacks 62 J (`lacks`).

    the air     step 2's network, by the plate, the model's own speed and the intake air
    the speed   the model's own, pass after pass; the road's while the driveline is closed

**What a model that does not peek pays**: on a recorded drive the ECU
answers loads the model knows nothing of (the fan, the alternator) with air
and spark; this model takes those for what they are, more work, and runs
ahead of the car where step 3's cell read them as a gauge and stayed.
Its place is under a regulator of its own (`desk.py`).

    python lab/crank.py score [--tables DIR]       # beside step 3's cell and the twin's own burn, the same free runs
    python lab/crank.py run 134 --at 333.3 [--seconds 8]
    python lab/crank.py nudge                      # an earlier spark, a wider plate, nothing answering
    python lab/crank.py burn                       # what was learnt: the work a mg and the loss, by speed and coolant
    python lab/crank.py touch [134]                # the standing touches of the accelerator, the car's and the models'
    python lab/crank.py lacks                      # what the law untaught lacks, read straight off the recordings
    python lab/teach.py --crank [--write]          # the teaching, PyTorch's

`lab/crank-net.json` keeps the model: the written figures as they were taken
from the twin, the network, step 2's network, the score."""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import airnet  # noqa: E402
import engine  # noqa: E402
import net as netlib  # noqa: E402
import tables  # noqa: E402

KEPT = os.path.join(HERE, "crank-net.json")
#: The learnt network: the engine speed's logarithm and the coolant in, the
#: work a mg (a factor of the twin's) and the loss out.
SIZES = (2, 8, 2)
#: J a burn for one unit of the network's second answer.
LOSS_J = 20.0
#: The work a mg is the twin's times e to this at most, and to its
#: negative at least: 0.61 to 1.65 of it.
WORK_MOST = 0.5
#: **Inside the twin's own range the twin stands, and the network is not
#: asked**: warm, at the idle's speed. The twin's figures there came from
#: this car with one thing changed at a time; what a recording of the held
#: idle teaches beside them is the regulator (`away()`). The network comes
#: in over `IDLE_TOP` rpm, whole `AWAY_RPM` further on, and under `WARM_FROM`
#: degC, whole `AWAY_COOL` colder.
IDLE_TOP, AWAY_RPM, WARM_FROM, AWAY_COOL = 900.0, 300.0, 80.0, 20.0
#: A load nobody told the model of (the fan, the alternator, the steering,
#: the compressor) is found in the passes it is shown the measured speed: at
#: most this, J a burn (some 13 Nm), and from no fewer than `LOAD_SHOWN`.
LOAD_MOST, LOAD_SHOWN = 40.0, 30
#: The manifold's pressure is held inside these, kPa.
P_LOW, P_HIGH = 8.0, 105.0
#: The engine speed is held inside these, rpm.
RPM_LOW, RPM_HIGH = 200.0, 7500.0
PASS_S = tables.PASS_S
WARM, FREE = engine.WARM, engine.FREE
_X = engine.ORDERS + engine.GIVEN
SPARK, CUT, COOLANT, KMH = _X.index("spark"), _X.index("cut"), _X.index("coolant"), _X.index("kmh")
PLATE = _X.index("plate")
#: A standing touch of the accelerator: the plate over `TOUCH` deg from an
#: idle, the car standing and warm; read from `TOUCH_BEFORE` passes before to
#: `TOUCH_AFTER` after, the model shown the measured speed for the first
#: `TOUCH_SHOWN` and let go a second before the foot comes.
TOUCH, TOUCH_BEFORE, TOUCH_AFTER, TOUCH_SHOWN = 8.0, 300, 900, 200
#: rpm under which the engine is back from a touch.
BACK = 1000.0
#: The clutch carries torque while the driveline is open and the car gains
#: more than this, km/h a second (over `GAIN_S`); for `BITE_S` before that,
#: when it bites and the car has not moved yet; and for `BITE_S` before a
#: gear takes hold.
GAIN, GAIN_S, BITE_S = 0.3, 1.0, 1.0


def own(c):
    """`engine.columns()` with the engine's speed its own only while
    nothing but the engine turns the crank. **This car's bus has no clutch
    switch** (0x280's bit is never set), and a clutch that slips leaves the
    driveline open by its ratio while the car holds the engine: a
    pull-away, told by the car gaining speed, and the second before a gear
    takes hold. Those passes are made the road's (`closed`: the speed is
    given, not asked), as a gear's are."""
    kmh = np.r_[c["x"][:1, KMH], c["x"][:, KMH]]
    half, bite = int(GAIN_S / PASS_S / 2), int(BITE_S / PASS_S)
    gain = np.zeros(len(kmh))
    gain[half:-half] = (kmh[2 * half:] - kmh[:-2 * half]) / GAIN_S
    slips = ~c["closed"] & (gain > GAIN)
    takes = np.flatnonzero(c["closed"][1:] & ~c["closed"][:-1]) + 1     # a gear takes hold
    for k in list(np.flatnonzero(slips[1:] & ~slips[:-1]) + 1) + list(takes):
        slips[max(k - bite, 0):k] |= ~c["closed"][max(k - bite, 0):k]
    out = dict(c, closed=c["closed"] | slips, asked=c["asked"].copy(), slips=slips)
    out["asked"][:, 1] &= ~slips
    return out


def of(captures, tables_dir=None):
    """`engine.of()`, through `own()`, each series with its capture's number."""
    return [dict(own(c), capture=n) for n in captures for c in engine.of([n], tables_dir)]


def written():
    """The figures of the written law, from the twin (ecu/m59loop.py): its
    `CAR`, and its wheel's work summed over two turns and shared among the
    four burns."""
    sys.path.insert(1, os.path.join(tables.ROOT, "ecu"))
    import m59loop
    c, e = m59loop.CAR, m59loop.Engine()
    press = sum(x for row in e.at for k, x in row[3] if k == 0)
    return {"J": c["J"], "fric": c["fric"], "fric_slope": c["fric_slope"], "fric_rpm": 780.0,
            "work": c["work"], "m0": c["m0"], "cs": c["cs"], "adv0": c["adv0"], "bend": c["bend"], "bend0": c["bend0"],
            "vman": c["vman"], "p_res": c["p_res"],
            "mg_kpa": c["eta_v"] * m59loop.SWEPT / m59loop.RT,          # mg a burn draws for a kPa over `p_res`
            "kpa_mg": m59loop.RT / c["vman"],                           # kPa a mg in the manifold
            "still": sum(row[0] for row in e.at) / 4,                   # J a burn: the gas exchange against the air outside
            "by_p": sum(row[1] for row in e.at) / 4 + press}            # J a burn for a kPa in the manifold


def away(rpm, coolant):
    """0 to 1: how far outside the twin's own range, by the engine speed or
    by the coolant; the share of the network's answer that counts."""
    fast = np.clip((rpm - IDLE_TOP) / AWAY_RPM, 0.0, 1.0)
    cold = np.clip((WARM_FROM - coolant) / AWAY_COOL, 0.0, 1.0)
    return fast + cold - fast * cold


def share(spark, q, inside=0.0):
    """The share of the best work a spark gives, deg before the dead centre:
    the twin's curve (`m59loop.turned()`). Its bend past 10.2 deg is the
    idle's alone -- off the idle the sparks stand at 25 to 40 deg and it
    would have them give nothing -- and counts by `inside`, how far inside
    the twin's own range (1 - `away()`): there the curve is the twin's
    whole. Past the best it stays 1."""
    x = np.maximum(q["adv0"] - spark, 0.0)
    bend = np.maximum(1.0 - q["bend"] * np.maximum(spark - q["bend0"], 0.0) ** 2, 0.0)
    return np.exp(-0.5 * q["cs"] * x * x) * (1.0 - inside * (1.0 - bend))


class Burn:
    """The learnt part: by the engine speed and the coolant, the work a mg
    of charge (J, never under nought) and a loss a burn (J)."""

    def __init__(self, net, work, most=None):
        self.net, self.work, self.most = net, work, WORK_MOST if most is None else most

    @classmethod
    def twin(cls, work, x_mean=(math.log(800.0), 90.0), x_spread=(1.0, 1.0)):
        """The network at nought: the twin's own burn."""
        n = netlib.Net(SIZES)
        n.W[-1][:] = 0.0
        n.x_mean, n.x_spread = np.asarray(x_mean, float), np.asarray(x_spread, float)
        return cls(n, work)

    def __call__(self, rpm, coolant):
        o = self.net.predict(np.column_stack([np.log(rpm), coolant]))
        g = away(np.asarray(rpm, float), np.asarray(coolant, float))
        return self.work * np.exp(self.most * np.tanh(o[:, 0]) * g), LOSS_J * o[:, 1] * g

    def weights(self):
        return sum(W.size + b.size for W, b in zip(self.net.W, self.net.b))


class Crank:
    """The model: `step()` is the written law, `burn` the learnt part,
    `air` step 2's network."""
    name = "the crank's law, the burn learnt"

    def __init__(self, q, burn, air, low=(500.0, -20.0), high=(7000.0, 120.0)):
        self.q, self.burn, self.air = dict(q), burn, air
        self.low, self.high = np.asarray(low, float), np.asarray(high, float)    # the speed and the coolant shown

    def weights(self):
        return self.burn.weights()

    def level(self, flow, rpm):
        """kPa in the manifold at which the burns draw `flow` g/s."""
        return flow * 1e3 * 30.0 / rpm / self.q["mg_kpa"] + self.q["p_res"]

    def charge(self, p):
        return np.maximum(self.q["mg_kpa"] * (p - self.q["p_res"]), 1.0)

    def work(self, m, spark, cut, rpm, coolant):
        """J of a burn of `m` mg, and the loss the network adds."""
        a, loss = self.burn(np.clip(rpm, self.low[0], self.high[0]), np.clip(coolant, self.low[1], self.high[1]))
        inside = 1.0 - away(np.asarray(rpm, float), np.asarray(coolant, float))
        return a * np.maximum(m - self.q["m0"], 0.0) * share(spark, self.q, inside) * (cut < 0.5), loss

    def step(self, rpm, p, flow, spark, cut, coolant, load=0.0):
        """One pass of the written law: the engine speed and the manifold's
        pressure after it. `load`: J a burn that something else takes."""
        q = self.q
        m = self.charge(p)
        burn, loss = self.work(m, spark, cut, rpm, coolant)
        gained = (q["still"] + q["by_p"] * p + burn - loss - load
                  - math.pi * (q["fric"] + q["fric_slope"] * (rpm - q["fric_rpm"])))
        w = rpm * math.pi / 30.0
        p = p + PASS_S * (flow * 1e3 - w / math.pi * m) * q["kpa_mg"]
        w = w + PASS_S * gained / (math.pi * q["J"])
        return np.clip(w * 30.0 / math.pi, RPM_LOW, RPM_HIGH), np.clip(p, P_LOW, P_HIGH)

    def run(self, w, free_from=WARM, change=None, find_load=True):
        """`engine.Engine.run()`'s: the windows `w` foretold, the logarithms
        of the air and of the speed of passes 1 to length.

        **The second it is shown is used to find the load it was not told
        of** (`find_load`): what the measured speed gained each pass over
        what the law gave it, as J a burn, is taken for a load that stays
        through the run. Step 3's cell fills its memory in that second; this
        is the one thing here that is not known before."""
        y, closed = w["y"], w["closed"]
        rpm = np.exp(y[:, 0, 1])
        p = np.clip(self.level(np.exp(y[:, 0, 0]), rpm), P_LOW, P_HIGH)
        out, load, lacks, shown = [], np.zeros(len(y)), np.zeros(len(y)), np.zeros(len(y))
        for t in range(w["x"].shape[1]):
            x, steady = w["x"][:, t], w["steady"][:, t]
            if change is not None:
                x, steady = change(t, x, steady)
            flow = self.air.predict(np.column_stack([steady[:, 0], rpm, steady[:, 1]]))[:, 0]
            nxt, p = self.step(rpm, p, flow, x[:, SPARK], x[:, CUT], x[:, COOLANT], load)
            out.append(np.stack([np.log(flow), np.log(nxt)], 1))
            given = np.exp(y[:, t + 1, 1])
            if t + 1 < free_from:
                own = ~closed[:, t] & ~closed[:, t + 1]
                lacks, shown = lacks + np.where(own, nxt - given, 0.0), shown + own
                if find_load and t + 2 == free_from:
                    load = np.where(shown >= LOAD_SHOWN, np.clip(self.joules(lacks / np.maximum(shown, 1)), -LOAD_MOST, LOAD_MOST), 0.0)
                rpm = given
            else:
                rpm = np.where(closed[:, t + 1], given, nxt)
        return np.stack(out, 1)

    def joules(self, rpm_a_pass):
        """J a burn that gains the crank `rpm_a_pass` in one pass."""
        return rpm_a_pass * math.pi / 30.0 / PASS_S * math.pi * self.q["J"]

    def settles(self, flow, spark, coolant=90.0, rpm=800.0, seconds=20.0):
        """rpm at which the idle settles with `flow` g/s through the plate
        and the spark at `spark`, nothing answering."""
        rpm, flow, spark = (np.atleast_1d(np.asarray(v, float)) for v in (rpm, flow, spark))
        rpm, flow, spark = np.broadcast_arrays(rpm, flow, spark)
        rpm, cool, cut = rpm.copy(), np.full(rpm.shape, float(coolant)), np.zeros(rpm.shape)
        p = self.level(flow, rpm)
        for _ in range(int(seconds / PASS_S)):
            rpm, p = self.step(rpm, p, flow, spark, cut, cool)
        return rpm

    def to_json(self):
        return {"written": self.q, "burn": self.burn.net.to_json(), "loss_j": LOSS_J, "work_most": self.burn.most,
                "low": self.low.tolist(), "high": self.high.tolist(), "air": self.air.net.to_json(),
                "air_low": self.air.low.tolist(), "air_high": self.air.high.tolist()}

    @classmethod
    def from_json(cls, d):
        air = airnet.Air(netlib.Net.from_json(d["air"]), d["air_low"], d["air_high"])
        return cls(d["written"], Burn(netlib.Net.from_json(d["burn"]), d["written"]["work"], d["work_most"]), air, d["low"], d["high"])

    @classmethod
    def kept(cls, path=KEPT):
        with open(path, encoding="utf-8") as fh:
            return cls.from_json(json.load(fh)["crank"])

    @classmethod
    def twin(cls, air=None, q=None):
        """The same law with the twin's own burn: the network at nought."""
        q = q or written()
        model = cls(q, Burn.twin(q["work"]), air or airnet.Air.kept())
        model.name = "the crank's law, the twin's own burn"
        return model


def score(tables_dir=None, out=sys.stdout):
    """The kept model, the twin's own burn in the same law, step 3's cell
    and its rivals: the same free runs as `engine.py score`."""
    with open(KEPT, encoding="utf-8") as fh:
        kept = json.load(fh)
    model = Crank.from_json(kept["crank"])
    w = engine.windows(of(kept["tested_on"], tables_dir), WARM + FREE, FREE)
    print(f"{len(w['y'])} free runs of {FREE * PASS_S:g} s on {', '.join(map(str, kept['tested_on']))}, "
          f"each after {WARM * PASS_S:g} s shown the measured speed", file=out)
    rivals = [engine.Nothing(), engine.Steady(model.air), engine.Engine.kept(), Crank.twin(model.air, model.q), model]
    scores = {m.name: engine.judge(m, w) for m in rivals}
    engine.table(scores, out)
    engine.table(scores, out, ac=True)
    return scores


def nudges(model, tables_dir=None, spark=3.0, plate=0.434, captures=engine.TEST, out=sys.stdout, cols=None):
    """`engine.nudges()`, and beside it where the model's own idle settles
    with that spark and that air and nothing answering."""
    found = engine.nudges(model, tables_dir, spark, plate, captures, out, of(captures, tables_dir) if cols is None else cols)
    base = float(model.settles(2.76, 8.4)[0])
    found["settles_rpm"] = round(base, 1)
    found["settles_spark"] = round(float(model.settles(2.76, 8.4 + spark, rpm=base)[0]) - base, 1)
    print(f"  by itself, 2.76 g/s through the plate and the spark at 8.4 deg: it settles at {base:.0f} rpm, "
          f"and {found['settles_spark']:+.0f} rpm from there with the spark {spark:+g} deg", file=out)
    return found


#: `lacks()` reads the crank's gain over this many passes each side.
LACKS_HALF = 10


def lacks(captures=None, tables_dir=None, out=sys.stdout, cols=None):
    """What the written law with the twin's own burn lacks, J a burn, **read
    straight off the recordings**: no free run and no network. The manifold
    is carried along the measured air and the measured speed, and what the
    crank gained over 0.2 s is set against what the law gives it there. The
    passes are the engine's own (`own()`), the compressor off.

    Where nothing holds the speed this is the engine's own: a coast-down
    with the fuel cut is its losses and nothing else. At a held idle it is
    nought by the regulator's doing, whatever the engine. Returns {the
    line's name: (passes, the median J)}."""
    twin = Crank.twin()
    q, h, rows = twin.q, LACKS_HALF, []
    for c in cols if cols is not None else of(captures or engine.learnt_from(), tables_dir):
        y, x = c["y"], c["x"]
        rpm, air, n = np.exp(y[:, 1]), np.exp(y[:, 0]), len(x)
        p = np.empty(n + 1)
        p[0] = np.clip(twin.level(air[0], rpm[0]), P_LOW, P_HIGH)
        for t in range(n):
            m = max(q["mg_kpa"] * (p[t] - q["p_res"]), 1.0)
            p[t + 1] = min(max(p[t] + PASS_S * (air[t] * 1e3 - rpm[t] / 30.0 * m) * q["kpa_mg"], P_LOW), P_HIGH)
        m = twin.charge(p[:-1])
        gain = np.full(n, np.nan)
        gain[h:n - h] = twin.joules((rpm[2 * h:n] - rpm[:n - 2 * h]) / (2 * h))
        cut = x[:, CUT] > 0.5
        turn = share(x[:, SPARK], q, 1.0 - away(rpm[:-1], x[:, COOLANT]))
        law = (q["still"] + q["by_p"] * p[:-1] + q["work"] * np.maximum(m - q["m0"], 0.0) * turn * ~cut
               - math.pi * (q["fric"] + q["fric_slope"] * (rpm[:-1] - q["fric_rpm"])))
        free = np.convolve(c["closed"].astype(float), np.ones(2 * h + 1), "same")[:-1] == 0     # its own through the 0.2 s
        ok = c["asked"][1:, 1] & c["asked"][:-1, 1] & ~np.isnan(gain) & free & ~c["kind"][1:, 2] & (rpm[:-1] > 600.0)
        rows.append(np.column_stack([rpm[:-1], m, x[:, COOLANT], cut, c["kind"][1:, 1], gain, law])[ok])
    rpm, m, cool, cut, calm, gain, law = np.concatenate(rows).T
    found = {}

    def line(name, k):
        if k.sum() >= 150:
            found[name] = (int(k.sum()), float(np.median(gain[k] - law[k])))
            print(f"  {name:44} {int(k.sum()):7,} passes at {np.median(rpm[k]):5.0f} rpm and {np.median(m[k]):4.0f} mg: the crank "
                  f"gains {np.median(gain[k]):+7.1f} J a burn, the law has {np.median(law[k]):+7.1f}, it lacks "
                  f"{np.median(gain[k] - law[k]):+6.1f}", file=out)
    print(f"what the law with the twin's own burn lacks, J a burn ({len(rpm):,} passes of the engine's own speed)", file=out)
    line("a calm idle, warm", (calm == 1) & (cool >= WARM_FROM))
    line("a calm idle, colder than 50 degC", (calm == 1) & (cool < 50.0))
    for a, b in ((1400, 1800), (1800, 2400), (2400, 4000)):
        line(f"the fuel cut, {a:,} to {b:,} rpm", (cut == 1) & (rpm >= a) & (rpm < b))
    for a, b in ((900, 1200), (1200, 1600), (1600, 2400)):
        line(f"burning, warm, {a:,} to {b:,} rpm", (cut == 0) & (calm == 0) & (cool >= WARM_FROM) & (rpm >= a) & (rpm < b) & (m >= 70.0))
    return found


def touches(c):
    """The passes of `c` at which a standing touch of the accelerator
    begins."""
    plate, kmh, cool = c["x"][:, PLATE], c["x"][:, KMH], c["x"][:, COOLANT]
    found, last = [], -TOUCH_BEFORE - TOUCH_AFTER
    for k in np.flatnonzero((plate[1:] >= TOUCH) & (plate[:-1] < TOUCH)) + 1:
        a, b = k - TOUCH_BEFORE, k + TOUCH_AFTER
        if (k - last < TOUCH_BEFORE + TOUCH_AFTER or a < 0 or b + 1 > len(c["x"]) or kmh[a:b].max() > 1.0
                or cool[a:b].min() < WARM_FROM or c["closed"][a:b + 1].any() or plate[a:k - 20].max() >= TOUCH):
            continue
        found.append(k)
        last = k
    return found


def touch_window(c, k):
    """One window round the touch at pass `k`, as `engine.windows()` has
    them."""
    a, b = k - TOUCH_BEFORE, k + TOUCH_AFTER
    return {"y": c["y"][None, a:b + 1], "x": c["x"][None, a:b], "steady": c["steady"][None, a:b],
            "closed": c["closed"][None, a:b + 1], "asked": c["asked"][None, a:b + 1], "kind": c["kind"][None, a:b + 1]}


def touched(rpm):
    """What a touch came to: the highest speed and when, s after the foot;
    when it was back under `BACK`; the lowest after."""
    top = int(rpm[TOUCH_BEFORE:].argmax()) + TOUCH_BEFORE
    under = np.flatnonzero(rpm[top:] < BACK)
    return {"peak": float(rpm[top]), "peak_s": (top - TOUCH_BEFORE) * PASS_S,
            "back_s": (top + int(under[0]) - TOUCH_BEFORE) * PASS_S if len(under) else None,
            "lowest": float(rpm[top:].min())}


def touch(models, captures=engine.TEST, tables_dir=None, out=sys.stdout, cols=None):
    """Every standing touch of the accelerator on `captures`, the car's own
    and each model's run free through it: {model's name: [touched(), ...]},
    the car's under "the car"."""
    found = {"the car": []}
    found.update({m.name: [] for m in models})
    for c in (of(captures, tables_dir) if cols is None else cols):
        for k in touches(c):
            w = touch_window(c, k)
            plate = w["x"][0, :, PLATE]
            print(f"{c.get('capture', '')}: the plate from {np.median(plate[:TOUCH_BEFORE - 20]):.1f} to {plate.max():.1f} deg, "
                  f"over {TOUCH:g} deg for {(plate >= TOUCH).sum() * PASS_S:.2f} s", file=out)
            runs = [("the car", np.exp(w["y"][0, 1:, 1]))]
            runs += [(m.name, np.exp(m.run(w, free_from=TOUCH_SHOWN)[0, :, 1])) for m in models]
            for name, rpm in runs:
                t = touched(rpm)
                found[name].append(t)
                back = "never" if t["back_s"] is None else f"{t['back_s']:.2f} s"
                print(f"    {name:38} {t['peak']:5.0f} rpm at {t['peak_s']:.2f} s, under {BACK:,.0f} rpm again at {back}, "
                      f"the lowest after {t['lowest']:.0f} rpm", file=out)
    car = found["the car"]
    if car:
        print(f"{len(car)} touches; the median miss of the peak, of the time back under {BACK:,.0f} rpm, "
              f"and how far under the car's lowest the speed falls", file=out)
        for m in models:
            got = found[m.name]
            peak = np.median([abs(g["peak"] / c["peak"] - 1) * 100 for g, c in zip(got, car)])
            back = [abs(g["back_s"] - c["back_s"]) for g, c in zip(got, car) if g["back_s"] is not None and c["back_s"] is not None]
            low = np.median([c["lowest"] - g["lowest"] for g, c in zip(got, car)])
            print(f"    {m.name:38} {peak:5.1f} %   {np.median(back) if back else float('nan'):5.2f} s   {low:+5.0f} rpm", file=out)
    return found


def learnt(model, out=sys.stdout):
    """What the network learnt, beside the twin's 1 and nought."""
    speeds, coolants = (800.0, 1000.0, 1500.0, 2000.0, 3000.0), (20.0, 50.0, 90.0)
    print(f"the work of a mg of charge over {model.q['m0']:g} mg as a share of the twin's {model.q['work']:g} J, "
          f"and the loss a burn the twin has not, J", file=out)
    print("  coolant   " + "".join(f"{r:>9.0f} rpm" for r in speeds), file=out)
    for c in coolants:
        a, loss = model.burn(np.array(speeds), np.full(len(speeds), c))
        a = a / model.q["work"]
        shown = "".join("  " + (f"{x:5.2f} {y:+5.1f}" if model.low[0] <= r <= model.high[0] and model.low[1] <= c <= model.high[1]
                                else "      -     ") for r, x, y in zip(speeds, a, loss))
        print(f"  {c:4.0f} degC{shown}", file=out)
    print(f"  shown {model.low[0]:.0f} to {model.high[0]:.0f} rpm and {model.low[1]:.0f} to {model.high[1]:.0f} degC; "
          f"outside it is asked at the edge", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("score", help="the kept model beside step 3's cell and the twin's own burn")
    p.add_argument("--tables")
    p = sub.add_parser("run", help="one free run beside the car")
    p.add_argument("capture")
    p.add_argument("--at", type=float, required=True, help="s from the capture's first frame")
    p.add_argument("--seconds", type=float, default=30.0)
    p.add_argument("--tables")
    p = sub.add_parser("nudge", help="an earlier spark and a wider plate that nothing answers")
    p.add_argument("--spark", type=float, default=3.0)
    p.add_argument("--plate", type=float, default=0.434)
    p.add_argument("--tables")
    sub.add_parser("burn", help="what the network learnt, by engine speed and coolant")
    p = sub.add_parser("lacks", help="what the law with the twin's own burn lacks, read straight off the recordings")
    p.add_argument("captures", nargs="*", type=int)
    p.add_argument("--tables")
    p = sub.add_parser("touch", help="the standing touches of the accelerator, the car's and the models' run free through them")
    p.add_argument("captures", nargs="*", type=int, default=list(engine.TEST))
    p.add_argument("--tables")
    args = ap.parse_args(argv)
    if args.cmd == "score":
        score(args.tables)
    elif args.cmd == "nudge":
        nudges(Crank.kept(), args.tables, args.spark, args.plate)
    elif args.cmd == "burn":
        learnt(Crank.kept())
    elif args.cmd == "lacks":
        lacks(args.captures, args.tables)
    elif args.cmd == "touch":
        model = Crank.kept()
        touch([engine.Engine.kept(), Crank.twin(model.air, model.q), model], args.captures, args.tables)
    else:
        engine.shown_run(args.capture, args.at, args.seconds, args.tables, Crank.kept())
    return 0


if __name__ == "__main__":
    sys.exit(main())
