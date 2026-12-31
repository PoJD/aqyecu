#!/usr/bin/env python3
"""The recordings as tables: one row for every pass of the ECU.

Step 1 of docs/proposals.md's F15 (*the owner*, 25/12/2026: neural networks
tried on the recordings, for the learning of it). A network learns from
rows of numbers, every row the same columns; a capture is frames of seven
kinds at seven paces. This file makes the one of the other, for a capture
of a `...-tel9` image (release 10 on, `117`-`135`), whose 0x6B4 goes out on
every pass with the air, the plate, the spark, the front probe and the
lambda controller (ecu/frames.md).

**A row is a 0x6B4 frame** -- one pass, 10 ms while a pass fits its 10 ms
(above some 5,400 rpm it runs longer; ecu/README.md, *The car's pace*). The
other frames are set beside it, each as it was last heard and no older than
its own limit; what is older, or never heard, is NaN:

    t         s from the capture's first frame
    lost      the passes missing before this row: 0 where it follows the one
              before, 1 where the adapter lost one frame (some 6 % of the
              rows), more over a silence; by the frame's counter, which
              turns at 16, and the adapter's clock
    rpm       0x280's engine speed of the same pass: the last one sent
              before the row, within `PAIR_S`
    throttle  0x280's b5, the throttle byte the bus carries, raw
    torque    0x280's b7, the ECU's own torque, raw (ecu/README.md, *The
              torque bytes of 0x280*)
    cut       1 while the injection is cut on the overrun: 0x280's b1 at 0
              (ecu/README.md, *The torque bytes of 0x280*)
    air       g/s, the air mass meter's own (`CD6E`)
    plate     degrees, the throttle plate (003.3)
    spark     degrees before the dead centre (003.4)
    front     V, the front probe
    lam       %, the front lambda controller
    loop      1 while the front lambda loop is closed
    cyl       the ECU's cylinder counter, 0 to 3
    load      `A6`, the load the maps read            (0x6B6 page 0, 40 ms)
    cap       the cap on it, in the same unit
    rear      V, the rear probe
    intake    degC, the intake air                    (page 1, 360 ms)
    supply    V
    altitude  the altitude factor
    coolant   degC                                    (0x288)
    ac        1 with the A/C's compressor on
    kmh       road speed                              (0x1A0)
    gear      0 standing or out of gear's range, else 2 to 5 by km/h a rpm
              (`knockbus.gear_of()`)
    brake     1 with the brake pedal pressed            (0x1A0)

**Nothing is filled in and nothing smoothed**: a table is the capture, on
one clock. What a model may use as an input and what it must not (the load
is made *of* the air) is the model's business, not the table's.

**Training and test are split by whole captures**, and by whole images
where the question is an image's (`split()`), never by rows: two rows 10 ms
apart are all but the same row, and a model tested on the neighbours of
what it learnt is tested on nothing.

    python lab/tables.py CAPTURE...  [--out DIR]     # NAME.npz each, and what is in it

`--out` defaults to `LAB_TABLES`, else a directory beside the system's
temporary files: a table is made again from its capture in seconds and is
never committed."""
import argparse
import os
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(1, os.path.join(ROOT, "ecu"))
import canlog  # noqa: E402
import knockbus  # noqa: E402
import m59bus  # noqa: E402

FIXTURES = os.path.join(ROOT, "test", "fixtures")
PASS_S = m59bus.PASS_MS / 1000.0
#: 0x280 leaves 1 to 6 ms before the 0x6B4 of its pass and the next one 5
#: to 9 ms after it (`126`): the last one before the row, no older than this.
PAIR_S = 0.009
#: How old a value heard at its own pace may be: page 0 every 40 ms, page 1
#: every 360 ms, 0x288 and 0x1A0 many times a second.
OLD_S = {"page0": 0.1, "page1": 1.0, "0x288": 1.0, "0x1A0": 0.3}
#: `lost` of a capture's first row: more than any run allows.
LONG = 1e6
#: The kept tables' layout: a table kept under another one is made again.
LAYOUT = 3
COLUMNS = ("t", "lost", "rpm", "throttle", "torque", "cut", "air", "plate", "spark", "front", "lam",
           "loop", "cyl", "load", "cap", "rear", "intake", "supply", "altitude", "coolant",
           "ac", "kmh", "gear", "brake")
