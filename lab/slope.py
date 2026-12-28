#!/usr/bin/env python3
"""The road's slope from a phone: the car a fair scale at full throttle.

Steps 6 and 7 of docs/proposals.md's F15 found the car a scale for its
engine (`road.py`, `pull.py`) and the road's slope the weight nobody had
put on it: a per cent of gradient is 0.1 m/s2, 5 to 12 Nm at the crank,
and no frame carries it. A phone lying in the car through a drive does: its
barometer and its GPS, a sample a second each (the app *Sensor Logger*'s
export -- `Location.csv` and `Barometer.csv` in one directory a recording).

**The recording is the owner's and is never in the repository**: its fixes
are where he drives. This file reads their time, speed, height and bearing
and **never the place**; nothing it prints holds one.

What it does with them:

* **The two clocks set on each other** (`lag()`): the GPS's speed against
  the bus's road speed, the capture's own first line giving the laptop's
  time at its first frame. The same fit gives the bus's speed its scale.
* **The cabin's pressure falls with the speed** (`cabin()`): the barometer
  is inside the car, and the air round a moving car draws the cabin down --
  some 7 m of height at 144 km/h, by the square of the speed. Left in, a
  pull from 120 to 170 km/h reads a rise of 1.4 % that is not there, 15 Nm
  in 5th. Fitted for each recording against the GPS's own height, which
  does not have it, with the weather's drift; the barometer then gives the
  height from second to second and the GPS holds it over minutes.
* **The slope at a row** (`grade()`): the corrected height over the metres
  driven, two seconds each side.
* **The torque with the slope in it** (`torque()`), and **a steady wind
  fitted** from the pulls' own directions (`wind()`): along the roads
  driven only -- a wind across them moves nothing a pull can show.

    python lab/slope.py PHONE_DIR... --captures 148 149 ...   [--each]

Reads the pulls' rows (`pull.rows()`); `numpy` alone."""
import argparse
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import canlog  # noqa: E402
import pull  # noqa: E402
import pulls  # noqa: E402
import road  # noqa: E402
import tables  # noqa: E402

G = 9.81
#: The speed the cabin's fall is quoted at, m/s (144 km/h).
CABIN_V = 40.0
#: Seconds each side of a row's middle the slope is taken over.
REACH_S = 2.0
#: How far the two clocks are looked for apart, s, and the step.
LAG_S, LAG_STEP = 15.0, 0.1
#: A row counts for the clocks from this road speed, m/s.
MOVING = 5.0
#: The bands of the engine speed a pull's torque is read within, rpm.
BANDS = np.arange(2500.0, 6501.0, 500.0)


def _column(rows, name):
    return np.array([float(r[name]) for r in rows], dtype=np.float64)


def height(pressure):
    """The barometer's height, m, by the standard atmosphere; only its
    differences are used."""
    return 44330.0 * (1.0 - (np.asarray(pressure, dtype=np.float64) / 1013.25) ** 0.1903)


def read(directory):
    """One recording: {t: the fixes' time, s since 1970; v: m/s; alt: the
    GPS's height, m; bearing: degrees from north; baro: the barometer's
    height at the fixes' times, m; s: the metres driven}. The fixes' places
    are not read."""
    with open(os.path.join(directory, "Location.csv"), newline="") as f:
        fixes = list(csv.DictReader(f))
    with open(os.path.join(directory, "Barometer.csv"), newline="") as f:
        air = list(csv.DictReader(f))
    t = _column(fixes, "time") / 1e9
    v = np.maximum(_column(fixes, "speed"), 0.0)
    return made(t, v, _column(fixes, "altitudeAboveMeanSeaLevel"), _column(fixes, "bearing"),
                _column(air, "time") / 1e9, height(_column(air, "pressure")))


def made(t, v, alt, bearing, baro_t, baro_h):
    """A recording from its columns (`read()`, and the tests)."""
    s = np.concatenate([[0.0], np.cumsum(0.5 * (v[1:] + v[:-1]) * np.diff(t))])
    phone = {"t": t, "v": v, "alt": alt, "bearing": bearing, "baro": np.interp(t, baro_t, baro_h), "s": s}
    phone["cabin"] = cabin(phone)
    phone["h"] = phone["baro"] - phone["cabin"] * (v / CABIN_V) ** 2
    return phone


