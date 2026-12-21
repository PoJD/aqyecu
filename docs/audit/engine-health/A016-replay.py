"""Offline audit of aqyecu 83730ead5. From repo root pass a private original.
No adapters, flashing, file writes or network. Python 3, standard library.
Use python3 -B A016-replay.py /path/to/original.bin
"""
import sys
import hashlib
import json
from pathlib import Path
from unittest.mock import patch

ecu = Path.cwd() / 'ecu'
sys.path.insert(0, str(ecu))
import m59img as im
import m59tel as t
import m96dis as dis

B = (128, 138, 134, 128)
words = (0, 256, -256, 0)
sha = hashlib.sha256

def require(test, reason):
    if not test:
        raise RuntimeError(reason)

def inspect(original):
    releases = json.loads((ecu / 'tel_releases.json').read_text())
    images = []
    for key in ('3', '4'):
        rec = releases[key]
        img = bytes(im.shaped(original, rec['recipe'])[0])
        require(len(img) == 262144 and sha(img).hexdigest() == rec['sha256'], 'wrong image')
        checksum = sum(sum(img[a:b]) for a,b in (
            (0x200,0x400), (0x500,0x1B00), (0x1C00,0x1F00),
            (0x2020,0xBF00), (0xC000,0x3C000))) & 65535
        require(checksum == int.from_bytes(img[0xBF00:0xBF02], 'big') == 0xA808, 'checksum')
        print(key, sha(img).hexdigest(), hex(checksum))
        images.append(img)
    old, new = images
    require(sha(new).hexdigest() == '7fff1d4aabbc6fda392515919f13f31877d9da9000c72a7d49e3422262245afc', 'requires R4')
    changes = {i for i,(a,b) in enumerate(zip(old,new)) if a!=b}
    for lo,hi,n in [(0x6cc8,0x6cce,6),(0x92de,0x92ee,16),(0xbd00,0xbe01,98),
                    (0xbe1c,0xbe2c,16),(0x1fe5c,0x1fec8,5),(0x22900,0x22f80,1368),
                    (0x230c5,0x230c6,1),(0x23100,0x234ce,974)]:
        part = changes.intersection(range(lo,hi))
        require(len(part)==n, hex(lo))
        changes -= part
    require(not changes, 'unaccounted diff')
    print('2484 changes accounted for. Original to R4',sum(a!=b for a,b in zip(original,new)))
    hits = []
    for ins in dis.disasm(new,0x23100,0x234ce):
        p = ins.off
        if new[p:p+2] in (b'\xa3\x01',b'\xc3\x01') and new[p+2]&1:
            hits.append(p)
            print(hex(p),new[p:p+5].hex(' '),ins.text)
    require(len(hits)==16,'unexpected LD/ST count')
    return new

def started(flash):
    e=t.Ecu6(flash)
    e.burst()
    e.crank=True
    e.burst()
    e.run()
    require(t.status6(e.status()) == dict(source='IMAGE', locked=True, rejected=False,
             four=B, number=0, release=4, whole=True), 'unexpected initial state')
    return e

def step(e,i,values=words,**kw):
    e.run(burst=i%16,cells=t.trim_cells(i,values,**kw))

def reboot(e):
    e.boot()
    e.burst()
    return t.status6(e.status())

def replay(img):
    e=started(img)
    for i in range(1,33):
        step(e,i)
    old=t.Cpu.ww
    def strict(cpu,a,v):
        if a & 1:
            raise ValueError(f'odd word store at {a:04X}, next PC {cpu.pc:04X}')
        old(cpu,a,v)
    with patch.object(t.Cpu,'ww',strict):
        try:
            step(e,33)
        except ValueError as exc:
            print('Strict model, sample 33:',exc)
            require('E8F7' in str(exc),'wrong stop')
        else:
            raise RuntimeError('missing alignment failure')
    for fault in ('none','mask extended ID bits','one status bit'):
        e=started(img)
        for i in range(1,289):
            if fault=='mask extended ID bits':
                e.can[t.T_LAST] &= 0xe0
                e.can[t.T_SETTLE] = 0
            if fault=='one status bit' and i==288:
                e.can[t.ST_BYTES+1] ^= 8
                require(not t.status6(e.status())['whole'],'CRC should disagree')
            step(e,i)
        print(fault, 'window count', e.can[t.T_N], 'last pass instructions',e.n)
        print('  before restart',t.status6(e.status()))
        print('  after restart ',reboot(e))
    e=started(img)
    for i in range(1,33+256*3):
        step(e,i,rpm=30)
        if i in (288,544,800):
            print('1200 rpm',i, t.status6(e.status())['four'],e.n)
    require(t.status6(e.status())['four']==(128,140,132,128),'cylinder 3 cap')
    e=started(img)
    for i in range(1,289):
        step(e,i,(0,0,0,0))
    require(t.status6(e.status())['four']==B,'equal four')
    print('Equal input, unmodified model', t.status6(e.status()))
    for cond in ({'speed':1},{'rpm':31},{'loop':False},{'band':False},{'counting':False}):
        e=started(img)
        for i in range(1,40):
            step(e,i,**cond)
        require(e.can[t.T_N]==0 and e.can[t.T_SETTLE]==0, str(cond))
    print('Five learning gates held')
    e=t.Ecu6(img)
    e.burst()
    for i,op in enumerate((t.OP_SET,t.OP_FIX,t.OP_RESTORE),1):
        e.request(t.request6(op, (130,136,134,128) if op==t.OP_SET else None, i))
        st=t.status6(e.status())
        require(st['whole'] and not st['rejected'] and st['number']==i, str(st))
        print('Stopped',t.OPS8[op],st['source'],st['four'])
        if op!=t.OP_SET:
            require(reboot(e)['source']==st['source'],'wrong restart state')
    for op in (t.OP_FIX,t.OP_RESTORE,t.OP_SAVE,t.OP_SET):
        e=started(img)
        frame=t.request6(op, B if op in (t.OP_SAVE,t.OP_SET) else None,1)
        e.run(frame=frame)
        status=t.status6(e.status())
        require(status['whole'] and status['rejected']==(op!=t.OP_SET),str(status))
        print(t.OPS8[op],status['source'],'rejected',status['rejected'])
    e=started(img)
    e.run(cells={t.CFG_3:0x70},frame=t.request6(t.OP_SET,B,1))
    print('Synthetic object, DLC=7 with agreeing RAM tail',t.status6(e.status()))

if __name__=='__main__':
    replay(inspect(Path(sys.argv[1]).read_bytes()))
