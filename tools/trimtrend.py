#!/usr/bin/env python3
"""The trim's four from drive to drive: what the ECU has to give each cylinder.

    python tools/trimtrend.py add CAPTURE...
    python tools/trimtrend.py table
    python tools/trimtrend.py render [--lang cs] [--out FILE]

Written 28/12/2026 (`docs/proposals.md`'s F20, the audit's A022, in the plan
as a step of its own). An image from `...-tel8` on trims the idle's four fuel
bytes itself, levelling the four cylinders' roughness (`ecu/README.md`, *The
idle's bytes trimmed by the ECU*). So **a cylinder that gets worse shows first
in what the trim has to give it** -- its byte climbing from drive to drive --
while the idle's own figures stay level for a while. This keeps that as a
table, a row a captured drive, and draws it.

`add` reads a capture's 0x6B2 over its **warm standing idle with the trim
running** (the coolant at 80 deg C and over, the car at rest, the engine
turning, the status IMAGE on a trimming release) and stores, cylinders 1, 2,
3, 4: the four as that idle ended (`e`), their mean over it by time (`m`),
and how much of it each stood on its lowest and its highest allowed byte
(`lo`, `hi`, per cent; both of the ECU's limits, `livepage.trim_room`: the
reach from the image's own byte, and 124 to 140) -- with the image's own
four, its reach, the release, the idle's setting in force for most of that
time (`m59try.words`; "-" before release 12) and whether an order of two
settings ran in it. Under `MIN_S` of such idle a capture gives no row.

`table` prints the rows in time order, **apart by image and by the idle's
setting** -- each moves the trim's centre (`early30` alone moves 1 and 2 by
two to four steps), so only rows of one group are a trend -- with each byte
as steps from the image's own, the weak strokes left by cylinder a thousand
(`docs/engine-health/cylinder-fuel.csv`, where `cylfuel.py stops` has the
capture) and, between the captures, **the display's `CylConfig` as he
photographed it** (`docs/engine-health/display.csv`'s notes, where they give
the four bytes: `m59tel.display_fours` says when a number names its four).

`render` draws it beside `cylinders-share.svg`
(docs/engine-health/trim-trend.svg): each cylinder's byte, the image's own
as a thin line, a ring where the cylinder stood on a limit for half the idle
and more, a gap and a label wherever the image or the setting changes.

Nothing here judges; with few drives on one image and setting it is a record
to come back to, not a verdict.
"""

import argparse
import bisect
import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "ecu"))
import canlog  # noqa: E402
import ecuframe  # noqa: E402
import livepage  # noqa: E402
import m59bus  # noqa: E402
import m59tel  # noqa: E402
import m59try  # noqa: E402
import misfthreshold  # noqa: E402
import tipinscan  # noqa: E402

DOCS = os.path.join(HERE, "..", "docs", "engine-health")
DATA = os.path.join(DOCS, "trim-trend.csv")
DISPLAY = os.path.join(DOCS, "display.csv")
FUEL = os.path.join(DOCS, "cylinder-fuel.csv")
FIGURE = os.path.join(DOCS, "trim-trend.svg")
CYLS = (1, 2, 3, 4)
FIRING = (1, 3, 4, 2)             # 0x6B2's four are in this order
FIELDS = (("cap", "when", "release", "setting", "order", "min", "reach")
          + tuple(f"{k}{c}" for k in ("own", "e", "m", "lo", "hi") for c in CYLS))
WARM_C = misfthreshold.WARM_C
STANDING_KMH = 0.1
RUNNING_RPM = 300.0
STATUS_GAP_S = 2.0                # a status's four count for no longer than this
MIN_S = 180.0                     # warm standing idle with the trim running, for a row
ON_LIMIT = 50.0                   # per cent of the idle on a limit: drawn as a ring
COLOUR = {1: "#5b7fa6", 2: "#2e8b57", 3: "#c0503a", 4: "#d08a1a"}   # cylshare.py's
#: A display note that gives CylConfig's four bytes by cylinder.
CYLCONFIG = re.compile(r"CylConfig (\d{4}) \((\d+) / (\d+) / (\d+) / (\d+) on 1 / 2 / 3 / 4")


def releases():
    with open(ecuframe.RELEASES, encoding="utf-8") as fh:
        return json.load(fh)


def natural(four):
    """0x6B2's four (cylinders 1, 3, 4, 2) as cylinders 1, 2, 3, 4."""
    by = dict(zip(FIRING, four))
    return tuple(by[c] for c in CYLS)


def _held(samples, t, stale):
    i = bisect.bisect_right([s[0] for s in samples], t) - 1
    return samples[i][1] if i >= 0 and t - samples[i][0] <= stale else None


