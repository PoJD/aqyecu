"""Read-only A027 replay on aqyecu b568dcb1 with canfuel 498b784a alongside.
Run from the aqyecu root with Python 3 and the path of the private ORIGINAL as argument.
No adapter or connection to a vehicle. No binaries are written.
Assertions describe the reviewed revision. Update the expectations after fixes.
"""
import subprocess
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(p).resolve()) for p in ("ecu", "tools")]
import m59img as im
import m59bus as bus
import m59tel as tel
import m59tune as tune
import m59shift as shift
import preflash
import test_tunestep as fixture
import ecuframe
import knockbus

def rebuild(orig):
    releases = json.loads(Path("ecu/tel_releases.json").read_text())
    gate = json.loads(Path("ecu/preflash.json").read_text())
    pair = []
    for n in (15, 16):
        rec = releases[str(n)]
        img = im.shaped(orig, rec["recipe"])[0]
        digest = hashlib.sha256(img).hexdigest()
        assert digest == rec["sha256"]
        assert len(img) == 262144
        assert (sum(img) - sum(orig)) % 65536 == 0
        chunks = [(0x200,0x400),(0x500,0x1b00),(0x1c00,0x1f00),(0x2020,0xbf00),(0xc000,0x3c000)]
        total = sum(sum(img[a:b]) for a,b in chunks) % 65536
        assert total == int.from_bytes(img[0xbf00:0xbf02], "big") == 0xa808
        v = gate[digest]
        assert v["passed"] and all(c["passed"] for c in v["checks"])
        print(n, digest, "stored gate", v["format"], len(v["checks"]))
        pair.append(img)
    a, b = pair
    delta = {i for i in range(len(b)) if a[i] != b[i]}
    spark = {i for i in delta if 0xb750 <= i < 0xb850}
    expected = {im.spark_cell(r,l) for r in (3600,3800,4000,4600)
                for l in (130,140,150,160,180) if (r,l) != (3600,130)}
    assert spark == expected and all(b[i]-a[i] == 1 for i in spark)
    print("Different bytes",len(delta),"spark cells",len(spark))
    return b

def guard(img):
    def desk():
        d = tune.Desk(flash=img)
        d.release = 16
        d.ecu.extra = {**tel.DESK_CELLS,0xCDFB:0}
        d.ecu.boot()
        d.ecu.burst()
        assert d.read()["whole"] and not any(d.read()["cells"])
        return d
    changes = 0
    with tel.tel9(), tel.target():
        for c in (0,1,2,3,4):
            for source in range(4):
                d = desk()
                if c:
                    v = d.ask(tune.OP_CELL,tune.cell_of("cyl",c),1)
                    assert v["whole"] and not v["refused"]
                d.ecu.crank = True
                fixed = {0xcdf7+2*j: (8 if j==source else 0) for j in range(4)}
                got = []
                for i, load in enumerate((95,150,150),2):
                    slots, _ = d.cyl(125,load,fixed,burst=i)
                    got.append((bytes(slots).hex(),d.read()["fell"]))
                if not c:
                    assert got == [("00000000",False)]*3
                else:
                    target = bytearray(4)
                    target[tel.FIRING.index(c)] = 255
                    assert got == [("00000000",False),(target.hex(),True),("00000000",True)], got
                    changes += 1
                if c == 4 and source == 2:
                    print("A027.1 cyl 4",got)
    print("Late guard", changes, "of 16 nonzero pairs, zero in four default controls")

def test_gate():
    cases = [shift.Moment(i/100,0,132,132,.9,3,True,"low") for i in range(100)]
    with patch.object(shift,"shifts",return_value=(cases,0,0)):
        ok, why = preflash.upshift(SimpleNamespace(img=b""),None,"reset")
    print("A027.2 synthetic stuck",ok,why)
    assert ok and not shift.kept_model(cases) and all(m.stuck for m in cases)

def advice():
    for step,fall in ((0,1.0),(2,None)):
        cells = fixture.cells(full_4600=1,cyl_4=step)
        state = fixture.ts.cyl_state(cells,False)
        r = fixture.made(stood=cells,fell=fall,pull={(4300,(1,),True):80.0})
        r = r._replace(release=16,cyl=({(4,step,state[1]):40.0},{},{state:[40.,0]}))
        verdicts, report = fixture.said(r,fuel=False)
        if fall:
            assert verdicts["cyl",4].word == "go"
        else:
            assert "THE CYLINDERS' STEPS NOT TO BE KEPT YET" in report
            assert "THE SPARK AS IT STANDS MAY BE KEPT" in report
        print("A027.4", "fell" if fall else "unfinished", verdicts["cyl",4].word, report.splitlines()[-1])

def capture(path,missing):
    rec = tune.record(cells={20:2} if missing else {11:3,20:3},kind=tune.TEMP,release=16)
    with path.open("w") as out:
        def emit(key,payload):
            print(f"t{key:03x}8{payload.hex()}{n*10:04x}",file=out)
        for n in range(4500 if missing else 800):
            if n%16 == 8:
                emit(0x6B2, bytes.fromhex("6010818a827f009e"))
            emit(0x1a0,bytes.fromhex("0000206700000000"))
            emit(0x280,bytes.fromhex("00c2204ec2da0096" if missing or n%2 else "00c5204ec2da0096"))
            emit(bus.FAST,bus.encode(bus.FAST,n,{}))
            if not missing or n%4 != 3:
                emit(bus.CYL,bus.encode(bus.CYL,n,{}))
            if n%4 == 1:
                emit(bus.REST,bus.encode(bus.REST,n,{"page":0,"load":14200}))
            if n%40 == 27:
                emit(bus.REST,bytes([112+n%16])+rec[:7])
            if n%40 == 31:
                emit(bus.REST,bytes([128+n%16])+rec[7:])

def readings():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"missing_z1.txt"
        capture(path,True)
        rows = ecuframe.read_both(str(path))[0]
        counts = {c:len(s) for c,(s,_) in ecuframe.retards(rows).items()}
        r = fixture.ts.read(str(path))
        v, report = fixture.said(r,fuel=False)
        print("A027.3 sample counts",counts, v["cyl",4])
        assert counts[4] == 0 and v["cyl",4].word == "go"
        path = Path(tmp)/"gears_z1.txt"
        capture(path,False)
        assert knockbus.own_steps(str(path))
        text = subprocess.check_output([sys.executable, "-B", "tools/knockbus.py", "--gears", str(path)], text=True)
        print("A027.6",text[:250])
        assert "ecuframe.py --knocks" not in text and "1 knocks at least" in text

def alignment():
    # Capture 146, lines 2, 1592037 and 1592046, as read on the reviewed commit.
    stamps = [v - 0xd0ef + 46*60001 for v in (0xbd38,0xbd4d)]
    assert stamps == [2754999,2755020]
    print("A027.5 observed milliseconds", stamps, "replay lead error", stamps[1]-2755000)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Pass the path to the original 256 KiB image")
    guard(rebuild(Path(sys.argv[1]).read_bytes()))
    test_gate()
    readings()
    advice()
    alignment()
