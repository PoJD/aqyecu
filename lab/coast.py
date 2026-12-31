#!/usr/bin/env python3
"""The road's drag, by this car's own coast-downs.

`road.py` weighs the engine by the car's acceleration, and one weight on
that scale was never the car's: the drag, which it takes from the published
shape (`road.ROAD`). A coast out of gear, the engine idling by itself, is
the drag and the road's slope and nothing else; the same stretch driven
both ways tells the two apart, and a phone's barometer beside the capture
says the slope besides (`slope.py`). *The owner*, 31/12/2026: four runs
beside capture `167`, docs/engine-health/plan.md, *The touches and the
coast-downs*.

    k (v0^2 - v1^2) / 2 = a s + c x the integral of (v - w)^2 ds + g (h1 - h0)

between two moments a second apart: `k` the car with its turning wheels over
the car, `a` what does not go with the speed, `c` what goes with its square,
`w` a steady wind along the stretch, `h` the road's height -- **one profile
for every run of both ways, by the place along the stretch**, a point every
`KNOT` metres, fitted to the coasts and to the barometer at once. The
barometer has the cabin's own fall in it (by the speed squared, which passes
for drag in one run and cancels over the two ways) and an offset a run, both
fitted. Straight in every unknown: least squares.

**The two clocks and the road speed's scale come from the place, not from
the speed** as `slope.lag()` has them: on a coast the speed falls evenly
and a shift of the clock passes for a scale. The GPS's place along the line
is set against the metres the wheels counted, one shift and one scale for
every run.

**This file reads the phone's places, and `slope.py` does not**: it turns
them into metres along one straight line, prints none, and the recording is
the owner's, in no repository.

    python lab/coast.py PHONE_DIR --capture NN [--air degC] [--hpa P]

**The full throttle before each coast** (`before()`): the pulls the phone
held, the torque at the crank by `road.py`'s scale with the slope under them
(the barometer, the cabin's fall as fitted here) -- the drag as the published
shape has it, since every kept curve was taught on that one.

What it measures is the drag *over the car's mass* (`road.MASS`, taken): a
mass 2 % off is 2 % of every newton here -- and of the engine's own torque
by `road.py`, so the two stay right to each other. `numpy` alone."""
import argparse
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import canlog  # noqa: E402
import pull  # noqa: E402
import road  # noqa: E402
import slope  # noqa: E402
import tables  # noqa: E402

G = 9.81
#: A coast: at least this long, begun and ended at these road speeds, km/h,
#: the engine under this speed and the brake never on.
LEAST_S, FROM_KMH, TO_KMH, IDLE_RPM = 30.0, 80.0, 42.0, 1300.0
#: The road's height, a point every so many metres; the pieces, s.
KNOT, STEP_S, DT = 60.0, 1.0, 0.02
#: What a piece's energy and the barometer are trusted to: m2/s2, m.
TRUST_E, TRUST_H = 1.0, 0.15
#: How far off its line a fix may stand, m, for the stretch to be one road.
STRAIGHT = 25.0


def coasts(table):
    """[(from, to)] in the capture's seconds: out of gear, the engine at
    its idle, the brake let go."""
    known = ~np.isnan(table["kmh"]) & ~np.isnan(table["rpm"])
    t, kmh, rpm, brake = (table[k][known].astype(np.float64) for k in ("t", "kmh", "rpm", "brake"))
    free = (kmh > 38.0) & (rpm < IDLE_RPM) & (brake == 0) & (rpm < 0.9 * kmh * road.RATIOS[5])
    # the engine at its idle under 45 km/h is near 5th's own ratio: a coast begun faster holds down to there
    out, start = [], None
    for i in range(len(t)):
        if start is None:
            if free[i] and kmh[i] >= FROM_KMH:
                start = i
        elif brake[i] or rpm[i] >= IDLE_RPM or kmh[i] <= 38.0 or t[i] - t[i - 1] > 1.0:
            if t[i - 1] - t[start] >= LEAST_S and kmh[i - 1] <= TO_KMH:
                out.append((t[start] + 0.5, t[i - 1] - 0.5))
            start = None
    if start is not None and t[-1] - t[start] >= LEAST_S and kmh[-1] <= TO_KMH:
        out.append((t[start] + 0.5, t[-1] - 0.5))
    return out


