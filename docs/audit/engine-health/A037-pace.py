#!/usr/bin/env python3
"""A037.2, pin d569179d. Run from repository root with sibling canfuel. No writes or bus."""
import io
import sys
from unittest.mock import patch

sys.path.insert(0, "tools")
import liftscan as ls
import test_liftscan as test
from canlog import Frame
from busframes import m59try, m59tune
from ecuframe import m59tel


def trial(step, g, scale, speed, held):
    rows, loss = test.drive(gear=g, kmh=speed, dip=60*scale, back=40*scale)
    def loss_kmh(t):
        return max(0, t-2.15)*1.8
    rows = [(t, r-loss_kmh(t)*ls.revmatch.RATIOS[g], 60 if t >= 2+held else u,
             *rest[:-1], rest[-1]-loss_kmh(t-ls.revmatch.LAG_S)) for t, r, u, *rest in rows]
    r, = ls.releases(rows, loss, pace=[(-1., step)])
    assert r["kind"] == "gear" and r["gear"] == g
    return r


def cohort():
    rows = []
    for step in (0, 1):
        for g, speed in ((3, 48), (4, 63)):
            for i in range(-7, 8):
                rows.append(trial(step, g, (1-.05*step)*(1+i*.04), speed, 1.6))
        for i in range(-1, 2):
            rows.append(trial(step, 5, (1-.4*step)*(1+i*.03), 64, 1.3))

    def result(data):
        return ls.ratio(*[ls.light([r for r in data if r['pace'] == s]) for s in (1, 0)])

    plan = [r for r in rows if r["gear"] in (3, 4) and 2000 <= r["rpm"] <= 2800 and r["held"] >= 1.5]
    q, broad = result(plan), result(rows)
    out = io.StringIO()
    ls.report(rows, [], out)
    print("A037.2a plan vs all", q, broad, out.getvalue().splitlines()[-1])
    assert q[0] > .90 > broad[0] and (q[2], broad[2]) == (60, 66)


def frames(brake_gap=False, brake=True):
    rows, loss = test.drive()
    for j, ((_, rpm, thr, b1, _, _, _, kmh), b6) in enumerate(zip(rows, loss)):
        if not (brake_gap and 480 <= j <= 660):
            yield Frame(j*10, 0x1A0, bytes([0, 8 if brake and 525 <= j < 545 else 0]) +
                        int(kmh*200).to_bytes(2, "little") + bytes(4))
        yield Frame(j*10, 0x280, bytes([0, round(b1)]) + round(4*rpm).to_bytes(2, "little")
                    + bytes([0, thr, b6, 0]))


def scan(seq):
    with patch.object(ls.canlog, "parse_file", return_value=sorted(seq, key=lambda x:x.ts_ms)):
        (r,), _ = ls.scan("synthetic")
        return r


def status(release=21):
    return Frame(0, 0x6B2, m59tel.state6((128,)*4, release=release))


def tune(t, step, rel=21, bad=False):
    rec = m59tune.record({12:step}, kind=m59tune.TEMP, release=rel, number=step)
    if bad:
        rec = rec[:-1] + bytes([rec[-1]^1])
    n = (3 + (t-200)//10) % 16
    return [Frame(t, 0x6B6, bytes([0x70+n]) + rec[:7]),
            Frame(t+40, 0x6B6, bytes([0x80+(n+4)%16]) + rec[7:])]


def boundary():
    control, gap = scan(frames()), scan(frames(True))
    print("A037.2b brake/gear", (control["brake"], control["kind"]), (gap["brake"], gap["kind"]), gap["kick"])
    assert control["brake"] and control["kind"] is None and ls.light([gap]) == [gap]
    for rel in (20, 21):
        for s in range(8):
            got = ls.paces("synthetic", [status(rel), *tune(200, s, rel)])
            assert got == ([(.24, s)] if rel == 21 else [])
    assert all(m59try.pace_share(s, x, ac) == m59try.pace_share(2, x, ac)
               for ac in (True, False) for s in range(3, 8) for x in range(256))
    seq = [status(), *tune(200, 1)]
    for i in range(1, 10):
        seq.extend(tune(200+520*i, 2, bad=True))
    seq.extend(tune(5400, 2))
    seq += list(frames(brake=False))
    r = scan(seq)
    print("A037.2c", r["t"], "step", r["pace"], "raw 3..7 read as 3..7, share matches 2")
    assert r["pace"] == 1 and r["t"] == 5


def degenerate():
    r, = ls.releases(*test.drive())
    for f, args in ((ls.half, ([r]*10,)), (ls.ratio, ([r]*3, [r]*3))):
        try:
            f(*args)
        except ZeroDivisionError:
            print("A037.2d", f.__name__, "ZeroDivisionError")
        else:
            raise AssertionError(f.__name__)


def hook():
    # Feed the assembled public hook two independently calculated lookup outputs.
    from m96asm import Asm
    image = bytearray(m59try._parts())
    for address, cell in ((0x3c47, 0xd700), (0x3c4d, 0xd701)):
        stub = Asm(address)
        stub.ldb_mem(0x1d, cell)
        stub.ret()
        code = stub.finish()
        image[address:address+len(code)] = code
    image = bytes(image)
    def lookup(curve, x):
        axis = [25, 38, 50, 75, 100, 125]
        for j in range(1, len(axis)):
            if axis[j-1] <= x < axis[j]:
                return (curve[j-1]*(axis[j]-x) + curve[j]*(x-axis[j-1]))//(axis[j]-axis[j-1])
        return curve[0 if x < 25 else -1]
    count = 0
    for rpm in range(256):
        own = lookup([12,14,16,22,28,34], rpm)
        for first in (own, lookup([5,8,13,22,28,34], rpm)):
            for step in range(8):
                cut = (0 if step == 0 else 85 if step == 1 else 128)
                reduction = own*cut*min(25,max(0,100-rpm))//25
                want = min(first, (own*256-reduction+128)//256)
                cpu = m59try._pace_run(image, step, rpm, far={0xd700:first, 0xd701:own})
                assert cpu.rb(0x1d) == want and cpu.sp == cpu.STACK
                count += 1
    print("Hook, stub lookup cases", count)


def fixture():
    got, ups = ls.scan("test/fixtures/168_tel9r20tyres_z1.txt")
    light = ls.light(got)
    plan = [r for r in light if r["gear"] in (3, 4) and 2000 <= r["rpm"] <= 2800 and r["held"] >= 1.5]
    print("168 total/gear/clutch/upshifts/light/plan", len(got), sum(r["kind"] == "gear" for r in got),
          sum(r["kind"] == "clutch" for r in got), len(ups), len(light), len(plan))
    assert all(r["pace"] is None for r in got) and all(step is None for step, _ in ups)


if __name__ == "__main__":
    cohort()
    boundary()
    degenerate()
    hook()
    fixture()
