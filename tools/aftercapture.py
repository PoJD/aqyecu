#!/usr/bin/env python3
"""Everything read after a captured session, in one run: the routine of
CLAUDE.md's *Sessions at the car* (the cloud's part), so it is not
written again in a scratchpad each time.

    python tools/aftercapture.py NN [NN ...]          read only: every step, one report
    python tools/aftercapture.py NN --write [...]     and the steps that write: the
                                                      summary, the cylinder figure,
                                                      changecheck's row, both figures
    python tools/aftercapture.py NN --only lamp frame lambda

`NN` is a fixture's number (`91` -> `test/fixtures/91_*_z1.txt`) or a
path. Each step is the project's own tool run in a process of its own (a
cloud container is killed for memory when one process reads much), its
output printed under a heading; nothing is computed here that a tool
does not print itself. The steps, in CLAUDE.md's order:

    register   is the capture registered: `FILTERED` in test_canlog.py,
               its row in test/fixtures/README.md, its count in
               test_coastscan.py (the overrun cuts summary.json holds for
               it, printed to be written in), summary.json itself, its
               logs in changecheck.py's `LOGS`. Says what is missing;
               with --write runs `fixturesummary.py --write` first. The
               README row and the test edits stay by hand: they are prose.
               A session with no VCDS log needs no `LOGS` line.
    faults     the fault memory files of the session's logs, as saved;
               on a capture with the ECU's second frame 0x6B1 (a recipe
               ending in -tel3, -tel4, -tel5, -tel6, -tel7 or -tel8) `ecuframe.py --faults` as well: the
               memory record by record through the capture, each with
               the ECU's own running time at its filings, and every
               reading VCDS saved beside the session's logs held to
               the fault page at its time (`--vcds`); **with no VCDS
               reading the memory, first and last, is the frame's
               alone** (the capture's first fault page and its end)
               (with VCDS_LABELS set to the reader's own copy of
               VCDS's label, `ecuframe.py` shows its words beside each
               field in the steps below; `vcdslabels.py`)
    lamp       the engine lamp and the other states on the bus
               (`canlog.py --states`)
    frame      on a capture with the ECU's own frame 0x6B0 (a recipe
               ending in -tel2): `ecuframe.py` -- what was caught, the
               figures by the ECU's own cylinders, minute by minute --
               and `--vcds` with the session's logs that hold a field
               of the frame (a log of 003 alone has none without the
               second frame, 0x6B1, which carries 003, 004, 055 and
               more), `--bus` (the
               camshaft's mark held to the ECU's cylinder counter, the
               pulls against the frame's retards); on a capture
               with 0x6B3 (a recipe ending in -tel7 or -tel8) `--probe` too: the
               front probe at every conversion, its frames and samples
    lambda     `ecuframe.py --lambda`: the lambda loop at every standing
               idle, update by update (0x6B0 only)
    probe      `probecyl.py --windows 5`: the mixture by cylinder from
               the front probe, each warm named stop of four minutes and
               its five-minute pieces, the two contrasts inside the pairs
               (0x6B0 only; the idle's bytes from the fuel factor's
               table, else 0x6B2); with --write its whole stops into
               docs/engine-health/probe-cylinders.csv
    wheel      `abtest.py --wheel`, on a capture with 0x6B4 (a recipe
               ending in -tel9): the crank wheel's two constants, which
               release 12's idle leans on, as the standing idles show
               them -- NOT RIGHT there: the idle to 0 (`ecutry.py`)
    cylinders  `cylscan.py --minutes`, and `--vcds` with each 014 log:
               the strokes named by the camshaft's mark. **On a capture
               with 0x6B0 it is a check, not the names**: the ECU names
               its cylinders itself (`frame`), and `--bus` holds the
               mark to it
    knock      `knockbus.py` (with `--vcds` and the 020 logs) and
               `--gears` -- the knocks by the spark map's row and gear;
               on a capture with 0x6B0 `ecuframe.py --knocks`, the same
               by cylinder; `knockscan.py --cells` on the 020 logs,
               `tipinscan.py`, and `closedflag.py` -- the closed
               throttle's flag while moving: its flips and chatter, and
               on a capture with 0x6B1 the spark each side of a flip; and
               `revmatch.py` -- every change of gear, the engine speed as
               the clutch came back against what the new gear wanted
               (*the owner*, 30/12/2026: how well he shifts, with every
               drive); and `liftscan.py` -- every release of the pedal,
               how hard the driveline's play is met (S33)
    converter  `catscan.py`, on a capture with the ECU's own frame (both
               probes are on it): readiness as each test closed, the
               rear probe against the front at an idle and at a part
               load, every idle of three minutes and more with the
               minute the converter goes out, and the ECU's own test
               trip by trip -- when it reported, the seconds in its
               window, the rear probe there (28/12/2026, P0422 behind
               `146`); its figures are `changecheck.py`'s `cat_...`
    range      `enginemap.py`, on a capture with the ECU's own frame: the
               whole range and not the warm stop alone, by engine speed
               and load -- the seconds in each cell, the ECU's roughness
               with the fuel cut (the crank wheel's pair) and under load
               (1 less 4, 3 less 2, a stroke's scatter), every misfire
               counted with the car moving and what the pedal, the fuel
               and the gear were doing, the lambda controller on the
               loop, the front probe at full throttle beside 032, the
               knock sensor's levels, the spark by the pedal (the reading
               of 22/12/2026 kept as a tool, 28/12), what the engine needs
               of fuel and the steps of 032's cells; five of its figures
               are `changecheck.py`'s `map_...`; **on a capture with 0x6B6's page
               12 (release 19 on) `teethscan.py` behind it**: a relative
               compression from the crank's teeth on the fuel cut,
               cylinder 1 against 4 and 3 against 2
    air        `lab/health.py due`, **with every tenth capture** (*the
               owner*, 30/12/2026): the air the engine drew in the last
               ten against the air learnt from it, at the idle, a light
               plate and an open one -- HOLDS within 2 %, or MOVED, told
               him with what it could be; `docs/engine-health/air-trend.csv`
               with --write. On any other capture one line; `numpy`, the
               lab's, or a line that it was left out
    share      `cylshare.py add` (--write only; `--event-en/-cs` given
               on the first capture after a change) and `render`
               and `trimtrend.py add` and `render`: the trim's four at
               the capture's warm standing idle, a row a drive (28/12/2026)
    change     `changecheck.py add` (--write only; `--until`, the
               events, `--date` for a session with no VCDS log to date
               it and a capture without the laptop's clock at its first
               frame (canfuel's `usbtin_capture.py` from 20/12/2026) --
               left out, said, with none), `check NN` with
               `--expect`/`--before`/`--record` as given (from plan.md
               Part 2, *After a change*), `score`, `render` (--write only)

**A session with no VCDS log** (plan.md, *The tools off VCDS's logs*;
`cyl2860`'s drive on): every step runs, and one that wants a log says
what it leaves out -- the frame held to no log, 014 by cylinder, 020 by
cell; the figures VCDS gave are the frames' (`changecheck.py`'s
`second_part`).

**The report's last line names every step that did not end with 0**, and
this ends with 1 where a tool broke off (on `130` one had, and nothing said
so); a tool that only says no -- a check that does not agree -- leaves it 0.

What it does not do: the reading, the currency pass, the commit -- and the
display's photographs (`displaylog.py`), which are not the capture's.
Standard library only.
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIXTURES = os.path.join(ROOT, "test", "fixtures")
VCDS = os.path.join(FIXTURES, "vcds")
STEPS = ("register", "faults", "lamp", "frame", "lambda", "probe", "wheel", "cylinders",
         "knock", "converter", "range", "air", "share", "change")
ECU_FRAME = ("t6B0", "t6B4")           # the second: a recipe ending in -tel9
#: The second frame, of a recipe ending in -tel3, -tel4, -tel5, -tel6, -tel7 or -tel8 (`ecuframe.py`, *The
#: second frame*): 003, 004, 055 ... and the fault memory.
ECU_FRAME2 = ("t6B1", "t6B6")
#: The front probe at every conversion, of a recipe ending in -tel7 or -tel8
#: (`ecuframe.py --probe`).
ECU_FRAME4 = ("t6B3", "t6B4")


def fixture(arg):
    """A fixture's path from its number or a path."""
    if os.path.exists(arg):
        return os.path.abspath(arg)
    hits = sorted(glob.glob(os.path.join(FIXTURES, f"{int(arg):02d}_*_z1.txt")))
    if len(hits) != 1:
        raise SystemExit(f"{arg}: {len(hits)} fixtures match")
    return hits[0]


