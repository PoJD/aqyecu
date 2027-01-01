#!/usr/bin/env python3
"""Cylinder 4 at a light, steady pedal by the fuel it is given there, and
what more of it, to 4 alone, would do.

*The owner*, 31/12/2026, after `168` counted six of 4's misfires at a light
pedal: did the lambda move there when 4 was given a little fuel back
(release 13), and what would its small misfires and the lambda do if 4
alone were given more? 4's fuel there is one of the few things that was
varied on purpose: three steps of 0.78 % over nought to release 10, one
under it on releases 11 and 12, one over it at a load of 36 on releases 13
to 20, three again since 21. So the captures can be asked.

**The stretch** (`ZONE`): the closed throttle's flag clear a second and
more, no fuel cut, the coolant at 80 °C, 1,800 to 2,700 rpm, `A6` 28 to 48.
Releases 13 and 21 moved the fuel under `A6` 50 alone, so `NEXT` (52 to 75) is the
same drive on fuel that no image since 11 has changed: the control of
`lam()`.

**What a cylinder burns** is not what it is fed: the lambda loop holds the
four's mean, so a step to 4 alone is three quarters of a step to 4 and a
quarter from each of the others (`given()`). Everything here goes by a
cylinder's fuel less the four's mean.

    python lab/light.py lam     # the lambda controller there by the state of 4's fuel, less the next load's
    python lab/light.py dose    # 4's roughness, its weak firings and the ECU's counts by the same
    python lab/light.py ask     # a small network held to captures it never saw, and 1 to 4 steps more on 4
    python lab/light.py tables [CAPTURE...]     # the tables alone, three at a time (a minute or five)

The roughness is the ECU's own (`ecuframe.evaluations()`), about nought
over the four by its making: a cylinder that gets calmer leaves the others
higher. The counts are few and come in bunches, so every error here is
between captures. A table is kept in `tables.directory()`, never committed;
`numpy` alone."""
import argparse
import concurrent.futures
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(1, os.path.join(ROOT, "ecu"))
import net  # noqa: E402
import tables  # noqa: E402

LAYOUT = 1
CYLINDERS = (1, 2, 3, 4)
FIRST = 97                       # the first capture with a map for each cylinder
TEL9 = 117                       # from here the factors are on the bus
OLD_MAPS = "cyl2860-adv8-swing6-throttle-gate-wot4-tel6"   # off the idle releases 1 to 10 are all on these
RPM, ZONE, NEXT = (1800, 2700), (28, 48), (52, 75)
FLAG_S, WARM_C, MOVING_KMH = 1.0, 80.0, 3.0
STEADY_COUNTS, SETTLED_S = 4, 2.0    # the lambda is read with the pedal still, the flag clear this long
GRID_S = 0.1
STATE = ("rpm", "a6", "intake", "spark", "lam", "mul", "loop", "since", "still", "fuel1", "fuel2", "fuel3", "fuel4")
KINDS = {"grid": ("t",), "evals": ("t", "cylinder", "rough"), "counts": ("t", "cylinder")}
#: 4's fuel off the idle, by capture; the search's are read in the fits alone.
GROUPS = (("releases 1-10", lambda n: n <= 120 or n == 122), ("the search over CAN", lambda n: n <= 130),
          ("releases 11-12", lambda n: n <= 138), ("releases 13-20", lambda n: n <= 168),
          ("release 21 on", lambda n: True))
NOW = GROUPS[-1][0]
SEEDS, HIDDEN, PASSES = 4, 10, 25


def group(number):
    return next(name for name, has in GROUPS if has(number))


def _held(times, values, at, limit):
    return tables._held(times, values, at, limit)[:, 0]


