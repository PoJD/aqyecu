#!/usr/bin/env python3
"""A022. Offline checks for PoJD/aqyecu f5da190c. Run from the repository root.
The default checks and --logs use the public code and fixtures. Only the
optional --original PATH checks require a local original image. They build
R11 to R13 in memory and exercise R13 in the emulator. No hardware or network.
For --logs, check out canfuel alongside it or set CANFUEL as for abtest.py.
The centre and targets come from ecu/README.md, lines 7405 to 7408.
Printed fuel tuples use cylinder order 1, 2, 3, 4.
"""
import argparse
import bisect
from collections import Counter
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.dont_write_bytecode = True
CENTRE = (128, 137, 132, 131)  # R13 centre, in ECU firing order
TARGETS = (1229, 1229, 0, 0)
SHA = "19f75bf9dfdf72603f5d745ed1429bb5dbb40d5d10ccacd63a50d120b1743ce9"


def normal(four):
    return tuple(four[i] for i in (0, 3, 1, 2))


def quick_checks():
    """Synthetic decoded input at ecutry.session's listening boundary."""
    import abtest
    import ecutry
    import m59tel as t
    import m59try
    import m59tune

    expected = m59try.parse("tooth48+early30")
    record = dict(m59tune.read(bytes(14), 13), whole=True)
    for kept in (None, expected):
        status = m59try.read(expected, 0, 0, 0 if kept is None else 128 + kept)
        assert status["kept"] == kept
        state = dict(new=True, release=13, alike=2, rpm=0,
                     records=[(0, record), (1, record)], trials=[(0, status), (1, status)])
        out = io.StringIO()
        with patch.object(ecutry.ecutune, "heard", return_value=([], [], state, 1)):
            rc = ecutry.session(None, None, False, None, out=out, expect=expected, release=13)
        assert rc == 0 and "AS EXPECTED" in out.getvalue()
        print("Simulated --expect, kept", kept, "exit", rc)

    reach = t.RULE_13.reach
    limits = [(max(t.FUEL_LOW, c-reach), min(t.FUEL_HIGH, c+reach)) for c in normal(CENTRE)]
    assert limits == [(124, 134), (125, 137), (131, 140), (126, 138)]
    assert normal(t.display_four(8158, CENTRE, reach)) == (131, 125, 137, 135)
    assert t.display_four(9515, CENTRE, reach) is None
    print("R13 trim limits in cylinder order", limits)
    print("8158", normal(t.display_four(8158, CENTRE, reach)))
    assert abtest.band_judged({"health": (30, 28, -2, .25, 18)}) == ("B", "under")
    assert abtest.band_judged({"health": (37, 31, -6, 2, 13)}) == ("B", "unsized")
    assert abtest.band_judged({"health": (37, 31, -6, 2, 5)}) == ("few", None)
    print("A021 band checks passed")


def replay_trim(status, batches, t):
    """Single-window predictions only. The first observed change anchors phase."""
    changes = [(z, r["four"]) for i, (z, r) in enumerate(status)
               if not i or r["four"] != status[i-1][1]["four"]]
    ct = [z for z, _ in changes]

    def at(tm):
        return changes[bisect.bisect_right(ct, tm)-1][1]

    for lo, hi in [(802, 1250), (2506, status[-1][0])]:
        elapsed = [0.0]*4
        for (z, r), end in zip(changes, ct[1:]+[status[-1][0]]):
            dt = max(0, min(hi, end) - max(lo, z))
            for k, byte in enumerate(r):
                if byte in (t.FUEL_LOW, t.FUEL_HIGH) or abs(byte-CENTRE[k]) == 6:
                    elapsed[k] += dt
        print("  Observed at limit [s], last value held", (lo, hi),
              normal([round(x, 2) for x in elapsed]))
    first = next(z for z in ct if z > 2506)
    anchor = bisect.bisect_right([x[0] for x in batches], first)-1
    print("  First changed status, last batch before it:", first, batches[anchor][0])
    for shift in (-1, 0, 1):
        outcomes = Counter()
        for i in range(anchor+shift+64, len(batches), 64):
            tm = batches[i][0]
            if tm+1.8 > status[-1][0]:
                break
            block = batches[i-63:i+1]
            if any(len(q) != 4 or stride != 1 for _, _, q, stride in block):
                outcomes["incomplete"] += 1
                continue
            sums = [min(65535, target+sum(t.trim_count(q[c][1], t.RULE_13)
                                         for _, _, q, _ in block))
                    for target, c in zip(TARGETS, t.FIRING)]
            expected = list(at(tm-1.8))
            move = t.trim_steps(sums, expected, CENTRE, rule=t.RULE_13)
            if move:
                high, low, n = move
                expected[high] += n
                expected[low] -= n
            key = "change" if move else "hold"
            outcomes[key if tuple(expected) == at(tm+1.8) else "mismatch"] += 1
        print("  Phase offset", shift, dict(outcomes))
        if shift == 0:
            assert outcomes == {"hold": 117, "change": 35, "incomplete": 3}
        else:
            assert outcomes["mismatch"] == {-1: 2, 1: 3}[shift]