class Held:
    def __init__(self, samples, stale):
        self.t = [t for t, _ in samples]
        self.v = [v for _, v in samples]
        self.stale = stale

    def at(self, t):
        i = bisect.bisect_right(self.t, t) - 1
        return self.v[i] if i >= 0 and t - self.t[i] <= self.stale else None


def measure(path):
    """A capture's row (`FIELDS`, figures as numbers), or None: no trimming
    image's status in it, or under `MIN_S` of warm standing idle with the
    trim running."""
    frames = canlog.parse_file(path)
    status = [(t, s) for t, s in ecuframe.fuel_status(path, frames) if ecuframe.trims(s)]
    if not status:
        return None
    release = status[-1][1]["release"]
    own = livepage.own_four(releases()[str(release)]["recipe"])
    if own is None:
        return None
    reach = m59tel.trim_rule(release).reach
    room = livepage.trim_room(own, own, reach)
    bus = tipinscan.read(path, frames)
    speed = Held([(r[0], (r[1], r[7])) for r in bus], 0.5)
    coolant = Held(misfthreshold.coolant(frames, frames[0].ts_ms), 60.0)
    trial = []
    if release >= m59bus.TRIAL_RELEASE:
        _, _, second = ecuframe.read_both(path, frames)
        trial = [(r.t, m59try.read(r.fields["trial_now"], r.fields.get("trial_block", 0)))
                 for r in second if "trial_now" in r.fields]
    del frames
    setting = Held(trial, 5.0)
    total, order = 0.0, 0.0
    sums = [0.0] * 4
    low, high = [0.0] * 4, [0.0] * 4
    settings = collections.Counter()
    end = None
    for (t, s), (t1, _) in zip(status, status[1:] + [(status[-1][0], None)]):
        dt = min(t1 - t, STATUS_GAP_S)
        now, c = speed.at(t), coolant.at(t)
        if (now is None or c is None or c < WARM_C or now[0] <= RUNNING_RPM
                or now[1] >= STANDING_KMH or s["source"] != "IMAGE" or not s["whole"]):
            continue
        four = natural(s["bytes"])
        total += dt
        end = four
        for i, b in enumerate(four):
            sums[i] += b * dt
            low[i] += dt * (b <= room[i][0])
            high[i] += dt * (b >= room[i][1])
        law = setting.at(t)
        if law is not None:
            settings[law["setting"]] += dt
            order += dt * law["runs"]
    if total < MIN_S or end is None:
        return None
    when = canlog.host_clock(path)
    row = {"cap": os.path.basename(path).split("_")[0],
           "when": when.strftime("%Y-%m-%d %H:%M") if when else "",
           "release": release,
           "setting": m59try.words(settings.most_common(1)[0][0]) if settings else "-",
           "order": int(order >= 60.0), "min": total / 60.0, "reach": reach}
    for i, c in enumerate(CYLS):
        row.update({f"own{c}": own[i], f"e{c}": end[i], f"m{c}": sums[i] / total,
                    f"lo{c}": 100.0 * low[i] / total, f"hi{c}": 100.0 * high[i] / total})
    return row


def _fmt(key, v):
    if isinstance(v, float):
        return f"{v:.2f}" if key[0] == "m" and key != "min" else f"{v:.1f}"
    return str(v)


def load(path=DATA):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def save(rows, path=DATA):
    rows = sorted(rows, key=lambda r: (r["when"], int(r["cap"])))
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def upsert(rows, row):
    text = {k: _fmt(k, row[k]) for k in FIELDS}
    return [r for r in rows if r["cap"] != text["cap"]] + [text]


def display_rows(path=DISPLAY):
    """[{when, e1..e4, number}] of the display's photographs whose note
    gives CylConfig's four bytes by cylinder."""
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            m = CYLCONFIG.search(r.get("note") or "")
            if m:
                out.append(dict({"when": r["time"], "number": m.group(1), "cap": ""},
                                **{f"e{c}": m.group(1 + c) for c in CYLS}))
    return out


def weak(path=FUEL):
    """{capture: {cylinder: weak strokes a thousand}} over its warm stops
    in `cylinder-fuel.csv`."""
    w = collections.defaultdict(lambda: [0.0] * 5)
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                for c in CYLS:
                    w[r["cap"]][c] += float(r[f"w{c}"])
                w[r["cap"]][0] += float(r["n"])
    return {cap: {c: 1000.0 * v[c] / v[0] for c in CYLS} for cap, v in w.items() if v[0]}


def group(r):
    """What a row is a trend with: the image and the idle's setting."""
    return r["release"], r["setting"]


def merged(rows, shown):
    """The captures' rows and the display's in time order; a display row
    takes the image and setting of the capture before it."""
    out, last = [], None
    for r in sorted(rows + shown, key=lambda r: (r["when"], r["cap"] == "")):
        if r["cap"]:
            last = r
        elif last is None:
            continue
        else:
            r = dict(r, release=last["release"], setting=last["setting"],
                     **{f"own{c}": last[f"own{c}"] for c in CYLS})
        out.append(r)
    return out


