#!/usr/bin/env python3
"""The engine in a pull: its torque at full throttle learnt on the road, and
a pull let go on it.

Step 7 of docs/proposals.md's F15 (*the owner*, 28/12/2026: the learnt
engine for the drive, the load, a gear and the road, full throttle first --
docs/engine-health/plan.md, *The network off the idle*). Step 6 found where
the car is a fair scale for its engine: at full throttle, where the foot
gives all whatever the road (`road.py`). This is the model that scale
teaches, and the pull it then foretells with nothing but the start given.

**What is learnt**: the torque at the crank at full throttle, by the engine
speed and the intake air -- a network of 25 weights (`net.py`'s, 2-6-1),
taught on the road's own torque of every half second of a pull
(`pulls.py`'s rows; `road_torque()`: what speeds the car up and what the
road takes, the car's acceleration by the engine speed's slope in the
gear). **What is written**: the car -- its mass, its gears, its drag
(`road.py`'s figures) -- and Newton's law, which carry a torque to a speed
(`let_go()`).

**Its rivals, on the same rows**: the ECU's own figure (0x280's torque
byte less the drag it reckons), step 4's written law with its learnt burn
(`road.laws()`: taught out of gear, never over 2,700 rpm), and a curve by
the engine speed read between its points with one slope by the intake air
-- the map a calibrator would draw. A model that cannot beat the last has
learnt nothing a line between points does not hold.

**What a pull on the road cannot say**, and so no model taught on it: the
road's slope is in every row (a per cent of gradient is 5 to 12 Nm at the
crank, 2nd to 5th), no frame carries it, and it leaves a model's mean only
over many pulls on many roads. A pull is one voice, a capture is one
voice, and a figure is given with how far the captures part.

**Taught on `91` to `134`, held to `136` to `146`** (`TAUGHT`, `HELD`) by
rules written before the score was read (`held.py pull`; lab/README.md,
*Step 7*).

    python lab/pull.py rows                 # the pulls there are, capture by capture
    python lab/pull.py teach [--write]      # the teaching: each model with one capture left out in turn
    python lab/pull.py curve                # what the kept network says: Nm by the engine speed and the intake air
    python lab/pull.py weigh CAPTURE...     # a capture's pulls beside the kept model: the miss, pull by pull
    python lab/pull.py go CAPTURE [--at S]  # one pull let go beside the car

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
import pulls  # noqa: E402
import road  # noqa: E402

KEPT = os.path.join(HERE, "pull-net.json")
#: The captures the models are taught on -- every one from `91` to `135`
#: that holds a pull -- and those they are held to: recorded 25 to 28/12
#: on releases 12 to 15, no weight and no choice here made in view of them.
TAUGHT = (91, 94, 97, 98, 99, 100, 101, 103, 107, 109, 115, 116, 120, 128, 129, 130, 132, 134)
HELD = (136, 137, 140, 144, 146)
INPUTS = ("rpm", "intake")
SIZES = (2, 6, 1)
PASSES, RATE, BATCH, STARTS = 400, 0.003, 64, 6
#: The curve's points, rpm.
KNOTS = np.arange(2500.0, 6501.0, 500.0)
#: A pull: this many rows on end in one gear (2 s), and a row follows the
#: one before within this long.
PULL_ROWS, NEXT_S = 4, 0.75
#: The engine speed a pull's rows are scored on by band.
BANDS = (2500, 3500, 4500, 5500, 6500)


def road_torque(t):
    """The torque at the crank, Nm, of each row: what speeds the car up --
    by the engine speed's slope in the gear -- and what the road takes
    (`road.ROAD`)."""
    gear = t["gear"].astype(int)
    k = np.array([road.metres(g) for g in gear])
    eff = np.array([road.moved(g) for g in gear])
    return (eff * t["ar"] + road.MASS * (road.ROAD[0] + road.ROAD[1] * t["v"] ** 2)) * k


def rows(captures, kept=None):
    """The rows of the pulls of `captures`, the road's torque and the
    pull each belongs to among their columns; a pull under `PULL_ROWS` is
    left out."""
    t = pulls.gather(captures, kept)
    m = pulls.full(t) if len(t["t"]) else np.zeros(0, dtype=bool)
    t = {k: v[m] for k, v in t.items()}
    t["road"] = road_torque(t) if m.any() else np.zeros(0)
    new = np.ones(len(t["t"]), dtype=bool)
    if len(new) > 1:
        new[1:] = ((t["capture"][1:] != t["capture"][:-1]) | (t["gear"][1:] != t["gear"][:-1])
                   | (np.diff(t["t"]) > NEXT_S) | (np.diff(t["t"]) < 0))
    t["pull"] = np.cumsum(new) - 1
    long = np.bincount(t["pull"].astype(int), minlength=1)[t["pull"].astype(int)] >= PULL_ROWS if len(new) else new
    return {k: v[long] for k, v in t.items()}


def inputs(t):
    return np.stack([t[k] for k in INPUTS], axis=1)


def known(t):
    """The rows a model of `INPUTS` can be asked of."""
    return ~np.isnan(inputs(t)).any(axis=1)


class Said:
    """The ECU's own figure."""
    name = "the ECU's own figure"

    def predict(self, t):
        return road.said(t)


