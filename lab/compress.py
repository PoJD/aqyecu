#!/usr/bin/env python3
"""Relative compression on the overrun's fuel cut -- asked of a synthetic crank first.

The audit's A034 study (`docs/audit/engine-health/A034-studies.md`, *Relative
compression on fuel cut*; *the maintainer*, 30/12/2026: tried first, in
simulation). With the fuel cut nothing burns: what the crank's teeth show
round a cylinder's compression dead centre is the air it squeezes and what it
gets back. A cylinder that loses charge past a valve or its rings slows the
crank as the others do and gives less back.

**No recording holds the teeth.** The bus has one speed for every 180 deg and
the ECU's frames a roughness made of those; a tooth's time is the ECU's own
(`ecu/README.md`, *The idle's spark by the last tooth*) or a sound card's
(`docs/proposals.md` A1). So this file is a model and its referee, nothing of
the car's: an engine with the fuel cut written out -- four cylinders'
gas, the moving masses, friction, a driveline that swings -- turning a 60-2
wheel whose teeth are not where they should be, stamped by a timer of a given
grain. What it settles is whether the reading *could* work, how many
revolutions it wants, and what the 180 deg segments already on file exclude.

    the reading   3 against 2 and 1 against 4 alone: each pair passes its dead centre on the
                  same teeth one revolution apart, so the wheel's error leaves a difference of the
                  two whole (the logarithm of each tooth's time; `profile()`). The fall of the
                  speed through an overrun is taken out by the partner's own revolutions on
                  either side (`triples()`). One pair against the other is not read: that is the
                  wheel's two halves.
    its figures   before: how much less the weak one slows into its dead centre; after: how much
                  less it gets back; net: the speed it leaves behind, the work lost -- each as rpm
                  of the engine's speed, with its error from blocks of revolutions
    the verdict   a cylinder is called weak only where the net figure stands five errors off
                  nought and keeps its sign in each third of the stretch (`judge()`)

**The leak is by time**: a share of the charge a second by the pressure, so it
is worth less at 2,000 rpm than at a starter's 250 -- `gauge()` puts each leak
into the bar a compression tester would read, the one figure a workshop has.

    python lab/compress.py pass                 # the audit's pass condition: nothing but a leak may name a cylinder
    python lab/compress.py reach [--grain US]   # the smallest leak found, by engine speed, revolutions and the timer's grain
    python lab/compress.py segments             # what a leak leaves in the ECU's 180 deg segments: in the other pair
    python lab/compress.py gauge                # the leaks used here as a compression tester's reading
    python lab/compress.py ecu                  # release 19's reading, four stamps a segment, beside the thirty teeth

`numpy`, nothing else; `lab/test_compress.py` holds the pass condition.
"""
import argparse
import math
import sys
from functools import lru_cache

import numpy as np

BORE, STROKE, ROD, RATIO = 0.0825, 0.0928, 0.144, 10.5   # the AQY's, as `ecu/m59loop.py` has them
MOVING = 0.55                    # kg going up and down in each cylinder
J_ENGINE = 0.168                 # kg m2, the twin's
AREA = math.pi / 4 * BORE ** 2
CRANK = STROKE / 2
CLEAR = AREA * STROKE / (RATIO - 1)
OUTSIDE = 98.0                   # kPa: the crankcase and, near enough, the exhaust
IVC, EVO = -140.0, 140.0         # deg from the compression's dead centre the valves hold the charge between: general
POLY = 1.32                      # the air's exponent, squeezed and let out again: general
HEAT = 4.0                       # a share of the pressure a second at 1,000 kPa lost to the walls: sets the healthy gauge figure
BLOWBY = 0.30                    # the same of the charge, past sound rings: with HEAT, 12.6 bar on the gauge at 250 rpm
ORDER = (1, 3, 4, 2)             # the firing order; cylinder ORDER[k] has its compression's dead centre at 180 k deg of the cycle
STEP = 0.5                       # deg of crank a step of the model
MARK = 72.0                      # deg before the dead centre the ECU's segment begins (`ecu/README.md`)
SHUFFLE_HZ, SHUFFLE_DAMP = 6.0, 0.12     # the driveline's swing in gear and its damping: general for a small front-drive car