def build(path):
    """{kind: (n, columns)} of one capture: `KINDS`' own columns, then `STATE`."""
    import canlog
    import closedflag
    import cylfuel
    import ecuframe
    import enginemap
    import m59img
    import m59tel
    import misfthreshold
    empty = {k: np.zeros((0, len(own) + len(STATE))) for k, own in KINDS.items()}
    d = enginemap.drive(path, canlog.parse_file(path))
    if d is None or len(d.bus) < 100:
        return empty
    number = tables.number(path)
    bus = np.array([r[:8] for r in d.bus], dtype=np.float64)
    at = bus[:, 0]
    shut = bus[:, 2] <= d.floor + closedflag.FLOOR_OVER
    turn = np.concatenate(([True], shut[1:] != shut[:-1]))
    since = at - at[np.maximum.accumulate(np.where(turn, np.arange(len(at)), 0))]
    first = {n: ecuframe.series(d.rows, n) for n in ("lambda", "adapt_mul")}
    second = {n: [(r.t, r.fields[n]) for r in d.second if n in r.fields]
              for n in ("intake", "spark", *(f"factor{c}" for c in CYLINDERS))}

    def of(pairs, unit, t, limit):
        return _held([p[0] for p in pairs], np.array([unit(p[1]) for p in pairs], dtype=np.float64), t, limit)

    maps = m59img.RECIPES[OLD_MAPS]["cylfuel"]

    def state(t):
        """(the rows of `t` inside the stretch or the next, their state)."""
        i = np.clip(np.searchsorted(at, t, side="right") - 1, 0, len(at) - 1)
        a6 = _held(d.load.t, np.array(d.load.v, dtype=np.float64), t, 1.0)
        warm = _held(d.clt.t, np.array(d.clt.v, dtype=np.float64), t, 60.0)
        rpm = bus[i, 1]
        with np.errstate(invalid="ignore"):
            keep = ((t >= at[0]) & (t - at[i] < 0.5) & ~shut[i] & (since[i] >= FLAG_S) & (bus[i, 3] > 0)
                    & (bus[i, 7] >= MOVING_KMH) & (rpm >= RPM[0]) & (rpm < RPM[1])
                    & (a6 >= ZONE[0]) & (a6 < NEXT[1]) & (warm >= WARM_C))
        t, i, a6, rpm = t[keep], i[keep], a6[keep], rpm[keep]
        a = np.searchsorted(at, t - 1.0)
        still = np.array([np.ptp(bus[j:k + 1, 2]) for j, k in zip(a, i)]).reshape(-1)
        if number >= TEL9:
            fuel = [of(second[f"factor{c}"], float, t, 3.0) - 128 for c in CYLINDERS]
        elif number >= FIRST:
            fuel = [np.array([cylfuel.at(maps[c], int(r), int(x)) - 128.0 for r, x in zip(rpm, a6)]).reshape(-1)
                    for c in CYLINDERS]
        else:
            fuel = [np.full(len(t), np.nan)] * 4
        return keep, np.stack([
            rpm, a6, of(second["intake"], lambda v: m59tel.scaled2("intake", v), t, 3.0),
            of(second["spark"], lambda v: m59tel.scaled2("spark", v), t, 0.6),
            of(first["lambda"], lambda v: m59tel.scaled("lambda", v), t, 0.6),
            of(first["adapt_mul"], lambda v: m59tel.scaled("adapt_mul", v), t, 3.0),
            _held(d.loop.t, np.array(d.loop.v, dtype=np.float64), t, 3.0), since[i], still, *fuel], axis=1)

    out = {}
    t = np.arange(0.0, at[-1], GRID_S)
    keep, s = state(t)
    out["grid"] = np.concatenate([t[keep][:, None], s], axis=1)
    rough, _ = ecuframe.evaluations(d.rows)
    ev = np.array([(t, c, v) for c in CYLINDERS for t, v in rough[c]], dtype=np.float64).reshape(-1, 3)
    keep, s = state(ev[:, 0])
    out["evals"] = np.concatenate([ev[keep], s], axis=1)
    cn = np.array(misfthreshold.rises(d.rows), dtype=np.float64).reshape(-1, 2)
    keep, s = state(cn[:, 0] - 0.02)                    # the moment before the frame that showed it
    out["counts"] = np.concatenate([cn[keep], s], axis=1)
    return out


def table_of(number, kept=None):
    path = tables.find(number)
    kept = tables.directory(kept)
    os.makedirs(kept, exist_ok=True)
    npz = os.path.join(kept, f"light-{number}-{LAYOUT}.npz")
    if not os.path.exists(npz) or os.path.getmtime(npz) < os.path.getmtime(path):
        np.savez_compressed(npz, **build(path))
    with np.load(npz) as z:
        return {k: z[k] for k in KINDS}


def captures(last=None):
    import bus
    return [n for n in sorted(bus.fixtures()) if n >= FIRST and (last is None or n <= last)]