class Law:
    """Step 4's written law with its learnt burn, the manifold settled."""
    name = "step 4's law"

    def predict(self, t):
        return road.laws(t)[0]


class Curve:
    """A value at each of `KNOTS`, the line between them, and one slope by
    the intake air: least squares on the rows learnt from."""
    name = "a curve by the engine speed"

    def __init__(self, knots=KNOTS):
        self.knots, self.w, self.intake0 = np.asarray(knots, dtype=np.float64), None, 0.0

    def _basis(self, t):
        rpm = np.clip(t["rpm"], self.knots[0], self.knots[-1])
        i = np.clip(np.searchsorted(self.knots, rpm, side="right") - 1, 0, len(self.knots) - 2)
        f = (rpm - self.knots[i]) / (self.knots[i + 1] - self.knots[i])
        A = np.zeros((len(rpm), len(self.knots) + 1))
        A[np.arange(len(rpm)), i] = 1 - f
        A[np.arange(len(rpm)), i + 1] = f
        A[:, -1] = np.nan_to_num(t["intake"] - self.intake0)
        return A

    def fit(self, t, y):
        self.intake0 = float(np.nanmean(t["intake"]))
        A = self._basis(t)
        # a point no row reaches leans on its neighbours: a little stiffness
        D = np.zeros((len(self.knots) - 2, A.shape[1]))
        for k in range(len(self.knots) - 2):
            D[k, k:k + 3] = (1, -2, 1)
        self.w, *_ = np.linalg.lstsq(np.vstack([A, 0.3 * D]), np.concatenate([y, np.zeros(len(D))]), rcond=None)
        return self

    def predict(self, t):
        return self._basis(t) @ self.w


class Torque:
    """The kept network: the torque at full throttle by `INPUTS`, held to
    the range it was shown."""
    name = "the network"

    def __init__(self, net, low, high):
        self.net, self.low, self.high = net, np.asarray(low, dtype=np.float64), np.asarray(high, dtype=np.float64)

    def inside(self, t):
        x = inputs(t)
        return ((x >= self.low) & (x <= self.high)).all(axis=1)

    def predict(self, t):
        x = np.clip(np.nan_to_num(inputs(t), nan=float(self.net.x_mean[1])), self.low, self.high)
        return self.net.predict(x)[:, 0]

    @classmethod
    def learn(cls, t, y, seed=0, sizes=SIZES):
        x = inputs(t)
        n = netlib.Net(sizes, seed=seed)
        n.fit_scales(x, y[:, None])
        netlib.train(n, x, y[:, None], passes=PASSES, batch=BATCH, rate=RATE, seed=seed)
        return cls(n, x.min(axis=0), x.max(axis=0))

    def to_json(self):
        n = self.net
        return {"sizes": list(n.sizes), "W": [w.tolist() for w in n.W], "b": [b.tolist() for b in n.b],
                "x_mean": n.x_mean.tolist(), "x_spread": n.x_spread.tolist(),
                "y_mean": n.y_mean.tolist(), "y_spread": n.y_spread.tolist(),
                "low": self.low.tolist(), "high": self.high.tolist()}

    @classmethod
    def from_json(cls, d):
        n = netlib.Net(d["sizes"])
        n.W, n.b = [np.array(w) for w in d["W"]], [np.array(b) for b in d["b"]]
        n.x_mean, n.x_spread = np.array(d["x_mean"]), np.array(d["x_spread"])
        n.y_mean, n.y_spread = np.array(d["y_mean"]), np.array(d["y_spread"])
        return cls(n, d["low"], d["high"])

    @classmethod
    def kept(cls, path=KEPT):
        with open(path) as f:
            return cls.from_json(json.load(f)["net"])