def volume(deg):
    th = np.radians(deg)
    s = np.sin(th)
    root = np.sqrt(ROD ** 2 - (CRANK * s) ** 2)
    x = CRANK * (1 - np.cos(th)) + ROD - root
    dx = CRANK * s * (1 + CRANK * np.cos(th) / root)      # m a rad
    return CLEAR + AREA * x, AREA * dx, dx


def _flow(pres, other):
    """The share of a whole cylinder's charge a second a hole of 1 passes, signed: out over `other`, in under it."""
    ratio = min(pres, other) / max(pres, other)
    flow = 1.0 if ratio < 0.528 else math.sqrt(max(0.0, 1 - ((ratio - 0.528) / 0.472) ** 2))
    return -flow if pres > other else flow * other / pres


@lru_cache(maxsize=4096)
def gas(leak, rpm50, manifold, inlet=False):
    """The torque of one cylinder's gas on the crank, Nm, at every STEP of its 720 deg (from its compression's dead centre
    less 360), turning at rpm50 x 50 rpm with the manifold at `manifold` kPa. `leak`: the share of a whole cylinder's
    charge a second a choked hole passes with the piston down (ten times it at the dead centre), beside sound rings' own;
    it opens to the crankcase or the exhaust, both near the air outside -- or with `inlet` to the manifold. An orifice:
    the mass a second goes by the pressure upstream, so the share of the charge by the volume alone -- **out while the
    cylinder stands over the other side, in while it stands under it**, which on the overrun, the manifold at 30 kPa, is
    the first half of the compression and the last of the expansion. Also the pressure at the dead centre, kPa."""
    n = int(round(720 / STEP))
    phi = -360 + STEP * np.arange(n)
    vol, dvol, _ = volume(phi)
    p = np.where(phi < -180, manifold, OUTSIDE).astype(float)
    p[(phi >= -180) & (phi < IVC)] = manifold
    dt = math.radians(STEP) / (rpm50 * 50 * math.pi / 30)
    closed = np.flatnonzero((phi >= IVC) & (phi < EVO))
    pres = float(manifold)
    whole = CLEAR * RATIO
    other = manifold if inlet else OUTSIDE
    for i in closed:
        p[i] = pres
        share = (BLOWBY * _flow(pres, OUTSIDE) + leak * _flow(pres, other)) * whole / vol[i] * dt
        pres *= (vol[i] / vol[i + 1]) ** POLY * math.exp(POLY * share - HEAT * (pres / 1000.0) * dt)
    torque = (p - OUTSIDE) * 1000.0 * dvol
    return torque, float(p[int(round(360 / STEP))])


def gauge(leak, rpm=250, manifold=95.0, inlet=False):
    """What a compression tester reads on such a cylinder, bar over the air outside: the starter's speed, the throttle open."""
    return (gas(leak, max(1, round(rpm / 50)), manifold, inlet)[1] - OUTSIDE) / 100.0


def lost(leak, rpm, manifold=30.0, inlet=False):
    """The share of the pressure at the dead centre such a leak costs at this speed on the overrun."""
    k = max(1, round(rpm / 50))
    return 1 - gas(leak, k, manifold, inlet)[1] / gas(0.0, k, manifold)[1]


def work(leak, rpm, manifold=30.0, inlet=False):
    """J a cycle such a cylinder's gas takes from the crank over a sound one's."""
    k = max(1, round(rpm / 50))
    return -float(np.sum(gas(leak, k, manifold, inlet)[0] - gas(0.0, k, manifold)[0])) * math.radians(STEP)


class Wheel:
    """A 60-2 wheel whose edges are not where they should be: out of centre by `ecc` deg, each tooth by `tooth` deg (sd)."""

    def __init__(self, rng, ecc=0.10, tooth=0.03, gap=84.0):
        nominal = 6.0 * np.arange(58)
        self.nominal = nominal
        self.gap = gap                         # deg before cylinder 1's dead centre the first tooth after the gap stands
        self.err = ecc * np.sin(np.radians(nominal) + rng.uniform(0, 2 * math.pi)) + rng.normal(0, tooth, 58)

    def edges(self, revs):
        """Every edge's crank angle (deg, 0 at cylinder 1's compression dead centre of the first cycle), its tooth's number."""
        base = -self.gap + 360.0 * np.arange(revs)[:, None]
        return (base + self.nominal + self.err).ravel(), np.tile(np.arange(58), revs)


