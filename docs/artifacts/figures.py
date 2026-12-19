#!/usr/bin/env python3
"""The figures of the ECU document (docs/artifacts/ecu-changes.md), drawn
from the images themselves, and the page assembled around them.

    python docs/artifacts/figures.py --original O --image I
        --capture test/fixtures/91_wot3tel2b_z1.txt --out DIR
        [--page docs/artifacts/ecu-changes.html]

Every number a figure draws is computed here from the factory image, the
images the recipes make of it (`ecu/m59img.py`) and, for the lambda loop,
the ECU's own frame in a capture (`tools/ecuframe.py`). The figures carry
factory calibration values, so **nothing this writes is committed**: DIR
is outside the repository (the scratchpad), and the images are deleted
after (`docs/artifacts/ecu-changes.md`, *How it is built*).

With --page, the template's `<!--fig:NAME-->` markers are replaced by the
figures and `<!--num:NAME-->` by the numbers, and DIR/index.html written.

Standard library only; SVG with classes the page styles (`.ink`, `.mute`,
`.more`, `.less`, `.grid`), so a figure follows the page's theme.
"""

import argparse
import hashlib
import html
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "ecu"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import m59img      # noqa: E402
import sparkmap    # noqa: E402

E = html.escape
# The image in the ECU (the owner, 19/12/2026: wot4 and tel3, written that
# weekend). Until ecu/m59img.py holds the tel3 recipe, the figures are drawn
# from BASE, whose calibration is the same: tel3 adds code alone.
IN_ECU = "fuel34b-adv8-swing6-throttle-gate-wot4-tel3"
BASE = "fuel34b-adv8-swing6-throttle-gate-wot4-tel2"
WOT3 = "fuel34b-adv8-swing6-throttle-gate-wot3-tel2"      # the map's history
IDLE_TABLES = (0x0B850, 0x0B87B)
FUEL_MAP = 0x092CC
GATE_AXIS = 0x09376
B9_DEG = 0.434            # 003.3's scale of the throttle byte (ecu/README.md)


# --- small SVG helpers --------------------------------------------------------

def svg(w, h, body, label):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{E(label)}" '
            f'class="fig" style="max-width:{round(w * 1.15)}px">{body}</svg>')


def text(x, y, s, cls="ink", anchor="start", size=12, weight=None, extra=""):
    wt = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" font-size="{size}" '
            f'text-anchor="{anchor}"{wt}{extra}>{E(str(s))}</text>')


def line(x1, y1, x2, y2, cls="grid", extra=""):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'class="{cls}"{extra}/>')


def poly(points, cls, extra=""):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{p}" class="{cls}" fill="none"{extra}/>'


def box(x, y, w, h, label, cls="node", sub=None, size=12):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{cls}"/>'
    if sub:
        out += text(x + w / 2, y + h / 2 - 3, label, "ink", "middle", size, 600)
        out += text(x + w / 2, y + h / 2 + 13, sub, "mute", "middle", size - 1)
    else:
        out += text(x + w / 2, y + h / 2 + 4, label, "ink", "middle", size, 600)
    return out


def arrow(x1, y1, x2, y2, cls="edge", label=None, dy=-6):
    out = (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}" '
           f'marker-end="url(#ah)"/>')
    if label:
        out += text((x1 + x2) / 2, (y1 + y2) / 2 + dy, label, "mute", "middle", 11)
    return out


DEFS = ('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" '
        'markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>')


