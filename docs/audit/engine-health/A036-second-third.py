#!/usr/bin/env python3
"""A036.7–8: check the second-third saved ledger at b7e4d87c.
Run from the root of that revision; this checks saved summaries, not traces.
Only extract pure scoring definitions: no simulation/import of lab dependencies.
"""
import ast,json,re
from pathlib import Path
src=Path('lab/beside.py').read_text()
m=ast.parse(src)
from collections import namedtuple
glb={'namedtuple':namedtuple}
nodes=[n for n in m.body if isinstance(n,ast.Assign) and (
    any(isinstance(t,ast.Name) and t.id in {'FLOOR','SURE','STEP','DRAWS','DIFFER','SPEED_OFF','Band'} or isinstance(t,ast.Tuple) and all(isinstance(e,ast.Name) and e.id in {'TIMES','LEAST_S','SPARK_OFF','BAND','BURNS','DRAWS','DRAW_BURNS','TWICE','STANDS','LEVEL','UNTOLD'} for e in t.elts) for t in n.targets))
    or isinstance(n,ast.FunctionDef) and n.name in {'off_it','_which','passed'}]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'beside-extract','exec'),glb)
r=json.loads(Path('lab/beside.json').read_text())['19 20 166 1/3+1']
sp=glb['SPARK_OFF']; sure=glb['SURE']
pattern=r'^(\d) (.+?) (\d+): ([+-][\d.]+) \(([\d.]+)\), (\d+) burns in common of (\d+/\d+/\d+); (.*)$'
def shared(s):
    m=re.fullmatch(r'(\d+) burns in common of (\d+/\d+/\d+); (.*)',s)
    n,runs,bins=m.groups(); n=int(n); runs=list(map(int,runs.split('/')))
    b=[]
    for bin in bins.split(', '):
        mm=re.fullmatch(r'(\d+): (\d+/\d+/\d+) ([+-][\d.]+)',bin)
        rpm,k,d=mm.groups(); b.append((int(rpm),list(map(int,k.split('/'))),float(d)))
    assert n==sum(min(k) for _,k,_ in b)
    assert all(v<=total for v,total in zip(map(sum,zip(*(k for _,k,_ in b))),runs))
    assert n<=min(runs) and len({rpm for rpm,_,_ in b})==len(b)
    assert all(rpm%80==0 and min(k)>=1 for rpm,k,_ in b)
    d=sum(min(k)*delta for _,k,delta in b)/n
    return n,runs,b,d
seen={}; flags=[]; close=[]
for s in r['every_band']:
    mm=re.fullmatch(pattern,s)
    c,state,rpm,d,err,n,runs,bins=mm.groups(); c,rpm,n=int(c),int(rpm),int(n);d,err=float(d),float(err)
    n,runs,bins,d2=shared(f'{n} burns in common of {runs}; {bins}')
    assert n>=50 and all(rpm<=b<rpm+400 for b,_,_ in bins)
    assert abs(d-d2)<=.0505+1e-10
    key=(c,state,rpm)
    assert key not in seen; seen[key]=(n,d,err,bins,d2)
    b=glb['Band'](c,state,rpm,n,d,err,runs,bins)
    margin=abs(d)-(sp+sure*err)
    assert abs(margin)>.002, 'rounding ambiguity'
    if glb['off_it'](b):
        flags.append((key,margin))
    else: close.append((-margin,key))
assert len(seen)==r['bands']==151
assert len(flags)==1
for key,margin in flags:
    named=[v for v in r['named'] if (v['cylinder'],v['state'],v['rpm'])==key]
    assert len(named)==1
    n,d,err,bins,d2=seen[key]
    assert named[0]['weights']==[[rpm,min(k)] for rpm,k,_ in bins]
    pp=named[0]['pieces'];assert all(0<=idx<r['pieces'] and sec>0 for idx,sec in pp) and len(set(idx for idx,_ in pp))==len(pp)
    print('B3 flagged',key,'n',n,'d',d,'err',err,'threshold',sp+sure*err,'margin',round(margin,3),'rounded speed differences estimate',round(d2,4),'pieces',len(pp),'weights',named[0]['weights'])
assert len(r['named'])==len(flags)
print('B3 total',len(seen),'counts',min(v[0] for v in seen.values()),max(v[0] for v in seen.values()),'closest nonflag margin',min(close))
assert r['differ'][0]>=glb['DIFFER']*r['differ'][1] and r['differ'][1]==r['pieces']
new=r['faults'][1]; assert not r['resets'][1] and all((max(r['faults'][0].get(x,0),r['faults'][2].get(x,0))>0 and n<=max(r['faults'][0].get(x,0),r['faults'][2].get(x,0))+2) for x,n in new.items())
margins=[]
for s,cells in r['cells'].items():
    for c,(seconds,_,actual,_,own) in cells.items():
        assert seconds>=glb['LEAST_S']
        margins.append((glb['TIMES']*own+glb['FLOOR'][c]-actual,s,c))
assert min(margins)[0]>.00125
print('B2 min positive margin',min(margins),'state-cell counts',len(margins))
print('B0/B1',r['differ'],r['scattered'],r['faults'],r['resets'])
assert r['speed_end'][0]<=glb['TIMES']*r['speed_end'][1]+glb['SPEED_OFF']
assert r['holes'][1]<=max(r['holes'][0],r['holes'][2])
print('B4',r['speed_end'],'threshold',glb['TIMES']*r['speed_end'][1]+glb['SPEED_OFF'],'B5',r['holes'])
t,c,expected,n,d,s=r['foretold'][0]; n2,runs,bins,d2=shared(s)
assert n==n2>=50 and abs(d-d2)<=.0505+1e-10 and abs(d-expected)<=sp
print('B6',d,n,runs,'estimate from one-decimal bins',d2)
assert list(k for k,v in r['rules'].items() if v!='holds')==['B3']
assert glb['passed'](r['rules'],r['named'],r.get('again',[]))==r['passed']==False
print('verdict NOT PASSED; repeat present?', 'again' in r)
print('desk W2, separate gate',*[c['rules']['W2'] for c in r['car']])
