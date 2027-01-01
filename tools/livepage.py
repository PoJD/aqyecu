#!/usr/bin/env python3
"""A live page of a capture being written: gauges at the car, in a browser.

    python tools/livepage.py CAPTURE [--port 8765] [--lang cs] [--no-open]

Reads the capture `usbtin_capture.py` is writing -- read only, the adapter
is never touched, so the recording keeps its priority -- and serves a page
on http://127.0.0.1:PORT/ that asks for the state ten times a second:

- engine speed, road speed, coolant, oil and the intake air as gauges;
- by cylinder, the ECU's own names (0x6B0): the roughness (202), the
  misfires counted in the last minute, the knock retard now and its rises
  in the last minute -- **a rise is not a knock** (the audit's A034.1): a
  stored retard put back on entering a region rises too, so the drive's
  line tells them apart by `ecuframe.knocks()`'s rule a frame at a time
  (`Knocks`: knocks, put back, pending for the second the rule waits);
- the lambda controller and the two probes, 032, the air, plate and spark
  (0x6B1), the idle's four bytes and whose they are (0x6B2) -- **with
  the age of the status they came in, and in red once it is lost**, each
  byte's track ending where the trim's does -- at its reach from the
  image's own or at 124 or 140, whichever comes first, amber with no step
  left that way --, and the window's step struck out with the limit that
  holds it where the ECU cannot make it (the audit's A022.3): the
  engine running for more than `ecuframe.STATUS_LOST_S` with no whole
  status heard (the audit's A017.2: the four shown are then the last
  ones said, not the ones in use);
- at a standstill with the engine running, the stop's own layout: its
  length against the warm stop's 25 minutes and the intake air against
  the stop's start; while driving, the load, the spark and the retard;
- **whether the idle's air is learnt** (*the owner*, 24/12/2026), in the
  standing view under IdleHealth: LEARNT or LEARNING by `idleair.py`'s
  rule, the idle regulator now (055.2) against its band of 0.20 g/s, the
  learnt value (055.3) and the ECU's steps of 0.28 g/s still to come, or
  why the idle is not being read (the A/C on, the first 20 s, the coolant
  under 85.5 degC); "not judged yet" until an idle of the capture has said;
- **while the ECU changes between two settings of the idle by itself**
  (`ecutry.py --try`; *the owner*, 26/12/2026, in the place of each
  cylinder's spark), IdleHealth block by block, A's line and B's, and each
  one's mean; the verdict is `abtest.py`'s. **At any other stop the last
  five minutes in a table there** (his word the same evening): IdleHealth,
  the falls of more than 8 rpm, the misfires, each cylinder's roughness;
- **driving with a tuning over CAN standing in the ECU (`...-tel9`), a view
  of its own** (*the owner*, 23/12/2026; on the image's own the driving view,
  27/12/2026, and this one by its button): the spark now and the step in it,
  each row's step on a line over the engine speed with the engine's own
  place moving on it; and by cylinder the fuel factor the injection took,
  the step in it, the three cells it comes from -- the ones at work lit --
  and whether the driving is where `tunestep.py` reads the fuel. In red
  where the ECU's guard fell or the record does not read;
- **the compression, a view of its own by its button** (*the owner*,
  30/12/2026; release 19 on, 0x6B6's page 12): whether the ECU is reading
  now -- the overrun's fuel cut standing at 1,280 to 2,559 rpm --, and for
  cylinder 1 against 4 and 3 against 2 what `teethscan.py` has of the
  drive so far: the figure with its error, each cylinder's segments of
  the 300 a verdict wants, and the verdict in its words;
- **an alert when the crank wheel's band 1 becomes learnt** (misfires
  counted from then), and **a popup when the fault page (0x6B1 page 5)
  shows a record that was not there at the page's first reading**, its
  code in words (`faultwords.py`);
- **in the header, whether the drive's first stand may begin** (*the
  owner*, 28/12/2026; `standready.py`'s rule, frame by frame): the oil at
  90 C, band 1 learnt, the converter's test reported -- the ECU's own bit
  for it, and until then the seconds the engine has had in the test's
  window --, each green or amber, the word WAIT or GO, and a green bar for
  five minutes when it turns to GO. Beside Learn and no digit of it: the
  converter does not carry it;
- **beside it, while any is left, which of the ECU's own tests have not run
  since the last write or clearing** (readiness, VCDS 100.1; `readiness.py`;
  `docs/proposals.md`'s F10 and F23, 28/12/2026): "tests 3/5", the ones left
  by name, amber; nothing once all five have run;
- **while the engine's fault memory holds a record, a tile of it in the
  temperatures' place**, in every view (*the owner*, 27/12/2026): the
  code, its words, the record's line and **the ECU's own freeze frame of
  it** -- the engine speed, the load, the coolant, the lambda controller,
  the adaptation and the road speed as they stood when it was filed (an
  image from release 14 on, 0x6B6's fault page; `ecuframe.freeze_figures`);
  with more than one record each for five seconds in turn; the
  temperatures are back when the memory is empty;
- **the adapter's damage through the whole capture** (`framecheck.py`'s
  rules, batch by batch): its counts in the header, a red banner at the
  first damaged line; one with the engine stopped or just started, or with
  a silence right after it, is the key's and the starter's, counted apart and raising nothing;
  a tester's session (VCDS: 0x200, the unit's answer, their channel) is the bus's;
- **a message panel at the top**: the text of a file (`--message`), so
  that whoever runs the session can ask the driver for something while
  the page fills the screen, a sound at each new text; **one that begins
  "V PÁSMU" or "MIMO: why," (IN THE BAND, OUTSIDE:) is on the driving
  view's middle as well, the panel and the badge green while the range asked
  for is held** (*the owner*, 27/12/2026);
  **a message counts by itself** (*the owner*, 25/12/2026: the page of the
  night of the orders kept): `{stop 25}` in its text is the minutes and
  seconds left of the standing stop until it is 25 minutes long, `{left 5}`
  five minutes from the message's own time, `{pulls 8}` the full-throttle
  pulls made since it, of eight, `{touches 5}` the touches of the
  accelerator in the running stop, of five -- off the capture, nothing
  typed again;
- **an order of two settings as it runs** (`m59try.py`): IdleHealth block
  by block, and under it `abtest.py`'s own reading of the capture every
  `ORDER_S` seconds -- the steps, IdleHealth and the falls of A and B, B
  less A with its 95 %, and its last line --, in the place of the spark's
  and the consumption's tiles, which stays five minutes behind the order's
  end;
- **the session's goals in sight**: with `--intake-goal`, the intake air
  against the drive's goal (the stop before's start plus the margin),
  green once it is reached; the stop against its 25 minutes;
- **every figure lives**: IdleHealth and the cylinders' shares are stepped
  frame by frame as the converter's MFD has them; with `--table`, once a
  minute, `minutetable.py --once` in a process of its own beside them.

The browser is opened once the engine first turns (0x280 above 300 rpm),
or at once when it already does. The figures are the frames' own as the
tools decode them (`m59tel`, `replay`'s rules for 0x1A0, 0x288, 0x420);
the minute's windows go by the laptop's clock as the frames arrive.
"""

from __future__ import annotations

import argparse
import bisect
import collections
import json
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))
import busframes  # noqa: E402
import canlog  # noqa: E402
import closedflag  # noqa: E402
import ecuframe  # noqa: E402
import faultwords  # noqa: E402
import framecheck  # noqa: E402
import idleair  # noqa: E402
import idledips  # noqa: E402
import m59bus  # noqa: E402
import m59img  # noqa: E402
import m59tel  # noqa: E402
import m59try  # noqa: E402
import m59tune  # noqa: E402
import readiness  # noqa: E402
import replay  # noqa: E402
import standready  # noqa: E402
import teethscan  # noqa: E402
import tunestep  # noqa: E402

CYLS = (1, 2, 3, 4)
try:
    # the -tel6 releases by the number 0x6B2 carries (ecu/tel_releases.json)
    with open(os.path.join(HERE, "..", "ecu", "tel_releases.json"), encoding="utf-8") as _fh:
        RELEASES = json.load(_fh)
except (OSError, ValueError):
    RELEASES = {}
try:
    # each recipe's idle bytes: the image's own four the trim moves from
    with open(os.path.join(HERE, "..", "ecu", "cyl_recipes.json"), encoding="utf-8") as _fh:
        CYL_RECIPES = json.load(_fh)
except (OSError, ValueError):
    CYL_RECIPES = {}
try:
    # a spark recipe on one of those holds its `from`'s maps
    with open(os.path.join(HERE, "..", "ecu", "spark_recipes.json"), encoding="utf-8") as _fh:
        SPARK_RECIPES = json.load(_fh)
except (OSError, ValueError):
    SPARK_RECIPES = {}
try:
    # and so does one with the frames made anew and the tuning (`...-tel9`)
    with open(os.path.join(HERE, "..", "ecu", "tune_recipes.json"), encoding="utf-8") as _fh:
        TUNE_RECIPES = json.load(_fh)
except (OSError, ValueError):
    TUNE_RECIPES = {}