def ab_summary(name, ps, ab):
    try:
        from scipy.stats import t as student
        quantile = lambda df: student.ppf(.975, df)
    except ImportError:
        quantile = lambda df: {1:12.706205, 2:4.302653, 3:3.182446, 4:2.776445}.get(
            df, ab.student(.95, df))
    for title, group in (("all", ps),
                         ("<30", [p for p in ps if p["intake"] < 30]),
                         ("30-45", [p for p in ps if 30 <= p["intake"] < 45]),
                         (">=45", [p for p in ps if p["intake"] >= 45])):
        if len(group) < 2:
            continue
        d = ab.differences(group)
        parts = []
        for k in ("health", "steps"):
            a, b, delta, se, n = d[k]
            scale = 100/a if k == "steps" else 1
            parts.append(f"{k} {scale*delta:+.2f} +/- {scale*se*quantile(n-1):.2f}")
        verdict = ab.band_judged(d) if title != "all" else "pooled"
        print(f"  {name:16s} {title:6s} n={len(group):2d}", *parts, verdict)


def lagged(data, start):
    """Dense half-turn series from the repository's offline alignment.
    No claim that this time alignment is available to a live controller.
    """
    import cylscan
    import numpy as np
    ev = cylscan.track(data['e'], bisect.bisect_left(data['e'], (start,)))
    run = cylscan.Run(ev)
    assert run.name_by_mark(cylscan.frame_ms(data))
    seen = {k - ev[0][2] for _, _, k in ev}
    cols, skips, streak = [], 0, 0
    for i in range(len(run)):
        skips = 0 if i in seen else skips + 1
        streak = streak + 1 if skips < 2 else 0
        if streak > 32:
            phase = [int(c == run.cyl(i)) for c in (1, 2, 3, 4)]
            history = [run.R[j] - 800.0 for j in range(i-1, i-33, -1)]
            cols.append(phase + history + [run.R[i] - 800.0])
    return np.array(cols)


def predictor(datasets):
    """OLS. Fit only to 140. Use the same complete rows for each history."""
    import numpy as np
    train = datasets[0]
    print("  Observations 140, 141, 142:", [len(d) for d in datasets])
    for n in (1, 2, 4, 8, 16, 32):
        beta = np.linalg.lstsq(train[:, :4+n], train[:, -1], rcond=None)[0]
        rmse = [float(np.mean((d[:, -1]-d[:, :n+4]@beta)**2)**.5) for d in datasets]
        print("  History", n, "RMSE in rpm (train 140, test 141, 142):",
              [round(q, 5) for q in rmse])


