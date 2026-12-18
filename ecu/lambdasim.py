#!/usr/bin/env python3
"""The front lambda controller's update, as the listing reads, against a
pure delay - how far a wait on one side moves the mean mixture.

    python3 ecu/lambdasim.py [--ramp 6 --jump 20] [--delay 55] [--mask 53]

It holds no ECU code and reads no image: the update below is
`ecu/README.md`, *The lambda controller* (`0x4C49`-`0x4DC1`), written
out - the probe against its threshold, the mask after a crossing, the
wait of |C81A - 128| updates on one side (above 128 after a lean-to-rich
crossing, below after rich-to-lean), the jump of 16 x raw on an accepted
crossing and the ramp of raw otherwise, in counts of `C802` (32768 is
unity). **The engine is a model, and a crude one**: the command reaches
the probe `delay` updates later and the probe switches on its sign;
nothing of the gas's mixing, the probe's own lag or the catalyst is in
it. What it gives is the size of one step of the bias, not a prediction
of a drive.
"""
import argparse

UNITY = 32768


def run(wait, ramp, jump, delay=55, mask=53, updates=400000):
    """(mean of the command over the switching level in %, cycle in updates).

    `wait` is C81A - 128; `ramp` and `jump` the gains as they act
    (2 x floor(raw / 2)); `delay` the gas's time and `mask` D337, in updates.
    """
    c, pipe, side = 0.0, [0.0] * delay, 0
    masked = left = 0
    waiting = rich_wait = False
    total = n = crossings = 0
    for t in range(updates):
        seen, pipe[t % delay] = pipe[t % delay], c
        crossing = False
        if masked:
            masked -= 1                      # the probe is not read
        else:
            now = 1 if seen >= 0 else 0
            if now != side:
                crossing, masked, side = True, mask, now
                if not waiting and wait > 0 and side == 1:
                    waiting, rich_wait, left = True, True, wait
                elif not waiting and wait < 0 and side == 0:
                    waiting, rich_wait, left = True, False, -wait
        if waiting and left:
            left -= 1                        # the command is held
            step = 0
        elif waiting:
            waiting = False
            step = 16 * jump if rich_wait == (side == 1) else ramp
        else:
            step = 16 * jump if crossing else ramp
        c += -step if side else step         # the rich side takes away
        if t >= updates // 4:
            total += c
            n += 1
            crossings += crossing
    return 100 * total / n / UNITY, 2 * n / max(crossings, 1)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--ramp", type=int, default=6, help="as it acts (6)")
    p.add_argument("--jump", type=int, default=20, help="as it acts (20)")
    p.add_argument("--delay", type=int, default=55,
                   help="the gas's time in updates (55, about 0.6 s)")
    p.add_argument("--mask", type=int, default=53, help="D337 (53)")
    a = p.parse_args(argv)
    print(f"ramp {a.ramp}, jump {a.jump}, delay {a.delay}, mask {a.mask}")
    print("C81A-128   mean %   cycle, updates")
    for w in (-5, -2, -1, 0, 1, 2, 5, 10, 20, 40, 60, 100, 127):
        mean, cycle = run(w, a.ramp, a.jump, a.delay, a.mask)
        print(f"{w:+8d}  {mean:+7.3f}  {cycle:7.0f}")


if __name__ == "__main__":
    main()
