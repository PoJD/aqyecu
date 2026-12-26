#!/usr/bin/env python3
"""The car on the road: the engine's torque in gear, off the car's own
acceleration.

Step 6 of docs/proposals.md's F15. Steps 3 and 4 learnt the engine from its
own speed, which is the engine's only with the driveline open: 69 s off
the idle in eleven captures. In gear the speed is the road's -- and then
the car is the scale the engine stands on: with the gear known, what the
engine gives at the crank is what speeds a ton and a third up, less what
the road takes.

    torque at the crank = (mass x acceleration + the road's drag) x the metres a radian of the crank

A row is half a second in one gear, the clutch closed and the brake let go
all through it (`rows()`): the road speed's slope over the second round
it, by the adapter's clock, and the means of what the ECU said.

**What the scale can weigh, and what not** (the lesson of this step):

* **The road's slope is in every row**, a per cent of gradient 0.1 m/s2,
  and no frame carries it. Over many drives it comes to nought -- but only
  where the foot does not answer it. **At a held speed the driver gives
  more uphill**, so the rows of a high load at a steady speed are the
  uphill ones and the road's torque there reads far too low
  (`part()`). **At full throttle the foot gives all whatever the road**,
  and there the scale is fair (`full()`).
* **The road's own drag cannot be told from the motored engine** on these
  drives (`drag()`): some four minutes on the fuel's cut in gear, and a
  lift comes more often downhill. The road is taken as the car's
  published shape (`ROAD`), and the motored engine it then leaves is set
  beside the ECU's own figure for it.
* **The spark's worth cannot be read off the spark as it happens to
  stand** (`worth()`): in a cell of the engine speed and the load it
  stands where the map, the knock control and the intake air put it, each
  with a cause of its own. The same lesson as step 5's first network.

    python lab/road.py [CAPTURE...]        # the rows, the road, full throttle, part load
    python lab/road.py --spark             # what a degree would seem to be worth, and why it is not

Reads the pass tables (`tables.py`); `numpy` alone."""
import argparse
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tables  # noqa: E402

#: Engine rpm a km/h in gears 2 to 5: the captures' own medians.
RATIOS = {2: 76.2, 3: 49.55, 4: 37.7, 5: 30.66}
#: How far the ratio may stand off its gear's for the clutch to be taken as closed.
CLOSED = 0.015
#: A row's length, s, and the stretch the road speed's slope is taken over.
ROW_S, SLOPE_S = 0.5, 1.0
#: The car with its driver and half a tank, kg; the engine's own inertia
#: and the four wheels', kg m2 (the twin's; a wheel 0.9), the wheel's radius m.
MASS, ENGINE_J, WHEELS_J, RADIUS = 1350.0, 0.145, 3.6, 0.31
#: The road as the car's published shape has it: a rolling drag of 0.012
#: and a drag area of 0.38 x 2.1 m2 -- m/s2, and m/s2 a (m/s)^2.
ROAD = (0.012 * 9.81, 0.5 * 1.25 * 0.38 * 2.1 / MASS)
#: The ECU's own torque on 0x280: Nm a bit of its byte 7, and the Nm it
#: takes for the engine's drag, at nought and a rpm (canfuel's
#: docs/firmware/can-decoding.md, *The torque byte's scale*).
NM_BIT, DRAG_NM = 1.06, (9.66, 0.0069)
#: The road speed a row has to keep, km/h.
SLOWEST = 20.0
COLUMNS = ("capture", "t", "gear", "v", "a", "rpm", "air", "plate", "spark", "lam", "load", "intake", "coolant", "cut",
           "said", "loop")


def metres(gear):
    """Metres of road a radian of the crank, in `gear`."""
    return (1 / 3.6) / (RATIOS[gear] * 2 * math.pi / 60)


def moved(gear):
    """The mass the engine has to speed up in `gear`, kg: the car, its
    wheels and the engine itself as the road sees them."""
    return MASS + WHEELS_J / RADIUS ** 2 + ENGINE_J / metres(gear) ** 2


def _held(v):
    i = np.where(~np.isnan(v), np.arange(len(v)), 0)
    np.maximum.accumulate(i, out=i)
    return v[i]


