"""A032: compare the old adjacent-pair input, one_in_four and the full ring.

Read-only, Python 3 and NumPy, canfuel alongside. Only for these fixed-format
tel9 Z1 fixtures. Optional arguments are capture numbers, e.g. 136 137 138.
"""
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import probecyl as pc
import canlog
import cylscan
import ecuframe as ef


def read(path):
    # Decode just the four channels needed by the idle and probe fits.
    with path.open("rb") as f:
        while f.peek(1).startswith(b"#"):
            f.readline()
        raw = np.frombuffer(f.read(), dtype=np.uint8).reshape(-1, 26)
    assert (raw[:, 0] == ord("t")).all() and (raw[:, 4] == ord("8")).all()
    lut = np.zeros(256, dtype=np.int32)
    lut[list(b"0123456789ABCDEF")] = np.arange(16)
    ids = lut[raw[:, 1]] * 256 + lut[raw[:, 2]] * 16 + lut[raw[:, 3]]
    ms = sum(lut[raw[:, 24 - i]] * 16**i for i in range(4))
    wraps = np.cumsum(np.diff(ms, prepend=ms[0]) < 0)
    seconds = (ms - ms[0] + wraps * canlog.TIMESTAMP_WRAP_MS) / 1000

    def channel(frame_id):
        indices = np.flatnonzero(ids == frame_id)
        body = raw[indices, 5:21]
        return indices, 16 * lut[body[:, ::2]] + lut[body[:, 1::2]]

    engine, b = channel(0x280)
    road, a = channel(0x1A0)
    oil, o = channel(0x420)
    probe, p = channel(0x6B4)
    assert len(probe)
    # Use frame order even where two records have the same timestamp.
    valid = (a[:, 1] & 0x43) == 0x40
    speeds = (a[valid, 2] + 256 * a[valid, 3]) * 5
    speed = np.r_[0, speeds][np.searchsorted(road[valid], engine)]
    rpm = (b[:, 2] + 256 * b[:, 3]) * .25
    data = dict(file=path.name, e=list(zip(seconds[engine].tolist(), rpm.tolist(),
                                          b[:, 5].tolist(), speed.tolist())),
                oil=[(t, canlog.oil_c(v)) for t, v in zip(seconds[oil].tolist(), o[:, 3].tolist())
                     if v != 255])
    runs = [r for r in cylscan.idle_runs(data)
            if r.named and r.T[-1] - r.T[1] >= pc.MIN_STOP_S
            and (cylscan.oil_at(data["oil"], r.T[1]) or 0) >= cylscan.WARM_OIL_C]

    t, count = seconds[probe], p[:, 0] & 15
    values = list(zip(t.tolist(), count.tolist(), p[:, 5].tolist()))
    old = [(s, pc.m59tel.scaled("front", v)) for s, _, v in values]
    new = pc.one_in_four([ef.Row(s, k, 0, {"front": v}) for s, k, v in values], "front")
    # One sample per 0x6B4. Unwrap the counter as in probe_ring. The sample
    # and frame are simultaneous here, and conversion age is unused in the fit.
    step = np.diff(count) % 16
    turns = np.rint((np.diff(t) / ef.PASS_S - step) / 16).astype(np.int32)
    step += 16 * np.maximum(turns, 0)
    step[step == 0] = 16
    passes = np.r_[0, np.cumsum(step)].tolist()
    ring = [(i, s, v, None) for i, (s, v) in zip(passes, old)]
    return runs, old, new, ring, int((step - 1).sum())


def report(number):
    path, = (ROOT / "test" / "fixtures").glob(f"{number}_*_z1.txt")
    runs, old, new, ring, missing = read(path)
    print(number, "0x6B4 received / estimated missing", len(old), missing)
    for run in runs:
        phase, a, b = pc.Phase(run), run.T[1], run.T[-1]
        print(f"  start {a:.3f} s, {(b-a)/60:.3f} min")
        for label, series in (("old", old), ("new", new)):
            z, se, pairs = pc.ripple(phase, series, a, b)
            result = ("no fit" if z is None else
                      f"{pc.contrasts(z):+.4f} nominal SE {se / abs(pc.GAIN):.4f}")
            print(f"  {label} {pairs} pairs, {result}")
        if b - a >= 600:
            # Compare contiguous windows from the same recording.
            first, _, _ = pc.ripple(phase, new, a, a + 300)
            later, _, _ = pc.ripple(phase, new, a + 300, b)
            if first is not None and later is not None:
                print(f"  first 5 min {pc.contrasts(first):+.4f}, rest {pc.contrasts(later):+.4f}")
            for start, end in ((a, a + 300), (a + 300, b)):
                fit, _, used = pc.harmonics(pc.cycle_rows(phase, ring, start, end))
                if fit:
                    print(f"  ring from {start:.3f} s, {used} samples, {pc.contrasts(fit[1]):+.4f}")
        h, _, samples = pc.harmonics(pc.cycle_rows(phase, ring, a, b))
        if z is not None and h:
            ref = pc.contrasts(h[1])
            print(f"  ring {samples} samples, {ref:+.4f}, new minus ring {pc.contrasts(z)-ref:+.4f}")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    print("Fuel-factor steps, real = C1 minus C4, imaginary = C2 minus C3")
    for n in map(int, sys.argv[1:] or [136, 137, 138, 140, 141, 142, 144, 156, 157, 160, 161]):
        report(n)