def number(path):
    return os.path.basename(path).split("_", 1)[0]


def has_frame(path, frame=ECU_FRAME):
    """True when the capture carries 0x6B0 or 0x6B4 -- or `frame`, one
    identifier or several -- (read until the first one). **A whole line of
    it, eight bytes and the adapter's stamp**: a damaged one that only
    begins as the frame does is not the frame (the audit's X04.4)."""
    whole = re.compile("(?:" + "|".join((frame,) if isinstance(frame, str) else frame)
                       + r")8[0-9A-Fa-f]{16}(?:[0-9A-Fa-f]{4})?\s*\Z")
    with open(path, encoding="ascii", errors="replace") as f:
        return any(whole.match(line) for line in f)


def session_logs(nn):
    """The session's VCDS logs, by changecheck.py's `LOGS`."""
    sys.path.insert(0, HERE)
    import changecheck  # noqa: E402 -- only its table and logs_of()
    return changecheck.logs_of(nn), changecheck.LOGS.get(nn)


def groups(log):
    """The groups a log's name carries: `vcds-x-014-003-020.csv` -> 014 003 020."""
    return re.findall(r"-(\d{3})(?=[-.])", os.path.basename(log))


def frame_logs(logs, second=False):
    """The logs with a group the ECU's own frame carries a field of
    (`ecuframe.carried()`; `second`: the capture has 0x6B1 as well): a
    session that logs only what the frame lacks -- 003 alone, without
    the second frame -- has nothing to hold the frame to, and
    `ecuframe.py --vcds` would report that as a failure."""
    sys.path.insert(0, HERE)
    import ecuframe  # noqa: E402 -- only its table
    carried = ecuframe.carried(second)
    return [g for g in logs if carried & set(groups(g))]


