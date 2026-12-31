#!/usr/bin/env python3
"""A whole drive at the desk: an image's own program on the learnt engine, in
the car's gear, with the driver's foot alone given.

Step 4 of docs/proposals.md's F15, its last part (*the owner*, 30/12/2026).
`desk.py` holds the program at the idle and through a standing touch;
`ecu/m59replay.py` puts a recording's own air, speed and probes on the board
and reads the ECU's answers. Here **the loop is closed off the idle too**:

    taken from the recording    the plate -- the pedal's, and in a gear with the pedal let go what the throttle
                                body rests it on, which no frame parts from a foot just touching it --, its
                                switch, the gear, the intake air, the altitude factor the ECU had learnt;
                                and the brake and a clutch that slips where they show in the car's own
                                speed (`crank.own()`'s passes)
    the program's               the injection of every cylinder, the spark, the lambda controller, the cap on
                                the load, the fuel cut, the idle's air with no gear in
    the engine's                the air through that plate (step 2's network, at the engine's own speed), the
                                manifold, the burns (step 4's law with the learnt burn), the mixture they
                                burnt and the gas that reaches the front probe
    the car's                   its mass on the crank in a gear, the road's drag (`road.py`), **a flat road**

What `ecu/m59loop.py`'s engine has for the idle alone is given for the drive
here (`Car`), none of it fitted to this comparison: the manifold at its own
5.5 l and the work of a rich burn by general knowledge
(`tools/twinbeyond.py`), the wall's film and the gas's way to the probe by
the engine's speed and its air (they were the idle's constants).

    python lab/drive.py run IMAGE 146 --from 2700 --to 2760 [--road flat|car] [--csv OUT]
    python lab/drive.py whole IMAGE 146 [--piece 30] [--standing 5] [--road flat|car] [--jobs 4] [--write]
        [--tune "18: full 4000=-2, cyl 2=-2"]     # what the car had kept over CAN, on the release named

`--road flat`: the road speed is the model's own from the stretch's start;
no frame carries the slope, so it parts from the car's as a hill does.
`--road car`: the car's own road speed is the wheels', and what is asked is
the rest -- the ECU's answers, the probe, the torque the engine makes for it.

`whole`: the drive cut into pieces of `--piece` seconds, **each begun anew at
the recording's speed**, warm and running, none left out but for the reason
named (cold, no recording of it, four of five in which the car stands). Kept in `lab/drive.json`.

What is set beside the car is what its frames carry: the engine speed, the
meter's air, the load the maps read and its cap, the spark, the lambda
controller and the front probe (`CELLS`). The controller's own level is not
asked: the desk's injectors are level and its adaptations at nought, the
car's are not, so each stretch's middle is taken off both.

**What a drive is held to** (`judge()`; written before a whole one was run,
with four stretches of `146` seen in the building):

    W1  the road speed 10 s behind a piece's start, on a flat road: the root of the mean square off the
        car's under "held as it was", and no more than the ECU's own torque gives on the same car
    W2  with an open plate, at full throttle and with the pedal let go in a gear, the mean size of the
        difference: the load within 4 of A6, its cap within 3, the spark within 2.5 deg
    W3  the program ran it: no reset, and no fault filed in nine pieces of ten
    W4  the lambda controller's swing at an open plate within a fifth of the car's
    W5  the front probe at full throttle within 0.05 V of the car's in the mean, a minute of it and more
        (written 30/12/2026 with the wall, the mixing and the probe's rich end made for the drive, on `156` to
        `161`, before a whole drive was run with them)

`IMAGE` is the owner's file with the desk's side file beside it
(`m59loop.owned()`), never the repository's. Some four seconds of a
processor for one of the car's, and `LEAD` more to begin each piece."""
import argparse
import copy
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import crank  # noqa: E402
import desk  # noqa: E402
import road  # noqa: E402
import series  # noqa: E402
import tables  # noqa: E402

sys.path.insert(1, os.path.join(tables.ROOT, "ecu"))
sys.path.insert(2, os.path.join(tables.ROOT, "tools"))
import m59loop  # noqa: E402
import twinbeyond  # noqa: E402

