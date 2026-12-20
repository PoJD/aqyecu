"""Read-only replay of the A014 observations. Run from aqyecu's root.
Python standard library, the project's decoders, and sibling canfuel.
No network, adapter or flash operation. The optional lookup uses RAM only.
"""
import argparse
from bisect import bisect_left
from collections import Counter
import copy
from hashlib import sha256
import json
from pathlib import Path
import statistics as st
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path.cwd() / sub) for sub in ("tools", "ecu")]
import canlog, cylfuel as cf, cylscan as cy, ecuframe as ef, knockbus, m59img, m59tel, tipinscan

C = (1, 2, 3, 4)
ROOT = Path("test/fixtures")
CAPS = (65, 66, *range(85, 98))
TEL = (91, 94, 97)


def part(seq, a, b):
    return seq[bisect_left(seq, (a,)):bisect_left(seq, (b,))]


def vals(seq, a, b):
    return [v for _, v in part(seq, a, b)]


def nearest(seq, t):
    j = bisect_left(seq, (t,))
    return min(seq[max(0, j-1):j+1], key=lambda z: abs(t-z[0]))


def vec(d, nd=2):
    return tuple(round(d[c], nd) for c in C)


def trimmed(r, i, j):
    tmp = copy.copy(r)
    tmp.cut = list(r.cut)
    for k in range(i, j):
        if r.E[k] is None or abs(r.E[k]) >= 10:
            for n in range(max(k-1, i), min(k+3, j)):
                tmp.cut[n] = True
    return cy.deviation(tmp, i, j)


def shape(r, d, offset, rough):
    # All qualifying 30 s windows in a named run of at least four minutes.
    # No bridge over cuts, load exclusions, missing windows or separate runs.
    q = {}
    t0 = r.T[1]
    for k in range(offset, int(r.T[-1]-t0)-29, 30):
        a, b = t0+k, t0+k+30
        i, j = r.span(a, b)
        oil, ac = vals(d['oil'], a, b), vals(d['ac'], a, b)
        if not oil or not ac or st.mean(oil) < 90 or st.mean(ac) >= .05 or any(r.cut[i:j]):
            continue
        x = cy.deviation(r, i, j)
        if x is not None:
            q[k] = x
    pairs = [(i, j) for i in q for j in (i+30, i+60, i+90)
             if all(k in q for k in range(i, j+1, 30))]
    if not pairs:
        return
    print("shape start", t0, "offset", offset, "N", len(q), "C3 <= -15",
          sum(v[3] <= -15 for v in q.values()), "min", round(min(v[3] for v in q.values()), 3))
    for c in (3, 4):
        peak, i, j = max((q[j][c]-q[i][c], i, j) for i, j in pairs)
        print("  rebound", c, round(peak, 3), "starts", i, j,
              "levels", round(q[i][c], 3), round(q[j][c], 3))
        if not offset:
            for k in (i, j):
                a, b = t0+k, t0+k+30
                z = trimmed(r, *r.span(a, b))
                print("   ", k, "robust", round(z[c], 3),
                      "rough mean, median", tuple(round(f(vals(rough[c], a, b)), 3)
                      for f in (st.mean, st.median)) if rough else None)


def readings(rows, second, rough, events, t0, end, r):
    # Keep page 0, page 1 and counter reporting at their actual times.
    seen = set()
    for lo, hi in [(0, 300), (300, 600), (600, 900), (900, 1200), (1200, 1500),
                   (1500, 1800), (0, 600), (600, 1200), (1200, 1800), (0, 9999)]:
        a, b = t0+lo, min(end, t0+hi)
        if b-a < 5 or (a,b) in seen:
            continue
        seen.add((a,b))
        i, j = r.span(a, b)
        w, n = cy.weak(r, i, j)
        m = {c: sum(vals(events[c], a, b)) for c in C}
        print('window', lo, round(b-t0, 3), 'levels', vec(cy.deviation(r, i, j)),
              'weak', vec(w), 'n', vec(n), 'ECU', vec(m),
              '202 medians', vec({c: st.median(vals(rough[c], a, b)) for c in C}, 3))
        if second:
            def mean(key):
                return st.mean(m59tel.scaled2(key, v) for v in vals(second[key], a, b))
            print('  intake, supply, N80', *(round(mean(k), 3) for k in ('intake', 'supply', 'evap_duty')))
    if second:
        for k in ('loop1', 'loop2', 'heat1', 'heat2', 'rear_term', 'faults'):
            print(k, Counter(m59tel.scaled2(k, v) for v in vals(second[k], t0, end)))
        starts = []
        last = -10
        for t, v in part(second['supply'], t0, end):
            if m59tel.scaled2('supply', v) < 13:
                if t-last > 3:
                    starts.append(t)
                last = t
        print('supply <13 V episodes, counts within 2 s', len(starts),
              [sum(n for t,n in part(events[c], t0, end)
                   if any(abs(u-t) <= 2 for u in starts)) for c in C])
        s = ef.rises(second['misf_sum'], cleared=True)
        print("014 rises", Counter(vals(s, t0, end)))
    for c in C:
        ev = part(events[c], t0, end)
        weak = [t for i,t in enumerate(r.T) if t0 <= t < end and r.cyl(i) == c
                and r.E[i] is not None and r.E[i] <= -cy.WEAK_RPM]
        def hits(lag):
            return sum(any(lag <= t-u < lag+.2 for u in weak) for t,_ in ev)
        print('  C', c, 'events in s', [round(t-t0, 3) for t,_ in ev],
              'preceded by weak at 120-320, 320-520 ms', hits(.12), hits(.32),
              '202 near event', [round(max(vals(rough[c], t-.15, t+.15)), 3) for t,_ in ev])


