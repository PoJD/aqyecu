#!/usr/bin/env python3
"""The images beside each other on the road, where to shift, a slipping
clutch, and how the engine was used -- four readings of every capture's own
frames (`bus.py`).

The audit's A034 studies (`docs/audit/engine-health/A034-studies.md`), the
ones *the owner* took up on 30/12/2026.

    python lab/dyno.py images      # the torque at full throttle by the image in the ECU, the road as the scale
    python lab/dyno.py retard      # what a degree of the knock control's retard costs, inside a pull
    python lab/dyno.py shift       # the engine speed at which the next gear pulls as hard, with its band
    python lab/dyno.py slip        # the clutch: the engine speed a km/h under load against the same gear unloaded
    python lab/dyno.py use         # the recorded use: seconds by speed, load and temperature, the starts

**images.** `road.py`'s scale (the car's mass, the gear, the road's drag as
the car's shape has it; the engine speed's slope) on every pull since the
first capture, the original calibration's and the 2018 remap's among them:
those have no intake air on the bus, so the day's mean air is the air
(`docs/engine-health/weather.csv`). One curve by the engine speed for all,
an offset a gear and one slope by the air; a capture is its pulls' mean
miss of that curve, and an image the mean of its captures. **The captures
of one image part by the road's slope** (7 to 9 Nm, `README.md`, *Step 7*):
an image is said to differ only where its mean stands two of its errors
from the other's *and* further than the captures of one image part.

**retard.** The road's torque less the kept curve's (`pull-net.json`), each
pull's own mean taken off both it and the four cylinders' mean retard:
the slope is Nm a degree with the road's slope and the day gone, since
both hold through a pull.

**shift.** At one road speed the next gear turns the engine `q` times as
fast (q < 1) and pulls `q x T(n q) / T(n)` as hard. The curve is fitted to
every pull from `91`; its band is the captures drawn again with
replacement, 300 times.

**slip.** A clutch that slips lets the engine run ahead of the road in its
gear. The road speed on the bus trails by a time that is fitted off full
throttle (the excess goes with the acceleration over the speed); what is left at full
throttle, against the same gear at a light pedal in the same capture, is
tyre and clutch. A clutch shows where the torque is highest and the gear
longest, and grows from drive to drive.

**use.** Seconds by the adapter's clock, the engine running: *recorded*
use, some of what the car did -- only what a capture heard.

`numpy`; the tables through `bus.py` and `pulls.py`."""
import argparse
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bus  # noqa: E402
import pull  # noqa: E402
import pulls  # noqa: E402
import road  # noqa: E402

DOCS = os.path.join(bus.ROOT, "docs", "engine-health")
#: What stood in the ECU, by the first capture of each (`ecu/changelog.md`,
#: *Versions*; the tuner's original written 3/11/2026, `43` the first capture
#: behind it): only what bears on full throttle is told apart.
IMAGES = ((0, "the 2018 remap"), (43, "the original"), (86, "gate-wot, wot3"), (92, "wot4 (to release 10)"),
          (131, "wot5 (releases 11, 12)"), (139, "wot6 (releases 13 to 15)"), (147, "wot7, the search (release 16)"),
          (155, "wot8 and each cylinder's own (17, 18)"), (162, "release 15's rows, 2 and 3 later"))
BAND = (3000.0, 5600.0)          # rpm the images are compared in: every one has pulls through it
KNOTS = np.arange(2500.0, 6501.0, 500.0)
LEAST_S = 15.0                   # a capture's pulls in the band, to be one of its image's
GEARS = (3, 4, 5)


def image_of(capture):
    return [name for first, name in IMAGES if capture >= first][-1]


def days():
    """({capture: its date}, {date: the day's mean air, degC})."""
    with open(os.path.join(DOCS, "captures.csv")) as f:
        date = {int(r["cap"]): r["date"] for r in csv.DictReader(f) if r["cap"].isdigit()}
    with open(os.path.join(DOCS, "weather.csv")) as f:
        air = {r["date"]: float(r["tavg_c"]) for r in csv.DictReader(f) if r["tavg_c"]}
    return date, air