KEPT = os.path.join(HERE, "drive.json")
PASS_S = tables.PASS_S
#: Seconds a piece is held at the recording's first moment before it is let
#: go: the lambda loop's own wait behind a start is some ten.
LEAD, RAMP = 12.0, 1.5
#: Metres of road a radian of the crank, gears 1 to 5: 2 to 5 as `road.py`
#: has them, the first by `series.GEARS`.
METRES = {1: series.GEARS[0] / 3.6 / 1000.0 * 60 / (2 * math.pi), **{g: road.metres(g) for g in road.RATIOS}}
#: The clutch's most, Nm, and the crank's speed against the gear's under which it holds, rad/s.
CLUTCH_NM, HOLDS = 260.0, 1.5
#: The gas's way to the front probe: at the idle's air the twin's fitted
#: time; the pipe's part of it goes with the air, what is left with nothing
#: is the least (general).
IDLE_GS, LEAST_S, LEAST_MIX = 2.76, 0.03, 0.02
#: The tenths of a second since the start (`0x13813`-`0x1383F`): from a hundred seconds on the ECU takes full
#: load at once at any engine speed, before it only from 4,200 rpm or after ten seconds of an open plate.
RUN_FOR, OLD_ENOUGH = 0xCD56, 1000
#: An engine cycle at the idle, s: the wall gives up its fuel by the cycle, not by the clock (reasoned).
IDLE_CYCLE = 120 / 795.0
#: The road speed is heard this many passes late (0.11 s: `dyno.py slip`'s fit).
SENSED = 11
#: 0x280's throttle byte this far over its floor is still the switch closed (`closedflag.py`).
FLOOR_OVER = 1
#: A piece wants the coolant at this, degC, all through it.
WARM_C = 75.0
#: The cells set beside each other: (name, the series' column, what, the unit's digits).
CELLS = (("rpm", "rpm", "the engine speed, rpm", 0), ("air", "air", "the meter's air, g/s", 2), ("load", "load", "the load the maps read, A6", 1),
         ("cap", "cap", "the cap on it, A6", 1), ("spark", "spark", "the spark, deg", 1), ("lam", "lam", "the lambda controller off its middle, %", 1),
         ("front", "front", "the front probe, V", 3))
#: What the ECU is doing at a pass, by the recording: the rows the score is read in.
STATES = ("standing", "part", "full", "let go", "open")


#: The front probe over the idle's own curve, which ends at 730 mV: this many mV for a richness past RICH_FROM
#: (0.875 V at full throttle on `156` to `161`, 58 stretches; the desk's mixture there 0.837).
RICH_MV, RICH_FROM = 980.0, 0.02


def rich_mv(lam):
    """What the probe gives over the idle's curve in a mixture `lam`, mV."""
    return RICH_MV * max(1 - lam - RICH_FROM, 0.0)


def _flow_time(flow, at_idle, least):
    return max(at_idle * IDLE_GS / max(flow, 0.3), least)


def make(model=None, mixture=True):
    """The engine's class for `m59loop.idle()`: `desk.learnt()`'s, off the
    idle too, with a car on its crank."""
    model = model or crank.Crank.kept()
    base = desk.learnt(model, mixture=mixture)

    class Car(base):
        def __init__(self, *a, **k):
            k.setdefault("vman", twinbeyond.MANIFOLD_M3)
            self.now = twinbeyond.IDLE_MG
            super().__init__(*a, **k)
            self.idle_mix = self.c["mix"]             # as the idle has it
            self.alone = self.c["J"]                # the engine's own inertia
            self.gear, self.held, self.v, self.extra = 0, False, 0.0, 0.0
            self.given = None                       # the wheels' speed as recorded, m/s, or None: its own
            self.slip_nm = None                     # what a slipping clutch takes of the crank, Nm, or None
            self.torque = 0.0                       # the engine's own at the crank over the last two turns, Nm
            self._work, self._turned = 0.0, 0.0

        scattered = 0                               # burns given a scatter of their own (`still`: none, the audit's A036.7)

        def scatter(self, c):
            got = super().scatter(c)
            self.scattered += any(got)
            return got

        # -- the mixture's work, the wall and the gas's way, off the idle
        def rich(self, x):
            share = min(max((self.now - twinbeyond.IDLE_MG) / (twinbeyond.IDLE_MG / 2), 0.0), 1.0)
            return (1 - share) * super().rich(x) + share * twinbeyond.general(x) if mixture else 1.0

        def mixture(self, c, m, ecu):
            new = ecu.fuel[c][self.taken[c]:]
            self.taken[c] = len(ecu.fuel[c])
            self.unfed += not new
            if self.gain is None:
                return 1.0
            u = sum(max(x - self.dead, 0) for x in new) * self.gain * self.trim[c]
            if self.wall[c] is None:
                self.wall[c] = u
            q = self.c
            self.wall[c] += (u - self.wall[c]) * (1 - math.exp(-IDLE_CYCLE / q["film_t"]))
            f = (1 - q["film"]) * u + q["film"] * self.wall[c]
            return m / m59loop.STOICH / f if f > 0.1 else 9.0

        def fire(self, c, now, ecu):
            self.now = self.charge[c]
            self.c["mix"] = _flow_time(self.flow, self.idle_mix, LEAST_MIX)     # `m59loop.Probe` reads it at every look
            super().fire(c, now, ecu)
            _, lam = self.exhaust[-1]
            rpm = max(self.w * 30 / math.pi, 300.0)
            at = now + (180 - m59loop.BURNS) / 6 / rpm + _flow_time(self.flow, self.c["delay"], LEAST_S)
            if len(self.exhaust) > 1:               # the gas keeps its order in the pipe
                at = max(at, self.exhaust[-2][0])
            self.exhaust[-1] = (at, lam)

        # -- the car on the crank
        def road_n(self):
            """What the road takes, N."""
            return road.MASS * (road.ROAD[0] * (self.v > 0.2) + road.ROAD[1] * self.v ** 2) if self.v > 0 else 0.0

        def drags(self, rpm):
            return super().drags(rpm) + self.extra

        def step(self, n, now, ecu):
            k = METRES.get(self.gear)
            before, w0 = self.energy, self.w
            car = road.MASS + road.WHEELS_J / road.RADIUS ** 2
            self.c["J"], self.extra = self.alone, 0.0
            taken = 0.0
            if self.free and k and not self.held:
                apart = self.w - self.v / k
                if self.slip_nm is not None:
                    self.extra = self.slip_nm
                elif abs(apart) < HOLDS:
                    self.held = True
                else:
                    taken = math.copysign(CLUTCH_NM, apart)
                    self.extra = taken
            if self.free and k and self.held:
                if self.given is None:
                    self.c["J"] = self.alone + car * k * k
                    self.extra = self.road_n() * k
            us = super().step(n, now, ecu)
            t = us * 1e-6
            if self.free:
                if self.given is not None:
                    self.v = self.given
                    if k and self.held:
                        self.w = max(self.v / k, 30.0)
                elif k and self.held:
                    self.v = self.w * k
                else:
                    self.v = max(self.v + t * ((taken / k if k else 0.0) - self.road_n()) / car, 0.0)
                if taken and (self.w - self.v / k) * taken < 0:         # the two have met
                    self.held = True
            self._work += self.energy - before
            self._turned += math.radians(m59loop.STEP)
            if self._turned >= 4 * math.pi - 1e-6:
                self.torque = self._work / self._turned - base.drags(self, w0 * 30 / math.pi)
                self._work = self._turned = 0.0
            return us

    return Car


