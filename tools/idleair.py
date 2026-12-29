#!/usr/bin/env python3
"""Whether the ECU has learnt the idle's air: its idle regulator against a
band at every warm standing idle.

Written 24/12/2026 on *the owner's* word (the live page to say whether the
idle regulator is learnt -- "at the idle, the current value of the
correction, say under +-0.2" -- and the converter's Learn to carry it as a
third digit). After every write of the ECU the learnt idle air (VCDS 055.3,
the word `C4CE`) stands on its reset value and the idle regulator (055.2,
`CEA8`) carries the whole of it by itself, about -1.3 g/s on this engine;
the ECU then takes it over **512 counts an idle** (0.28 g/s) and the idle
arrives differently until it has (`ecu/README.md`, *The learnt idle air,
and what every write does to it*). This tool says where that stands, from
the two words the ECU sends: `0x6B6`'s page 2 on a `...-tel9` image,
`0x6B1`'s pages 1 and 2 on the images before it (`92` on).

**The rule** (`Track`; canfuel's converter keeps the same one from its
version 8.0, counting pages where this file counts seconds; Learn's last
digit there, the second of four from 9.0):

* **An idle** is the converter's own gate -- the car standing
  (`STANDSTILL_MMH`), the pedal at rest (`THROTTLE_REST`), the engine
  turning -- **with the A/C switched off** (`AC_ON`, the bit the ECU itself
  chooses its learnt cell by: with the A/C on the frame carries another
  cell, one that cannot go below its reset value, and the regulator then
  stands about -1.1 g/s off whatever was learnt). The idle ends at the frame that says so, not at the
  next page (the audit's A031.1). Everything below is read
  at such an idle alone; anywhere else the verdict stands as it was.
* **Fresh**: the learnt word exactly on its reset value (`RESET`), at the
  second page of an idle and later -- **not learnt**, whatever the
  regulator does. Only a write (or kept memory lost) leaves it there.
* **On an image that leaves another word behind a write** (release 18:
  `7800`, -1.1 g/s; `m59img.own_air()`, by the release 0x6B2 names) that
  word is **not learnt until an idle bears it out** (the audit's A029.4;
  the converter's Learn, to 9.1, calls it learnt at once): it may be right
  for the engine, so the ten seconds within the band are read on it as on
  any other word, and until they have run -- the word moved meanwhile or
  not -- the verdict is *not learnt*.
* **Settled and warm**: the idle has stood `SETTLE_S` (the ECU's own wait
  before it learns, 1,000 passes of 20 ms) and the coolant is at
  `WARM_RAW` or more (85.5 degC: the ECU learns above its byte 177).
  There the regulator reads what is left to learn, because the actuator
  takes the learnt word and the regulator in equal parts.
* **Learnt** once the regulator has stood within `LEARNT_BAND` of nought
  (0.20 g/s, the owner's figure) for `LEARNT_S`. **A silence is no
  evidence** (the audit's A030.4): behind more than `GAP_S` without a page
  both runs, this one and the next, begin anew.
* **Not learnt again** only once it has stood more than `UNLEARNT_BAND`
  **below** nought (0.55 g/s, two of the ECU's steps) for `UNLEARNT_S` of
  one idle. Below only: a load on the engine -- the clutch taking up, the
  steering, the radiator's fan (+0.2 g/s), the lights -- asks for more air
  and never for less; and for a whole minute, because after a drive the
  idle wants up to 0.5 g/s less air for its first minute than later.
* **Before any of that in a drive**, the verdict is *learnt*: the
  converter keeps nothing over the key, so a drive begins without
  evidence, and a figure that said "not learnt" until the first settled
  warm idle would say so through every short or cold drive and every drive
  with the A/C on. A learnt word that has moved off its reset value says
  the ECU has learnt at some time; `basis` tells the two apart for a
  reader ("word": not yet judged at an idle in this drive).

    python tools/idleair.py CAPTURE...          each capture: every judged stop, every change of the verdict, the verdict at its end
    python tools/idleair.py CAPTURE --now       one line: the verdict as the capture stands (one still being written is read to its last whole line); --lang cs: in Czech

A stop's line: when it began and how long the idle was judged, the coolant,
the regulator at the first judged page, its median and at the last, in g/s
as VCDS shows 055.2; the learnt word (055.3) as the stop found and left it;
the steps of 512 counts still to come by the stop's last ten seconds; the
verdict as the stop ended.

Read only. Standard library only."""
from __future__ import annotations