def cabin(phone):
    """How far the barometer's height rises with the speed, m at `CABIN_V`
    by the square of the speed: the barometer's height less the GPS's,
    fitted with a constant and the weather's drift."""
    v = phone["v"]
    A = np.stack([np.ones(len(v)), (v / CABIN_V) ** 2, (phone["t"] - phone["t"][0]) / 1000.0], axis=1)
    co, *_ = np.linalg.lstsq(A, phone["baro"] - phone["alt"], rcond=None)
    return float(co[1])


def lag(t, v, phone):
    """(seconds, scale, rms): what is added to the capture's times `t`
    (s since 1970 by the laptop's clock) for the phone's, the GPS's speed
    over the bus's `v` (m/s), and what is left between the two, m/s. None
    where they share under a minute of driving."""
    inside = (t > phone["t"][0] + LAG_S + 1) & (t < phone["t"][-1] - LAG_S - 1) & (v > MOVING)
    if inside.sum() < 120:
        return None
    best = None
    for shift in np.arange(-LAG_S, LAG_S + LAG_STEP / 2, LAG_STEP):
        g = np.interp(t[inside] + shift, phone["t"], phone["v"])
        scale = float(np.dot(g, v[inside]) / np.dot(v[inside], v[inside]))
        rms = float(np.sqrt(np.mean((g - scale * v[inside]) ** 2)))
        if best is None or rms < best[2]:
            best = (float(shift), scale, rms)
    return best


def grade(phone, at, key="h"):
    """The road's slope at the phone's times `at`, a rise a metre driven:
    the height `REACH_S` either side over the metres between."""
    up = np.interp(at + REACH_S, phone["t"], phone[key]) - np.interp(at - REACH_S, phone["t"], phone[key])
    along = np.interp(at + REACH_S, phone["t"], phone["s"]) - np.interp(at - REACH_S, phone["t"], phone["s"])
    return up / np.maximum(along, 1.0)


def beside(rows, phones, clocks):
    """The rows of `pull.rows()` with the phone's beside them: `grade` and
    `grade_gps` (the same by the GPS's height alone), `east` and `north`
    (the way the car points), `scale` (the GPS's speed over the bus's) and
    `seen` (a phone held the row). `clocks`: {capture: the laptop's time at
    its first frame, s since 1970}."""
    n = len(rows["t"])
    out = dict(rows)
    for k in ("grade", "grade_gps", "east", "north"):
        out[k] = np.zeros(n)
    out["scale"] = np.ones(n)
    out["seen"] = np.zeros(n, dtype=bool)
    out["lags"] = {}
    for c in np.unique(rows["capture"]):
        m = rows["capture"] == c
        if int(c) not in clocks:
            continue
        table = pulls.table_of(int(c))
        for i, phone in enumerate(phones):
            found = lag(table["t"].astype(np.float64) + clocks[int(c)], table["v"].astype(np.float64), phone)
            if found is None:
                continue
            at = rows["t"][m] + pulls.ROW_S / 2 + clocks[int(c)] + found[0]
            held = (at > phone["t"][0] + REACH_S + 1) & (at < phone["t"][-1] - REACH_S - 1)
            w = np.where(m)[0][held]
            out["grade"][w] = grade(phone, at[held])
            out["grade_gps"][w] = grade(phone, at[held], "alt")
            turn = np.interp(at[held], phone["t"], np.unwrap(np.radians(phone["bearing"])))
            out["east"][w], out["north"][w] = np.sin(turn), np.cos(turn)
            out["scale"][w] = found[1]
            out["seen"][w] = True
            out["lags"][(int(c), i)] = found
    return out


def torque(t, wind=(0.0, 0.0), slope="grade", scaled=True):
    """The torque at the crank, Nm, of each row with the road's slope in
    it: what speeds the car up, the road's drag in the air the car meets
    -- `wind` (east, north), m/s, the way it blows --, and the weight on
    the slope. `slope` None: the road taken as level."""
    gear = t["gear"].astype(int)
    k = np.array([road.metres(g) for g in gear])
    eff = np.array([road.moved(g) for g in gear])
    scale = t["scale"] if scaled else 1.0
    met = t["v"] * scale - (wind[0] * t["east"] + wind[1] * t["north"])
    up = t[slope] if slope else 0.0
    return (eff * t["ar"] * scale + road.MASS * (road.ROAD[0] + road.ROAD[1] * met ** 2 + G * up)) * k