class Way:
    """A stretch of a series as the desk wants it, a number every pass."""

    def __init__(self, s, a, b):
        self.s, self.a, self.n = s, a, b - a
        self.t0 = float(s["t"][a])
        self.gear, self.slips = gears(s)
        self.closed = s["throttle"] <= np.nanmin(s["throttle"]) + FLOOR_OVER
        v = np.nan_to_num(s["kmh"]) / 3.6
        v = np.concatenate([v[SENSED:], np.full(SENSED, v[-1])])                            # the wheels a moment before they are heard
        self.v = np.convolve(np.pad(v, 7, mode="edge"), np.ones(15) / 15, "valid")          # the wheels' sensor in steps
        wide = 25
        pad = np.pad(self.v, wide, mode="edge")
        self.a_ms2 = (pad[2 * wide:] - pad[:-2 * wide]) / (2 * wide * PASS_S)

    def at(self, t):
        return self.a + min(max(int(t / PASS_S), 0), self.n - 1)


def gears(s):
    """(the gear in at each pass, or the one about to take hold where the
    clutch slips, 0 with the driveline open; where it slips): the car
    gains speed with the driveline open, and the second before a gear takes
    hold (`crank.own()`)."""
    gear, closed = s["gear"].astype(int).copy(), s["closed"].astype(bool)
    kmh = np.nan_to_num(s["kmh"])
    half, bite = int(crank.GAIN_S / PASS_S / 2), int(crank.BITE_S / PASS_S)
    gain = np.zeros(len(kmh))
    if len(kmh) > 2 * half:
        gain[half:-half] = (kmh[2 * half:] - kmh[:-2 * half]) / crank.GAIN_S
    slips = ~closed & (gain > crank.GAIN)
    follow = np.zeros(len(gear), dtype=int)         # the gear that takes hold next
    nxt = 0
    for i in range(len(gear) - 1, -1, -1):
        if closed[i]:
            nxt = gear[i]
        follow[i] = nxt
    takes = np.flatnonzero(closed[1:] & ~closed[:-1]) + 1
    near = np.zeros(len(gear), dtype=bool)
    for k in list(np.flatnonzero(slips[1:] & ~slips[:-1]) + 1) + list(takes):
        near[max(k - bite, 0):k] = True
    slips = (slips | near) & ~closed & (follow > 0) & (kmh > 0.3)
    gear[slips] = follow[slips]
    return gear, slips


def brakes(capture, t):
    """The brake pedal at the seconds `t`, from the capture's table."""
    table = tables.table_of(capture)
    i = np.clip(np.searchsorted(table["t"], t, side="right") - 1, 0, len(table["t"]) - 1)
    return np.nan_to_num(table["brake"][i]) > 0