import argparse
import collections
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))
import busframes  # noqa: E402
import canlog  # noqa: E402
import m59img  # noqa: E402
import m59tel  # noqa: E402

#: ten pages of 400 ms: `92` to `161` have 23 longer silences in 278,000 pages at a standing idle, and
#: one verdict moves by them (`148`: learnt 7 s later)
GAP_S = 4.0
RESET = 0x8000            # the learnt word after a write, and the regulator at rest
G_S = 0.00054             # g/s a count, as VCDS shows 055.2 and 055.3 (m59tel._gs_signed)
STEP = 512                # what one idle adds to the learnt word at most (the image's word at 0x716E)
LEARNT_BAND = 370         # the regulator within this of nought: learnt (0.20 g/s)
UNLEARNT_BAND = 1024      # the regulator further below nought than this: not learnt (0.55 g/s, two steps)
SETTLE_S = 20.0           # an idle this old is read: the ECU's own wait (the image's word at 0x7172)
LEARNT_S = 10.0           # within the band this long: learnt
UNLEARNT_S = 60.0         # below the other this long, in one idle: not learnt
WARM_RAW = 178            # 0x288 b1, 85.5 degC: the ECU learns with its coolant byte over 177 (0x7170)
AC_ON = 0x01              # idle_c5's bit 0, 055.4's "A/C switched on": the frame carries the A/C's cell
STANDSTILL_MMH = 100      # the converter's gate (canfuel's config.h): 0x1A0's speed at rest
THROTTLE_REST = 38        # and 0x280's throttle byte at rest
SHOWN_S = 10.0            # the steps left are read off the regulator's mean of this long

#: why a page was not read at a settled warm idle, in the order they are tried
HOLDS = ("stopped", "moving", "pedal", "ac", "settling", "cold")


def g_s(counts):
    """Counts about nought as VCDS shows them, g/s."""
    return counts * G_S


def steps_left(counts):
    """How many of the ECU's steps of `STEP` until a regulator standing
    `counts` off nought is within `LEARNT_BAND`."""
    return max(0, math.ceil((abs(counts) - LEARNT_BAND) / STEP))