def probes(rows, t0, end):
    signals = {k: [(t, m59tel.scaled(k, v)) for t,v in ef.series(rows, k)]
               for k in ('front', 'rear', 'lambda')}
    front, rear = signals['front'], signals['rear']
    print('first rear <= .45, .30, .15 V after 60 s',
          [round(next(t-t0 for t,v in part(rear, t0+60, end) if v <= u), 3)
           for u in (.45, .30, .15)])
    for lo, hi in ((60,420), (420,600), (600,900), (900,1200), (1200,1500), (1500,1800)):
        a, b = t0+lo, min(t0+hi, end)
        if b-a < 90:
            continue
        p = part(rear, a, b)
        def corr(lag):
            xy = [(x,y) for t,y in p for u,x in [nearest(front, t-lag)]
                  if abs(u-t+lag) <= .065]
            return st.correlation(*zip(*xy)), len(xy)
        fixed, n = corr(.56)
        def crossings(sig):
            ys = [v > .45 for v in vals(sig, a, b)]
            return sum(x != y for x,y in zip(ys, ys[1:]))
        print('probes', lo, round(b-t0,3), 'crossings', crossings(front), crossings(rear),
              'rear SD', round(st.pstdev(v for t,v in p), 4), 'r at .56', round(fixed, 4), n)
        if lo == 900:
            print('  best r, lag', max((corr(k/100)[0], k/100) for k in range(0,102,2)))


def context(cap, r, rows, second):
    """Descriptive event averages. Exclude absent samples, including in the baseline."""
    series = {k: [(t,m59tel.scaled(k,v)) for t,v in ef.series(rows,k)]
              for k in ('lambda','front','load')}
    if second:
        for k in ['supply','air'] + (['spark'] if cap == 97 else []):
            series[k] = [(t,m59tel.scaled2(k,v)) for t,v in ef.series(second,k)]
    for c in C:
        times = [t for i,t in enumerate(r.T) if r.T[1]+7 <= t <= r.T[-1]-7
                 and r.cyl(i) == c and r.E[i] is not None and r.E[i] <= -cy.WEAK_RPM]
        for name,seq in series.items():
            def shift(a,b):
                values = []
                for t in times:
                    before, after = vals(seq,t-5,t-2), vals(seq,t+2,t+5)
                    v = vals(seq,t+a,t+b)
                    if before and after and v:
                        values.append(st.mean(v)-(st.mean(before)+st.mean(after))/2)
                return (len(values),round(st.mean(values),4) if values else None)
            print('context',c,name,shift(-.35,-.05),shift(.05,.15),shift(.25,.50))