def tuned(spec):
    """(the release, the 22 steps) of "18: full 4000=-2, cyl 2=-2"."""
    import m59tune
    release, cells = spec.split(":", 1)
    names, out = m59tune.cell_names(int(release)), [0] * m59tune.CELLS
    for part in cells.split(","):
        name, step = part.split("=")
        out[names.index(name.strip())] = int(step)
    return int(release), tuple(out)


def ask(loop, release, cells):
    """The tuning asked of the program on its bus as the car's was, at the
    idle: set 0, then a step at a time."""
    import m59tune
    asked = [(m59tune.OP_LOAD, 0)] + [(m59tune.OP_CELL, k, step * (1 if v > 0 else -1)) for k, v in enumerate(cells) for step in range(1, abs(v) + 1)]
    for n, args in enumerate(asked, 1):
        loop.can.receive(0x6B8, m59tune.request(args[0], n, *args[1:]))
        loop.run(0.15)
    got = m59tune.read(bytes(loop.m[m59tune.TUNE + k] for k in range(m59tune.SIZE)), release)
    if not got["whole"] or tuple(got["cells"]) != tuple(cells):
        raise SystemExit(f"the image did not take the tuning, {got}: is it release {release}?")


def begin(image, first, model=None, seed=1, quick=False, mixture=True, tune=None):
    """The program idling warm on the car's engine, `first`: {altitude,
    intake}; `tune`: `tuned()`'s, what the car had kept over CAN."""
    import preflash
    import m59replay
    loop = m59loop.idle(m59loop.owned(image), seed=seed, quick=quick, engine=make(model, mixture), servo=False, still=True)
    e = loop.engine
    loop.analog[(0, 1)] = lambda ecu: min(1023, loop.probe(ecu) + int(rich_mv(loop.probe.gas) / 4.7))
    k = e.c["K"] / 2.26
    leak, loop.foot, loop.floor = e.flow - k * loop.word(0xCE90), None, 0.0
    reads, loop.gain = m59loop.meter(m59loop.owned(image)), 1.0
    servo = [e.flow]
    e.quiet = True

    def plate():
        servo[0] += (max(k * loop.word(0xCE90) + leak, 0.1) - servo[0]) * min(1, 0.001 / e.c["lag"])
        e.flow = max(servo[0], loop.floor) if loop.foot is None else loop.foot
        loop.later(1000, plate)
    plate()
    loop.analog[0] = lambda _: max(0, min(1023, int(reads(e.flow * loop.gain) + 0.5)))
    if not math.isnan(first["altitude"]):
        a = int(round(first["altitude"] / tables._unit("altitude", 1)))
        loop.hold(m59replay.FACTOR, a)
        loop.hold(m59replay.CAP_FACTOR, min(max(a, 64), 154))
    loop.analog[preflash.INTAKE] = m59replay.intake_reading((first["intake"] + 48) / 0.75)
    loop.run(3.0)
    if tune:
        ask(loop, *tune)
    for i, x in enumerate(divmod(OLD_ENOUGH, 256)[::-1]):       # an engine long since started
        loop.m[RUN_FOR + i] = x
    loop.bare = set(m59replay.memory(loop))          # what the desk files of its own missing company
    return loop