class TrimWindow:
    """The trim's window as the ECU sums it, rebuilt from 0x6B0: each
    evaluation's roughness (`ecuframe.evaluations()`' rule -- 1 and 3 on
    page 0 at a new batch, 4 and 2 on page 1 fresh behind it), held to
    `cylfuel.TRIM_CLIP` units either way, summed while the trim's
    conditions hold, the first `m59tel.TRIM_SETTLE` after they hold again
    left out; a window ends when the ECU's own count of its evaluations
    (page 0's batch, a frame lost or not) reaches the rule's window, and a
    step seen on 0x6B2 begins one. **An evaluation is in the window or out
    of it with all its four cylinders** (the audit's E03.1: 4 and 2 come a
    page behind 1 and 3, and stood on the wrong side of both ends): its
    first frame says which, its last closes the window, or the next
    evaluation where the last was lost. The means are of the evaluations
    caught; the window's start is the ECU's own, known only at a step, and
    a new session begins one (`begin()`, E03.2).
    **The window and the dead band are the release's** (`of()`,
    `m59tel.trim_rule`): 256 evaluations and 0.3 of a unit to release 12,
    64 and 0.5 from release 13."""
    N, CLIP, DEAD, SETTLE = 256, 8.0, 0.3, m59tel.TRIM_SETTLE
    REACH = m59tel.TRIM_REACH

    def of(self, release):
        """The rule of the image whose release 0x6B2 says."""
        rule = m59tel.trim_rule(release)
        if rule.window != self.N:
            self._clear()
        self.N, self.REACH = rule.window, rule.reach
        self.DEAD = round(rule.dead / m59tel.TARGET_UNIT, 2)

    def __init__(self):
        self.batch = self.t0 = None
        self.open = False                # the evaluation under way is one of the window's
        self.taken = set()               # its cylinders taken
        self.settle = self.SETTLE
        self.since = "start"
        self.last = None                 # the last full window's means
        self._clear()

    def _clear(self):
        self.acc = {c: 0.0 for c in CYLS}
        self.cnt = {c: 0 for c in CYLS}
        self.made = 0          # evaluations the ECU made in the window, by its count

    def begin(self, why):
        """The window anew with nothing carried over: another session, an
        order of two settings, or the four not said for a while."""
        self.last = None
        self.batch = self.t0 = None
        self.open, self.settle, self.since = False, self.SETTLE, why
        self._clear()

    def reset(self, why):
        if self.made >= self.N // 4:
            self.last = self._means()
        self._clear()
        self.open, self.since = False, why

    def _means(self):
        return {c: self.acc[c] / self.cnt[c] if self.cnt[c] else None for c in CYLS}

    def _add(self, c, raw):
        v = m59tel.scaled(f"rough{c}", raw)
        self.acc[c] += max(-self.CLIP, min(self.CLIP, v))
        self.cnt[c] += 1

    def _turn(self, batch, now, holds):
        """The evaluation a frame is of, by the ECU's own count of them, a
        frame lost or not (ecuframe.evaluations()' `made`): whether it is
        the window's is said once, by its first frame."""
        fresh = self.t0 is not None and now - self.t0 < ecuframe.GAP_S
        step = (batch - self.batch) % ecuframe.BATCHES if fresh else 1
        self.batch, self.t0 = batch, now
        if step:
            if self.made >= self.N:      # the last one's other half was lost
                self.reset("window")
            self.taken, self.open = set(), False
        if not holds:
            self.settle = self.SETTLE
        elif step:
            left = self.settle - step
            self.settle = max(0, left)
            if left < 0:
                self.made += min(step, -left)
                self.open = True

    def _take(self, c, raw):
        if self.open and c not in self.taken:
            self.taken.add(c)
            self._add(c, raw)
            if self.made >= self.N and len(self.taken) == len(CYLS):
                self.reset("window")

    def frame(self, page, f, now, holds):
        """A page of 0x6B0: 1 and 3 on page 0 with the count, 4 and 2 on
        page 1 fresh behind it."""
        if page == 0 and f.get("batch") is not None:
            self._turn(f["batch"], now, holds)
            self._take(1, f["rough1"]); self._take(3, f["rough3"])
        elif page == 1 and self.t0 is not None and now - self.t0 < ecuframe.FRESH_S:
            self._take(4, f["rough4"]); self._take(2, f["rough2"])

    def one(self, c, batch, rough, now, holds):
        """A frame of 0x6B5 (a `...-tel9` image): cylinder `c`'s roughness
        and the count of its evaluation, a cylinder a pass."""
        self._turn(batch, now, holds)
        self._take(c, rough)

    def state(self, target=None):
        """The window so far; `hi`, `lo` and `gap` as the ECU's rule reads
        them, each cylinder less its `target` (`own_target()`, release 7
        and 8), `means` as they are."""
        m = self._means()
        have = [c for c in CYLS if m[c] is not None]
        less = {c: m[c] - (target or {}).get(c, 0.0) for c in have}
        hi = max(have, key=less.get) if len(have) == 4 else None
        lo = min(have, key=less.get) if len(have) == 4 else None
        return {"n": self.made, "seen": min(self.cnt.values()), "of": self.N, "dead": self.DEAD,
                "means": [None if m[c] is None else round(m[c], 2) for c in CYLS],
                "gap": None if hi is None else round(less[hi] - less[lo], 2),
                "hi": hi, "lo": lo, "since": self.since, "settle": self.settle,
                "last": None if self.last is None else
                [None if self.last[c] is None else round(self.last[c], 2) for c in CYLS]}


SERVER_ID = int(time.time())
# standready.verdict()'s names of what a first stand waits for, as the page's
STAND_KEYS = {"the oil": "oil", "band 1": "band1", "the converter's test": "test"}


def _page_mtime():
    try:
        return int(os.path.getmtime(os.path.join(HERE, "livepage.html")))
    except OSError:
        return 0


def with_maps(recipe):
    """The recipe whose maps for each cylinder a recipe holds: itself, or
    the one a spark recipe or a `...-tel9` one (`tune_recipes.json`)
    stands on."""
    for _ in range(len(SPARK_RECIPES) + len(TUNE_RECIPES)):
        if recipe not in SPARK_RECIPES and recipe not in TUNE_RECIPES:
            break
        recipe = (SPARK_RECIPES.get(recipe) or TUNE_RECIPES[recipe]).get("from")
    return recipe


def own_target(recipe):
    """{cylinder: the trim's target, units of roughness} of a recipe, a
    spark recipe's from the one it stands on, a `...-tel9` one's its own
    where it names one (release 15 on) and else that of the recipe it
    stands on; {} for one without."""
    for _ in range(len(SPARK_RECIPES) + len(TUNE_RECIPES) + 1):
        own = (TUNE_RECIPES.get(recipe or "") or {}).get("target")
        if own is not None:
            return {int(c): u for c, u in own.items()}
        if recipe not in SPARK_RECIPES and recipe not in TUNE_RECIPES:
            break
        recipe = (SPARK_RECIPES.get(recipe) or TUNE_RECIPES[recipe]).get("from")
    return {int(c): u for c, u in
            (CYL_RECIPES.get(recipe or "", {}).get("target") or {}).items()}


def own_four(recipe):
    """The image's own idle bytes by cylinder 1, 2, 3, 4 (each map's idle
    cell), or None for a recipe without its maps here. A spark recipe
    (release 7, the released-pedal table moved on release 6) holds the
    maps of the recipe it stands on."""
    stands = with_maps(recipe)
    maps = CYL_RECIPES.get(stands or "", {}).get("maps")
    if not maps:
        return None
    own = {c: maps[str(c)][0][0] for c in CYLS}
    moved = {}                    # a -tel9 recipe's own (release 11), its `from`'s where it has none
    for _ in range(len(TUNE_RECIPES)):
        if recipe not in TUNE_RECIPES:
            break
        for c, cells in TUNE_RECIPES[recipe].get("maps", {}).get("fuel", {}).items():
            if "idle" in cells:       # one that moves the cylinder's map elsewhere alone leaves it (release 21's 4)
                moved.setdefault(c, cells["idle"][1])
        recipe = TUNE_RECIPES[recipe].get("from")
    return [moved.get(str(c), own[c]) for c in CYLS]


def trim_room(four, own, reach):
    """[(the lowest, the highest byte the trim may put a cylinder on, the
    steps still free down, up)] of the four in use, by both of the ECU's
    limits (`m59tel.trim_near`; the audit's A022.3): `reach` steps of the
    image's own byte and `FUEL_LOW` to `FUEL_HIGH`, whichever comes first
    -- release 13's cylinder 3, built on 137, ends at 140, three steps up
    and not six."""
    out = []
    for b, o in zip(four, own):
        lo, hi = max(o - reach, m59tel.FUEL_LOW), min(o + reach, m59tel.FUEL_HIGH)
        out.append((lo, hi, max(0, b - lo), max(0, hi - b)))
    return out


def trim_held(window, room):
    """The limit that keeps the ECU from the step the window is heading
    for, or None -- no step due, or one that can be made: dict(cyl, at --
    "max" for the roughest, which would gain, on its highest byte, "min"
    for the smoothest, which would give, on its lowest --, limit). The rule
    makes no smaller move between another two (`m59tel.trim_steps`): with
    one of its pair at a limit nothing moves."""
    if not window or window.get("gap") is None or window["gap"] < window["dead"]:
        return None
    hi, lo = window["hi"], window["lo"]
    if not room[hi - 1][3]:
        return {"cyl": hi, "at": "max", "limit": room[hi - 1][1]}
    if not room[lo - 1][2]:
        return {"cyl": lo, "at": "min", "limit": room[lo - 1][0]}
    return None


WINDOW_S = 60.0           # the minute the misfires and knocks are counted over
STANDSTILL_KMH = 0.1      # 0x1A0's speed at rest (livewatch.py's STANDSTILL_MMH)
RUNNING_RPM = 300.0       # the engine turns (livewatch.py's rule)
STOP_MIN = 25.0           # the warm stop
TABLE_S = 60.0            # minutetable.py --once, how often
ORDER_S = 45.0            # abtest.py --json, how often while an order of two settings runs
ORDER_KEEP_S = 300.0      # and how long its last reading stays behind the order's end
PULL_THROTTLE = closedflag.tipinscan.PULL_THROTTLE    # a pull: 0x280's throttle byte here
PULL_S = 2.3              # or over, this long on end (tipinscan.HOLD_S)
#: What a message may ask the page to count by itself (`State.said()`).
TOUCH_RPM = (1400.0, 1100.0)     # a touch of the accelerator at a stand: over the first, counted
#                                 again once the speed was back under the second
TOKEN = re.compile(r"\{(stop|left|pulls|touches)(?: (\d+(?:\.\d+)?))?\}")
POLL_S = 0.05             # the capture read again


# the tuning's record goes round in 0.32 s, but with the engine stopped the
# adapter can miss the same pages for seconds on end: up to 13.1 s between two
# whole records on a live bus (first capture of release 14, 27/12/2026; 9.1 s
# on `140`). Longer unread than that is lost
TUNE_LOST_S = 30.0
# with the engine running every page comes: unread this long there, counted
# from the engine's start at the earliest, and the setting and the steps are
# the last known, not now's (the audit's A025.2). What has run out either way
# stays lost until it is heard anew: the engine's stop, with its longer limit,
# and its start, which the running limit is counted from, bring nothing back
# (the audit's A026.1)
TUNE_RUN_S = 5.0
# a record's code and its entry are three pages apart, 0.72 s; the entry of
# the round after comes 3.2 s after a code (the audit's A025.1)
PAIR_S = 1.5
START_S = 15.0   # a damaged line until this long after the engine runs is the start's
KEYOFF_S = 3.0   # one with a silence this soon after it is the key's, going off
SILENCE_S = 1.0  # a gap between two frames that is the bus stopped