def rows(table, number=0):
    """The half seconds in one gear with the clutch closed and the brake
    let go: {column: array}. By the adapter's clock, not by the rows: the
    ECU's pass is longer than a hundredth of a second at speed and the
    adapter loses some."""
    t = table["t"].astype(np.float64)
    if len(t) < 100:
        return {k: np.zeros(0) for k in COLUMNS}
    g = lambda k: _held(table[k].astype(np.float64))                    # noqa: E731
    rpm, kmh = g("rpm"), g("kmh")
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(kmh > 1, rpm / kmh, 0.0)
    gear = np.zeros(len(rpm), dtype=int)
    for k, r in RATIOS.items():
        gear[np.abs(ratio / r - 1) < CLOSED] = k
    said = g("torque")
    cols = {k: g(k) for k in ("air", "plate", "spark", "lam", "load", "intake", "coolant", "cut", "loop")}
    brake = np.nan_to_num(table["brake"].astype(np.float64)) > 0
    out = {k: [] for k in COLUMNS}
    lead = (SLOPE_S - ROW_S) / 2
    edges = np.arange(t[0] + lead, t[-1] - SLOPE_S, ROW_S)
    first, last = np.searchsorted(t, edges), np.searchsorted(t, edges + ROW_S)
    wide0, wide1 = np.searchsorted(t, edges - lead), np.searchsorted(t, edges + ROW_S + lead)
    for a, b, wa, wb in zip(first, last, wide0, wide1):
        if b - a < 0.5 * ROW_S / tables.PASS_S or wb - wa < 0.5 * SLOPE_S / tables.PASS_S:
            continue                                # the adapter caught too little of it
        k = gear[a]
        if k == 0 or np.any(gear[wa:wb] != k) or kmh[wa:wb].min() < SLOWEST or brake[wa:wb].any():
            continue
        x = t[wa:wb] - t[wa:wb].mean()
        s = slice(a, b)
        out["capture"].append(number)
        out["t"].append(t[a])
        out["gear"].append(k)
        out["v"].append(kmh[s].mean() / 3.6)
        out["a"].append(float(np.dot(x, kmh[wa:wb] - kmh[wa:wb].mean()) / np.dot(x, x)) / 3.6)
        out["rpm"].append(rpm[s].mean())
        out["said"].append(said[s].mean())
        for name, v in cols.items():
            out[name].append(v[s].mean())
    return {k: np.array(v, dtype=np.float64) for k, v in out.items()}


def of(captures, tables_dir=None):
    """The rows of `captures` as one table."""
    found = [rows(tables.table_of(tables.find(c), tables_dir), c) for c in captures]
    return {k: np.concatenate([f[k] for f in found]) for k in COLUMNS}


def said(r):
    """The ECU's own figure for the torque at the crank, Nm: the torque it
    says less the drag it reckons."""
    return NM_BIT * r["said"] - (DRAG_NM[0] + DRAG_NM[1] * r["rpm"])


def torque(r, road=ROAD):
    """The engine's torque at the crank, Nm, each row: what speeds the car
    up and what the road takes."""
    gear = r["gear"].astype(int)
    k = np.array([metres(g) for g in gear])
    eff = np.array([moved(g) for g in gear])
    return (eff * r["a"] + MASS * (road[0] + road[1] * r["v"] ** 2)) * k