def table(rows, shown, out=sys.stdout):
    w = weak()
    last = None
    for r in merged(rows, shown):
        if group(r) != last:
            last = group(r)
            own = " / ".join(r[f"own{c}"] for c in CYLS)
            print(f"\nrelease {r['release']}, the idle's setting {r['setting']}; the image's "
                  f"own four {own} (cylinders 1, 2, 3, 4)", file=out)
            print("  capture   when              min   the four at the idle's end (steps from own)"
                  "     mean steps            on a limit, %      weak a 1,000", file=out)
        steps = [int(r[f"e{c}"]) - int(r[f"own{c}"]) for c in CYLS]
        four = " ".join(f"{r[f'e{c}']} ({s:+d})" for c, s in zip(CYLS, steps))
        if not r["cap"]:
            print(f"  display   {r['when']:<16}        {four}   CylConfig {r['number']}", file=out)
            continue
        mean = " ".join(f"{float(r[f'm{c}']) - int(r[f'own{c}']):+5.1f}" for c in CYLS)
        lim = " ".join(("lo" if float(r[f"lo{c}"]) >= float(r[f"hi{c}"]) else "hi")
                       + f"{max(float(r[f'lo{c}']), float(r[f'hi{c}'])):4.0f}"
                       if max(float(r[f"lo{c}"]), float(r[f"hi{c}"])) >= 0.5 else "   -  "
                       for c in CYLS)
        wk = w.get(r["cap"])
        print(f"  {r['cap']:>5}{'*' if r['order'] == '1' else ' '}   {r['when']:<16} "
              f"{float(r['min']):5.1f}   {four}   {mean}   {lim}   "
              + (" ".join(f"{wk[c]:4.1f}" for c in CYLS) if wk else "-"), file=out)
    print("\n  * an order of two settings ran in that idle (abtest.py): the four are of both",
          file=out)