def pulls_of(numbers=None):
    """The full-throttle rows of every capture with the road's torque, the pull each is of and the day's air."""
    t, _ = bus.gather(numbers)
    m = bus.full(t) & np.isin(t["gear"], GEARS)
    t = {k: v[m] for k, v in t.items()}
    t["road"] = pull.road_torque(t)
    date, air = days()
    t["air"] = np.array([air.get(date.get(int(c), ""), np.nan) for c in t["capture"]])
    new = np.ones(len(t["t"]), dtype=bool)
    new[1:] = ((t["capture"][1:] != t["capture"][:-1]) | (t["gear"][1:] != t["gear"][:-1])
               | (np.diff(t["t"]) > 1.0) | (np.diff(t["t"]) < 0))
    t["pull"] = np.cumsum(new) - 1
    return t


def _basis(rpm, gear, air, knots=KNOTS):
    r = np.clip(rpm, knots[0], knots[-1])
    i = np.clip(np.searchsorted(knots, r, side="right") - 1, 0, len(knots) - 2)
    f = (r - knots[i]) / (knots[i + 1] - knots[i])
    A = np.zeros((len(r), len(knots) + len(GEARS)))
    A[np.arange(len(r)), i] = 1 - f
    A[np.arange(len(r)), i + 1] = f
    for k, g in enumerate(GEARS[1:]):
        A[:, len(knots) + k] = gear == g
    A[:, -1] = np.nan_to_num(air)
    return A


def _compare(t, names, base, band, air, out):
    """The captures of the images `names` against one curve of their own rows: the table, and each against `base`."""
    use = np.isin([image_of(int(c)) for c in t["capture"]], names)
    if air:
        use &= ~np.isnan(t["air"])
    t = {k: v[use] for k, v in t.items()}
    A = _basis(t["rpm"], t["gear"], (t["air"] - float(np.nanmean(t["air"]))) if air else np.zeros(len(t["rpm"])))
    w, *_ = np.linalg.lstsq(A, t["road"], rcond=None)
    miss = t["road"] - A @ w
    inband = (t["rpm"] >= band[0]) & (t["rpm"] < band[1])
    level = float((A @ w)[inband].mean())
    rows, support = [], {}                     # ... and each image's seconds in the band by gear
    for name in names:
        caps = []
        for c in np.unique(t["capture"][inband]):
            m = inband & (t["capture"] == c)
            if image_of(int(c)) == name and m.sum() * pulls.ROW_S >= LEAST_S:
                caps.append((int(c), m.sum() * pulls.ROW_S, float(miss[m].mean())))
        v = np.array([x[2] for x in caps])
        apart = float(v.std(ddof=1)) if len(v) > 1 else float("nan")
        rows.append((name, [x[0] for x in caps], sum(x[1] for x in caps), float(v.mean()) if len(v) else float("nan"),
                     apart / math.sqrt(len(v)) if len(v) > 1 else float("nan"), apart))
        mine = inband & np.isin(t["capture"], [x[0] for x in caps])
        support[name] = {g: float((mine & (t["gear"] == g)).sum() * pulls.ROW_S) for g in GEARS}
    if air:
        print("  (the curve's mean there %.0f Nm; a day's air a degree warmer %+.2f Nm)" % (level, w[-1]), file=out)
    else:
        print("  (the curve's mean there %.0f Nm)" % level, file=out)
    print("  %-40s captures  seconds   mean miss   its error   the captures apart" % "the image", file=out)
    for name, caps, secs, mean, err, apart in rows:
        if not caps:
            print("  %-40s    none with %d s of pulls in the band" % (name, LEAST_S), file=out)
            continue
        print("  %-40s  %5d   %6.0f     %+6.1f      %6s        %6s"
              % (name, len(caps), secs, mean, "-" if math.isnan(err) else "%.1f" % err,
                 "-" if math.isnan(apart) else "%.1f" % apart), file=out)
    ref = next((r for r in rows if r[0] == base and r[1]), None)
    verdicts = {}
    if ref:
        spread = float(np.nanmean([r[5] for r in rows if len(r[1]) > 1]))
        print("  against %s (the captures of one image part by %.1f Nm, %.1f %% of the torque):"
              % (base, spread, 100 * spread / level), file=out)
        for name, caps, secs, mean, err, apart in rows:
            if not caps or name == base:
                continue
            d = mean - ref[3]
            e = math.hypot(err if not math.isnan(err) else spread, ref[4] if not math.isnan(ref[4]) else spread)
            # the gears' own terms are fitted with the curve: two images with no gear in common have their
            # difference in those terms, and none is left to read (the audit's A035.9)
            shared = [g for g in GEARS if min(support[name][g], support[base][g]) >= LEAST_S]
            both = "/".join("%.0f|%.0f" % (support[name][g], support[base][g]) for g in GEARS)
            if not shared:
                verdicts[name] = (d, e, False)
                print("    %-40s not compared: no gear with %d s of both (seconds by gear %s, its|the base's: %s)"
                      % (name, LEAST_S, "/".join(map(str, GEARS)), both), file=out)
                continue
            verdicts[name] = (d, e, abs(d) > 2 * e and abs(d) > spread)
            print("    %-40s %+6.1f Nm (%+.1f %%) +- %.1f: %s   (seconds by gear %s, its|the base's: %s)"
                  % (name, d, 100 * d / level, e, "DIFFERS" if verdicts[name][2] else "no difference shown",
                     "/".join(map(str, GEARS)), both), file=out)
    return rows, level, verdicts