def _bands(t):
    rpm = np.clip(t["rpm"], BANDS[0], BANDS[-1] - 1)
    A = np.zeros((len(rpm), len(BANDS) - 1))
    A[np.arange(len(rpm)), np.searchsorted(BANDS, rpm, side="right") - 1] = 1.0
    return A[:, A.any(axis=0)]


def wind(t):
    """(east, north), m/s: the one steady wind that brings the pulls of
    one engine speed closest together -- least squares on the rows, a
    level for each 500 rpm beside it. The pulls show only the wind along
    the roads they ran on: of all the winds that fit alike the smallest is
    given, which has nothing across them."""
    gear = t["gear"].astype(int)
    k = np.array([road.metres(g) for g in gear])
    # the drag's change with a wind along the car, to the first order
    lean = -2.0 * road.MASS * road.ROAD[1] * t["v"] * t["scale"] * k
    B = _bands(t)
    W = np.stack([lean * t["east"], lean * t["north"]], axis=1)
    w = np.zeros(2)
    for _ in range(4):                      # the square's own term, by going round
        level = torque(t, w) - W @ w        # the torque as it would read with no wind, by the line at `w`
        co, *_ = np.linalg.lstsq(np.concatenate([B, -W], axis=1), level, rcond=None)
        w = co[-2:]
    return float(w[0]), float(w[1])


def apart(t, y):
    """How far the pulls stand apart, Nm: the spread of their means about
    the level of their engine speed's band."""
    B = _bands(t)
    co, *_ = np.linalg.lstsq(B, y, rcond=None)
    left = y - B @ co
    pull_of = t["capture"].astype(int) * 1000 + t["pull"].astype(int)
    each = np.array([left[pull_of == p].mean() for p in np.unique(pull_of)])
    return float(each.std(ddof=1)) if len(each) > 1 else float("nan")


