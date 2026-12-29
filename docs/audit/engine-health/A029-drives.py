#!/usr/bin/env python3
"""D21 verification from public captures. Needs numpy and the canfuel sibling.
Run with --history to also pool the earlier clocked captures (slow first run).
"""
import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lab"))
import pulls  # noqa: E402
import canlog  # noqa: E402
import tables  # noqa: E402


def summarize(rows, knock):
    return float(rows.sum() * pulls.ROW_S), tuple(map(int, knock[rows].sum(axis=0)))


def columns(d):
    # pulls.own is in crank degrees. Keep the step index until after grouping.
    step = np.column_stack([d[f"own{i}"] for i in range(1, 5)]) / 0.75
    assert np.array_equal(step, step.round())
    knock = np.column_stack([d[f"knock{i}"] for i in range(1, 5)])
    return step, knock


def compare():
    d = pulls.gather([150, 151, 153, 154, 156, 157, 159, 160, 161])
    step, knock = columns(d)
    n = d["capture"]
    band = pulls.full(d) & (d["rpm"] >= 4300) & (d["rpm"] < 5900)
    print("Capture, seconds and C1-C4 events in band, C1 and C4 step:(seconds, events)")
    for number in np.unique(n):
        here = band & (n == number)
        groups = []
        for c in (0, 3):
            values = step[:, c]
            group = {}
            for value in np.unique(values[here]):
                sec, events = summarize(here & (values == value), knock)
                group[int(value)] = (sec, events[c])
            groups.append(group)
        print(int(number), summarize(here, knock), *groups)

    early = band & np.isin(n, [150, 151, 153]) & np.isin(step[:, 0], [2, 3])
    late = band & (n >= 156) & (n <= 160) & np.isin(step[:, 0], [1, 2])
    e, first = summarize(early, knock)
    l, last = summarize(late, knock)
    print("C1 early, late", (e, first[0]), (l, last[0]))
    assert (e, first[0], l, last[0]) == (125.5, 0, 304.5, 7)
    print("Equal-rate independent Poisson illustration, all seven late", (l / (l + e)) ** last[0])
    for number, c in [(154, 0), (151, 3)]:
        rows = band & (n == number) & (knock[:, c] > 0)
        assert rows.sum() == 3 and np.all(step[rows, c] == 4)
        print(number, "C", c + 1, "row starts at +4", d["t"][rows].round(3))
    assert summarize(band & (n == 159), knock) == (126.5, (4, 2, 1, 1))

    # Capture 161 on the image's four. Check the maximum as well as the
    # row minimum, including two seconds on either side of the entire row.
    (i,) = np.flatnonzero((n == 161) & (knock[:, 0] > 0) & (step[:, 0] == 2))
    t = d["t"][i]
    with open(tables.find(161), encoding="utf-8") as f:
        frames = canlog.iter_frames(f)
        initial = next(frames).ts_ms
        previous = initial
        offset = 0
        throttle = []
        for frame in frames:
            if frame.ts_ms < previous:
                offset += canlog.TIMESTAMP_WRAP_MS
            previous = frame.ts_ms
            now = (previous + offset - initial) / 1000
            if now >= t + pulls.ROW_S + 2:
                break
            if now >= t - 2 and frame.can_id == 0x280:
                throttle.append(frame.data[5])
    print("161 row start, rpm, A6, steps, throttle range", t, d["rpm"][i],
          d["load"][i], step[i], min(throttle), max(throttle))
    assert len(throttle) > 400 and max(throttle) < pulls.FLOOR and d["load"][i] >= 138