class Track:
    """The verdict, page by page. `learnt` is what the converter's Learn
    carries; `basis` says what it rests on: None nothing yet (no idle with
    the A/C off in this drive), "word" a learnt word off its reset value,
    "fresh" one on it or on the word the image leaves behind a write,
    "idle" a settled warm idle's regulator."""

    def __init__(self):
        self.rpm_q4 = 0
        self.throttle = 0
        self.speed_mmh = 0
        self.coolant = None           # 0x288 b1, raw
        self.c5 = None                # 0x6B1 carries it on another page than the words
        self.learnt = True
        self.basis = None
        self.own = RESET              # the word this image leaves behind a write (0x6B2's release)
        self.since = None             # this idle's first page
        self.inside = None            # the first page of the regulator's run within LEARNT_BAND
        self.below = None             # ... and of its run under -UNLEARNT_BAND
        self.hold = "stopped"         # why the last page was not judged; None: it was
        self.reg = self.word = None   # the last page's, counts about nought
        self.at = None                # its time
        self.recent = collections.deque()     # (t, regulator) judged, the last SHOWN_S
        self.changes = []             # (t, learnt, basis, regulator, word)

    # -- the bus
    def engine(self, rpm_q4, throttle):
        self.rpm_q4, self.throttle = rpm_q4, throttle
        if rpm_q4 == 0 or throttle > THROTTLE_REST:
            self._left("stopped" if rpm_q4 == 0 else "pedal")

    def speed(self, mmh):
        self.speed_mmh = mmh
        if mmh > STANDSTILL_MMH:
            self._left("moving")

    def temperature(self, raw):
        self.coolant = None if raw == 0xFF else raw

    def states(self, c5):
        """The idle's state byte by itself, 0x6B1's page 1: the A/C on ends the idle
        in hand here, not at page 2, which the adapter may lose (the audit's A032.2)."""
        self.c5 = c5
        if c5 & AC_ON and self.since is not None:
            self._left("ac")

    def image(self, release):
        self.own = m59img.own_air(release) or RESET

    # -- the rule
    def _set(self, learnt, basis, t):
        if learnt != self.learnt or basis != self.basis:
            self.changes.append((t, learnt, basis, self.reg, self.word))
        self.learnt, self.basis = learnt, basis

    def _left(self, hold):
        """The idle is over at the frame that says so, whether or not a page is
        heard before the next idle: a touch of the pedal between two pages, or
        in a hole of them, was not seen (the audit's A031.1). The verdict stays."""
        self.since = None
        self.recent.clear()
        self._unread(hold)

    def _unread(self, hold):
        self.hold, self.inside, self.below = hold, None, None
        return False

    def page(self, t, reg, word, c5=None):
        """The regulator and the learnt word as a page brings them (raw
        words), `c5` the idle's state byte where the same page has it.
        True where the page was read at a settled warm idle."""
        if c5 is not None:
            self.c5 = c5
        if self.at is not None and t - self.at > GAP_S:
            self.inside = self.below = None         # nothing was heard: neither run goes on through it
        self.reg, self.word, self.at = reg - RESET, word - RESET, t
        hold = ("stopped" if self.rpm_q4 == 0 else
                "moving" if self.speed_mmh > STANDSTILL_MMH else
                "pedal" if self.throttle > THROTTLE_REST else
                "ac" if self.c5 is None or self.c5 & AC_ON else None)
        if hold:
            self._left(hold)
            return False
        first = self.since is None
        if first:
            self.since = t
        if word == RESET:
            # the first page of an idle may still carry the copy the last
            # drive left (the ECU makes it anew once the crank turns)
            if not first:
                self._set(False, "fresh", t)
            return self._unread("settling")
        if word == self.own and self.basis in (None, "word"):
            if not first:
                self._set(False, "fresh", t)    # the image's own word: not borne out yet
        elif self.basis is None:
            self._set(self.learnt, "word", t)
        if t - self.since < SETTLE_S:
            return self._unread("settling")
        if self.coolant is None or self.coolant < WARM_RAW:
            self.recent.clear()
            return self._unread("cold")
        self.hold = None
        self.recent.append((t, self.reg))
        while t - self.recent[0][0] > SHOWN_S:
            self.recent.popleft()
        # the two runs: the converter keeps the one its verdict waits for
        if abs(self.reg) <= LEARNT_BAND:
            if self.inside is None:
                self.inside = t
            if t - self.inside >= LEARNT_S:
                self._set(True, "idle", t)      # learnt, or "learnt" borne out
        else:
            self.inside = None
        if self.reg < -UNLEARNT_BAND and self.learnt:
            if self.below is None:
                self.below = t
            if t - self.below >= UNLEARNT_S:
                self._set(False, "idle", t)
                self.below = None
        else:
            self.below = None
        return True

    # -- for a reader
    def settled(self):
        """The regulator's mean over the last `SHOWN_S` of the settled warm
        idle in hand, counts about nought; None outside one."""
        if self.hold is not None or not self.recent:
            return None
        return sum(v for _, v in self.recent) / len(self.recent)

    def state(self):
        """What a page shows: the verdict and its basis, the regulator and
        the learnt word in g/s, whether that word is the one a write leaves
        (`reset`), why the idle is not being read (`hold`),
        the steps left by the settled regulator (None where it is not
        being read)."""
        mean = self.settled()
        return {"learnt": self.learnt, "basis": self.basis, "hold": self.hold,
                "reset": self.word is not None and self.word + RESET in (RESET, self.own),
                "reg": None if self.reg is None else round(g_s(self.reg), 2),
                "word": None if self.word is None else round(g_s(self.word), 2),
                "settled": None if mean is None else round(g_s(mean), 2),
                "steps": None if mean is None else steps_left(mean),
                "step": round(g_s(STEP), 2), "band": round(g_s(LEARNT_BAND), 2)}