def gather(numbers=None, kept=None, workers=3):
    """{kind: {column: array}}, every capture's rows one after the other,
    `capture` among them."""
    numbers = captures() if numbers is None else numbers
    with concurrent.futures.ProcessPoolExecutor(workers) as pool:
        got = list(pool.map(table_of, numbers, [kept] * len(numbers)))
    out = {}
    for kind, own in KINDS.items():
        a = np.concatenate([g[kind] for g in got])
        out[kind] = {name: a[:, i] for i, name in enumerate(own + STATE)}
        out[kind]["capture"] = np.concatenate([np.full(len(g[kind]), n) for n, g in zip(numbers, got)])
    return out


def fuel(d):
    return np.stack([d[f"fuel{c}"] for c in CYLINDERS], axis=1)


def over_mean(f):
    """What each cylinder burns once the loop has put the mean right."""
    return f - f.mean(axis=1, keepdims=True)


def given(steps):
    """`steps` more to 4 alone, as the four burn it behind the loop."""
    return np.array([-steps / 4, -steps / 4, -steps / 4, 0.75 * steps])


def inside(d, load=ZONE):
    return (d["a6"] >= load[0]) & (d["a6"] < load[1]) & ~np.isnan(fuel(d)).any(axis=1)


def _in(d, name):
    known = {n: group(n) for n in np.unique(d["capture"])}
    return np.array([known[n] == name for n in d["capture"]], dtype=bool)


# --- the lambda ---------------------------------------------------------------

def lam(got, least=15.0):
    """[(the group, captures, seconds, the controller there, at the next load,
    the difference and its error between captures, 1 + controller times the
    part-load cell, the four's mean fuel, 4's)], % and steps. A capture counts
    with `least` seconds in both."""
    g = got["grid"]
    ok = (g["loop"] == 1) & (g["still"] <= STEADY_COUNTS) & (g["since"] >= SETTLED_S) & ~np.isnan(g["lam"])
    need = ((1 + g["lam"] / 100) * (1 + g["mul"] / 100) - 1) * 100
    here, there, f, out = ok & inside(g), ok & inside(g, NEXT), fuel(g), []
    for name, _ in GROUPS:
        rows = []
        for n in np.unique(g["capture"]):
            if group(n) != name:
                continue
            a, b = here & (g["capture"] == n), there & (g["capture"] == n)
            if min(a.sum(), b.sum()) * GRID_S < least:
                continue
            rows.append((a.sum() * GRID_S, 1 / (1 / a.sum() + 1 / b.sum()), g["lam"][a].mean(), g["lam"][b].mean(),
                         np.nanmean(need[a]) if not np.isnan(need[a]).all() else np.nan, f[a].mean(), f[a][:, 3].mean()))
        if rows:
            r = np.array(rows)
            w, d = r[:, 1] / r[:, 1].sum(), r[:, 2] - r[:, 3]
            m = (w * d).sum()
            error = np.sqrt((w * (d - m) ** 2).sum() / (len(r) - 1)) if len(r) > 1 else np.nan
            out.append((name, len(r), r[:, 0].sum(), (w * r[:, 2]).sum(), (w * r[:, 3]).sum(), m, error,
                        np.nansum(w * r[:, 4]) / w[~np.isnan(r[:, 4])].sum(), (w * r[:, 5]).sum(), (w * r[:, 6]).sum()))
    return out


# --- the dose -----------------------------------------------------------------

def dose(got):
    """[(the group, minutes, 4's fuel, 4's less the mean, its mean roughness,
    its evaluations at 3, 4 and 5 units and over a 1,000, the counts of 1, 2,
    3, 4)]."""
    e, g, c = got["evals"], got["grid"], got["counts"]
    out = []
    for name, _ in GROUPS:
        mine = inside(e) & _in(e, name) & (e["cylinder"] == 4)
        if not mine.any():
            continue
        r, f = e["rough"][mine], fuel(e)[mine]
        k = inside(c) & _in(c, name)
        out.append((name, (inside(g) & _in(g, name)).sum() * GRID_S / 60, f[:, 3].mean(), over_mean(f)[:, 3].mean(),
                    r.mean(), [1000 * (r >= u).mean() for u in (3, 4, 5)],
                    [int((k & (c["cylinder"] == n)).sum()) for n in CYLINDERS]))
    return out


