"""A twin of this car's warm idle, to be asked before the car is: *if the ECU
were changed like this, what would the idle do?*

    python tools/idletwin.py ask --curves 0.5                 # the stabiliser's two curves at half their slope
    python tools/idletwin.py ask --fresh 0.23 --tooth 0.23 --cap 4.6        # the crank's last tooth heard, C42's law
    python tools/idletwin.py ask --swing 6/4 --spark 3 --target 820
    python tools/idletwin.py score [--write]                  # every image already driven, asked and set against the car
    python tools/idletwin.py fit [--write]                    # the burn's own scatter by capture and by the spark
    python tools/idletwin.py measure CAPTURE... [--image NAME --write]    # a capture's own figures; --write: into the table
    python tools/idletwin.py referee IMAGE                    # this twin against the real program on ecu/m59loop.py, the same burns

**What it is.** The engine of `ecu/m59loop.py` (`CAR`: what the recordings
say of it), a stroke in fifteen steps, and the ECU's own rules for the warm
idle written out: the stabiliser that fires by time (`ecu/README.md`, its
two curves), the map's spark, the lambda controller, the air regulator,
each at its own pace and as late as the ECU is. An hour of idling takes
some seconds. The rules are held to the real program, run at the car's own
pace, stroke by stroke on the same burns (`referee`).

**What it may be asked** is a change of those rules at a standing, warm
idle with the A/C off. Every answer says where it stands -- *inside* what
this car has driven, *outside* it, or a rule this car has *never run* --
and how far the twin was off when it was asked what was already known
(`score`). It answers for the four cylinders levelled: what the fuel's
split does to them is `ecu/cylfuel.py predict`'s. It knows nothing of a
cold engine, of the arrival at a standstill, of driving, of the engine's
loads (the fan, the alternator), nor of what a leaner mixture or a warmer
day does to a burn.

The figures come from `docs/engine-health/idle-twin.json`. No image is
needed, but for `referee`, which runs the owner's, with the desk's side file
beside it (`m59loop.owned`).
"""
import argparse
import cmath
import json
import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))

import m59loop  # noqa: E402
from m59loop import CAR, MARK, ORDER, PRESSURE, RT, STOICH, SWEPT  # noqa: E402

TABLE = os.path.join(HERE, "..", "docs", "engine-health", "idle-twin.json")
UNIT = 0.75                         # deg of the crank a unit of the spark map
NODE = 12                           # deg a step of a stroke
NODES = 180 // NODE
WHEEL = 0.785                       # rpm the crank wheel's own error puts on 1 and 4 (less) and on 2 and 3 (more)
DEADBAND = 3.0                      # rpm, IdleHealth's
TOOTH_OVER = 6.0                    # rpm the crank stands over the half turn's mean at the mark, here (the car: 10)
TOOTH_ERROR = 0.9                   # rpm, the last tooth's own: with it the tooth knows of the next half turn what it does on the car
SEGMENT = 114                       # deg after the mark at which the ECU's misfire detection ends a segment of 180 (ecu/README.md, *Misfire detection*)
ROUGH = 2.0 ** 38                   # the ECU's roughness, units: this x (t4 - t3 - (t6 - t2) / 4) / t3 ** 3, the segments' times in us
COUNTED = 4.0                       # units from which a warm idle's evaluation is counted a misfire (the map at 800 rpm, load 24)

# ---- the ECU's rules -------------------------------------------------------
#: The stabiliser's factor by how many tens of rpm the speed is from the
#: target, at 0 1 2 4 8 16 (`ecu/README.md`: the tables at 0xA9E3, under
#: it, and 0xA9D5, at and over it; eight bytes of axis stand before each
#: six); the time is 12500/target x the map's value x factor/128.
UNDER = (128, 125, 122, 119, 115, 108)
OVER = (128, 130, 133, 137, 141, 143)
AXIS = (0, 1, 2, 4, 8, 16)


def curve(six):
    """The factor for 0 to 16 tens of rpm, between its points as the ECU
    has it."""
    out = []
    for c in range(17):
        i = max(j for j, x in enumerate(AXIS) if x <= c)
        if i == 5:
            out.append(float(six[5]))
        else:
            out.append(six[i] + (six[i + 1] - six[i]) * (c - AXIS[i]) / (AXIS[i + 1] - AXIS[i]))
    return out