def feed(track, t, f):
    """One frame of the capture into `track`; True, False where it was a
    page with the two words (`Track.page()`'s answer), None for any other."""
    d, cid = f.data, f.can_id
    if cid == 0x280 and len(d) >= 8:
        track.engine(d[2] | d[3] << 8, d[5])
    elif cid == 0x1A0 and len(d) >= 4:
        if d[1] & 0x40 and not d[1] & 0x03:
            track.speed((d[2] | d[3] << 8) * 5)
    elif cid == 0x288 and len(d) >= 2:
        track.temperature(d[1])
    elif cid == m59tel.CAN_ID3 and len(d) == 8:
        said = m59tel.status6(d)
        if said and said["whole"]:
            track.image(said["release"])
    elif cid == busframes.REST and len(d) == 8:
        if d[0] >> 4 == 2:              # the page with the idle's cells
            two = busframes.fields_of(cid, d)[3]
            return track.page(t, two["idle_reg"], two["idle_learnt"], two["idle_c5"])
    elif cid == m59tel.CAN_ID2 and len(d) == 8:
        _, _, fields = m59tel.decode2(d)
        if "idle_c5" in fields:
            track.states(fields["idle_c5"])
        if "idle_reg" in fields:
            return track.page(t, fields["idle_reg"], fields["idle_learnt"])
    return None


def frames(path):
    """(seconds from the capture's first frame, frame) of a `_z1` capture,
    the adapter's clock unwound as `canlog.parse_file()` unwinds it; one
    line at a time, so a capture still being written is read to its last
    whole line and a long one costs no memory."""
    offset, prev, t0 = 0, None, None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for f in canlog.iter_frames(fh):
            if f.ts_ms is None:
                raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs "
                                 "can be read for this")
            if prev is not None and f.ts_ms < prev:
                offset += canlog.TIMESTAMP_WRAP_MS
            prev = f.ts_ms
            if t0 is None:
                t0 = f.ts_ms
            yield (f.ts_ms + offset - t0) / 1000.0, f


Stop = collections.namedtuple(
    "Stop", "t0 judged coolant first median last word0 word1 steps learnt basis")


def walk(path):
    """(the track at the capture's end, [Stop], the pages read): every
    stretch of a settled warm idle that was judged, by `Track`."""
    track, stops, pages = Track(), [], 0
    cur = None                      # the stop in hand: [since, [(t, reg)], word0, coolant]

    def close():
        nonlocal cur
        if cur is not None and cur[1]:
            regs = [v for _, v in cur[1]]
            tail = [v for t, v in cur[1] if t >= cur[1][-1][0] - SHOWN_S]
            stops.append(Stop(cur[0], cur[1][-1][0] - cur[1][0][0], cur[3],
                              regs[0], statistics.median(regs), regs[-1], cur[2], cur[4],
                              steps_left(sum(tail) / len(tail)), cur[5], cur[6]))
        cur = None

    for t, f in frames(path):
        got = feed(track, t, f)
        if got is None:
            continue
        pages += 1
        if cur is not None and track.since != cur[0]:
            close()
        if got:
            if cur is None:
                cur = [track.since, [], track.word, track.coolant, None, None, None]
            cur[1].append((t, track.reg))
            cur[4], cur[5], cur[6] = track.word, track.learnt, track.basis
    close()
    return track, stops, pages


