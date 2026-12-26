"""The ECU at the desk with an engine on its crank: `m59ecu.py`'s board, its
loop closed, so that the real program of an image holds this car's idle by
itself.

The board alone turns the crank at the speed it is told. Here every three
degrees of it take as long as the engine says: the charge each stroke draws
through the plate, the burn its spark and its fuel give, the friction, the
inertia; the air meter, the front probe and the reference marks answer. The
program then does what it does in the car and never did at the desk:
**the stabiliser comes on by itself and fires by time** (`D346` = 07), the
idle air regulator stands in its dead band, the lambda loop closes and
swings.

    python ecu/m59loop.py IMAGE [--seconds 30] [--seed 1] [--quick] [--quiet-burn] [--out ROWS.csv]

`IMAGE` is a file of the owner's, never the repository's, **with the desk's
side file beside it** (`desk_extras.json`, or where `M59_DESK_EXTRAS` says;
`m59ecu.extras`): without it the desk leaves injections and sparks out, so
no idle is run (`owned()`). **The program runs
at the car's own pace** (`Ecu.pace()`; `--quick`: at the desk's), a second
of it in some three of the desk's, after ten to start. For anything longer
than a few minutes of idling the fast twin, `tools/idletwin.py`, has the
same engine and the idle's laws written out; it is held to this one stroke
by stroke on the same burns (`idletwin.py referee IMAGE`).

The engine is not an engine's drawing: it is what the car's own recordings
say of it (`CAR`, each figure with where it comes from), at the warm
standing idle. **It is to be believed there alone** -- 750 to 900 rpm, the
throttle at its stop, warm.

Cylinders are named 1, 2, 3, 4 and listed so.
"""
import argparse
import csv
import math
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import m59ecu  # noqa: E402
from m59ecu import COILS, US  # noqa: E402

FIRES = (441, 261, 621, 81)         # the firing dead centre of cylinders 1, 2, 3, 4 on `Ecu.angle()`'s degrees
ORDER = (0, 2, 3, 1)                # the firing order, as places in a list of cylinders 1, 2, 3, 4
MARK = 72                           # deg from the reference mark to the dead centre
STEP = 3                            # deg a step of the engine: a half tooth of the wheel
SHUTS, OPENS = -138, 130            # deg after the firing dead centre: the intake valve shut, the exhaust open
BURNS = 15                          # ... and where a burn is reckoned: past the latest spark of the idle