#: The captures of release 10 on, by image: `split()` goes by these.
RELEASES = {10: range(117, 131), 11: range(131, 133), 12: range(133, 136)}
#: Captures since steps 2 to 4 were taught: theirs to learn from when they
#: are taught again, the half turns' already (`strokes.py`).
SINCE = {12: range(136, 139)}

_first, _second = m59bus.t.SCALE, m59bus.t.SCALE2


def _unit(name, raw):
    table = _first if name in _first else _second
    return table[name][1](raw)


def _held(times, values, t, limit):
    """`values` as last heard at each of `t`, NaN where that is older than
    `limit` or was never heard. `values`: (n, k)."""
    values = np.asarray(values, dtype=np.float64)
    values = values.reshape(len(times), -1) if len(times) else values.reshape(0, max(values.shape[-1], 1))
    out = np.full((len(t), values.shape[1]), np.nan)
    if len(times):
        times = np.asarray(times)
        i = np.searchsorted(times, t, side="right") - 1
        ok = (i >= 0) & (t - times[np.maximum(i, 0)] <= limit)
        out[ok] = values[i[ok]]
    return out


def _lost(t, counter):
    """The passes missing before each row. The counter says it to a
    multiple of 16, the clock says which multiple: the count nearest to
    the time gone by. The first row has nothing before it: `LONG`."""
    by_counter = (np.diff(counter) - 1) % 16
    by_clock = np.diff(t) / PASS_S - 1
    turns = np.maximum(np.round((by_clock - by_counter) / 16), 0)
    return np.concatenate(([LONG], by_counter + 16 * turns))


def build(path, frames=None):
    """{column: array}, a row a 0x6B4 frame; an empty table for a capture
    without the frame."""
    if frames is None:
        frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs can be read for this")
    t0 = frames[0].ts_ms
    fast, burst, page0, page1, body, road = [], [], [], [], [], []
    for f in frames:
        d, t = f.data, (f.ts_ms - t0) / 1000.0
        if f.can_id == m59bus.FAST:
            c = m59bus.decode(f.can_id, d)
            if c is not None:
                fast.append((t, c["counter"], _unit("air", c["maf"]), _unit("plate", c["plate"]),
                             _unit("spark", c["spark"]), _unit("front", c["front"]),
                             _unit("lambda", c["lambda"]), c["loop"], c["cyl"]))
        elif f.can_id == m59bus.REST:
            c = m59bus.decode(f.can_id, d)
            if c is None:
                continue
            if c["page"] == 0:
                page0.append((t, c["load"] / 100.0, c["cap"] / 100.0, _unit("rear", c["rear"])))
            elif c["page"] == 1:
                page1.append((t, _unit("intake", c["intake"]), _unit("supply", c["supply"]),
                              _unit("altitude", c["altitude"])))
        elif f.can_id == 0x280 and len(d) >= 8:
            burst.append((t, (d[2] | d[3] << 8) / 4.0, d[5], d[7], d[1] == 0))
        elif f.can_id == 0x288 and len(d) >= 3:
            body.append((t, np.nan if d[1] == 0xFF else d[1] * 0.75 - 48.0, bool(d[2] & 0x08)))
        elif f.can_id == 0x1A0 and len(d) >= 4:
            road.append((t, (d[2] | d[3] << 8) * 0.005, bool(d[1] & 0x08)))
    if not fast:
        return {name: np.zeros(0) for name in COLUMNS}
    fast = np.array(fast, dtype=np.float64)
    t, counter = fast[:, 0], fast[:, 1]
    out = {"t": t}
    out["lost"] = _lost(t, counter)
    for k, name in enumerate(("air", "plate", "spark", "front", "lam", "loop", "cyl"), 2):
        out[name] = fast[:, k]

    def beside(rows, names, how, limit):
        rows = np.array(rows, dtype=np.float64).reshape(len(rows), len(names) + 1)
        got = how(rows[:, 0], rows[:, 1:], t, limit)
        for k, name in enumerate(names):
            out[name] = got[:, k]

    beside(burst, ("rpm", "throttle", "torque", "cut"), _held, PAIR_S)
    beside(page0, ("load", "cap", "rear"), _held, OLD_S["page0"])
    beside(page1, ("intake", "supply", "altitude"), _held, OLD_S["page1"])
    beside(body, ("coolant", "ac"), _held, OLD_S["0x288"])
    beside(road, ("kmh", "brake"), _held, OLD_S["0x1A0"])
    rpm, kmh = np.nan_to_num(out["rpm"]), np.nan_to_num(out["kmh"])
    out["gear"] = np.array([knockbus.gear_of(r, v) for r, v in zip(rpm, kmh)], dtype=np.float64)
    table = {}
    for name in COLUMNS:
        kind = np.float64 if name == "t" else np.float32
        table[name] = out[name].astype(kind)
    return table