class Axes:
    """A plot area mapping data to pixels, with its grid and labels."""

    def __init__(self, x0, y0, w, h, xr, yr):
        self.x0, self.y0, self.w, self.h = x0, y0, w, h
        self.xr, self.yr = xr, yr

    def x(self, v):
        return self.x0 + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def y(self, v):
        return self.y0 + self.h - (v - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def frame(self, xticks, yticks, xfmt=str, yfmt=str, xlabel="", ylabel=""):
        out = []
        for t in yticks:
            out.append(line(self.x0, self.y(t), self.x0 + self.w, self.y(t)))
            out.append(text(self.x0 - 6, self.y(t) + 4, yfmt(t), "mute", "end", 11))
        for t in xticks:
            out.append(text(self.x(t), self.y0 + self.h + 16, xfmt(t), "mute",
                            "middle", 11))
        out.append(line(self.x0, self.y0 + self.h, self.x0 + self.w,
                        self.y0 + self.h, "axis"))
        if xlabel:
            out.append(text(self.x0 + self.w / 2, self.y0 + self.h + 34, xlabel,
                            "mute", "middle", 11))
        if ylabel:
            out.append(text(self.x0, self.y0 - 10, ylabel, "mute", "start", 11))
        return "".join(out)


def heat(cells, rows, cols, cell_w, cell_h, x0, y0, value_fmt, colour,
         tip, row_fmt=str, col_fmt=str, row_title="", col_title=""):
    """A heat map: `colour(v)` gives (class, opacity) for a cell."""
    out = []
    for j, c in enumerate(cols):
        out.append(text(x0 + j * cell_w + cell_w / 2, y0 - 6, col_fmt(c), "mute",
                        "middle", 10))
    for i, r in enumerate(rows):
        y = y0 + i * cell_h
        out.append(text(x0 - 6, y + cell_h / 2 + 4, row_fmt(r), "mute", "end", 10))
        for j, c in enumerate(cols):
            v = cells[i][j]
            cls, op = colour(v)
            x = x0 + j * cell_w
            out.append(f'<g><title>{E(tip(r, c, v))}</title>'
                       f'<rect x="{x + 1:.1f}" y="{y + 1:.1f}" width="{cell_w - 2:.1f}" '
                       f'height="{cell_h - 2:.1f}" rx="2" class="{cls}" '
                       f'fill-opacity="{op:.2f}"/>'
                       + (text(x + cell_w / 2, y + cell_h / 2 + 3.5, value_fmt(v),
                               "ink", "middle", 9.5) if value_fmt(v) != "" else "")
                       + '</g>')
    if col_title:
        out.append(text(x0 + len(cols) * cell_w / 2, y0 - 22, col_title, "mute",
                        "middle", 11))
    if row_title:
        out.append(text(x0 - 6, y0 - 22, row_title, "mute", "end", 11))
    return "".join(out)


def diverging(limit):
    def colour(v):
        if abs(v) < 1e-9:
            return "cell0", 1.0
        return ("more" if v > 0 else "less") + "f", min(0.85, 0.2 + 0.65 * abs(v) / limit)
    return colour


def sequential(lo, hi):
    def colour(v):
        return "seqf", 0.08 + 0.72 * (v - lo) / max(hi - lo, 1e-9)
    return colour


# --- the images ---------------------------------------------------------------

def built_from():
    """The recipe the figures are drawn from: IN_ECU once it exists."""
    return IN_ECU if IN_ECU in m59img.RECIPES else BASE


def load_images(original, image):
    orig = open(original, "rb").read()
    if hashlib.sha256(orig).hexdigest() != m59img.ORIGINAL_SHA256:
        raise SystemExit("--original is not the factory image")
    imgs = {"original": orig, "in_ecu": open(image, "rb").read()}
    if imgs["in_ecu"] != m59img.shaped(orig, built_from())[0]:
        raise SystemExit(f"--image is not the recipe {built_from()}")
    return imgs


def history(orig):
    """wot3's image, the map in the ECU 17-19/12, drawn as history."""
    return m59img.shaped(orig, WOT3)[0]


def area(addr):
    """Which part of the image a byte belongs to, for the summary."""
    spans = [
        ((0x0B85F, 0x0B87B), "idle spark, table 1"),
        ((0x0B88A, 0x0B8A6), "idle spark, table 2"),
        ((0x0B750, 0x0B850), "main spark map"),
        ((0x06D8C, 0x06D8D), "fuel factor mask"),
        ((0x092DE, 0x0930E), "fuel factor map"),
        ((0x0A593, 0x0A5D3), "lambda ramp map"),
        ((0x0A5E7, 0x0A627), "lambda jump map"),
        ((0x08E2C, 0x08F2C), "throttle model, twin 1"),
        ((0x09074, 0x09174), "throttle model, twin 2"),
        ((0x09380, 0x09388), "misfire gate"),
        ((0x0BD00, 0x0BE01), "checksum balance"),
        ((0x022FB, 0x022FE), "code: dispatcher's jump"),
        ((0x140C3, 0x140C6), "code: pre-start hook A"),
        ((0x14480, 0x14483), "code: pre-start hook B"),
        ((0x17910, 0x17AA4), "code: pre-start patch"),
        ((0x1BA90, 0x1BC08), "code: running-engine patch"),
    ]
    for (lo, hi), name in spans:
        if lo <= addr < hi:
            return name
    return f"other 0x{addr:05X}"


def summary(imgs):
    out = {}
    for name in ("in_ecu",):
        counts = {}
        for a, (x, y) in enumerate(zip(imgs["original"], imgs[name])):
            if x != y:
                k = area(a)
                counts[k] = counts.get(k, 0) + 1
        out[name] = {"sha256": hashlib.sha256(imgs[name]).hexdigest(),
                     "bytes": counts, "total": sum(counts.values())}
    return out


# --- F3: the idle's spark ------------------------------------------------------

def idle_deg(cell):
    return 0.75 * cell - 25           # fitted to VCDS 003 (ecu/README.md)


def idle_measured():
    """The warm stop's advance by captures.csv (VCDS 003.4): the factory's
    December captures and every capture on the spark 8 steps earlier."""
    import csv
    rows = list(csv.DictReader(open(os.path.join(ROOT, "docs", "engine-health",
                                                 "captures.csv"))))
    out = {"factory": [], "ours": []}
    for r in rows:
        if not r.get("advance"):
            continue
        n = int(r["cap"][:2])
        if 52 <= n <= 66:
            out["factory"].append((n, float(r["advance"])))
        elif n >= 81:
            out["ours"].append((n, float(r["advance"])))
    return out


def fig_idle(imgs):
    measured = idle_measured()
    r, c, _, o = m59img.table(imgs["original"], IDLE_TABLES[0])
    _, _, _, n = m59img.table(imgs["in_ecu"], IDLE_TABLES[0])
    rpm = [p * 40 for p in r[2]]
    keep = [i for i, x in enumerate(rpm) if x <= 1800]
    col = c[2].index(30)
    ax = Axes(56, 30, 600, 210, (550, 2100), (-2, 18))
    body = [ax.frame(range(600, 2001, 200), range(0, 17, 4), lambda t: f"{t:,}",
                     xlabel="engine speed, rpm",
                     ylabel="idle table's spark, ° before top dead centre (load column 30)")]
    body.append(f'<rect x="{ax.x(745):.1f}" y="{ax.y0}" width="{ax.x(815) - ax.x(745):.1f}" '
                f'height="{ax.h}" class="band"/>')
    body.append(text(ax.x(780), ax.y0 + 12, "idle", "mute", "middle", 10))
    po = [(ax.x(rpm[i]), ax.y(idle_deg(o[i][col]))) for i in keep]
    pn = [(ax.x(rpm[i]), ax.y(idle_deg(n[i][col]))) for i in keep]
    body.append(poly(po, "orig"))
    body.append(poly(pn, "now"))
    for p_ in po:
        body.append(f'<circle cx="{p_[0]:.1f}" cy="{p_[1]:.1f}" r="3" class="origd"/>')
    for p_ in pn:
        body.append(f'<circle cx="{p_[0]:.1f}" cy="{p_[1]:.1f}" r="3" class="nowd"/>')
    body.append(text(ax.x(1120), ax.y(idle_deg(n[2][col])) - 10,
                     "in the ECU: 8 steps (6°) earlier", "ink", "middle", 12, 600))
    body.append(text(ax.x(1120), ax.y(idle_deg(o[2][col])) + 20, "factory", "ink",
                     "middle", 12, 600))
    yl = ax.y(idle_deg(o[keep[-1]][col]))
    body.append(text(ax.x(1830), yl + 4, "the factory's", "mute", "start", 11))
    body.append(text(ax.x(1830), yl + 18, "from 1,800 rpm", "mute", "start", 11))
    for caps, cls, dx in ((measured["factory"], "origd", -9), (measured["ours"], "nowd", 9)):
        for i, (cap, v) in enumerate(caps):
            body.append(f'<g><title>capture {cap}: {v:.2f}° at the warm stop (VCDS 003.4)</title>'
                        f'<rect x="{ax.x(780) + dx - 4 + (i % 3 - 1) * 4:.1f}" y="{ax.y(v) - 4:.1f}" '
                        f'width="8" height="8" class="{cls}" fill-opacity="0.75"/></g>')
    body.append(text(ax.x(840), ax.y(0.6), "squares: the advance measured at each warm stop",
                     "mute", "start", 11))
    return svg(680, 290, "".join(body),
               "The idle table's spark against engine speed: the factory's and "
               "ours, six degrees earlier up to 1,280 rpm, the same from 1,800")


# --- F4: the main spark map -----------------------------------------------------

def fig_spark_maps(imgs, wot3):
    rows = {k: sparkmap.grid(v) for k, v in imgs.items()}
    rows["wot3"] = sparkmap.grid(wot3)
    rpm, load = sparkmap.RPM, sparkmap.LOAD
    cv = sparkmap.curve(imgs["original"])

    def deg_at(rows_, i, j):
        return sparkmap.STEP_DEG * (rows_[i][j] + math.floor(
            sparkmap.curve_at(cv, rpm[i]) + 1e-9) - sparkmap.NEUTRAL)

    views = {}
    cw, ch, x0, y0 = 40, 22, 64, 44
    for key in ("original", "in_ecu"):
        cells = [[deg_at(rows[key], i, j) for j in range(16)] for i in range(16)]
        lo = min(min(r) for r in cells)
        hi = max(max(r) for r in cells)
        views[key] = heat(
            cells, rpm, load, cw, ch, x0, y0, lambda v: f"{v:.0f}",
            sequential(lo, hi),
            lambda r_, c_, v: f"{r_} rpm, load {c_}: {v:.2f}° BTDC",
            row_fmt=lambda r_: f"{r_:,}", col_title="load A6",
            row_title="rpm")
    for key in ("in_ecu", "wot3"):
        d = [[0.75 * (rows[key][i][j] - rows["original"][i][j]) for j in range(16)]
             for i in range(16)]
        views["diff_" + key] = heat(
            d, rpm, load, cw, ch, x0, y0,
            lambda v: "" if abs(v) < 1e-9 else f"{v:+.1f}".replace(".0", ""),
            diverging(8.25),
            lambda r_, c_, v: f"{r_} rpm, load {c_}: {v:+.2f}° against the factory",
            row_fmt=lambda r_: f"{r_:,}", col_title="load A6", row_title="rpm")
    w, h = x0 + 16 * cw + 8, y0 + 16 * ch + 8
    labels = {"original": "the factory's main spark map, ° BTDC",
              "in_ecu": "the main spark map in the ECU, ° BTDC",
              "diff_in_ecu": "the main spark map in the ECU (wot4) less the factory's, °",
              "diff_wot3": "wot3's main spark map (17-19/12) less the factory's, °"}
    return {k: svg(w, h, v, labels[k]) for k, v in views.items()}


# --- F5: the full-throttle line ---------------------------------------------------

def fig_wot_line(imgs, wot3):
    cv = sparkmap.curve(imgs["original"])
    pts = sparkmap.FULL_LOAD
    series = {k: [(r, sparkmap.angle(sparkmap.grid(v), cv, r, a6)) for r, a6 in pts]
              for k, v in (("original", imgs["original"]), ("wot3", wot3),
                           ("in_ecu", imgs["in_ecu"]))}
    ax = Axes(56, 24, 600, 230, (3200, 6300), (17, 35))
    body = [ax.frame(range(3500, 6301, 500), range(18, 35, 4), lambda t: f"{t:,}",
                     xlabel="engine speed at full throttle, rpm (load as the pulls of 91 stood)",
                     ylabel="spark at full throttle, ° BTDC, by the ECU's own sum (before any knock retard)")]
    body.append(f'<rect x="{ax.x(4800):.1f}" y="{ax.y0}" width="{ax.x(5300) - ax.x(4800):.1f}" '
                f'height="{ax.h}" class="band"/>')
    body.append(text(ax.x(5050), ax.y0 + 12, "where it knocked", "mute", "middle", 10))
    cls = {"original": "orig", "in_ecu": "now", "wot3": "next"}
    for k, s in series.items():
        body.append(poly([(ax.x(r), ax.y(d)) for r, d in s], cls[k]))
    lab = {"original": ("factory", 6200, 16, "end"), "in_ecu": ("in the ECU (wot4)", 4000, -10, "end"),
           "wot3": ("wot3, 17–19/12", 4800, -16, "end")}
    for k, (name, at, dy, anchor) in lab.items():
        if k in series:
            d = dict(series[k])[at]
            c = {"original": "mute", "in_ecu": "more", "wot3": "nexttext"}[k]
            body.append(text(ax.x(at) + (-6 if anchor == "end" else 6), ax.y(d) + dy, name,
                             c, anchor, 12, 600))
    return svg(680, 300, "".join(body),
               "The spark along the full-throttle line: the factory's, wot3's "
               "and the image in the ECU, wot4"), series


# --- F6: knocks a step ---------------------------------------------------------

KNOCKS = (   # open.md S4, *The row at 5,000 rpm by gear*: (seconds, knocks) at
             # full throttle on the row's stretch, 4,800-5,300 rpm, by the bus
    ("factory: 60 / 58 (85)", {"5th": (94, 3), "4th": (22, 1), "3rd": (10, 1)}),
    ("wot3: +2 steps (87, 88, 91)", {"5th": (113, 13), "4th": (50, 2), "3rd": (24, 0)}),
    ("gate-wot: +4 steps (86)", {"5th": (8.5, 3), "4th": (22, 1), "3rd": (8, 0)}),
)


def fig_knocks():
    body = []
    gears = ("5th", "4th", "3rd")
    top = 4.0
    x0, w = 210, 440
    for g, gear in enumerate(gears):
        y0 = 16 + g * 112
        body.append(text(10, y0 + 14, f"in {gear}", "ink", "start", 13, 700))
        for i, (name, d) in enumerate(KNOCKS):
            sec, n = d[gear]
            v = 10 * n / sec
            y = y0 + 24 + i * 28
            bw = max(w * v / top, 1.5)
            cls = ("seqf", "moref", "moref")[i]
            op = (0.45, 0.6, 0.95)[i]
            body.append(text(x0 - 8, y + 15, name, "mute", "end", 11))
            body.append(f'<g><title>{E(name)} in {gear}: {n} knocks in {sec} s</title>'
                        f'<rect x="{x0}" y="{y}" width="{bw:.1f}" height="20" rx="3" '
                        f'class="{cls}" fill-opacity="{op}"/></g>')
            body.append(text(x0 + bw + 6, y + 15, f"{v:.2f} per 10 s  ({n} in {sec:g} s)",
                             "ink", "start", 11))
    return svg(720, 350, "".join(body),
               "Knocks every ten seconds at full throttle on the row at 5,000 rpm, "
               "by gear, for the factory's cells and two and four steps over them")


# --- F7, F8: fuel by cylinder -----------------------------------------------------

def fuel_shares(mask, factor):
    """Each cylinder's fuel at the idle (800 rpm row), in % of the factory-free
    mean, before and after the lambda loop takes the mean back."""
    order = (1, 3, 4, 2)                  # bit i is the i-th in firing order
    f = {cyl: (factor if mask >> i & 1 else 128) for i, cyl in enumerate(order)}
    before = {c: 100 * (v - 128) / 128 for c, v in f.items()}
    mean = sum(before.values()) / 4
    return before, {c: v - mean for c, v in before.items()}


def fig_fuel(imgs):
    o, n = imgs["original"], imgs["in_ecu"]
    _, _, start, orow = m59img.table(o, FUEL_MAP)
    _, _, _, nrow = m59img.table(n, FUEL_MAP)
    fo = fuel_shares(o[m59img.CYL_MASK], orow[0][0])   # 800 rpm, the idle's load
    fn = fuel_shares(n[m59img.CYL_MASK], nrow[0][0])
    body = []
    ax = Axes(60, 58, 600, 190, (0.5, 4.5), (-3.5, 3.5))
    body.append(ax.frame([], [-3, -2, -1, 0, 1, 2, 3], yfmt=lambda t: f"{t:+d} %" if t else "0",
                         ylabel="each cylinder's fuel at a warm idle after the lambda loop, % of the mean"))
    for k, cyl in enumerate((1, 2, 3, 4)):
        cx = ax.x(k + 1)
        body.append(text(cx, ax.y0 + ax.h + 18, f"cylinder {cyl}", "ink", "middle", 12, 600))
        for s, (shares, cls, off) in enumerate(((fo, "seqf", -34), (fn, "moref", 4))):
            v = shares[1][cyl]
            y1, y2 = ax.y(max(v, 0)), ax.y(min(v, 0))
            body.append(f'<rect x="{cx + off:.1f}" y="{y1:.1f}" width="30" '
                        f'height="{max(y2 - y1, 1):.1f}" rx="3" class="{cls}" '
                        f'fill-opacity="{0.45 if s == 0 else 0.85}"><title>cylinder {cyl}, '
                        f'{"factory" if s == 0 else "in the ECU"}: {v:+.2f} %</title></rect>')
            body.append(text(cx + off + 15, (y1 - 5) if v >= 0 else (y2 + 13),
                             f"{v:+.1f}", "ink", "middle", 10))
    body.append(line(ax.x0, ax.y(0), ax.x0 + ax.w, ax.y(0), "axis"))
    body.append(f'<rect x="{ax.x0 + 8}" y="6" width="12" height="12" rx="2" class="seqf" fill-opacity="0.45"/>')
    body.append(text(ax.x0 + 26, 16, "factory: mask 05, cylinders 1 and 4 at 130 / 128", "ink", "start", 11))
    body.append(f'<rect x="{ax.x0 + 330}" y="6" width="12" height="12" rx="2" class="moref" fill-opacity="0.85"/>')
    body.append(text(ax.x0 + 348, 16, "in the ECU: mask 06, cylinders 3 and 4 at 134 / 128", "ink", "start", 11))
    f7 = svg(680, 290, "".join(body),
             "Each cylinder's fuel at a warm idle after the lambda loop: the factory "
             "feeds 1 and 4 a little; the image in the ECU feeds 3 and 4, 1 and 2 give "
             "the same back")
    r, c, _, _ = m59img.table(o, FUEL_MAP)
    rpm = [p * 40 for p in r[2]]
    out = []
    for k, (rows_, title) in enumerate(((orow, "factory"), (nrow, "in the ECU"))):
        cells = [[100 * (v - 128) / 128 for v in row] for row in rows_]
        out.append(heat(cells, rpm, c[2], 34, 22, 64 + k * 340, 48,
                        lambda v: f"{v:.1f}" if v else "0", diverging(5),
                        lambda r_, c_, v: f"{r_} rpm, load {c_}: {v:+.2f} %",
                        row_fmt=lambda r_: f"{r_:,}", col_title=f"{title}: factor − 1, %  (load A6)",
                        row_title="rpm"))
    f8 = svg(680, 200, "".join(out),
             "The per-cylinder factor map, the factory's and the one in the ECU: "
             "the rows at 800 and 1,000 rpm at 134 / 128")
    return f7, f8, {"factory": fo, "in_ecu": fn}


# --- F9: the lambda ramp, measured and modelled ---------------------------------------

def lambda_measured(capture, t0, t1):
    import ecuframe
    import m59tel
    rows, _ = ecuframe.read(capture)
    lam = [(r.t, m59tel.scaled("lambda", r.fields["lambda"])) for r in rows
           if "lambda" in r.fields and t0 <= r.t <= t1]
    front = [(r.t, m59tel.scaled("front", r.fields["front"])) for r in rows
             if r.page == 2 and t0 <= r.t <= t1]
    return lam, front


def lambda_model(ramp, jump, delay=55, mask=53, wait=-5, updates=3000):
    """The controller's update as `ecu/lambdasim.py` models it, as a trace
    (an update every 10 ms against a pure delay of `delay` updates)."""
    c, pipe, side = 0.0, [0.0] * delay, 0
    masked = left = 0
    waiting = rich_wait = False
    out = []
    for t in range(updates):
        seen, pipe[t % delay] = pipe[t % delay], c
        crossing = False
        if masked:
            masked -= 1
        else:
            now = 1 if seen >= 0 else 0
            if now != side:
                crossing, masked, side = True, mask, now
                if not waiting and wait > 0 and side == 1:
                    waiting, rich_wait, left = True, True, wait
                elif not waiting and wait < 0 and side == 0:
                    waiting, rich_wait, left = True, False, -wait
        if waiting and left:
            left -= 1
            step = 0
        elif waiting:
            waiting = False
            step = 16 * jump if rich_wait == (side == 1) else ramp
        else:
            step = 16 * jump if crossing else ramp
        c += -step if side else step
        out.append((t * 0.01, 100 * c / 32768))
    return out


def fig_lambda(capture, t0=1700.0, span=8.0):
    lam, front = lambda_measured(capture, t0, t0 + span)
    med = sorted(v for _, v in lam)[len(lam) // 2]
    ax = Axes(56, 26, 610, 150, (0, span), (-1.8, 1.8))
    body = [ax.frame(range(0, int(span) + 1), [-1.5, -1, -0.5, 0, 0.5, 1, 1.5],
                     xfmt=lambda t: f"{t} s", yfmt=lambda t: f"{t:+.1f}" if t else "0",
                     ylabel="measured: the controller C802 from the ECU's own frame, % about its median (91, warm stop)")]
    body.append(poly([(ax.x(t - t0), ax.y(v - med)) for t, v in lam], "now",
                     ' stroke-width="1.6"'))
    ax2 = Axes(56, 222, 610, 46, (0, span), (0.0, 0.9))
    body.append(ax2.frame([], [0.45], yfmt=lambda t: "435 mV"))
    body.append(poly([(ax2.x(t - t0), ax2.y(v)) for t, v in front], "orig",
                     ' stroke-width="1.2"'))
    body.append(text(ax2.x0, ax2.y0 - 6, "the front probe, V: rich over the switch point, lean under",
                     "mute", "start", 11))
    # name one jump, at the highest peak, and the ramp under the trace
    drops = [(a, b) for a, b in zip(lam, lam[1:]) if a[1] - b[1] > 0.6]
    if drops:
        (ta, va), _ = max(drops, key=lambda d: d[0][1])
        body.append(text(ax.x(ta - t0) + 8, ax.y(va - med) + 4,
                         "a jump: 16 × 20 counts, 0.98 %", "ink", "start", 11, 600))
        body.append(text(ax.x(ta - t0) - 30, ax.y(-1.5), "a ramp: 6 counts every 10 ms",
                         "ink", "end", 11, 600))
    meas = svg(700, 300, "".join(body),
               "The lambda controller measured from the ECU's own frame on 91's warm "
               "stop: a saw of jumps and ramps, with the front probe switching under it")
    # modelled factory vs ours
    fac = lambda_model(10, 34)
    our = lambda_model(6, 20)
    a0 = 10.0
    fac = [(t - a0, v) for t, v in fac if a0 <= t <= a0 + 8]
    our = [(t - a0, v) for t, v in our if a0 <= t <= a0 + 8]
    mf = sum(v for _, v in fac) / len(fac)
    mo = sum(v for _, v in our) / len(our)
    ax = Axes(56, 62, 610, 170, (0, 8), (-2.4, 2.4))
    body = [ax.frame(range(0, 9), [-2, -1, 0, 1, 2], xfmt=lambda t: f"{t} s",
                     yfmt=lambda t: f"{t:+d} %" if t else "0",
                     ylabel="modelled (lambdasim.py, the gas's time 0.55 s): the controller, % about its mean")]
    body.append(poly([(ax.x(t), ax.y(v - mf)) for t, v in fac], "orig", ' stroke-width="1.6"'))
    body.append(poly([(ax.x(t), ax.y(v - mo)) for t, v in our], "now", ' stroke-width="2"'))
    pf = max(v - mf for _, v in fac)
    po = max(v - mo for _, v in our)
    ly = 14
    body.append(f'<line x1="{ax.x0}" y1="{ly}" x2="{ax.x0 + 22}" y2="{ly}" class="orig" stroke-width="2"/>')
    body.append(text(ax.x0 + 28, ly + 4, f"factory 10 / 34: peaks ±{pf:.2f} %", "ink", "start", 11))
    body.append(f'<line x1="{ax.x0 + 260}" y1="{ly}" x2="{ax.x0 + 282}" y2="{ly}" class="now" stroke-width="2"/>')
    body.append(text(ax.x0 + 288, ly + 4, f"in the ECU 6 / 20: peaks ±{po:.2f} %", "ink", "start", 11))
    model = svg(700, 278, "".join(body),
                "The lambda controller modelled with the factory's gains and with ours: "
                "the same period, a swing about two fifths lower")
    return meas, model, {"median_pct": med, "peak_factory": pf, "peak_ours": po}


# --- F11, F12: the throttle model and the misfire gate --------------------------------

def fig_throttle():
    pts = sorted(m59img.THROTTLE_REMAP.items())
    ax = Axes(60, 24, 420, 250, (10, 45), (10, 45))
    body = [ax.frame(range(10, 46, 5), range(10, 46, 5), lambda t: f"{t}°", lambda t: f"{t}°",
                     xlabel="throttle angle as the sensor reads it",
                     ylabel="the angle at which the factory model expects the air this body lets in")]
    body.append(line(ax.x(10), ax.y(10), ax.x(45), ax.y(45), "orig", ' stroke-dasharray="4 4"'))
    body.append(text(ax.x(41), ax.y(43.5), "the model as built", "mute", "end", 11))
    xy = [(ax.x(a * B9_DEG), ax.y(b * B9_DEG)) for a, b in pts]
    body.append(poly([(ax.x(10), ax.y(10))] + xy, "now"))
    for (a, b), (x, y) in zip(pts, xy):
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" class="nowd"/>')
        body.append(text(x + 8, y + 14, f"{a * B9_DEG:.0f}° → {b * B9_DEG:.1f}°", "ink", "start", 11))
    return svg(520, 320, "".join(body),
               "The throttle body fitted on 2/10 behaves as a smaller angle at 15 to 40 "
               "degrees; five columns of the model are read at the angle it behaves as")


def fig_gate(imgs):
    def curve(img):
        ax_ = m59img.axis(img, GATE_AXIS)
        return [p * 40 for p in ax_[2]], list(img[ax_[3]:ax_[3] + ax_[1]])
    rpm, o = curve(imgs["original"])
    _, n = curve(imgs["in_ecu"])
    ax = Axes(56, 24, 600, 200, (600, 6200), (20, 60))
    body = [ax.frame(range(1000, 6001, 1000), range(20, 61, 10), lambda t: f"{t:,}",
                     xlabel="engine speed, rpm",
                     ylabel="load A6 under which no misfire is counted")]
    body.append(f'<rect x="{ax.x(700):.1f}" y="{ax.y(33):.1f}" width="{ax.x(860) - ax.x(700):.1f}" '
                f'height="{ax.y(27) - ax.y(33):.1f}" class="band"/>')
    body.append(text(ax.x(900), ax.y(31) + 18, "the warm idle's load since the earlier spark: 27–33",
                     "mute", "start", 11))
    body.append(poly([(ax.x(r), ax.y(v)) for r, v in zip(rpm, o)], "orig"))
    body.append(poly([(ax.x(r), ax.y(v)) for r, v in zip(rpm, n)], "now"))
    body.append(text(ax.x(rpm[0]) + 4, ax.y(o[0]) - 26, f"factory {o[0]} / {o[1]}", "mute", "start", 12, 600))
    body.append(text(ax.x(rpm[0]) + 4, ax.y(n[0]) + 40, f"in the ECU {n[0]} / {n[1]}", "more", "start", 12, 600))
    return svg(680, 270, "".join(body),
               "Misfire detection's load gate: the first two cells lowered from 30 and "
               "32 to 26, under the idle's load")


# --- F1, F2, F10, F13: diagrams -------------------------------------------------------

def fig_ecu():
    b = [DEFS]
    b.append(text(20, 22, "sensors", "mute", "start", 11))
    ins = ["crank wheel (rpm)", "air mass meter", "throttle angle", "lambda probes",
           "coolant, intake air", "knock sensors"]
    for i, s in enumerate(ins):
        b.append(box(20, 32 + i * 40, 150, 30, s, "node", size=11))
        b.append(arrow(172, 47 + i * 40, 226, 47 + i * 40))
    b.append(f'<rect x="230" y="30" width="300" height="236" rx="8" class="node"/>')
    b.append(text(380, 52, "MCS-96 processor — one pass every 10 ms", "ink", "middle", 12, 600))
    tasks = ["load (air a stroke), capped", "fuel: injection time × factors",
             "lambda controller", "spark: map + curve − knock retard",
             "knock control, misfire detection"]
    for i, s in enumerate(tasks):
        b.append(box(246, 64 + i * 34, 268, 26, s, "inner", size=11))
    b.append(text(380, 254, "calibration 48 KB · code in 16 KB banks", "mute", "middle", 11))
    outs = ["injectors 1–4", "ignition coils", "throttle actuator"]
    for i, s in enumerate(outs):
        b.append(arrow(532, 80 + i * 48, 586, 80 + i * 48))
        b.append(box(590, 65 + i * 48, 150, 30, s, "node", size=11))
    b.append(arrow(380, 268, 380, 300))
    b.append(box(250, 302, 260, 36, "CAN controller (82527)", "node",
                 "0x280 0x288 0x480 0x488 · ours: 0x6B0", 11))
    b.append(arrow(512, 320, 586, 320))
    b.append(box(590, 302, 150, 36, "the bus", "node", "converter, display, USBtin", 11))
    b.append(f'<rect x="246" y="64" width="268" height="162" rx="5" class="ours" fill="none"/>')
    return svg(760, 350, "".join(b),
               "The ECU: sensors into one 10 ms pass of the processor, out to the "
               "injectors, coils and throttle, and its frames onto the CAN bus")


FLASH_CAL = [   # the changed calibration, 0x06000-0x0C000 (ecu/README.md)
    (0x06D8C, "fuel mask"), (0x08E08, "throttle model ×2"), (0x092CC, "fuel factor map"),
    (0x09376, "misfire gate"), (0x0A57F, "lambda ramp, jump"), (0x0B72C, "main spark map"),
    (0x0B850, "idle spark ×2"), (0x0BD00, "checksum balance"),
]


def fig_flash():
    x0, w = 20, 720
    X = lambda a: x0 + w * a / 0x40000             # noqa: E731
    b = [text(x0, 18, "the whole 256 KB, by file offset: calibration and common code, "
                      "then 13 code banks of 16 KB, each seen at 0xC000 through a latch",
              "mute", "start", 11)]
    y, h = 28, 26
    b.append(f'<rect x="{X(0):.1f}" y="{y}" width="{X(0xC000) - X(0):.1f}" height="{h}" '
             f'class="seqf" fill-opacity="0.32"/>')
    b.append(text(X(0x6000), y + 17, "calibration", "ink", "middle", 10.5, 600))
    for n in range(3, 16):
        a = n * 0x4000
        ours = n in (5, 6)
        b.append(f'<rect x="{X(a) + 1:.1f}" y="{y}" width="{X(a + 0x4000) - X(a) - 2:.1f}" '
                 f'height="{h}" class="{"oursf" if ours else "seqf"}" '
                 f'fill-opacity="{1 if ours else 0.12}"/>')
        b.append(text((X(a) + X(a + 0x4000)) / 2, y + 17, n, "ink", "middle", 10.5,
                      600 if ours else None))
    # callouts under the strip: the dispatcher's jump, bank 5, bank 6
    calls = [(0x022FB, "the dispatcher's jump, 0x022FB: into the running engine (tel2)", 76),
             (0x16000, "bank 5: the loop before the start; our 404 bytes at its end (tel)", 96),
             (0x1A000, "bank 6: the running engine's pass; our 376 bytes at its end (tel2)", 116)]
    for a, label, ly in calls:
        xa = X(a)
        b.append(f'<polyline points="{xa:.1f},{y + h} {xa:.1f},{ly - 4} {xa + 6:.1f},{ly - 4}" '
                 f'class="tick" fill="none"/>')
        b.append(text(xa + 10, ly, label, "ink", "start", 11))
    # the calibration enlarged
    z0, z1, zy = 0x06000, 0x0C000, 160
    Z = lambda a: x0 + w * (a - z0) / (z1 - z0)    # noqa: E731
    b.append(f'<polyline points="{X(z0):.1f},{y + h} {X(z0):.1f},{y + h + 4} {x0},{zy - 4} {x0},{zy}" '
             f'class="tick" fill="none" stroke-dasharray="3 3"/>')
    b.append(f'<polyline points="{X(z1):.1f},{y + h} {X(z1):.1f},{y + h + 4} {x0 + w},{zy - 4} {x0 + w},{zy}" '
             f'class="tick" fill="none" stroke-dasharray="3 3"/>')
    b.append(f'<rect x="{x0}" y="{zy}" width="{w}" height="{h}" class="seqf" fill-opacity="0.32"/>')
    b.append(text(x0 + 6, zy - 8, "0x06000–0x0C000 enlarged: every map we changed", "mute",
                  "start", 11))
    for k in range(z0, z1 + 1, 0x1000):
        b.append(text(Z(k), zy + h + 14, f"0x{k:05X}", "mute", "middle", 10))
    n = len(FLASH_CAL)
    for i, (a, name) in enumerate(FLASH_CAL):
        xa, xl = Z(a), x0 + (i + 0.5) * w / n
        ly = zy + h + 44 + (i % 2) * 36
        b.append(line(xa, zy, xa, zy + h, "now"))
        b.append(f'<polyline points="{xa:.1f},{zy + h} {xa:.1f},{zy + h + 20} {xl:.1f},{ly - 14}" '
                 f'class="tick" fill="none"/>')
        b.append(text(xl, ly, name, "ink", "middle", 11, 600))
        b.append(text(xl, ly + 13, f"0x{a:05X}", "mute", "middle", 10))
    return svg(760, 300, "".join(b),
               "The flash image: the calibration below 0xC000 holds every map changed, "
               "enlarged below; our code sits at the erased ends of banks 5 and 6")


def fig_loop():
    b = [DEFS]
    nodes = [(20, "front probe", "C816, 5 mV a count"),
             (170, "switch point", "435 mV: rich / lean"),
             (320, "hold", "probe not read ~0.5 s"),
             (470, "jump or ramp", "C802 ± 16·jump / ± ramp"),
             (620, "× adaptation", "032, per-cylinder factor")]
    for x, t, s in nodes:
        b.append(box(x, 40, 130, 46, t, "inner" if t == "jump or ramp" else "node", s, 11))
    for x, _, _ in nodes[:-1]:
        b.append(arrow(x + 132, 63, x + 168, 63))
    b.append(f'<rect x="468" y="38" width="134" height="50" rx="7" class="ours" fill="none"/>')
    b.append(text(535, 106, "gains from two maps: ours 6 / 20", "more", "middle", 11, 600))
    b.append(box(620, 130, 130, 36, "injection", "node", None, 11))
    b.append(arrow(685, 88, 685, 128))
    b.append(f'<path d="M620,148 C300,190 60,190 85,90" class="edge" fill="none" marker-end="url(#ah)"/>')
    b.append(text(330, 196, "exhaust gas reaches the probe about 0.55 s later", "mute", "middle", 11))
    return svg(770, 210, "".join(b),
               "The lambda loop: the probe switches, a hold, then a jump and a ramp of "
               "the controller, through the adaptation into the injection, and the gas "
               "back to the probe")


def fig_flow():
    b = [DEFS]
    b.append(box(20, 20, 120, 40, "reset", "node", None, 12))
    b.append(arrow(142, 40, 178, 40))
    b.append(f'<rect x="180" y="12" width="300" height="118" rx="8" class="node"/>')
    b.append(text(330, 32, "the loop before the start (bank 5)", "ink", "middle", 12, 600))
    b.append(box(196, 42, 130, 34, "wait: 068E1", "inner", "checksum, 16 B a call", 10.5))
    b.append(box(336, 42, 130, 34, "CAN: 15932", "inner", "the four frames", 10.5))
    b.append(box(196, 86, 130, 34, "patch A (tel)", "oursf", "0x17910", 10.5))
    b.append(box(336, 86, 130, 34, "patch B (tel)", "oursf", "notes the time", 10.5))
    b.append(arrow(261, 76, 261, 84, "edge"))
    b.append(arrow(401, 76, 401, 84, "edge"))
    b.append(arrow(482, 70, 528, 70))
    b.append(text(330, 152, "once the crank turns, the dispatcher takes over →", "mute", "middle", 11))
    b.append(f'<rect x="530" y="12" width="230" height="250" rx="8" class="node"/>')
    b.append(text(645, 32, "the running engine (every 10 ms)", "ink", "middle", 12, 600))
    b.append(box(546, 44, 198, 34, "dispatcher 0x022E9", "inner", "LJMP 0C000 at 0x022FB", 10.5))
    b.append(box(546, 98, 198, 40, "patch (tel2) 0x1BA90", "oursf", "send 0x6B0 for the last burst", 10.5))
    b.append(box(546, 158, 198, 34, "the pass 0xC000 …", "inner", "load, fuel, lambda, spark …", 10.5))
    b.append(box(546, 212, 198, 34, "send routine 15932", "inner", "the burst: 0x280 … 0x488", 10.5))
    b.append(arrow(645, 78, 645, 96))
    b.append(arrow(645, 138, 645, 156))
    b.append(arrow(645, 192, 645, 210))
    b.append(f'<path d="M546,229 C506,229 506,61 544,61" class="edge" fill="none" marker-end="url(#ah)"/>')
    b.append(text(498, 236, "next pass", "mute", "end", 11))
    return svg(780, 276, "".join(b),
               "The program's flow: the loop before the start with tel's two patches, "
               "then the running engine's pass entered through the dispatcher, where "
               "tel2's patch sends the frame first")


# --- F14: the frame, and the appendix: the chain of images written ------------------

def frame_table():
    import m59tel
    every = {0: "40 ms", 1: "40 ms", 2: "40 ms", 3: "40 ms"}
    rows = []
    for page, fields in sorted(m59tel.LAYOUT.items()):
        cells = ['<td class="b0">counter</td>']
        at = {f.at: f for f in fields}
        b = 1
        while b <= 7:
            f = at.get(b)
            if not f:
                cells.append('<td class="spare">—</td>')
                b += 1
                continue
            span = 2 if f.kind == "word" else 1
            addr = ("" if f.addr is None else f"reg {f.addr:02X}" if f.kind == "reg"
                    else f"{f.addr:04X}")
            cells.append(f'<td colspan="{span}" title="{E(f.what)}"><b>{E(f.name)}</b>'
                         f'<small>{E(addr)}</small></td>')
            b += span
        rows.append(f"<tr><th>page {page}</th>{''.join(cells)}</tr>")
    head = "".join(f"<th>b{i}</th>" for i in range(8))
    return (f'<table class="frame"><thead><tr><th></th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>')


WRITTEN = (   # idle-log.md, its headings: (date, recipe or Stage Z, capture, nickname)
    ("12/12", ("stagez", 4), "67, 69", "ecu2"),
    ("13/12", ("stagez-idle", 8), "70", "ecu3"),
    ("13/12", ("stagez", 8), "71", "ecu3c"),
    ("14/12", ("stagez", -8), "72", "ecu5c"),
    ("14/12", ("stagez", 10), "73", "ecu6"),
    ("14/12", "steep", "74", "ecu7"),
    ("14/12", "idle860-z10", "75", "ecu8"),
    ("14–15/12", "fuel3", "76", "fuel3"),
    ("15/12", "fuel13", "77", "fuel13"),
    ("15/12", "fuel34", "78", "fuel34"),
    ("15/12", "fuel134", "79", "fuel134"),
    ("15/12", "fuel134b", "80", "fuel134b"),
    ("15/12", "fuel134-adv8", "81", "fuel134-adv8"),
    ("16–17/12", "fuel134-adv8-swing6-throttle", "85", "image"),
    ("17/12", "fuel34b-adv8-swing6-throttle-gate-wot", "86", "gate"),
    ("17/12", "fuel34b-adv8-swing6-throttle-gate-wot3", "87, 88", "wot3"),
    ("18/12", "fuel34b-adv8-swing6-throttle-gate-wot3-tel", "89", "tel"),
    ("19/12", WOT3, "90, 91", "tel2"),
    ("19–20/12", IN_ECU, "the weekend's drives", "wot4 + tel3"),
)


def holds(orig, img):
    """What an image holds against the original, in a few words."""
    out = []
    d = [img[a] - orig[a] for a in range(0x0B85F, 0x0B87B) if img[a] != orig[a]]
    if d:
        out.append(f"idle spark {d[0]:+d}" if len(set(d)) == 1 else f"idle spark: {len(d)} cells")
    idle = sum(img[a] != orig[a] for a in range(0x0A283, 0x0A2C0))
    if idle:
        out.append("idle speed")
    if img[m59img.CYL_MASK] != orig[m59img.CYL_MASK]:
        out.append(f"fuel mask {img[m59img.CYL_MASK]:02X} at {img[0x092DE]}")
    if img[0x0A593] != orig[0x0A593]:
        out.append(f"λ {2 * (img[0x0A593] // 2)} / {2 * (img[0x0A5E7] // 2)}")
    if img[0x08E2C:0x08F2C] != orig[0x08E2C:0x08F2C]:
        out.append("throttle model")
    if img[0x09380] != orig[0x09380]:
        out.append(f"misfire gate {img[0x09380]}")
    m = sum(img[a] != orig[a] for a in range(0x0B750, 0x0B850))
    if m:
        out.append(f"main map {m} cells")
    c = sum(img[a] != orig[a] for a in range(0xC000, len(img))) + \
        sum(img[a] != orig[a] for a in range(0x022FB, 0x022FE))
    if c:
        out.append(f"code {c} B")
    return " · ".join(out)


def chain(orig):
    rows = []
    for date, how, cap, nick in WRITTEN:
        if isinstance(how, tuple):
            kind, steps = how
            img = m59img.stagez(orig, steps, idle_only=(kind == "stagez-idle"))[0]
            name = ("stagez" if steps > 0 else "advance") + f"-{abs(steps)}" + \
                ("-idle" if kind == "stagez-idle" else "")
        elif how not in m59img.RECIPES:      # IN_ECU before its recipe is in m59img
            what = holds(orig, m59img.shaped(orig, BASE)[0]).split(" · code")[0]
            rows.append((date, nick, how, "", what + " · code: 0x6B0 and 0x6B1", cap))
            continue
        else:
            img = m59img.shaped(orig, how)[0]
            name = how
        rows.append((date, nick, name, hashlib.sha256(img).hexdigest(), holds(orig, img), cap))
    return rows


def chain_table(rows):
    out = []
    for date, nick, name, sha, what, cap in rows:
        out.append(f"<tr><td>{E(date)}</td><td><b>{E(nick)}</b><small>{E(name)}</small></td>"
                   f"<td>{E(what)}</td><td>" + (f"<code>{sha[:8]}…{sha[-4:]}</code>" if sha
                                                 else "—") + "</td>"
                   f"<td>{E(cap)}</td></tr>")
    return ('<table class="chain stack"><thead><tr><th>written</th><th>image</th>'
            '<th>what it holds against the factory</th><th>SHA-256</th><th>read on</th>'
            f'</tr></thead><tbody>{"".join(out)}</tbody></table>')


# --- the code listings -------------------------------------------------------------

import re  # noqa: E402

JAVA = re.compile(r"""(?P<c>/\*.*?\*/|//[^\n]*)|(?P<a>@\w+)|(?P<s>"[^"\n]*")"""
                  r"""|(?P<k>\b(?:final|class|int|long|boolean|void|return|if|else|for|while|"""
                  r"""static|byte|new|true|false|this|private|interface|enum|switch|case|"""
                  r"""break|continue|do|null)\b)|(?P<n>\b0x[0-9A-Fa-f]+\b|\b\d+\b)""", re.S)


def java(src):
    out, pos = [], 0
    for m in JAVA.finditer(src):
        out.append(E(src[pos:m.start()]))
        cls = {"c": "cm", "a": "an", "s": "st", "k": "kw", "n": "nu"}[m.lastgroup]
        out.append(f'<span class="{cls}">{E(m.group())}</span>')
        pos = m.end()
    out.append(E(src[pos:]))
    return "".join(out)


def asm(src):
    lines = []
    for ln in src.split("\n"):
        m = re.match(r"(\S+\s+\S+\s+(?:[0-9A-F]{2} )+\s*)(\S+(?: \S+)?)(\s{2,}.*)?$", ln)
        if m:
            lines.append(f'<span class="cm">{E(m.group(1))}</span>{E(m.group(2))}'
                         + (f'<span class="an">{E(m.group(3))}</span>' if m.group(3) else ""))
        else:
            lines.append(E(ln))
    return "\n".join(lines)


def listings(page):
    page = re.sub(r'<pre class="java">\n?(.*?)</pre>',
                  lambda m: f'<pre class="java"><code>{java(m.group(1))}</code></pre>', page, flags=re.S)
    page = re.sub(r'<pre class="asm">\n?(.*?)</pre>',
                  lambda m: f'<pre class="asm"><code>{asm(m.group(1))}</code></pre>', page, flags=re.S)
    return page


# --- the page --------------------------------------------------------------------------

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--original", required=True)
    p.add_argument("--image", required=True,
                   help=f"the image in the ECU ({IN_ECU}), or {BASE} until its recipe exists")
    p.add_argument("--capture", required=True, help="a capture with 0x6B0 (91)")
    p.add_argument("--out", required=True)
    p.add_argument("--page", help="the page's template")
    p.add_argument("--commit", help="the commit the page is built at, for its footer")
    a = p.parse_args(argv)
    if os.path.abspath(a.out).startswith(ROOT + os.sep):
        raise SystemExit("--out must be outside the repository: the figures carry "
                         "factory calibration values")
    os.makedirs(a.out, exist_ok=True)
    imgs = load_images(a.original, a.image)
    wot3 = history(imgs["original"])
    figs = {"ecu": fig_ecu(), "flash": fig_flash(), "idle": fig_idle(imgs),
            "loop": fig_loop(), "flow": fig_flow(), "throttle": fig_throttle(),
            "gate": fig_gate(imgs), "knocks": fig_knocks()}
    for k, v in fig_spark_maps(imgs, wot3).items():
        figs["map_" + k] = v
    figs["wot"], wot = fig_wot_line(imgs, wot3)
    figs["fuel"], figs["fuelmap"], shares = fig_fuel(imgs)
    figs["lambda_measured"], figs["lambda_model"], lam = fig_lambda(a.capture)
    figs["frame"] = frame_table()
    rows = chain(imgs["original"])
    figs["chain"] = chain_table(rows)
    nums = {"summary": summary(imgs), "wot": wot, "shares": shares, "lambda": lam,
            "chain": rows}
    for k, v in figs.items():
        if not v.startswith("<svg"):
            continue
        with open(os.path.join(a.out, f"{k}.svg"), "w") as f:
            f.write(v)
    with open(os.path.join(a.out, "numbers.json"), "w") as f:
        json.dump(nums, f, indent=1, default=str)
    if a.page:
        page = listings(open(a.page).read())
        for k, v in figs.items():
            page = page.replace(f"<!--fig:{k}-->", v)
        sha = nums["summary"]["in_ecu"]["sha256"]
        exact = built_from() == IN_ECU
        flat = {"name_in_ecu": IN_ECU, "base_name": built_from(),
                "sha_base": sha[:8] + "…" + sha[-4:],
                "image_note": (f"SHA-256 <code>{sha[:8]}…{sha[-4:]}</code>." if exact else
                               f"Every figure here is drawn from its calibration, the same as "
                               f"<b>{BASE}</b>'s (SHA-256 <code>{sha[:8]}…{sha[-4:]}</code>); "
                               f"tel3 adds the code of the second frame, 0x6B1 "
                               f"(<a href=\"#telemetry\">Telemetry</a>)."),
                "bytes_note": "" if exact else "; 0x6B1's code adds about 600 bytes a patch",
                "bytes_in_ecu": str(nums["summary"]["in_ecu"]["total"]),
                "commit": a.commit or "",
                "code_bytes": str(sum(v for k, v in nums["summary"]["in_ecu"]["bytes"].items()
                                      if k.startswith("code"))),
                "patch_bytes": str(sum(nums["summary"]["in_ecu"]["bytes"].get(k, 0) for k in
                                       ("code: pre-start patch", "code: running-engine patch"))),
                "written": str(sum(1 for r in rows if r[0] != "not written"))}
        for k, v in nums["summary"]["in_ecu"]["bytes"].items():
            flat["bytes:" + k] = str(v)
        for k, v in flat.items():
            page = page.replace(f"<!--num:{k}-->", v)
        missing = [m for m in ("<!--fig:", "<!--num:") if m in page]
        if missing:
            raise SystemExit(f"markers left in the page: {missing}")
        with open(os.path.join(a.out, "index.html"), "w") as f:
            f.write(page)
    print(json.dumps(nums["summary"], indent=1))


if __name__ == "__main__":
    main()
