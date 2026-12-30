"""Reproduce the R19 C82 observations offline from the project root.

python3 -IB docs/audit/engine-health/A035-teeth.py
python3 -IB docs/audit/engine-health/A035-teeth.py ORIGINAL

The optional argument enables an in-memory rebuild and instruction-level
tests on the audited third build. No image, capture or report is written.
The synthetic cases pin observations for this revision, including failures.
A changed result after a fix calls for review of the corresponding assertion.
"""
import argparse
import hashlib
import io
import sys
from pathlib import Path
from unittest.mock import patch

sys.path[:0] = [str(Path(p).resolve()) for p in ("ecu", "tools", "lab")]

import firstlook
import m59bus
import m59img
import m59tel as tel
import m59tune as tune
import teethscan

DIGEST = "5588b504565bbcd9f2665c449305631e222876d92d0dae2a041614e2e3cba582"


def selectors():
    """Present all pages. Hold one or both selector fields constant."""
    import test_firstlook

    own = dict(zip(("own1", "own3", "own4", "own2"), m59img.own_idle(19)))
    cells = dict(own, scan=(tel.SCAN_TABLE[0] + 12) & 255,
                 trial_now=m59img.own_setting(19))
    number, record = m59img.own_tune(19)
    lines = test_firstlook.capture(cells=cells, release=19, tune=list(record), base=number)
    for slots, pairs in (((0, 1, 2, 3), (0, 1)), ((0,), (0, 1)),
                         ((0, 1, 2, 3), (0,)), ((0, 1, 2, 3), (1,)), ((0,), (0,))):
        frames = []
        counts = {11: 0, 12: 0}
        for line in lines:
            if line.startswith(("t6B68B", "t6B68C")):
                page = int(line[5], 16)
                cycle = slots if page == 11 else pairs
                value = cycle[counts[page] % len(cycle)]
                if page == 11:
                    value |= (108 - 78) << 2
                line = line[:7] + f"{value:02X}" + line[9:]
                counts[page] += 1
            frames.append(firstlook.canlog.parse_line(line))
        assert None not in frames and min(counts.values()) >= 40
        out = io.StringIO()
        with patch.object(firstlook.canlog, "parse_file", return_value=frames), \
             patch.object(firstlook.os.path, "getsize", return_value=1):
            code = firstlook.look_at("a_z1.txt", 19, False, out)
        print(f"firstlook p11 {slots} p12 {pairs} frames {counts[11]}/{counts[12]} exit {code}")
        assert code == 0, out.getvalue()


def signs():
    """Mirror an interval where the first third has no difference."""
    for sign in (-1, 1):
        rows = [(0.96 * i, 1, 16, 16, 0 if i < 10 else sign * 3, 0, 2000.0)
                for i in range(30)]
        fig = teethscan.figure(rows)
        verdict = teethscan.judge(fig)
        print(f"thirds {tuple(round(x, 3) for x in fig[3])} rpm   {verdict}")
        assert verdict == ("second" if sign == -1 else "none")


def missing():
    """Probe the host's limits on discarded pages and counter restarts."""
    def sample(track, at, n, net):
        track.speed(at, 2000.0)
        payload = bytes((0xCF, 3, net & 255, (net >> 8) & 255, 0, 0, n, n))
        track.frame(at, m59bus.decode(m59bus.REST, payload))

    # A reset is observationally different from a genuine wrap if the
    # implied number of segments is too large for the time available.
    track = teethscan.Track()
    sample(track, 0, 80, 0)
    sample(track, 0.96, 0, 0)
    assert track.rows[0][2:4] == (176, 176)
    print("counts 80 to 0 in 0.96 s   host credits 176 segments per cylinder")

    # Four intervening pages of this pair were missed. This deliberately
    # tests the allowed arithmetic envelope, not a typical crank signal.
    track = teethscan.Track()
    sample(track, 0, 0, 0)
    sample(track, 4.80, 80, 80 * 420)
    value = track.rows[0][4]
    print(f"80 contributions at +420 us over 4.80 s   host reads {value:+.1f} us")
    assert abs(value + 399.2) < 1e-8