def drag(r, out=sys.stdout):
    """The seconds on the fuel's cut. The road and the motored engine
    fitted together -- (c0 m/s2, c2 1/m, the motored engine's Nm at 2,000
    rpm, its rise a thousand rpm) -- which these drives do not tell apart,
    and the motored engine `ROAD` leaves, by gear and engine speed."""
    m = (r["cut"] > 0.99) & (r["plate"] < 5.0)
    gear = r["gear"][m].astype(int)
    k = np.array([metres(g) for g in gear])
    eff = np.array([moved(g) for g in gear])
    lost = -r["a"][m] * eff / MASS
    A = np.stack([np.ones(m.sum()), r["v"][m] ** 2, 1 / (k * MASS), (r["rpm"][m] - 2000) / 1000 / (k * MASS)], 1)
    co, *_ = np.linalg.lstsq(A, lost, rcond=None)
    print(f"the fuel's cut in gear, {m.sum() * ROW_S:.0f} s. Fitted free, the road is {co[0]:+.3f} + {co[1] * 1e4:.1f}e-4 v^2 m/s2 "
          f"-- a rolling drag of {co[0] / 9.81:+.4f} and a drag area of {co[1] * MASS / (0.5 * 1.25):.2f} m2, which no car has: "
          f"the road and the engine it turns are not told apart", file=out)
    motored = -torque({k2: v[m] for k2, v in r.items()}, ROAD)
    print(f"  with the road as the car's published shape ({ROAD[0] / 9.81:.3f}, {ROAD[1] * MASS / (0.5 * 1.25):.2f} m2), the motored "
          f"engine, Nm (the ECU's own figure for its drag), and capture by capture:", file=out)
    for g in (3, 4, 5):
        for a, b in ((1500, 2000), (2000, 2500), (2500, 3200), (3200, 4200)):
            w = (gear == g) & (r["rpm"][m] >= a) & (r["rpm"][m] < b)
            if w.sum() >= 30:
                each = [float(np.median(motored[w & (r["capture"][m] == c)])) for c in np.unique(r["capture"][m][w])
                        if (w & (r["capture"][m] == c)).sum() >= 8]
                print(f"    gear {g}, {a:,}-{b:,} rpm: {np.median(motored[w]):4.0f} ({DRAG_NM[0] + DRAG_NM[1] * (a + b) / 2:.0f})"
                      f"   {' '.join(f'{v:.0f}' for v in each)}", file=out)
    return co


def laws(r):
    """What step 4's written law and the twin's own give for each row, Nm
    at the crank, the manifold taken as settled: (step 4's, the twin's)."""
    import crank
    got = []
    for model in (crank.Crank.kept(), crank.Crank.twin()):
        q = model.q
        p = model.level(r["air"], r["rpm"])
        burn, loss = model.work(model.charge(p), r["spark"], r["cut"], r["rpm"], r["coolant"])
        got.append((q["still"] + q["by_p"] * p + burn - loss) / math.pi - (q["fric"] + q["fric_slope"] * (r["rpm"] - q["fric_rpm"])))
    return got


def _warm(r):
    return (r["cut"] < 0.01) & (r["coolant"] > 70)


def full(r, out=sys.stdout):
    """Full throttle, where the foot does not answer the road: the road's
    torque beside the ECU's own, step 4's law and the twin's, by gear and
    engine speed. {(gear, rpm): (rows, the road's, its error, the ECU's,
    step 4's, the twin's)}."""
    t, ecu = torque(r), said(r)
    four, twin = laws(r)
    m = _warm(r) & (r["plate"] >= 70)
    got = {}
    print(f"full throttle, {m.sum() * ROW_S:.0f} s: the torque at the crank, Nm", file=out)
    print(f"{'':>24}{'s':>6}{'the road':>12}{'the ECU':>10}{'step 4':>9}{'the twin':>10}", file=out)
    for g in (3, 4, 5):
        for a, b in ((1800, 2600), (2600, 3400), (3400, 4200), (4200, 5000), (5000, 6400)):
            w = m & (r["gear"] == g) & (r["rpm"] >= a) & (r["rpm"] < b)
            if w.sum() >= 30:
                got[g, a] = (int(w.sum()), float(t[w].mean()), float(t[w].std() / math.sqrt(w.sum())), float(ecu[w].mean()),
                             float(four[w].mean()), float(twin[w].mean()))
                n, road, err, e, f, tw = got[g, a]
                print(f"  gear {g}, {a:,}-{b:,} rpm{n * ROW_S:6.0f}{road:8.0f} ±{err:2.0f}{e:10.0f}{f:9.0f}{tw:10.0f}", file=out)
    if m.sum():
        print(f"  all of it: the road {t[m].mean():.0f}, the ECU {ecu[m].mean():.0f}, step 4 {four[m].mean():.0f}, "
              f"the twin {twin[m].mean():.0f}", file=out)
    return got


#: A6's edges the part load is shown by.
LOADS = (15, 35, 55, 80, 110)