def capture(path, num, datasets):
    import abtest as ab
    import loadstep as load
    import canlog
    import ecuframe as ec
    import m59tel as t
    print("Reading", path.name, flush=True)
    file = str(path)
    frames = canlog.parse_file(file)
    both = ec.read_both(file, frames)
    rows, _, second = both
    status = ec.fuel_status(file, frames)
    # marks() is used only for the separate tooth report in the third
    # return value of pairs_of. No tooth audit is attempted here.
    with patch.object(ec, "read_both", return_value=both), patch.object(ab, "marks", return_value=[]):
        data = ab.cylscan.read(file, frames)
        with patch.object(ab.cylscan, "read", return_value=data):
            if num >= 140:
                try:
                    datasets.append(lagged(data, 2505.18 if num == 140 else 0))
                except ImportError:
                    print("  NumPy unavailable. Skipping auxiliary predictor.")
            cycles = load.cycles(load.read(file, frames))
            print("  Multi-signal cycles", len(cycles))
            assert len(cycles) == {138: 19, 140: 14, 141: 13, 142: 18}[num]
            if num == 140:
                replay_trim(status, ec.evaluations_by_batch(rows), t)
                return cycles
            order, = ab.blocks_of(second)
            lo, hi = order[0][2], order[-1][3]
            assert order[0][0] == 0
            held = Counter(normal(s["four"]) for z, s in status if lo <= z <= hi)
            print("  First block seen [s]", round(order[0][3]-lo, 3),
                  "fuel statuses during order", dict(held))
            if num == 141:
                assert held == {(130, 128, 139, 131): 6679}
            if num == 142:
                assert held == {(131, 128, 140, 129): 6708}
            v = ab.fan(second, lo-ab.FAN_HALF_S, hi+ab.FAN_HALF_S)
            m = [(r["at"], r["off_at"]) for r in cycles]
            grid = Counter()
            i = 0
            while lo + i/10 < hi:
                z = lo + i/10
                grid[tuple(int(any(x <= z < y for x, y in spans)) for spans in (v, m))] += 1
                i += 1
            print("  (voltage, multi) on grid [s]", {k:n/10 for k, n in grid.items()})
            # Hold the analysis fixed. Swap only the load mask. The last row
            # is a separate sensitivity check, no estimated on-load correction.
            union = []
            for x, y in sorted(v+m):
                if union and x <= union[-1][1]:
                    union[-1] = (union[-1][0], max(y, union[-1][1]))
                else:
                    union.append((x, y))
            correct = ab.without_fan

            def off_only(blocks):
                return correct({j:(off, None) for j, (off, _) in blocks.items()})

            for name, spans, fn in [("voltage", v, correct), ("multi", m, correct),
                                    ("both-say-off", union, off_only)]:
                with patch.object(ab, "fan", return_value=spans), \
                     patch.object(ab, "without_fan", side_effect=fn):
                    pairs, _, _ = ab.pairs_of(file, frames=frames)
                ab_summary(name, pairs, ab)
            return cycles


def logs(repo):
    import loadstep as load
    import gc
    cycles, datasets = [], []
    print("Delta B-A, nominal paired 95% half-width, IH points and steps %.")
    print("SciPy t quantile if installed, else abtest.student approximation.")
    for num in (138, 140, 141, 142):
        path, = (repo/"test"/"fixtures").glob(f"{num}_*.txt")
        runs = capture(path, num, datasets)
        if num != 138:
            cycles.extend(runs)
        gc.collect()
    if len(datasets) == 3:
        predictor(datasets)
    both = [r for r in cycles if r["before"] and r["after"]]
    assert (len(cycles), len(both)) == (45, 42)
    assert all(load.ratios([r])[0] < 1 for r in cycles)
    assert all(load.ratios([r], ("on",), (k,))[0] < 1
               for r in both for k in ("before", "after"))
    for rs in (cycles, both):
        print("  Cycles, lower scatter than pooled available sides:", len(rs),
              sum(load.ratios([r])[0] < 1 for r in rs))
        for keys in [("before", "after"), ("on",)]:
            print("  ", keys, load.figures(load.total([r[k] for r in rs for k in keys if r[k]])))
        print("  on/off, after/before", load.ratios(rs)[0],
              load.ratios(rs, ("after",), ("before",))[0])
    print("  Lower than each side separately:",
          sum(all(load.ratios([r], ("on",), (k,))[0] < 1
                  for k in ("before", "after")) for r in both), "of", len(both))


def source_model():
    """Model the public integer rule. No machine-code execution or CAN I/O."""
    import m59tel as t
    rule = t.trim_rule(13)
    goals = t.target_starts(t.target_data({1: -0.3, 3: -0.3}))
    assert goals == TARGETS and rule.window == 64
    assert tuple(t.FIRING) == (1, 3, 4, 2)

    def vec(words):
        return [t.trim_count(w, rule) for w in words]

    def finish(partial, tail, fuel=CENTRE):
        sums = [min(65535, ((x+y) & 65535)+goal)
                for x, y, goal in zip(partial, vec(tail), goals)]
        return sums, t.trim_steps(sums, fuel, CENTRE, rule=rule)

    def repeat(words, n):
        return [v*n for v in vec(words)]

    # A numerical example with a legal centre and a blocked extreme pair.
    q = (80, -150, 0, -200)
    fuel = t.display_four(8158, CENTRE, rule.reach)
    sums, move = finish(repeat(q, 63), q, fuel)
    assert move is None and sums[0]-sums[1] >= rule.dead
    assert t.trim_near((132, 136, 135, 125), CENTRE, rule.reach)
    print("Blocked pair, sums and four", normal(sums), normal(fuel))

    # Compare finishing one mixed window with starting a fresh window.
    u = (180, 0, 0, -180)
    v = tuple(-s for s in u)
    mixed = finish(repeat(u, 63), v)[1]
    fresh = finish(repeat(v, 63), v)[1]
    assert (mixed, fresh) == ((0, 3, 3), (3, 0, 2))
    print("Old 63 + new 1, new 64 (gain, donor, step) in firing order, zero-based", mixed, fresh)

    # Count decisions that differ from the intact model across three baselines.
    trials = [((0, 0, 0, 0), 22), ((12, -9, 8, -11), 21), ((-22, -19, 17, 15), 19)]
    for q, expected in trials:
        partial = repeat(q, 63)
        baseline = finish(partial, q)[1]
        different = []
        for i in range(4):
            for bit in range(16):
                altered = partial.copy()
                altered[i] ^= 1 << bit
                if finish(altered, q)[1] != baseline:
                    different.append((i, bit))
        assert baseline is None and len(different) == expected
        print("C62 model, firing order input", q, "baseline", baseline,
              "different decisions", len(different), "of 64")