def digest(path=KEPT):
    """The SHA-256 of what the kept models run on: the network and the
    curve it is set against."""
    with open(path) as f:
        d = json.load(f)
    return hashlib.sha256(json.dumps([d["net"], d["curve"]], sort_keys=True).encode()).hexdigest()


def kept_curve(path=KEPT):
    with open(path) as f:
        d = json.load(f)["curve"]
    c = Curve(d["knots"])
    c.w, c.intake0 = np.array(d["w"]), d["intake0"]
    return c


def by_pull(t, miss):
    """[(capture, gear, the first row's t, seconds, the mean rpm, the mean
    miss)] a pull."""
    out = []
    for p in np.unique(t["pull"]):
        m = t["pull"] == p
        out.append((int(t["capture"][m][0]), int(t["gear"][m][0]), float(t["t"][m][0]), m.sum() * pulls.ROW_S,
                    float(t["rpm"][m].mean()), float(miss[m].mean())))
    return out


def voices(t, miss, least=20):
    """{capture: its pulls' mean miss, Nm} -- a capture one voice, with
    `least` seconds of pulls and more."""
    out = {}
    for c in np.unique(t["capture"]):
        m = t["capture"] == c
        if m.sum() * pulls.ROW_S >= least:
            out[int(c)] = float(miss[m].mean())
    return out


def figures(t, model):
    """A model on the rows `t`: the mean miss a capture, how far the
    captures part, and over the pulls the root of the mean square."""
    ok = known(t) if isinstance(model, (Torque, Curve, Law)) else np.ones(len(t["t"]), dtype=bool)
    t = {k: v[ok] for k, v in t.items()}
    miss = model.predict(t) - t["road"]
    ok = ~np.isnan(miss)
    t, miss = {k: v[ok] for k, v in t.items()}, miss[ok]
    each = voices(t, miss)
    per_pull = np.array([p[5] for p in by_pull(t, miss)])
    return {"rows": int(len(miss)), "captures": {str(k): round(v, 2) for k, v in each.items()},
            "mean": round(float(np.mean(list(each.values()))), 2) if each else None,
            "apart": round(float(np.std(list(each.values()), ddof=1)), 2) if len(each) > 1 else None,
            "pulls": int(len(per_pull)), "pull_rms": round(float(np.sqrt(np.mean(per_pull ** 2))), 2),
            "row_rms": round(float(np.sqrt(np.mean(miss ** 2))), 2)}


def left_out(t, make):
    """`make(rows, torque)` taught with each capture left out in turn and
    asked of it: the misses, row by row, in `t`'s order."""
    miss = np.full(len(t["t"]), np.nan)
    for c in np.unique(t["capture"]):
        m = t["capture"] == c
        model = make({k: v[~m] for k, v in t.items()}, t["road"][~m])
        miss[m] = model.predict({k: v[m] for k, v in t.items()}) - t["road"][m]
    return miss


def top(t, predicted, ref=(5000.0, 5600.0), over=6000.0):
    """The torque at the top against the same pull's at `ref`, where the
    road's slope is in both and leaves their difference: [(capture, gear,
    the road's fall from `ref` to over `over` rpm, the model's)] for every
    pull that holds a second of each."""
    out = []
    for p in np.unique(t["pull"]):
        m = t["pull"] == p
        a = m & (t["rpm"] >= ref[0]) & (t["rpm"] < ref[1])
        b = m & (t["rpm"] >= over)
        if a.sum() >= 2 and b.sum() >= 2:
            out.append((int(t["capture"][m][0]), int(t["gear"][m][0]), float(t["road"][b].mean() - t["road"][a].mean()),
                        float(predicted[b].mean() - predicted[a].mean())))
    return out


def let_go(model, gear, v0, intake, seconds, step=0.05):
    """A pull in `gear` from `v0` m/s on a level road with nothing given
    but the start: [(t, m/s)] by the model's torque, Newton's law and the
    car as written."""
    v, out, n = float(v0), [(0.0, float(v0))], int(round(seconds / step))
    k, eff = road.metres(gear), road.moved(gear)
    for i in range(n):
        rpm = v * 3.6 * road.RATIOS[gear]
        t = {"rpm": np.array([rpm]), "intake": np.array([intake])}
        a = (float(model.predict(t)[0]) / k - road.MASS * (road.ROAD[0] + road.ROAD[1] * v * v)) / eff
        v += a * step
        out.append(((i + 1) * step, v))
    return out