FIELD_S = 5.0    # a figure this long unheard is no longer now's: the page shows none


class Cells(dict):
    """The latest of each field of a frame, and when it was heard: one not
    heard for `FIELD_S` leaves (the audit's X04.2), but for `KEEP`'s, which
    say themselves how old they are (`State.law()`)."""
    KEEP = ("trial_",)

    def __init__(self):
        super().__init__()
        self.at = {}

    def take(self, fields, now):
        self.update(fields)
        self.at.update(dict.fromkeys(fields, now))

    def age(self, now):
        for k in [k for k, t in self.at.items() if now - t > FIELD_S and not k.startswith(self.KEEP)]:
            del self.at[k]
            self.pop(k, None)


class Grade:
    """IdleHealth as the display carries it, stepped frame by frame: the
    converter's own walk (`idledips.IdleTrack`, its 7.5), from the engine's
    start. `minute` is the mean step x 50 over the last minute of the settled
    idle; both None before there is one."""

    def __init__(self):
        self.track = idledips.IdleTrack(keep=True)

    def feed(self, t, rpm_q4, throttle, speed_mmh, target):
        self.track.frame(round(t * 1000.0), rpm_q4, throttle, speed_mmh, target)

    def index(self):
        return None if self.track.shown == idledips.UNKNOWN else self.track.shown

    def minute(self):
        if not self.track.steps:
            return None
        rpm, _ = self.track.mean(self.track.steps[-1][0] - WINDOW_S * 1000.0)
        return round(rpm * 50.0)


class Trial:
    """An order of two settings of the idle (`m59try.py`) as it runs: the
    IdleHealth of every block, A's and B's, the first seconds of each left
    out as `abtest.py` leaves them. None unless one runs."""
    DROP_S = 5.0
    LEAST = 50                          # fewer steps in a block are no figure yet

    def __init__(self):
        self.blocks = []                # [its number, setting, from, to], the page's seconds

    def page(self, t, s):
        """`s`: `m59try.read()`'s of a page 9."""
        if not s["runs"]:
            self.blocks = []
            return
        n = s["block"]
        if self.blocks and n < self.blocks[-1][0]:
            self.blocks = []
        if self.blocks and self.blocks[-1][0] == n:
            self.blocks[-1][3] = t
        else:
            self.blocks.append([n, s["setting"], t, t])

    def read(self, track):
        """{names: the two settings in words or None, blocks: [(number,
        1 for B, IdleHealth or None)], means: [A's, B's]}."""
        if not self.blocks:
            return None
        names, rows, sums = [None, None], [], [[0.0, 0], [0.0, 0]]
        for n, setting, t0, t1 in self.blocks:
            b = m59try.turn(n)
            names[b] = m59try.words(setting)
            rpm, steps = track.mean((t0 + self.DROP_S) * 1000.0, t1 * 1000.0)
            sums[b][0] += rpm * steps
            sums[b][1] += steps
            rows.append((n, b, round(rpm * 50.0, 1) if steps >= self.LEAST else None))
        return {"names": names, "blocks": rows,
                "means": [round(a / k * 50.0, 1) if k >= self.LEAST else None for a, k in sums]}


class Minutes:
    """The standing idle minute by minute, for the table that stands where an
    order's course does while none runs: IdleHealth, the falls of more than
    FALL rpm from one speed to the next, the ECU's misfires and each
    cylinder's mean roughness; the first row the minute that runs."""
    MINUTE_S, KEPT, FALL = 60.0, 5, 8 * 4           # the speed in quarters of a rpm

    def __init__(self):
        self.rows, self.now, self.last = [], None, None

    def _new(self, n, t):
        return {"n": n, "from": t, "falls": 0, "misf": 0, "rough": [[0.0, 0] for _ in CYLS]}

    def stop(self, t, standing, track):
        if not standing:
            self.now = self.last = None
        elif self.now is None:
            self.rows, self.now = [], self._new(1, t)
        elif t - self.now["from"] >= self.MINUTE_S:
            self.rows = [self._row(self.now, t, track)] + self.rows[:self.KEPT - 2]
            self.now = self._new(self.now["n"] + 1, t)

    def speed(self, quarters):
        if self.now is not None:
            if self.last is not None and quarters - self.last < -self.FALL:
                self.now["falls"] += 1
            self.last = quarters

    def misfires(self, n):
        if self.now is not None:
            self.now["misf"] += n

    def rough(self, c, value):
        if self.now is not None:
            q = self.now["rough"][c - 1]
            q[0] += value
            q[1] += 1

    def _row(self, m, t, track):
        rpm, steps = track.mean(m["from"] * 1000.0, t * 1000.0)
        return {"n": m["n"], "ih": round(rpm * 50.0) if steps else None, "falls": m["falls"],
                "misf": m["misf"], "rough": [round(a / k, 1) if k else None for a, k in m["rough"]]}

    def read(self, t, track):
        """The rows, the running minute's first; None driving."""
        return None if self.now is None else [self._row(self.now, t, track)] + self.rows



class Knocks:
    """`ecuframe.knocks()`'s rule a frame at a time (the audit's A034.1): a
    rise of a cylinder's retard is a knock or a stored value put back, and
    which is known only once the retard has changed again or a second has
    gone -- until then it is pending.

    counts[c] = [knocks, put back, pending, unjudged]: unjudged where no
    load had been heard in the second before the rise, so the gate
    (`ecuframe.KNOCK_LOAD`) could not be asked; such a rise is in neither of
    the first two."""

    STALE_S = 1.0

    def __init__(self):
        self.last = {}                                  # cylinder: (t, degCA) of the newest sample
        self.loads = collections.deque()                # (t, A6), the last second
        self.wait = {}                                  # cylinder: [t, degCA after the rise, provisional kind]
        self.settled = {c: [0, 0, 0] for c in CYLS}     # knocks, put back, unjudged
        self.minute = []                                # (t, cylinder) of every settled knock, by its time (A035.8)

    def load(self, t, value):
        self.loads.append((t, value))
        while self.loads and self.loads[0][0] < t - self.STALE_S:
            self.loads.popleft()

    def _settle(self, c, kind, t):
        self.wait.pop(c, None)
        if kind == "knock":
            bisect.insort(self.minute, (t, c))          # by the rise's own time: two cylinders can settle
        self.settled[c][("knock", "put back", "unjudged").index(kind)] += 1

    def retard(self, c, t, raw):
        v = m59tel.scaled(f"retard{c}", raw)
        was = self.last.get(c)
        self.last[c] = (t, v)
        if was is None or v == was[1]:
            return
        w = self.wait.get(c)
        if w:                                           # the first change behind a rise decides it
            back = t - w[0] < ecuframe.PUT_BACK_S and v == w[1] - ecuframe.RETARD_STEP
            self._settle(c, "put back" if back and w[2] == "knock" else w[2], w[0])
        rise = v - was[1]
        if rise <= 0:
            return
        sizes = ecuframe.KNOCK_STEPS
        if t - was[0] >= ecuframe.KNOCK_GAP_S:
            sizes += tuple(2 * step for step in ecuframe.KNOCK_STEPS)
        heard = [x for at, x in self.loads if t - ecuframe.KNOCK_ON_S <= at <= t]
        if was[1]:
            kind = "knock" if rise <= max(ecuframe.KNOCK_STEPS) else "put back"
        elif rise not in sizes or not all(x >= ecuframe.KNOCK_LOAD for x in heard):
            kind = "put back"
        elif not self.loads or t - self.loads[-1][0] > self.STALE_S:
            kind = "unjudged"
        else:
            kind = "knock"
        self.wait[c] = [t, v, kind]

    def counts(self, now):
        """{cylinder: [knocks, put back, pending, unjudged]} as they stand at `now`."""
        for c, w in list(self.wait.items()):
            if now - w[0] >= ecuframe.PUT_BACK_S:
                self._settle(c, w[2], w[0])
        del self.minute[:bisect.bisect_left(self.minute, (now - WINDOW_S,))]
        return {c: [self.settled[c][0], self.settled[c][1], int(c in self.wait), self.settled[c][2]] for c in CYLS}