#: The engine as the car's own recordings have it. J, the friction and the
#: work go together: the bus shows only speeds, so all three could be a
#: tenth larger and nothing would change.
CAR = dict(
    J=0.168,            # kg m2: the steps round a stroke left out, six captures with an injector cut (79 80 81 82 85 92)
    fric=11.4,          # Nm at 780 rpm without the gas exchange, the accessories in it: goes with J (above)
    fric_slope=0.012,   # Nm a rpm: assumed, small beside the rest
    # the burn's work, J: work x (charge - m0) x exp(-cs/2 x (adv0 - spark)^2), less the bend past bend0 -- from the idle's
    # air by image (five sparks, 9.6 to -4.4 deg) and the rpm a degree is worth, 20 readings from 13.3 to -4.4 deg
    work=2.441, m0=61.63, cs=1.1113e-3, adv0=38.44, bend=1.781e-3, bend0=10.2,
    al_s=24.0,          # deg after the dead centre where a change by the spark acts: 0.46 of it in the stroke's own half turn
    al_n=40.3,          # ... and by the burn's own scatter: from what the last tooth before a mark knows of the half turn after it
    al_f=47.1,          # ... and by a burn that falls short: later, for the last tooth before the next mark has read the deep ones whole
    al_k=1.0,           # all three move with the spark, degree for degree (reasoned)
    vman=11.0e-3,       # m3: the manifold as it acts on the slow swing; twice what one can hold, so more than it is in it
    film=0.580, film_t=0.492,   # the share of the fuel that goes by the port's wall and its time, s
    p_res=7.0, eta_v=0.85,      # kPa of the manifold's pressure the residual gas takes, the filling of the rest: general
    lam_slope=3.07, lam_quad=3.0,   # the work by richness x: 1 + slope (x - 1) - quad (x - 1)^2
    delay=0.302, mix=0.0846,    # s: the gas's way to the front probe and its mixing there
    plag=0.03, width=0.0053,    # s, and the share of lambda the probe turns over in: general
    scatter=1.0,        # the burn's own scatter: 1 is release 10 and 11's; it multiplies the next two (or four figures, 1 to 4)
    sigma=0.0363,       # ... every burn's, a share of its work
    fall=0.117, fall_depth=0.0958,      # ... and the share of burns that fall short, by how much of their work (the mean)
    loose=0.0457, whole=67.5,   # torque on the crank that is not a burn's scatter at `al_n`, white: a half turn's, a share of `whole` J (a burn's work)
    slow=0.0422, slow_t=4.44, mid=0.0140, mid_t=0.501,  # two slower parts of the work and their times, s
    mixs=0.0030, mixs_t=0.823, mixn=0.0097,      # the mixture's own wandering, and each burn's at the probe alone
    K=0.00061, lag=0.05,        # g/s of idle air a count of the regulator's sum (CEA8), s: the plate's
    # what a cylinder's burn has of its own burn before: after a weak one it is stronger. From what the half turns four to six
    # back foretell on the car, 0.7 with the spark at 10 deg (at 1,000 rpm cold too: it goes by strokes, not by time) and next
    # to nothing at 5 and later, where the cylinder is fuller: less by e for every `prior_m` mg over 107
    prior=-0.23, prior_m=5.0,
    offs=(0.0, 0.0, 0.0, 0.0),  # each cylinder's steady part of the work
)
CHARGE = 600.0                      # us of a coil's charge under which it gives no spark: assumed (the idle's are 4,200)
EDGE = 1.0                          # us, sd: each edge of the wheel's as the ECU has it (0.9 rpm of the last tooth's speed)
PRESSURE = 98.0                     # kPa outside
RT = 287e-9 * 320                   # kPa m3 a mg
BORE, STROKE, ROD, RATIO = 0.0825, 0.0928, 0.144, 10.5
MOVING = 0.55                       # kg that goes up and down in each cylinder
SWEPT = math.pi / 4 * BORE ** 2 * STROKE
STOICH = 14.7
#: The crank wheel's own error at the last tooth before each reference mark, as a share of its time (the half teeth it is
#: made of): over the half turn's mean the car's reads 24 rpm more before 1 and 4 and 4 less before 2 and 3, the engine 6.
WHEEL = {1: -0.0222, 2: -0.0222, 3: 0.0222, 4: 0.0222, 61: 0.0148, 62: 0.0148, 63: -0.0148, 64: -0.0148}


def volume(phi):
    """m3 over the piston, `phi` deg after a dead centre."""
    a, r = math.radians(phi), STROKE / 2
    x = r * (1 - math.cos(a)) + ROD - math.sqrt(ROD * ROD - (r * math.sin(a)) ** 2)
    return SWEPT / (RATIO - 1) + SWEPT / STROKE * x


def strokes():
    """What each 3 deg of a cylinder's 720 are, from 360 before its firing
    dead centre: a list of (kind, the pressure over the trapped one, the
    volume's step m3, the burn's share, the moving mass's torque / w^2)."""
    n, out = 720 // STEP, []
    shut = volume(SHUTS - 2)
    p, burnt = 0.0, []
    fire = lambda x: 0.0 if x <= -4 else 1 - math.exp(-5 * ((x + 4) / 60) ** 3)     # noqa: E731
    for i in range(n):                              # the pressure of the burn's own heat, 1 kJ
        phi = i * STEP - 360
        v, dv = volume(phi + STEP / 2), volume(phi + STEP) - volume(phi)
        if -4 - STEP <= phi < OPENS:
            p += (0.3 * (fire(phi + STEP) - fire(phi)) - 1.3 * p * dv) / v
        else:
            p = 0.0
        burnt.append(p * dv)
    whole = sum(burnt)
    r, q = STROKE / 2, STROKE / 2 / ROD
    for i in range(n):
        phi = i * STEP - 360
        v, dv = volume(phi + STEP / 2), volume(phi + STEP) - volume(phi)
        a = math.radians(i * STEP + STEP / 2)
        up = -MOVING * r * r * math.sin(a) * (math.cos(a) + q * math.cos(2 * a))
        if phi < -180:
            kind, over = "in", 0.0
        elif phi < OPENS:
            kind, over = "shut", 1.0 if phi < SHUTS - 2 else (shut / v) ** 1.30
        else:
            kind, over = "out", 0.0
        out.append((kind, over, dv, burnt[i] / whole, up))
    return out