def capture(cap, hashes):
    path, = ROOT.glob(f'{cap}_*_z1.txt')
    if sha256(path.read_bytes()).hexdigest() != hashes[path.name]['sha256']:
        raise ValueError(f'Fixture mismatch {path.name}')
    frames = canlog.parse_file(str(path))
    d = cy.read(str(path), frames)
    rows, rpm, second = ef.read_both(str(path), frames)
    print('\nCapture', cap, 'frames', len(frames), len(rows), len(second))
    rough = ef.evaluations(rows)[0] if cap in TEL else {}
    if rows:
        events = ef.misfires(rows)
        print("band", ef.band_learnt(rows), "all ECU increments",
              [sum(n for _,n in events[c]) for c in C],
              "knock", Counter((c,z) for t,c,x,z in ef.knocks(rows)))
    if second:
        print("fault page counts", sorted({v for _,v in ef.series(second,'faults')}),
              "codes", sorted({hex(v) for _,v in ef.series(second,'fault_code')}))
    if cap in TEL:
        drive = knockbus.Drive(tipinscan.read(str(path), frames))
        pulls, _ = knockbus.scan(knockbus.read(str(path), frames))
        print("pulls, fifth at 4800-5300",len(pulls),drive.seconds().get((4800,5),0))
    for r in cy.idle_runs(d):
        t0, end = r.T[1], r.T[-1]
        if not r.named or end-t0 < 240:
            continue
        if cap == 96:
            print("cold only", t0, end, "weak/n", cy.weak(r))
        for off in (0,15):
            shape(r, d, off, rough)
        if cap not in TEL or min(vals(d["oil"],t0,end)) < 90:
            continue
        print("stop",t0,end)
        load = part(ef.series(rows, 'load'), t0+10, end)
        sp = [nearest(rpm,t)[1] for t,v in load]
        print('after 10 s',len(load),min(sp),max(sp),min(v for t,v in load),max(v for t,v in load))
        for k in ('lambda','misf3','counting','band1','load'):
            vals0 = vals(ef.series(rows,k),t0,end)
            print(k,'Hz',round(len(vals0)/(end-t0),3), 'raw mean', round(st.mean(vals0),5))
        v = {k: ef.series(second,k) for k in ('loop1','loop2','heat1','heat2','rear_term',
             'intake','supply','evap_duty','misf_sum','faults')} if second else {}
        readings(rows, v, rough, events, t0, end, r)
        probes(rows,t0,end)
        context(cap,r,rows,second)
        for c in C:
            for t,n in events[c]:
                if not t0 <= t < end:
                    print("outside",c,t,n,'rpm and A6',nearest(rpm,t)[1],nearest(ef.series(rows,'load'),t)[1])


def forecast():
    history = [s for s in cf.load_stops() if int(s['cap']) <= 97]
    orig = cf.idle_of('original')
    base = cf.idle_of('cyl2860-adv8-swing6-throttle-gate-wot4-tel4')
    assert vec(orig) == (130,128,128,130)
    for hist in (history,[s for s in history if s['image'] not in ('original','advance8')]):
        fit = cf.fit(hist)
        for k,new in [('F', orig),('B',dict(zip(C,(128,128,138,134))))]:
            p = cf.predict(fit,hist,base,new)
            print(len(hist),k,p['from'],'d3, weak3 model',
                  [round(p[x][3],3) for x in ('base_level','level','base_rate','rate')])
    same = [s for s in history if s['image'] in ('original','advance8') and s['min']>=20]
    print('historical stops',[s['cap'] for s in same],st.median(s['d3'] for s in same),
          sum(s['w3'] for s in same),sum(s['n'] for s in same))


def lookup(path):
    orig = Path(path).read_bytes()
    if sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        raise ValueError('Original hash mismatch')
    img = m59img.shaped(orig,'cyl2860-adv8-swing6-throttle-gate-wot4-tel5')[0]
    if sha256(img).hexdigest() != '31da0f4436161b47a7e6c2fd44d4797f9f5942cf9ddd5be4bb1318c2a9feca3e':
        raise ValueError('Unexpected tel5 hash')
    state = m59tel.state3(tuple(cf.idle_of('original')[c] for c in cf.CYL),True,1,1)
    n = idle = 0
    for x in range(256):
        for y in range(256):
            old = cf.run_site(orig,x,y)
            got = cf.run_site(img,x,y,state=state)
            n += old == got
            if x <= 25 and y <= 36:
                idle += old == got
            if (x,y) in ((20,31),(20,37),(26,30),(37,30)):
                print(x*40,y,'original and F in physical order',vec(dict(zip(cf.CYL,old))),
                      vec(dict(zip(cf.CYL,got))))
    print('matches for speed input <=25 and load <=36',idle,'of',26*37,'all',n,'of 65536')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('captures',type=int,nargs='*')
    ap.add_argument('--original',help='optional verified private original for offline comparison')
    ap.add_argument('--lookup-only',action='store_true')
    args = ap.parse_args()
    if args.lookup_only and not args.original:
        ap.error('--lookup-only needs --original')
    if not args.lookup_only:
        forecast()
        hashes = json.loads((ROOT/'summary.json').read_text())['fixtures']
        for cap in args.captures or CAPS:
            capture(cap,hashes)
    if args.original:
        lookup(args.original)