TEXT = {
    "en": {"title": "The trim's four from drive to drive: what the ECU gives each cylinder",
           "cyl": "cylinder", "y": "the idle's fuel byte",
           "note": "The four as each capture's warm standing idle ended; thin line: the image's "
                   "own byte; ring: on a limit for half the idle and more;",
           "note2": "hollow: the display's CylConfig as photographed. A gap wherever the image "
                    "or the idle's setting changes: each moves the trim's centre.",
           "foot": "Generated by tools/trimtrend.py from trim-trend.csv and display.csv.",
           "rel": "release", "disp": "MFD", "cap": "capture", "set": "setting",
           "none": "no setting of the idle's (before release 12)"},
    "cs": {"title": "Čtveřice trimu od jízdy k jízdě: co ECU kterému válci dává",
           "cyl": "válec", "y": "bajt paliva na volnoběhu",
           "note": "Čtveřice na konci teplého stání každé nahrávky; tenká čára: vlastní bajt "
                   "obrazu; kroužek: na limitu polovinu stání a víc;",
           "note2": "prázdný bod: CylConfig z displeje, jak ho vyfotil. Mezera všude, kde se "
                    "mění obraz nebo nastavení volnoběhu: obojí posouvá střed trimu.",
           "foot": "Vygenerováno tools/trimtrend.py z trim-trend.csv a display.csv.",
           "rel": "verze", "disp": "MFD", "cap": "záznam", "set": "nastavení",
           "none": "bez nastavení volnoběhu (před verzí 12)"},
}
W, H = 900, 470
X0, X1, Y0, Y1 = 78.0, 884.0, 90.0, 380.0
B_MIN, B_MAX = 123, 141


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def render(rows, shown, lang="en"):
    t = TEXT[lang]
    pts = merged(rows, shown)
    groups = []
    for r in pts:
        if not groups or group(groups[-1][0]) != group(r):
            groups.append([])
        groups[-1].append(r)
    slots = len(pts) + len(groups) - 1
    step = (X1 - X0) / max(slots, 1)

    def y(b):
        return Y1 - (float(b) - B_MIN) / (B_MAX - B_MIN) * (Y1 - Y0)

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" '
         f'style="max-width:{W}px" font-family="Helvetica,Arial,sans-serif" role="img" '
         f'aria-label="{_esc(t["title"])}">',
         f'<rect width="{W}" height="{H}" fill="#fcfcfb"/>',
         f'<text x="20" y="28" font-size="18" font-weight="bold" fill="#111">'
         f'{_esc(t["title"])}</text>']
    for k, c in enumerate(CYLS):
        o.append(f'<rect x="{20 + 90 * k}" y="40" width="14" height="4" fill="{COLOUR[c]}"/>'
                 f'<text x="{38 + 90 * k}" y="46" font-size="12" fill="#222">'
                 f'{t["cyl"]} {c}</text>')
    o.append(f'<text x="20" y="66" font-size="11" fill="#555">{_esc(t["note"])}</text>')
    o.append(f'<text x="20" y="80" font-size="11" fill="#555">{_esc(t["note2"])}</text>')
    for b in range(124, 141, 2):
        o.append(f'<line x1="{X0}" y1="{y(b):.1f}" x2="{X1}" y2="{y(b):.1f}" stroke="#e4e4e0"/>'
                 f'<text x="{X0 - 8}" y="{y(b) + 4:.1f}" font-size="11" fill="#555" '
                 f'text-anchor="end">{b}</text>')
    o.append(f'<text x="30" y="{(Y0 + Y1) / 2:.0f}" font-size="11" fill="#555" '
             f'transform="rotate(-90 30 {(Y0 + Y1) / 2:.0f})" text-anchor="middle">'
             f'{_esc(t["y"])}</text>')
    for k, word in enumerate((t["cap"], t["rel"], t["set"])):
        o.append(f'<text x="6" y="{Y1 + (18, 46, 62)[k]}" font-size="10" fill="#777">{word}</text>')
    i, said = 0, None
    for g in groups:
        xs = [X0 + (i + k + 0.5) * step for k in range(len(g))]
        a, b = xs[0] - step * 0.4, xs[-1] + step * 0.4
        o.append(f'<text x="{(a + b) / 2:.1f}" y="{Y1 + 46}" font-size="11" fill="#222" '
                 f'text-anchor="middle">{g[0]["release"]}</text>'
                 f'<line x1="{a:.1f}" y1="{Y1 + 32}" x2="{b:.1f}" y2="{Y1 + 32}" stroke="#999"/>')
        if g[0]["setting"] != said:           # the setting once, where it changes
            said = g[0]["setting"]
            o.append(f'<text x="{a:.1f}" y="{Y1 + 62}" font-size="10" fill="#555">'
                     f'{_esc(said if said != "-" else t["none"])}</text>')
        for x, r in zip(xs, g):
            o.append(f'<text x="{x:.1f}" y="{Y1 + 18}" font-size="10" fill="#555" '
                     f'text-anchor="middle">{r["cap"] or t["disp"]}</text>')
        for c in CYLS:
            col = COLOUR[c]
            o.append(f'<line x1="{a:.1f}" y1="{y(g[0][f"own{c}"]):.1f}" x2="{b:.1f}" '
                     f'y2="{y(g[0][f"own{c}"]):.1f}" stroke="{col}" stroke-width="1" '
                     f'opacity="0.45"/>')
            if len(g) > 1:
                line = " ".join(f"{x:.1f},{y(r[f'e{c}']):.1f}" for x, r in zip(xs, g))
                o.append(f'<polyline points="{line}" fill="none" stroke="{col}" '
                         f'stroke-width="2"/>')
            for x, r in zip(xs, g):
                yy = y(r[f"e{c}"])
                if not r["cap"]:
                    o.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="3.5" fill="#fcfcfb" '
                             f'stroke="{col}" stroke-width="2"/>')
                    continue
                o.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="3.5" fill="{col}"/>')
                if max(float(r[f"lo{c}"]), float(r[f"hi{c}"])) >= ON_LIMIT:
                    o.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="7" fill="none" '
                             f'stroke="{col}" stroke-width="1.5"/>')
        i += len(g) + 1
    o.append(f'<text x="20" y="{H - 12}" font-size="10" fill="#777">{_esc(t["foot"])}</text>')
    o.append("</svg>")
    return "\n".join(o) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="a capture's row into trim-trend.csv")
    a.add_argument("captures", nargs="+", metavar="CAPTURE")
    sub.add_parser("table", help="the rows, apart by image and setting")
    r = sub.add_parser("render", help="the figure")
    r.add_argument("--lang", choices=("en", "cs"), default="en")
    r.add_argument("--out", default=FIGURE)
    args = ap.parse_args(argv)
    if args.cmd == "add":
        rows = load()
        for path in args.captures:
            row = measure(path)
            name = os.path.basename(path)
            if row is None:
                print(f"{name}: no row -- no trimming image's status, or under "
                      f"{MIN_S / 60:.0f} min of warm standing idle with the trim running")
                continue
            rows = upsert(rows, row)
            save(rows)
            print(f"{name}: release {row['release']}, {row['setting']}, {row['min']:.1f} min: "
                  + " / ".join(str(row[f"e{c}"]) for c in CYLS) + " at its end, the image's own "
                  + " / ".join(str(row[f"own{c}"]) for c in CYLS))
        return 0
    if args.cmd == "table":
        table(load(), display_rows())
        return 0
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(render(load(), display_rows(), args.lang))
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