def compiled(original):
    """Run boot and step with steady rings at 2,000 and about 1,549 rpm."""
    recipe = next(k for k, r in m59img.RECIPES.items() if r.get("fuelsave") == 19)
    image = m59img.shaped(original.read_bytes(), recipe)[0]
    assert hashlib.sha256(image).hexdigest() == DIGEST
    print(f"R19 {DIGEST}")
    with tel.tel9():
        for gap, period in ((255, 15000), (256, 15000), (257, 15000), (512, 15000), (256, 19365)):
            cells = {tel.LATCH + 1: 0x38, tel.OURS: tel.OURS_KEY,
                     tel.X_REG: 750000 // period, tel.Y_REG: 14}
            cpu = tel._Banked(tel._data6(image, cells), image)

            def call(name):
                cpu._push(0xAAAA)
                cpu.run(tune.ENTRY[name], {0xAAAA})

            def step(i, cut):
                # Start the second ring so pass 44 sees 17 stamps in segment 24.
                origin = 2500 if period == 15000 else 24 * period + 11000 - 44 * 10000
                segment, count = divmod((i * 10000 + origin) * 30 // period, 30)
                cpu.m[0x98] = int(cut)
                cpu.m[0x3E] = segment % 4
                cpu.ww(tel.TEETH_NEXT, tel.TEETH_RING + 2 * count)
                cpu.ww(tel.TEETH_MARK, segment * period & 65535)
                for j in (9, 15, 24):
                    stamp = (segment - int(count < j)) * period + round(j * period / 30)
                    cpu.ww(tel.TEETH_RING + 2 * (j - 1), stamp & 65535)
                call("step")
                return sum(cpu.m[tel.TE_SEEN:tel.TE_SEEN + 4])

            call("boot")
            for i in range(45):
                before = step(i, True)
            assert before > 0
            for i in range(45, 45 + gap):
                assert step(i, False) == before
            assert not any(cpu.m[tel.TE_NET:tel.TE_SEEN])
            for n in range(1, 40):
                total = step(44 + gap + n, True)
                if n == 1:
                    wait = cpu.m[tel.TE_WAIT]
                if total > before:
                    break
            print(f"{period} us/segment   {gap} passes off   TE_WAIT {wait} on return   first increment on pass {n}")
            assert 0 < n < 39 and total > before
            assert (wait, n) == {255: (0, 32), 256: (30, 1), 257: (0, 33), 512: (30, 2)}[gap]
            if period == 19365:
                # The last cut ended in segment 24. Pass 301 sees segment 157
                # with eight stamps, so slot 24 still belongs to segment 156.
                net = int.from_bytes(cpu.m[tel.TE_NET:tel.TE_NET + 2], "little", signed=True)
                print(f"steady ring   C1 expected 0 us   actual {net:+d} us")
                assert net == 132 * period - 39 * 65536 == 276
    return image

def repeat_cut(image):
    """Observe a second cut on the full ECU simulator without forcing its bit."""
    import preflash

    e = preflash._overrun(image, 2000, wait=2.4)

    def advance():
        tick = e.m[tune.TICK]
        deadline = e.time + 0.1
        while e.m[tune.TICK] == tick and e.time < deadline:
            e.run(0.0001)
        assert e.m[tune.TICK] == (tick + 1) % 256
        return bool(e.m[0x98] & 1)

    def total():
        return sum(e.m[tel.TE_SEEN:tel.TE_SEEN + 4])

    assert e.m[tel.TE_WAIT] == 30 and total() > 0
    e.load, e.analog[preflash.PLATE] = 60, preflash.HALF
    off = 0
    for _ in range(131):
        off = 0 if advance() else off + 1
    assert off > 0
    last, seen = e.m[tel.TE_CALLED], total()
    e.load, e.analog[preflash.PLATE] = 14, preflash.SHUT
    while not advance():
        off += 1
        assert off < 320
    start, new, wait = e.time, e.m[tel.TE_CALLED], e.m[tel.TE_WAIT]
    while total() == seen:
        assert advance() and e.time - start < 0.5
    delay = e.time - start
    print(f"full ECU   {off} passes off   TE_CALLED {last} to {new}   "
          f"TE_WAIT {wait}   first count after {1000 * delay:.2f} ms")
    assert (off, last, new, wait) == (256, 144, 145, 30)
    assert 0 < delay < 0.02 and not e.resets


def sensitivity(seed, leak):
    """Feed ideal four-stamp observations into the released decoder.

    Run the lab plant at one microsecond resolution from 2500 to 1900 rpm.
    Use speed derived from the same stamps and omit packet and tooth losses.
    Only the page payload and estimator are under test here. The exact pass
    schedule, cylinder phasing on a car and the hardware are outside this model.
    """
    import compress
    import numpy as np

    rng = np.random.default_rng(seed)
    wheel = compress.Wheel(rng)
    stamp, tooth, _, first = compress.run(
        rng, rpm=2500, seconds=20.0, fall=30.0, shuffle=20.0,
        leaks=(0, 0, leak, 0), wheel=wheel)
    events = []
    order = compress.ORDER
    for j, i in enumerate(np.flatnonzero(tooth == 0)):
        for half in (0, 1):
            tdc = i + 14 + 30 * half
            if tdc + 12 >= len(stamp):
                break
            c = order[(order.index(first) + 2 * j + half) % 4]
            t = float(stamp[tdc + 12]) / 1e6
            net = int((stamp[tdc + 12] - stamp[tdc + 3]) - (stamp[tdc - 3] - stamp[tdc - 12]))
            speed = 24e6 / float(stamp[tdc + 12] - stamp[tdc - 12])
            events.append((t, c, net, speed))
    track = teethscan.Track()
    seen, sums = [0] * 5, [0] * 5
    k = 0
    for j in range(42):
        t = 0.48 * j
        while k < len(events) and events[k][0] <= t:
            at, c, net, speed = events[k]
            track.speed(at, speed)
            if at >= 0.30 and 1280 <= speed < 2560 and -512 <= net < 512:
                seen[c] = (seen[c] + 1) & 255
                sums[c] = (sums[c] + net) & 65535
            k += 1
        pair = 1 - j % 2
        a, b = m59bus.TEETH_PAIRS[pair]
        d = bytes((0xCF, pair | 2, sums[a] & 255, sums[a] >> 8,
                   sums[b] & 255, sums[b] >> 8, seen[a], seen[b]))
        track.frame(t, m59bus.decode(m59bus.REST, d))
    result = track.read()[1]
    print(f"seed {seed}   C3 leak {leak:.1f}   model {compress.gauge(leak):.2f} bar   "
          f"C3-C2 {result['rpm']:+.3f} +/- {result['err']:.3f} rpm   "
          f"{result['n']} segments   {result['verdict']}")
    assert (result["first"], result["second"]) == (3, 2)
    assert min(result["n"]) >= 300 and result["verdict"] == "none"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", nargs="?", type=Path)
    args = parser.parse_args()
    selectors()
    signs()
    missing()
    sensitivity(500, 0.0)
    for seed in range(500, 503):
        sensitivity(seed, 0.4)
    if args.original:
        repeat_cut(compiled(args.original))


if __name__ == "__main__":
    main()