def drive(loop, way, brake, model, flat=True, lead=LEAD):
    """`way` driven on `loop`: {column: (n,)} of the desk's own cells, one
    each pass, the model's road speed and torque with them."""
    import m59replay
    import preflash
    e, s, air = loop.engine, way.s, model.air
    held = twinbeyond.fitted_all().get("held")
    i = way.at(0)
    e.free, e.v, e.given = False, float(way.v[i]), None
    e.gear, e.held = int(way.gear[i]), bool(way.gear[i]) and not way.slips[i]
    w0, w1, began = e.w, float(s["rpm"][i]) * math.pi / 30, loop.time
    known, out = {}, {name: np.full(way.n, np.nan) for name in ("rpm", "air", "load", "cap", "spark", "lam", "front", "v", "torque", "lambda", "map")}
    car = road.MASS + road.WHEELS_J / road.RADIUS ** 2

    def foot():
        t = loop.time - began - lead
        i = way.at(t)
        if t < 0:
            e.w = w0 + (w1 - w0) * min((loop.time - began) / RAMP, 1.0)
        elif not e.free:
            e.free = True
        rpm, shut = e.w * 30 / math.pi, bool(way.closed[i])
        plate, intake = float(s["plate"][i]), float(s["intake"][i])
        if shut and not e.gear:                     # at its own idle: the air is the program's, no less than the body lets by
            loop.foot = None
            loop.floor = twinbeyond.on_line(held, rpm) if held and rpm > twinbeyond.HELD_FROM else 0.0
        else:
            key = (round(plate, 1), round(rpm / 10), round(intake))
            if key not in known:
                known[key] = float(air.predict([[plate, rpm, intake]])[0, 0])
            loop.foot, loop.floor = known[key], 0.0
        got = tables._unit("air", loop.word(0xCD6E))        # the ECU's own term on the meter's reading taken out, as
        if abs(got / e.flow - 1) < 0.2:                     # `m59replay.py` does: the network's air is what the car's says
            loop.gain = min(max(loop.gain * (e.flow / got) ** 0.03, 0.8), 1.25)
        loop.analog[preflash.PLATE] = min(max(int(round(desk.POT_AT - 4 * plate / desk.DEG)), 38), preflash.SHUT)
        loop.pins[m59replay.SWITCH] = m59replay.SWITCH_AT[shut]
        loop.drive(e.v * 3.6)
        # the car: what gear, and what the other two feet did
        gear, slips = int(way.gear[i]), bool(way.slips[i])
        if gear != e.gear or (slips and e.held):
            e.gear, e.held = gear, False
        e.slip_nm = None
        loose = brake[i] or slips
        e.given = float(way.v[i]) if not flat else None
        if t >= 0 and loose and flat:               # the brake and the clutch are read off the car's own speed
            e.v = max(e.v + float(way.a_ms2[i]) * PASS_S, 0.0)
            e.given = e.v
        if slips:
            e.slip_nm = max((car * float(way.a_ms2[i]) + e.road_n()) * METRES[gear], 0.0)
        j = int(t / PASS_S) if t >= 0 else -1
        if 0 <= j < way.n:
            m = loop.m
            out["rpm"][j], out["v"][j], out["torque"][j], out["map"][j] = rpm, e.v, e.torque, e.p
            out["air"][j] = tables._unit("air", loop.word(0xCD6E))
            out["load"][j], out["cap"][j] = loop.word(0xCA90) / 100.0, loop.word(0xCA92) / 100.0
            out["spark"][j] = tables._unit("spark", m[0x7F])
            out["lam"][j], out["front"][j] = tables._unit("lambda", loop.word(0xC802)), tables._unit("front", m[0xC816])
            out["lambda"][j] = e.rows[-1][5] if e.rows else np.nan
        loop.later(int(PASS_S * 1e6), foot)
    foot()
    loop.run(lead + way.n * PASS_S)
    return out


def state_of(way, brake):
    """The state of each pass by the recording, an index into `STATES`."""
    s, i = way.s, slice(way.a, way.a + way.n)
    kmh, plate = np.nan_to_num(s["kmh"][i]), s["plate"][i]
    st = np.full(way.n, STATES.index("open"))
    st[(way.gear[i] > 0) & ~way.slips[i] & ~brake[i] & ~way.closed[i]] = STATES.index("part")
    st[(st == STATES.index("part")) & (plate >= 70)] = STATES.index("full")
    st[(way.gear[i] > 0) & ~way.slips[i] & way.closed[i]] = STATES.index("let go")
    st[(kmh < 1) & way.closed[i]] = STATES.index("standing")
    return st


def pieces(capture, piece, tables_dir=None, first=None, last=None, standing=1):
    """[(the series, from, to)] of `piece` seconds each of a capture, warm,
    and the seconds left out by the reason: of the pieces in which the car
    never moves one in `standing`."""
    got, left, n, still = [], {"cold": 0.0, "under a piece": 0.0, "standing": 0.0}, int(piece / PASS_S), 0
    for s in series.of(capture, tables_dir):
        t = s["t"]
        a, b = (0 if first is None else int(np.searchsorted(t, first))), (len(t) if last is None else int(np.searchsorted(t, last)))
        while b - a >= n:
            c = slice(a, a + n)
            known = all(not np.isnan(s[k][c]).any() for k in ("rpm", "plate", "intake", "altitude", "coolant"))
            stands = np.nan_to_num(s["kmh"][c]).max() < 1
            still += stands
            if not known or np.nanmin(s["coolant"][c]) < WARM_C:
                left["cold"] += piece
            elif stands and (still - 1) % standing:
                left["standing"] += piece
            else:
                got.append((s, a, a + n))
            a += n
        left["under a piece"] += max(b - a, 0) * PASS_S
    return got, left


def one(job):
    """One piece: (its start on the recording, {cell: the desk's}, resets)."""
    image, capture, s, a, b, flat, seed, quick, tune = job
    way = Way(s, a, b)
    brake = brakes(capture, s["t"])
    model = crank.Crank.kept()
    loop = begin(image, {k: float(s[k][a]) for k in ("altitude", "intake")}, model, seed, quick, tune=tune)
    n, before = len(loop.engine.rows), loop.engine.scattered
    got = drive(loop, way, brake, model, flat)
    start = loop.time - way.n * PASS_S          # every burn: seconds behind the piece's start, the cylinder, its spark, lambda
    got["burns"] = np.array([(r[0] - start, r[1], r[3], r[5]) for r in loop.engine.rows[n:]])
    got["scattered"] = loop.engine.scattered - before
    return None, brake, got, len(loop.resets), faults(loop)