def regulator(image=None):
    """The air regulator every 20 ms, by tens of rpm from the target: what
    its sum loses over it and gains under it, and the part that comes and
    goes with the speed. To 70 rpm off as `ecu/README.md` has them (*The
    idle's spark stabiliser and its air regulator*), farther than a warm
    idle goes; from an image, the whole of them."""
    if image is None:
        on = lambda *eight: list(eight) + [eight[-1]] * 8                   # noqa: E731
        less, more, less_now, more_now = (on(0, 0, 0, 1, 1, 2, 2, 2), on(0, 1, 5, 11, 23, 31, 40, 49),
                                          on(0, 0, 0, 1, 2, 3, 4, 5), on(0, 0, 1, 1, 2, 2, 3, 3))
    else:
        t = lambda a, n: list(image[a:a + n])                               # noqa: E731
        by = t(0x813E, 16)
        less, more, less_now, more_now = (t(0x810E, 16), t(0x811E, 16), t(0x812E, 16),
                                          [by[min(c // 2, 15)] for c in range(16)])
    return dict(less=less, more=more, less_now=[128 * x for x in less_now], more_now=[128 * x for x in more_now])


def scaled(six, by):
    """The six with their slope `by` times as steep, as whole numbers."""
    return tuple(int(math.floor(128 + (x - 128) * by + 0.5)) for x in six)


def rules(**k):
    """The rules of the warm idle: today's (releases 2 to 11), or with some
    of them other.

    spark     deg before the dead centre that the map gives the stabiliser at the target: one figure, or steps
              [[from rpm, deg], ..]
    under, over   the stabiliser's six factors each
    target    rpm
    swing     the lambda controller's ramp and jump
    fresh     deg a rpm of the half turn just ended less the one before, taken as the spark is set
    tooth     deg a rpm of the last tooth's speed less the half turn just ended (its steady part taken off)
    cap       the most those two together may move the spark, deg
    older     the fuel's quantity decided a half turn earlier than it is
    wait, mask    the lambda controller's: the hold on one side (a hundredth of a second; lean below nought) and the
              time after a crossing in which none is looked for
    threshold the front probe's voltage the controller takes for rich from, mV (`0x71A9`; in no image other)

    `fresh` and `tooth` are release 12's (0.23 each, the cap 4.6); `older` is in no image yet.
    """
    r = dict(spark=12.75, under=UNDER, over=OVER, target=780, swing=(6, 20), fresh=0.0, tooth=0.0, cap=9.0,
             older=False, wait=-10, mask=53, threshold=435)
    unknown = set(k) - set(r)
    if unknown:
        raise TypeError(f"no such rule: {', '.join(sorted(unknown))}")
    r.update(k)
    return r


def stepped(value):
    """A figure, or its steps by engine speed, as a function of the speed."""
    if isinstance(value, (int, float)):
        return lambda rpm: value
    steps = sorted((float(a), float(b)) for a, b in value)

    def at(rpm):
        got = steps[0][1]
        for a, b in steps:
            if rpm >= a:
                got = b
        return got
    return at


def timed(rule, rpm):
    """Where the stabiliser fires at a steady speed, deg before the dead centre."""
    d5 = int(rule["target"]) // 10
    e = int(rpm / 10) - d5
    f = curve(rule["over"])[min(e, 16)] if e >= 0 else curve(rule["under"])[min(-e, 16)]
    time = 12500 // d5 * (MARK - stepped(rule["spark"])(rpm)) / UNIT * f / 128
    return MARK - time * 6e-6 * rpm


# ---- the engine, fifteen steps a stroke ------------------------------------
def _works(moving={}):
    """The work from the mark to each step of a stroke, J a unit of each
    cause: the trapped charge of the cylinder firing, the manifold's
    pressure, what does not change, the burn of this stroke and of the one
    before, the speed squared."""
    if moving:
        return moving["it"]
    s = m59loop.strokes()
    sums = [0.0] * 6
    out = [[0.0] for _ in sums]
    per = NODE // m59loop.STEP
    for n in range(180 // m59loop.STEP):
        for start, who in ((-MARK, "now"), (180 - MARK, "before"), (-MARK - 180, "next"), (-MARK + 360, "after")):
            phi = start + n * m59loop.STEP
            if phi >= 360:
                phi -= 720
            kind, over, dv, burnt, up = s[(phi + 360) // m59loop.STEP]
            if kind != "out":
                sums[2] -= PRESSURE * dv * 1e3
            if kind == "in":
                sums[1] += dv * 1e3
            elif kind == "shut":
                sums[0 if who == "now" else 1] += over * dv * 1e3
                if who == "now":
                    sums[3] += burnt
                elif who == "before":
                    sums[4] += burnt
            sums[5] += up * math.radians(m59loop.STEP)
        if (n + 1) % per == 0:
            for o, v in zip(out, sums):
                o.append(v)
    moving["it"] = out
    return out


def run(rule, seconds, seed=1, engine=None, air=None, settle=30.0, burns=None, mixtures=None, lambda_on=True,
        begin=None, luck=None, steps=None):
    """Idle for `seconds` by `rule`: a list of strokes (time, cylinder, the
    rpm of its half turn, spark, work, lambda, controller %, air g/s,
    charge mg). `engine`: figures of `CAR` to be other; `air`:
    `regulator()`'s tables.

    The same seed gives every burn the same luck whatever the rule, so two
    rules are told apart on the same burns. `burns`: each burn's scatter
    given instead of a random one; `mixtures`: each burn's lambda; `begin`:
    the state to begin from (`referee`).

    `luck`: the burn's scatter by its conditions, which the twin itself
    has as one figure -- `luck(cylinder, the controller % as the burn's
    fuel was reckoned, three half turns before it)` gives (what the burn's
    scatter is multiplied by, what the falls' share is): the draws stay
    the same, so the same seed is still the same luck (`lab/calm.py`).
    The probe's rich voltage is `engine`'s `probe_span` over its 90 mV,
    640 unless given.

    `steps`: a list that is given the time at the end of every step of
    12 deg, fifteen a stroke from the very first one, the settling's
    included -- what `roughness()` makes the ECU's own reading of."""
    q = {**CAR, **(engine or {})}
    Agas, Aman, Astill, Bnow, Bbefore, Aspeed = _works()
    exp, sqrt, pi = math.exp, math.sqrt, math.pi
    rng = random.Random(seed)
    g_burn, g_slow, g_mix, g_probe, g_fall, g_loose, g_tooth = (random.Random(rng.getrandbits(64)) for _ in range(7))
    loose = q["loose"] * q["whole"] / sqrt(NODES)
    push = [0.0] * (NODES + 1)
    km, pm = q["eta_v"] * SWEPT / RT, RT / q["vman"]
    p_res, J2, d = q["p_res"], 2 / q["J"], math.radians(NODE)
    work, m0, cs, adv0, bend, bend0 = (q[k] for k in ("work", "m0", "cs", "adv0", "bend", "bend0"))
    scatter = q["scatter"] if isinstance(q["scatter"], (tuple, list)) else (q["scatter"],) * 4
    sigma = [x * q["sigma"] for x in scatter]
    depth = [x * q["fall_depth"] for x in scatter]
    offs, share, prior, prior_m = q["offs"], q["fall"], q["prior"], q["prior_m"]
    last = [0.0] * 4
    step_s = 30 / 795
    ka, kb = exp(-step_s / q["slow_t"]), exp(-step_s / q["mid_t"])
    sa, sb = q["slow"] * sqrt(1 - ka * ka), q["mid"] * sqrt(1 - kb * kb)
    kc = exp(-step_s / q["mixs_t"])
    sc = q["mixs"] * sqrt(1 - kc * kc)
    mixn, film, wa = q["mixn"], q["film"], 1 - exp(-4 * step_s / q["film_t"])
    slope, quad = q["lam_slope"], q["lam_quad"]
    # the ECU
    D5 = int(rule["target"]) // 10
    unit = 12500 // D5
    spark, under, over = stepped(rule["spark"]), curve(rule["under"]), curve(rule["over"])
    fresh, by_tooth, cap = rule["fresh"], rule["tooth"], rule["cap"]
    ramp, jump = rule["swing"]
    older, wait, mask = rule["older"], rule["wait"], rule["mask"]
    threshold, span = rule.get("threshold", 435), q.get("probe_span", 640.0)
    ctls = [0.0] * 3                    # the controller at the last three marks, the newest last
    air = air or regulator()
    less, more, less_now, more_now = air["less"], air["more"], air["less_now"], air["more_now"]
    K = q["K"]
    # where it all begins
    flow0 = flow = want = 2.76
    w = 795 * pi / 30
    p = flow * 1e3 * step_s / km + p_res
    T = T1 = pi / w
    integral = 0.0
    charge = [km * (p - p_res)] * 4
    load = flow * T * 1e3
    fuel, wall = [load / STOICH] * 8, [load / STOICH] * 4
    tick, passes = 0.0, 0
    cee = None
    armed = on = False
    if begin:
        w, p, flow0, flow, integral, cee, tick = (begin[k] for k in ("w", "p", "flow0", "flow", "integral", "cee", "tick"))
        want, T = flow, pi / w
        T1, armed, on = T, True, True
        charge = [km * (p - p_res)] * 4
        load = flow * T * 1e3
        fuel, wall = [load / STOICH] * 8, [load / STOICH] * 4
    tooth = 6 / (w * 180 / pi) * 1e6
    count = 0.0
    ctl = 0.0
    rich, masked, waiting, first, left = True, 0, False, False, 0
    gas, here, mv = 1.0, 1.0, 450.0
    packets, seen = [], 0
    a_gas, a_mv, a_flow = 1 - exp(-0.01 / q["mix"]), 1 - exp(-0.01 / q["plag"]), 1 - exp(-0.02 / q["lag"])
    width, delay = q["width"], q["delay"]
    slow = mid = mix = 0.0
    mean = None
    v1 = v2 = 795.0
    Wb = Wx = 0.0
    t, k, out = 0.0, 0, []
    end = seconds + settle
    friction, f_slope = q["fric"], q["fric_slope"]
    al_s, al_n, al_f, al_k = q["al_s"], q["al_n"], q["al_f"], q["al_k"]
    while t < end:
        c = k % 4
        # the ECU's passes since the last mark: they know the half turn before the one just ended
        r = 30 / T1
        while tick <= t:
            tick += 0.01
            passes += 1
            tens = int(r / 10)
            while seen < len(packets) and packets[seen][0] <= tick:
                here = packets[seen][1]
                seen += 1
            gas += (here - gas) * a_gas
            z = (1 - gas) / width
            mv += ((90 + span / (1 + exp(-z)) if -40 < z < 40 else 90.0 + span if z > 0 else 90.0) - mv) * a_mv
            if lambda_on:
                crossing = False
                if masked:
                    masked -= 1
                else:
                    now = mv >= threshold
                    if now != rich:
                        crossing, masked, rich = True, mask, now
                        if not waiting and wait > 0 and rich:
                            waiting, first, left = True, True, wait
                        elif not waiting and wait < 0 and not rich:
                            waiting, first, left = True, False, -wait
                if waiting and left:
                    left -= 1
                    move = 0
                elif waiting:
                    waiting = False
                    move = 16 * jump if first == rich else ramp
                else:
                    move = 16 * jump if crossing else ramp
                count = min(max(count + (-move if rich else move), -8192), 8192)
                ctl = count / 32768
            if passes & 1:
                e = tens - D5
                if e >= 0:
                    x = e if e < 15 else 15
                    integral -= less[x]
                    now_part = -less_now[x]
                    armed = True
                    f = over[e if e < 16 else 16]
                else:
                    e = -e
                    x = e if e < 15 else 15
                    integral += more[x]
                    now_part = more_now[x]
                    on = on or armed
                    f = under[e if e < 16 else 16]
                want = flow0 + K * (integral + now_part)
                flow += (want - flow) * a_flow
                if on:
                    cee = unit * (MARK - spark(r)) / UNIT * f / 128
        # this stroke: from the mark to the dead centre
        if loose:
            x = 0.0
            for j in range(1, 16):
                x += g_loose.gauss(0, loose)
                push[j] = x
        w0, pc = w * w, charge[c] / km + p_res
        f0 = friction + f_slope * (w * 30 / pi - 780)
        ww, tt, sp = w, 0.0, None
        if cee is None:
            sp = spark(r)
        else:
            due = cee
            if fresh or by_tooth:
                x = fresh * (v1 - v2) + by_tooth * (w * 30 / pi - v1 - TOOTH_OVER + g_tooth.gauss(0, TOOTH_ERROR))
                due += min(max(x, -cap), cap) / (6 * rule["target"]) * 1e6
            due = min(max(due, 8 * tooth), 14 * tooth) * 1e-6
        for j in range(1, 7):
            w2 = sqrt(w0 + J2 * (pc * Agas[j] + p * Aman[j] + Astill[j] + Wb * Bbefore[j] + w0 * Aspeed[j]
                                 - f0 * j * d + push[j]))
            dt = 2 * d / (ww + w2)
            if sp is None and tt + dt >= due:
                sp = MARK - NODE * (j - 1) - NODE * (due - tt) / dt
            tt += dt
            if steps is not None:
                steps.append(t + tt)
            ww = w2
        if sp is None:
            sp = -(due - tt) * ww * 180 / pi
        # the burn
        m = charge[c]
        f = fuel[k % 8]
        lam = m / STOICH / f if f > 0.1 else 9.0
        if sc:
            mix = mix * kc + g_mix.gauss(0, sc)
            lam *= 1 + mix
        if mixtures is not None:
            lam = mixtures[k] if k < len(mixtures) else 1.0
        x = 1 / lam
        rich_ = 1 + slope * (x - 1) - quad * (x - 1) ** 2 if 0.75 < x < 1.35 else 0.0
        if burns is not None:
            n, short = burns[k] if k < len(burns) else (0.0, 0.0)
        else:
            slow = slow * ka + g_slow.gauss(0, sa)
            mid = mid * kb + g_slow.gauss(0, sb)
            n = g_burn.gauss(0, sigma[ORDER[c]]) + slow + mid
            falls, short = g_fall.random(), math.log(1 - g_fall.random()) * depth[ORDER[c]]
            if luck is None:
                falls = falls < share
            else:
                wider, oftener = luck(ORDER[c] + 1, 100 * ctls[0])
                n *= wider
                falls = falls < share * oftener
            short = short if falls else 0.0
        n += prior * exp(min((107 - m) / prior_m, 0.0)) * last[c]
        last[c] = n + short
        mean = sp if mean is None else mean + (sp - mean) / 64
        x = adv0 - sp
        eff = exp(-0.5 * cs * x * x)
        if sp > bend0:
            eff *= 1 - bend * (sp - bend0) ** 2
        x = adv0 - mean
        usual = exp(-0.5 * cs * x * x)
        if mean > bend0:
            usual *= 1 - bend * (mean - bend0) ** 2
        a = work * (m - m0) * rich_
        o = offs[ORDER[c]]
        W = a * eff * (1 + o + n + short)
        if W <= 0:
            W = Wn = Ws = Wf = Wnoise = 0.0
        else:
            Wn = a * usual * (1 + o)
            Ws = a * (eff - usual) * (1 + o)
            Wf = a * eff * short
            Wnoise = W - Wn - Ws - Wf
        packets.append((t + tt + step_s + delay, lam * (1 + g_probe.gauss(0, mixn)) if mixn else lam))
        if len(packets) > 4096:
            del packets[:seen]
            seen = 0
        # from the dead centre to the next mark
        turn_on = al_k * (9.6 - sp)
        s_at, n_at, f_at = ((x + turn_on + MARK) / NODE - 0.5 for x in (al_s, al_n, al_f))
        shut_at = 0.0
        for j in range(7, 16):
            x = j - s_at
            e = (pc * Agas[j] + p * Aman[j] + Astill[j] + Wn * Bnow[j] + Wb * Bbefore[j] + w0 * Aspeed[j]
                 - f0 * j * d + push[j])
            if x > 0 or j == 15:
                e += Ws * (x if x < 1 and j < 15 else 1)
            x = j - n_at
            if x > 0 or j == 15:
                e += Wnoise * (x if x < 1 and j < 15 else 1)
            x = j - f_at
            if Wf and (x > 0 or j == 15):
                e += Wf * (x if x < 1 and j < 15 else 1)
            w2 = w0 + J2 * e
            w2 = sqrt(w2) if w2 > 100 else 10.0
            tt += 2 * d / (ww + w2)
            if steps is not None:
                steps.append(t + tt)
            if j == 10:
                shut_at = tt
            ww = w2
        tooth = 6 * pi / 180 / ww * 1e6
        # the air: the next cylinder shuts at 114 deg of this half turn
        got = max(km * (p + flow * 1e3 * shut_at * pm - p_res), 1.0)
        p += flow * 1e3 * tt * pm - got * pm
        charge[(k + 1) % 4] = got
        T1, T = T, tt
        t += tt
        before = load
        load += 0.2 * (flow * tt * 1e3 - load)
        u = (before if older else load) / STOICH * (1 + ctl)
        i = (k + 3) % 4
        wall[i] += (u - wall[i]) * wa
        fuel[(k + 3) % 8] = (1 - film) * u + film * wall[i]
        if t > settle:
            out.append((t, ORDER[c] + 1, 30 / tt, sp, W, lam, 100 * ctl, flow, m))
        v2, v1 = v1, 30 / tt
        Wb, w = Wn, ww
        ctls.append(ctl)
        del ctls[0]
        k += 1
    return out


# ---- what an idle comes to -------------------------------------------------
BANDS = (("wander", 0.05, 0.5), ("swing", 0.5, 1.2), ("middle", 1.2, 2.0), ("quick", 2.0, 4.0))
ORDERS = 12                         # the half turns a stroke is foretold from
BLOCK = 400                         # strokes over which the four are levelled
WINDOW = 256                        # firings IdleHealth is a mean of
WEAK, FALL = 8.0, 10.0              # rpm: under what was foretold; from one half turn to the next
#: What `figures` gives, in the order it is printed, with its words.
FIGURES = (("health", "IdleHealth, the four levelled"), ("high", "... its highest twentieth"),
           ("step", "half turn to half turn, rpm"), ("scatter", "what no forecast has, rpm"),
           ("swing", "the slow swing, 0.5-1.2 Hz, rpm"), ("wander", "slower than that, rpm"),
           ("middle", "1.2-2 Hz, rpm"), ("quick", "2-4 Hz, rpm"),
           ("falls", "falls over 10 rpm, a thousand"), ("weak", "8 rpm under the forecast, a thousand"))


def levelled(v, cyl):
    """The speeds less each cylinder's own mean, block by block."""
    out = [0.0] * len(v)
    for a in range(0, len(v), BLOCK):
        b = min(a + BLOCK, len(v))
        got = {}
        for i in range(a, b):
            got.setdefault(cyl[i], []).append(v[i])
        mean = {c: sum(x) / len(x) for c, x in got.items()}
        for i in range(a, b):
            out[i] = v[i] - mean[cyl[i]]
    return out


def foretold(runs, order=ORDERS):
    """The forecast of a speed from the `order` before it, its weights
    fitted to all the runs, and every surprise: (weights, surprises)."""
    r = [0.0] * (order + 1)
    n = sum(map(len, runs))
    for x in runs:
        for j in range(order + 1):
            r[j] += sum(a * b for a, b in zip(x[j:], x)) / n
    a, left = [], r[0]
    for m in range(1, order + 1):                       # Levinson's recursion
        k = (r[m] - sum(a[i] * r[m - 1 - i] for i in range(m - 1))) / left
        a = [x - k * y for x, y in zip(a, reversed(a))] + [k]
        left *= 1 - k * k
    off = []
    for x in runs:
        for i in range(order, len(x)):
            off.append(x[i] - sum(w * y for w, y in zip(a, reversed(x[i - order:i]))))
    return a, off


def fft(x):
    n = len(x)
    if n == 1:
        return x
    e, o = fft(x[::2]), fft(x[1::2])
    turn = [cmath.rect(1, -2 * math.pi * k / n) * o[k] for k in range(n // 2)]
    return [a + b for a, b in zip(e, turn)] + [a - b for a, b in zip(e, turn)]


def swings(runs, dt, n=1024):
    """The speed's rms in each of `BANDS`, rpm."""
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / n) for i in range(n)]
    scale = 2 * dt / sum(x * x for x in window)
    power, count = [0.0] * (n // 2), 0
    for x in runs:
        for a in range(0, len(x) - n + 1, n // 2):
            part = x[a:a + n]
            mean = sum(part) / n
            got = fft([(v - mean) * w for v, w in zip(part, window)])
            for k in range(n // 2):
                power[k] += abs(got[k]) ** 2
            count += 1
    if not count:
        return {name: None for name, _, _ in BANDS}
    df = 1 / (n * dt)
    return {name: math.sqrt(sum(p for k, p in enumerate(power) if lo <= k * df < hi) / count * scale * df)
            for name, lo, hi in BANDS}


def grades(runs):
    """IdleHealth's rule over every `WINDOW` firings, one every 64."""
    out = []
    for x in runs:
        s = [0.0]
        for a, b in zip(x, x[1:]):
            s.append(s[-1] + max(0.0, abs(b - a) - DEADBAND) * 50 / WINDOW)
        out += [s[i + WINDOW] - s[i] for i in range(0, len(s) - WINDOW, 64)]
    return out


def figures(runs):
    """What some stretches of idling come to; each a list of (rpm of the
    half turn, cylinder). The four levelled, but for `shown`:

    rpm      the mean speed
    step     from one half turn to the next, sd
    health   IdleHealth's own rule on it, the crank wheel's error left in (the display, in whole figures, adds some five)
    high     what its value over 256 firings is over for one twentieth of the time
    shown    the same rule with the cylinders as they are
    scatter  what a half turn misses its forecast by, sd
    weak     half turns more than 8 rpm under their forecast, a thousand
    falls    half turns more than 10 rpm under the one before, a thousand
    wander, swing, middle, quick    the speed's rms at 0.05-0.5, 0.5-1.2, 1.2-2 and 2-4 Hz
    """
    raw = [[v for v, _ in r] for r in runs]
    flat = [levelled([v for v, _ in r], [c for _, c in r]) for r in runs]
    n = sum(map(len, raw))
    mean = sum(map(sum, raw)) / n
    step = [b - a for x in flat for a, b in zip(x, x[1:])]
    wheel = [[x + (-WHEEL if c in (1, 4) else WHEEL) for x, (_, c) in zip(f, r)] for f, r in zip(flat, runs)]
    by_wheel, as_is = sorted(grades(wheel)), grades(raw)
    _, off = foretold(flat)
    out = dict(strokes=n, rpm=mean, step=statistics.pstdev(step), health=statistics.fmean(by_wheel),
               high=by_wheel[int(0.95 * len(by_wheel))], shown=statistics.fmean(as_is),
               scatter=statistics.pstdev(off), weak=1000 * sum(x < -WEAK for x in off) / len(off),
               falls=1000 * sum(x < -FALL for x in step) / len(step))
    out.update(swings(flat, 30 / mean))
    return out


def roughness(steps, strokes):
    """The ECU's own roughness of each of `strokes` (`run()`'s list, the
    last of those whose `steps` it filled), in the ECU's units; None for
    a stroke whose evaluation is not whole yet.

    As the listing has it (`0x2211C`; ecu/README.md, *Misfire
    detection*): the crank's time over 180 deg from `SEGMENT` after one
    mark to `SEGMENT` after the next is a segment; a stroke's roughness
    is its own segment less the one before, less a quarter of what the
    segment two after it has over the one two before it, over the
    cube of the one before. A fall that stays so reads three quarters of
    itself, one the next two strokes make good all of it."""
    at, part = divmod(SEGMENT, NODE)
    whole = len(steps) // NODES
    edge = []                           # the segment's end after each stroke's mark, us
    for s in range(whole):
        i = NODES * s + at - 1
        a = steps[i] if i >= 0 else 0.0
        edge.append((a + (steps[i + 1] - a) * part / NODE) * 1e6 if i + 1 < len(steps) else None)
    first = whole - len(strokes)
    out = []
    for s in range(first, whole):
        e = edge[s - 2:s + 4] if s >= 2 else []
        if len(e) < 6 or None in e:
            out.append(None)
            continue
        t2, t3, t4, _, t6 = (b - a for a, b in zip(e, e[1:]))
        out.append(ROUGH * (t4 - t3 - (t6 - t2) / 4) / t3 ** 3)
    return out


def read(roughs):
    """What the ECU would make of some runs, each a list of (`roughness()`,
    cylinder): the roughness's scatter about each cylinder's own mean, in
    units, and the evaluations `COUNTED` and more over that mean, a
    thousand -- the four taken as level, as the trim holds them."""
    off = []
    for r in roughs:
        mean = {c: statistics.fmean(v for v, k in r if k == c and v is not None) for c in {k for _, k in r}}
        off += [v - mean[c] for v, c in r if v is not None]
    return dict(rough=statistics.pstdev(off), counted=1000 * sum(x >= COUNTED for x in off) / len(off))


def twin(rule, seconds=1200, seeds=(1, 2, 3), engine=None, air=None):
    """The figures of the twin idling by `rule`, one set a seed; `rough`
    and `counted` among them, the ECU's own reading (`read()`)."""
    out = []
    for s in seeds:
        steps = []
        got = run(rule, seconds, seed=s, engine=engine, air=air, steps=steps)
        f = figures([[(r[2], r[1]) for r in got]])
        f.update(read([list(zip(roughness(steps, got), (r[1] for r in got)))]))
        f["spark"] = statistics.fmean(r[3] for r in got)
        f["air"] = statistics.fmean(r[7] for r in got)
        out.append(f)
    return out


def middle(sets, weights=None):
    """The mean of several sets of figures, figure by figure."""
    w = weights or [1] * len(sets)
    return {k: sum(x * s[k] for x, s in zip(w, sets)) / sum(w) for k in sets[0]}


# ---- the car's own ---------------------------------------------------------
WARM, STAND_S, SETTLED_S = 90.0, 60.0, 3.0      # deg C of the oil; s a stretch has to last; s left out as it begins


def stretches(capture):
    """The warm standing idles of a `weakcontext.Capture`, the A/C off, no
    injector cut, each `STAND_S` and longer: lists of (rpm, cylinder)."""
    out = []
    for r in capture.runs:                          # named by the camshaft's mark
        part, t0, last = [], None, None
        for i in range(1, len(r) + 1):
            t = r.T[i] if i < len(r) else None
            if (t is not None and 700 < r.R[i] < 900 and not r.cut[i] and (capture.oil.at(t) or 0) >= WARM
                    and not capture.ac_between(t - 1, t + 1) and (t0 is None or t - last < 0.12)):
                t0 = t if t0 is None else t0
                if t >= t0 + SETTLED_S:
                    part.append((r.R[i], r.cyl(i)))
                last = t
            elif t0 is not None:
                if last - t0 - SETTLED_S >= STAND_S:
                    out.append(part)
                part, t0 = [], None
    return out


def measure(path):
    """The figures of a capture's warm standing idle, or None."""
    import weakcontext
    runs = stretches(weakcontext.Capture(path))
    return figures(runs) if runs else None


def kept(path=TABLE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def keep(table, path=TABLE):
    """An image, a capture, a figure's misses to a line."""
    d = lambda x: json.dumps(x, ensure_ascii=False)                         # noqa: E731
    parts = ["%s: {\n%s\n}" % (d(k), ",\n".join(f" {d(a)}: {d(b)}" for a, b in v.items())) for k, v in table.items()]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(parts) + "\n}\n")


def driven(table):
    """{image: (its rule, its captures' figures as one, the captures)}. An
    image's entry has what of `rules()` is its own, and how it is fuelled."""
    out = {}
    for name, x in table["images"].items():
        caps = [c for c, f in table["captures"].items() if f["image"] == name]
        if caps:
            sets = [{k: v for k, v in table["captures"][c].items() if k != "image"} for c in caps]
            rule = rules(**{k: tuple(v) if k in ("swing", "under", "over") else v for k, v in x.items() if k != "fuel"})
            out[name] = rule, middle(sets, [f["strokes"] for f in sets]), caps
    return out


TODAY = "release 10"                # the image whose rules and captures are "today" (release 11 idles by the same)


# ---- the burn's own scatter ------------------------------------------------
def burn_for(rule, wanted, seconds=600, seeds=(1,), air=None):
    """The burn's scatter (`CAR`'s `scatter`) with which the twin by `rule`
    has what no forecast has (`scatter`, rpm) as `wanted`, a list; and the
    mean spark: its square goes with the burn's, a little of it stays."""
    a, b = (middle(twin(rule, seconds, seeds, engine={"scatter": x}, air=air)) for x in (0.8, 1.3))
    k = (b["scatter"] ** 2 - a["scatter"] ** 2) / (1.3 ** 2 - 0.8 ** 2)
    rest = a["scatter"] ** 2 - k * 0.8 ** 2
    return [math.sqrt(max(w * w - rest, 0.01) / k) for w in wanted], (a["spark"] + b["spark"]) / 2


def line(points):
    """{image: (spark, burn, how it is fuelled)}: the burn by the spark, one
    slope for all and a level for each way the four are fuelled: (each
    level at 10 deg, the slope of ln, the images' own sd round it)."""
    groups = {}
    for spark, burn, fuel in points.values():
        groups.setdefault(fuel, []).append((spark - 10, math.log(burn)))
    mid = {g: (statistics.fmean(p[0] for p in ps), statistics.fmean(p[1] for p in ps)) for g, ps in groups.items()}
    xy = [(x - mid[g][0], y - mid[g][1]) for g, ps in groups.items() for x, y in ps]
    slope = sum(x * y for x, y in xy) / sum(x * x for x, _ in xy)
    sd = math.sqrt(sum((y - slope * x) ** 2 for x, y in xy) / max(len(xy) - len(groups) - 1, 1))
    return {g: math.exp(y - slope * x) for g, (x, y) in mid.items()}, slope, sd


def points(table):
    return {k: (a, b, table["images"][k]["fuel"]) for k, (a, b) in table["burn"]["images"].items()}


def fit(table, out=print):
    """Each image's burn from its captures' own figures, and its line by
    the spark over the images."""
    got = {}
    out("the burn's own scatter, releases 10 and 11 = 1:")
    for name, (rule, car, caps) in driven(table).items():
        each, spark = burn_for(rule, [table["captures"][c]["scatter"] for c in caps] + [car["scatter"]])
        for c, x in zip(caps, each):
            table["captures"][c]["burn"] = round(x, 3)
        got[name] = [round(spark, 2), round(each[-1], 4)]
        out(f"  {name:34} spark {spark:5.1f} deg   {each[-1]:.2f}   "
            + "  ".join(f"{c} {x:.2f}" for c, x in zip(caps, each)))
    table["burn"] = dict(images=got)
    levels, slope, sd = line(points(table))
    table["burn"].update(at_10_deg={k: round(v, 4) for k, v in levels.items()}, per_deg=round(slope, 5),
                         images_sd=round(sd, 4))
    out(f"  {100 * slope:+.1f} % a degree earlier, the images {100 * sd:.0f} % round it; at 10 deg "
        + ", ".join(f"{v:.2f} with {k}" for k, v in levels.items()))
    return table


# ---- asked what is already known -------------------------------------------
JUDGED = ("health", "step", "swing", "quick", "wander", "falls")
#: two images of the table that differ by one thing the idle goes by, and what it is
PAIRS = (("the lambda controller's swing 10/34 -> 6/20", "fuel 1 3 4, 8 earlier", "... and the lambda swing 6/20"),
         ("the spark 6 deg earlier", "original", "8 earlier"), ("3 deg later", "original", "4 later"),
         ("6 deg later", "original", "8 later"), ("7.5 deg later", "original", "10 later"),
         ("the target 780 -> 860 rpm", "10 later", "10 later, 860 rpm"), ("the map's steep start", "original", "steep"))


def score(table, seconds=1200, seeds=(1, 2), air=None, out=print):
    """Every image already driven, the twin against the car, two ways: with
    the burn's scatter that image's own captures show (what is judged is
    the ECU's rules and the engine round them), and with what the *other*
    images' line gives it (a forecast made blind). Returns the table with
    its `score`, image by image, and its `misses`: the rms of them, and of
    the ratio to today's, each way."""
    if "burn" not in table:
        fit(table, out=lambda *_: None)
    known = points(table)
    out("miss of the twin, % of the car's own" + " " * 21 + "the burn's scatter as it was" + " " * 21 + "| blind, by the other images' line")
    out(f"{'image':34} spark  burn " + " ".join(f"{k:>7}" for k in JUDGED) + "  | burn " + " ".join(f"{k:>7}" for k in JUDGED))
    own, blind = {}, {}
    for name, (rule, car, caps) in driven(table).items():
        spark, burn, fuel = known[name]
        levels, slope, _ = line({k: v for k, v in known.items() if k != name})
        told = levels[fuel] * math.exp(slope * (spark - 10))
        for into, x in ((own, burn), (blind, told)):
            f = middle(twin(rule, seconds, seeds, engine={"scatter": x}, air=air))
            into[name] = {k: f[k] / car[k] - 1 for k in JUDGED}
        out(f"{name:34} {spark:5.1f}  {burn:.2f} " + " ".join(f"{100 * own[name][k]:+7.0f}" for k in JUDGED)
            + f"  | {told:.2f} " + " ".join(f"{100 * blind[name][k]:+7.0f}" for k in JUDGED))
    rms = lambda xs: math.sqrt(statistics.fmean(x * x for x in xs))         # noqa: E731
    misses = {}
    for k in JUDGED:
        misses[k] = {}
        for word, miss in (("own", own), ("blind", blind)):
            now = 1 + miss[TODAY][k]
            misses[k][word] = round(rms(x[k] for x in miss.values()), 4)
            misses[k][word + "_change"] = round(rms((1 + x[k]) / now - 1 for n, x in miss.items() if n != TODAY), 4)
    for word, key in (("rms", ""), ("... of the ratio to today's", "_change")):
        out(f"{word:46} " + " ".join(f"{100 * misses[k]['own' + key]:7.0f}" for k in JUDGED)
            + "  |      " + " ".join(f"{100 * misses[k]['blind' + key]:7.0f}" for k in JUDGED))
    out("")
    out("one change at a time, %: the car | the twin, the burn's scatter as it was | the twin blind")
    out(f"{'':46}" + "".join(f"{k:>20}" for k in ("health", "step", "swing")))
    cars = {n: car for n, (_, car, _) in driven(table).items()}
    for words, was, then in PAIRS:
        if was in own and then in own:
            told = [[100 * (cars[then][k] * (1 + m[then][k]) / cars[was][k] / (1 + m[was][k]) - 1)
                     for m in (dict.fromkeys(own, dict.fromkeys(JUDGED, 0.0)), own, blind)] for k in ("health", "step", "swing")]
            out(f"{words:46}" + "".join(f"{x:+8.0f} |{y:+4.0f} |{z:+4.0f}" for x, y, z in told))
    table["misses"] = misses
    table["score"] = {n: {w: {k: round(x[n][k], 3) for k in JUDGED} for w, x in (("own", own), ("blind", blind))} for n in own}
    return table


# ---- asked what is not -----------------------------------------------------
def answer(rule):
    """How hard the spark answers the speed round the target, deg a rpm."""
    t = rule["target"]
    return (timed(rule, t - 30) - timed(rule, t + 30)) / 60


def stands(rule, table, spark=None):
    """Where a question stands: (a word, what makes it so)."""
    ran = [r for r, _, _ in driven(table).values()]
    new = [w for k, w in (("fresh", "the newest half turn in the spark's own interrupt"),
                          ("tooth", "the crank's last tooth in it"),
                          ("older", "the fuel decided earlier")) if rule[k] and not any(r[k] for r in ran)]
    out = []
    soft, hard = (f(map(answer, ran)) for f in (min, max))
    if not soft - 0.004 <= answer(rule) <= hard + 0.004:
        out.append(f"the stabiliser answers with {answer(rule):.2f} deg a rpm, this car has run {soft:.2f} to {hard:.2f}")
    elif (tuple(rule["under"]), tuple(rule["over"])) != (UNDER, OVER):
        out.append("the curves themselves were never moved")
    lo, hi = (f(r["target"] for r in ran) for f in (min, max))
    if not lo <= rule["target"] <= hi:
        out.append(f"the target is {rule['target']} rpm, this car has run {lo} to {hi}")
    for i, w in enumerate(("ramp", "jump")):
        lo, hi = (f(r["swing"][i] for r in ran) for f in (min, max))
        if not lo <= rule["swing"][i] <= hi:
            out.append(f"the lambda controller's {w} is {rule['swing'][i]}, this car has run {lo} to {hi}")
    if spark is not None and "burn" in table:
        at = [x[0] for x in table["burn"]["images"].values()]
        if not min(at) - 0.3 <= spark <= max(at) + 0.3:
            out.append(f"the spark comes to {spark:.1f} deg, this car has run {min(at):.1f} to {max(at):.1f}")
    if new:
        return "NEVER RUN", ["no image has had " + " nor ".join(new)] + out
    return ("OUTSIDE", out) if out else ("INSIDE", ["between images this car has run"])


def ask(rule, table, seconds=1200, seeds=(1, 2, 3), burn=1.0, air=None, out=print):
    """The idle by `rule` against today's, on the same burns. The burn's
    own scatter goes with the spark by the images' line."""
    now = twin(rules(), seconds, seeds, air=air)
    then = twin(rule, seconds, seeds, engine={"scatter": burn}, air=air)
    moved = middle(then)["spark"] - middle(now)["spark"]
    per = table["burn"]["per_deg"]
    if abs(moved) >= 0.2:
        burn *= math.exp(per * moved)
        then = twin(rule, seconds, seeds, engine={"scatter": burn}, air=air)
    a, b = middle(now), middle(then)
    car = driven(table)[TODAY][1]
    word, why = stands(rule, table, b["spark"])
    out(f"{'':38} today, the car   today, twin   asked, twin    change")
    got = {}
    for k, words in FIGURES:
        parts = [y[k] / x[k] - 1 for x, y in zip(now, then)]
        got[k] = b[k] / a[k] - 1
        give = table.get("misses", {}).get(k, {}).get("own_change" if burn == 1.0 else "blind_change")
        luck = statistics.stdev(parts) / math.sqrt(len(parts)) if len(parts) > 1 else 0.0
        pm = f" +-{100 * math.hypot(give, luck):.0f}" if give is not None else ""
        out(f"{words:38} {car[k]:9.1f}      {a[k]:9.1f}     {b[k]:9.1f}   {100 * got[k]:+6.0f} %{pm}")
    out(f"{'the mean speed, rpm':38} {car['rpm']:9.1f}      {a['rpm']:9.1f}     {b['rpm']:9.1f}")
    out(f"{'the spark, deg before the dead centre':38} {'':9}      {a['spark']:9.1f}     {b['spark']:9.1f}")
    out(f"{'the air, g/s':38} {'':9}      {a['air']:9.2f}     {b['air']:9.2f}   {100 * (b['air'] / a['air'] - 1):+6.0f} %")
    words = "the ECU's roughness, sd, units"
    out(f"{words:38} {'':9}      {a['rough']:9.2f}     {b['rough']:9.2f}   "
        f"{100 * (b['rough'] / a['rough'] - 1):+6.0f} %")
    out(f"{'... %g and more over the mean, a 1000' % COUNTED:38} {'':9}      {a['counted']:9.2f}     {b['counted']:9.2f}   "
        f"{100 * (b['counted'] / a['counted'] - 1) if a['counted'] else 0:+6.0f} %")
    if burn != 1.0:
        out(f"the burn's own scatter taken as {burn:.2f} of today's"
            + (f": the images' line, {100 * per:+.1f} % a degree earlier" if abs(moved) >= 0.2 else ""))
    out(f"{word}: " + "; ".join(why))
    out("+- is how far the twin was off, asked for the ratio to today's idle of each image already driven"
        + (" with its burn's scatter foretold by the others'" if burn != 1.0 else "") + " (`score`)"
        + ("; of a rule that never ran it says too little" if word == "NEVER RUN" else ""))
    return dict(now=a, then=b, change=got, stands=word, why=why, burn=burn)


# ---- against the real program ----------------------------------------------
def referee(image, seconds=40.0, seed=3, quick=False, out=print, **laws):
    """The rules against an image's own program on `m59loop.py`, at the
    car's pace (`quick`: at the desk's): the same engine, the same burns
    and mixtures, stroke by stroke. The curves, the map's spark and the
    target are the image's own; a law no image had when this was written
    (`fresh`, `tooth`, `cap`) is told. The torque that is no burn's is left
    out of both. The ECU's twenty-millisecond pass falls where it falls, so
    the best of eight places of it is taken."""
    loop = m59loop.idle(image, seed=seed, quick=quick, loose=0.0)
    loop.run(seconds)
    rs = m59loop.rows(loop)
    col = {h: i for i, h in enumerate(m59loop.HEAD)}
    get = lambda i, h: rs[i][col[h]]                                        # noqa: E731
    i0 = next(i for i in range(min(200, len(rs) // 3), len(rs)) if get(i, "cylinder") == 1)
    n = len(rs) - i0
    seen = {}
    for i in range(1, len(rs)):
        seen.setdefault(int(get(i - 1, "rpm") // 20) * 20, []).append(get(i, "7E"))
    rule = rules(spark=[[a, MARK - UNIT * statistics.median(x)] for a, x in sorted(seen.items())],
                 under=tuple(image[0xA9EB:0xA9F1]), over=tuple(image[0xA9DD:0xA9E3]), target=10 * loop.m[0x5D], **laws)
    still = dict(slow=0.0, mid=0.0, mixs=0.0, mixn=0.0, loose=0.0)
    air, best, q = regulator(image), None, CAR
    for phase in range(8):
        begin = dict(w=((get(i0 - 1, "rpm") + get(i0, "rpm")) / 2 + 10) * math.pi / 30,
                     p=q["p_res"] + get(i0, "charge mg") / (q["eta_v"] * SWEPT / RT),
                     flow0=get(i0, "air g/s") - q["K"] * get(i0 - 1, "regulator"), flow=get(i0, "air g/s"),
                     integral=get(i0 - 1, "regulator"), cee=get(i0 - 1, "CEE0"), tick=phase * 0.0025)
        got = run(rule, n * 0.0385, engine=still, burns=[(r[col["scatter"]], r[col["short"]]) for r in rs[i0:]],
                  mixtures=[r[col["lambda"]] for r in rs[i0:]], lambda_on=False, settle=0, begin=begin,
                  air=air)
        m = min(len(got), n)
        skip = min(60, m // 3)
        a = [(got[i][2], got[i][3]) for i in range(skip, m)]
        b = [(get(i0 + i, "rpm"), get(i0 + i, "spark")) for i in range(skip, m)]
        # each cylinder's steady part off: the program reads the wheel's own error, the rules do not
        off = [math.sqrt(statistics.fmean(statistics.pvariance([a[i][j] - b[i][j] for i in range(c, len(a), 4)])
                                          for c in range(4))) for j in (0, 1)]
        if best is None or off[0] < best["rpm_off"]:
            va, vb = [x[0] for x in a], [y[0] for y in b]
            la, lb = levelled(va, [c % 4 for c in range(len(a))]), levelled(vb, [c % 4 for c in range(len(b))])
            best = dict(strokes=len(a), rpm_off=off[0], rpm_sd=statistics.pstdev(lb),
                        together=statistics.correlation(la, lb), mean_off=statistics.fmean(va) - statistics.fmean(vb),
                        spark_off=off[1], spark_sd=statistics.pstdev(y[1] for y in b),
                        steps=[statistics.pstdev(y - x for x, y in zip(v, v[1:])) for v in (la, lb)])
    out(f"{best['strokes']} strokes on the same burns, the program at the {'desk' if quick else 'car'}'s pace: the speed "
        f"{best['rpm_off']:.2f} rpm apart (sd; its own {best['rpm_sd']:.2f}), correlation {best['together']:.3f}, "
        f"the mean {best['mean_off']:+.1f} rpm")
    out(f"the spark {best['spark_off']:.2f} deg apart (its own {best['spark_sd']:.2f}); from stroke to stroke "
        f"{best['steps'][0]:.2f} rpm by the rules, {best['steps'][1]:.2f} by the program")
    best["loop"] = m59loop.figures(rs, i0)
    return best


# ---- the command line ------------------------------------------------------
def _six(text):
    got = tuple(int(x) for x in text.replace("/", ",").split(","))
    if len(got) != 6:
        raise argparse.ArgumentTypeError("six factors, at 0 10 20 40 80 160 rpm from the target")
    return got


def _pair(text):
    got = tuple(int(x) for x in text.replace("/", ",").split(","))
    if len(got) != 2:
        raise argparse.ArgumentTypeError("the ramp and the jump, as 6/20")
    return got


#: What a question may be about, from and to: past it no ECU's rule stands,
#: and mostly the unit has slipped (the last tooth's gain is in degrees: the
#: code's 48 us a rpm are 0.23).
MAY_BE = {"curves": (0, 3), "spark": (-15, 15), "target": (650, 1100), "fresh": (0, 1), "tooth": (0, 1),
          "cap": (0, 20), "burn": (0.2, 3), "minutes": (1, 240), "seeds": (1, 20)}


def refused(a):
    """What of a command line is no question for the twin, in words, or None."""
    for name, (lo, hi) in MAY_BE.items():
        x = getattr(a, name, None)
        if x is not None and not lo <= x <= hi:
            return f"--{name} {x:g}: it is asked from {lo} to {hi}"
    return None


def asked(a):
    """The rules a command line asks for, and what they are in words."""
    under, over, words = UNDER, OVER, []
    if a.curves is not None:
        under, over = scaled(UNDER, a.curves), scaled(OVER, a.curves)
    under, over = a.under or under, a.over or over
    if (under, over) != (UNDER, OVER):
        words.append(f"the stabiliser's curves {'/'.join(map(str, under))} under, {'/'.join(map(str, over))} over")
    k = dict(under=under, over=over)
    if a.spark:
        k["spark"] = 12.75 + a.spark
        words.append(f"the map's spark {a.spark:+g} deg")
    if a.target:
        k["target"] = a.target
        words.append(f"the target {a.target} rpm")
    if a.swing:
        k["swing"] = a.swing
        words.append(f"the lambda controller's ramp and jump {a.swing[0]}/{a.swing[1]}")
    for name, w in (("fresh", "deg a rpm of the newest step"), ("tooth", "deg a rpm of the last tooth")):
        x = getattr(a, name)
        if x:
            k[name] = x
            words.append(f"{x:g} {w}")
    if a.cap:
        k["cap"] = a.cap
    if a.older_fuel:
        k["older"] = True
        words.append("the fuel decided a half turn earlier")
    if a.burn != 1.0:
        words.append(f"the burn's scatter x{a.burn:g}")
    return rules(**k), "; ".join(words) or "today's rules"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="what", required=True)
    q = sub.add_parser("ask", help="what a change of the ECU's rules would do")
    q.add_argument("--curves", type=float, help="both curves of the stabiliser at this share of their slope")
    q.add_argument("--under", type=_six, help="the curve under the target, six factors")
    q.add_argument("--over", type=_six, help="the curve at the target and over it, six factors")
    q.add_argument("--spark", type=float, default=0.0, help="deg earlier (+) or later (-) in the map")
    q.add_argument("--target", type=int, help="rpm (780)")
    q.add_argument("--swing", type=_pair, help="the lambda controller's ramp/jump (6/20)")
    q.add_argument("--fresh", type=float, default=0.0, help="deg a rpm of the half turn just ended less the one before")
    q.add_argument("--tooth", type=float, default=0.0, help="deg a rpm of the last tooth less the half turn just ended")
    q.add_argument("--cap", type=float, help="deg those two may move the spark (9)")
    q.add_argument("--older-fuel", action="store_true", help="the fuel's quantity decided a half turn earlier")
    q.add_argument("--burn", type=float, default=1.0, help="the burn's own scatter, today's 1")
    q.add_argument("--minutes", type=float, default=20.0, help="of idling, each time (20)")
    q.add_argument("--seeds", type=int, default=3, help="how many times (3)")
    q = sub.add_parser("score", help="every image already driven, asked and set against the car")
    q.add_argument("--write", action="store_true", help="the misses into the table")
    q = sub.add_parser("fit", help="the burn's own scatter by capture and by the spark, anew")
    q.add_argument("--write", action="store_true", help="into the table")
    q = sub.add_parser("measure", help="a capture's own figures")
    q.add_argument("captures", nargs="+")
    q.add_argument("--image", help="which of the table's images was in the ECU")
    q.add_argument("--write", action="store_true", help="into the table")
    q = sub.add_parser("referee", help="the twin against the real program of an image, on the same burns")
    q.add_argument("image")
    q.add_argument("--seconds", type=float, default=40.0)
    q.add_argument("--seed", type=int, default=3)
    q.add_argument("--quick", action="store_true", help="the program at the desk's pace and not at the car's")
    for name in ("fresh", "tooth", "cap"):
        q.add_argument("--" + name, type=float, help="the image's law on the last tooth, as under ask")
    a = p.parse_args(argv)
    if a.what == "referee":
        referee(m59loop.owned(a.image), a.seconds, a.seed, a.quick,
                **{k: getattr(a, k) for k in ("fresh", "tooth", "cap") if getattr(a, k) is not None})
        return 0
    table = kept()
    if a.what == "ask":
        if refused(a):
            p.error(refused(a))
        rule, words = asked(a)
        print("asked: " + words)
        ask(rule, table, 60 * a.minutes, range(1, a.seeds + 1), a.burn)
        return 0
    if a.what == "measure":
        if a.write and a.image not in table["images"]:
            p.error("--write needs --image, one of: " + ", ".join(table["images"]))
        for path in a.captures:
            f = measure(path)
            name = os.path.basename(path).split("_")[0]
            if f is None:
                print(f"{name}: no warm standing idle of a minute with the A/C off")
                continue
            print(f"{name}: {f['strokes']} half turns at {f['rpm']:.1f} rpm; "
                  + ", ".join(f"{k} {f[k]:.2f}" for k, _ in FIGURES) + f", as it is {f['shown']:.1f}")
            if a.write:
                table["captures"][name] = dict(image=a.image, **{k: round(v, 3) for k, v in f.items()})
                keep(table)
        return 0
    (fit if a.what == "fit" else score)(table)
    if a.write:
        keep(table)
    return 0


if __name__ == "__main__":
    sys.exit(main())