def runs(table, most=0):
    """[(first row, one past the last)] of the rows that follow each other
    with no more than `most` passes missing between two: a model with a
    memory is fed a run, never across two."""
    starts = np.flatnonzero(table["lost"] > most)
    return [(int(a), int(b)) for a, b in zip(starts, list(starts[1:]) + [len(table["t"])])]


def number(path):
    """A capture's number, by its file name."""
    return int(os.path.basename(path).split("_")[0])


def directory(given=None):
    out = given or os.environ.get("LAB_TABLES") or os.path.join(tempfile.gettempdir(), "aqyecu-lab-tables")
    os.makedirs(out, exist_ok=True)
    return out


def table_of(capture, tables=None):
    """A capture's table, made once and kept in `directory()` under the
    capture's name and size."""
    path = capture if os.path.isfile(capture) else find(capture)
    name = f"{os.path.basename(path)[:-4]}-{os.path.getsize(path)}-{LAYOUT}.npz"
    kept = os.path.join(directory(tables), name)
    if not os.path.isfile(kept):                # whole or not there: four processes may ask at once
        part = f"{kept[:-4]}-{os.getpid()}.part.npz"
        np.savez_compressed(part, **build(path))
        os.replace(part, kept)
    with np.load(kept) as z:
        return {k: z[k] for k in z.files}


def find(number_or_name):
    """The fixture of a capture's number."""
    want = f"{int(number_or_name):02d}_" if str(number_or_name).isdigit() else str(number_or_name)
    for name in sorted(os.listdir(FIXTURES)):
        if name.startswith(want) and name.endswith("_z1.txt"):
            return os.path.join(FIXTURES, name)
    raise SystemExit(f"no capture {number_or_name} in {FIXTURES}")


def split(test_release=12):
    """(the captures to learn from, the captures to test on), by number:
    every capture of the release named is the test's, none of it is learnt
    from -- an image the model never saw."""
    train = [n for r, ns in RELEASES.items() if r != test_release for n in ns]
    return train, list(RELEASES[test_release])


def describe(name, table, out=sys.stdout):
    n = len(table["t"])
    print(f"{name}: {n:,} rows", file=out, end="")
    if not n:
        print(file=out)
        return
    t, lost = table["t"], table["lost"][1:]
    whole = runs(table, most=3)
    print(f", {t[-1] - t[0]:.0f} s; {100 * np.mean(lost > 0):.1f} % of them behind a lost pass; "
          f"{len(whole):,} runs with no more than 3 lost in a row, "
          f"the longest {max(t[b - 1] - t[a] for a, b in whole):.0f} s", file=out)
    for col in COLUMNS[2:]:
        v = table[col].astype(np.float64)
        known = v[~np.isnan(v)]
        if len(known):
            print(f"  {col:9s} {known.min():9.2f} .. {known.max():9.2f}   median {np.median(known):9.2f}"
                  f"   not known {100 * (1 - len(known) / n):5.1f} %", file=out)
        else:
            print(f"  {col:9s} never heard", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("captures", nargs="+", help="a capture's file, or its number in test/fixtures")
    ap.add_argument("--out", help="where the tables are kept (LAB_TABLES, else a temporary directory)")
    args = ap.parse_args(argv)
    for capture in args.captures:
        path = capture if os.path.isfile(capture) else find(capture)
        describe(os.path.basename(path), table_of(path, args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