class State:
    """Everything the page shows, folded frame by frame."""

    def __init__(self):
        self.lock = threading.Lock()
        self.rpm = None
        self.speed = None
        self.coolant = None
        self.oil = None
        self.heard = {}                 # when the gauges' own frames were heard
        self.aged_at = 0.0
        self.unread = 0                 # lines no frame could be made of
        self.dead = None                # what stopped the reader
        self.f0 = Cells()               # the latest of each 0x6B0 field, raw
        self.tw = TrimWindow()          # the trim's window, as the ECU sums it
        self.f1 = Cells()               # of 0x6B1's
        self.status = None              # 0x6B2's, ecuframe.status_of, its CRC whole
        self.status_bad = 0             # format 6 statuses with the CRC wrong (A015.3)
        self.status_at = None           # when the last whole one was heard (A017.2)
        self.status_ran = 0.0           # the engine's running since, seconds
        self.rpm_at = None              # the last 0x280, for that running
        self.misf_prev = {}
        self.misf_rises = {c: collections.deque() for c in CYLS}
        self.retard_prev = {}
        self.knock_rises = {c: collections.deque() for c in CYLS}
        self.knock_total = {c: 0 for c in CYLS}     # rises through the whole capture
        self.teeth = teethscan.Track()              # the crank's teeth on the fuel cut (page 12, release 19 on)
        self.knocks = Knocks()                      # the same rises, each a knock or a value put back
        self.retard_max = {c: 0 for c in CYLS}      # the largest retard, raw
        self.band1 = None
        self.band1_at = None            # laptop time it became learnt here
        self.band1_start = None         # its state at the first page 0
        self.faults_n = None
        self.records = {}               # fault_i -> line, the record itself
        self.entries = {}               # fault_i -> the record's entry, which its freeze frame names
        self.code_at = {}               # fault_i -> when its code was last heard (A025.1)
        self.freezer = ecuframe.Freeze()     # the freeze frames (release 14 on)
        self.first_codes = None         # the codes at the page's first full pass
        self.new_faults = []            # [(laptop time, code, words)]
        self.stop_since = None
        self.stop_intake = None
        self.engine_since = None
        self.grade = Grade()
        self.air = idleair.Track()      # whether the idle's air is learnt (idleair.py's rule)
        self.ready = standready.Track()     # whether the drive's first stand may begin
        self.go_at = self.go_trip = None    # when it first might, in the running trip
        self.trial = Trial()
        self.minutes = Minutes()
        self.trial_at = None            # the idle's setting last heard (0x6B6's page 9)
        self.ran_out = set()            # the `heard` of what ran out unread (A026.1)
        self.speed_mmh = 0
        self.idle_target = idledips.IDLE_NO_TARGET      # 0x288 b5, 10 rpm a step
        self.f0_last = None                     # 0x6B0's last: (t, counter)
        self.catch_hist = collections.deque()   # (t, frames lost before it)
        self.decoded, self.compute = replay.Decoded(), replay.Compute()
        self.flow_hist = collections.deque()    # (t, l/h), the last WINDOW_S
        self.frames = 0
        self.last_frame = None
        self.table = ""
        self.table_at = None
        self.rough_hist = collections.deque()       # (t, the four raw), five a second
        self.cyl = idledips.CylTrack()     # the converter's cylinders, frame by frame
        self.damage = {"malformed": 0, "rRT": 0, "twice": 0, "odd": 0}
        self.damage_first = None        # the first damaged line, and its time
        self.damage_start = 0           # damaged at the key or a start: not counted
        self.damage_wait = []           # not yet judged: (time, kind, line)
        self.host_at = None             # the laptop's time at the last read
        self.t_at = 0.0                 # the adapter's time then
        self.caught_up = False
        self.intake_goal = None         # (the stop before's start, the margin): the drive's goal
        # the closed-throttle flag (closedflag.py's rule: 0x280's throttle
        # byte at its floor, the byte most stood on at a standing idle),
        # its turns with the car moving, and the spark's step at the last
        self.thr_idle = collections.Counter()
        self.closed = None
        self.flips = collections.deque()    # the last WINDOW_S's
        self.flip_wait = None               # (t, closing, the spark before it)
        self.flip_step = None               # the spark, flag clear less set
        self.spark_at = None
        self.tank_hist = collections.deque()    # (t, litres indicated) of the last WINDOW_S
        self.reserve = None             # the cluster's reserve lamp
        self.own = None                 # the image's own idle bytes of 1, 2, 3, 4 as the ECU sends them (0x6B6's page 9)
        self.tune = None                # the tuning's record, the last whole one (0x6B6)
        self.tune_at = self.tune_seen = None    # when it was read; the first half ever
        self.tune_half = None
        self.claude = None              # {"text", "at"}: the session's message to the driver
        self.full_since = None          # the pedal at full throttle since, the capture's seconds
        self.touches = []               # when the accelerator was touched in the running stop
        self.touching = False
        self.pulls = []                 # when each pull was made (it had lasted `PULL_S`)
        self.order = None               # abtest.py's reading of the order that runs (`orders()`)


    def wall(self, t):
        """A capture time on the laptop's clock; None until the part
        written before the page started is read (the laptop's clock then
        stands for the last frame read, not the capture's end)."""
        if t is None or self.host_at is None or not self.caught_up:
            return None
        return self.host_at - (self.t_at - t)

    def shares(self):
        """Each cylinder's share of a stroke against the four's mean, per
        cent, as the converter's 0x605 carries it (`idledips.CylTrack`);
        None before the camshaft's mark has named them."""
        dev = self.cyl.dev
        if idledips.CYL_UNKNOWN in dev:
            return None
        return {"pct": [(v - 128) * 0.5 for v in dev], "weak": self.cyl.weak}

    def judge(self, now):
        """A damaged line counts once the bus has gone on for KEYOFF_S after
        it: one a silence follows is the key's, going off."""
        while self.damage_wait and now - self.damage_wait[0][0] > KEYOFF_S:
            t, kind, line = self.damage_wait.pop(0)
            self.damage[kind] += 1
            if self.damage_first is None:
                self.damage_first = (t, line)

    def feed(self, f, now):
        d = f.data
        cid = f.can_id
        self.frames += 1
        if now - self.aged_at >= 1.0:
            self.aged_at = now
            self.f0.age(now)
            self.f1.age(now)
            self._ready(now)
        self.heard[cid] = now
        if cid in (0x280, 0x1A0, 0x420):
            self.ready.frame(f, now)
        idleair.feed(self.air, now, f)
        replay.decode(f, self.decoded)          # the consumption, as compute.c
        if cid == 0x480:
            self.compute.on_counter(self.decoded, now * 1000.0)
            self.flow_hist.append((now, self.compute.flow_lh))
            while now - self.flow_hist[0][0] > WINDOW_S:
                self.flow_hist.popleft()
        self.last_frame = now
        if cid == 0x280 and len(d) >= 8:
            was = self.rpm
            self.rpm = (d[2] | d[3] << 8) / 4.0
            # the engine's running with no whole status heard, as
            # ecuframe.status_loss() reckons it: the key off, the engine
            # stopped and the recording's own gaps are no part of it
            if (self.status_at is not None and was and self.rpm > 0
                    and now - self.rpm_at <= ecuframe.RUN_GAP_S):
                lost = self.status_ran > ecuframe.STATUS_LOST_S
                self.status_ran += now - max(self.rpm_at, self.status_at)
                if self.status_ran > ecuframe.STATUS_LOST_S and not lost:
                    self.tw.begin("lost")     # a step would not have been seen
            self.rpm_at = now
            self.teeth.speed(now, self.rpm)
            self.minutes.speed(d[2] | d[3] << 8)
            if (self.rpm > RUNNING_RPM) != (self.engine_since is not None):
                self._settle(now)             # by the limit that held until now
            if self.rpm > RUNNING_RPM:
                if self.engine_since is None:
                    self.engine_since = now
                    self.grade = Grade()
                    self.cyl = idledips.CylTrack()
            else:
                self.engine_since = None
            self.grade.feed(now, d[2] | d[3] << 8, d[5], self.speed_mmh,
                            self.idle_target)
            self.cyl.frame(round(now * 1000.0), d[2] | d[3] << 8, d[5])
            del self.cyl.out[:]                 # only the latest is shown
            self._flag(d[5], now)
            self._pull(d[5], now)
            self._touch(now)
        elif cid == 0x1A0 and len(d) >= 4:
            if d[1] & 0x40 and not d[1] & 0x03:
                self.speed = (d[2] | d[3] << 8) * 0.005
                self.speed_mmh = (d[2] | d[3] << 8) * 5
        elif cid == 0x288 and len(d) >= 2:
            self.coolant = None if d[1] == 0xFF else d[1] * 0.75 - 48.0
            if len(d) >= 6:
                self.idle_target = d[5]
        elif cid == 0x420 and len(d) >= 4:
            self.oil = canlog.oil_c(d[3])
        elif cid == 0x320 and len(d) >= 3:
            # canfuel's can-decoding.md: whole litres as the sender says them,
            # bit 7 the reserve lamp; the float swings, so a minute's median
            self.tank_hist.append((now, d[2] & 0x7F))
            while now - self.tank_hist[0][0] > WINDOW_S:
                self.tank_hist.popleft()
            self.reserve = bool(d[2] & 0x80)
        elif cid == m59tel.CAN_ID and len(d) == 8:
            self._frame0(d, now)
        elif cid == m59tel.CAN_ID2 and len(d) == 8:
            self._frame1(d, now)
        elif cid in busframes.IDS and len(d) == 8:
            self._frame9(cid, d, now)
        elif cid == 0x6B2 and len(d) == 8:
            try:
                st = ecuframe.status_of(d)
            except (ValueError, KeyError):
                st = None
            # a format 6 status whose CRC is not whole is never shown as
            # the four (the audit's A015.3): counted, the last whole kept
            if st is not None and st.get("version") == 6 and not st["whole"]:
                self.status_bad += 1
            elif st is not None:
                if (self.status and st.get("version") == 6 and self.status.get("version") == 6
                        and tuple(st["four"]) != tuple(self.status["four"])):
                    self.tw.reset("step")     # a step: the ECU began a new window
                if self.status and self.status.get("release") != st.get("release"):
                    # another image: what the one before said of itself is not read by this one's cells (A037.3c)
                    self.own = self.tune = self.tune_half = self.tune_at = self.tune_seen = None
                if st.get("version") == 6:
                    self.tw.of(st["release"])
                self.status = st
                self.status_at, self.status_ran = now, 0.0
        self._stop(now)
        # the four as they come, never the last ones over and over
        if cid in (m59tel.CAN_ID, m59bus.CYL) and (
                (not self.rough_hist or now - self.rough_hist[-1][0] >= 0.2)
                and all(now - self.f0.at.get(f"rough{c}", -1e9) < 1.0 for c in CYLS)):
            self.rough_hist.append((now, tuple(self.f0[f"rough{c}"] for c in CYLS)))
        while self.rough_hist and self.rough_hist[0][0] < now - WINDOW_S:
            self.rough_hist.popleft()

    def _pull(self, thr, now):
        """A full-throttle pull, counted once it has lasted `PULL_S`."""
        if thr < PULL_THROTTLE or self.rpm <= RUNNING_RPM:
            self.full_since = None
        elif self.full_since is None:
            self.full_since = now
        elif self.full_since >= 0 and now - self.full_since >= PULL_S:
            self.pulls.append(now)
            self.full_since = -1.0          # counted; the next begins at a lift

    def _touch(self, now):
        """A touch of the accelerator in the running standing stop, counted
        as the engine speed passes `TOUCH_RPM`."""
        if self.stop_since is None:
            self.touches, self.touching = [], False
        elif self.rpm < TOUCH_RPM[1]:
            self.touching = False
        elif self.rpm >= TOUCH_RPM[0] and not self.touching:
            self.touching = True
            self.touches.append(now)

    def said(self, now, wall=None):
        """The session's message with what it asks the page to count filled
        in off the capture, nothing typed again (*the owner*, 25/12/2026:
        the page as it was on the night of the orders): `{stop N}` -- the
        minutes and seconds left of the standing stop that runs until it is
        N minutes long (25 with none given; a dash while the car moves),
        `{left N}` -- of N minutes from the message's own time, `{pulls N}`
        -- the full-throttle pulls made since the message, of N (`{pulls}`:
        their number alone), `{touches N}` -- the touches of the accelerator
        in the running stop, of N; a tick at the end of each."""
        if self.claude is None:
            return None
        wall = time.time() if wall is None else wall
        at = self.claude["at"]

        def clock(left):
            left = max(0, round(left))
            return f"{left // 60}:{left % 60:02d}" + (" ✓" if not left else "")

        def fill(m):
            what, n = m.group(1), m.group(2)
            if what == "stop":
                if self.stop_since is None:
                    return "–"
                return clock(float(n or STOP_MIN) * 60.0 - (now - self.stop_since))
            if what == "left":
                return clock(float(n or 0) * 60.0 - (wall - at))
            made = (len(self.touches) if what == "touches" else
                    sum(1 for t in self.pulls if (self.wall(t) or 0.0) >= at))
            if n is None:
                return str(made)
            return f"{made}/{float(n):.0f}" + (" ✓" if made >= float(n) else "")

        return dict(self.claude, text=TOKEN.sub(fill, self.claude["text"]))

    def _flag(self, thr, now):
        """The closed-throttle flag from 0x280's throttle byte, and its turns."""
        if self.rpm <= RUNNING_RPM:
            self.closed = self.flip_wait = None
            return
        if self.speed is not None and self.speed < closedflag.STANDING_KMH:
            self.thr_idle[thr] += 1
        if not self.thr_idle:
            return
        floor = self.thr_idle.most_common(1)[0][0]
        was, self.closed = self.closed, thr <= floor + closedflag.FLOOR_OVER
        while self.flips and self.flips[0] < now - WINDOW_S:
            self.flips.popleft()
        if (was is None or was == self.closed or self.speed is None
                or self.speed < closedflag.MOVING_KMH or self.rpm <= closedflag.MOVING_RPM):
            return
        self.flips.append(now)
        # as closedflag.sides(): no other turn between, the sample fresh
        fresh = self.spark_at is not None and now - self.spark_at <= closedflag.SIDE_S
        lone = len(self.flips) < 2 or self.spark_at is None or self.flips[-2] < self.spark_at
        self.flip_wait = (now, self.closed, self.f1["spark"]) if fresh and lone else None

    def _spark(self, raw, now):
        """0x6B1's spark: the first LAG_S after a turn gives the turn's step."""
        self.spark_at = now
        if self.flip_wait is None:
            return
        t, closing, before = self.flip_wait
        if now - t < closedflag.LAG_S:
            return
        if now - t <= closedflag.SIDE_S:
            a, b = (m59tel.scaled2("spark", v) for v in (before, raw))
            self.flip_step = round(a - b if closing else b - a, 1)
        self.flip_wait = None

    def _frame0(self, d, now):
        counter, page, fields = m59tel.decode(d)
        self._caught(counter, now)
        self.ready.cells(fields, now)
        self.f0.take(fields, now)
        self.tw.frame(page, fields, now, not self._trim_why())
        self._events(fields, now)

    def _frame9(self, cid, d, now):
        """0x6B4, 0x6B5 and 0x6B6 (a `...-tel9` image), by the older
        frames' names (busframes.py)."""
        counter, page, one, two = busframes.fields_of(cid, d, self.rpm) or (0, 0, {}, {})
        if page == busframes.FAST:
            self._caught(counter, now)
        self.ready.cells(one, now)
        self.ready.cells(two, now)
        self.f0.take(one, now)
        if page == busframes.CYL:
            c = (counter & 3) + 1
            self.tw.one(c, one["batch"], one[f"rough{c}"], now, not self._trim_why())
        self._events(one, now)
        if page == busframes.PAGE + m59bus.OWN_PAGE:
            self.own = [two[f"own{c}"] for c in CYLS]
        if page == busframes.FAULT_ROW:
            self._faults(two, now)
        else:
            self.f1.take(two, now)
            self.teeth.frame(now, two)
            if "trial_now" in two:
                self.trial_at = now
                order = m59try.read(two["trial_now"], two.get("trial_block", 0))
                if order["runs"]:             # the trim's window begins anew behind an order
                    self.tw.begin("order")
                self.trial.page(now, order)
            if "spark" in two:
                self._spark(two["spark"], now)
            if "tune0" in two or "tune7" in two:
                self._tune(two, now)

    def _tune(self, two, now):
        """The tuning's record from its two pages, 40 ms apart: one read
        across a change, or damaged, does not add up and is passed over."""
        if self.tune_seen is None:
            self.tune_seen = now
        if "tune0" in two:
            self.tune_half = [two[f"tune{k}"] for k in range(7)]
            return
        half, self.tune_half = self.tune_half, None
        if half is None or not self.status or self.status.get("release") is None:
            return
        r = m59tune.read(bytes(half + [two[f"tune{k}"] for k in range(7, 14)]),
                         self.status["release"])
        if r["whole"]:
            self.tune, self.tune_at = r, now

    def _unread(self, heard, now):
        """Whether what was last heard at `heard` is lost: `TUNE_LOST_S`
        with the engine stopped, where the adapter misses the same pages
        for seconds on end; `TUNE_RUN_S` with it running, counted from its
        start at the earliest (the audit's A025.2). **Once lost it stays
        lost until it is heard anew** (the audit's A026.1): `ran_out` holds
        the `heard` of what had run out as the engine last started or
        stopped, and a new reading has another."""
        if heard in self.ran_out:
            return True
        if self.engine_since is not None:
            return now - max(heard, self.engine_since) > TUNE_RUN_S
        return now - heard > TUNE_LOST_S

    def _settle(self, now):
        """The engine starts or stops at `now`: what the tuning's record and
        the idle's setting had run out by, under the limit that held until
        this moment, is kept as lost before the other limit takes over --
        whether the page was asked just before or not (the audit's
        A026.1). Between two such moments the limit only runs on."""
        heard = {self.trial_at, self.tune_at if self.tune_at is not None else self.tune_seen}
        heard.discard(None)
        self.ran_out = {h for h in heard if self._unread(h, now)}

    def _ready(self, now):
        """When the drive's first stand first might begin, in the running
        trip (`standready.py`'s GO): the page's green bar goes by it."""
        s = self.ready.read(now)
        if s["trip"] is None or s["trip"][0] != self.go_trip:
            self.go_at, self.go_trip = None, s["trip"] and s["trip"][0]
        if self.go_at is None and standready.verdict(s)[0] == standready.GO:
            self.go_at = now

    def stand(self, now):
        """Whether the drive's first stand may begin (`standready.py`; *the
        owner*, 28/12/2026: on the page beside Learn, no digit of it -- the
        converter does not carry it): the word, which of the three it waits
        for, the oil, band 1, the converter's test with the seconds it has
        had in its window; None with the engine stopped."""
        s = self.ready.read(now)
        if s["trip"] is None:
            return None
        word, waits = standready.verdict(s)
        e = s["test"]
        return {"word": word, "waits": [STAND_KEYS[w] for w in waits if w in STAND_KEYS],
                "oil": s["oil"], "oil_from": standready.OIL_C, "band1": s["band1"],
                "test": e and e["state"], "seconds": e and round(e["seconds"]),
                "test_min": None if not e or e["at"] is None else
                round((e["at"] - s["trip"][0]) / 60.0, 1),
                "driven_s": round(s["driven"]), "trip_s": round(s["trip"][1] - s["trip"][0]),
                # when it turned, on the capture's clock -- which names the
                # turn -- and on the laptop's, for the bar's five minutes
                "go_t": self.go_at, "go_at": self.wall(self.go_at)}

    def law(self, now):
        """The idle's setting in force (`m59try.py`): the setting in words,
        the kept one, an order's block; None on an image without one."""
        release = (self.status or {}).get("release")
        if self.trial_at is None or release is None or release < m59bus.TRIAL_RELEASE:
            return None
        f = self.f1
        t = m59try.read(f["trial_now"], f.get("trial_block", 0), f.get("trial_left", 0),
                        f.get("trial_kept", 0))
        return {"setting": t["setting"], "words": m59try.words(t["setting"]),
                "kept": None if t["kept"] is None else m59try.words(t["kept"]),
                "runs": t["runs"], "block": t["block"], "left": t["left"],
                "age": round(max(0.0, now - self.trial_at), 1),
                "lost": self._unread(self.trial_at, now)}

    def learn(self, now):
        """The banner's four digits, the converter's Learn (canfuel's
        `frames.md`, *Learn*), in its order: the crank wheel's band 1
        learnt, the idle's air learnt, the ECU's trim on, the last tooth's
        law in force -- 2 yes, 1 no, and None where the display would say 1
        for want of the frame. The air's is 2 before anything is judged,
        as the converter's (to its 9.1 that has 2 on release 18's own word
        behind a write as well, where this says 1 until an idle has borne
        it out: idleair.py); `air_judged` says which."""
        st, air = self.status, None if self.air.at is None else self.air.state()
        trim = None
        if st and st.get("version") == 6 and self.status_ran <= ecuframe.STATUS_LOST_S:
            trim = bool(ecuframe.trims(st) and st["source"] == "IMAGE" and st["whole"])
        law = self.law(now)
        tooth = None if law is None or law["lost"] else bool(law["setting"] & 3)
        digits = [self.band1 if "band1" in self.f0 else None,
                  None if air is None else air["learnt"], trim, tooth]
        return {"digits": [None if v is None else 2 if v else 1 for v in digits],
                "air_judged": bool(air and air["basis"] in ("idle", "fresh"))}

    def _given(self):
        """The step the tuning gave the spark, as 0x6B6's page 0 has it --
        nought where the byte is `m59tune.WITHHELD`: from the code's
        version 7 the spark's sum leaves that for the one pass in which it
        held a step earlier back on a retard at the guard."""
        step = self.f1.get("spark_tune")
        return 0 if step == m59tune.WITHHELD else step

    def compression(self, now):
        """The compression's view (release 19 on; None on an image without
        0x6B6's page 12): whether the ECU is adding segments now -- its own
        flag of the fuel cut and the engine speed inside its band --, and
        for each pair what `teethscan.py` reads of the drive so far."""
        k = self.teeth
        if not k.frames:
            return None
        heard = now - k.at <= 3.0
        return {"cut": bool(k.cut) and heard,
                "band": bool(self.rpm) and teethscan.LOW <= self.rpm < teethscan.HIGH,
                "low": teethscan.LOW, "high": teethscan.HIGH - 1, "enough": teethscan.ENOUGH,
                "errors": teethscan.ERRORS, "age": round(now - k.at, 1), "pairs": k.read()}

    def tuning(self, now):
        """What the page shows of the tuning over CAN; None on an image
        without it. The step in each cylinder's fuel is not sent: it is
        reckoned by the ECU's own rule from the record, the engine speed
        and the load. **From release 16 the middle cell of a cylinder's
        three is its own spark at full load** (`cyl`: the column is named
        so, and lit by how much of it acts, `m59tune.cyl_step()`'s rule)."""
        if self.tune_seen is None:
            return None
        heard = self.tune_at if self.tune_at is not None else self.tune_seen
        lost = self._unread(heard, now)
        out = {"record": None, "on": lost, "lost": lost, "age": round(max(0.0, now - heard), 1),
               "least": m59tune.SPARK_LEAST, "most": m59tune.SPARK_MOST,
               "full_rpm": [v * m59tune.RPM for v in m59tune.FULL_AXIS],
               "part_rpm": [v * m59tune.RPM for v in m59tune.PART_AXIS],
               "spark_load": [m59tune.SPARK_FROM, m59tune.SPARK_FROM + m59tune.SPARK_SPAN],
               "step": self._given(), "spark": None,
               "factor": [self.f1.get(f"factor{c}") for c in CYLS],
               "fuel_step": [None] * 4, "at_work": None, "band": False,
               "cyl": bool(self.status and (self.status.get("release") or 0) >= m59tune.CYL_FROM),
               # from release 21 the dashpot's pace at a release of the pedal stands in `fuel 1 high`'s cell
               "paced": bool(self.status and (self.status.get("release") or 0) >= m59tune.PACE_FIRST)}
        if self.f1.get("spark_all") is not None:
            out["spark"] = round(m59tel.scaled2("spark_all", self.f1["spark_all"]), 2)
        load, speed = self.f0.get("load"), None if self.rpm is None else int(self.rpm / m59tune.RPM)
        if speed is not None and load is not None:
            full = min(max(load - m59tune.LOAD_PART, 0), m59tune.LOAD_SPAN) / m59tune.LOAD_SPAN
            high = min(max(speed - m59tune.FUEL_LOW, 0), m59tune.FUEL_SPAN) / m59tune.FUEL_SPAN
            fade = (min(max(speed - m59tune.FUEL_FROM, 0), m59tune.FUEL_WHOLE - m59tune.FUEL_FROM)
                    / (m59tune.FUEL_WHOLE - m59tune.FUEL_FROM))
            # how much of each cylinder's three cells is in its fuel now
            out["at_work"] = [round(fade * x, 2) for x in
                              (1 - full, full * (1 - high), 0 if out["paced"] else full * high)]
            if out["cyl"]:                      # the middle cell: the cylinder's spark, by its own window
                only = [0] * m59tune.CELLS
                only[m59tune.cell_of("cyl", 1)] = -m59tune.SPARK_MOST
                out["at_work"][1] = round(-m59tune.cyl_step(only, 1, speed, load) / m59tune.SPARK_MOST, 2)
            (a, b), (lo, hi) = tunestep.FUEL_RPM, tunestep.FUEL_LOAD
            out["band"] = bool(a <= self.rpm <= b and lo <= load <= hi and self.f0.get("loop"))
        if self.tune is not None:
            r = self.tune
            out["record"] = {
                "kind": r["kind"], "set": r["set"], "number": r["number"],
                "refused": r["refused"], "fell": r["fell"], "full": r["cells"][:6],
                "part": r["cells"][6:10],
                "fuel": [r["cells"][10 + 3 * k:12 + 3 * k] + [0 if out["paced"] else r["cells"][12 + 3 * k]]
                         for k in range(4)]}
            if out["paced"]:
                out["record"]["pace"] = r["cells"][m59tune.PACE_CELL]
            if out["cyl"]:
                out["each"] = self._each(r, speed, load)
            # a tuning stands: a step, a set, a kept one or the guard's fall -- anything but the
            # record the image begins on by itself (nought to release 16; release 17's default
            # set, each cylinder's own spark, is the image's own and no tuning that stands)
            own = m59img.own_tune(r["release"]) or (0, (0,) * m59tune.CELLS)
            out["on"] = bool(out["lost"] or r["kind"] != "DEFAULT" or r["fell"]
                             or (r["set"], tuple(r["cells"])) != own)
            if out["at_work"]:
                out["fuel_step"] = [
                    round(m59tune.fuel_word(128 << 8, r["cells"], c, speed, load, r["release"]) / 256 - 128, 2)
                    for c in CYLS]
        return out

    def _each(self, r, speed, load):
        """Each cylinder's spark (the owner, 28/12/2026: it was not to be
        seen in the tuning's view): its own step; the step it has at full
        load at the correction's engine speeds, the common one and its own
        together by the ECU's own rules; the step in it now and the degrees
        it fires at, its knock retard taken off. The guard fallen leaves no
        step earlier."""
        cells, fell = r["cells"], r["fell"]
        top = m59tune.SPARK_FROM + m59tune.SPARK_SPAN

        def both(c, s, a6):
            common = m59tune.spark_step(cells, s, a6)
            return (min(common, 0) if fell else common) + m59tune.cyl_step(cells, c, s, a6, fell, r["release"])
        out = {"rpm": list(m59tune.SPARK_FULL_RPM),
               "own": [cells[m59tune.cell_of("cyl", c)] for c in CYLS],
               "full": [[both(c, v // m59tune.RPM, top) for v in m59tune.SPARK_FULL_RPM] for c in CYLS],
               "now": [None] * 4, "deg": [None] * 4}
        if speed is not None and load is not None:
            out["now"] = [both(c, speed, load) for c in CYLS]
            if self.f1.get("spark_all") is not None:
                base = m59tel.scaled2("spark_all", self.f1["spark_all"])
                out["deg"] = [round(base + 0.75 * m59tune.cyl_step(cells, c, speed, load, fell,
                                                                  r["release"])
                                    - 0.75 * (self.f0.get(f"retard{c}") or 0), 1) for c in CYLS]
        return out

    def _caught(self, counter, now):
        # the share of the ECU's frames that reached the laptop, the last
        # minute, by the frame's own counter (ecuframe.caught()'s rule)
        if self.f0_last is not None and now - self.f0_last[0] < ecuframe.GAP_S:
            step = (counter - self.f0_last[1]) % 16
            if step:
                self.catch_hist.append((now, step - 1))
        self.f0_last = (now, counter)
        self.freezer.heard(now)
        while self.catch_hist and now - self.catch_hist[0][0] > WINDOW_S:
            self.catch_hist.popleft()

    def _events(self, fields, now):
        """Band 1 learnt, a retard's rise, a misfire's count, of the cells
        a frame brings."""
        if "band1" in fields:
            b = bool(fields["band1"])
            if self.band1_start is None:
                self.band1_start = b
            if b and self.band1 is False:
                self.band1_at = now
            self.band1 = b
        if fields.get("load") is not None:
            self.knocks.load(now, fields["load"])
        for c in CYLS:
            v = fields.get(f"retard{c}")
            if v is not None:
                self.knocks.retard(c, now, v)
                p = self.retard_prev.get(c)
                if p is not None and v > p:
                    self.knock_rises[c].append(now)
                    self.knock_total[c] += 1
                self.retard_max[c] = max(self.retard_max[c], v)
                self.retard_prev[c] = v
            v = fields.get(f"misf{c}")
            if v is not None:
                p = self.misf_prev.get(c)
                if p is not None and v != p:
                    step = (v - p) & 0xFF
                    if step < 64:               # else a clearing, not misfires
                        self.misf_rises[c].extend([now] * step)
                        self.minutes.misfires(step)
                self.misf_prev[c] = v
            v = fields.get(f"rough{c}")
            if v is not None:
                self.minutes.rough(c, m59tel.scaled(f"rough{c}", v))

    def _frame1(self, d, now):
        _, page, fields = m59tel.decode2(d)
        self.ready.cells(fields, now)
        if page != 5:
            self.f1.take(fields, now)
            if "spark" in fields:
                self._spark(fields["spark"], now)
            return
        self._faults(fields, now)

    def _faults(self, fields, now):
        n = fields.get("faults", 0)
        if self.faults_n is not None and n < self.faults_n:
            self.records = {i: r for i, r in self.records.items() if i < n}
            self.entries = {i: e for i, e in self.entries.items() if i < n}
            self.code_at = {i: t for i, t in self.code_at.items() if i < n}
        self.faults_n = n
        self.freezer.take(fields, now)
        if "fault_entry" in fields:
            # an entry is joined to the code heard in the same pass, and to no
            # other (the audit's A025.1): with the code's page missed, one
            # that differs from the entry known says the record is another
            # -- its code goes too --, and one where none was known waits
            # for the next pass, so an old code never gets a new record's
            # freeze frame
            i, entry = fields["fault_i"], fields["fault_entry"]
            if now - self.code_at.get(i, -1e9) <= PAIR_S:
                self.entries[i] = entry
            elif i in self.entries and self.entries[i] != entry:
                self.records.pop(i, None)
                del self.entries[i]
        if not n or fields.get("fault_part", 0):
            if not n and self.first_codes is None:
                self.first_codes = set()
            return
        code = fields["fault_code"]
        self.code_at[fields["fault_i"]] = now
        old = self.records.get(fields["fault_i"])
        if old is not None and old[0] != code:     # another record: its entry, and so
            self.entries.pop(fields["fault_i"], None)   # its freeze frame, not known yet
        self.records[fields["fault_i"]] = (code, m59tel.fault_text(fields))
        if self.first_codes is None:
            if len(self.records) >= n:
                self.first_codes = {c for c, _ in self.records.values()}
            return
        if code not in self.first_codes and all(code != c for _, c, _ in self.new_faults):
            self.new_faults.append((now, code, faultwords.words(code) or ""))

    def freeze(self):
        """{a record's entry: its freeze frame's figures} for the slots read
        whole (`ecuframe.Freeze`), and that reader's state."""
        by_entry = {}
        for slot in self.freezer.slots().values():
            by_entry.setdefault(slot[0], ecuframe.freeze_figures(slot))
        return by_entry, self.freezer.state()

    def _trim_why(self):
        """What keeps the ECU's trim from summing an evaluation now, in the
        page's words (`trimwhy`), [] when nothing does: a trimming image on
        its own four, the engine turning, standing, to 1,200 rpm, band 1
        learnt, misfire detection counting, **the lambda loop closed by the
        ECU's own bit** -- its controller's word stands beside a loop still
        open (the audit's R02.1: 5.5 s of `108`) --, no order of two
        settings. What is not heard is "unheard", never taken as said."""
        st, f0 = self.status, self.f0
        if not (st and st.get("version") == 6 and ecuframe.trims(st) and st["whole"]
                and st["source"] == "IMAGE"):
            return ["source"]
        why = []
        if self.status_ran > ecuframe.STATUS_LOST_S:
            why.append("lost")
        if self.rpm is None or self.rpm <= RUNNING_RPM:
            why.append("stopped")
        elif self.rpm > 1200:
            why.append("rpm")
        if self.speed is None or self.speed >= 1.0:
            why.append("speed")
        # the loop's bit: 0x6B4 its own field, 0x6B1 030.1's byte
        loop = f0.get("loop")
        if loop is None and "loop_front" in self.f1:
            loop = self.f1["loop_front"] >> m59tel.LOOP[1] & 1
        cells = {"band1": f0.get("band1"), "counting": f0.get("counting"), "lambda": loop}
        why += [name for name, v in cells.items() if v is not None and not v]
        if None in cells.values():
            why.append("unheard")
        if self.trial_at is not None and m59try.read(self.f1["trial_now"])["runs"]:
            why.append("order")
        return why

    def _stop(self, now):
        standing = (self.speed is not None and self.speed <= STANDSTILL_KMH
                    and self.rpm is not None and self.rpm > RUNNING_RPM)
        if standing and self.stop_since is None:
            self.stop_since = now
            self.stop_intake = self._intake()
        elif not standing:
            self.stop_since = None
            self.stop_intake = None
        self.minutes.stop(now, standing, self.grade.track)

    def _intake(self):
        v = self.f1.get("intake")
        return m59tel.scaled2("intake", v) if v is not None else None

    def silence(self):
        """The bus was still for `SILENCE_S`: the key went off, and the
        engine and the trim's window with it."""
        if self.engine_since is not None:
            self._settle(self.last_frame)
        self.engine_since = None
        self.tw.begin("start")

    def _live(self, value, *ids):
        """`value`, or None where none of the frames it comes from was heard
        for `FIELD_S` (the audit's X04.2)."""
        return value if any(self.now - self.heard.get(i, -1e9) <= FIELD_S for i in ids) else None

    def snapshot(self, now):
        # every window ends at the page's now, whatever was heard since
        self.now = now
        for q in list(self.misf_rises.values()) + list(self.knock_rises.values()) + [self.flips]:
            while q and q[0] < now - WINDOW_S:
                q.popleft()
        for q in (self.catch_hist, self.flow_hist, self.rough_hist, self.tank_hist):
            while q and q[0][0] < now - WINDOW_S:
                q.popleft()
        self.f0.age(now)
        self.f1.age(now)
        live = self._live

        def s0(name):
            v = self.f0.get(name)
            return round(m59tel.scaled(name, v), 3) if v is not None else None

        def s1(name):
            v = self.f1.get(name)
            return round(m59tel.scaled2(name, v), 2) if v is not None else None
        st = self.status
        four = None
        if st and st.get("version") == 6:
            c1, c3, c4, c2 = st["four"]
            # the ECU's own word of it; from the recipe by the release until it is heard, and on an image to 10
            own = self.own or own_four(RELEASES.get(str(st["release"]), {}).get("recipe"))
            window = self.tw.state(own_target(
                RELEASES.get(str(st["release"]), {}).get("recipe")))
            room = own and trim_room([c1, c2, c3, c4], own, self.tw.REACH)
            four = {"source": st["source"], "bytes": [c1, c2, c3, c4],
                    "display": m59tel.cylconfig(
                        st["four"], own and st["release"] >= m59bus.OWN_RELEASE
                        and (own[0], own[2], own[3], own[1])), "release": st["release"],
                    "recipe": RELEASES.get(str(st["release"]), {}).get("recipe"),
                    "own": own,
                    "reach": self.tw.REACH,
                    # each byte's two ends by the reach and by 124 to 140,
                    # the steps free either way, and the limit that holds
                    # the window's step (the audit's A022.3); of the last
                    # four said, so nothing is held by a status that is lost
                    "room": room and [list(r) for r in room],
                    "held": None if not room or self.status_ran > ecuframe.STATUS_LOST_S
                    else trim_held(window, room),
                    "window": window,
                    "crc_bad": self.status_bad,
                    # the status's age, how long the engine has run since it,
                    # and whether that is a loss (the audit's A017.2): the
                    # four above are then the last said, not the ones in use
                    "age": round(max(0.0, now - self.status_at), 1),
                    "ran": round(self.status_ran, 1),
                    "lost": self.status_ran > ecuframe.STATUS_LOST_S,
                    # a trimming image (-tel8): the trim runs only while the
                    # ECU uses its own four (IMAGE); a SET, SAVE, FIX or a
                    # FALLBACK holds it off. None: an image that never trims
                    "trim": (st["source"] == "IMAGE" and st["whole"])
                            if ecuframe.trims(st) else None,
                    # and what keeps it from summing an evaluation now, one
                    # word of the page's each; none: it learns
                    "why": self._trim_why() or (["settling"] if self.tw.settle else [])}
        frozen, slots = self.freeze()
        sends = (self.status or {}).get("release") is not None \
            and self.status["release"] >= m59tel.FREEZE_FROM

        def conditions(i):
            """A record's freeze frame for the page, and where there is none
            why: `none` -- the image sends none (before release 14), or the
            ECU keeps none for this fault (every slot read, none its, or
            two rounds of the list with no slot behind it);
            `wait` -- not read whole yet."""
            f = frozen.get(self.entries.get(i))
            if f is None:
                return None, ("none" if not sends or slots in ("none", "empty")
                              or (slots == "read" and i in self.entries) else "wait")
            return ({"rpm": round(f["rpm"]), "load": None if f["load"] is None else round(f["load"]),
                     "coolant": round(f["coolant"]), "lambda": round(f["lambda"], 1),
                     "adapt": round(f["adapt"], 1), "speed_raw": f["speed_raw"],
                     "confirmed": f["confirmed"]}, "read")
        records = [{"i": i + 1, "code": f"P{c:04X}", "words": faultwords.words(c) or "",
                    "line": line, "freeze": conditions(i)[0], "freeze_state": conditions(i)[1]}
                   for i, (c, line) in sorted(self.records.items())]
        return {
            # the page reloads itself when this changes: the server started
            # anew or livepage.html changed (the owner, 21/12/2026: no F5)
            "page": f"{SERVER_ID}-{_page_mtime()}",
            "now": now,
            "caught_up": self.caught_up,
            # no frame for a while; the lines no frame could be made of; and
            # the reader broken off, by what (the audit's X04.3)
            "silent": self.last_frame is None or now - self.last_frame > FIELD_S,
            "unread": self.unread, "dead": self.dead,
            "intake_goal": self.intake_goal,
            "claude": self.said(now),
            "age": None if self.host_at is None else round(time.time() - self.host_at, 1),
            "frames": self.frames,
            "rpm": live(self.rpm, 0x280), "speed": live(self.speed, 0x1A0),
            "coolant": live(self.coolant, 0x288), "oil": live(self.oil, 0x420),
            "intake": self._intake(),
            "tank": None if not self.tank_hist else
            sorted(v for _, v in self.tank_hist)[len(self.tank_hist) // 2],
            "reserve": live(self.reserve, 0x320),
            "rough": [s0(f"rough{c}") for c in CYLS],
            "rough_avg": [None] * 4 if not self.rough_hist else
            [round(m59tel.scaled(f"rough{c}", sum(r[c - 1] for _, r in self.rough_hist)
                                 / len(self.rough_hist)), 3) for c in CYLS],
            "shares": live(self.shares(), 0x280) if self.stop_since is not None else None,
            # None, not nought, where the ECU's counters are not heard
            "misf_min": [len(self.misf_rises[c]) if f"misf{c}" in self.f0 else None
                         for c in CYLS],
            "retard": [s0(f"retard{c}") for c in CYLS],
            "knocks_min": [len(self.knock_rises[c]) if f"retard{c}" in self.f0 else None
                           for c in CYLS],
            "knocks_drive": [self.knock_total[c] for c in CYLS],
            # the rises above told apart (the audit's A034.1): knocks, values put back, pending, unjudged
            "knock_kinds": [self.knocks.counts(now)[c] for c in CYLS],
            "knocks_new_min": [sum(1 for _, k in self.knocks.minute if k == c) for c in CYLS],
            "retard_max": [m59tel.scaled("retard", self.retard_max[c]) for c in CYLS],
            "lambda": s0("lambda"), "front": s0("front"), "rear": s0("rear"),
            "adapt_add": s0("adapt_add"), "adapt_mul": s0("adapt_mul"),
            "load": self.f0.get("load"),
            "air": s1("air"), "plate": s1("plate"), "spark": s1("spark"),
            "supply": s1("supply"),
            "tune": self.tuning(now),
            "teeth": self.compression(now),
            "closed": live(self.closed, 0x280), "flips_min": len(self.flips), "flip_step": self.flip_step,
            "band1": self.band1 if "band1" in self.f0 else None, "band1_start": self.band1_start,
            "band1_at": self.wall(self.band1_at),
            "faults_n": self.faults_n, "records": records,
            "new_faults": [{"at": self.wall(t), "code": f"P{c:04X}", "words": w}
                           for t, c, w in self.new_faults],
            "stop_s": None if self.stop_since is None else round(now - self.stop_since, 1),
            "stop_intake": self.stop_intake, "stop_min": STOP_MIN,
            "engine_s": None if self.engine_since is None else round(now - self.engine_since),
            "four": four,
            "catch": (len(self.catch_hist)
                      / (len(self.catch_hist) + sum(v for _, v in self.catch_hist))
                      if self.catch_hist else None),
            "fuel": live(self.compute.flow_lh if self.flow_hist else None, 0x480),
            "fuel_min": (sum(v for _, v in self.flow_hist) / len(self.flow_hist)
                         if self.flow_hist else None),
            "ih": live(self.grade.index(), 0x280), "ih_min": self.grade.minute(),
            # the idle's air: the verdict and what it rests on, the regulator
            # and the steps left (idleair.Track.state()); None on an image
            # that sends neither 0x6B6 nor 0x6B1
            "idleair": None if self.air.at is None else self.air.state(),
            "law": self.law(now), "learn": self.learn(now), "stand": self.stand(now),
            # the ECU's own tests since the last clearing or write (100.1's
            # byte, readiness.py): how many have run and which are left
            "tests": readiness.state(self.f1.get("ready")),
            "trial": self.trial.read(self.grade.track),
            # abtest.py's own reading of it, the pairs and the last line
            "order": self.order,
            "minutes": self.minutes.read(now, self.grade.track),
            "table": self.table,
            "damage": self.damage, "damage_start": self.damage_start,
            "damage_first": None if self.damage_first is None else
            {"at": self.wall(self.damage_first[0]), "line": self.damage_first[1]},
        }


def reader(path, state, stop):
    """`follow()`, and what broke it off said to the page and the console:
    the server goes on without it, its figures only aging."""
    try:
        follow(path, state, stop)
    except Exception as e:                    # whatever it is, the driver is to know
        with state.lock:
            state.dead = f"{type(e).__name__}: {e}"
        print(f"livepage: THE READER BROKE OFF, the page stands still: {state.dead}", flush=True)
        raise


def follow(path, state, stop):
    """Read the capture as it grows, frame by frame, into `state`, on the
    adapter's own clock (its 60 s wrap unwound frame by frame), so the part
    already written when the page starts is read at its own times."""
    while not os.path.exists(path) and not stop.is_set():
        time.sleep(0.5)
    acc, prev = 0.0, None
    tester = {}                            # a tester's session across the pieces
    wrap = canlog.TIMESTAMP_WRAP_MS
    with open(path, encoding="ascii", errors="replace") as fh:
        rest = ""
        while not stop.is_set():
            chunk = fh.read(1 << 20)       # a bounded piece: the lock is held per piece
            if not chunk:
                time.sleep(POLL_S)
                continue
            lines = (rest + chunk).split("\n")
            rest = lines.pop()
            r = framecheck.check(lines, skip=0.0, keys=False, carry=tester)
            bad = {k: collections.Counter(r[k]) for k in state.damage}
            with state.lock:
                for ln in lines:
                    try:
                        f = canlog.parse_line(ln.strip())
                    except canlog.LogFormatError:
                        f = None           # framecheck counts it among the damaged
                        state.unread += 1
                    if f is not None:
                        if f.ts_ms is not None:
                            if prev is not None:
                                step = ((f.ts_ms - prev) % wrap) / 1000.0
                                acc += step
                                if step > SILENCE_S:        # the key went off
                                    state.damage_start += len(state.damage_wait)
                                    state.damage_wait.clear()
                                    # and the engine with it: what comes first
                                    # behind the silence is the key's, coming on
                                    state.silence()
                            prev = f.ts_ms
                        state.feed(f, acc)
                    raw = ln.rstrip("\r")
                    for k, c in bad.items():
                        if c[raw] <= 0:
                            continue
                        c[raw] -= 1
                        # the bus's own burst as the key and the starter switch
                        if (state.engine_since is None
                                or acc - state.engine_since < START_S):
                            state.damage_start += 1
                        else:
                            state.damage_wait.append((acc, k, raw))
                    state.judge(acc)
                state.host_at = time.time()
                state.t_at = acc
                if len(chunk) < 1 << 20:
                    state.caught_up = True      # the part written before is read


def tables(path, lang, state, stop, goal=None):
    """`minutetable.py --once` once a minute, its output kept for the page."""
    cmd = [sys.executable, os.path.join(HERE, "minutetable.py"), path, "--lang", lang,
           "--once"] + ([] if goal is None else ["--intake-goal", str(goal)])
    flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    while not stop.is_set():
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=120,
                                 creationflags=flags, encoding="utf-8",
                                 errors="replace").stdout
        except (subprocess.TimeoutExpired, OSError) as e:
            out = f"minutetable.py: {e}"
        with state.lock:
            state.table = out.strip()
            state.table_at = time.time()
        stop.wait(TABLE_S)


def orders(path, lang, state, stop, every=ORDER_S):
    """While an order of two settings runs, `abtest.py --json` on the
    capture every `every` seconds -- the pairs' figures and its last line,
    for the order's box (*the owner*, 25/12/2026) -- and once more behind
    its end, the whole order; that reading stays `ORDER_KEEP_S`."""
    cmd = [sys.executable, os.path.join(HERE, "abtest.py"), path, "--lang", lang, "--json"]
    flags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    was = False
    while not stop.is_set():
        with state.lock:
            runs = bool(state.trial.blocks)
            if (state.order and not runs and not was
                    and time.time() - state.order["at"] > ORDER_KEEP_S):
                state.order = None
        if runs or was:
            try:
                got = json.loads(subprocess.run(cmd, capture_output=True, text=True, timeout=120,
                                                creationflags=flags, encoding="utf-8",
                                                errors="replace").stdout)
            except (subprocess.TimeoutExpired, OSError, ValueError):
                got = None
            with state.lock:
                state.order = got and dict(got, at=time.time(), runs=runs)
        was = runs
        stop.wait(every if runs else 2.0)


def messages(path, state, stop):
    """The session's message to the driver: the file's text, read again
    whenever it changes; an empty file clears the panel."""
    seen = None
    while not stop.is_set():
        try:
            st = os.stat(path)
            key = (st.st_mtime_ns, st.st_size)
            if key != seen:
                with open(path, encoding="utf-8-sig") as fh:   # PowerShell writes a BOM
                    text = fh.read().strip()
                seen = key
                with state.lock:
                    state.claude = {"text": text, "at": st.st_mtime} if text else None
        except FileNotFoundError:
            if seen is not None:
                seen = None
                with state.lock:
                    state.claude = None
        except (OSError, UnicodeDecodeError):
            pass   # being replaced this moment (Windows refuses the open): the next round reads it
        stop.wait(1.0)


def handler(state, page):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/state"):
                with state.lock:
                    now = state.t_at + (time.time() - state.host_at if state.host_at else 0.0)
                    body = json.dumps(state.snapshot(now)).encode()
                kind = "application/json"
            elif self.path.split("?")[0] in ("/", "/index.html"):
                body, kind = page(), "text/html; charset=utf-8"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass
    return Handler


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("capture", help="the capture being written")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--lang", choices=("cs", "en"), default="cs")
    ap.add_argument("--no-open", action="store_true", help="never open the browser")
    ap.add_argument("--table", action="store_true",
                    help="the minute table (minutetable.py, once a minute) beside the gauges")
    ap.add_argument("--intake-goal", type=float, metavar="C",
                    help="minutetable.py's: the intake air at the start of the stop before; "
                         "the page shows the drive's goal, C plus --intake-margin")
    ap.add_argument("--message", metavar="FILE",
                    help="a text file whose text the page shows in its message panel at "
                         "the top, with a sound at each change (default: CAPTURE.message.txt); "
                         "empty or absent, no panel")
    ap.add_argument("--intake-margin", type=float, default=3.0, metavar="C",
                    help="how far above the goal counts as back (default 3)")
    a = ap.parse_args(argv)

    def page():
        # read at every request: a change to the page needs a reload, not a restart
        with open(os.path.join(HERE, "livepage.html"), encoding="utf-8") as fh:
            return fh.read().replace("__LANG__", a.lang).encode("utf-8")
    state, stop = State(), threading.Event()
    if a.intake_goal is not None:
        state.intake_goal = (a.intake_goal, a.intake_margin)
    threading.Thread(target=orders, args=(a.capture, a.lang, state, stop), daemon=True).start()
    msg = a.message or a.capture + ".message.txt"
    threading.Thread(target=messages, args=(msg, state, stop), daemon=True).start()
    print(f"livepage: messages from {msg}", flush=True)
    threading.Thread(target=reader, args=(a.capture, state, stop), daemon=True).start()
    if a.table:
        threading.Thread(target=tables, args=(a.capture, a.lang, state, stop, a.intake_goal),
                         daemon=True).start()
    server = ThreadingHTTPServer(("127.0.0.1", a.port), handler(state, page))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{a.port}/"
    print(f"livepage: {url} on {a.capture}", flush=True)
    opened, told_band1, told_faults, told_damage = a.no_open, False, 0, False
    told_go = None
    try:
        while True:
            time.sleep(0.5)
            with state.lock:
                running = state.engine_since is not None
                b1at = state.wall(state.band1_at)
                go_t, go = state.go_at, state.wall(state.go_at)
                new = list(state.new_faults)
                dmg = state.damage_first
            if dmg and not told_damage:
                told_damage = True
                print(f"livepage: DAMAGED frames in the capture, the first: {dmg[1]}", flush=True)
            if running and not opened:
                webbrowser.open(url)
                opened = True
                print("livepage: the engine turns, the page opened", flush=True)
            if b1at and not told_band1:
                told_band1 = True
                print("livepage: band 1 learnt at "
                      + time.strftime("%H:%M:%S", time.localtime(b1at)), flush=True)
            if go and go_t != told_go:
                told_go = go_t
                print("livepage: the first stand may begin (the oil, band 1, the "
                      "converter's test), at "
                      + time.strftime("%H:%M:%S", time.localtime(go)), flush=True)
            for _, code, words in new[told_faults:]:
                print(f"livepage: a new fault P{code:04X} {words}", flush=True)
            told_faults = len(new)
    except KeyboardInterrupt:
        stop.set()
        server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