def poisson(x, y, exposure, passes=40):
    """The logarithm of a rate as a line on `x` (its last column ones)."""
    b = np.zeros(x.shape[1])
    b[-1] = np.log(max(y.sum(), 0.5) / exposure.sum())
    for _ in range(passes):
        mu = exposure * np.exp(np.clip(x @ b, -20, 10))
        step = np.linalg.solve(x.T @ (x * mu[:, None]) + 1e-6 * np.eye(len(b)), x.T @ (y - mu))
        b += np.clip(step, -1, 1)
    return b


def _columns(d, keep):
    return np.stack([over_mean(fuel(d)[keep])[:, 3], (d["rpm"][keep] - 2250) / 200, (d["a6"][keep] - 41) / 5,
                     np.ones(keep.sum())], axis=1)


def _by_capture(d, keep):
    n = d["capture"][keep]
    return {k: np.where(n == k)[0] for k in np.unique(n)}


def _drawn(rows, pick):
    parts = [rows[k] for k in pick if k in rows]
    return np.concatenate(parts) if parts else np.zeros(0, dtype=int)


def rates(got, draws=40, seed=0, without=()):
    """{what: (now, its slope a step of 4's fuel less the mean, the slopes of
    the captures drawn again)}: 4's evaluations at 3 and 4 units and over, a
    1,000, and the ECU's counts a minute."""
    e, g, c = got["evals"], got["grid"], got["counts"]
    rng = np.random.default_rng(seed)
    ke = inside(e) & (e["cylinder"] == 4) & ~np.isin(e["capture"], without)
    kg = inside(g) & ~np.isin(g["capture"], without)
    kc = inside(c) & (c["cylinder"] == 4) & ~np.isin(c["capture"], without)
    xe, xg, xc = _columns(e, ke), _columns(g, kg), _columns(c, kc)
    re, rg, rc = _by_capture(e, ke), _by_capture(g, kg), _by_capture(c, kc)
    names, out = np.array(sorted(re)), {}
    picks = [rng.choice(names, len(names)) for _ in range(draws)]
    now = _in(e, NOW)[ke]
    for u in (3, 4):
        y = (e["rough"][ke] >= u).astype(np.float64)
        slope = poisson(xe, y, np.ones(len(y)))[0]
        out[f">= {u} units, a 1,000"] = (1000 * y[now].mean(), slope, np.array(
            [poisson(xe[i], y[i], np.ones(len(i)))[0] for i in (_drawn(re, p) for p in picks)]))

    def counted(i, j):
        """The grid's seconds and the counts gathered cell by cell."""
        def cells(x):
            return np.stack([np.round(2 * x[:, 0]) / 2, np.round(2 * x[:, 1]) / 2, np.round(x[:, 2])], axis=1)
        both = np.concatenate([cells(xg[i]), cells(xc[j])])
        cell, at = np.unique(both, axis=0, return_inverse=True)
        at = at.reshape(-1)
        minutes = np.bincount(at[:len(i)], minlength=len(cell)) * GRID_S / 60
        y = np.bincount(at[len(i):], minlength=len(cell)).astype(np.float64)
        return poisson(np.concatenate([cell, np.ones((len(cell), 1))], axis=1), y, np.maximum(minutes, GRID_S / 60))[0]

    minutes = _in(g, NOW)[kg].sum() * GRID_S / 60
    out["counted by the ECU, a minute"] = (
        _in(c, NOW)[kc].sum() / minutes, counted(np.arange(len(xg)), np.arange(len(xc))),
        np.array([counted(_drawn(rg, p), _drawn(rc, p)) for p in picks]))
    return out


def ratio(slope, steps):
    """How many times as often, with `steps` more to 4 alone."""
    return np.exp(slope * given(steps)[3])


# --- the network ----------------------------------------------------------------