def report(directories, captures, each=False, out=sys.stdout):
    phones = [read(d) for d in directories]
    clocks = {}
    for c in captures:
        when = canlog.host_clock(tables.find(c))
        if when is not None:
            clocks[int(c)] = when.timestamp()
    for i, p in enumerate(phones):
        print(f"recording {i + 1}: {(p['t'][-1] - p['t'][0]) / 60:.0f} min, {p['s'][-1] / 1000:.1f} km, to {p['v'].max() * 3.6:.0f} km/h, "
              f"heights over {p['alt'].max() - p['alt'].min():.0f} m; the cabin's pressure reads {p['cabin']:.1f} m higher at "
              f"{CABIN_V * 3.6:.0f} km/h", file=out)
    t = beside(pull.rows(captures), phones, clocks)
    for (c, i), (shift, scale, rms) in sorted(t["lags"].items()):
        print(f"  capture {c} on recording {i + 1}: the phone's clock {shift:+.1f} s from the laptop's, the GPS's speed "
              f"{scale:.4f} of the bus's, {rms * 3.6:.1f} km/h between them", file=out)
    seen = t.pop("seen")
    t.pop("lags")
    t = {k: v[seen] for k, v in t.items()}
    if not len(t["t"]):
        print("no pull with a phone beside it", file=out)
        return None
    n_pulls = len(np.unique(t["capture"].astype(int) * 1000 + t["pull"].astype(int)))
    gear = t["gear"].astype(int)
    k = np.array([road.metres(g) for g in gear])
    print(f"\nfull throttle with a phone beside it: {len(t['t']) * pulls.ROW_S:.0f} s in {n_pulls} pulls. The road's slope in them: "
          f"{100 * t['grade'].mean():+.2f} % at the mean, {100 * t['grade'].std():.2f} % about it "
          f"({100 * t['grade'].min():+.1f} to {100 * t['grade'].max():+.1f}) -- {(road.MASS * G * t['grade'] * k).std():.0f} Nm at the crank; "
          f"by the GPS's height alone it agrees to r = {np.corrcoef(t['grade'], t['grade_gps'])[0, 1]:.2f}", file=out)
    blown = wind(t)
    along = math.hypot(*blown)
    ways = [("the road level, the bus's own speed (road.py as it was)", torque(t, slope=None, scaled=False)),
            ("the slope in it", torque(t)),
            ("the slope by the GPS's height alone", torque(t, slope="grade_gps")),
            (f"the slope and a wind of {along:.1f} m/s along the road", torque(t, blown))]
    print("\nhow far the pulls stand apart at one engine speed, Nm (the spread of their means), and the gears:", file=out)
    curve = pull.kept_curve()
    for name, y in ways:
        if y is None:
            continue
        g4, g5 = (gear == 4) & (t["rpm"] >= 3500) & (t["rpm"] < 5500), (gear == 5) & (t["rpm"] >= 3500) & (t["rpm"] < 5500)
        both = f"4th {y[g4].mean():.0f}, 5th {y[g5].mean():.0f} Nm at 3,500-5,500 rpm" if g4.sum() >= 20 and g5.sum() >= 20 else ""
        print(f"  {name:58s} {apart(t, y):5.1f}   {both}", file=out)
    best = ways[-1][1]
    if along:
        way = (math.degrees(math.atan2(-blown[0], -blown[1])) + 360) % 360
        print(f"  (the wind fitted: from {way:.0f} degrees, the part along the roads driven alone; one steady wind for all of it)", file=out)
    print("\nthe torque at full throttle by engine speed, Nm at the crank (s; the road level; with the slope and the wind; "
          "the kept curve of pull.py; the ECU's own figure):", file=out)
    said = road.said(t)
    kept = curve.predict(t)
    for a, b in zip(BANDS[:-1], BANDS[1:]):
        m = (t["rpm"] >= a) & (t["rpm"] < b)
        if m.sum() >= 20:
            print(f"  {a:5,.0f}-{b:5,.0f} rpm  {m.sum() * pulls.ROW_S:5.0f} s   {ways[0][1][m].mean():5.0f}   {best[m].mean():5.0f}   "
                  f"{kept[m].mean():5.0f}   {said[m].mean():5.0f}", file=out)
    print("\ncapture by capture, the mean of its pulls over the level of their engine speed, Nm (the road level; with the slope "
          "and the wind), each cylinder's own step of spark there and the intake air:", file=out)
    B = _bands(t)
    left = []
    for y in (ways[0][1], best):
        co, *_ = np.linalg.lstsq(B, y, rcond=None)
        left.append(y - B @ co)
    for c in np.unique(t["capture"]):
        m = t["capture"] == c
        own = " / ".join(f"{t[f'own{n}'][m][np.nanargmax(np.abs(t[f'own{n}'][m]))]:+.2f}" for n in pulls.CYLINDERS)
        print(f"  {int(c)}: {m.sum() * pulls.ROW_S:4.0f} s   {left[0][m].mean():+6.1f}   {left[1][m].mean():+6.1f}   own {own} degCA, "
              f"the intake air {np.nanmean(t['intake'][m]):.0f} degC", file=out)
    if each:
        print("\nevery pull (capture, s, gear, seconds, rpm, the slope %, Nm over its band's level: the road level; with the slope and "
              "the wind):", file=out)
        pull_of = t["capture"].astype(int) * 1000 + t["pull"].astype(int)
        for p in np.unique(pull_of):
            m = pull_of == p
            print(f"  {int(t['capture'][m][0])} {t['t'][m][0]:6.0f}  {int(gear[m][0])}  {m.sum() * pulls.ROW_S:4.1f}  "
                  f"{t['rpm'][m].min():5,.0f}-{t['rpm'][m].max():5,.0f}  {100 * t['grade'][m].mean():+5.2f}  "
                  f"{left[0][m].mean():+6.1f}  {left[1][m].mean():+6.1f}", file=out)
    return {"seconds": len(t["t"]) * pulls.ROW_S, "pulls": n_pulls, "level": apart(t, ways[0][1]), "slope": apart(t, ways[2][1]),
            "wind": apart(t, best), "blown": blown}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("phone", nargs="+", metavar="PHONE_DIR", help="a recording's directory: Location.csv and Barometer.csv")
    ap.add_argument("--captures", nargs="+", type=int, required=True, metavar="NN", help="the captures driven with it")
    ap.add_argument("--each", action="store_true", help="every pull")
    args = ap.parse_args(argv)
    report(args.phone, args.captures, each=args.each)
    return 0


if __name__ == "__main__":
    sys.exit(main())