def gained(t, model, after=(2.0, 4.0)):
    """Every pull of `t` let go on `model`: [(capture, gear, seconds after
    the start, the speed the car gained, the speed the model gained)] at
    each of `after` the pull is long enough for."""
    out = []
    for p in np.unique(t["pull"]):
        m = np.flatnonzero(t["pull"] == p)
        t0, gear = t["t"][m[0]], int(t["gear"][m[0]])
        intake = float(np.nanmean(t["intake"][m])) if not np.isnan(t["intake"][m]).all() else float("nan")
        if math.isnan(intake):
            continue
        for s in after:
            i = m[np.searchsorted(t["t"][m], t0 + s - 1e-6)] if t["t"][m[-1]] >= t0 + s - 1e-6 else None
            if i is None:
                continue
            run = let_go(model, gear, t["v"][m[0]], intake, s)
            out.append((int(t["capture"][m[0]]), gear, s, float(t["v"][i] - t["v"][m[0]]), run[-1][1] - float(t["v"][m[0]])))
    return out


def report_rows(captures, out=sys.stdout):
    t = rows(captures)
    print(f"{len(np.unique(t['pull']))} pulls, {len(t['t']) * pulls.ROW_S:.0f} s, in {len(np.unique(t['capture']))} captures; "
          f"by gear " + ", ".join(f"{g}: {np.sum(t['gear'] == g) * pulls.ROW_S:.0f} s" for g in (2, 3, 4, 5)), file=out)
    for c in np.unique(t["capture"]):
        m = t["capture"] == c
        print(f"  {int(c)}: {len(np.unique(t['pull'][m])):3d} pulls, {m.sum() * pulls.ROW_S:4.0f} s, {t['rpm'][m].min():5.0f} to "
              f"{t['rpm'][m].max():5.0f} rpm, the intake air {np.nanmin(t['intake'][m]) if not np.isnan(t['intake'][m]).all() else float('nan'):3.0f} to "
              f"{np.nanmax(t['intake'][m]) if not np.isnan(t['intake'][m]).all() else float('nan'):3.0f} C, the road's torque {t['road'][m].mean():4.0f} Nm", file=out)
    return t


def teach(write=False, out=sys.stdout):
    """The teaching on `TAUGHT`: every model with one capture left out in
    turn, then the kept ones on all of them."""
    t = rows(TAUGHT)
    use = {k: v[known(t)] for k, v in t.items()}
    print(f"taught on {len(use['t']) * pulls.ROW_S:.0f} s of pulls in {len(np.unique(use['capture']))} captures "
          f"({(len(t['t']) - len(use['t'])) * pulls.ROW_S:.0f} s more carry no intake air: `91`, the first frame alone)", file=out)
    found = {}
    for name, model in (("said", Said()), ("law", Law())):
        f = figures(use, model)
        found[name] = f
        print(f"  {model.name:28s} the captures' mean miss {f['mean']:+6.1f} Nm, apart {f['apart']:4.1f}; a pull {f['pull_rms']:4.1f} rms", file=out)
    for name, label, make in (("curve", Curve.name, lambda r, y: Curve().fit(r, y)),
                              ("net", Torque.name + ", 2-6-1", lambda r, y: Torque.learn(r, y, seed=0)),
                              ("net12", "a network 2-12-12-1", lambda r, y: Torque.learn(r, y, seed=0, sizes=(2, 12, 12, 1)))):
        miss = left_out(use, make)
        each = voices(use, miss)
        per_pull = np.array([p[5] for p in by_pull(use, miss)])
        found[name] = {"captures": {str(k): round(v, 2) for k, v in each.items()},
                       "mean": round(float(np.mean(list(each.values()))), 2),
                       "apart": round(float(np.std(list(each.values()), ddof=1)), 2),
                       "pull_rms": round(float(np.sqrt(np.mean(per_pull ** 2))), 2)}
        f = found[name]
        print(f"  {label:28s} the captures' mean miss {f['mean']:+6.1f} Nm, apart {f['apart']:4.1f}; a pull {f['pull_rms']:4.1f} rms"
              f"   (each capture by the model taught without it)", file=out)
    starts = [Torque.learn(use, use["road"], seed=s) for s in range(STARTS)]
    errs = [float(np.sqrt(np.mean((m.predict(use) - use["road"]) ** 2))) for m in starts]
    kept = starts[int(np.argmin(errs))]
    curve = Curve().fit(use, use["road"])
    print(f"  the kept network: the best of {STARTS} starts on the rows learnt from, {min(errs):.2f} Nm rms a row "
          f"({min(errs):.2f} to {max(errs):.2f}); the curve {np.sqrt(np.mean((curve.predict(use) - use['road']) ** 2)):.2f}", file=out)
    if write:
        facts = {"what": "lab/pull.py: the torque at full throttle by the engine speed and the intake air, learnt on the road",
                 "taught": list(TAUGHT), "held": list(HELD), "inputs": list(INPUTS),
                 "seconds": len(use["t"]) * pulls.ROW_S, "left_out": found,
                 "net": kept.to_json(),
                 "curve": {"knots": curve.knots.tolist(), "w": curve.w.tolist(), "intake0": curve.intake0}}
        with open(KEPT, "w") as f:
            json.dump(facts, f, indent=1)
            f.write("\n")
        print(f"  kept in {os.path.relpath(KEPT, os.path.dirname(HERE))}: {digest()}", file=out)
    return found, kept, curve