def back(pool_, jobs):
    """`one()` on each of `jobs`, in their order, each piece's `Way` put to
    it here: it holds the whole drive's series, and sent home with every
    run a hundred runs were ten gigabytes (31/12/2026)."""
    for job, ran in zip(jobs, pool_.map(one, jobs)):
        yield (way_of(job), *ran[1:])


_WAYS = {}


def way_of(job):
    """The `Way` of one of `one()`'s jobs, a drive's own arrays held once."""
    s, a, b = job[2:5]
    if id(s) not in _WAYS:
        _WAYS[id(s)] = Way(s, a, b)
    way = copy.copy(_WAYS[id(s)])
    way.a, way.n, way.t0 = a, b - a, float(s["t"][a])
    return way


def faults(loop):
    """What the ECU filed on the way, the desk's own company at the idle left out."""
    import m59replay
    return sorted(set(m59replay.memory(loop)) - loop.bare)


def misses(way, brake, got):
    """{(state, cell): (n, the mean of the desk's less the car's, the mean
    of its size)} of one piece, and the pieces' rows for pooling."""
    i, st, out = slice(way.a, way.a + way.n), state_of(way, brake), {}
    for name, column, _, _ in CELLS:
        car, mine = way.s[column][i], got[name]
        d = mine - car
        if name == "lam":
            d = d - np.nanmedian(d)
        for k, state in enumerate(STATES):
            m = (st == k) & ~np.isnan(d)
            if m.any():
                out[state, name] = (int(m.sum()), float(d[m].sum()), float(np.abs(d[m]).sum()))
    return out


def said_run(way, brake):
    """The rival on a flat road: the road speed from the ECU's own torque
    (0x280's byte 7, as the car sent it) on the same car, m/s a pass."""
    s, v, out = way.s, float(way.v[way.a]), []
    for i in range(way.a, way.a + way.n):
        g = int(way.gear[i])
        if g and not way.slips[i] and not brake[i]:
            rpm = v / METRES[g] * 30 / math.pi
            nm = road.NM_BIT * s["torque"][i] - (road.DRAG_NM[0] + road.DRAG_NM[1] * rpm)
            k = METRES[g]
            v += PASS_S * (nm / k - road.MASS * (road.ROAD[0] + road.ROAD[1] * v * v)) / (road.MASS + road.WHEELS_J / road.RADIUS ** 2 + road.ENGINE_J / k ** 2)
        else:
            v += PASS_S * float(way.a_ms2[i])
        v = max(v, 0.0)
        out.append(v)
    return np.array(out)


#: How long behind a piece's start the road speed is read, s.
AFTER = (2.0, 5.0, 10.0, 20.0, 30.0)


def speeds(way, brake, got):
    """{seconds behind the start: (the model's miss, the ECU's own torque's,
    nothing changes'), km/h} of one piece on a flat road."""
    car, mine, said = way.v[way.a:way.a + way.n] * 3.6, got["v"] * 3.6, said_run(way, brake) * 3.6
    out = {}
    for t in AFTER:
        j = min(int(t / PASS_S), way.n) - 1
        if j * PASS_S >= t - 0.1:
            out[t] = (float(mine[j] - car[j]), float(said[j] - car[j]), float(car[0] - car[j]))
    return out


def swings(x, least=1.0):
    """The seconds of one swing of a lambda controller: between its upward
    turns through its own running middle, the median; None without four."""
    x = np.asarray(x, dtype=np.float64)
    if len(x) < 200 or np.isnan(x).any():
        return None
    mid = np.convolve(np.pad(x, 100, mode="edge"), np.ones(201) / 201, "valid")
    y, ups, low = x - mid, [], False
    for i, v in enumerate(y):
        if v < -least / 2:
            low = True
        elif low and v > least / 2:
            ups.append(i)
            low = False
    return float(np.median(np.diff(ups)) * PASS_S) if len(ups) >= 4 else None


def table(pool, out=sys.stdout):
    print(f"{'the desk less the car: the mean, the mean of its size':54s}" + "".join(f"{s:>22s}" for s in STATES), file=out)
    for name, _, words, digits in CELLS:
        row = f"  {words:52s}"
        for s in STATES:
            got = pool.get((s, name))
            row += f"{'-' if not got else f'{got[1] / got[0]:+.{digits}f}, {got[2] / got[0]:.{digits}f}':>22s}"
        print(row, file=out)
    n = {s: pool.get((s, "rpm"), (0,))[0] * PASS_S for s in STATES}
    print(f"  {'seconds':52s}" + "".join(f"{n[s]:>22,.0f}" for s in STATES), file=out)


