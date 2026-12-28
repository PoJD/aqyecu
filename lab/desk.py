#!/usr/bin/env python3
"""The learnt burn under an ECU's own program: an image holding it at the
idle, and through a touch of the accelerator.

Step 4 of docs/proposals.md's F15, its second half. `crank.py`'s model is
the twin's mechanics with a part a network learnt. `ecu/m59loop.py` is the
same mechanics three degrees of the crank at a time, **under the real
program of an image**: the board of `m59ecu.py`, its loop closed. Here the
two are one engine (`learnt()`): `m59loop.Engine` with the work of a burn,
the friction and the spark's share as `crank.Crank` has them. The program
then does on it what it does in the car -- the stabiliser fires by time, the
idle air regulator and the lambda loop work, the spark comes from the maps
once the plate opens -- and **nobody tells it the answer**: no recorded
spark, no recorded air, no measured speed.

    python lab/desk.py idle IMAGE [--seconds 30] [--seed 1] [--quick]
    python lab/desk.py touch IMAGE [134] [--quick]

`IMAGE` is a file of the owner's, never the repository's, with the desk's
side file beside it (`m59loop.owned()`).

`idle`: the idle the program holds on the twin's own engine and on the
learnt one, burn for burn the same luck. At the warm idle the learnt engine
is the twin's by `crank.away()`, to the last digit while the speed stays
under 900 rpm.

**Three engines are run** (`NAMES`): the twin's own; the learnt one; and
the learnt one with the work taking the mixture as right whatever the
program injects, which is what `crank.py`'s model does on a recording. The
third is there for what the program found first: as the plate opens it
injects for the air the meter reads, the twin's manifold holds a third of
it back for a quarter of a second, and the twin's law of the work by the
mixture -- the idle's -- gives no burn at lambda 0.6 to 0.7
(`lab/README.md`, *Step 4*).

`touch`: **the standing touches of the accelerator a capture holds, played
to the program.** Of the recording only the foot is taken: the plate's
angle, 100 times a second. The pot's voltage follows it, the air through
the wider plate is step 2's network's over the idle's, and everything else
is the program's and the engine's own. Printed: the car's touch, and the
same touch on each engine -- how high the speed went, when it was back
under 1,000 rpm, how low it fell after.

Some four seconds of the machine for one of the engine, the three engines
at once; `--quick` runs the program at the desk's pace and not at the
car's.

**What this is not yet**: a drive. A gear and a road are F15's step 4
still (`docs/engine-health/plan.md`, *The tools*: F11, F14)."""
import argparse
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import crank  # noqa: E402
import engine  # noqa: E402
import tables  # noqa: E402

sys.path.insert(1, os.path.join(tables.ROOT, "ecu"))
import m59loop  # noqa: E402

#: The coolant the desk's warm engine stands at, degC.
COOLANT = 90.0
#: The throttle pot at the desk: the ECU's own cell for the plate (0xB9,
#: 0.434 deg a count) reads (`POT_AT` - the A/D's counts) / 4, and never
#: under `POT_FLOOR`, which is where it stands with the plate shut.
POT_AT, POT_FLOOR, DEG = 868, 7, 0.434
#: s the idle is left to settle before the first touch.
SETTLE = 6.0


def learnt(model, coolant=COOLANT, mixture=True):
    """`m59loop.Engine` with `model`'s burn: a class for `m59loop.idle()`.
    Without `mixture` the work takes the mixture as right whatever the
    program injects, as `crank.py`'s model does; the gas at the probe is the
    program's own all the same."""

    class Learnt(m59loop.Engine):
        def __init__(self, *a, **k):
            self.known = {}
            super().__init__(*a, **k)

        def by(self, rpm):
            """(the work a mg, the loss a burn) at `rpm`, to 1 rpm."""
            n = int(round(rpm))
            if n not in self.known:
                a, loss = model.burn(np.clip([float(n)], model.low[0], model.high[0]),
                                     np.clip([coolant], model.low[1], model.high[1]))
                self.known[n] = float(a[0]), float(loss[0])
            return self.known[n]

        def best(self, m):
            return self.by(self.w * 30 / math.pi)[0] * (m - self.c["m0"])

        def drags(self, rpm):
            return super().drags(rpm) + self.by(rpm)[1] / math.pi

        def turn(self, spark):
            out = float(crank.away(np.array([self.w * 30 / math.pi]), np.array([coolant]))[0])
            return float(crank.share(spark, model.q, 1.0 - out))

        def rich(self, x):
            return super().rich(x) if mixture else 1.0

    return Learnt


