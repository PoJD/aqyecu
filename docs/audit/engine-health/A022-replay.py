#!/usr/bin/env python3
"""A022. Source and fixture checks for PoJD/aqyecu f5da190c.
Run from the root of that checkout. No binary, hardware, writes or network.
For --logs, check out canfuel alongside it or set CANFUEL as for abtest.py.
The centre and targets come from ecu/README.md, lines 7405 to 7408.
Printed fuel tuples use cylinder order 1, 2, 3, 4.
"""
import argparse
import bisect
from collections import Counter
import io
from pathlib import Path
import sys
from unittest.mock import patch

sys.dont_write_bytecode = True
CENTRE = (128, 137, 132, 131)  # R13 centre, in ECU firing order
TARGETS = (1229, 1229, 0, 0)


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="aqyecu checkout")
    parser.add_argument("--logs", action="store_true", help="read 138, 140, 141 and 142")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use normal Python with assertions enabled.")
    repo = args.repo.resolve()
    sys.path[:0] = [str(repo/"tools"), str(repo/"ecu")]
    quick_checks()
    source_model()
    if args.logs:
        logs(repo)


if __name__ == "__main__":
    main()