def run(image, capture, t0, t1, flat=True, seed=1, quick=False, csv=None, tables_dir=None, tune=None, out=sys.stdout):
    for s in series.of(capture, tables_dir):
        if s["t"][0] <= t0 and s["t"][-1] >= t1:
            break
    else:
        raise SystemExit(f"{capture} has no unbroken series from {t0:g} to {t1:g} s")
    a, b = int(np.searchsorted(s["t"], t0)), int(np.searchsorted(s["t"], t1))
    way, brake, got, resets, filed = one((image, capture, s, a, b, flat, seed, quick, tune))
    print(f"{capture}, {t0:g} to {t1:g} s, {'a flat road' if flat else 'the road speed the car had'}: {resets} resets, "
          f"faults the desk filed: {', '.join(map(str, filed)) or 'none'}", file=out)
    table(misses(way, brake, got), out)
    if flat:
        for t, v in speeds(way, brake, got).items():
            print(f"  the road speed {t:g} s on: {v[0]:+.1f} km/h off the car's; by the ECU's own torque {v[1]:+.1f}, held {v[2]:+.1f}", file=out)
    if csv:
        i = slice(a, b)
        names = [c for c, _, _, _ in CELLS]
        rows = np.column_stack([s["t"][i], way.v[i] * 3.6, got["v"] * 3.6, s["plate"][i], way.gear[i], way.slips[i], way.closed[i], brake[i], got["torque"], got["lambda"], got["map"]]
                               + [x for c, k, _, _ in CELLS for x in (s[k][i], got[c])])
        np.savetxt(csv, rows, delimiter=",", fmt="%.3f", comments="",
                   header="t,kmh,kmh_desk,plate,gear,slips,shut,brake,torque_desk,lambda_desk,map_desk," + ",".join(f"{c},{c}_desk" for c in names))
    return way, brake, got


def whole(image, capture, piece=30.0, flat=True, jobs=4, seed=1, quick=False, tables_dir=None, first=None, last=None, standing=1, tune=None, every=1, skip=0,
          out=sys.stdout):
    """A drive in pieces, one in `every` of them: {what `KEPT` has of it}."""
    got, left = pieces(capture, piece, tables_dir, first, last, standing)
    if every > 1:
        left[f"{every - 1} pieces of {every}"] = piece * (len(got) - len(got[skip::every]))
        got = got[skip::every]
    with ProcessPoolExecutor(jobs) as pool_:
        return gather(capture, piece, flat, left, back(pool_, [(image, capture, s, a, b, flat, seed, quick, tune) for s, a, b in got]), len(got), out)


def gather(capture, piece, flat, left, ran, many, out=sys.stdout):
    """`one()`'s answers of a drive's `many` pieces, put together: what
    `KEPT` has of it, printed."""
    pool, road_speed, resets, filed, turns = {}, {t: [] for t in AFTER}, 0, {}, []
    for way, brake, mine, r, f in ran:
        for key, v in misses(way, brake, mine).items():
            was = pool.get(key, (0, 0.0, 0.0))
            pool[key] = tuple(x + y for x, y in zip(was, v))
        if flat:
            for t, v in speeds(way, brake, mine).items():
                road_speed[t].append(v)
        resets += r
        for x in f:
            filed[x] = filed.get(x, 0) + 1
        i, st = slice(way.a, way.a + way.n), state_of(way, brake)
        for k in ("standing", "part"):
            for a, b in series._stretches(st == STATES.index(k), 800):
                pair = swings(way.s["lam"][i][a:b]), swings(mine["lam"][a:b])
                if None not in pair:
                    turns.append((k, b - a, *pair))
    print(f"{capture} in {many} pieces of {piece:g} s, {'a flat road' if flat else 'the road speed the car had'}; left out: "
          + ", ".join(f"{v:.0f} s {k}" for k, v in left.items()) + f"; {resets} resets; faults filed: "
          + (", ".join(f"{k} in {v}" for k, v in sorted(filed.items())) or "none"), file=out)
    table(pool, out)
    found = {"capture": capture, "piece_s": piece, "pieces": many, "left_out_s": {k: round(v) for k, v in left.items()}, "resets": resets,
             "faults": {str(k): v for k, v in filed.items()},
             "cells": {s: {c: [round(pool[s, c][0] * PASS_S), round(pool[s, c][1] / pool[s, c][0], 3), round(pool[s, c][2] / pool[s, c][0], 3)]
                           for c, _, _, _ in CELLS if (s, c) in pool} for s in STATES}}
    for k in ("standing", "part"):
        mine = [x for x in turns if x[0] == k]
        if mine:
            found[f"swing_{k}"] = [len(mine), round(float(np.median([x[2] for x in mine])), 3), round(float(np.median([x[3] for x in mine])), 3)]
            print(f"  the lambda controller's swing, {k}: {found[f'swing_{k}'][2]:.2f} s on the desk, {found[f'swing_{k}'][1]:.2f} on the car ({len(mine)} stretches)", file=out)
    if flat:
        found["road_speed"] = {}
        print("  the road speed behind a piece's start, km/h: the root of the mean square off the car's", file=out)
        for t, v in road_speed.items():
            if v:
                rms = [round(float(np.sqrt(np.mean([x[k] ** 2 for x in v]))), 2) for k in range(3)]
                found["road_speed"][str(t)] = [len(v)] + rms
                print(f"    {t:4.0f} s: the desk {rms[0]:.1f}, the ECU's own torque {rms[1]:.1f}, held {rms[2]:.1f}   ({len(v)} pieces)", file=out)
    found["gas"] = "off the idle too"             # from 30/12/2026, late: before it the wall and the mixing were the idle's
    found["rules"] = judge(found)
    print("  " + "; ".join(f"{k} {v}" for k, v in found["rules"].items()), file=out)
    return found