def report_curve(out=sys.stdout):
    model, curve = Torque.kept(), kept_curve()
    print("the kept network at full throttle, Nm at the crank (the curve by the engine speed beside it, at the same air)", file=out)
    airs = (5.0, 15.0, 30.0)
    print("     rpm   " + "   ".join(f"{a:4.0f} C      " for a in airs), file=out)
    for rpm in range(2500, 6501, 500):
        cells = []
        for a in airs:
            t = {"rpm": np.array([float(rpm)]), "intake": np.array([a])}
            mark = " " if model.inside(t)[0] else "*"
            cells.append(f"{model.predict(t)[0]:5.0f}{mark} ({curve.predict(t)[0]:4.0f})")
        print(f"  {rpm:6,d}   " + "   ".join(cells), file=out)
    print("  * outside the engine speed or the intake air it was shown: held at the edge", file=out)


def weigh(captures, out=sys.stdout, model=None):
    """A capture's pulls beside the kept model, pull by pull."""
    model = model or Torque.kept()
    t = rows(captures)
    t = {k: v[known(t)] for k, v in t.items()}
    miss = model.predict(t) - t["road"]
    for c in np.unique(t["capture"]):
        m = t["capture"] == c
        print(f"{int(c)}: {m.sum() * pulls.ROW_S:.0f} s of pulls; the model less the road {miss[m].mean():+.1f} Nm", file=out)
        for cap, gear, t0, s, rpm, d in by_pull({k: v[m] for k, v in t.items()}, miss[m]):
            print(f"    {t0:7.1f} s  gear {gear}  {s:4.1f} s  {rpm:5.0f} rpm  {d:+6.1f} Nm", file=out)
    return t, miss


def go(capture, at=None, out=sys.stdout):
    model = Torque.kept()
    t = rows([capture])
    ps = np.unique(t["pull"])
    if at is not None:
        ps = [p for p in ps if t["t"][t["pull"] == p][0] <= at <= t["t"][t["pull"] == p][-1]] or ps[:1]
    p = max(ps, key=lambda q: np.sum(t["pull"] == q)) if at is None else ps[0]
    m = np.flatnonzero(t["pull"] == p)
    gear, intake = int(t["gear"][m[0]]), float(np.nanmean(t["intake"][m]))
    run = let_go(model, gear, t["v"][m[0]], intake, t["t"][m[-1]] - t["t"][m[0]])
    print(f"{capture}: the pull at {t['t'][m[0]]:.1f} s, gear {gear}, the intake air {intake:.0f} C -- let go at "
          f"{t['v'][m[0]] * 3.6:.0f} km/h on a level road", file=out)
    print("      s   the car, km/h   the model   the car, rpm   the model", file=out)
    for i in m[::2]:
        s = t["t"][i] - t["t"][m[0]]
        v = run[min(int(round(s / 0.05)), len(run) - 1)][1]
        print(f"  {s:5.1f}   {t['v'][i] * 3.6:9.1f}   {v * 3.6:9.1f}   {t['rpm'][i]:10.0f}   {v * 3.6 * road.RATIOS[gear]:9.0f}", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("rows")
    p = sub.add_parser("teach")
    p.add_argument("--write", action="store_true")
    sub.add_parser("curve")
    p = sub.add_parser("weigh")
    p.add_argument("captures", nargs="+", type=int)
    p = sub.add_parser("go")
    p.add_argument("capture", type=int)
    p.add_argument("--at", type=float)
    args = ap.parse_args(argv)
    if args.cmd == "rows":
        report_rows(TAUGHT)
    elif args.cmd == "teach":
        teach(write=args.write)
    elif args.cmd == "curve":
        report_curve()
    elif args.cmd == "weigh":
        weigh(args.captures)
    elif args.cmd == "go":
        go(args.capture, args.at)
    return 0


if __name__ == "__main__":
    sys.exit(main())