def seconds(got):
    """(x, y, capture, cylinder): a row a second of driving in the stretch
    and a cylinder -- engine speed, load, the intake air, the spark, that
    cylinder's own fuel less the mean, which cylinder it is -- and its mean
    roughness in it.

    **Its own fuel alone, and one law for the four**: the releases moved 1
    against 4 every time, so a model shown all four fuels at once cannot
    say which of the two did it (a line put it on 1). Each cylinder was
    moved by other steps than the others, and what they share is the
    answer to a step of a cylinder's own."""
    e = got["evals"]
    keep = inside(e) & ~np.isnan(e["spark"])
    e = {k: v[keep] for k, v in e.items()}
    key, at = np.unique(np.stack([e["capture"], np.floor(e["t"]), e["cylinder"]], axis=1), axis=0, return_inverse=True)
    at = at.reshape(-1)
    n = np.bincount(at).astype(np.float64)

    def mean(v):
        return np.bincount(at, v) / n
    own = over_mean(fuel(e))[np.arange(len(e["t"])), e["cylinder"].astype(int) - 1]
    intake = np.where(np.isnan(e["intake"]), np.nanmean(e["intake"]), e["intake"])
    cyl = key[:, 2].astype(int)
    x = np.stack([mean(v) for v in (e["rpm"], e["a6"], intake, e["spark"], own)]
                 + [(cyl == c).astype(np.float64) for c in CYLINDERS], axis=1)
    return x, mean(e["rough"]), key[:, 0].astype(int), cyl


OWN = 4                          # the column of a cylinder's own fuel


class Several:
    """A few small networks from different starts, their answers' mean."""

    def __init__(self, x, y, seeds=SEEDS, passes=PASSES):
        self.nets = []
        for s in range(seeds):
            one = net.Net((x.shape[1], HIDDEN, 1), s)
            one.fit_scales(x, y[:, None])
            net.train(one, x, y[:, None], passes=passes, batch=128, rate=0.003, seed=s)
            self.nets.append(one)

    def predict(self, x):
        return np.mean([n.predict(x)[:, 0] for n in self.nets], axis=0)


class Line:
    """Each cylinder's own line in the conditions, one slope for the fuel."""

    @staticmethod
    def _wide(x):
        z = (x[:, :OWN] - (2250, 41, 15, 28)) / (200, 5, 10, 2)
        return np.concatenate([x[:, OWN:]] + [z * x[:, OWN + c:OWN + c + 1] for c in CYLINDERS], axis=1)

    def __init__(self, x, y):
        self.a = np.linalg.lstsq(self._wide(x), y, rcond=None)[0]
        self.slope = self.a[0]

    def predict(self, x):
        return self._wide(x) @ self.a


class Level:
    """Each cylinder's mean and nothing else."""

    def __init__(self, x, y):
        self.a = np.linalg.lstsq(x[:, OWN + 1:], y, rcond=None)[0]

    def predict(self, x):
        return x[:, OWN + 1:] @ self.a


def held(x, y, cap, cyl, folds=5, least=30, seed=1):
    """{model: (4,)}: by how much a capture's mean roughness of each
    cylinder is missed by a model that never saw the capture (those with
    `least` seconds)."""
    names = np.unique(cap)
    fold = dict(zip(np.random.default_rng(seed).permutation(names), np.arange(len(names)) % folds))
    of = np.array([fold[c] for c in cap])
    models = {"its mean": Level, "a line": Line, "the network": lambda a, b: Several(a, b, 2)}
    told = {k: np.zeros_like(y) for k in models}
    for k in range(folds):
        for name, make in models.items():
            told[name][of == k] = make(x[of != k], y[of != k]).predict(x[of == k])
    out = {}
    for name, p in told.items():
        out[name] = [np.sqrt(np.mean([(y[m] - p[m]).mean() ** 2 for m in ((cap == n) & (cyl == c) for n in names)
                                      if m.sum() >= least])) for c in CYLINDERS]
    return out


def by_cylinder(v, cyl):
    return np.array([v[cyl == c].mean() for c in CYLINDERS])


def more(model, x, cyl, steps):
    """The four's change of roughness with `steps` more to 4 alone, over the
    seconds `x`."""
    z = x.copy()
    z[:, OWN] += given(steps)[cyl - 1]
    return by_cylinder(model.predict(z) - model.predict(x), cyl)


# --- in words -------------------------------------------------------------------

def _four(v, form="%+.2f"):
    return " / ".join(form % x for x in v)


