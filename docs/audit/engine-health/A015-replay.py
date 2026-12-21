"""A015. From the aqyecu root, python3 -I docs/audit/engine-health/A015-replay.py"""
import sys
import math
from collections import Counter
from pathlib import Path

root = Path.cwd()
sys.path[:0] = [str(root/"tools"), str(root/"ecu")]
import probecyl as p
import ecuframe as e
import canlog, m59tel, cylscan

def inspect(cap):
    path = str(next((root/"test/fixtures").glob(f"{cap}_*tel6*_z1.txt")))
    frames = canlog.parse_file(path)
    # Keep the original clock and only the IDs needed for selection.
    small = [frames[0]] + [f for f in frames[1:] if f.can_id in (0x280,0x6B2)]
    del frames
    st = e.starts(e.read_both(path,small)[1])
    sel = e.selection(path,small)
    seen = e.fuel_status(path,small)
    print(cap,st,sel['settled'],sel['source'],sel['four'],m59tel.cylconfig(sel['four']))
    for start,end in zip(st,st[1:]+[math.inf]):
        print("after start",start,Counter((s['source'],s['release'],s['four'],s['whole'],s['locked'])
              for t,s in seen if start<t<end))
    del small
    runs,front,rear = p.read(path)
    for run in runs:
        t = run.T[1]
        phase = p.Phase(run)
        work = cylscan.deviation(run)
        weak,counts = cylscan.weak(run)
        print("work", {c:round(work[c],2) for c in work}, "weak",weak,counts)
        for i in [-1,0,1,2,3,4]:
            a,b = (t,run.T[-1]) if i<0 else (t+i*300,min(run.T[-1],t+(i+1)*300))
            r,_,n = p.ripple(phase,front,a,b)
            w = cylscan.deviation(run,*run.span(a,b))
            if i<0:
                print("ripple",round(1000*abs(r),2),round(math.degrees(cmath.phase(r)),1),n)
            print("window",i,round((r/p.GAIN).imag,3),round(w[2]-w[3],2))

def synthetic():
    four = (128,138,134,128)
    def msg(t, release=2, corrupt=False):
        data = bytearray(m59tel.state6(four,m59tel.SRC_SAVED,release,0,t>=1000))
        data[-1] ^= int(corrupt)
        return canlog.Frame(t,0x6B2,bytes(data))
    def rpm(t,on):
        return canlog.Frame(t,0x280,bytes((0,0,128,12 if on else 0,0,0,0,0)) if on else bytes(8))
    base = [msg(400),msg(580),rpm(1000,True),msg(1160),rpm(1300,False),rpm(4000,True)]
    for name,last in [('control',msg(4100)),('bad CRC',msg(4100,2,True)),('other release',msg(4100,3))]:
        a = e.selection('synthetic',base+[last])
        print(name,a['starts'],a['settled'],a['used'],e.status_of(last.data)['whole'])

def compare():
    data = p.table_rows()
    residual = {}
    for cap,_,x,r in data:
        residual[cap] = (r/p.GAIN-x).imag
        print(cap,"net 2-3",round(residual[cap],4))
    print("97/98 difference",round(abs(residual[97]-residual[98]),4))
    for skip in [None,100]:
        pairs = [(x,r) for cap,_,x,r in data if cap!=skip]
        g,own,_ = p.fit(pairs)
        f = next(r for cap,_,x,r in data if cap==100)
        print("omit",skip,"gain",abs(g)*1000,"own",own,"F projected",f/g)
    for shift in (0,6):
        physical = (-4.35+shift,-5.6-shift,5.6-shift,4.35+shift)
        print("physical",physical,"sum",round(sum(physical),5),"contrasts",
              physical[0]-physical[3],physical[1]-physical[2])

synthetic()
compare()

def window_check():
    import test_probecyl as t
    from unittest.mock import patch
    from tempfile import TemporaryDirectory
    run = t.run(strokes=8000)
    front = t.probe(run,0.04+0.02j,299)
    with patch.object(p,'read',return_value=([run],front,[])), TemporaryDirectory() as td:
        table = str(Path(td)/'test.csv')
        rows = p.stop_rows('100_fake_z1.txt',minutes=6,four=(130,128,130,128))
        n = p.write_table(rows,table)
        print("single synthetic stop, six-minute windows",n,"whole rows",len(p.table_rows(table)))
        unknown = [dict(rows[0],x=None)]
        p.write_table(unknown,table)
        print("rewrite with unknown factors",len(p.table_rows(table)),"rows left")

window_check()

if "--quick" not in sys.argv:
    for cap in (98,99,100,101):
        inspect(cap)
