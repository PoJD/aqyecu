# Offline independent reset-to-empty check using synthetic Page 13 payloads only.
import sys
sys.path[:0] = ["tools","ecu"]
import busframes
import ecuframe
from m59bus import REST

def row(t, counter, records=()):
    body = [0xD3]
    for number, slot, loud in records:
        body += [((number & 63) << 2) | slot, loud, 25]
    body += [0] * (7-len(body))
    body += [counter]
    count,page,_,fields = busframes.fields_of(REST, bytes(body))
    return ecuframe.Row(t,count,page,fields)

def check(rows,rises):
    got,lost,gaps=ecuframe.heard_knocks(rows,rises)
    return ([(g.loud,g.rise) for g in got],lost,gaps)

passed=0
for reset,t_base in ((.52,range(1,128)),(62.92,range(1,256))):
  for base in t_base:
    t_end = reset + 120.
    rows=[row(0.,base,[(base-1,2,70),(base,3,71)]),row(reset,0),row(reset+60.,0),row(t_end,0),row(t_end+.52,1,[(1,0,31)])]
    rises=[(t_end+.01,1,3.0,"knock")]
    expected=([(31,t_end+.01)],[],[(0.,reset)])
    assert check(rows,rises)==expected,(base,reset,check(rows,rises))
    passed+=1
    # A same-count byte-identical record bridges a later quiet interval once live.
    bridge = row(t_end+61.,1,[(1,0,31)])
    assert check(rows+[bridge],rises)==expected,(base,reset,check(rows+[bridge],rises))
    passed+=1
    # A changed count across quiet must produce a silence once this segment is live.
    other = row(t_end+61.,2,[(2,0,41)])
    assert check(rows+[other],rises)==(expected[0],expected[1],expected[2]+[(t_end+.52,t_end+61.)]),(base,reset,check(rows+[other],rises))
    passed+=1
print(f"{passed} reset/empty/bridge/active-gap independent permutations passed")