def report_lam(got, out=sys.stdout):
    print("the lambda controller at a light steady pedal (A6 %d-%d) and at the next load (%d-%d), one drive's own; %%"
          % (ZONE + NEXT), file=out)
    for name, n, s, here, there, d, error, need, mean, four in lam(got):
        print(f"  {name:20s} {n:2d} captures {s:5.0f} s: {here:+.2f} for {there:+.2f}, less it {d:+.2f} +- {error:.2f}; "
              f"with the part-load cell {need:+.1f}; fed, steps: the four's mean {mean:+.2f}, 4 {four:+.2f}", file=out)


def report_dose(got, out=sys.stdout):
    print("cylinder 4 there: roughness, evaluations at 3 / 4 / 5 units and over a 1,000, "
          "the ECU's counts on 1 / 2 / 3 / 4", file=out)
    for name, minutes, four, rel, mean, over, counts in dose(got):
        print(f"  {name:20s} {minutes:5.1f} min, fed {four:+.1f} (less the mean {rel:+.1f}): {mean:.2f}; "
              f"{_four(over, '%.1f')}; {_four(counts, '%d')}, 4's {counts[3] / minutes:.2f} a minute", file=out)


def report_ask(got, out=sys.stdout):
    x, y, cap, cyl = seconds(got)
    print(f"{len(x) // 4:,} s of {len(np.unique(cap))} captures; a capture's mean roughness of 1 / 2 / 3 / 4 "
          "missed by, the capture never seen:", file=out)
    for name, v in held(x, y, cap, cyl).items():
        print(f"  {name:12s} {_four(v, '%.3f')}", file=out)
    now = np.array([group(c) == NOW for c in cap])
    here = x[now], cyl[now]
    print(f"  {NOW}, told from the captures before alone: "
          f"{_four(by_cylinder(Several(x[~now], y[~now]).predict(x[now]), cyl[now]))}; "
          f"the car {_four(by_cylinder(y[now], cyl[now]))}", file=out)
    model, line, rng, names = Several(x, y), Line(x, y), np.random.default_rng(2), np.unique(cap)
    again, slopes = [], []
    for _ in range(12):
        rows = np.concatenate([np.where(cap == c)[0] for c in rng.choice(names, len(names))])
        again.append(Several(x[rows], y[rows], 1))
        slopes.append(Line(x[rows], y[rows]).slope)
    print(f"  a step of a cylinder's own fuel, one line for the four: {line.slope:+.3f} +- {np.std(slopes):.3f}", file=out)
    r = rates(got)
    print("4 alone given more, the others left (a step 0.78 % of its fuel); the lambda loop takes back a quarter "
          "of a step from all four", file=out)
    most = np.quantile(over_mean(fuel(got["evals"])[inside(got["evals"])])[:, 3], 0.95)
    stands = over_mean(fuel(got["evals"])[inside(got["evals"]) & _in(got["evals"], NOW)])[:, 3].mean()
    for steps in (1, 2, 3, 4):
        error = np.std([more(m, *here, steps) for m in again], axis=0)
        print(f"  +{steps}: the lambda controller {-100 * steps / 4 / 128:+.2f} %; 4 burns {75 * steps / 128:+.1f} %; "
              f"roughness {_four(more(model, *here, steps))} (+- {_four(error, '%.2f')}), 4 by the line "
              f"{more(line, *here, steps)[3]:+.2f}"
              + ("" if stands + given(steps)[3] <= most else " -- MORE THAN 4 WAS EVER FED THERE"), file=out)
        for name, (level, slope, drawn) in r.items():
            lo, hi = np.percentile(ratio(drawn, steps), [2.5, 97.5])
            print(f"      4 {name}: {level:.2f} -> {level * ratio(slope, steps):.2f} "
                  f"({level * lo:.2f} to {level * hi:.2f})", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("lam", "dose", "ask", "tables"))
    ap.add_argument("captures", nargs="*", type=int)
    ap.add_argument("--last", type=int, help="captures to this one")
    ap.add_argument("--tables", help="where the tables are kept")
    a = ap.parse_args(argv)
    got = gather(a.captures or captures(a.last), a.tables)
    if a.what == "tables":
        print({k: len(v["t"]) for k, v in got.items()})
    else:
        {"lam": report_lam, "dose": report_dose, "ask": report_ask}[a.what](got)
    return 0


if __name__ == "__main__":
    sys.exit(main())
