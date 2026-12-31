"""A036.5a/b: synthetic public Page 13 only; run from the aqyecu repository root."""
import sys
sys.path[:0] = ["tools","ecu"]
import busframes
import ecuframe as ef
from m59bus import REST

def record(number, slot, loud):
    return [((number & 63) << 2) | slot, loud, 25]

def row(t, count, *records):
    body = [b for r in records for b in r]
    body += [0] * (6 - len(body))
    n, p, _, fields = busframes.fields_of(REST, bytes([0xD3, *body, count & 255]))
    return ef.Row(t, n, p, fields)

def pair(base, start, level=30):
    return tuple(record(base + i, (i - 1) % 4, level+i) for i in (start, start+1))

rises = [(t,c,3.0,"knock") for t,c in zip((.12,.16,.20,.24,.28,.32),(1,3,4,2,1,3))]
def summary(rows, found=()):
    got,lost,gaps=ef.heard_knocks(rows,found)
    return [(g.loud,g.rise) for g in got],lost,gaps

for base in range(256):
    first = row(0., base, *pair(base,-1,70))
    before = [first, row(.52,base+6,*pair(base,1)), row(1.04,base+6,*pair(base,3))]
    for tag, behind, expected_levels, expected_missing, expected_gaps in [
        ("disjoint", [row(63.44,base+6,*pair(base,5,40))], [31,32,33,34],[(0.,.52)]*2,[(1.04,63.44)]),
        ("continuous", [row(1.56,base+6,*pair(base,5))], list(range(31,37)),[],[]),
        ("bridged", [row(63.44,base+6,*pair(base,3)),row(63.96,base+6,*pair(base,5))], list(range(31,37)),[],[]),
    ]:
        got,lost,gaps=summary(before+behind,rises)
        assert ([g[0] for g in got],lost,gaps)==(expected_levels,expected_missing,expected_gaps),(base,tag,got,lost,gaps)
        if tag != "disjoint":
            assert [g[1] for g in got]==[k[0] for k in rises], (base,tag,got)
print("256x3 independently constructed gap/control cases passed")
start = [row(0.,0),row(62.4,0),row(62.92,1,record(1,0,31))]
assert summary(start,[(62.41,1,3.0,"knock")])==([(31,62.41)],[],[])
print("startup empty-zero gap and unique rise passed")

# A known backward count starts a new empty segment. No decision or record
# is present across the following long quiet stretch in the new segment.
restart = [row(0.,40,*pair(40,-1,70)),row(.52,0),row(62.92,0),row(63.44,1,record(1,0,31))]
result=summary(restart,[(62.93,1,3.0,"knock")])
print("known reset to empty-zero followed by quiet:",result)
expected=([(31,62.93)],[],[(0.,.52)])
if result != expected:
    print("extra post-reset gap and unique rise withheld; expected", expected)
    sys.exit(1)
