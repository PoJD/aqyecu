"""Offline R12/R13 replay. Run with tools and ecu on PYTHONPATH and CANFUEL set."""
from bisect import bisect_left, bisect_right
from collections import Counter
from statistics import median
import sys

import canlog
import closedflag
import ecuframe as ecu
import knockbus as kb
import tipinscan as tip


def replay(path):
    frames = canlog.parse_file(path)
    drive = kb.Drive(tip.read(path, frames))
    rows, _, second = ecu.read_both(path, frames)
    del frames
    ia = ecu.series(second, "intake")
    spark = ecu.series(second, "spark")
    load = ecu.series(rows, "load")
    if not all((ia, spark, load, drive.rows)):
        raise ValueError(f"{path}: missing telemetry")
    times = [t for t, _ in ia]

    def air(t):
        j = min(bisect_left(times, t), len(times) - 1)
        return ecu.m59tel.scaled2("intake", ia[j][1])

    def previous(t):
        j = max(bisect_right(times, t)-1, 0)
        return ecu.m59tel.scaled2("intake", ia[j][1])

    rises = ecu.knocks(rows)
    real = [r for r in rises if r[3] == "knock"]
    print(path, Counter(c for _, c, _, _ in real), "restored", len(rises)-len(real))
    # Restrict the numerator to the same eligible frames as the exposure.
    eligible = {}
    held = 0
    for i, r in enumerate(drive.rows[1:], 1):
        held = held + 1 if r[2] >= kb.PULL_THROTTLE else 0
        dt = r[0] - drive.t[i-1]
        if held > kb.HOLD_FRAMES and 0 < dt <= 0.1:
            eligible[i] = dt
    matched = [r for r in real if bisect_left(drive.t, r[0]) in eligible]
    print("outside eligible frames", [(round(t, 2), c, drive.at(t)) for t,c,_,_ in real if bisect_left(drive.t,t) not in eligible])
    for low, high in ((4300,4800), (4800,5300), (5300,5900)):
        sec, n = ecu.knocks_by_intake(drive, matched, air, rpm=(low, high))
        sec_prev, n_prev = ecu.knocks_by_intake(drive, matched, previous, rpm=(low, high))
        print("previous intake cold s/count", round(sec_prev[0], 3), n_prev[0])
        ix = {i for i in eligible if low <= drive.rows[i][1] < high}
        if not ix:
            print(low, "unobserved")
            continue
        def values(samples):
            return [x for t,x in samples if bisect_left(drive.t,t) in ix]
        lag = max(times[min(bisect_left(times,drive.t[i]),len(times)-1)]-drive.t[i] for i in ix)
        print(low, "events", n, "s", [round(x,3) for x in sec], "total", round(sum(sec),3),
              "max IAT lead", round(lag,3), "medians spark/A6/b7",
              median(ecu.m59tel.scaled2("spark", x) for x in values(spark)),
              median(values(load)), median(drive.rows[i][5] for i in ix))
    print("moving counts and after flips", closedflag.counts(
        drive.rows, closedflag.flips(drive.rows, closedflag.floor_of(drive.rows))[1], rows))
    cuts = closedflag.cuts(drive.rows, closedflag.floor_of(drive.rows), rows)
    print("cuts/held/unknown", len(cuts),len(closedflag.held(cuts)),sum(x[-1] is None for x in cuts))
    events = tip.scan(drive.rows)
    print("unknown t95", sum(e["t95"] is None for e in events))
    print("reopenings/all, top, slow gear/rpm/t95", len(events),sum(map(tip.top,events)),
          [(e["gear"],e["rpm"],round(e["t95"],2)) for e in events if tip.slow(e)])


if __name__ == "__main__":
    for capture in sys.argv[1:]:
        replay(capture)