#: The steps of this run that did not end with 0: [(title, exit, whether the
#: tool broke off -- a traceback -- or only said no)].
ENDED: list[tuple[str, int, bool]] = []


def run(title, args, out=sys.stdout):
    """One tool in a process of its own, under a heading."""
    print(f"\n=== {title}\n$ python " + " ".join(
        os.path.relpath(a, ROOT) if os.path.isabs(a) else a for a in args), file=out)
    out.flush()
    p = subprocess.run([sys.executable] + args, cwd=ROOT, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(p.stdout.rstrip(), file=out)
    if p.returncode:
        print(f"(exit {p.returncode})", file=out)
        ENDED.append((title, p.returncode, "Traceback (most recent call last)" in p.stdout))
    return p.returncode


def tool(name):
    return os.path.join(HERE, name)


# --- the steps ------------------------------------------------------------

def step_register(path, a, out):
    name = os.path.basename(path)
    nn = number(path)
    if a.write:
        run("fixturesummary --write", [tool("fixturesummary.py"), "--write"], out)
    print(f"\n=== register: {name}", file=out)
    with open(os.path.join(FIXTURES, "summary.json"), encoding="utf-8") as fh:
        facts = json.load(fh)["fixtures"].get(name)
    checks = [
        ("FILTERED in test_canlog.py", "test_canlog.py", f'"{name}"'),
        ("its count in test_coastscan.py", "test_coastscan.py", f'"{name}"'),
        ("its line in changecheck.py's LOGS", "changecheck.py", f'"{nn}": ('),
    ]
    for what, f, needle in checks:
        with open(tool(f), encoding="utf-8") as fh:
            ok = needle in fh.read()
        if not ok and f == "changecheck.py":
            print(f"  none     {what} -- wanted only when the session "
                  "logged VCDS; without, the capture's host clock dates it, "
                  "or --date", file=out)
            continue
        if not ok and f == "test_coastscan.py" and facts and not facts["facts"]["coast"]["cuts"]:
            # that table holds the captures with a cut alone (the audit's D02.2)
            print(f"  none     {what} -- no overrun cut in it, so none is wanted", file=out)
            continue
        print(f"  {'ok     ' if ok else 'MISSING'}  {what}", file=out)
    with open(os.path.join(FIXTURES, "README.md"), encoding="utf-8") as fh:
        ok = f"`{name}`" in fh.read()
    print(f"  {'ok     ' if ok else 'MISSING'}  its row in test/fixtures/README.md", file=out)
    if facts is None:
        print("  MISSING  summary.json (fixturesummary.py --write)", file=out)
    else:
        coast = facts["facts"]["coast"]
        ids = sorted(facts["facts"]["ids"])
        print(f"  ok       summary.json: {facts['facts']['frames']:,} frames, "
              f"identifiers {' '.join(ids)}; overrun cuts {coast['cuts']}"
              + (" (a count for test_coastscan.py's per-log table)" if coast["cuts"] else ""),
              file=out)


def step_faults(path, a, out):
    logs, _ = session_logs(number(path))
    files = sorted({f for log in logs
                    for f in glob.glob(log[:-4] + "-faults-*.txt")})
    print("\n=== the fault memory, as saved beside the logs", file=out)
    second = has_frame(path, ECU_FRAME2)
    if not files:
        print("  no fault file -- " + (
            "no VCDS reading: the memory, first and last, is the frame's "
            "(the capture's first fault page and its end, below)" if second
            else "and no second frame: the fault memory is not known"),
            file=out)
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as fh:
            body = " / ".join(x.strip() for x in fh if x.strip())
        print(f"  {os.path.basename(f)}: {body}", file=out)
    if second:
        # every reading VCDS saved held to the fault page at its time
        held = [log for log in logs if "-faults-" not in log]
        run("the fault memory by the ECU's second frame, through the capture"
            + (", and VCDS's readings against it" if held else ""),
            [tool("ecuframe.py"), "--faults", path]
            + (["--vcds"] + held if held else []), out)


def step_lamp(path, a, out):
    run("the lamp and the states on the bus", [tool("canlog.py"), "--states", path], out)


def step_frame(path, a, out):
    if not has_frame(path):
        print("\n=== frame: no 0x6B0 in this capture -- the names are the mark's "
              "(cylinders)", file=out)
        return
    run("the ECU's own frame", [tool("ecuframe.py"), path], out)
    run("the ECU's frame, minute by minute", [tool("ecuframe.py"), "--minutes", path], out)
    logs, _ = session_logs(number(path))
    logs = [g for g in logs if "-faults-" not in g]
    held = frame_logs(logs, has_frame(path, ECU_FRAME2))
    if held:
        run("the frame against the session's VCDS logs",
            [tool("ecuframe.py"), path, "--vcds"] + held, out)
    elif logs:
        print("\n=== frame: no VCDS log of this session holds a field of the "
              "frame (" + ", ".join(sorted({g for p in logs for g in groups(p)}))
              + " logged) -- nothing to set it against", file=out)
    else:
        print("\n=== frame: no VCDS log of this session -- the frame held to "
              "none (left out); its figures stand on their own", file=out)
    run("the camshaft's mark and knockbus's pulls against the frame",
        [tool("ecuframe.py"), "--bus", path], out)
    if has_frame(path, ECU_FRAME4):
        run("the front probe at every conversion, 0x6B3 or 0x6B4",
            [tool("ecuframe.py"), "--probe", path], out)


def step_lambda(path, a, out):
    if not has_frame(path):
        print("\n=== lambda: no 0x6B0 -- the loop is read on VCDS 001/033 "
              "(swingscan.py shape)", file=out)
        return
    run("the lambda loop, update by update",
        [tool("ecuframe.py"), "--lambda", "--pieces", "5", path], out)


def step_probe(path, a, out):
    if not has_frame(path):
        print("\n=== probe: no 0x6B0 -- the front probe by cylinder wants "
              "the ECU's frame", file=out)
        return
    run("the mixture by cylinder from the front probe",
        [tool("probecyl.py"), "--windows", "5", path]
        + (["--write"] if a.write else []), out)


def step_wheel(path, a, out):
    if not has_frame(path, ("t6B4",)):
        print("\n=== wheel: no 0x6B4 -- the crank wheel's constants want the "
              "spark it carries", file=out)
        return
    run("the crank wheel's two constants", [tool("abtest.py"), path, "--wheel"], out)


def step_cylinders(path, a, out):
    if has_frame(path):
        print("\n=== cylinders: this capture names its cylinders by the ECU's "
              "own frame (above); the mark below is a check on it", file=out)
    run("every stroke by the camshaft's mark", [tool("cylscan.py"), "--minutes", path], out)
    logs, _ = session_logs(number(path))
    k014 = [g for g in logs if "014" in groups(g)]
    for log in k014:
        run(f"014 by cylinder: {os.path.basename(log)}",
            [tool("cylscan.py"), "--vcds", log, path], out)
    if not k014:
        print("\n=== 014 by cylinder: left out, no 014 log"
              + (" -- the ECU's own misfires by cylinder are the frame's "
                 "(above)" if has_frame(path) else ""), file=out)


def step_knock(path, a, out):
    logs, _ = session_logs(number(path))
    k020 = [g for g in logs if "020" in groups(g)]
    run("the knock control from the bus",
        [tool("knockbus.py"), path] + (["--vcds"] + k020 if k020 else []), out)
    run("the knocks by the spark map's row and gear, from the bus",
        [tool("knockbus.py"), "--gears", path], out)
    if has_frame(path):
        run("the knocks by cylinder, engine speed, load and gear, from the frame",
            [tool("ecuframe.py"), "--knocks", path], out)
    if k020:
        run("020 by cell", [tool("knockscan.py"), "--cells"] + k020, out)
    else:
        print("\n=== 020 by cell: left out, no 020 log"
              + (" -- the knocks by cell are the frame's (--knocks, above)"
                 if has_frame(path) else ""), file=out)
    run("the reopenings after a lift", [tool("tipinscan.py"), path], out)
    run("the closed throttle's flag while moving", [tool("closedflag.py"), path], out)
    run("the shifts: the engine speed as the clutch came back", [tool("revmatch.py"), path], out)
    run("the releases of the pedal: how hard the play is met", [tool("liftscan.py"), path], out)


def step_converter(path, a, out):
    if not has_frame(path):
        print("\n=== converter: no 0x6B0 -- the two probes are read off the "
              "ECU's own frame", file=out)
        return
    run("the converter: the rear probe against the front, and the ECU's own test",
        [tool("catscan.py"), path], out)


def step_range(path, a, out):
    if not has_frame(path):
        print("\n=== range: no 0x6B0 -- the whole range is read off the ECU's "
              "own frame", file=out)
        return
    run("the whole range, by engine speed and load", [tool("enginemap.py"), "--counts", path],
        out)
    if has_teeth(path):                  # 0x6B6's page 12, release 19 on
        run("the crank's teeth on the overrun's fuel cut, 3 against 2 and 1 against 4",
            [tool("teethscan.py"), path], out)


def step_air(path, a, out):
    """Every tenth capture: the engine's air against the air learnt from it."""
    if not has_frame(path, "t6B4"):
        print("\n=== air: no 0x6B4 -- the learnt air is read on the captures with the ECU's raw values", file=out)
        return
    if importlib.util.find_spec("numpy") is None:
        print("\n=== air: lab/health.py wants numpy (`python3 -m pip install numpy`), which this machine has not"
              " -- LEFT OUT, to be run in the cloud", file=out)
        return
    run("the engine's air against the air learnt from it, every tenth capture",
        [os.path.join(ROOT, "lab", "health.py"), "due", number(path)] + (["--write"] if a.write else []), out)


def has_teeth(path):
    """Whether the capture holds 0x6B6's page 12 (an image from release 19 on)."""
    with open(path, errors="replace") as f:
        return any(line.startswith("t6B68C") for line in f)


def step_share(path, a, out):
    if a.write:
        ev = []
        if a.event_en:
            ev = ["--event-en", a.event_en, "--event-cs", a.event_cs or a.event_en]
        run("the cylinder figure: add", [tool("cylshare.py"), "add", path] + ev, out)
        run("the cylinder figure: render", [tool("cylshare.py"), "render"], out)
        run("the trim's four, drive to drive: add", [tool("trimtrend.py"), "add", path], out)
        run("the trim's four, drive to drive: render", [tool("trimtrend.py"), "render"], out)
    else:
        print("\n=== share: cylshare.py and trimtrend.py add/render want --write", file=out)


def step_change(path, a, out):
    nn = number(path)
    logs, _ = session_logs(nn)
    import canlog
    if a.write and not logs and not a.date and canlog.host_clock(path) is None:
        print("\n=== changecheck: add left out -- no VCDS log dates the "
              "session: give --date YYYY-MM-DD", file=out)
    elif a.write:
        add = [tool("changecheck.py"), "add", path]
        if a.until is not None:
            add += ["--until", str(a.until)]
        if a.date:
            add += ["--date", a.date]
        if a.event_en:
            add += ["--event-en", a.event_en, "--event-cs", a.event_cs or a.event_en]
        run("changecheck: add", add, out)
    check = [tool("changecheck.py"), "check", nn]
    if a.expect:
        check += ["--expect"] + a.expect
    if a.before:
        check += ["--before", a.before]
    if a.record and a.write:
        check += ["--record", a.record]
    run("changecheck: the capture against every one since 24/9", check, out)
    run("changecheck: the score by hypothesis", [tool("changecheck.py"), "score"], out)
    if a.write:
        run("changecheck: render", [tool("changecheck.py"), "render"], out)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Everything read after a captured session, in one run "
                    "(CLAUDE.md, *Sessions at the car*).")
    ap.add_argument("captures", nargs="+", metavar="NN",
                    help="fixture numbers (91) or paths")
    ap.add_argument("--only", nargs="+", choices=STEPS, default=list(STEPS),
                    help="these steps alone")
    ap.add_argument("--write", action="store_true",
                    help="run the steps that write too: fixturesummary --write, "
                         "probecyl --write, cylshare add/render, changecheck "
                         "add/render, --record")
    ap.add_argument("--event-en", help="the change before this capture, English")
    ap.add_argument("--event-cs", help="the same, in Czech")
    ap.add_argument("--until", type=float, metavar="S",
                    help="changecheck add: read the capture only to this second")
    ap.add_argument("--date", metavar="YYYY-MM-DD",
                    help="changecheck add: the session's day, when no VCDS log "
                         "of it has a header to take it from and the capture "
                         "has no host clock line")
    ap.add_argument("--expect", nargs="+", metavar="KEY",
                    help="changecheck check: plan.md Part 2's prediction")
    ap.add_argument("--before", metavar="CAPS",
                    help="changecheck check: the captures the shift is read against")
    ap.add_argument("--record", metavar="CHANGE",
                    help="changecheck check: keep the outcome (with --write)")
    ap.add_argument("--out", metavar="FILE",
                    help="the report to this file as well as the screen")
    a = ap.parse_args(argv)
    os.environ.setdefault("CANFUEL", os.path.join(ROOT, "..", "canfuel"))
    out = sys.stdout
    if a.out:
        out = _Tee(a.out)
    broke = False
    for arg in a.captures:
        path = fixture(arg)
        print(f"##### {os.path.basename(path)}", file=out)
        del ENDED[:]
        for s in STEPS:
            if s in a.only:
                globals()["step_" + s](path, a, out)
        print(f"\n=== the steps of {os.path.basename(path)} that did not end with 0: "
              + ("; ".join(f"{t} ({'BROKE OFF' if b else 'exit'} {c})" for t, c, b in ENDED)
                 or "none"), file=out)
        broke |= any(b for _, _, b in ENDED)
    return int(broke)


class _Tee:
    """Writes to the screen and a file."""

    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8")

    def write(self, s):
        sys.stdout.write(s)
        self.f.write(s)

    def flush(self):
        sys.stdout.flush()
        self.f.flush()


if __name__ == "__main__":
    sys.exit(main())
