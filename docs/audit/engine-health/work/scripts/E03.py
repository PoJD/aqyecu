"""Offline R6 gate and paired page checks. Run from pinned aqyecu with -IB."""
import ast
from copy import deepcopy
from pathlib import Path
import struct
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path.cwd() / 'ecu'))
import m59tel as t

B = (128, 138, 134, 128)
ZERO = (0,) * 4
UP = (256, -256, 0, 0)


def work(e):
    return struct.unpack_from('<4H3B', e.kam, 0xC770 - t.KAM[0])


def run(e, k, words=ZERO, **gate):
    e.run(burst=3, cells=t.trim_cells(k, words, **gate))
    e.writes.clear()
    return work(e)


def start():
    maps = t.desk_maps()
    for addr, b in zip(t.DESK_MAPS.values(), B):
        maps[addr + t.MAP_IDLE] = b
    e = t.Ecu6(t.place(second=True, data=bytes.fromhex('8C 0F 06 00 1E 00')), maps)
    e.burst()
    e.crank = True
    e.burst()
    assert run(e, 0) == (*ZERO, 0, 0, 0)
    assert e.status() == t.state6(B, release=6, locked=True)
    return e


def interruptions():
    e = start()
    for k in range(1, 288):
        n = max(k - 32, 0)
        sums = tuple(x*n for x in (144, 112, 128, 128))
        assert run(e, k, UP) == (*sums, n, k % 8 * 8, min(k, 32))
    assert n == 255
    before = work(e)
    target = (129, 137, 134, 128)
    for gate in (dict(loop=False), dict(band=False), dict(counting=False),
                 dict(rpm=31), dict(speed=1)):
        f = deepcopy(e)
        assert run(f, 287, **gate) == before
        assert run(f, 295, **gate) == before  # same three bits
        assert run(f, 288, **gate) == (*sums, 255, 0, 0)
        assert run(f, 288) == (*sums, 255, 0, 0)
        for k in range(1, 33):
            assert run(f, 288+k) == (*sums, 255, k % 8 * 8, k)
        assert t.status6(f.status())['four'] == B
        assert run(f, 321) == (*(x+128 for x in sums), 0, 8, 32)
        assert t.status6(f.status())['four'] == target
        assert run(f, 322) == (*(128,)*4, 1, 16, 32)
    print('5 gates x held/alias/changed. After interruption: 32 skipped, step on 33', target)
    for source in (t.SRC_TEMP, t.SRC_SAVED, t.SRC_FALLBACK):
        f = deepcopy(e)
        f.can.update({t.DATA4+i: x for i, x in enumerate(t.state6(B, source, 6, locked=True))})
        assert run(f, 288) == before
    f = deepcopy(e)
    f.can[t.OURS] = 0
    assert run(f, 288) == before
    for field in ('rejected', 'unlocked', 'invalid_object', 'zero_rpm'):
        f = deepcopy(e)
        f.can.update({t.DATA4+i: x for i, x in enumerate(
            t.state6(B, release=6, locked=field != 'unlocked', rejected=field == 'rejected'))})
        if field == 'invalid_object':
            f.can[t.CTL0_4] = 0
        assert run(f, 289, rpm=0 if field == 'zero_rpm' else 20) == (
            *(x+128 for x in sums), 0, 8, 32)
        assert t.status6(f.status())['four'] == target
    print('4 blocked states, 4 completed on delta 2 (one addition)')
    for reset in ('stop', 'boot', 'logged'):
        f = deepcopy(e)
        if reset == 'stop':
            f.crank = False
        else:
            f.boot(None if reset == 'boot' else t.RESET_PLAIN ^ 1)
        f.burst()
        assert work(f) == (*sums, 0, 56, 0)
        f.crank = True
        f.burst()
        assert run(f, 7) == (*sums, 0, 56, 0)
        for k in range(1, 33):
            assert run(f, k+7) == (*sums, 0, (k+7) % 8 * 8, k)
        assert run(f, 40) == (*(128,)*4, 1, 0, 32)
    print('3 resets: old sums survive until first counted change. Equal first batch ignored')


def paired():
    # Only the offline accumulator class. Constants from tools/ecuframe.py:349-353.
    path = Path('tools/livepage.py')
    node = next(x for x in ast.parse(path.read_text(encoding='utf-8')).body
                if isinstance(x, ast.ClassDef) and x.name == 'TrimWindow')
    scope = dict(m59tel=t, CYLS=(1, 2, 3, 4),
                 ecuframe=SimpleNamespace(GAP_S=.1, FRESH_S=.06, BATCHES=8))
    exec(compile(ast.Module([node], []), str(path), 'exec'), scope)
    w = scope['TrimWindow']()
    e = start()
    for k in range(1, 289):
        v = 1792 if k == 32 else -1792 if k == 288 else 80
        run(e, k, (0, 0, v, 0))
        w.frame(0, dict(batch=k % 8, rough1=0, rough3=0), k*.15, True)
        w.frame(1, dict(rough4=v, rough2=0), k*.15+.01, True)
        if k == 32:
            assert w.made == 0 and w.cnt[4] == 1
        if k == 287:
            assert w.made == 255 and w.cnt[4] == 256
    assert w.made == 0 and w.cnt[4] == 1 and w._means()[4] == -7
    gap = work(e)[2] - work(e)[0]
    assert gap == 1163 and t.status6(e.status())['four'] == B
    assert w.last[4] == (255*5+112)/4096 > w.DEAD
    assert w.state()['last'][3] == .34
    print('C4 means: interpreter', gap/4096, 'page last', w.last[4], 'next', w._means()[4])


    # Give the estimator an explicit false gate, as if a stop were observed.
    # No factor change. Even this leaves the previous partial count intact.
    w = scope['TrimWindow']()
    fields = dict(rough1=0, rough3=0)
    for k in range(1, 288):
        w.frame(0, dict(fields, batch=k % 8), k*.15, True)
    w.frame(0, dict(fields, batch=7), 45., False)
    assert w.made == 255 and w.settle == 32
    for k in range(8, 41):
        w.frame(0, dict(fields, batch=k % 8), 60+k*.15, True)
    assert w.made == 0 and w.since == 'window'
    print('Unchanged factors: 255 retained across false gate, proxy wraps on change 33')


if __name__ == '__main__':
    with t.tel8():
        interruptions()
        paired()
