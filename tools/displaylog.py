#!/usr/bin/env python3
"""The display's drive summaries, drive by drive -- the many drives between captures.

docs/engine-health/plan.md, *After a change*. Written 29/11/2026 at the
owner's request: one captured drive after a change shows only a move
larger than the spread between drives; the MFD shows every drive's summary
(0x606: `DrvHealth`, `DrvMisf`, `DrvWeak`, `DrvIdleMin`; 0x607 the drive
before), and the owner photographs it after each drive into a shared album
of its own. Ten drives on each side of a change read a move about three
times smaller than one capture can.

The display's pages to version 2.1 (the owner's photographs of 26/11):
**summary** -- DrvHealth, PrvHealth, DrvMisf, PrvMisf, DrvWeak, PrvWeak;
**live** -- IdleHealth, Misfires, Cyl3, CylWeak, OilTemp, DrvIdleMin;
**cylinders** -- Cyl1-4, IdleHealth, CylNamed.

**From version 3.0** (in the car since 19/12/2026, the pages redrawn by
the owner the same night; canfuel's docs/firmware/frames.md, 0x609) the
drive's page (7) holds DrvHealth, DrvMisf, DrvIdleMin, DrvRetard,
DrvWeakCyl and DrvWeakBy; page 5 Knocks (the drive's); page 6 Adapt1 and
Adapt2 (032 as the ECU's frame carries it, live). **DrvMisf from 3.0 is
the ECU's own count** -- misfires a minute of warm idling counting
seconds -- not the converter's estimate from the dips, which read
several times 014: it goes to `drv_misf_ecu`, never to `drv_misf`.
**From 7.0** (in the car since 23/12/2026) the display calls that figure
DrvMisfIdle -- renamed and nothing else, so it goes on in `drv_misf_ecu`
(`--drv-misf-idle` is the same option) -- and **DrvMisf, on page 4, is a
new one**: every misfire the ECU counted on the whole drive, a count that
stands at 254 once there. It goes to `drv_misf_all` and is not compared:
it grows with the drive.
**From 10.0** (built 30/12/2026; canfuel's changelog says when it is in the
car) **Knocks stands on page 1 and is another count** (`KNOCKS_10_0`), page 5
has the last pull's by cylinder (Knock1-4, not kept here), and Misf1-4 count
on the road too.
**DrvWeakBy** is the roughest cylinder's roughness (VCDS 202) less the
four's mean, higher rougher, where `drv_weak` was its stroke share in %:
it goes to `weak_by`. DrvHealth is the same IdleHealth scale throughout,
**from the converter's 7.5 of the settled idle alone** (`HEALTH_7_5`);
DrvRetard from 3.0 is in degrees of crank (0.75 a step). The small
figures in a tile's corner are the display's own minimum and maximum,
not read.

``fetch URL --out DIR``
    The album's photos not yet in `DATA`, downloaded into DIR (the
    scratchpad, never the repository: the album is the owner's), each
    named by the local time it was taken. The album's page holds its
    oldest 300 items; the rest are asked for page by page (`album()`),
    as the browser does. **The album's link is not kept in
    the repository**: it is the owner's, like the repairs' album.
``add --time T --drv-health H --drv-min N [--drv-misf M --drv-weak W | --drv-misf-ecu M --weak-by B] [...]``
    One drive's row into `DATA`, read off the photographs by the session;
    a figure that does not read is left out, never guessed, and so is one
    the display shows as "not known" (`NOT_KNOWN`: -1, -64.5 on the
    deviations, from the converter's 3.0). Replaces a row
    of the same time. From the converter's 3.0 also `--drv-retard`,
    `--drv-knocks`, `--prv-knocks` (the knock control through the pulls),
    `--drv-misf-ecu`, `--weak-by`, `--adapt1`, `--adapt2`; from 7.0
    `--drv-misf-idle` and `--drv-misf-all`. `--drv-misf` is refused on a
    drive since 3.0 (`SINCE_3_0`): the name has meant three figures.
``compare [--at YYYY-MM-DD[THH:MM]]``
    Drives before the moment against drives after it (by default the last
    change of docs/engine-health/captures.csv): the median of each figure,
    how many drives, and the shift in the figure's own drive-to-drive
    noise, as changecheck.py reads a capture. Drives with fewer than
    `MIN_IDLE_MIN` minutes of warm idle are left out: their figures rest on
    too little.

    python displaylog.py fetch "$ALBUM" --out SCRATCH
    python displaylog.py add --time "2026-11-26 06:05" --drv-health 53 --drv-misf 3.1 --drv-weak -7.0 --drv-min 25.5 --weak-cyl 3
    python displaylog.py add --time "2026-12-19 03:53" --drv-health 40 --drv-misf-ecu 1.1 --weak-by 0.32 --weak-cyl 1 --drv-min 12 --drv-retard 3.0 --drv-knocks 4
    python displaylog.py compare
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import math
import os
import re
import statistics
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "docs", "engine-health", "display.csv")
CAPTURES = os.path.join(HERE, "..", "docs", "engine-health", "captures.csv")
FIELDS = ("time", "drv_min", "drv_health", "drv_misf", "drv_weak", "weak_cyl",
          "prv_health", "prv_misf", "prv_weak", "drv_retard", "drv_knocks",
          "prv_knocks", "drv_misf_ecu", "weak_by", "adapt1", "adapt2",
          "drv_misf_all", "note")
#: From the converter's version 3.0 (19/12/2026) DrvRetard (the drive's
#: largest knock retard, degrees of crank) and Knocks: written as read,
#: never compared here -- they follow how hard he drove. Adapt1 and
#: Adapt2 (032.1, 032.2 at the photograph) likewise.
#: "Not known" on the display, from the converter's version 3.0: a figure
#: under the row's range (canfuel's docs/firmware/frames.md, *Not known on
#: 0x604 to 0x60A*) -- -1 on the counts and grades, -1.0 on the misfires a
#: minute, -0.02 on WeakBy, -0.75 on the retard, -100.8 (at two decimals
#: -100.78, the audit's X03.1) on the adaptations; DrvWeakCyl reads 0 when not known (0x609's flags); -64.5
#: was the deviations' of 3.0's first cut, never flashed. Such a figure is
#: not a reading: `add` leaves it out. (Before 3.0 it was 255, 25.5 and
#: +63.5; no photograph before 3.0 holds one.)
NOT_KNOWN = {"drv_health": (-1.0,), "drv_misf": (-1.0,), "drv_weak": (-64.5,),
             "weak_cyl": (-1.0, 0.0), "prv_health": (-1.0,), "prv_misf": (-1.0,),
             "prv_weak": (-64.5,), "drv_retard": (-0.75, -1.0),
             "drv_knocks": (-1.0,), "prv_knocks": (-1.0,),
             "drv_misf_ecu": (-1.0,), "weak_by": (-0.02,),
             "adapt1": (-100.8, -100.78), "adapt2": (-100.8, -100.78),
             "drv_misf_all": (-1.0,)}
#: The day the converter's 3.0 went into the car: from it on the display's
#: DrvMisf is never the dips' (`drv_misf`).
SINCE_3_0 = "2026-12-19"
#: From the converter's 7.5 (cut 24/12/2026) IdleHealth, and DrvHealth its mean,
#: leave out the car's arriving and leaving. Both rules run over the captures'
#: engine starts with `MIN_IDLE_MIN` of warm idle, 84 of them from `19` to `132`:
#: the same at the median, within 1 on 80, at most 5 less by the new one (`35`,
#: three short stops a minute). So the drives of both are one series here.
HEALTH_7_5 = ("DrvHealth from the converter's 7.5 leaves out the car's arriving and "
              "leaving: over 84 captured starts 0.4 less on the mean, at most 5")
#: Knocks (`drv_knocks`) is not compared, and is two counts.
KNOCKS_10_0 = ("Knocks to the converter's 9.1: every rise of a retard through the whole drive; "
               "from 10.0 the ECU's own decisions in the pulls alone -- never set side by side")
#: The figures compared: (key, label, better: -1 lower, +1 higher).
FIGURES = (("drv_health", "DrvHealth", -1),
           ("drv_misf", "DrvMisf to 2.1, the dips", -1),
           ("drv_misf_ecu", "DrvMisf(Idle) from 3.0, the ECU's", -1),
           ("drv_weak", "DrvWeak to 2.1, the weakest %", 1),
           ("weak_by", "DrvWeakBy from 3.0, roughness", -1))
#: A drive is compared only with this much warm idle in it.
MIN_IDLE_MIN = 5.0
#: A shift of this many of the noise is a move (as changecheck.Z_MOVED).
Z_MOVED = 2.0
NOISE_PAIRS = 5
#: The album's local time: the photographs carry their own offset.
DS1 = re.compile(r"AF_initDataCallback\(\{key: 'ds:1'.*?data:(.*?), sideChannel", re.S)
#: The call the album's own page makes for its next items.
PAGE_CALL = "snAcKc"
PAGE_URL = "https://photos.google.com/_/PhotosUi/data/batchexecute?rpcids="


# --- the album ------------------------------------------------------------------

def album_block(html):
    """The share page's item block: [.., the items, the next page's token]."""
    m = DS1.search(html)
    if not m:
        raise SystemExit("the album page holds no item block")
    return json.loads(m.group(1))


def next_block(text):
    """The same block out of the answer to `PAGE_CALL`."""
    for part in json.JSONDecoder().raw_decode(text[text.index("[["):])[0]:
        if part[0] == "wrb.fr" and part[1] == PAGE_CALL and part[2]:
            return json.loads(part[2])
    raise SystemExit("the album's next page did not come")


def block_items(block):
    """[(local time 'YYYY-MM-DD HH:MM:SS', image url)] of one block."""
    out = []
    for it in block[1] or []:
        try:
            url, taken, tz = it[1][0], int(it[2]), int(it[4] or 0)
        except (IndexError, TypeError, ValueError):
            continue
        t = datetime.datetime.fromtimestamp((taken + tz) / 1000.0,
                                            datetime.timezone.utc)
        out.append((t.strftime("%Y-%m-%d %H:%M:%S"), url))
    return sorted(out)


def album(url):
    """Every item of the album, page after page: the share page's own (the
    oldest 300), then `PAGE_CALL` with each block's token until one has
    none."""
    with urllib.request.urlopen(url, timeout=60) as r:
        at, html = urllib.parse.urlparse(r.geturl()), r.read().decode("utf-8", "replace")
    block = album_block(html)
    out = block_items(block)
    name = at.path.rstrip("/").split("/")[-1]
    key = urllib.parse.parse_qs(at.query).get("key", [None])[0]
    while len(block) > 2 and block[2]:
        ask = json.dumps([name, block[2], None, key])
        body = urllib.parse.urlencode(
            {"f.req": json.dumps([[[PAGE_CALL, ask, None, "generic"]]])}).encode()
        with urllib.request.urlopen(PAGE_URL + PAGE_CALL, body, timeout=60) as r:
            block = next_block(r.read().decode("utf-8", "replace"))
        out += block_items(block)
    return sorted(out)


def fetch(url, out_dir, rows):
    """Download the photos taken after the last drive in `rows`; returns
    [(time, path)]."""
    last = max((r["time"] for r in rows), default="")
    os.makedirs(out_dir, exist_ok=True)
    got = []
    for t, img in album(url):
        if t[:16] <= last:
            continue
        path = os.path.join(out_dir, t.replace(":", "").replace(" ", "_") + ".jpg")
        with urllib.request.urlopen(img + "=w1600-h1600", timeout=60) as r, \
                open(path, "wb") as fh:
            fh.write(r.read())
        got.append((t, path))
    return got


# --- the data ---------------------------------------------------------------------

def load(path=DATA):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def save(rows, path=DATA):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: r["time"]):
            w.writerow({k: r.get(k, "") for k in FIELDS})


def value(row, key):
    try:
        return float(row.get(key, ""))
    except ValueError:
        return None


def noise(rows, key):
    """One drive's spread: 1.4826 x the median absolute difference of drives
    one after the other, over root two; None with too few."""
    v = [value(r, key) for r in rows if (value(r, "drv_min") or 0) >= MIN_IDLE_MIN]
    v = [x for x in v if x is not None]
    d = [abs(b - a) for a, b in zip(v, v[1:])]
    if len(d) < NOISE_PAIRS:
        return None
    sd = 1.4826 * statistics.median(d) / math.sqrt(2.0)
    return sd or None


def compare(rows, at):
    """{key: (before median, n, after median, n, shift in noise or None)}."""
    rows = sorted(rows, key=lambda r: r["time"])
    use = [r for r in rows if (value(r, "drv_min") or 0) >= MIN_IDLE_MIN]
    out = {}
    for key, _, _ in FIGURES:
        b = [value(r, key) for r in use if r["time"] < at]
        a = [value(r, key) for r in use if r["time"] >= at]
        b = [x for x in b if x is not None]
        a = [x for x in a if x is not None]
        if not b or not a:
            out[key] = (statistics.median(b) if b else None, len(b),
                        statistics.median(a) if a else None, len(a), None)
            continue
        sd = noise(rows, key)
        z = None
        if sd:
            z = ((sum(a) / len(a) - sum(b) / len(b))
                 / (sd * math.sqrt(1.0 / len(a) + 1.0 / len(b))))
        out[key] = (statistics.median(b), len(b), statistics.median(a), len(a), z)
    return out


def fuel_need(rows, at, captures=CAPTURES):
    """What the engine needs of fuel over the image's, before `at` and from it:
    {name: (before median, n, after median, n)} -- `Adapt1 + Adapt2` by the
    display (`docs/proposals.md`'s F25: the two cells give and take between
    them, and their sum at a warm idle is the engine's; the controller, which
    the display does not show, is near nought after a minute of it, so only
    a drive of `MIN_IDLE_MIN` counts), and the captures' two needs
    (`changecheck.py`'s `map_need_idle`, `map_need_part`), which have the
    controller, the venting valve and the oil's hot minutes in them."""
    got = {"Adapt1 + Adapt2, the display": [
        (r["time"], value(r, "adapt1") + value(r, "adapt2")) for r in rows
        if (value(r, "drv_min") or 0) >= MIN_IDLE_MIN and value(r, "adapt1") is not None and value(r, "adapt2") is not None]}
    keys = (("the need at the idle, the captures", "map_need_idle"), ("the need at 10-19 g/s, the captures", "map_need_part"))
    got.update((name, []) for name, _ in keys)
    if os.path.exists(captures):
        with open(captures, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                for name, key in keys:
                    if r.get(key) and r.get("date"):
                        got[name].append((r["date"], float(r[key])))
    out = {}
    for name, xs in got.items():
        b = [v for t, v in xs if t < at[:len(t)]]
        a = [v for t, v in xs if t >= at[:len(t)]]
        out[name] = (statistics.median(b) if b else None, len(b), statistics.median(a) if a else None, len(a))
    return out


def reading(key, value):
    """A figure as `add` writes it: empty where none was read, or where the
    display said "not known" (`NOT_KNOWN`)."""
    if value is None or value in NOT_KNOWN.get(key, ()):
        return ""
    return f"{value:g}"


def last_change(path=CAPTURES):
    """The date of the last capture that comes first after a change."""
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("event_en") and r.get("date")]
    return max((r["date"] for r in rows), default=None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("url")
    f.add_argument("--out", required=True)
    a = sub.add_parser("add")
    a.add_argument("--time", required=True, help="YYYY-MM-DD HH:MM, local")
    for k in FIELDS[1:-1]:
        names = ["--" + k.replace("_", "-")]
        if k == "drv_misf_ecu":
            names.append("--drv-misf-idle")     # its name on the display from 7.0
        a.add_argument(*names, type=float, dest=k)
    a.add_argument("--note", default="")
    c = sub.add_parser("compare")
    c.add_argument("--at", help="YYYY-MM-DD[THH:MM]; the last change by default")
    args = ap.parse_args(argv)
    rows = load()
    if args.cmd == "fetch":
        for t, p in fetch(args.url, args.out, rows):
            print(f"{t}  {p}")
        return 0
    if args.cmd == "add":
        t = args.time[:16]
        if args.drv_misf is not None and t >= SINCE_3_0:
            raise SystemExit(
                "--drv-misf is the dips' estimate, to the converter's 2.1: the "
                "ECU's misfires a minute of warm idle (DrvMisf from 3.0, "
                "DrvMisfIdle from 7.0) are --drv-misf-idle, the whole drive's "
                "count (DrvMisf from 7.0) --drv-misf-all")
        rec = {"time": t, "note": args.note}
        for k in FIELDS[1:-1]:
            rec[k] = reading(k, getattr(args, k))
        rows = [r for r in rows if r["time"] != t] + [rec]
        save(rows)
        return 0
    at = (args.at or last_change() or "").replace("T", " ")
    if not at:
        raise SystemExit("no change to compare at; give --at")
    print(f"drives before {at} against drives after it "
          f"(at least {MIN_IDLE_MIN:g} min of warm idle each):")
    for key, label, better in FIGURES:
        bm, bn, am, an, z = compare(rows, at)[key]
        fmt = lambda x: "-" if x is None else f"{x:g}"  # noqa: E731
        zs = "-" if z is None else f"{z:+.1f}"
        moved = ""
        if z is not None and abs(z) >= Z_MOVED:
            moved = " moved, " + ("better" if (z > 0) == (better > 0) else "worse")
        print(f"  {label:36} before {fmt(bm):>6} ({bn})  after {fmt(am):>6} ({an})"
              f"  shift {zs}{moved}")
    print(HEALTH_7_5)
    print(KNOCKS_10_0)
    print("what the engine needs of fuel over the image's, % (not graded: the images feed the idle differently):")
    for name, (bm, bn, am, an) in fuel_need(rows, at).items():
        fmt = lambda x: "-" if x is None else f"{x:+.1f}"  # noqa: E731
        print(f"  {name:36} before {fmt(bm):>6} ({bn})  after {fmt(am):>6} ({an})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