def turned(spark, c=CAR):
    """The share of the best work a spark gives, deg before the dead centre."""
    x = c["adv0"] - spark
    y = math.exp(-0.5 * c["cs"] * x * x)
    if spark > c["bend0"]:
        y *= 1 - c["bend"] * (spark - c["bend0"]) ** 2
    return y


class Engine:
    """The engine, three degrees at a time. Every figure of `CAR` can be
    given another value by its name; `burns`, a list, gives each burn's
    scatter and how far it falls short in turn instead of random ones."""

    def __init__(self, seed=1, burns=None, **p):
        unknown = set(p) - set(CAR)
        if unknown:
            raise TypeError(f"not a figure of the engine: {', '.join(sorted(unknown))}")
        self.c = c = {**CAR, **p}
        self.scatters = c["scatter"] if isinstance(c["scatter"], (tuple, list)) else (c["scatter"],) * 4
        # a stream of luck for each kind, so that a burn has the same whatever the program does
        self.rng, self.mixed, self.shaken = (random.Random(f"{seed} {k}") for k in ("burn", "mixture", "crank"))
        self.burns = burns
        self.w = 795 * math.pi / 30                 # rad/s
        self.flow = 2.76                            # g/s through the plate
        self.p = self.level(self.flow)              # kPa in the manifold
        self.free = False                           # held at its speed until then
        self.quiet = True                           # no scatter until the loop is let go
        self.before = [0.0] * 4                     # each cylinder's burn before: how far it was off
        self.trap = [self.p] * 4
        self.charge = [self.drawn(self.p)] * 4      # mg
        self.sparked, self.lit = [12.75] * 4, [True] * 4
        self.gain, self.dead, self.trim = None, 750.0, [1.0] * 4    # mg a count of the injector's pulse; its dead counts
        self.wall = [None] * 4
        self.burn = [0.0] * 4
        self.kicks = [[], [], [], []]
        self.mean = None
        self.taken = [0] * 4
        self.unfed = 0                              # burns with no injection since the one before
        self.done = 0
        self.wander = [0.0, 0.0, 0.0]
        self.energy = 0.0
        self.exhaust = []                           # (when at the probe, lambda)
        self.rows = []
        self.at = self._wheel()

    def drawn(self, p):
        return max(self.c["eta_v"] * SWEPT / RT * (p - self.c["p_res"]), 1.0)

    def best(self, m):
        """J: the work of a burn of `m` mg at the best spark, its mixture
        right. With `drags()`, `turn()` and `rich()`, what another engine on
        the same crank says otherwise (`lab/desk.py`)."""
        return self.c["work"] * (m - self.c["m0"])

    def drags(self, rpm):
        """Nm: the friction, the accessories in it."""
        return self.c["fric"] + self.c["fric_slope"] * (rpm - 780)

    def turn(self, spark):
        """The share of the best work a spark gives: `turned()`."""
        return turned(spark, self.c)

    def rich(self, x):
        """The work by the richness `x` (1 / lambda), as a share of the
        work at lambda 1: the idle's own law, and no burn outside 0.75 to
        1.35."""
        q = self.c
        return max(1 + q["lam_slope"] * (x - 1) - q["lam_quad"] * (x - 1) ** 2, 0.0) if 0.75 < x < 1.35 else 0.0

    def level(self, flow, rpm=795):
        """The manifold's pressure at which the four draw `flow`."""
        return flow * 1e3 * 30 / rpm / (self.c["eta_v"] * SWEPT / RT) + self.c["p_res"]

    def _wheel(self):
        """Every step of two turns: the work that does not change, that by
        the manifold's pressure, by the speed squared, by each trapped
        charge and each burn, and what happens at its end."""
        s, out = strokes(), []
        self.begun = sum(burnt for i, (_, _, _, burnt, _) in enumerate(s) if i * STEP - 360 < BURNS)
        for n in range(720 // STEP):
            still = by_p = by_w = 0.0
            press, burns, events = [], [], []
            for c in range(4):
                i = ((n * STEP - FIRES[c]) % 720 + 360) % 720 // STEP
                phi = i * STEP - 360
                kind, over, dv, burnt, up = s[i]
                by_w += up * math.radians(STEP)
                if kind != "out":
                    still -= PRESSURE * dv * 1e3
                if kind == "in":
                    by_p += dv * 1e3
                elif kind == "shut":
                    press.append((c, over * dv * 1e3))
                    if phi >= 0 or burnt:
                        burns.append((c, phi, burnt))
                if phi == SHUTS:
                    events.append((self.shut, c))
                elif phi == BURNS - STEP:
                    events.append((self.fire, c))
            out.append((still, by_p, by_w, tuple(press), tuple(burns), tuple(events)))
        return out

    def step(self, n, now, ecu):
        """The three degrees from half tooth `n` of the 240: microseconds."""
        still, by_p, by_w, press, burns, events = self.at[n]
        w = self.w
        t = math.radians(STEP) / w
        e = still + by_p * self.p + by_w * w * w
        for c, x in press:
            e += self.trap[c] * x
        for c, phi, x in burns:
            e += self.burn[c] * x
            k = self.kicks[c]
            while k and k[0][0] <= phi:
                e += k.pop(0)[1]
        for what, c in events:
            what(c, now, ecu)
        self.p += self.flow * 1e3 * t * RT / self.c["vman"]
        self.energy += e
        if self.free:
            if self.c["loose"] and not self.quiet:
                e += self.shaken.gauss(0, self.c["loose"] * self.c["whole"] / math.sqrt(180 / STEP))
            e -= self.drags(w * 30 / math.pi) * math.radians(STEP)
            w2 = w * w + 2 * e / self.c["J"]
            self.w = math.sqrt(w2) if w2 > 100 else 10.0
        return t * 1e6

    def shut(self, c, now, ecu):
        self.burn[c], self.kicks[c] = 0.0, []
        self.trap[c] = self.p
        self.charge[c] = m = self.drawn(self.p)
        self.p -= m * RT / self.c["vman"]

    def scatter(self, c):
        """A burn's own part and how far it falls short, shares of its work."""
        k = self.done
        self.done += 1
        if self.quiet:
            return 0.0, 0.0
        if self.burns is not None:
            return self.burns[k] if k < len(self.burns) else (0.0, 0.0)
        q, T = self.c, 30 / 795
        for i, (sd, tau) in enumerate(((q["slow"], q["slow_t"]), (q["mid"], q["mid_t"]))):
            a = math.exp(-T / tau)
            self.wander[i] = a * self.wander[i] + self.rng.gauss(0, sd * math.sqrt(1 - a * a))
        n, short, how = self.rng.gauss(0, q["sigma"]), self.rng.random(), self.rng.random()
        short = q["fall_depth"] * math.log(1 - how) if short < q["fall"] else 0.0
        return n * self.scatters[c] + self.wander[0] + self.wander[1], short * self.scatters[c]

    def mixture(self, c, m, ecu):
        """The lambda of a burn: the injection of this cycle, some of it by
        the port's wall. A cycle with none has none."""
        got = len(ecu.fuel[c]) - self.taken[c]
        self.taken[c] = len(ecu.fuel[c])
        self.unfed += got < 1
        if self.gain is None:
            return 1.0
        u = max(ecu.fuel[c][-1] - self.dead, 0) * self.gain * self.trim[c] if got > 0 else 0.0
        if self.wall[c] is None:
            self.wall[c] = u
        q = self.c
        self.wall[c] += (u - self.wall[c]) * (1 - math.exp(-120 / 795 / q["film_t"]))
        f = (1 - q["film"]) * u + q["film"] * self.wall[c]
        lam = m / STOICH / f if f > 0.1 else 9.0
        if not self.quiet and q["mixs"]:
            a = math.exp(-30 / 795 / q["mixs_t"])
            self.wander[2] = a * self.wander[2] + self.mixed.gauss(0, q["mixs"] * math.sqrt(1 - a * a))
            lam *= 1 + self.wander[2]
        return lam

    def fire(self, c, now, ecu):
        """The burn of a cylinder, reckoned once its spark is out: from its
        charge, its fuel and its spark. What the spark, the scatter and a
        fall change of it acts each at its own place in the turn (`al_s`,
        `al_n`, `al_f`)."""
        q, m, sp = self.c, self.charge[c], self.sparked[c]
        lam = self.mixture(c, m, ecu)
        by, short = self.scatter(c)
        n = by + q["prior"] * math.exp(min((107 - m) / q["prior_m"], 0.0)) * self.before[c]
        self.before[c] = n + short
        rich = self.rich(1 / lam)
        self.mean = sp if self.mean is None else self.mean + (sp - self.mean) / 64
        best = self.best(m)
        a = best * rich * (1 + q["offs"][c])
        whole = best * rich * self.turn(sp) * (1 + q["offs"][c] + n + short) * self.lit[c]
        self.kicks[c] = []
        if whole <= 0:
            whole = self.burn[c] = 0.0
        else:
            self.burn[c] = a * self.turn(self.mean)
            by_spark = a * (self.turn(sp) - self.turn(self.mean))
            fell = a * self.turn(sp) * short
            on = q["al_k"] * (9.6 - sp)
            self.kicks[c] = sorted(((0.0, self.burn[c] * self.begun), (q["al_s"] + on, by_spark),
                                    (q["al_n"] + on, whole - self.burn[c] - by_spark - fell), (q["al_f"] + on, fell)))
        here = lam * (1 + self.mixed.gauss(0, q["mixn"])) if not self.quiet and q["mixn"] else lam
        self.exhaust.append((now + (180 - BURNS) / 6 / 795 + q["delay"], here))
        self.rows.append([now, c + 1, None, sp, whole, lam, m, self.flow, by, short])


class Probe:
    """The front probe: the gas of every burn, late and mixed, and its
    voltage; called for the A/D's reading (0-1023)."""

    def __init__(self, engine):
        self.e, self.gas, self.here, self.mv, self.k, self.t = engine, 1.0, 1.0, 450.0, 0, None
        self.rng = random.Random("the converter")

    def see(self, now):
        q = self.e.c
        dt = 0.0 if self.t is None else now - self.t
        self.t = now
        while self.k < len(self.e.exhaust) and self.e.exhaust[self.k][0] <= now:
            self.here = self.e.exhaust[self.k][1]
            self.k += 1
        self.gas += (self.here - self.gas) * (1 - math.exp(-dt / q["mix"]))
        z = max(-40.0, min(40.0, (1 - self.gas) / q["width"]))
        self.mv += (90 + 640 / (1 + math.exp(-z)) - self.mv) * (1 - math.exp(-dt / q["plag"]))
        return self.mv

    def __call__(self, ecu):
        return max(0, min(1023, int(55.3 + self.see(ecu.time) / 4.7 + self.rng.random())))


class Loop(m59ecu.Ecu):
    """The board of `m59ecu.py`, its crank turned by an engine."""

    def __init__(self, image, engine, **k):
        super().__init__(image, **k)
        self.engine = engine
        self.marks = []                             # (time, the rpm of the half turn that ended there)
        self.mark = None
        # the coils: when each began to charge; every spark's (time, us of charge, deg before the dead centre); the lost ones
        self.on, self.sparks, self.lost = [0.0, 0.0], [], 0
        self.edges, self.slip = random.Random("the wheel"), 0.0
        self.surplus = 0.0                          # g/s of air beside the plate's: a number, or a function of the time

    def word(self, a):
        return self.m[a] | self.m[a + 1] << 8

    def wb(self, a, v):
        if a == COILS:
            for coil in (0, 1):
                was, now = self.m[a] >> coil & 1, v >> coil & 1
                if was and not now:
                    self.on[coil] = self.time
                elif now and not was:               # a coil let go: the spark of whoever is near his dead centre
                    charge = (self.time - self.on[coil]) * 1e6
                    self.lost += charge < CHARGE
                    at = self.angle()
                    for c in range(4):
                        before = (FIRES[c] - at + 360) % 720 - 360
                        if -40 < before < 80:
                            self.engine.sparked[c], self.engine.lit[c] = before, charge >= CHARGE
                            self.sparks.append((self.time, charge, before))
        super().wb(a, v)

    def _tooth(self):
        """As the board's, the tooth's time the engine's."""
        if not self.rpm:
            return
        n = self.half
        if n < 116:
            level = n & 1 ^ 1
            if level != self.level[0]:
                self.count2()
                self.edge(0, level)
        if n == 0:
            self.turn ^= 1
        if n == self.CAM:
            self.edge(5, self.turn)
        if n % 60 == 3:
            now = self.cpu.states / US
            if self.mark:
                rpm = 30e6 / (now - self.mark)
                self.marks.append((now * 1e-6, rpm))
                if self.engine.rows and self.engine.rows[-1][2] is None:
                    self.engine.rows[-1][2] = rpm
                    self.cells(self.engine.rows[-1])
            self.mark = now
        self.half = (n + 1) % 120
        t = self.engine.step(n + 120 * self.turn, self.time, self)
        if self.engine.free:                        # the edge that ends it where the wheel has it
            slip = self.edges.gauss(0, EDGE)
            t += t * WHEEL.get(n, 0.0) + slip - self.slip
            self.slip = slip
        self.tooth = self.cpu.states, t * US
        self.later(t, self._tooth)

    #: the ECU's own cells at the mark after each burn, behind the engine's figures
    CELLS = ("controller %", "regulator", "stabiliser", "7E", "D348", "CEE0", "A6", "probe mV")

    def cells(self, row):
        m = self.m
        row += [(self.word(0xC802) - 0x8000) / 327.68, self.word(0xCEA8) - 0x8000, m[0xD346], m[0x7E],
                m[0xD348], self.word(0xCEE0), m[0xA6], round(self.probe.mv, 1)]


HEAD = ("s", "cylinder", "rpm", "spark", "work J", "lambda", "charge mg", "air g/s", "scatter", "short") + Loop.CELLS


def meter(image):
    """The air meter's A/D reading for g/s, by the image's own table."""
    table = [(image[0x7D1C + 2 * i] | image[0x7D1D + 2 * i] << 8) - 1600 for i in range(256)]

    def reading(flow):
        x = flow / 0.069 * 2
        for i in range(40, 255):
            if table[i] <= x < table[i + 1]:
                return 4 * (i + (x - table[i]) / (table[i + 1] - table[i])) + 2
        return 200
    return reading


def owned(path=None):
    """The image at `path`, the owner's, and the desk's side file taken with
    it: `desk_extras.json` beside it, or where `M59_DESK_EXTRAS` says
    (`m59ecu.extras`). **Without that file the desk leaves injections and
    sparks out, and the idle would not be the image's**: refused by name,
    as the gate refuses. `idle()` asks the same of an image read another
    way."""
    if not m59ecu.extras(beside=path):
        raise SystemExit(f"no {m59ecu.EXTRAS} beside the image, nor where {m59ecu.WHERE} says: without the owner's "
                         "side file the desk leaves injections and sparks out, so no idle is run (README, *The gate "
                         "before a write*)")
    if path:
        with open(path, "rb") as f:
            return f.read()


def idle(image, seed=1, kept=None, burns=None, still=False, servo=True, supply=193, quick=False, engine=None, **figures):
    """The ECU of `image` warm, with its engine: held at 785 rpm for some
    seconds, the air found that carries the friction there, then let go.
    Returns the `Loop`; `loop.run(seconds)` idles on, `rows(loop)` has
    every stroke since. The program runs at the car's own pace
    (`Ecu.pace()`), `quick` at the desk's. `still`: burns without
    scatter; `supply`: the battery as the ECU has it (193 the car's);
    `engine`: another engine's class in `Engine`'s place.
    Not without the owner's side file (`owned()`)."""
    import preflash
    owned()
    e = (engine or Engine)(seed, burns, **figures)
    loop = Loop(image, e, analog={
        (4, 5): preflash.WARM[preflash.COOLANT], (0, 2): 400, (0, 4): preflash.SHUT, 3: 512,
        (0, 5): 194, 6: 4 * supply + 2, 7: 60})
    reads, rng = meter(image), random.Random(seed + 100)
    loop.probe = Probe(e)
    loop.analog[0] = lambda _: max(0, min(1023, int(reads(e.flow) + rng.uniform(-3, 3))))
    loop.analog[(0, 1)] = loop.probe
    loop.power(kept or preflash.settle(image))
    loop.pace(0 if quick else m59ecu.CAR_WAIT)
    loop.run(0.5)
    loop.key()
    loop.m[0xE028] = 0x26
    e.w = 785 * math.pi / 30
    loop.crank(785)
    loop.run(2.0)
    fed = [loop.m[preflash.FED + i] for i in range(4)]          # in the firing order
    fed = [fed[ORDER.index(c)] for c in range(4)]
    e.trim = [statistics.mean(fed) / f for f in fed]            # the injectors as unlike as the factors are: all four level

    def cycles(n):
        k = len(e.rows)
        e.energy = 0.0
        while len(e.rows) < k + 4 * n:
            loop.run(0.001)
        return e.energy / (4 * n)
    lost = e.drags(785) * math.pi
    for _ in range(6):                                          # the air that carries the friction
        cycles(1)
        e.gain = statistics.mean(e.charge) / STOICH / statistics.mean(
            (loop.fuel[c][-1] - e.dead) * e.trim[c] for c in range(4))
        e.wall = [None] * 4
        over = cycles(1) - lost
        if abs(over) < 0.3:
            break
        e.flow -= over / 58
        e.p = e.level(e.flow, 785)
    k = e.c["K"] / 2.26                                         # g/s a count of CE90, the plate's own demand
    leak = e.flow - k * loop.word(0xCE90)

    def plate():
        more = loop.surplus(loop.time) if callable(loop.surplus) else loop.surplus
        e.flow += (max(k * loop.word(0xCE90) + leak + more, 0.1) - e.flow) * min(1, 0.001 / e.c["lag"])
        loop.later(1000, plate)
    if servo:
        plate()
    e.rows.clear()
    e.done, e.quiet, e.free = 0, still, True
    e.unfed = 0
    return loop


def rows(loop):
    """Every whole stroke since the engine was let go, as `HEAD` names them."""
    return [r for r in loop.engine.rows if len(r) == len(HEAD)]


def figures(rs, skip=200):
    """What the idle came to, the first `skip` strokes left out."""
    rs = rs[skip:]
    v = [r[2] for r in rs]
    level = [statistics.mean(v[i::4]) for i in range(4)]
    v = [x - level[i % 4] for i, x in enumerate(v)]
    ctl = [r[HEAD.index("controller %")] for r in rs]
    mid = statistics.median(ctl)
    ups = [r[0] for a, b, r in zip(ctl, ctl[1:], rs[1:]) if a < mid <= b]
    turns = [b - a for a, b in zip(ups, ups[1:]) if b - a > 0.4]
    return dict(strokes=len(rs), rpm=statistics.mean(r[2] for r in rs), step=statistics.pstdev(
        b - a for a, b in zip(v, v[1:])), spark=statistics.mean(r[3] for r in rs), spark_sd=statistics.pstdev(
        r[3] for r in rs), air=statistics.mean(r[7] for r in rs), controller=statistics.pstdev(ctl),
        period=statistics.median(turns) if turns else None,
        timed=sum(r[HEAD.index("stabiliser")] & 7 == 7 for r in rs) / len(rs))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("image")
    p.add_argument("--seconds", type=float, default=30)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--quick", action="store_true", help="the program at the desk's pace and not at the car's")
    p.add_argument("--quiet-burn", action="store_true", help="burns without scatter: the loop alone")
    p.add_argument("--out", help="every stroke, as a CSV")
    a = p.parse_args(argv)
    loop = idle(owned(a.image), seed=a.seed, still=a.quiet_burn, quick=a.quick)
    loop.run(a.seconds)
    rs = rows(loop)
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(HEAD)
            w.writerows([[round(x, 4) for x in r] for r in rs])
    on = next((r[0] - rs[0][0] for r in rs if r[HEAD.index("stabiliser")] & 7 == 7), None)
    print(f"{len(rs)} strokes, {len(loop.resets)} resets, {loop.engine.unfed} burns without an injection")
    print("the stabiliser " + (f"on after {on:.1f} s, firing by time" if on is not None else "never came on"))
    skip = min(200, len(rs) // 3)
    s = figures(rs, skip)
    print(f"from stroke {skip} on: {s['rpm']:.1f} rpm, stroke to stroke {s['step']:.2f} rpm (the four levelled), "
          f"spark {s['spark']:.1f} +-{s['spark_sd']:.1f} deg, air {s['air']:.2f} g/s, "
          f"by time {100 * s['timed']:.0f} %")
    print(f"the controller +-{s['controller']:.2f} %" + (f", a swing in {s['period']:.2f} s" if s["period"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