def along(directory, spans):
    """{t: the fixes' time, s since 1970; x: metres along the stretch;
    baro: the barometer's height, m}, the line laid through the fixes of
    `spans` (the phone's time); SystemExit where they are not one straight."""
    with open(os.path.join(directory, "Location.csv"), newline="") as f:
        fixes = list(csv.DictReader(f))
    lat, lon = (np.array([float(r[k]) for r in fixes]) for k in ("latitude", "longitude"))
    phone = slope.read(directory)
    at = np.stack([(lon - lon.mean()) * 111320.0 * np.cos(np.radians(lat.mean())), (lat - lat.mean()) * 111200.0], axis=1)
    held = np.zeros(len(lat), dtype=bool)
    for a, b in spans:
        held |= (phone["t"] > a) & (phone["t"] < b)
    if held.sum() < 40:
        raise SystemExit("the phone did not record through the coasts")
    middle = at[held].mean(axis=0)
    line = np.linalg.svd(at[held] - middle, full_matrices=False)[2]
    if np.abs((at[held] - middle) @ line[1]).max() > STRAIGHT:
        raise SystemExit("the coasts were not driven on one straight stretch")
    return {"t": phone["t"], "x": (at - middle) @ line[0], "baro": phone["baro"]}


def driven(t, v, a, b):
    """(times, m/s, metres) of a run on an even clock."""
    g = np.arange(a, b, DT)
    w = np.interp(g, t, v)
    return g, w, np.concatenate([[0.0], np.cumsum((w[1:] + w[:-1]) / 2 * DT)])


def clocks(phone, t, v, runs):
    """(shift, scale, rms m, [each run's way], [each run's start, m]):
    one shift of the phone's time and one scale of the road speed for all
    the runs, the wheels' metres laid on the GPS's place. `phone["t"]` is on
    the capture's clock already, by the laptop's."""
    best = None
    made = [driven(t, v, a - 4, b + 4) for a, b in runs]
    ways = [1.0 if np.interp(b, phone["t"], phone["x"]) > np.interp(a, phone["t"], phone["x"]) else -1.0 for a, b in runs]
    for shift in np.arange(-6.0, 6.01, 0.05):
        A, y = [], []
        for k, ((a, b), (g, _, s), way) in enumerate(zip(runs, made, ways)):
            m = (phone["t"] - shift > a) & (phone["t"] - shift < b)
            row = np.zeros((m.sum(), 1 + len(runs)))
            row[:, 0], row[:, 1 + k] = way * (np.interp(phone["t"][m] - shift, g, s) - np.interp(a, g, s)), 1.0
            A.append(row)
            y.append(phone["x"][m])
        A, y = np.concatenate(A), np.concatenate(y)
        co, *_ = np.linalg.lstsq(A, y, rcond=None)
        rms = float(np.sqrt(np.mean((y - A @ co) ** 2)))
        if best is None or rms < best[2]:
            best = (float(shift), float(co[0]), rms, ways, [float(c) for c in co[1:]])
    return best