def historical_rows(number):
    """Narrow SLCAN cross-check for the historical split only.

    The filtered _z1 fixtures here have 26 bytes per record. Keep the
    half-second eligibility rules from lab/pulls.py, the load and retard
    channels needed by ecuframe.knocks and the two tuning pages.
    """
    import m59tune

    with open(tables.find(number), "rb") as f:
        while f.peek(1).startswith(b"#"):
            f.readline()
        raw = np.frombuffer(f.read(), dtype=np.uint8).reshape(-1, 26)
    assert (raw[:, 0] == ord("t")).all() and (raw[:, 4] == ord("8")).all()
    lut = np.zeros(256, dtype=np.int32)
    lut[list(b"0123456789ABCDEF")] = np.arange(16)
    ids = lut[raw[:, 1]] * 256 + lut[raw[:, 2]] * 16 + lut[raw[:, 3]]
    ms = sum(lut[raw[:, 24 - i]] * 16**i for i in range(4))
    t = (ms - ms[0] + np.cumsum(np.diff(ms, prepend=ms[0]) < 0) * canlog.TIMESTAMP_WRAP_MS) / 1000

    def get(frame_id):
        mask = ids == frame_id
        body = raw[mask, 5:21]
        return t[mask], 16 * lut[body[:, ::2]] + lut[body[:, 1::2]]

    bt, b = get(0x280)
    vt, v = get(0x1A0)
    if len(bt) < 100 or len(vt) < 100:
        return []
    rpm = (b[:, 2] + 256 * b[:, 3]) / 4
    kmh = (v[:, 2] + 256 * v[:, 3]) * .005
    speed = np.interp(bt, vt, kmh)
    gear = np.zeros(len(bt))
    for g, ratio in pulls.road.RATIOS.items():
        gear[(rpm > speed * ratio * .98) & (rpm < speed * ratio * 1.045)] = g
    good = (b[:, 5] >= pulls.FLOOR) & (np.diff(bt, prepend=bt[0]) < .5)
    since = np.maximum.accumulate(np.where(good, 0, np.arange(len(good)) + 1))
    wide = bt - bt[np.minimum(since, len(bt) - 1)]
    if not (wide >= 1).any():
        return []
    if number >= 117:
        ct, cy = get(0x6B5)
        dt, d = get(0x6B6)
        page = d[:, 0] >> 4
        lt = dt[page == 0]
        load = (d[page == 0, 1] + 256 * d[page == 0, 2]) // 100
        retards = [(ct[(cy[:, 0] & 3) == c], cy[(cy[:, 0] & 3) == c, 4]) for c in range(4)]
    else:
        dt, d = get(0x6B0)
        page = d[:, 0] & 3
        lt, load = dt[page == 0], d[page == 0, 6]
        retards = [(dt[page == 2], d[page == 2, k]) for k in (1, 4, 2, 3)]

    events = []
    for times, values in retards:
        hits = []
        changes = np.flatnonzero(np.diff(values)) + 1
        for i, j in zip(changes, [*changes[1:], len(values)]):
            rise = values[i] - values[i - 1]
            if rise <= 0:
                continue
            if values[i - 1]:
                if rise > 6:
                    continue
            else:
                sizes = (4, 6, 8, 12) if times[i] - times[i - 1] >= .12 else (4, 6)
                before = np.searchsorted(lt, times[i] - .4)
                after = np.searchsorted(lt, times[i], side="right")
                if rise not in sizes or np.any(load[before:after] < 50):
                    continue
            if j < len(values) and times[j] - times[i] < 1 and values[j] == values[i] - 1:
                continue
            hits.append(times[i])
        events.append(np.asarray(hits))

    records = []
    if number >= 147:
        release = 16 if number < 155 else 17 if number < 158 else 18
        half = None
        for i in np.flatnonzero((page == 7) | (page == 8)):
            if page[i] == 7:
                half = d[i, 1:].tolist()
            elif half is not None:
                record = m59tune.read(bytes(half + d[i, 1:].tolist()), release)
                half = None
                if record["whole"]:
                    records.append((dt[i], record))
        assert records

    rows = []
    for e in np.arange(bt[0] + .25, bt[-1] - 1, .5):
        i, j = np.searchsorted(bt, [e, e + .5])
        if j - i < 20 or wide[i] < 1 or not good[i:j].all() or (b[i:j, 1] == 0).any():
            continue
        left, right = np.searchsorted(bt, [e - .25, e + .75])
        p, q = np.searchsorted(vt, [e - .25, e + .75])
        if right - left < 40 or gear[i] == 0 or (gear[left:right] != gear[i]).any():
            continue
        if q - p < 10 or kmh[p:q].min() < 20 or (v[p:q, 1] & 8).any():
            continue
        revs = rpm[i:j].mean()
        if revs < 3000:
            continue
        active = False
        if records:
            a, z = np.searchsorted(lt, [e, e + .5])
            level = load[a:z].mean() if z > a else load[a - 1]
            state = next(r for ts, r in reversed(records) if ts <= e + .25)
            active = any(m59tune.cyl_step(state["cells"], c, int(revs / 40), int(level),
                                          state["fell"]) > 0 for c in (1, 4))
        rows.append((number, e, revs, active, *(np.sum((k >= e) & (k < e + .5)) for k in events)))
    return rows


def history():
    # This capture list is frozen at the reviewed revision. First two
    # captures with earlier pulls (94 and 97) do not have a host clock.
    numbers = [98, 99, 100, 101, 103, 107, 109, 115, 116, 120, 128, 129,
               130, 132, 134, 136, 137, 140, 144, 146, *range(147, 161)]
    data = np.asarray([row for number in numbers for row in historical_rows(number)])
    n, t, rpm, active = data[:, :4].T
    knock = data[:, 4:]
    selected = (rpm >= 3800) & (rpm < 5900)
    age = np.zeros(len(n))
    previous = None
    for number in np.unique(n):
        rows = n == number
        clock = canlog.host_clock(tables.find(int(number)))
        times = clock.timestamp() + t[rows]
        if previous is None or times[0] - previous >= 4 * 3600:
            elapsed = 0.0
        age[rows] = elapsed + np.arange(len(times)) * pulls.ROW_S
        elapsed += len(times) * pulls.ROW_S
        previous = times[-1]
    for group in (selected & (n < 147), selected & (n >= 147)):
        print("From capture", int(n[group].min()))
        for limit in (60, 90, 120):
            print(limit, summarize(group & (age < limit), knock),
                  summarize(group & (age >= limit), knock))
    print("First positive C1 or C4 step in recorded full-throttle seconds", age[active > 0].min())
    assert not ((active > 0) & (age < 90)).any()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true")
    args = parser.parse_args()
    compare()
    if args.history:
        history()