#: The first capture of December's cold: from it on the images are set beside each other with no air taken off
#: (`weather.csv` ends on 1/12/2026, and before `92` no capture carries the intake air).
DECEMBER = 62


def images(t=None, band=BAND, out=sys.stdout):
    """The images beside each other, twice: the remap against the original by the day's air, and the original's
    December captures against every image since, the air left as it was."""
    t = pulls_of() if t is None else t
    names = list(dict.fromkeys(n for _, n in IMAGES))
    print("the torque at full throttle in gears 3 to 5 at %d to %d rpm, the road as the scale: each capture's mean miss of one"
          % band, file=out)
    print("curve for all, Nm at the crank.", file=out)
    print("1. the 2018 remap against the original, the day's mean air taken off (captures to 1/12/2026):", file=out)
    first = _compare(t, names[:2], "the original", band, True, out)
    late = {k: v[t["capture"] >= DECEMBER] for k, v in t.items()}
    print("2. the original in December (`%d` on) against every image since, nothing taken off for the air:" % DECEMBER,
          file=out)
    second = _compare(late, names[1:], "the original", band, False, out)
    return first, second


def retard(out=sys.stdout):
    """Nm a degree of the four cylinders' mean retard, inside the pulls of every capture that carries it."""
    t = pull.rows(pulls.captures(92))
    ok = pull.known(t) & ~np.isnan(t["retard1"])
    t = {k: v[ok] for k, v in t.items()}
    model = pull.kept_curve()
    miss = t["road"] - model.predict(t)
    ret = np.mean([t[f"retard{c}"] for c in pulls.CYLINDERS], axis=0)
    x, y, n_pulls = [], [], 0
    for p in np.unique(t["pull"]):
        m = t["pull"] == p
        if m.sum() < 6 or ret[m].max() - ret[m].min() < 0.5:
            continue
        # the engine speed's own trend through the pull taken off both: the curve's miss by rpm is no retard's
        r = t["rpm"][m] - t["rpm"][m].mean()
        for v, into in ((miss[m], y), (ret[m], x)):
            v = v - v.mean()
            if (r * r).sum() > 0:
                v = v - r * (r * v).sum() / (r * r).sum()
            into.extend(v)
        n_pulls += 1
    x, y = np.array(x), np.array(y)
    slope = float((x * y).sum() / (x * x).sum())
    err = float(math.sqrt(((y - slope * x) ** 2).sum() / (len(x) - n_pulls - 1) / (x * x).sum()))
    level = float(np.mean(model.predict(t)))
    print("the knock control's retard inside a pull: %d pulls in which the four's mean retard moved by half a degree and more,"
          % n_pulls, file=out)
    print("%d half seconds; the road's torque less the kept curve's, the pull's own mean and its trend by the engine speed off:"
          % len(x), file=out)
    print("  a degree of retard on all four: %+.2f Nm +- %.2f (%+.2f %% of %d Nm, +- %.2f)"
          % (slope, err, 100 * slope / level, level, 100 * err / level), file=out)
    print("  the retard there: a row's mean %.2f deg, the largest %.1f; a row is 0.5 s" % (ret.mean(), ret.max()), file=out)
    if slope > 0:
        print("  **more torque with more retard**: no cost read. The knock comes with the charge (`knock.py`: 5 of `A6` are",
              file=out)
        print("  what 1.8 deg of spark are), and the half seconds with a retard are the ones with the most air. What a degree",
              file=out)
        print("  costs is the ECU's own curve's to say (`sparkmap.py best`), not the road's.", file=out)
    return slope, err, level, n_pulls