#: `judge()`'s limits: the load and its cap, A6; the spark, deg; the share of pieces with a fault; the swing's.
NEAR, FAULTED, SWUNG = {"load": 4.0, "cap": 3.0, "spark": 2.5}, 0.1, 0.2
#: ... and the front probe's mean at full throttle, V.
RICH_V = 0.05


def judge(found):
    """W1 to W4 of a drive as `whole()` gives it: {rule: a verdict}."""
    out = {}
    at = found.get("road_speed", {}).get("10.0")
    if at:
        _, mine, said, held = at
        out["W1"] = "holds" if mine < held and mine <= said else "does not hold"
    off = [f"{c} {s} {found['cells'][s][c][2]:g}" for s in ("part", "full", "let go") for c in NEAR
           if c in found["cells"].get(s, {}) and found["cells"][s][c][2] > NEAR[c]]
    out["W2"] = "holds" if not off else "does not hold: " + ", ".join(off)
    worst = max(found["faults"].values(), default=0)
    out["W3"] = "holds" if not found["resets"] and worst <= FAULTED * found["pieces"] else "does not hold"
    if "swing_part" in found:
        _, car, mine = found["swing_part"]
        out["W4"] = "holds" if abs(mine / car - 1) <= SWUNG else "does not hold"
    full = found["cells"].get("full", {})
    if "gas" in found and "front" in full and full["front"][0] >= 60:
        out["W5"] = "holds" if abs(full["front"][1]) <= RICH_V else "does not hold"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="one stretch")
    p.add_argument("image")
    p.add_argument("capture", type=int)
    p.add_argument("--from", dest="t0", type=float, required=True)
    p.add_argument("--to", dest="t1", type=float, required=True)
    p.add_argument("--csv")
    p = sub.add_parser("whole", help="a drive, piece by piece")
    p.add_argument("image")
    p.add_argument("capture", type=int)
    p.add_argument("--piece", type=float, default=30.0)
    p.add_argument("--from", dest="t0", type=float)
    p.add_argument("--to", dest="t1", type=float)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--standing", type=int, default=5, help="of the pieces wholly standing one in this many (default %(default)s)")
    p.add_argument("--every", type=int, default=1, help="one piece in this many: a drive in less than the half hour and more it takes whole")
    p.add_argument("--skip", type=int, default=0, help="... beginning behind so many: the pieces another run did not ask")
    p.add_argument("--write", action="store_true")
    for p in sub.choices.values():
        p.add_argument("--road", choices=("flat", "car"), default="flat")
        p.add_argument("--seed", type=int, default=1)
        p.add_argument("--quick", action="store_true")
        p.add_argument("--tables")
        p.add_argument("--tune", metavar="N: CELL=STEP, ...", help="what the car had kept over CAN on release N")
    a = ap.parse_args(argv)
    m59loop.owned(a.image)
    if a.cmd == "run":
        run(a.image, a.capture, a.t0, a.t1, a.road == "flat", a.seed, a.quick, a.csv, a.tables, a.tune and tuned(a.tune))
        return 0
    found = whole(a.image, a.capture, a.piece, a.road == "flat", a.jobs, a.seed, a.quick, a.tables, a.t0, a.t1, a.standing, a.tune and tuned(a.tune), a.every, a.skip)
    if a.write:
        kept = {}
        if os.path.isfile(KEPT):
            with open(KEPT, encoding="utf-8") as fh:
                kept = json.load(fh)
        if a.tune:
            found["tune"] = a.tune
        kept[f"{a.capture} {a.road}" + (f" 1/{a.every}" if a.every > 1 else "")] = found
        with open(KEPT, "w", encoding="utf-8") as fh:
            json.dump(kept, fh, indent=1)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