def run(rng, rpm=2200.0, seconds=6.0, leaks=(0, 0, 0, 0), manifold=30.0, fall=150.0, brake=None, shuffle=0.0,
        grain=1.0, jitter=1.0, wheel=None, friction=14.0, kick=None, inlet=False):
    """An overrun with the fuel cut: the edges' times as a timer of `grain` us stamps them, each with `jitter` us (sd).

    leaks      each cylinder's own (1, 2, 3, 4)
    fall       rpm a second the car loses at the start (its drag and the engine's own braking)
    brake      (second, rpm a second more): the brake pressed in the stretch -- the drag changing
    shuffle    Nm (sd) of the road's torque on the driveline a step, which sets it swinging at SHUFFLE_HZ
    kick       (second, Nm s): one blow to the driveline, a bump
    inlet      the leaks open to the manifold, an inlet valve's
    Returns the times, the tooth numbers, the model's own crank angle at each edge, and the cylinder whose dead centre
    is the first behind the first gap in them (what the camshaft's sender tells a reader)."""
    wheel = wheel or Wheel(rng)
    w = rpm * math.pi / 30
    stiff = (2 * math.pi * SHUFFLE_HZ) ** 2 * J_ENGINE
    damp = 2 * SHUFFLE_DAMP * math.sqrt(stiff * J_ENGINE)
    n = int(round(720 / STEP))
    phi = STEP * np.arange(n)
    _, _, dx = volume(phi)
    # the moving masses: each piston's kinetic energy 0.5 m (dx w)^2; its torque on the crank at a steady speed
    th = np.radians(phi)
    ddx = np.gradient(dx, math.radians(STEP))
    inertia1 = -MOVING * dx * ddx                         # x w^2, one cylinder from its dead centre
    shift = int(round(180 / STEP))
    inertia = sum(np.roll(inertia1, k * shift) for k in range(4))
    car_w, twist = w, 0.0
    drag = fall * math.pi / 30                            # rad/s2 of the car's side
    t, angle = 0.0, 0.0
    dth = math.radians(STEP)
    times, angles = [0.0], [0.0]
    table, table_k = None, None
    i = 0
    load0 = None
    while t < seconds and w > 60:
        k = max(1, round(w * 30 / math.pi / 50))
        if k != table_k:
            table_k = k
            table = sum(np.roll(gas(float(leaks[c - 1]), k, manifold, inlet)[0], (ORDER.index(c) * 180 + 360) * int(1 / STEP))
                        for c in (1, 2, 3, 4))
        j = i % n
        torque = table[j] + inertia[j] * w * w - friction * (1 + 0.0003 * (w * 30 / math.pi - 2000))
        if load0 is None:                                # the driveline begins drawn as far as the engine's braking draws it
            load0 = -(float(np.mean(table)) - friction)
            twist = -(load0 - J_ENGINE * drag) / stiff
        dt = dth / w
        couple = stiff * twist + damp * (car_w - w)
        w += (torque + couple) / J_ENGINE * dt
        extra = brake[1] * math.pi / 30 if brake and t >= brake[0] else 0.0
        car_w -= (drag + extra) * dt
        if shuffle:
            car_w += rng.normal(0, shuffle) * dt / 4.0   # the car's side is some 4 kg m2 in third
        if kick and t <= kick[0] < t + dt:
            car_w += kick[1] / 4.0
        twist += (car_w - w) * dt
        t += dt
        angle += STEP
        times.append(t)
        angles.append(angle)
        i += 1
    times, angles = np.array(times), np.array(angles)
    revs = int(angles[-1] // 360) - 1
    edge_angle, tooth = wheel.edges(revs + 1)
    keep = (edge_angle > 0) & (edge_angle < angles[-1])
    edge_angle, tooth = edge_angle[keep], tooth[keep]
    stamp = np.interp(edge_angle, angles, times) * 1e6 + rng.normal(0, jitter, len(edge_angle))
    if grain:
        stamp = np.floor(stamp / grain) * grain
    after_gap = edge_angle[np.flatnonzero(tooth == 0)[0]] + wheel.gap
    first = ORDER[int(round(after_gap / 180.0)) % 4]
    return stamp, tooth, edge_angle, first


def events(stamp, tooth, gap=84.0, offset=0, first=1):
    """Every compression dead centre in the stretch: its cylinder and the logarithm of the thirty teeth' times round it.

    The reader knows what a car would: the gap (so each tooth's number), the cylinder the camshaft names at the first dead
    centre (`first`), and where the dead centre stands on the wheel -- `offset` teeth wrong where the angle's reference is."""
    period = np.diff(stamp)
    number = tooth[1:]                                    # the tooth that ends each period
    starts = np.flatnonzero(number == 0)                  # the long period, the gap's, ends at tooth 0
    tdc_tooth = int(round(gap / 6.0)) + offset            # tooth 14 ends at the dead centre with the gap 84 deg before it
    order = ORDER[ORDER.index(first):] + ORDER[:ORDER.index(first)]
    out, count = [], 0
    for s in starts:
        for half in (0, 1):
            # the second half's thirty run through the gap's long period: the same for both of its pair, so it goes out
            # with the wheel in their difference
            centre = s + tdc_tooth + 30 * half
            if centre - 14 >= 0 and centre + 16 <= len(period):
                out.append((order[count % 4], count, np.log(period[centre - 14:centre + 16])))
            count += 1
    return out


def triples(ev, weak, strong):
    """`weak` less `strong`, tooth by tooth: each dead centre of `weak` less the mean of `strong`'s a revolution before and
    after it -- the same teeth, so the wheel is gone, and a steady fall of the speed with it."""
    by = {c: {k: y for cyl, k, y in ev if cyl == c} for c in (weak, strong)}
    rows = []
    for k, y in sorted(by[weak].items()):
        a, b = by[strong].get(k - 2), by[strong].get(k + 2)
        if a is not None and b is not None and len(a) == len(y) == len(b):
            rows.append(y - (a + b) / 2)
    return np.array(rows)


def figures(rows, rpm, block=6):
    """before, after, net as rpm, each with its error from blocks of `block` revolutions."""
    if len(rows) < 3 * block:
        return None
    before = rows[:, 9:15].mean(1) - rows[:, 0:6].mean(1)         # the slowing into the dead centre
    after = rows[:, 15:21].mean(1) - rows[:, 24:30].mean(1)       # what is got back after it
    net = rows[:, 18:30].mean(1) - rows[:, 0:12].mean(1)          # slower behind than before: work lost
    out = {}
    for name, v in (("before", -before), ("after", -after), ("net", net)):
        m = len(v) // block
        blocks = v[:m * block].reshape(m, block).mean(1) * rpm
        thirds = [float(np.mean(x)) for x in np.array_split(blocks, 3)]
        # the error from each block against the next: a figure that grows as the speed falls through the stretch is no
        # scatter (a leak is worth four times as much at 1,600 rpm as at 3,000)
        err = float(np.std(np.diff(blocks), ddof=1) / math.sqrt(2 * m))
        out[name] = (float(blocks.mean()), err, thirds)
    return out


def judge(fig, errors=5.0):
    """'weak', 'strong' (the first of the pair) or None: the net figure five errors off nought, one sign in each third."""
    if not fig:
        return None
    mean, err, thirds = fig["net"]
    if err <= 0 or abs(mean) < errors * err:
        return None
    if not all(x * mean > 0 for x in thirds):          # a third at nought has no sign (the audit's A035.6)
        return None
    return "weak" if mean > 0 else "strong"


def read(stamp, tooth, rpm, offset=0, first=1, block=6):
    """Both pairs of one stretch: {(3, 2): figures, (1, 4): figures} and who is called weak, a cylinder or None for each."""
    ev = events(stamp, tooth, offset=offset, first=first)
    out, named = {}, {}
    for a, b in ((3, 2), (1, 4)):
        fig = figures(triples(ev, a, b), rpm, block)
        out[(a, b)] = fig
        verdict = judge(fig)
        named[(a, b)] = a if verdict == "weak" else b if verdict == "strong" else None
    # a weak cylinder leaves a tenth of its figure in the other pair, whose dead centres stand in its wake: of two named,
    # the one under a third of the other is that wake
    if all(named.values()):
        size = {k: abs(out[k]["net"][0]) for k in out}
        small = min(size, key=size.get)
        if size[small] < size[max(size, key=size.get)] / 3:
            named[small] = None
    return out, named


def segments(stamp, tooth, edge_angle, rpm):
    """The ECU's own reading of the same stretch: 180 deg segments from MARK before each dead centre; 3 less 2 and 1 less 4
    in rpm, the wheel's halves cancelling in each pair as on the car."""
    marks = np.arange(-MARK + 360, edge_angle[-1] - 200, 180.0)
    t = np.interp(marks, edge_angle, stamp)               # the mark is a tooth's edge; its error is the same every revolution
    seg = np.diff(t)
    speed = 30.0 / seg * 1e6                              # rpm over the segment that begins at marks[i]
    cyl = [ORDER[(int(round((m + MARK) / 180))) % 4] for m in marks[:-1]]
    out = {}
    for a, b in ((3, 2), (1, 4)):
        d = []
        for i, c in enumerate(cyl):
            if c == a and 2 <= i < len(cyl) - 2 and cyl[i - 2] == b:
                d.append(speed[i] - (speed[i - 2] + speed[i + 2]) / 2)
        out[(a, b)] = (float(np.mean(d)), float(np.std(d, ddof=1) / math.sqrt(len(d)))) if len(d) > 3 else None
    return out


# ---- the audit's pass condition ------------------------------------------------------------------------------------

NULLS = {
    "a wheel out of centre (0.3 deg, teeth 0.08)": dict(wheel=(0.30, 0.08)),
    "a coarse timer (4 us, jitter 3 us)": dict(grain=4.0, jitter=3.0),
    "the brake pressed in the stretch": dict(brake=(4.0, 300.0)),
    "the drag twice as hard": dict(fall=200.0, seconds=6.0),
    "the driveline swinging (road noise)": dict(shuffle=60.0),
    "one bump into the driveline": dict(kick=(4.5, 3.0)),
    "the dead centre two teeth off": dict(offset=2),
    "the dead centre two teeth off the other way": dict(offset=-2),
    "all of it at once": dict(wheel=(0.30, 0.08), grain=4.0, jitter=3.0, brake=(4.0, 300.0), shuffle=60.0, offset=1),
}


def one(seed, leaks=(0, 0, 0, 0), rpm=2400.0, seconds=6.0, swap=False, offset=0, wheel=None, fall=100.0, **kw):
    """One stretch made and read. swap: the camshaft's names a revolution out, every cylinder called by its partner's."""
    rng = np.random.default_rng(seed)
    wh = Wheel(rng, *wheel) if wheel else Wheel(rng)
    stamp, tooth, ang, first = run(rng, rpm=rpm, seconds=seconds, leaks=leaks, wheel=wh, fall=fall, **kw)
    mean = 30e6 * (ang[-1] - ang[0]) / 180.0 / (stamp[-1] - stamp[0])
    if swap:
        first = {1: 4, 4: 1, 2: 3, 3: 2}[first]
    fig, named = read(stamp, tooth, mean, offset=offset, first=first)
    return fig, named, (stamp, tooth, ang, mean)


def passes(seeds=4, leak=1.5, seconds=16.0, out=print):
    """The pass condition, True where it holds: no disturbance alone names a cylinder; a planted leak names its own, and
    the other of the pair once the camshaft's names are exchanged (a revolution out)."""
    ok = True
    out("nothing but a leak may name a cylinder (%d stretches of %.0f s each, 2,400 rpm falling by 100 a second):"
        % (seeds, seconds))
    for name, kw in NULLS.items():
        got = [one(100 + s, **dict(dict(seconds=seconds), **kw)) for s in range(seeds)]
        called = [n for g in got for n in g[1].values() if n]
        worst = max(abs(f["net"][0]) / f["net"][1] for g in got for f in g[0].values())
        out("  %-46s named %d of %d, the net figure at most %.1f errors off nought" % (name, len(called), 2 * seeds, worst))
        ok &= not called
    for inlet in (False, True):
        out("a leak of %.1f to %s (%.1f bar on the gauge for a sound %.1f; %.1f J a cycle at 2,200 rpm):"
            % (leak, "the manifold, an inlet valve's" if inlet else "the crankcase or the exhaust", gauge(leak, inlet=inlet),
               gauge(0), work(leak, 2200, inlet=inlet)))
        for cyl in (1, 2, 3, 4):
            leaks = tuple(leak if c == cyl else 0 for c in (1, 2, 3, 4))
            partner = {1: 4, 4: 1, 2: 3, 3: 2}[cyl]
            got = [one(200 + s, leaks=leaks, seconds=seconds, inlet=inlet)[1] for s in range(seeds)]
            right = sum(cyl in g.values() for g in got)
            wrong = sum(any(n not in (None, cyl) for n in g.values()) for g in got)
            swapped = sum(partner in one(200 + s, leaks=leaks, seconds=seconds, inlet=inlet, swap=True)[1].values()
                          for s in range(seeds))
            out("  in cylinder %d: named %d of %d, another named %d; the names exchanged: its partner %d named %d of %d"
                % (cyl, right, seeds, wrong, partner, swapped, seeds))
            ok &= right == seeds and wrong == 0 and swapped == seeds
    out("PASS" if ok else "FAIL")
    return ok


def reach(out=print):
    """How long an overrun has to be, added up over a drive, for the net figure to stand five errors off nought."""
    leaks = (0.2, 0.4, 0.8, 1.5)
    out("seconds of fuel cut, added up, until a leak in one cylinder stands five errors off nought (3 against 2):")
    out("  a sound cylinder %.1f bar on the gauge; the leaks %s -> %s bar"
        % (gauge(0), " / ".join("%.1f" % x for x in leaks), " / ".join("%.1f" % gauge(x) for x in leaks)))
    out("  the teeth's times from            rpm    error in 1 s   " + "   ".join("leak %.1f" % x for x in leaks))
    for name, grain, jitter in (("the ECU's timer, 1 us", 1.0, 1.0), ("a timer of 4 us", 4.0, 3.0),
                                ("a sound card, edges to 0.3 us", 0.0, 0.3)):
        for rpm in (1600.0, 2200.0, 3000.0):
            start = rpm + 300.0                           # 20 s falling by 30 rpm a second: 300 rpm either side
            null = one(500, rpm=start, seconds=20.0, fall=30.0, grain=grain, jitter=jitter,
                       shuffle=20.0)[0][(3, 2)]["net"]
            err1 = null[1] * math.sqrt(20.0)
            need = []
            for leak in leaks:
                sig = one(501, leaks=(0, 0, leak, 0), rpm=start, seconds=20.0, fall=30.0, grain=0, jitter=0,
                          wheel=(0.0, 0.0))[0][(3, 2)]["net"][0]
                need.append((5 * err1 / abs(sig)) ** 2 if sig else float("inf"))
            out("  %-30s  %5.0f   %5.2f rpm      " % (name, rpm, err1) + "   ".join("%6.0f s" % n for n in need))


def segment_table(out=print):
    """What the ECU's own segments make of a leak: the stretch from MARK before a dead centre holds the weak cylinder's
    saving into it and its loss out of it, which cancel; the speed it leaves behind is in the next cylinder's segment."""
    out("a leak in cylinder 3 on the overrun, in the ECU's 180 deg segments (from %.0f deg before each dead centre) and by"
        % MARK)
    out("the teeth, rpm, no noise:")
    out("  rpm    leak   on the gauge   segments: 3 less 2   1 less 4      teeth, net: 3 against 2   1 against 4")
    for rpm in (1600.0, 2200.0, 3000.0):
        for leak in (0.4, 0.8, 1.5, 3.0):
            fig, _, (stamp, tooth, ang, mean) = one(400, leaks=(0, 0, leak, 0), rpm=rpm + 300, seconds=20.0, fall=30.0,
                                                   grain=0, jitter=0, wheel=(0.0, 0.0))
            seg = segments(stamp, tooth, ang, mean)
            out("  %5.0f  %4.1f   %5.1f bar          %+6.2f        %+6.2f                   %+6.2f         %+6.2f"
                % (rpm, leak, gauge(leak), seg[(3, 2)][0], seg[(1, 4)][0], fig[(3, 2)]["net"][0], fig[(1, 4)]["net"][0]))
    out("In the segments the weak cylinder's own pair reads nought and the other pair carries it: the cylinder that fires")
    out("next (4 behind 3, 1 behind 2, 3 behind 1, 2 behind 4) is the slow one.")


def four_stamps(stamp, tooth, first, frame=0.96, lose=0.03, rng=None):
    """The stretch as release 19's image reads it (`ecu/README.md`, *The crank's teeth on the fuel cut*): of every dead
    centre the time of the nine teeth from 18 deg behind it less the nine up to 18 deg before, added up by cylinder and sent every `frame` s,
    `lose` of the segments missed. {(3, 2): (mean, error), (1, 4): ...}: the first less the second as rpm, from the
    frames' own scatter -- what `tools/teethscan.py` makes of the page."""
    period = np.diff(stamp)
    starts = np.flatnonzero(tooth[1:] == 0)
    order = ORDER[ORDER.index(first):] + ORDER[:ORDER.index(first)]
    ev, count = [], 0
    for s in starts:
        for half in (0, 1):
            centre = s + 14 + 30 * half
            if centre - 14 >= 0 and centre + 16 <= len(period):
                y = period[centre - 14:centre + 16]
                ev.append((stamp[centre], order[count % 4], y[18:27].sum() - y[3:12].sum(), y[3:27].sum() / 24))
            count += 1
    out = {}
    for a, b in ((3, 2), (1, 4)):
        rows, acc, k = [], {a: [0, 0.0, 0.0], b: [0, 0.0, 0.0]}, 0
        for at, cyl, net, tooth_us in ev:
            if cyl in acc and (rng is None or rng.random() > lose):
                acc[cyl][0] += 1
                acc[cyl][1] += net
                acc[cyl][2] += tooth_us
            if (at - ev[0][0]) / 1e6 > (k + 1) * frame:
                k += 1
                if acc[a][0] and acc[b][0]:
                    us = (acc[a][2] / acc[a][0] + acc[b][2] / acc[b][0]) / 2
                    rows.append((acc[a][1] / acc[a][0] - acc[b][1] / acc[b][0]) / (9 * us) * 1e6 / us)
                acc = {a: [0, 0.0, 0.0], b: [0, 0.0, 0.0]}
        v = np.array(rows)
        out[(a, b)] = (float(v.mean()), float(v.std(ddof=1) / math.sqrt(len(v)))) if len(v) > 2 else None
    return out


def ecu_table(out=print):
    """What the image's four stamps a segment keep of the thirty teeth' reading: the same stretches read both ways."""
    out("a leak in cylinder 3, 20 s of overrun falling through the speed, the ECU's timer; 3 against 2, the figure over")
    out("its error -- by the thirty teeth (`read`) and by release 19's four stamps a segment (`four_stamps`):")
    out("  rpm    leak   on the gauge   thirty teeth   four stamps   seconds of the cut for five errors, four stamps")
    for rpm in (1600.0, 2200.0):
        for leak in (0.2, 0.4, 0.8, 1.5):
            a, b = [], []
            for seed in (500, 501, 502):
                rng = np.random.default_rng(seed)
                stamp, tooth, _, first = run(rng, rpm=rpm + 300, seconds=20.0, leaks=(0, 0, leak, 0), wheel=Wheel(rng),
                                             fall=30.0, shuffle=20.0)
                fig = read(stamp, tooth, rpm, first=first)[0][(3, 2)]["net"]
                mean, err = four_stamps(stamp, tooth, first, rng=rng)[(3, 2)]
                a.append(fig[0] / fig[1])
                b.append(mean / err)
            a, b = float(np.mean(a)), float(np.mean(b))
            out("  %5.0f  %4.1f   %5.1f bar        %5.1f          %5.1f         %s"
                % (rpm, leak, gauge(leak), a, b, "%4.0f s" % (20 * (5 / b) ** 2) if b > 0.5 else "   --"))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("pass")
    sub.add_parser("reach")
    sub.add_parser("segments")
    sub.add_parser("gauge")
    sub.add_parser("ecu")
    a = p.parse_args(argv)
    if a.cmd == "pass":
        return 0 if passes() else 1
    if a.cmd == "reach":
        reach()
    elif a.cmd == "segments":
        segment_table()
    elif a.cmd == "ecu":
        ecu_table()
    else:
        print("leak   on the gauge at 250 rpm   J a cycle lost on the overrun at 1,600 / 2,200 / 3,000 rpm; to the manifold")
        for leak in (0, 0.2, 0.4, 0.8, 1.5, 3.0):
            print("%4.1f   %5.1f bar                 %4.1f / %4.1f / %4.1f        %4.1f / %4.1f / %4.1f"
                  % (leak, gauge(leak), *(work(leak, r) for r in (1600, 2200, 3000)),
                     *(work(leak, r, inlet=True) for r in (1600, 2200, 3000))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