# ---- where to shift -------------------------------------------------------------------------------------------------

def _curve(t):
    c = pull.Curve(KNOTS)
    return c.fit(t, t["road"])


def _force(curve, rpm, intake=15.0):
    return curve.predict({"rpm": np.atleast_1d(np.asarray(rpm, dtype=float)),
                          "intake": np.full(np.size(rpm), intake)})


def crossing(curve, low, high, intake=15.0):
    """The engine speed in gear `low` from which gear `high` pulls as hard at the same road speed, and the change of the
    pull at 5,200 and 5,800 rpm (a share; under nought the lower gear pulls harder)."""
    q = road.RATIOS[high] / road.RATIOS[low]
    n = np.arange(4500.0, 6351.0, 10.0)
    change = q * _force(curve, n * q, intake) / _force(curve, n, intake) - 1
    up = np.flatnonzero((change[:-1] < 0) & (change[1:] >= 0))
    at = float(n[up[0]] + 10.0 * (-change[up[0]]) / (change[up[0] + 1] - change[up[0]])) if len(up) else float("nan")
    return at, float(np.interp(5200.0, n, change)), float(np.interp(5800.0, n, change))


def shift(draws=300, seed=1, out=sys.stdout):
    t = pull.rows(pulls.captures(91))
    t = {k: v[pull.known(t)] for k, v in t.items()}
    caps = np.unique(t["capture"])
    rng = np.random.default_rng(seed)
    whole = _curve(t)
    top = float(np.sum(t["rpm"] >= 6000) * pulls.ROW_S)
    print("where the next gear pulls as hard at the same road speed, full throttle, intake air 15 degC: the curve on every",
          file=out)
    print("pull of %d captures from `91` (%.0f s, %.0f s of them from 6,000 rpm), its band the captures drawn again %d times:"
          % (len(caps), len(t["t"]) * pulls.ROW_S, top, draws), file=out)
    print("  shift   as hard from, rpm   (5 to 95 %%)        at 5,200 rpm          at 5,800 rpm        no crossing under 6,350",
          file=out)
    res = {}
    by = {c: np.flatnonzero(t["capture"] == c) for c in caps}
    fits = []
    for _ in range(draws):
        idx = np.concatenate([by[c] for c in rng.choice(caps, len(caps))])
        fits.append(_curve({k: v[idx] for k, v in t.items()}))
    for low, high in ((2, 3), (3, 4), (4, 5)):
        at, a52, a58 = crossing(whole, low, high)
        d = np.array([crossing(f, low, high) for f in fits])
        none = float(np.isnan(d[:, 0]).mean())
        lo, hi = (np.nanpercentile(d[:, 0], (5, 95)) if none < 1 else (float("nan"),) * 2)
        b52, b58 = np.percentile(d[:, 1], (5, 95)), np.percentile(d[:, 2], (5, 95))
        res[(low, high)] = (at, lo, hi, a52, a58, none, b58[1])
        print("  %d -> %d      %5.0f        %5.0f to %5.0f     %+5.1f %% (%+.1f to %+.1f)   %+5.1f %% (%+.1f to %+.1f)      %3.0f %%"
              % (low, high, at, lo, hi, 100 * a52, 100 * b52[0], 100 * b52[1], 100 * a58, 100 * b58[0], 100 * b58[1],
                 100 * none), file=out)
    print("  **the pulls end at 6,000 rpm** (%.0f s from there): a crossing over it is the curve's stiffness, not the car. What"
          % top, file=out)
    # what is read is said of the fit, shift by shift (the audit's A035.11: a curve that fell over 5,000 rpm gave the
    # higher gear a quarter more at 5,800 and the line still said the lower)
    held = [k for k, r in res.items() if r[6] < 0]
    print("  is read: " + ("to 5,800 rpm the lower gear pulls harder at every shift, the band's whole width under nought."
                           if len(held) == len(res) else "to 5,800 rpm the lower gear pulls harder, the band's whole width "
                           "under nought, at %s; NOT at %s." % (
                               ", ".join("%d -> %d" % k for k in held) or "no shift",
                               ", ".join("%d -> %d (%+.1f %% at 5,800 rpm, to %+.1f)" % (*k, 100 * res[k][4], 100 * res[k][6])
                                         for k in res if k not in held))), file=out)
    return res