def _loop(image, which, seed, quick):
    """The image's program idling on one of the engines (`NAMES`), and the
    air through its plate: `m59loop.idle()`'s own servo -- the idle's demand,
    late by the actuator's lag -- **and beside it the foot's**
    (`loop.foot`, g/s, a number or a function of the time), which a cable
    gives the plate at once."""
    kind = None if which == "twin" else learnt(crank.Crank.kept(), mixture=which == "learnt")
    loop = m59loop.idle(m59loop.owned(image), seed=seed, quick=quick, engine=kind, servo=False)
    e = loop.engine
    k = e.c["K"] / 2.26                             # g/s a count of CE90, as `m59loop.idle()` has it
    leak, loop.foot = e.flow - k * loop.word(0xCE90), 0.0
    servo = [e.flow]

    def plate():
        servo[0] += (max(k * loop.word(0xCE90) + leak, 0.1) - servo[0]) * min(1, 0.001 / e.c["lag"])
        e.flow = servo[0] + (loop.foot(loop.time) if callable(loop.foot) else loop.foot)
        loop.later(1000, plate)
    plate()
    return loop


def idles(job):
    """One idle of the image's program: `m59loop.figures()` of it."""
    image, which, seconds, seed, quick = job
    loop = _loop(image, which, seed, quick)
    loop.run(seconds)
    rs = m59loop.rows(loop)
    found = m59loop.figures(rs, min(200, len(rs) // 3))
    found.update(resets=len(loop.resets), unfed=loop.engine.unfed)
    return which, found


def pot(angle, base):
    """The A/D's counts of the throttle pot with the plate `angle` deg, the
    idle's `base`: the desk's shut plate, and what is over the idle's."""
    import preflash
    over = (angle - base) / DEG
    return preflash.SHUT if over < 0.5 else max(preflash.OPEN, int(round(POT_AT - 4 * (POT_FLOOR + over))))


def plays(job):
    """The touches `traces` -- [(the plate's angle a pass, the intake air)]
    -- played one after another to the image's program: the engine speed a
    pass through each, as `crank.touched()` reads it."""
    import preflash
    image, which, seed, quick, traces = job
    loop = _loop(image, which, seed, quick)
    air = crank.Crank.kept().air
    loop.run(SETTLE)
    speeds = []
    for plate, intake in traces:
        began, base, known = loop.time, float(np.median(plate[:crank.TOUCH_BEFORE - 20])), {}

        def at():
            return float(plate[min(int((loop.time - began) / crank.PASS_S), len(plate) - 1)])

        def more(_):
            """g/s through the wider plate over the idle's, by step 2's network at the engine's own speed."""
            k = min(int((loop.time - began) / crank.PASS_S), len(plate) - 1)
            if k not in known:
                rpm = loop.engine.w * 30 / math.pi
                wide, idle = air.predict([[max(plate[k], base), rpm, intake], [base, rpm, intake]])[:, 0]
                known.clear()
                known[k] = max(float(wide - idle), 0.0)
            return known[k]

        def foot():
            """The pot follows the foot, a number each pass: the board reads the idle switch off it too."""
            if loop.foot is more:
                loop.analog[preflash.PLATE] = pot(at(), base)
                loop.later(int(crank.PASS_S * 1e6), foot)

        loop.foot = more
        foot()
        loop.run(len(plate) * crank.PASS_S)
        loop.analog[preflash.PLATE], loop.foot = preflash.SHUT, 0.0
        marks = np.array([m for m in loop.marks if m[0] >= began - 0.1])
        speeds.append(np.interp(began + np.arange(len(plate)) * crank.PASS_S, marks[:, 0], marks[:, 1]))
    return which, speeds, len(loop.resets), loop.engine.unfed


def shown(found, out=sys.stdout):
    names = list(found)
    print(f"{'':28}" + "".join(f"{n:>36}" for n in names), file=out)
    for key, words, digits in (("strokes", "strokes read", 0), ("rpm", "the engine speed, rpm", 1), ("spark", "the spark, deg", 2),
                               ("spark_sd", "... its spread, deg", 2), ("air", "the air, g/s", 3),
                               ("step", "stroke to stroke, rpm", 2), ("controller", "the lambda controller, +- %", 2),
                               ("period", "... a swing in, s", 2), ("timed", "the spark fired by time", 2)):
        cells = [found[n].get(key) for n in names]
        print(f"{words:28}" + "".join(f"{'-' if c is None else format(c, f'.{digits}f'):>36}" for c in cells), file=out)


NAMES = {"twin": "the program, the twin's own burn", "learnt": "the program, the burn learnt",
         "right": "... and its mixture taken as right"}


def touch(image, captures, tables_dir=None, seed=1, quick=False, out=sys.stdout):
    """Every standing touch on `captures` played to the program of `image`
    on each engine: {name: [crank.touched(), ...]}, the car's under "the
    car"."""
    traces, found = [], {"the car": []}
    intake_at = len(engine.ORDERS) + engine.GIVEN.index("intake")
    for c in crank.of(captures, tables_dir):
        for k in crank.touches(c):
            w = crank.touch_window(c, k)
            traces.append((w["x"][0, :, crank.PLATE].copy(), float(np.median(w["x"][0, :, intake_at]))))
            found["the car"].append(crank.touched(np.exp(w["y"][0, 1:, 1])))
    if not traces:
        print(f"no standing touch of the accelerator on {', '.join(map(str, captures))}", file=out)
        return found
    with ProcessPoolExecutor(len(NAMES)) as pool:
        got = {which: (speeds, resets, unfed) for which, speeds, resets, unfed in
               pool.map(plays, [(image, which, seed, quick, traces) for which in NAMES])}
    for which, name in NAMES.items():
        found[name] = [crank.touched(rpm) for rpm in got[which][0]]
    print(f"{len(traces)} standing touches of the accelerator on {', '.join(map(str, captures))}, the foot alone played to the "
          f"program of {os.path.basename(image)}", file=out)
    for k, (plate, _) in enumerate(traces):
        print(f"  the plate to {plate.max():.1f} deg, over {crank.TOUCH:g} deg for {(plate >= crank.TOUCH).sum() * crank.PASS_S:.2f} s",
              file=out)
        for name in found:
            t = found[name][k]
            back = "never" if t["back_s"] is None else f"{t['back_s']:.2f} s"
            print(f"    {name:34} {t['peak']:5.0f} rpm at {t['peak_s']:.2f} s, under {crank.BACK:,.0f} rpm again at {back}, "
                  f"the lowest after {t['lowest']:.0f} rpm", file=out)
    print(f"the median miss of the peak, of the time back under {crank.BACK:,.0f} rpm, and how far under the car's lowest "
          "the speed falls", file=out)
    car = found["the car"]
    for name in NAMES.values():
        mine = found[name]
        peak = np.median([abs(g["peak"] / c["peak"] - 1) * 100 for g, c in zip(mine, car)])
        back = [abs(g["back_s"] - c["back_s"]) for g, c in zip(mine, car) if g["back_s"] is not None and c["back_s"] is not None]
        low = np.median([c["lowest"] - g["lowest"] for g, c in zip(mine, car)])
        print(f"    {name:34} {peak:5.1f} %   {np.median(back) if back else float('nan'):5.2f} s   {low:+5.0f} rpm", file=out)
    for which, name in NAMES.items():
        if got[which][1] or got[which][2]:
            print(f"  {name}: {got[which][1]} resets, {got[which][2]} burns without an injection", file=out)
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("idle", help="the idle the program holds on the twin's engine and on the learnt ones")
    p.add_argument("image")
    p.add_argument("--seconds", type=float, default=30.0)
    p = sub.add_parser("touch", help="a capture's standing touches of the accelerator played to the program")
    p.add_argument("image")
    p.add_argument("captures", nargs="*", type=int, default=[134])
    p.add_argument("--tables")
    for p in sub.choices.values():
        p.add_argument("--seed", type=int, default=1)
        p.add_argument("--quick", action="store_true", help="the program at the desk's pace and not at the car's")
    a = ap.parse_args(argv)
    m59loop.owned(a.image)
    if a.cmd == "touch":
        touch(a.image, a.captures, a.tables, a.seed, a.quick)
        return 0
    with ProcessPoolExecutor(len(NAMES)) as pool:
        got = dict(pool.map(idles, [(a.image, which, a.seconds, a.seed, a.quick) for which in NAMES]))
    print(f"{a.seconds:g} s of the idle under the program of {os.path.basename(a.image)}, seed {a.seed}")
    shown({NAMES[which]: got[which] for which in NAMES})
    for which, f in got.items():
        if f["resets"] or f["unfed"]:
            print(f"  {NAMES[which]}: {f['resets']} resets, {f['unfed']} burns without an injection")
    return 0


if __name__ == "__main__":
    sys.exit(main())