def part(r, out=sys.stdout):
    """A held speed (within 0.3 m/s2) under full throttle, by load: the
    road's torque, which the slope the driver answers spoils, beside the
    ECU's own and step 4's law, which never saw a gear."""
    t, ecu = torque(r), said(r)
    four, _ = laws(r)
    m = _warm(r) & (r["plate"] < 70) & (np.abs(r["a"]) < 0.3)
    got = {}
    print(f"a held speed, {m.sum() * ROW_S:.0f} s: the torque at the crank, Nm -- the road's stays near what a flat road asks "
          f"whatever the load: a high load at a held speed is a hill or a wind", file=out)
    print(f"{'':>30}{'s':>6}{'the road':>10}{'the ECU':>10}{'step 4':>9}", file=out)
    for a, b in ((1200, 1800), (1800, 2400), (2400, 3000), (3000, 3600)):
        for c, d in zip(LOADS, LOADS[1:]):
            w = m & (r["rpm"] >= a) & (r["rpm"] < b) & (r["load"] >= c) & (r["load"] < d)
            if w.sum() >= 40:
                got[a, c] = (int(w.sum()), float(t[w].mean()), float(ecu[w].mean()), float(four[w].mean()))
                print(f"  {a:,}-{b:,} rpm, A6 {c:>3}-{d:<3}{w.sum() * ROW_S:8.0f}{got[a, c][1]:10.0f}{got[a, c][2]:10.0f}{got[a, c][3]:9.0f}",
                      file=out)
    if m.sum():
        e = four[m] - ecu[m]
        print(f"  step 4's law against the ECU's own over all of it: {e.mean():+.1f} Nm at the mean, {np.abs(e).mean():.1f} at the "
              f"mean of the misses", file=out)
    return got


def worth(r, out=sys.stdout):
    """What a degree of spark would seem to be worth, read off the spark as
    it happens to stand inside cells of the gear, 250 rpm and 8 of A6:
    {where: (rows, % of the torque a degree earlier, its error)} -- not an
    experiment, and it shows."""
    t = torque(r)
    cell = (r["gear"] * 1e6 + np.floor(r["rpm"] / 250) * 1e3 + np.floor(r["load"] / 8)).astype(np.int64)
    got = {}
    for name, mask in (("a light load, A6 under 45", _warm(r) & (r["load"] < 45)),
                       ("A6 45 to 80", _warm(r) & (r["load"] >= 45) & (r["load"] < 80)),
                       ("A6 over 80, the plate under 70", _warm(r) & (r["load"] >= 80) & (r["plate"] < 70)),
                       ("full throttle", _warm(r) & (r["plate"] >= 70))):
        num = den = 0.0
        n = 0
        for c in np.unique(cell[mask]):
            w = mask & (cell == c)
            ds = r["spark"][w] - r["spark"][w].mean()
            if w.sum() < 30 or ds.std() < 0.5:
                continue
            X = np.stack([ds, r["load"][w] - r["load"][w].mean(), r["rpm"][w] - r["rpm"][w].mean(), np.ones(w.sum())], 1)
            y = t[w] / max(t[w].mean() + 28.0, 20.0)                     # a share of the torque the burns give
            b = np.linalg.lstsq(X, y, rcond=None)[0]
            v = (y - X @ b).var() / (ds.var() * w.sum())
            num, den, n = num + b[0] / v, den + 1 / v, n + int(w.sum())
        if den:
            got[name] = (n, 100 * num / den, 100 / math.sqrt(den))
            print(f"  {name}: {n * ROW_S:.0f} s; a degree earlier seems worth {got[name][1]:+.1f} % ± {got[name][2]:.1f} of the torque",
                  file=out)
    return got


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("captures", nargs="*", type=int)
    ap.add_argument("--spark", action="store_true", help="what a degree would seem to be worth")
    ap.add_argument("--tables")
    a = ap.parse_args(argv)
    import strokes
    captures = a.captures or [c for c in strokes.captures() if c >= 120]
    r = of(captures, a.tables)
    by = {g: int((r["gear"] == g).sum()) for g in RATIOS}
    print(f"{len(r['t']) * ROW_S:,.0f} s in gear with the clutch closed and the brake let go, in captures "
          f"{', '.join(map(str, captures))}: " + ", ".join(f"{n * ROW_S:.0f} s in {g}" for g, n in by.items()))
    if a.spark:
        print("the spark as it happens to stand, cell by cell -- no experiment:")
        worth(r)
        return 0
    drag(r)
    full(r)
    part(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