# ---- the clutch -----------------------------------------------------------------------------------------------------

def slip_rows(t):
    """Each capture's and gear's excess of the engine speed a km/h at full throttle over the same gear at a light pedal,
    the road speed's lag fitted and taken off: [(capture, gear, rpm band, seconds, excess %, error)], and the lag, s."""
    ok = np.isin(t["gear"], GEARS) & (t["v"] > 8)
    # the lag: the ratio reads high by the acceleration x lag over the speed
    part = ok & ~bus.full(t) & (t["said"] < 120)          # fitted off full throttle: a slip there is not to pass for lag
    x = (t["a"] / t["v"])[part]
    y = t["ratio"][part]
    cg = t["capture"][part] * 10 + t["gear"][part]
    xs, ys = [], []
    for k in np.unique(cg):
        m = cg == k
        if m.sum() > 20:
            xs.extend(x[m] - x[m].mean())
            ys.extend(y[m] - y[m].mean())
    xs, ys = np.array(xs), np.array(ys)
    lag = float((xs * ys).sum() / (xs * xs).sum()) if len(xs) and (xs * xs).sum() > 1e-9 else 0.0
    fixed = t["ratio"] - lag * t["a"] / np.maximum(t["v"], 1.0)
    light = ok & (t["said"] < 70) & (t["cut"] == 0) & (np.abs(t["a"]) < 0.4) & (t["throttle"] < 120)
    full = ok & bus.full(t)
    out = []
    for c in np.unique(t["capture"][full]):
        for g in GEARS:
            base = light & (t["capture"] == c) & (t["gear"] == g)
            if base.sum() < 20:
                continue
            b = float(np.median(fixed[base]))
            for lo, hi in ((2000, 3000), (3000, 4000), (4000, 5000), (5000, 6500)):
                m = full & (t["capture"] == c) & (t["gear"] == g) & (t["rpm"] >= lo) & (t["rpm"] < hi)
                if m.sum() < 8:
                    continue
                v = fixed[m] - b
                out.append((int(c), g, lo, m.sum() * pulls.ROW_S, 100 * float(v.mean()),
                            100 * float(v.std(ddof=1) / math.sqrt(m.sum()))))
    return out, lag


def slip(t=None, out=sys.stdout, used=None):
    if t is None:
        t, used = bus.gather()
    rows, lag = slip_rows(t)
    print("the clutch: the engine speed a km/h at full throttle over the same gear at a light pedal in the same capture, %% of"
          % (), file=out)
    print("the engine speed (the road speed's lag fitted at %.2f s and taken off); the median of the captures, their quartiles:"
          % lag, file=out)
    print("  gear   rpm            captures   excess %     25 % to 75 %      the newest five captures", file=out)
    worst = 0.0
    for g in GEARS:
        for lo in (2000, 3000, 4000, 5000):
            v = [(c, e) for c, gg, l, s, e, _ in rows if gg == g and l == lo]
            if len(v) < 3:
                continue
            e = np.array([x[1] for x in v])
            q1, med, q3 = np.percentile(e, (25, 50, 75))
            worst = max(worst, med)
            print("   %d     %d-%d    %5d      %+5.2f      %+5.2f to %+5.2f      %s"
                  % (g, lo, lo + (1000 if lo < 5000 else 1500), len(v), med, q1, q3,
                     " ".join("%+.2f" % x[1] for x in v[-5:])), file=out)
    print("a slipping clutch is whole per cents that grow with the torque and the gear and stay through the pull; tenths of a"
          " per cent", file=out)
    print("alike in every gear are the tyres' own slip under traction and what the lag's fit leaves.", file=out)
    if used:
        full = sum(u.get("full", 0.0) for u in used.values() if u)
        loose = sorted(((u.get("loose", 0.0), n) for n, u in used.items() if u), reverse=True)
        print("**the table is of the seconds a gear was read in: the engine %.1f %% and more over a gear's speed is in no row.**"
              % (100 * pulls.CLOSED[1]), file=out)
        print("At full throttle from %d km/h, %.0f s in all: %.1f s with the engine %.1f to %.0f %% over a gear's speed, in no gear"
              % (road.SLOWEST, full, sum(x for x, _ in loose), 100 * pulls.CLOSED[1], 100 * bus.LOOSE), file=out)
        print("(a shift's own second among them); the most in one capture: "
              + ", ".join("`%d` %.1f s" % (n, x) for x, n in loose[:5]), file=out)
    return rows, lag