def fit(phone, t, v, runs, clock, windy=True):
    """{a: m/s2; c: 1/m, over the mass; w: m/s along the line; cabin: m at
    144 km/h; cov: of (a, c); left: m2/s2 a piece; knots, height}."""
    shift, scale, _, ways, starts = clock
    pieces, seen = [], []
    for (a, b), way, x0 in zip(runs, ways, starts):
        g, w, s = driven(t, v * scale, a, b)
        x = x0 + way * s
        i2, i3 = (np.concatenate([[0.0], np.cumsum((w[1:] ** p + w[:-1] ** p) / 2 * DT)]) for p in (2, 3))
        smooth = np.convolve(w, np.ones(11) / 11, "same")
        at = np.arange(10, len(g) - 10, int(round(STEP_S / DT)))
        pieces.append((x[at], s[at], i2[at], i3[at], smooth[at], way))
        m = (phone["t"] - shift > a) & (phone["t"] - shift < b)
        seen.append((np.interp(phone["t"][m] - shift, g, x), np.interp(phone["t"][m] - shift, g, w), phone["baro"][m]))
    low = min(p[0].min() for p in pieces) - KNOT
    knots = np.arange(low, max(p[0].max() for p in pieces) + 2 * KNOT, KNOT)
    n = len(knots)

    def level(x):
        i = np.clip(((x - low) / KNOT).astype(int), 0, n - 2)
        f = (x - low) / KNOT - i
        H = np.zeros((len(x), n))
        H[np.arange(len(x)), i], H[np.arange(len(x)), i + 1] = 1 - f, f
        return H
    k = 1 + road.WHEELS_J / road.RADIUS ** 2 / road.MASS
    total = 4 + n + len(runs)
    A, y = [], []
    for x, s, i2, i3, w, way in pieces:
        row = np.zeros((len(x) - 1, total))
        row[:, 0], row[:, 1] = np.diff(s), np.diff(i3)
        row[:, 2] = -2 * way * np.diff(i2) * (1.0 if windy else 0.0)
        row[:, 4:4 + n] = G * np.diff(level(x), axis=0)
        A.append(row / TRUST_E)
        y.append(k * (w[:-1] ** 2 - w[1:] ** 2) / 2 / TRUST_E)
    energy = sum(len(p) for p in y)
    for r, (x, w, baro) in enumerate(seen):
        row = np.zeros((len(x), total))
        row[:, 3], row[:, 4:4 + n], row[:, 4 + n + r] = (w / slope.CABIN_V) ** 2, level(x), 1.0
        A.append(row / TRUST_H)
        y.append(baro / TRUST_H)
    data = sum(len(p) for p in y)
    bend = np.zeros((n - 1, total))         # the profile smooth to a metre a knot, and its zero set
    for j in range(n - 2):
        bend[j, 4 + j:7 + j] = 1.0, -2.0, 1.0
    bend[-1, 4 + n // 2] = 100.0
    A, y = np.concatenate(A + [bend]), np.concatenate(y + [np.zeros(n - 1)])
    co, *_ = np.linalg.lstsq(A, y, rcond=None)
    left = y[:data] - A[:data] @ co
    spread = float(np.std(left[:energy])) * TRUST_E
    cov = np.linalg.pinv(A.T @ A)[:2, :2] * max(spread / TRUST_E, 0.0) ** 2
    c, w = float(co[1]), float(co[2] / co[1])
    return {"a": float(co[0]) - c * w * w, "c": c, "w": w, "cabin": float(co[3]), "cov": cov, "left": spread,
            "baro": float(np.std(left[energy:])) * TRUST_H, "knots": knots, "height": co[4:4 + n]}


def newtons(found, kmh):
    """(the drag, N, its error) at a road speed in still air."""
    q = np.array([1.0, (kmh / 3.6) ** 2])
    return road.MASS * float(q @ [found["a"], found["c"]]), road.MASS * float(np.sqrt(q @ found["cov"] @ q))


def before(directory, capture, when, clock, found):
    """The rows of `pull.rows()` the phone held, with the slope under them
    (`grade`) and the torque with it in (`nm`); None where there is none."""
    phone = slope.read(directory)
    phone["t"] = phone["t"] - when - clock[0]
    phone["h"] = phone["baro"] - found["cabin"] * (phone["v"] / slope.CABIN_V) ** 2
    r = pull.rows([capture])
    if not len(r["t"]):
        return None
    m = (r["t"] > phone["t"][0] + slope.REACH_S + 1) & (r["t"] < phone["t"][-1] - slope.REACH_S - 1)
    if not m.any():
        return None
    r = {name: column[m] for name, column in r.items()}
    r["grade"] = slope.grade(phone, r["t"] + 0.25)
    r["scale"], r["east"], r["north"] = np.full(m.sum(), clock[1]), np.zeros(m.sum()), np.zeros(m.sum())
    r["nm"] = slope.torque(r)
    return r


def report(directory, capture, celsius=None, hpa=None, out=sys.stdout):
    path = tables.find(capture)
    table, when = tables.table_of(path), canlog.host_clock(path)
    if when is None:
        raise SystemExit(f"{path}: no clock of the laptop's at its first frame")
    runs = coasts(table)
    if len(runs) < 2:
        raise SystemExit(f"{path}: {len(runs)} whole coasts out of gear; two and more are wanted, both ways")
    known = ~np.isnan(table["kmh"])
    t, v = table["t"][known].astype(np.float64), table["kmh"][known].astype(np.float64) / 3.6
    phone = along(directory, [(a + when.timestamp(), b + when.timestamp()) for a, b in runs])
    phone["t"] = phone["t"] - when.timestamp()
    clock = clocks(phone, t, v, runs)
    print(f"{os.path.basename(path)}: {len(runs)} coasts, {sum(b - a for a, b in runs):.0f} s; the phone's clock {clock[0]:+.1f} s from the "
          f"laptop's, the GPS's metres {clock[1]:.4f} of the bus's, {clock[2]:.1f} m between them", file=out)
    for (a, b), way in zip(runs, clock[3]):
        print(f"  {a:7.1f}-{b:7.1f} s  {np.interp(a, t, v) * 3.6:5.1f} to {np.interp(b, t, v) * 3.6:4.1f} km/h, "
              f"{'there' if way > 0 else 'back'}", file=out)
    if len(set(clock[3])) < 2:
        raise SystemExit("  all one way: the slope and the drag are not told apart")
    found = fit(phone, t, v, runs, clock)
    rho = None if hpa is None or celsius is None else hpa * 100 / 287.05 / (273.15 + celsius)
    print(f"  the drag: {found['a'] / G:.4f} of the weight and {found['c'] * road.MASS:.3f} N a (m/s)^2"
          + (f" ({found['c'] * road.MASS / 0.5 / rho:.2f} m2 in air of {rho:.3f} kg/m3)" if rho else "")
          + f"; the wind along the stretch {abs(found['w']):.1f} m/s; the height over it {np.ptp(found['height']):.1f} m; the cabin reads "
          f"{found['cabin']:.1f} m higher at 144 km/h", file=out)
    pairs = [(i, i + 1) for i in range(0, len(runs) - 1, 2) if clock[3][i] != clock[3][i + 1]]
    apart = [fit(phone, t, v, [runs[i] for i in p], (clock[0], clock[1], clock[2], [clock[3][i] for i in p], [clock[4][i] for i in p]))
             for p in pairs]
    print("  km/h   N, this car       the pairs apart     the published shape   the difference in 4th, Nm at the crank", file=out)
    for kmh in (50, 70, 90, 110, 130, 150):
        n, e = newtons(found, kmh)
        said = road.MASS * (road.ROAD[0] + road.ROAD[1] * (kmh / 3.6) ** 2)
        print(f"  {kmh:4d}   {n:4.0f} +- {e:3.0f}{'  ' if kmh <= 90 else ' *'}     {' / '.join(f'{newtons(f, kmh)[0]:.0f}' for f in apart):18s}  {said:4.0f}"
              f"                  {(n - said) * road.metres(4):+.1f}", file=out)
    print("  (* over the coasts' own speeds: drawn on by the square)", file=out)
    r = before(directory, capture, when.timestamp(), clock, found)
    if r is not None:
        kept = pull.kept_curve().predict(r)
        print("  full throttle beside the phone: s, gear, rpm, the slope %, Nm at the crank by the road, the kept curve's (pull.py)", file=out)
        for p in np.unique(r["pull"]):
            m = r["pull"] == p
            print(f"  {r['t'][m][0]:7.1f} s  {int(r['gear'][m][0])}  {r['rpm'][m].min():5,.0f}-{r['rpm'][m].max():5,.0f}  "
                  f"{100 * r['grade'][m].mean():+5.2f}  {r['nm'][m].mean():4.0f}  {kept[m].mean():4.0f}", file=out)
    return found, clock


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("phone", metavar="PHONE_DIR", help="the recording's directory: Location.csv and Barometer.csv")
    ap.add_argument("--capture", required=True, metavar="NN")
    ap.add_argument("--air", type=float, metavar="C", help="the outside air, degC: the drag as an area (with --hpa)")
    ap.add_argument("--hpa", type=float, metavar="P", help="the pressure at the road, hPa")
    args = ap.parse_args(argv)
    report(args.phone, args.capture, args.air, args.hpa)
    return 0


if __name__ == "__main__":
    sys.exit(main())