def context_table(im, original, t):
    """Isolate Bosch's writer. Synthetic RAM values, no claim of OBD availability."""
    import m59ecu
    for a, b in [(0x2ff4, 0x32b5), (0x3548, 0x35cd), (0x775b, 0x775b+t.CODES_N),
                 (t.CODES, t.CODES+5*t.CODES_N)]:
        assert original[a:b] == im[a:b]
    ecu = m59ecu.Ecu(im, company=False)
    ecu.power()
    cpu, ram = ecu.cpu, ecu.m
    ram[0x18:0x1a] = (0x01e0).to_bytes(2, "little")

    def call(pc):
        cpu.pc = pc
        cpu.push(0x7000)
        assert cpu.run(stop=[0x7000], limit=2000) == 0x7000

    call(0x2ff4)
    assert ram[0xc0e6] == 0 and ram[0xc046:0xc0e6] == bytes([255])*160
    locs = (0xc884, 0xc994, 0xcd6e, 0xcd6f, 0xd26e, 0xc803,
            0xc825, 0xc913, 0xc935, 0xca8c, 0xca8d, 0xd279)
    found = []
    for i in range(t.CODES_N):
        code = im[t.CODES+5*i:t.CODES+5*i+5]
        if code[0] != 3 or code[-1] > 4:
            continue
        j = len(found)
        for k, a in enumerate(locs):
            ram[a] = 50+13*j+k
        ram[0xe0], ram[0xe1], ram[0xe5] = i, 0, 1
        expected = [i, 1] + [ram[a] for a in locs[:9]] + [im[0x775b+i]]
        expected += [ram[a] for a in locs[9:]] + [j]
        call(0x3137)
        assert ram[0xc046+16*j:0xc056+16*j] == bytes(expected)
        assert ram[0xc0e6] == j+1
        found.append((i, "P"+code.hex()[:4]))
    codes = ["P0300", "P0301", "P0303", "P0304", "P0302"]
    assert found == list(enumerate(codes * 2, start=18))
    print("Bosch writer, ten synthetic records verified:", found)