def planted(t, capture, gear, share=0.03):
    """A copy of the rows with a slip planted: in `capture`'s pulls in `gear` the engine runs `share` ahead of the road."""
    t = {k: v.copy() for k, v in t.items()}
    m = bus.full(t) & (t["capture"] == capture) & (t["gear"] == gear)
    t["ratio"][m] = (1 + t["ratio"][m]) * (1 + share) - 1
    t["rpm"][m] *= 1 + share
    return t


# ---- the recorded use ---------------------------------------------------------------------------------------------

def use(out=sys.stdout):
    _, used = bus.gather()
    used = {n: u for n, u in used.items() if u}
    date, _ = days()
    heard, running = sum(u["heard"] for u in used.values()), sum(u["running"] for u in used.values())
    dates = sorted(date[n] for n in used if date.get(n))
    print("the recorded use: %d captures with the adapter's clock, %s to %s; %.1f h heard, %.1f h with the engine running"
          % (len(used), dates[0] if dates else "?", dates[-1] if dates else "?", heard / 3600, running / 3600), file=out)
    print("(what a capture heard, nothing of the drives between them; a capture read twice would count twice -- none is):",
          file=out)
    labels = {"rpm": "engine speed, rpm", "kmh": "road speed, km/h", "said": "the ECU's torque byte (some 1.06 Nm a bit)",
              "coolant": "coolant, degC", "oil": "oil, degC"}
    totals = {}
    for name, edges in bus.BINS.items():
        tot = np.sum([u["bins"][name] for u in used.values()], axis=0)
        unknown = sum(u["bins"][name + "_unknown"] for u in used.values())
        totals[name] = (tot, unknown)
        print("  %s (not heard %.1f h):" % (labels[name], unknown / 3600), file=out)
        cells = []
        for k, e in enumerate(edges):
            hi = edges[k + 1] if k + 1 < len(edges) else None
            cells.append("%s %.1f h (%.0f %%)" % ("%g-%g" % (e, hi) if hi is not None else "%g+" % e, tot[k] / 3600,
                                                  100 * tot[k] / max(tot.sum(), 1e-9)))
        print("    " + " | ".join(cells), file=out)
    starts = [(n, s) for n, u in used.items() for s in u["starts"]]
    known = [s for _, s in starts if s["oil"] is not None or s["coolant"] is not None]
    cold = [s for s in known if (s["coolant"] if s["coolant"] is not None else s["oil"]) < 40]
    print("  starts heard: %d, %d of them with a temperature, %d under 40 degC (coolant)" % (len(starts), len(known), len(cold)),
          file=out)
    warm = sorted(s["oil_80"] for s in cold if s.get("oil_80"))
    cw = sorted(s["coolant_80"] for s in cold if s.get("coolant_80"))
    if warm:
        print("  from such a start the oil reached 80 degC after %.0f to %.0f min (the median %.0f, %d starts); the coolant after"
              " %.0f to %.0f (median %.0f, %d)" % (warm[0] / 60, warm[-1] / 60, np.median(warm) / 60, len(warm),
                                                   cw[0] / 60 if cw else 0, cw[-1] / 60 if cw else 0,
                                                   np.median(cw) / 60 if cw else 0, len(cw)), file=out)
    lc, c = sum(u["loaded_cold"] for u in used.values()), sum(u["cold"] for u in used.values())
    print("  with the oil under 60 degC, every second run with the oil heard: %.1f h, %.1f min of it over 3,000 rpm or over"
          " 110 of the torque byte" % (c / 3600, lc / 60), file=out)
    return totals, starts


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("what", choices=("images", "retard", "shift", "slip", "use"))
    a = p.parse_args(argv)
    {"images": images, "retard": retard, "shift": shift, "slip": slip, "use": use}[a.what]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
