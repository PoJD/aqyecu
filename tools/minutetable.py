"""The minute table of a captured drive, ready to send to the owner.

Once a minute it reads the capture usbtin_capture.py is writing and the
newest part of the VCDS log vcds_log.py is writing, and prints one
markdown table, transposed (one row per quantity, so it fits a phone):

- the stop's length first, with what is left of the warm stop
  (--stop-min, the protocol's 25), only while the car stands;
- oil, coolant, engine speed, speed (livewatch.py --once);
- at a standstill IdleHealth, its EWMA and every cylinder's share of the
  idle with the weakest, as livewatch.py reads it (the converter's 0x605
  rule since its 2.1); while driving these rows are left out and the
  table says so. The misfires counted from the dips have no row: the
  ECU's own count has (below), as on the converter's pages since its 3.0;
- the fuel flow over the last minute from the bus (replay.walk);
- VCDS's last row: load, air mass, throttle, spark advance, the lambda
  loop and probe, and block 014's total, which flips between its count
  and zero, so the minute's non-zero rows, their maximum and the first
  non-zero reading of the log are given too;
- **on an image that sends the ECU's own frame 0x6B0** (a recipe ending
  in `-tel2`, 19/12/2026 on), the ECU's own figures over the last minute
  by its own cylinders (`ecuframe.figures()`): each cylinder's roughness
  (202's unit; 4 to 5 counts a misfire), the misfires it counted and the
  knock control's largest retard and its knocks; the lambda controller,
  both probes, 032's two cells. These need no name from the mark. At a
  standstill the roughness and the misfires stand with the idle's rows.

The slots' shares are named by the camshaft's mark, as livewatch.py names them
(canfuel's idledips.py; on any image, since 18/12/2026). --pairs prints only
the sums 1+4 and 2+3, when they are wanted; a figure livewatch.py marks as
unnamed would be printed as pairs whatever the flag says. The pairs survive
a mistake of 360 degrees in the naming (two slots), not one of 180 degrees,
which swaps them.

    python tools/minutetable.py CAPTURE "C:/.../name 14-33-3 YY-MM-DD.CSV" --lang cs
    python tools/minutetable.py CAPTURE --lang cs      # no VCDS log this session

The VCDS log may hold any groups (one to three): on an image with the
ECU's own frame the session logs only what the frame lacks -- 003, for
the air, the plate and the spark -- and 014's rows are then left out.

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
FRAMES_PER_MINUTE = 1212   # 0x480 every 49.5 ms

LABELS = {
    "en": {
        "stop": "**stop**", "left": "{m} min (of {t} min, {l} min left)",
        "done": "{m} min ({t} min reached)", "oil": "oil", "coolant": "coolant",
        "rpm": "engine speed", "speed": "speed", "mode": "mode",
        "driving": "driving (idle rows left out)", "ih": "IdleHealth / EWMA",
        "ih_v": "{v} / {e} (last {s} s of idle)",
        "time": "time", "temps": "coolant / oil", "t014d": "014 total, detection",
        "slot": "slot {k}", "weakest": "weakest",
        "weakest_v": "slot {k}{n}, block {b} {s} s ago", "unnamed": " (not named)",
        "noblock": "no block yet", "slots": "slots",
        "pairs": "pairs (sum of shares)", "block": "block",
        "block_v": "{b}, {s} s ago", "fuel": "fuel",
        "fuel_v": "{lh} l/h over the minute (now {now} l/h), mean {v} km/h",
        "per100": ", {c} l/100 km", "load": "load", "maf": "air mass",
        "throttle": "throttle", "spark": "spark advance",
        "lambda": "lambda loop", "probe": "lambda probe",
        "t014": "014 total (last row)", "d014": "014 detection",
        "s014": "014 in the minute",
        "s014_v": "active in {a}/{n} rows; total non-zero in {z} rows, max {mx}",
        "first014": "014 first non-zero", "first014_v": "{v} at {clock}",
        "never": "not yet", "vcds": "VCDS", "norow": "no row yet",
        "e_rough": "ECU roughness 1 / 2 / 3 / 4", "e_misf": "ECU misfires in the minute 1 / 2 / 3 / 4",
        "e_ret": "ECU retard, largest (knocks) 1 / 2 / 3 / 4", "e_lam": "ECU lambda / front / rear",
        "e_032": "ECU 032 idle / part", "e_caught": "ECU frame caught",
    },
    "cs": {
        "stop": "**stání**", "left": "{m} min (do {t} min zbývá {l} min)",
        "done": "{m} min ({t} min uplynulo)", "oil": "olej",
        "coolant": "chladicí kapalina", "rpm": "otáčky", "speed": "rychlost",
        "mode": "režim", "driving": "jízda (řádky volnoběhu vynechány)",
        "ih": "IdleHealth / EWMA", "ih_v": "{v} / {e} (posledních {s} s volnoběhu)",
        "time": "čas", "temps": "voda / olej", "t014d": "014 celkem, detekce", "slot": "slot {k}", "weakest": "nejslabší",
        "weakest_v": "slot {k}{n}, blok {b} před {s} s",
        "unnamed": " (nepojmenovaný)", "noblock": "zatím žádný blok",
        "slots": "sloty", "fuel": "spotřeba",
        "pairs": "páry (součet podílů)", "block": "blok",
        "block_v": "{b}, před {s} s",
        "fuel_v": "{lh} l/h za minutu (teď {now} l/h), průměr {v} km/h",
        "per100": ", {c} l/100 km", "load": "zátěž", "maf": "MAF",
        "throttle": "škrticí klapka", "spark": "předstih",
        "lambda": "lambda regulace", "probe": "lambda sonda",
        "t014": "014 celkem (poslední řádek)", "d014": "014 detekce",
        "s014": "014 za minutu",
        "s014_v": "aktivováno v {a}/{n} řádcích; celkový nenulový v {z} řádcích, max {mx}",
        "first014": "014 poprvé", "first014_v": "{v} v {clock}",
        "never": "zatím ne", "vcds": "VCDS", "norow": "zatím žádný řádek",
        "e_rough": "ECU neklid 1 / 2 / 3 / 4", "e_misf": "ECU misfiry za minutu 1 / 2 / 3 / 4",
        "e_ret": "ECU retard nejvíc (klepnutí) 1 / 2 / 3 / 4", "e_lam": "ECU lambda / přední / zadní",
        "e_032": "ECU 032 volnoběh / část. zátěž", "e_caught": "ECU rámec zachycen",
    },
}

LW_RE = re.compile(r"(\d\d:\d\d:\d\d)\s+oil (\S+) C, coolant (\S+) C, (\d+) rpm, "
                   r"(\d+) km/h\s*\|\s*(.*)")
STOP_RE = re.compile(r"standing ([\d.]+) min: IdleHealth (\d+) \(last (\d+) s idle\), "
                     r"EWMA (\d+), Misfires (\d+) \(stop (\d+), MisfAvg ([\d.-]+)\)")
CYL_RE = re.compile(r"cylinders (1:\S+ 2:\S+ 3:\S+ 4:\S+), weakest (\d)( \(not named\))?, "
                    r"(?:figure|block) (\d+) (\d+) s ago")

# VCDS column labels (the label file's, Czech) -> the table's row
#: "hmotn" (003.2, hmotn.nasav.vzduchu), not "vzduchu": with 006 in the
#: log its third field, the intake air's temperature (teplota nasav.
#: vzduchu), comes first and took the row (`alt1`, 16/12/2026).
VCDS_KEYS = [("load", "zatizeni"), ("maf", "hmotn"), ("throttle", "klapka"),
             ("spark", "predstihu"), ("lambda", "lambda rizeni"),
             ("probe", "Oxygen"), ("t014", "celkovy"), ("d014", "Rozpoznani")]
UNITS = {"load": " %", "maf": " g/s", "throttle": "°", "spark": "°",
         "lambda": " %", "probe": " V"}


def num(lang, x):
    return x.replace(".", ",") if lang == "cs" else x


def read_frames(capture):
    frames = []
    with open(capture, encoding="ascii", errors="replace") as fh:
        for ln in fh:
            f = canlog.parse_line(ln.strip())
            if f is not None:
                frames.append(f)
    return frames


def fuel_line(frames, L, lang):
    pts = [(cp.flow_lh, st.speed_kmh if st.speed_valid else 0.0)
           for _t, st, cp in replay.walk(frames)]
    if len(pts) < 2:
        return "-"
    win = pts[-FRAMES_PER_MINUTE:]
    lh = sum(p[0] for p in win) / len(win)
    v = sum(p[1] for p in win) / len(win)
    s = L["fuel_v"].format(lh=num(lang, f"{lh:.2f}"), now=num(lang, f"{pts[-1][0]:.2f}"),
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
            rows = [r for r in fh.read().splitlines() if r.strip()]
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


def ecu_rows(frames, L, lang, window_s=60.0):
    """The ECU's own figures over the last `window_s` of the capture, from
    0x6B0 (`ecuframe.figures`), as rows; [] when it has no such frame.
    `frames` as canlog.parse_file gives them, the clock unwrapped."""
    import ecuframe
    import statistics
    if not frames or frames[0].ts_ms is None:
        return []
    rows_, bursts = ecuframe.read(None, frames)
    if not rows_:
        return []
    t1 = rows_[-1].t
    rows_ = [r for r in rows_ if r.t >= t1 - window_s]
    bursts = [b for b in bursts if b[0] >= t1 - window_s]
    f = ecuframe.figures(rows_, bursts)
    cyl = (1, 2, 3, 4)

    def n(x, d=1):
        return num(lang, f"{x:+.{d}f}").replace("-", "−") if x is not None else "?"
    rough = " / ".join(n(statistics.mean(f["rough"][c]), 2) if f["rough"][c] else "?" for c in cyl)
    misf = " / ".join(str(f["misf"][c]) for c in cyl)
    ret = " / ".join("%s (%d)" % (num(lang, f"{f['retard'][c]:.1f}") if f["retard"][c] is not None
                                  else "?", f["knocks"][c]) for c in cyl)

    def med(xs, d):
        return num(lang, f"{statistics.median(xs):.{d}f}").replace("-", "−") if xs else "?"
    caught = ecuframe.caught(rows_, bursts)
    share = caught["frames"] / caught["bursts"] if caught["bursts"] else 0.0
    return [(L["e_rough"], rough), (L["e_misf"], misf), (L["e_ret"], ret + " °KW"),
            (L["e_lam"], "%s %% / %s V / %s V" % (med(f["lam"], 2), med(f["front"], 3),
                                                  med(f["rear"], 3))),
            (L["e_032"], "%s / %s %%" % (med(f["add"], 1), med(f["mul"], 1))),
            (L["e_caught"], num(lang, f"{100 * share:.0f}") + " %")]


def table(lw, fuel, vcds, s014, L, lang, stop_min, pairs=False, ecu=(),
          logged=True):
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
        cy = CYL_RE.search(rest)
        if cy and (pairs or cy.group(3)):
            sh = {k: float(v.rstrip("%")) for k, v in (p.split(":") for p in cy.group(1).split())}
            txt = "  ".join("%s %s" % (k, num(lang, f"{sh[a] + sh[b]:+.1f}").replace("-", "−"))
                            for k, a, b in (("1+4", "1", "4"), ("2+3", "2", "3")))
            rows.append((L["pairs"], "%s %%" % txt))
            rows.append((L["block"], L["block_v"].format(b=cy.group(4), s=cy.group(5))))
        elif cy:
            shares = "  ".join("%s %s" % (k, num(lang, val).replace("%", "").replace("-", "−"))
                               for k, val in (part.split(":") for part in cy.group(1).split()))
            rows.append((L["slots"], "%s %%" % shares))
            rows.append((L["weakest"], L["weakest_v"].format(
                k=cy.group(2), n="", b=cy.group(4), s=cy.group(5))))
        else:
            rows.append((L["slots"], L["noblock"]))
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
    elif logged:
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
    ap.add_argument("--every", type=float, default=60.0, help="seconds between tables")
    ap.add_argument("--once", action="store_true", help="one table and exit")
    ap.add_argument("--pairs", action="store_true",
                    help="only the pair sums 1+4 and 2+3, never single cylinders "
                         "(the cylinders are named by the camshaft's mark; an "
                         "unnamed figure gets pairs anyway)")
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
            frames = read_frames(a.capture)
            fuel = fuel_line(frames, L, a.lang)
        except Exception as e:  # a half-written line must not end the watch
            frames, fuel = None, "? (%s)" % e
        try:
            # canlog.parse_file unwraps the adapter's minute-long clock;
            # read_frames' raw stamps would put every minute on the last
            ecu = ecu_rows(canlog.parse_file(a.capture), L, a.lang) if frames else []
        except Exception:  # the frame's rows are extra: never end the watch
            ecu = []
        try:
            vcds, s014 = read_vcds(a.vcds) if a.vcds else (None, None)
        except Exception:
            vcds, s014 = None, None
        print(table(lw, fuel, vcds, s014, L, a.lang, a.stop_min, a.pairs, ecu,
                    logged=bool(a.vcds)), flush=True)
        if a.once:
            return 0
        time.sleep(a.every)


if __name__ == "__main__":
    sys.exit(main())