WORDS = {"en": {True: "learnt", False: "learning"}, "cs": {True: "naučeno", False: "učí se"}}
#: the verdict's line, in the two languages a session at the car uses
LINE = {
    "en": {"none": "no page of the idle's cells in the capture",
           None: " (nothing read yet: no idle with the A/C off)",
           "word": " (not judged at an idle yet: the learnt word has moved)",
           "fresh": " (the learnt word was the one a write leaves)",
           "now": "; regulator {reg:+.2f} g/s, learnt {word:+.2f} g/s",
           "steps": "; settled {settled:+.2f} g/s, {steps} step(s) of {step:.2f} g/s left",
           "hold": "; not being read ({hold})",
           "holds": {"stopped": "engine stopped", "moving": "moving", "pedal": "pedal",
                     "ac": "the A/C on", "settling": "settling", "cold": "cold"}},
    "cs": {"none": "v záznamu není žádná stránka s buňkami volnoběhu",
           None: " (zatím nic nečteno: žádný volnoběh s vypnutou klimou)",
           "word": " (na volnoběhu zatím neposouzeno: naučená hodnota už není nulová)",
           "fresh": " (naučená hodnota byla ta, kterou nechává zápis)",
           "now": "; regulátor {reg:+.2f} g/s, naučená hodnota {word:+.2f} g/s",
           "steps": "; ustáleno {settled:+.2f} g/s, zbývá kroků po {step:.2f} g/s: {steps}",
           "hold": "; nečte se ({hold})",
           "holds": {"stopped": "motor stojí", "moving": "jízda", "pedal": "plyn",
                     "ac": "klima zapnutá", "settling": "ustálení", "cold": "studený motor"}},
}


def verdict(track, lang="en"):
    """The verdict in a line, as the capture stands."""
    words = LINE[lang]
    if track.at is None:
        return words["none"]
    s = track.state()
    out = WORDS[lang][s["learnt"]] + words.get(s["basis"], "")
    out += words["now"].format(**s)
    if s["steps"] is not None:
        out += words["steps"].format(**s)
    elif s["hold"]:
        out += words["hold"].format(hold=words["holds"][s["hold"]])
    return out


def report(path, out=sys.stdout):
    track, stops, pages = walk(path)
    print(f"{os.path.basename(path)}: {pages} pages of the idle's cells", file=out)
    if not pages:
        return track
    for s in stops:
        print(f"  stop at {s.t0:6.0f} s, judged {s.judged:5.0f} s, coolant "
              f"{s.coolant * 0.75 - 48:3.0f} C: regulator {g_s(s.first):+.2f} / {g_s(s.median):+.2f} / "
              f"{g_s(s.last):+.2f} g/s (first / median / last), learnt {g_s(s.word0):+.2f} -> "
              f"{g_s(s.word1):+.2f} g/s, {s.steps} step(s) left: "
              f"{WORDS['en'][s.learnt]}{'' if s.basis == 'idle' else ' (' + str(s.basis) + ')'}",
              file=out)
    if not stops:
        print("  no settled warm idle with the A/C off: nothing judged", file=out)
    for t, learnt, basis, reg, word in track.changes:
        print(f"  at {t:6.0f} s: {WORDS['en'][learnt]} ({basis}), regulator {g_s(reg):+.2f} g/s, "
              f"learnt {g_s(word):+.2f} g/s", file=out)
    print(f"  at the end: {verdict(track)}", file=out)
    return track


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("capture", nargs="+", help="a _z1 capture with 0x6B6 or 0x6B1")
    ap.add_argument("--now", action="store_true",
                    help="one line a capture: the verdict as it stands")
    ap.add_argument("--lang", choices=("en", "cs"), default="en",
                    help="--now's line in English or Czech (default en)")
    a = ap.parse_args(argv)
    for path in a.capture:
        if a.now:
            track = Track()
            for t, f in frames(path):
                feed(track, t, f)
            print(f"{os.path.basename(path)}: {verdict(track, a.lang)}")
        else:
            report(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
