"""The minute table of a captured drive, ready to send to the owner.

Once a minute it reads the capture usbtin_capture.py is writing and the
newest part of the VCDS log vcds_log.py is writing, and prints one
markdown table, transposed (one row per quantity, so it fits a phone):

- the stop's length first, with what is left of the warm stop
  (--stop-min, the protocol's 25), only while the car stands;
- oil, coolant, engine speed, speed (livewatch.py --once);
- at a standstill IdleHealth and its EWMA (the display's figure), as
  livewatch.py reads them; while driving they are left out and the table
  says so. **The converter's estimates its 3.0 dropped have no row** (the
  owner, 19/12/2026): the misfires counted from the dips and the
  cylinders' shares of the idle -- the ECU's own figures have (below);
- the fuel flow over the last minute from the bus (replay.walk);
- VCDS's last row: load, air mass, throttle, spark advance, the lambda
  loop and probe, and block 014's total, which flips between its count
  and zero, so the minute's non-zero rows, their maximum and the first
  non-zero reading of the log are given too;
- **on an image that sends the ECU's own frame 0x6B0** (a recipe ending
  in `-tel2`, 19/12/2026 on), the ECU's own figures over the last minute
  by its own cylinders (`ecuframe.figures()`): each cylinder's roughness
  (202's unit; 4 to 5 counts a misfire) and behind them whether the crank
  wheel's band 1 is learnt (204.1), the misfires it counted and the
  load (A6, the maps' axis, as on the converter's idle page; in VCDS's
  per cent too where the second frame 0x6B1 gives the cap), the
  knock control's largest retard and its knocks, in the minute and since
  the capture's start; the lambda controller,
  both probes, 032's two cells; **from the second frame 0x6B1** (a recipe
  ending in `-tel3`, `-tel4`, `-tel5`, `-tel6`, `-tel7` or `-tel8`) 003's air, plate and spark, the minute's
  medians, in VCDS's place (plan.md, *The tools off VCDS's logs*; the
  spark at a standing idle is 003.4 as VCDS shows it from `-tel4` alone),
  and the intake air (004.4), at a standstill with its level in the
  stop's first minute; **with --intake-goal** (the owner, 20/12/2026, on
  the audit's A014.3) whether the drive between two sets of `...-tel5`, `...-tel6`, `...-tel7` or `...-tel8`
  has brought it back to the start of the stop before.
  These need no name from the mark. At a
  standstill the roughness and the misfires stand with the idle's rows.

    python tools/minutetable.py CAPTURE "C:/.../name 14-33-3 YY-MM-DD.CSV" --lang cs
    python tools/minutetable.py CAPTURE --lang cs      # no VCDS log this session

The VCDS log may hold any groups (one to three), or be left out: on an
image with both frames the session needs none (`cyl2860`'s drive on),
and on one with 0x6B0 alone it logs only what the frame lacks -- 003,
for the air, the plate and the spark -- and 014's rows are then left
out.

Run it under a monitor from the capture's start, never plain livewatch.py.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import canlog  # noqa: E402
import replay  # noqa: E402

LIVEWATCH = os.path.join(HERE, "livewatch.py")
FUEL_WINDOW_MS = 60000.0

#: No prefix on the ECU's own figures: the owner knows where they come from;
#: what is VCDS's alone says so (his word, at the car, 19/12/2026).
LABELS = {
    "en": {
        "stop": "**stop**", "left": "{m} min (of {t} min, {l} min left)",
        "done": "{m} min ({t} min reached)", "oil": "oil", "coolant": "coolant",
        "rpm": "engine speed", "speed": "speed", "mode": "mode",
        "driving": "driving (idle rows left out)", "ih": "IdleHealth / EWMA",
        "ih_v": "{v} / {e} (last {s} s of idle)",
        "time": "time", "temps": "coolant / oil", "t014d": "VCDS 014 total, detection",
        "fuel": "fuel",
        "fuel_v": "{lh} l/h over the minute (now {now} l/h), mean {v} km/h",
        "per100": ", {c} l/100 km", "load": "VCDS load", "maf": "VCDS air mass",
        "throttle": "VCDS throttle", "spark": "VCDS spark advance",
        "lambda": "VCDS lambda loop", "probe": "VCDS lambda probe",
        "t014": "VCDS 014 total (last row)", "d014": "VCDS 014 detection",
        "s014": "VCDS 014 in the minute",
        "s014_v": "active in {a}/{n} rows; total non-zero in {z} rows, max {mx}",
        "first014": "VCDS 014 first non-zero", "first014_v": "{v} at {clock}",
        "never": "not yet", "vcds": "VCDS", "norow": "no row yet",
        "e_rough": "roughness 1 / 2 / 3 / 4", "e_misf": "misfires in the minute 1 / 2 / 3 / 4",
        "e_ret": "retard in the minute, largest (knocks) 1 / 2 / 3 / 4",
        "e_drive": "retard since the start, largest (knocks) 1 / 2 / 3 / 4", "e_lam": "lambda / front / rear",
        "e_load": "load", "e_air": "air / plate / spark",
        "e_032": "032 idle / part", "e_caught": "frame caught",
        "e_intake": "intake air", "i_start": "at the stop's start {v} °C",
        "i_reached": "goal {g} °C (+{m}): reached",
        "i_left": "goal {g} °C (+{m}): {l} °C to go",
        "band1": {True: "band1 learnt", False: "band1 not learnt", None: "band1 ?"},
    },
    "cs": {
        "stop": "**stání**", "left": "{m} min (do {t} min zbývá {l} min)",
        "done": "{m} min ({t} min uplynulo)", "oil": "olej",
        "coolant": "chladicí kapalina", "rpm": "otáčky", "speed": "rychlost",
        "mode": "režim", "driving": "jízda (řádky volnoběhu vynechány)",
        "ih": "IdleHealth / EWMA", "ih_v": "{v} / {e} (posledních {s} s volnoběhu)",
        "time": "čas", "temps": "voda / olej", "t014d": "VCDS 014 celkem, detekce",
        "fuel": "spotřeba",
        "fuel_v": "{lh} l/h za minutu (teď {now} l/h), průměr {v} km/h",
        "per100": ", {c} l/100 km", "load": "VCDS zátěž", "maf": "VCDS MAF",
        "throttle": "VCDS škrticí klapka", "spark": "VCDS předstih",
        "lambda": "VCDS lambda regulace", "probe": "VCDS lambda sonda",
        "t014": "VCDS 014 celkem (poslední řádek)", "d014": "VCDS 014 detekce",
        "s014": "VCDS 014 za minutu",
        "s014_v": "aktivováno v {a}/{n} řádcích; celkový nenulový v {z} řádcích, max {mx}",
        "first014": "VCDS 014 poprvé", "first014_v": "{v} v {clock}",
        "never": "zatím ne", "vcds": "VCDS", "norow": "zatím žádný řádek",
        "e_rough": "neklid 1 / 2 / 3 / 4", "e_misf": "misfiry za minutu 1 / 2 / 3 / 4",
        "e_ret": "retard za minutu, nejvíc (klepnutí) 1 / 2 / 3 / 4",
        "e_drive": "retard za celou jízdu, nejvíc (klepnutí) 1 / 2 / 3 / 4", "e_lam": "lambda / přední / zadní",
        "e_load": "zátěž", "e_air": "vzduch / klapka / předstih",
        "e_intake": "nasávaný vzduch", "i_start": "na začátku stání {v} °C",
        "i_reached": "cíl {g} °C (+{m}): dosaženo",
        "i_left": "cíl {g} °C (+{m}): ještě {l} °C",
        "e_032": "032 volnoběh / část. zátěž", "e_caught": "rámec zachycen",
        "band1": {True: "band1 naučen", False: "band1 nenaučen", None: "band1 ?"},
    },
}

LW_RE = re.compile(r"(\d\d:\d\d:\d\d)\s+oil (\S+) C, coolant (\S+) C, (\d+) rpm, "
                   r"(\d+) km/h\s*\|\s*(.*)")
#: The two figures are "--" until livewatch.py has one: a stop whose idle has
#: not settled yet, the first of a start.
STOP_RE = re.compile(r"standing ([\d.]+) min: IdleHealth (\d+|--) \(last (\d+) s idle\), "
                     r"EWMA (\d+|--),")

# VCDS column labels (the label file's, Czech) -> the table's row
#: "hmotn" (003.2, hmotn.nasav.vzduchu), not "vzduchu": with 006 in the
#: log its third field, the intake air's temperature (teplota nasav.
#: vzduchu), comes first and took the row (`alt1`, 16/12/2026).
#: "Motor zatizeni", not "zatizeni": 055 and 056 end in the load's state
#: bits (zatizeni Stav), which took the load's row (`wot4tel3`, 19/12/2026).
VCDS_KEYS = [("load", "Motor zatizeni"), ("maf", "hmotn"), ("throttle", "klapka"),
             ("spark", "predstihu"), ("lambda", "lambda rizeni"),
             ("probe", "Oxygen"), ("t014", "celkovy"), ("d014", "Rozpoznani")]
UNITS = {"load": " %", "maf": " g/s", "throttle": "°", "spark": "°",
         "lambda": " %", "probe": " V"}


def num(lang, x):
    return x.replace(".", ",") if lang == "cs" else x


def fuel_line(frames, L, lang):
    """The last minute's mean flow and speed, by the clock: `frames` as
    canlog.parse_file gives them, the clock unwrapped. (Until 23/12/2026
    the last 1,212 frames of 0x480, taken for a minute at 49.5 ms each: the
    adapter catches a fifth to a quarter of the hundred sent a second, and
    on `116` those frames were anything from 23 to 71 s.)"""
    pts = [(t, cp.flow_lh, st.speed_kmh if st.speed_valid else 0.0)
           for t, st, cp in replay.walk(frames)]
    if len(pts) < 2:
        return "-"
    start = pts[-1][0] - FUEL_WINDOW_MS
    # each row stands for the time since the one before; a gap longer than
    # the flow's own window is the bus stopped, not that flow going on
    win = [(b[0] - max(a[0], start), b[1], b[2]) for a, b in zip(pts, pts[1:])
           if b[0] > start and 0 < b[0] - a[0] <= replay.FLOW_WINDOW_MS]
    took = sum(w[0] for w in win)
    if not took:
        return "-"
    lh = sum(w[0] * w[1] for w in win) / took
    v = sum(w[0] * w[2] for w in win) / took
    s = L["fuel_v"].format(lh=num(lang, f"{lh:.2f}"), now=num(lang, f"{pts[-1][1]:.2f}"),
                           v=f"{v:.0f}")
    if v > 5:
        s += L["per100"].format(c=num(lang, f"{lh / v * 100:.1f}"))
    return s


def total014(row, base=1):
    """014's total (its third field) in a row whose 014 starts at column
    `base` (its time; 1 when 014 is the log's first group)."""
    try:
        return int(float(row[base + 3]))
    except (ValueError, IndexError):
        return 0


def is_time(x):
    return x.strip().replace(".", "", 1).isdigit()


def groups_of(row):
    """The groups of a VCDS log, in its columns' order, from the row that
    names them (`,Skupina A:,'014,,,,Skupina B:,'003`)."""
    return [c.strip().lstrip("'") for c in row.split(",") if c.strip().startswith("'")]


def read_vcds(csv):
    """The newest part's last full row as {key: value}, and the 014 summary
    (None for a log without 014). A log of one, two or three groups: with
    the ECU's own frame on the bus the session logs only what the frame
    lacks, 003 alone (19/12/2026)."""
    parts = glob.glob(csv[:-4] + "*.CSV") or glob.glob(csv[:-4] + "*.csv")
    if not parts:
        return None, None
    path = max(parts, key=os.path.getmtime)
    try:
        with open(path, encoding="cp1250", errors="replace") as fh:
            # VCDS writes the file in blocks, so the end of a running log is a
            # row cut anywhere: its last field empty or half a number
            # (`wot4tel3`'s drive, 19/12/2026: "předstih" with no figure)
            whole = fh.read().rpartition("\n")[0]
            rows = [r for r in whole.splitlines() if r.strip()]
    except OSError:
        return None, None
    if len(rows) < 7:
        return None, None
    m = re.search(r"(\d\d):(\d\d):(\d\d)", rows[0])
    start = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) if m else None
    groups = groups_of(rows[2])
    width = 1 + 5 * (len(groups) or 3)
    full = [r.split(",") for r in rows[5:] if len(r.split(",")) >= width and is_time(r.split(",")[1])]
    if not full:
        return None, None
    last = full[-1]
    n1, n2 = rows[3].split(","), rows[4].split(",")
    values = {}
    for i in range(1, len(last)):
        lab = " ".join(x.strip() for x in (n1[i] if i < len(n1) else "",
                                           n2[i] if i < len(n2) else "") if x.strip())
        for key, needle in VCDS_KEYS:
            if key not in values and needle in lab:
                values[key] = last[i].strip()
    if "014" not in groups:
        return values, None
    base = 1 + 5 * groups.index("014")
    tl = float(last[1])
    minute = [r for r in full if tl - float(r[1]) <= 60]
    first = next((r for r in full if total014(r, base) > 0), None)
    summary = {
        "a": sum(1 for r in minute if r[base + 4].strip().startswith("aktiv")),
        "n": len(minute),
        "z": sum(1 for r in minute if total014(r, base) > 0),
        "mx": max((total014(r, base) for r in minute), default=0),
        "first": None,
    }
    if first is not None:
        clock = "t = %s s" % first[1].strip()
        if start is not None:
            s = int(start + float(first[1]))
            clock = "%02d:%02d:%02d" % (s // 3600 % 24, s // 60 % 60, s % 60)
        summary["first"] = (total014(first, base), clock)
    return values, summary


def ecu_load(a6, cap):
    """The ECU's load: VCDS's per cent, A6 over D = floor(cap / 100)
    (`loadaxis.py`), with A6 behind it; A6 alone with no cap to divide by
    (no 0x6B1, or the engine stopped, the cap 0)."""
    if a6 is None:
        return "?"
    if not cap or cap < 100:
        return f"A6 {a6:.0f}"
    return f"{min(100.0, 100.0 * a6 / (cap // 100)):.0f} % (A6 {a6:.0f})"


def intake_row(second, t1, L, lang, window_s=60.0, stood_s=None, goal=None,
               margin=3.0):
    """The intake air (004.4) off 0x6B1's page 1, the minute's median, as a
    row; None without it. `stood_s`: the seconds the car has stood, and the
    row adds the median of the stop's first minute. `goal`: the level the
    drive between two sets of `...-tel5`, `...-tel6`, `...-tel7` or `...-tel8` brings the intake back to (the
    start of the stop before; plan.md Part 1, *Next*, the owner 20/12/2026
    on A014.3), and the row says whether it is within `margin` of it."""
    import ecuframe
    import statistics
    pts = [(r.t, ecuframe.m59tel.scaled2("intake", r.fields["intake"]))
           for r in second if "intake" in r.fields]
    now = [v for t, v in pts if t >= t1 - window_s]
    if not now:
        return None

    def n(x):
        return num(lang, f"{x:.1f}").replace("-", "−")
    v = statistics.median(now)
    out = [n(v) + " °C"]
    if stood_s is not None:
        t0 = t1 - stood_s
        first = [x for t, x in pts if t0 <= t < t0 + 60.0]
        if first:
            out.append(L["i_start"].format(v=n(statistics.median(first))))
    if goal is not None:
        out.append(L["i_reached"].format(g=n(goal), m=n(margin)) if v <= goal + margin
                   else L["i_left"].format(g=n(goal), m=n(margin), l=n(v - goal - margin)))
    return (L["e_intake"], out[0] + (" (" + "; ".join(out[1:]) + ")" if out[1:] else ""))


def ecu_rows(frames, L, lang, window_s=60.0, stood_s=None, goal=None, margin=3.0):
    """The ECU's own figures over the last `window_s` of the capture, from
    0x6B0 (`ecuframe.figures`), as rows; [] when it has no such frame.
    `frames` as canlog.parse_file gives them, the clock unwrapped.
    `stood_s`, `goal`, `margin`: the intake's row (`intake_row`)."""
    import ecuframe
    import statistics
    if not frames or frames[0].ts_ms is None:
        return []
    rows_, bursts, second = ecuframe.read_both(None, frames)
    if not rows_:
        return []
    t1 = rows_[-1].t
    whole = ecuframe.retards(rows_)
    # knocks alone, as `ecuframe.py --knocks` tells them: a stored retard
    # put back is a rise too, and no knock (5 for 3 on 19/12/2026)
    found = [(t, c) for t, c, _, kind in ecuframe.knocks(rows_) if kind == "knock"]
    rows_ = [r for r in rows_ if r.t >= t1 - window_s]
    bursts = [b for b in bursts if b[0] >= t1 - window_s]
    f = ecuframe.figures(rows_, bursts)
    cyl = (1, 2, 3, 4)

    def n(x, d=1):
        return num(lang, f"{x:+.{d}f}").replace("-", "−") if x is not None else "?"
    rough = " / ".join(n(statistics.mean(f["rough"][c]), 2) if f["rough"][c] else "?" for c in cyl)
    learnt = [r.fields["band1"] for r in rows_ if "band1" in r.fields]
    band1 = bool(learnt[-1]) if learnt else None
    rough += " (%s)" % L["band1"][band1]
    misf = " / ".join(str(f["misf"][c]) for c in cyl)

    def knock(largest, knocks):
        return "%s (%d)" % (num(lang, f"{largest:.1f}") if largest is not None else "?", knocks)
    ret = " / ".join(knock(f["retard"][c], sum(1 for t, k in found
                                                 if k == c and t >= t1 - window_s)) for c in cyl)
    drive = " / ".join(knock(max((v for _, v in whole[c][0]), default=None),
                             sum(1 for _, k in found if k == c))
                       for c in cyl)

    def med(xs, d):
        return num(lang, f"{statistics.median(xs):.{d}f}").replace("-", "−") if xs else "?"
    caught = ecuframe.caught(rows_, bursts)
    # by the frame's own counter: 0x280's frames are lost on the way too,
    # and against them the share read 105 % (19/12/2026)
    share = caught["frames"] / (caught["frames"] + caught["lost"])
    intake = intake_row(second, t1, L, lang, window_s, stood_s, goal, margin)
    caps = [r.fields["cap"] for r in second if r.t >= t1 - window_s and r.fields.get("cap")]
    load = ecu_load(f["load"], statistics.median_low(caps) if caps else None)
    fast = [r for r in second if r.t >= t1 - window_s and "plate" in r.fields]
    air = []
    if fast:
        def cell(name, d):
            return med([ecuframe.m59tel.scaled2(name, r.fields[name]) for r in fast], d)
        air = [(L["e_air"], "%s g/s / %s° / %s°" % (cell("air", 2), cell("plate", 1),
                                                     cell("spark", 1)))]
    if intake:
        air.append(intake)
    return [(L["e_rough"], rough), (L["e_misf"], misf), (L["e_load"], load)] + air + [
            (L["e_ret"], ret + " °KW"), (L["e_drive"], drive + " °KW"),
            (L["e_lam"], "%s %% / %s V / %s V" % (med(f["lam"], 2), med(f["front"], 3),
                                                  med(f["rear"], 3))),
            (L["e_032"], "%s / %s %%" % (med(f["add"], 1), med(f["mul"], 1))),
            (L["e_caught"], num(lang, f"{100 * share:.0f}") + " %")]


def table(lw, fuel, vcds, s014, L, lang, stop_min, ecu=(), logged=True):
    """At a standstill the idle's rows first, then temperatures, engine
    speed and fuel; while driving temperatures, engine speed, speed and
    fuel. The rest (VCDS, the ECU's own rows but the roughness and the
    misfires at a standstill) after, the time always on top. `logged` False:
    the session runs no VCDS log, and the table has no row for one."""
    m = LW_RE.match(lw)
    if not m:
        return "| | |\n|---|---|\n| livewatch | %s |" % lw
    hm, oil, cool, rpm, kmh, rest = m.groups()
    st = STOP_RE.search(rest)
    rows = []

    def r014():
        out = []
        if vcds and ("t014" in vcds or "d014" in vcds):
            out.append((L["t014d"], "%s, %s" % (vcds.get("t014", "?"), vcds.get("d014", "?"))))
        if s014:
            out.append((L["s014"], L["s014_v"].format(**{k: s014[k] for k in ("a", "n", "z", "mx")})))
            out.append((L["first014"], L["first014_v"].format(v=s014["first"][0], clock=s014["first"][1])
                        if s014["first"] else L["never"]))
        return out

    temps = (L["temps"], f"{cool} / {oil} °C")
    speed_rpm = (L["rpm"], f"{rpm} rpm" if lang == "en" else f"{rpm} ot/min")
    if st:
        mins = float(st.group(1))
        left = stop_min - mins
        txt = (L["left"].format(m=num(lang, st.group(1)), t=f"{stop_min:g}",
                                l=num(lang, f"{left:.1f}")) if left > 0 else
               L["done"].format(m=num(lang, st.group(1)), t=f"{stop_min:g}"))
        rows.append((L["stop"], "**%s**" % txt))
        rows.append((L["ih"], L["ih_v"].format(v=st.group(2), e=st.group(4), s=st.group(3))))
        idle = (L["e_rough"], L["e_misf"])
        rows += [row for row in ecu if row[0] in idle]
        ecu = [row for row in ecu if row[0] not in idle]
        rows += r014()
        rows += [temps, speed_rpm, (L["fuel"], fuel)]
    else:
        rows += [temps, speed_rpm, (L["speed"], f"{kmh} km/h"), (L["fuel"], fuel),
                 (L["mode"], L["driving"])]
    if vcds:
        for key in ("load", "maf", "throttle", "spark"):
            if key in vcds:
                rows.append((L[key], num(lang, vcds[key]).replace("-", "−") + UNITS[key]))
        if "lambda" in vcds or "probe" in vcds:
            rows.append((L["lambda"], "%s %% / %s V" % (num(lang, vcds.get("lambda", "?")).replace("-", "−"),
                                                         num(lang, vcds.get("probe", "?")))))
    elif logged and vcds is None:    # {}: it logs groups with no row here
        rows.append((L["vcds"], L["norow"]))
    if not st:
        rows += r014()
    rows += list(ecu)
    return f"| **{L['time']}** | **{hm}** |\n|---|---|\n" + "\n".join(f"| {a} | {b} |" for a, b in rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", help="the capture usbtin_capture.py is writing")
    ap.add_argument("vcds", nargs="?",
                    help="the --out given to vcds_log.py (its parts -2, -3 ... are "
                         "found), of any groups; left out on a session with no "
                         "VCDS log (the ECU's own rows come from the capture)")
    ap.add_argument("--lang", choices=sorted(LABELS), default="en")
    ap.add_argument("--stop-min", type=float, default=25.0,
                    help="the warm stop's length the stop row counts down to")
    ap.add_argument("--intake-goal", type=float, metavar="C",
                    help="the intake air at the start of the stop before (its "
                         "table's 'at the stop's start'): the row says when the "
                         "drive between two sets of ...-tel5, -tel6, -tel7 or -tel8 has brought it back")
    ap.add_argument("--intake-margin", type=float, default=3.0, metavar="C",
                    help="how far above the goal counts as back (default 3)")
    ap.add_argument("--every", type=float, default=60.0, help="seconds between tables")
    ap.add_argument("--once", action="store_true", help="one table and exit")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    L = LABELS[a.lang]
    while True:
        lw = subprocess.run([sys.executable, LIVEWATCH, a.capture, "--once"],
                            capture_output=True, text=True).stdout.strip()
        try:
            frames = canlog.parse_file(a.capture)
            fuel = fuel_line(frames, L, a.lang)
        except Exception as e:  # a half-written line must not end the watch
            frames, fuel = None, "? (%s)" % e
        try:
            st = STOP_RE.search(lw)
            ecu = ecu_rows(frames, L, a.lang,
                           stood_s=60.0 * float(st.group(1)) if st else None,
                           goal=a.intake_goal, margin=a.intake_margin) if frames else []
        except Exception:  # the frame's rows are extra: never end the watch
            ecu = []
        try:
            vcds, s014 = read_vcds(a.vcds) if a.vcds else (None, None)
        except Exception:
            vcds, s014 = None, None
        print(table(lw, fuel, vcds, s014, L, a.lang, a.stop_min, ecu,
                    logged=bool(a.vcds)), flush=True)
        if a.once:
            return 0
        time.sleep(a.every)


if __name__ == "__main__":
    sys.exit(main())