def boundary_tests(im, t):
    import m59try as trial
    import m59tune as tune

    def boot(kam=None):
        e = t.Ecu6(im, {**t.DESK_CELLS, 0xCDFB:0}, kam)
        e.burst()
        e.crank = True
        e.burst()
        e.run(burst=1)
        return e

    def cell(e, key):
        return e.kam[key-t.KAM[0]]

    def four(e):
        return tuple(e.status()[2:6])

    def step(e, words=(0,)*4, *, new=True, request=None, **kw):
        n = (cell(e, t.T_LAST) >> 3) + int(new)
        cells = {**trial.IDLE, **t.trim_cells(n, words, **kw)}
        e.run(burst=3, cells=cells, frame=request)

    def advance(e, n, words=(0,)*4, **kw):
        for _ in range(n):
            step(e, words, **kw)

    # trial.IDLE, tune.request and Ecu6 are emulator inputs only.
    a = trial.parse("tooth48")
    b = trial.parse("tooth48+early30")
    positive, negative = (256, 0, 0, -256), (-256, 0, 0, 256)
    shifted = (131, 137, 132, 128)
    new_order = tune.request(trial.OP_TRY, 2, a, b, 9, 64)
    for mode in ("STAND", "RESTORE", "TRY"):
        e = boot()
        if mode == "RESTORE":
            step(e, new=False, request=tune.request(trial.OP_STAND, 1, a))
        req = {"STAND": tune.request(trial.OP_STAND, 2, a),
               "RESTORE": tune.request(trial.OP_RESTORE, 2),
               "TRY": new_order}[mode]
        advance(e, 32)
        assert four(e) == CENTRE and cell(e, t.T_SETTLE) == 32
        carried, entry_moves = 0, []
        expected_mode = {"TRY": 128+a, "STAND": a, "RESTORE": b}[mode]
        for n in range(64):
            assert cell(e, t.T_N) == 4*n
            r = copy.deepcopy(e)
            step(r, new=False, request=req)
            assert r.can[trial.NOW] == expected_mode
            carried += cell(r, t.T_N) == 4*n and n > 0
            u = copy.deepcopy(e)
            step(u, negative, request=req)
            assert u.can[trial.NOW] == expected_mode
            if four(u) != CENTRE:
                entry_moves.append(n)
            if n < 63:
                step(e, positive)
        assert carried == 63
        step(r, negative)
        assert four(r) == (CENTRE if mode == "TRY" else shifted)
        print(mode, "partial windows still present at acceptance, no new batch",
              carried, "of 63. After next opposite sample at 63/64:", normal(four(r)))
        assert entry_moves == [63] and four(u) == shifted
        print(mode, "with new batch at acceptance: changed for n =", entry_moves, normal(four(u)))
        if mode == "TRY":
            step(u, negative)
            assert four(u) == shifted and not cell(u, t.T_N)
    advance(e, 100, speed=40)
    advance(e, 32, negative)
    assert cell(e, t.T_N) == 252
    step(e, negative)
    assert four(e) == shifted
    print("After 100 ineligible and 32 settling batches:", normal(four(e)))

    e = boot()
    advance(e, 32+63)
    control = copy.deepcopy(e)
    step(control)
    assert four(control) == CENTRE
    dist = Counter()
    for bit in range(64):
        r = copy.deepcopy(e)
        r.kam[t.T_SUMS-t.KAM[0]+bit//8] ^= 1 << (bit%8)
        step(r)
        assert t.trim_near(four(r), CENTRE, 6)
        assert r.status()[7] == t.crc8(r.status()[:7])
        dist[max(abs(x-y) for x, y in zip(four(r), CENTRE))] += 1
    print("Synthetic single-bit perturbations, max movement -> count:", dict(dist))
    assert dist == {0:42, 1:6, 2:2, 3:14}

    # Synthetic sums. The observed four alone come from the car.
    observed = (131, 137, 135, 125)
    k = bytearray(t.KAM[1]-t.KAM[0])
    k[:t.RECORD] = t.record6(t.KIND_RESTORE, observed, 1, im[t.TEL6_DATA:t.TEL6_DATA+2])
    e = boot(k)
    assert four(e) == observed
    advance(e, 32)
    advance(e, 64, (80, -150, 0, -200))
    off = t.T_SUMS-t.KAM[0]
    sums = [int.from_bytes(e.kam[off+i:off+i+2], "little") for i in range(0, 8, 2)]
    assert normal(sums) == (35277, 29568, 31565, 32768)
    assert four(e) == observed and t.trim_steps(sums, observed, CENTRE, rule=t.RULE_13) is None
    assert sums[0]-sums[1] >= t.RULE_13.dead
    assert t.trim_near((132, 136, 135, 125), CENTRE, 6)
    print("Limit test: sums and unchanged four", normal(sums), normal(four(e)))


def desk(repo, path):
    import m59img
    import m59tel as t
    original = path.read_bytes()
    ledger = json.loads((repo/"ecu"/"tel_releases.json").read_text(encoding="utf-8"))
    for number in ("11", "12", "13"):
        spec = ledger[number]
        im = bytes(m59img.shaped(original, spec["recipe"])[0])
        digest = hashlib.sha256(im).hexdigest()
        if digest != spec["sha256"]:
            raise SystemExit(f"Unexpected image for R{number}")
        print("R"+number, digest)
    if digest != SHA:
        raise SystemExit("Different R13. Use the reviewed revision.")
    assert t.target_starts(im[t.TRIM_TARGET:t.TRIM_TARGET+8]) == TARGETS
    with t.tel9(), t.target():
        boundary_tests(im, t)
    context_table(im, original, t)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="aqyecu checkout")
    parser.add_argument("--logs", action="store_true", help="read 138, 140, 141 and 142")
    parser.add_argument("--original", type=Path, help="local original.bin for in-memory checks")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use normal Python with assertions enabled.")
    repo = args.repo.resolve()
    sys.path[:0] = [str(repo/"tools"), str(repo/"ecu")]
    quick_checks()
    source_model()
    if args.original:
        desk(repo, args.original.resolve())
    if args.logs:
        logs(repo)


if __name__ == "__main__":
    main()
