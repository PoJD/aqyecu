#!/usr/bin/env python3
"""The ECU's own frames, 0x6B0 and 0x6B1, read from a capture.

Written 18/12/2026 with the recipe that makes the engine ECU send it
(`ecu/m59img.py`, the recipes ending in `-tel` and `-tel2`; `ecu/README.md`,
*The ECU's own figures on the bus*). The frame's bytes are described once, in
`ecu/m59tel.py`'s `LAYOUT`, and this tool reads them through it: nothing
about the frame is written down a second time here. **The second frame,
0x6B1** (a recipe ending in `-tel3`, `-tel4`, `-tel5`, `-tel6`, `-tel7` or `-tel8`; `92` on; `LAYOUT2`),
is read the same way -- *The second frame*, below. **The frames made anew,
0x6B4, 0x6B5 and 0x6B6** (a recipe ending in `-tel9`; `ecu/frames.md`,
23/12/2026), stand in the place of all three: `busframes.py` gives their
cells the names below, so everything here reads a capture of either kind,
and `--dump` prints theirs as the ECU holds them, nothing reckoned.

**What the frame is.** Eight bytes, one frame for each of the ECU's own
bursts (0x280, 0x288, 0x480, 0x488: every 10 ms), sent about 5 ms after
the burst before the engine starts -- on `...-tel` then alone (`89`) --
and from `...-tel2` at the start of the running engine's next pass. b0 is the ECU's burst counter, 0 to 15; its two low bits name
the page, so each page comes every 40 ms:

    page 0   the last roughness of cylinders 1 and 3 (VCDS 202), a status
             byte, the load `A6`, the time in the ECU's pass at the request
    page 1   the roughness of cylinders 4 and 2, the altitude factor
             (006.4), the two adaptations (032.1, 032.2)
    page 2   the knock control's retard, cylinder by cylinder (020), the
             lambda controller (033.1), the front probe (033.2)
    page 3   the misfires the ECU counts on each cylinder (what 015 and
             016 would show, and the car refuses), the lambda controller,
             the rear probe (036.1)

**What is read from it.**

* **what the adapter caught** -- by the frame's own counter (a step of
  more than one is frames lost; none is a frame sent twice) and against
  0x280, of which the adapter loses about 6 % itself (so the share
  against it reads high; the counter's does not); and **when the frame was
  sent**: milliseconds after the ECU's burst on the adapter's clock, and
  page 0's own time in the pass. Before the start the rule is 4.9 to
  5.4 ms after the send routine's call; with the engine running the
  frame is asked for at the pass's start (the time reads 0, or negative
  in a pass the ECU started early). A frame within 2 ms of a burst is
  one the adapter mostly loses.
* **the roughness, one value an evaluation.** The ECU evaluates the four
  cylinders together once in 720 degrees and the status byte counts the
  evaluations (0 to 7): a frame that shows the count it showed before
  carries the same four values again and is not taken twice. Page 1 has
  no count of its own and goes by page 0's last; the pair it gave in the
  frame before is not taken again under the next count (the count stepped
  between the two pages). Above about 3,000 rpm an evaluation is shorter than a page's 40
  ms, and the count's steps say how many went unseen. The unit is the
  threshold map's: a warm idle with the crank wheel learnt counts a
  misfire at 4 to 5.
* **the misfires by cylinder**, as rises of the ECU's four counts. The
  ECU clears them every 1,000 crank revolutions: a count that reads less
  than before was cleared, and what it shows then is taken as counted
  since (a floor). What stood in the counts at the first frame is not a
  rise.
* **the knock control's retard by cylinder**: the largest, in degCA, and
  its rises -- one knock is one step up, as `knockscan.py` counts 020.
* **the lambda controller**, the two probes, the altitude factor, the
  adaptations; how long misfire detection was counting (014.4); when the
  crank wheel's band 1 was learnt (204.1).

**The cylinders are the ECU's own**: the roughness words, the counts and
the retard's slots stand in the order 1, 3, 4, 2 in its memory (read in
its code, `ecu/README.md`), and are printed here as 1, 2, 3, 4. No
camshaft's mark is needed, and the mark can be checked against them.

**Against VCDS** (`--vcds`): the frame's cells are the ones VCDS shows --
202's four fields the four roughness words' high bytes, 020's the four
retards (fields 1 to 4 are cylinders 1, 3, 4, 2), 033.1 the lambda
controller's high byte, 033.2 and 036.1 the two probes, 032's two the
adaptations, 006.4 the altitude factor, 014.4 the counting bit, 204.1's
fifth digit from the right the band's -- so a log beside the capture
checks the frame field by field. A sample of VCDS **agrees** when its
value is one the frame showed within `WINDOW_S` of it (for the
controller and the probes, which move between two frames: between the
smallest and the largest it showed, and their median difference from
the frame at the same moment within `MEDIAN_COUNTS`), and a field agrees
with `AGREES` of its samples; beside each stands what a wrong moment of
the same log gives, the share chance alone reaches. **A log is set on the capture by
its own values** where a field of it moves (202, 033, 036: the offset at
which most samples agree, searched over the whole capture), else by its
header's clock against a log that was, else by engine speed
(`cutscan.align`: a driving log), or by `--offset`.

**Against what the bus said before it** (`--bus`): the two readings the
project made without the frame, held to it. *The names*: every standing
idle `cylscan.py` reads, its cylinders named by the camshaft's mark,
against the ECU's own -- the cylinder its roughness words call the
roughest against the one the mark's deviation calls the weakest, and
the ECU's cylinder counter, frame by frame, against the cylinder the
mark gives the stroke under way (a constant step between the two, in
the firing order, is the counter's lag behind the stroke `cylscan.py`
dates; the same step in every run and every capture holds the mark to
the ECU stroke by stroke). *The pulls*: every pull `knockbus.py` finds,
its retard from b4 - b1 in bits (about degCA), against the frame's four
retards in degCA and the cylinder that carries the largest -- the name
the bus alone never had. The roughest and the weakest are printed side
by side and decide nothing: at a standing idle the ECU's roughness hardly
tells the four apart (202 on 17/12: 1 -0.6, 2 -1.7, 3 -0.7, 4 -0.6). The
counter decides: exit 1 when its step is not one step in a named run, or
not the same in every run. The step is read in the first `STEP_SPAN` of
each stroke: the counter turns to the next cylinder at about 0.8 of the
span `cylscan.py` dates (`90`, `91`: step 0, the mark's own cylinder, in
99 % of those frames in all four runs -- the mark holds).

**The lambda loop** (`--lambda`): the controller's whole word comes on
pages 2 and 3, every 10 or 30 ms, and the front probe on page 2 every
40 ms -- finer than the loop's own update, which VCDS's 0.9 s never
was. At every standing idle: the ramp's step and how often it is taken
(an update every 10 ms on `91`), the jump, the half cycles each way,
the peaks, the gas's time (the controller crossing its median to the
next jump) and the probe's crossing to the jump, each side apart; the
controller's median and detrended sd, the probes' medians. A run with
under `LOOP_JUMPS_MIN` jumps a minute is the open loop of a cold engine.
**On a capture with 0x6B3 the probe's crossing to the jump is read at
every conversion** (21/12/2026): of the jumps seen between two frames one
pass apart, the time from the first conversion on the new side to the
jump -- to a pass where page 2 gave 40 ms -- and how often the probe
stood back on the old side when the jump came (the next cylinder's gas;
the hold runs on through it).

**The knocks, by gear** (`--knocks`, 19/12/2026, the owner's question:
cylinder 2's retard about 5,000 rpm -- at which engine speed, in which
gear?): every rise of the four retards with its cylinder, its size,
engine speed, the load `A6` of that moment (page 0), the gear
(`knockbus.gear_of()`) and how long the plate had been open; then the
seconds of full throttle and the knocks by the spark map's row and gear
(`knockbus.GEAR_BANDS`). **A rise is a stored retard put back, and no
knock, when a step of it is given back within `PUT_BACK_S`**: a knock's
step comes back after 1.7-2.4 s (`91`; the code's 2.1-2.5, ecu/README.md,
*Knock control*), a value put back on entering a region of the knock
map -- 5,000 rpm is one's edge -- every 0.2-0.5 s. A retard that goes
to nought at once is the load gone, and says nothing of what it was.
**And by its size and the load** (22/12/2026, the owner's word after
`103`: 29 knocks booked where the frames hold six): a knock from nought
is one step, 3.0 or 4.5 degCA (`KNOCK_STEPS`), with the control already
working -- the load `A6` at `KNOCK_LOAD` or over on every frame of page
0 in the `KNOCK_ON_S` before; any other rise from nought is a region's
value come back whole or as the load passed the gate. On a retard
already held a step or less is a knock (a step cut at the limit), more
a value put back. A knock in the first `KNOCK_ON_S` over the gate is
booked as a value put back: the two are not told apart there. Two
steps from nought over frames the adapter lost (`KNOCK_GAP_S`) are two
knocks, one rise here.
**With 0x6B1 the intake air stands beside each knock** (21/12/2026, the
owner's question: is the knock about 5,000 rpm still too much?), and the
full-throttle seconds and knocks at `INTAKE_RPM` by the intake air's band
(`INTAKE_BANDS`): on the six frame captures on `wot4` the rate there
rose about threefold from one band to the next (`refuted.md` D21, *The knock
by the intake air*).

**The front probe at every conversion** (`--probe`, 21/12/2026; a recipe
ending in `-tel7` or `-tel8`, ecu/README.md, *The front probe at every conversion*):
0x6B3, sent once in 40 ms with the engine running, holds the front
probe's byte at the last six of the ECU's passes -- the probe is
converted once in 10 ms, and page 2 above carries one conversion in
four -- with the A/D scan's place and the cylinder counter
(`m59tel.decode_probe`). `read_probe()` reads the frames,
`probe_ring()` numbers their passes and `probe_samples()` dates each by
its conversion: a frame four bursts after the one
before shares its first two samples with that one's last two and gives
four new ones, so a frame lost costs two passes and not six. **The
frame's counter turns at sixteen** (`PROBE_COUNTER`; the ECU's burst
counter counts 0 to 15), so the passes are numbered by its step and the
adapter's clock, whole turns from the clock. The report
says how many frames follow, the samples a second, the scan's place and
the probe's age at the frame's pass, and whether the frame's last sample
is page 2's of the same burst.

**The second frame, 0x6B1** (19/12/2026, the owner's question: can a
recording do without VCDS altogether?). Sent straight after 0x6B0 with
the same counter, its low three bits the page: the air, the plate and
the spark every 40 ms (003), the supply and the intake air (004), the
idle regulator, the learnt idle air and the idle's states (055, 056),
014.3's sum, the knock sensors' levels (026), the lambda loops' states
(030) and the rear loop's integrator (037.3), the tank's venting (070),
the probes' heaters (041), readiness (100) -- and **the fault memory,
one record a frame**. The report says what the adapter caught of it,
how many of its frames stand straight behind the 0x6B0 of their burst,
and each cell's range in VCDS's unit; `--vcds` holds its cells to
VCDS's fields beside the first frame's (070.4 and 100.3 are not held:
070.4's text reads two cells the frame does not carry, and no log of
100 is kept to say how 100.3 is printed -- 100.1 and 100.4 are taken
as eight binary digits); `--dump --second` prints its frames.

**The fault memory** (`--faults`, and in the report): what the fault
page showed, as VCDS words it -- the P-code from the ECU's own table,
sporadic or present, pending or confirmed, how often it was filed
(`m59tel.fault_text`; `ecu/README.md`, *A second frame, 0x6B1*) --
**and the code in words** (`faultwords.py`: this project's own line for
each of the 99 codes the ECU's table holds, kept with the tool, no
network and no VCDS asked; VCDS's own text beside it for a code it has
read off this car). **A
record is taken when two frames running that show it agree**, and so
is the number of records: the ECU may file a fault while the page reads
it. Every change is printed with its second -- a record filed, one
whose state changed, the memory cleared. **A record comes in three
frames running** -- the record, its first filing, its last -- and the
whole list round in 240 ms a record, 7.2 s at most. *It reads; nothing
in the frame clears a fault.*

**What dates a fault** (the owner's question, 19/12: VCDS shows no
time). The ECU files a record whole inside one call (`0x033A0`: the
entry's byte last, then the list's end moved; `ecu/README.md`), at the
first failed test's end -- a pending fault too, before any lamp -- and
the fault page reads the list at the start of a pass, every 80 ms, the
number of records in every one of them. So **a fault filed during a
capture is dated between two fault pages the adapter caught**: 80 ms
where it caught both, a few tenths of a second where it lost some
(`--faults` prints the window and the engine speed), on the clock
every other frame of the capture has. The same for a record that turns
sporadic, present again or confirmed. **What the memory held at the
capture's first fault page, and a fault filed on a drive nobody
captured, are dated by the ECU's own time** (built into `-tel3`
19/12): the record keeps the ECU's running time -- a count every six
minutes -- at its first filing and at its last, with two cells its
entry names (for most the engine speed, then the load or the coolant),
and the frame carries them and the running time as it stands. `--faults`
prints each as hours of the ECU's running and how long before the
capture's end; `--image ORIGINAL` (the ECU's original image, never in
the repository) names and scales the two cells, raw without it.

**A clearing over CAN.** The same image clears the fault memory on a
frame from the bus (`tools/ecuclear.py` sends it; ecu/README.md, *The
fault memory cleared over CAN*), and the fault page with no record
carries how often that has run since the ignition came on. `--faults`
prints every step of that count with its second (`clear_log()`), so a
clearing of an empty memory shows too; nothing is printed while the
count stood at nought.

**Held to VCDS's readings** (`--faults --vcds LOG...`, the owner
19/12/2026: the faults both ways, as the new fields are). `vcds_log.py`
reads the engine's fault memory before and after every log and saves
each reading beside it; with the session's logs given, every such
reading is set on the capture by its log (the two files' clocks) and
held to what the fault page showed then -- from 45 s before the file
was written, for VCDS reads first, to 10 s after: **it agrees when a
memory the page showed in that time is the one VCDS names**, the same
number of records, the same codes by VCDS's five-digit numbers. Exit 1
unless one reading at least was held and every one held agrees
(`faults_against_vcds()`); `aftercapture.py` runs it with the session's
logs.

**VCDS's own words.** A code's text is taken from the fault readings
VCDS saved off this car (`test/fixtures/vcds`, `vcds_texts()`); a
code it never read there has none. **`--labels FILE`** (else the
environment's VCDS_LABELS, else a VCDS install on this machine;
`vcdslabels.py`) puts the name and the specification of VCDS's label
beside each field the frames carry, in the report and under `--vcds`
-- the reader's own copy, never the repository's, and nothing changes
without one. **Where the label names another cylinder than the ECU's
code (022 / 023) the line says so and the code's name stands.**

What it cannot say: anything the adapter lost; an evaluation between two
frames of a page; the threshold a roughness was compared with (the map's
value is not in the frame); a fault's freeze frame (the frame carries
the P-code, the record's states and what its filings stored alone).

    python tools/ecuframe.py FILE...             what was caught, when it was sent, every figure
    python tools/ecuframe.py --minutes FILE...   minute by minute
    python tools/ecuframe.py --dump [--second] FILE [--page N] [--from S] [--to S]
                                                 the frames themselves, decoded
                                                 (--second: 0x6B1's)
    python tools/ecuframe.py --faults [--image ORIGINAL] [--vcds LOG...] FILE...
                                                 the fault memory by 0x6B1's fault
                                                 page: every record, every change,
                                                 each record's filings by the ECU's
                                                 own running time
    python tools/ecuframe.py --bus FILE...       against the mark's names and
                                                 knockbus.py's pulls
    python tools/ecuframe.py --knocks FILE...    every knock by cylinder, engine speed,
                                                 load and gear; by the spark map's row;
                                                 by the intake air
    python tools/ecuframe.py --probe FILE...     0x6B3, the front probe at every
                                                 conversion (`...-tel7`); exit 1 without it
    python tools/ecuframe.py --lambda [--pieces MIN] FILE...
                                                 the lambda loop at every standing
                                                 idle, update by update (with 0x6B3
                                                 the probe's crossing to a pass)
    python tools/ecuframe.py FILE --vcds LOG... [--offset S...]
                                                 the frame against VCDS, field by field;
                                                 exit 1 unless every field agrees
    python tools/ecuframe.py FILE [--vcds LOG...] --labels LABEL
                                                 VCDS's label for each field beside the
                                                 tool's own name: the reader's own copy,
                                                 never the repository's (`vcdslabels.py`;
                                                 else $VCDS_LABELS, else a VCDS install);
                                                 without one nothing changes, and where
                                                 it names another cylinder than the ECU's
                                                 code the code is trusted

A capture still being written reads as far as it goes, so the same
commands serve at the car.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import errno
import functools
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "ecu"))
import busframes  # noqa: E402
import canlog  # noqa: E402
import faultwords  # noqa: E402
import m59tel  # noqa: E402
import readiness  # noqa: E402
import vcdslabels  # noqa: E402

CAN_ID = m59tel.CAN_ID
#: The second frame (a recipe ending in -tel3, -tel4, -tel5, -tel6, -tel7 or -tel8): the same counter,
#: eight pages.
CAN_ID2 = m59tel.CAN_ID2
#: The registered captures whose 0x6B1 is `...-tel3`'s: its b6 is the
#: last cylinder's ignition byte, which at a standing idle (the spark
#: fired by time) is not 003.4 -- `94`: 1.4 deg over VCDS's on the same
#: seconds. From `...-tel4` (`96` on) it is 003.4 as VCDS shows it
#: (`m59tel.tel4`; `changecheck.held_to_vcds`). No reader goes by this
#: list or a file's name: `telemetry()` and `spark_as_vcds()` below.
TEL3 = ("92", "93", "94", "95")
#: The ECU's own image each capture's frames came from, by the first
#: capture of each (`89` `...-tel`, `90` `...-tel2`, `92` `...-tel3`, `96`
#: `...-tel4`; none before `89`) -- the compatibility table of the
#: registered captures, found by their bytes (`capture_id`), never by a
#: file's name (the audit's A012.3).
TELEMETRY = (("89", "tel"), ("90", "tel2"), ("92", "tel3"), ("96", "tel4"))
#: The versions whose 0x6B1 b6 is 003.4 as VCDS shows it.
SPARK_AS_VCDS = ("tel4", "tel5", "tel6")
#: From 20/12/2026 every image written sends `...-tel4`'s frames or later
#: (`cyl2860-...-tel4` at 04:14), and `usbtin_capture.py` notes the
#: laptop's clock in every capture from the same day
#: (`canlog.host_clock()`): a capture with that line and no 0x6B2 is
#: `...-tel4`'s. An image written with older frames needs a line here.
CLOCKED = ("2026-12-20", "tel4")
#: `...-tel5`'s status, before the start alone (`m59tel.status3`): b0's
#: high nibble is the code's version, 5 -- a capture that holds it says
#: which image sent it. `...-tel6`'s (`m59tel.status6`), the format 6,
#: before the start and with the engine running, locked once the crank
#: has turned.
CAN_ID3 = m59tel.CAN_ID3
#: The front probe at every conversion (`...-tel7`, `m59tel.build_ring`):
#: the engine running alone, a frame in 40 ms that holds the probe at the
#: last six passes.
CAN_ID4 = m59tel.CAN_ID4
PASS_S = 0.010
#: The registered captures' sizes and SHA-256 (`fixturesummary.py`).
SUMMARY = os.path.join(HERE, "..", "test", "fixtures", "summary.json")
#: 0x6B1 is asked for straight after 0x6B0: on the bus it stands within
#: this of the 0x6B0 of its burst (a frame lasts a quarter of a
#: millisecond; the adapter's clock counts whole ones).
PAIR_S = 0.004
#: The first frame of the ECU's burst; the adapter catches about 94 % of it
#: (canfuel's `busload.py --catch`), the most of the four.
BURST_ID = 0x280
#: Two frames this far apart are a gap (the ignition off, the frame not
#: sent), not frames lost: the counter turns over in 160 ms.
GAP_S = 0.1
#: The counter's steps at a batch of four evaluations: `CBAD` bits 5-3.
BATCHES = 8
#: Page 1 goes by page 0's count while page 0 is this fresh.
FRESH_S = 0.06
CYLINDERS = (1, 2, 3, 4)
#: `--dump`: the figures that stand either side of nought.
SIGNED = {"rough", "lambda", "adapt_add", "adapt_mul"}

#: `--vcds`: a sample of VCDS may read what the frame showed this long
#: before it to this long after (a page comes every 40 ms, an evaluation
#: lasts 150 ms at the idle, and VCDS stamps a sample when it has it).
WINDOW_S = 0.12
#: ... and, for a field that falls short, the wider window printed beside.
WIDE_S = 0.3
#: A field agrees with this share of its samples -- and, a cell that moves
#: between two frames, with its median difference within this many counts.
AGREES = 0.9
MEDIAN_COUNTS = 1.5
#: A log is set by its own values when this share agrees at the best offset,
#: and that is this much more than agrees elsewhere in the log (a field
#: that seldom moves -- 020 on a drive -- agrees nearly anywhere).
SET_BY_VALUES = 0.8
STANDS_OUT = 0.15
#: The search's grid (a page's period) and the samples it takes of a field.
GRID_S = 0.04
SEARCH_SAMPLES = 60
#: "What chance gives": the same samples this far from where they belong.
ELSEWHERE_S = (7.3, -9.1, 13.7)


def _steps(step, zero=0):
    """VCDS's text -> whole counts of `step`."""
    return lambda text: round(float(text) / step) + zero


def _state(word):
    return lambda text: int(text.strip().lower().startswith(word))


#: (VCDS group, field 1-4) -> (the frame's field, what it is, VCDS's text
#: -> counts, the frame's raw value -> the same counts, held). `held`: the
#: cell keeps a value between two frames, so a sample must equal one the
#: frame showed; otherwise it lies between two. 202 shows 1.82 a count
#: (-3.6, -1.8, 0.0, 1.8, 3.6, 5.5 in the logs of 17/12).
VCDS_CELLS = {
    ("202", 1): ("rough1", "cylinder 1's roughness", _steps(1.82), lambda v: v >> 8, True),
    ("202", 2): ("rough2", "cylinder 2's roughness", _steps(1.82), lambda v: v >> 8, True),
    ("202", 3): ("rough3", "cylinder 3's roughness", _steps(1.82), lambda v: v >> 8, True),
    ("202", 4): ("rough4", "cylinder 4's roughness", _steps(1.82), lambda v: v >> 8, True),
    ("020", 1): ("retard1", "cylinder 1's retard", _steps(0.75), int, True),
    ("020", 2): ("retard3", "cylinder 3's retard", _steps(0.75), int, True),
    ("020", 3): ("retard4", "cylinder 4's retard", _steps(0.75), int, True),
    ("020", 4): ("retard2", "cylinder 2's retard", _steps(0.75), int, True),
    # 022 shows slots 0 and 1, 023 slots 2 and 3 (ecu/README.md, *Knock
    # control*): cylinders 1 and 3, 4 and 2 -- not 1 and 2, 3 and 4 as
    # VCDS's label has them. The code is trusted (the owner, 17/12/2026).
    ("022", 3): ("retard1", "cylinder 1's retard", _steps(0.75), int, True),
    ("022", 4): ("retard3", "cylinder 3's retard", _steps(0.75), int, True),
    ("023", 3): ("retard4", "cylinder 4's retard", _steps(0.75), int, True),
    ("023", 4): ("retard2", "cylinder 2's retard", _steps(0.75), int, True),
    ("033", 1): ("lambda", "the lambda controller", _steps(100 / 128),
                 lambda v: (v >> 8) - 128, False),
    ("033", 2): ("front", "the front probe", _steps(0.005), lambda v: v - 38, False),
    ("036", 1): ("rear", "the rear probe", _steps(0.005), lambda v: v - 38, False),
    ("037", 2): ("rear", "the rear probe", _steps(0.005), lambda v: v - 38, False),
    ("032", 1): ("adapt_add", "the additive adaptation", _steps(100 / 128),
                 int, True),                 # a signed byte, as decode() gives it
    ("032", 2): ("adapt_mul", "the multiplicative adaptation", _steps(100 / 128),
                 lambda v: v - 128, True),
    ("006", 4): ("altitude", "the altitude factor", _steps(100 / 128),
                 lambda v: v - 128, True),
    ("014", 4): ("counting", "misfire detection counting", _state("aktiv"), int, True),
    ("204", 1): ("band1", "the crank wheel's band 1 learnt",
                 lambda text: int(text.strip()[-5] == "1"), int, True),
}


def _digits(first, count):
    """VCDS's binary digits `first` on, `count` of them, as a number."""
    def read(text):
        text = text.strip()
        if len(text) < first + count:
            raise ValueError(text)
        return int(text[first:first + count], 2)
    return read


def _on(text):
    """041.2 / 041.4: `kattop1zap` (the owner's Czech label) or `... ON`."""
    text = text.strip().lower()
    if not text:
        raise ValueError(text)
    return int(text.endswith(("zap", "on", "ein")))


def _hundredths(name):
    return lambda v: round(100 * m59tel.scaled2(name, v))


#: The same for the second frame, 0x6B1 -- a list, for a field of VCDS's
#: may be made of two cells (030.1's first digit is the heater's state,
#: its other two the loop's): (group, field, the frame's field, what it
#: is, VCDS's text -> counts, the raw value -> the same counts, held).
#: The scales are each handler's in bank B (`m59tel.SCALE2`); `idle_state`,
#: `loop1`, `loop2`, `heat1` and `heat2` are `_derived()`'s. A cell VCDS
#: shows in hundredths of a g/s is counted in those; the others in the
#: cell's own counts.
VCDS_CELLS2 = (
    ("003", 2, "air", "the air", _steps(0.01), _hundredths("air"), False),
    ("002", 4, "air", "the air", _steps(0.01), _hundredths("air"), False),
    ("003", 3, "plate", "the throttle plate", _steps(0.434), int, False),
    ("003", 4, "spark", "the spark",
     lambda text: 96 - round(float(text) / 0.75), int, False),
    ("004", 2, "supply", "the supply", _steps(0.07), int, False),
    ("004", 4, "intake", "the intake air", _steps(1.5, 32), lambda v: v >> 1, True),
    ("006", 3, "intake", "the intake air", _steps(1.5, 32), lambda v: v >> 1, True),
    ("055", 2, "idle_reg", "the idle regulator", _steps(0.01),
     _hundredths("idle_reg"), False),
    ("056", 3, "idle_reg", "the idle regulator", _steps(0.01),
     _hundredths("idle_reg"), False),
    ("055", 3, "idle_learnt", "the learnt idle air", _steps(0.01),
     _hundredths("idle_learnt"), False),
    ("055", 4, "idle_state", "the idle's states", _digits(1, 3), int, True),
    ("056", 4, "idle_state", "the idle's states", _digits(1, 3), int, True),
    ("056", 2, "idle_set", "the idle speed asked for", _steps(10), int, True),
    ("014", 3, "misf_sum", "014.3's sum", lambda text: int(float(text)), int, True),
    ("026", 1, "knock_s0", "the knock sensor's level, slot 0", _steps(0.157), int, False),
    ("026", 2, "knock_s1", "the knock sensor's level, slot 1", _steps(0.157), int, False),
    ("026", 3, "knock_s2", "the knock sensor's level, slot 2", _steps(0.157), int, False),
    ("026", 4, "knock_s3", "the knock sensor's level, slot 3", _steps(0.157), int, False),
    ("037", 3, "rear_term", "the rear loop's integrator", _steps(10), int, True),
    ("030", 1, "heat1", "030.1's first digit, the front heater", _digits(0, 1), int, True),
    ("030", 1, "loop1", "030.1's other two, the front loop", _digits(1, 2), int, True),
    ("030", 2, "heat2", "030.2's first digit, the rear heater", _digits(0, 1), int, True),
    ("030", 2, "loop2", "030.2's other two, the rear loop", _digits(1, 2), int, True),
    ("070", 1, "evap_duty", "the tank's venting valve", _steps(100 / 256), int, False),
    ("070", 2, "evap_lambda", "the controller's move in the venting test",
     _steps(100 / 128), int, True),
    ("070", 3, "evap_flow", "the venting's flow", _steps(0.01),
     _hundredths("evap_flow"), False),
    ("041", 1, "heat_front", "the front probe's heater", _steps(0.255),
     lambda v: min(255, v * 1291 >> 8), True),
    ("041", 2, "heat1", "the front heater's state", _on, int, True),
    ("041", 3, "heat_rear", "the rear probe's heater", _steps(0.255),
     lambda v: min(255, v * 1291 >> 8), True),
    ("041", 4, "heat2", "the rear heater's state", _on, int, True),
    ("100", 1, "ready", "readiness, bit by bit", _digits(0, 8), int, True),
    ("100", 4, "ready4", "100.4's byte, bit by bit", _digits(0, 8), int, True),
)
#: A cell that moves between two frames and is counted in its own counts
#: agrees with its median difference within this (`MEDIAN_COUNTS` would
#: pass a scale whose zero is one count off).
MEDIAN_WITHIN = {"plate": 0.5, "spark": 0.5, "supply": 0.5, "evap_duty": 0.5}
#: Groups whose first field is the engine speed, for a log no value sets.
RPM_GROUPS = ("014", "003", "001")

Row = collections.namedtuple("Row", "t counter page fields")


def held_cells(second=True):
    """Every cell `--vcds` holds: (group, field, the frame's field, what,
    VCDS's text -> counts, raw -> counts, held, of the second frame)."""
    out = [(g, f) + cell + (False,) for (g, f), cell in VCDS_CELLS.items()]
    if second:
        out += [cell + (True,) for cell in VCDS_CELLS2]
    return out


def carried(second=True):
    """The VCDS groups a field of which the frame carries (`aftercapture.py`
    holds a session's logs of these to it)."""
    return {c[0] for c in held_cells(second)}


def _derived(page, f):
    """The digits VCDS makes of 0x6B1's state bytes, a number a field:
    `idle_state` 055.4's last three (`C5` bit 6, `C4` bit 1, `C5` bit 0),
    `loop1` and `loop2` 030.1's and 030.2's last two (`C804` bits 0 and 2;
    `C804` bit 1 and `C873` bit 1), `heat1` and `heat2` the heaters' own
    bit (041.2 and 041.4, the first digit of 030.1 and 030.2)."""
    if page == 1:
        return {"idle_state": (f["idle_c5"] >> 6 & 1) << 2
                              | (f["idle_c4"] >> 1 & 1) << 1 | f["idle_c5"] & 1}
    if page == 3:
        return {"loop1": (f["loop_front"] & 1) << 1 | f["loop_front"] >> 2 & 1,
                "loop2": (f["loop_front"] >> 1 & 1) << 1 | f["loop_rear"] >> 1 & 1}
    if page == 7:
        return {"heat1": f["heat_front_on"] & 1, "heat2": f["heat_rear_on"] & 1}
    return {}


def read_both(path, frames=None):
    """(rows, bursts, second) of a `_z1` capture: every 0x6B0 frame
    decoded, [(t, rpm)] for every 0x280, and every 0x6B1 frame decoded
    (its pages 0 to 7, `_derived()`'s digits among its fields); t in
    seconds from the capture's first frame (`cylscan.read()`'s clock).
    **The ECU's running time** comes as a low byte on page 3 and a high
    one on page 7: a page 7 row gets `run_time`, the word, where the low
    byte stood the same before and after it (the counter steps once in
    six minutes; a step between the two bytes would read 25.6 h off).
    **A capture of a `...-tel9` image** (0x6B4, 0x6B5 and 0x6B6) gives the
    same fields, a row a frame: `busframes.py` says where they differ."""
    if frames is None:
        frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        raise SystemExit(f"{path}: no adapter timestamps; only the _z1 logs "
                         "can be read for this")
    t0 = frames[0].ts_ms
    rows, bursts, second = [], [], []
    low = waiting = None                 # page 3's low byte; a page 7 row behind it
    for f in frames:
        if f.can_id == CAN_ID and len(f.data) == 8:
            counter, page, fields = m59tel.decode(f.data)
            rows.append(Row((f.ts_ms - t0) / 1000.0, counter, page, fields))
        elif f.can_id == CAN_ID2 and len(f.data) == 8:
            counter, page, fields = m59tel.decode2(f.data)
            fields.update(_derived(page, fields))
            row = Row((f.ts_ms - t0) / 1000.0, counter, page, fields)
            if page == 3:
                if waiting is not None and fields["run_lo"] == low:
                    waiting.fields["run_time"] = waiting.fields["run_hi"] << 8 | low
                low, waiting = fields["run_lo"], None
            elif page == 7:
                waiting = row if low is not None else None
            second.append(row)
        elif f.can_id in busframes.IDS and len(f.data) == 8:
            t = (f.ts_ms - t0) / 1000.0
            rpm = bursts[-1][1] if bursts and t - bursts[-1][0] < GAP_S else None
            got = busframes.fields_of(f.can_id, f.data, rpm)
            if got is not None:
                counter, page, one, two = got
                if one:
                    rows.append(Row(t, counter, page, one))
                if two:
                    second.append(Row(t, counter, page, two))
        elif f.can_id == BURST_ID and len(f.data) >= 8:
            bursts.append(((f.ts_ms - t0) / 1000.0,
                           (f.data[2] | f.data[3] << 8) / 4.0))
    return rows, bursts, second


def read(path, frames=None):
    """`read_both()` without the second frame: (rows, bursts)."""
    return read_both(path, frames)[:2]


ProbeRow = collections.namedtuple("ProbeRow", "t counter six place cyl")


def read_probe(path, frames=None):
    """Every 0x6B3 frame of a `_z1` capture (`...-tel7`): [ProbeRow] --
    t in seconds from the capture's first frame, the burst counter, the
    front probe's byte at the six passes up to the frame's (the oldest
    first), the A/D scan's place and the cylinder counter. **On a
    `...-tel9` image every 0x6B4 is one**: a single sample, its own
    pass's, `place` by the nearest 0x6B6 page 9 within `SCAN_S` (release
    11 on, `m59bus.scan_age()`), None without one (release 10)."""
    if frames is None:
        frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        return []
    t0 = frames[0].ts_ms
    out = []
    own = busframes.m59bus.OWN_PAGE << 4
    scans = [((f.ts_ms - t0) / 1000.0, busframes.scan_place(f.data)) for f in frames
             if f.can_id == busframes.REST and len(f.data) == 8 and f.data[0] & 0xF0 == own]
    at = 0
    for f in frames:
        if f.can_id == CAN_ID4 and len(f.data) == 8:
            out.append(ProbeRow((f.ts_ms - t0) / 1000.0, *m59tel.decode_probe(f.data)))
        elif f.can_id == busframes.FAST and len(f.data) == 8:
            v = busframes.m59bus.decode(f.can_id, f.data)
            t = (f.ts_ms - t0) / 1000.0
            while at + 1 < len(scans) and abs(scans[at + 1][0] - t) <= abs(scans[at][0] - t):
                at += 1
            place = scans[at][1] if scans and abs(scans[at][0] - t) <= SCAN_S else None
            out.append(ProbeRow(t, v["counter"], (v["front"],), place, v["cyl"]))
    return out


#: 0x6B3's b0 is the ECU's burst counter `D0DE`, which counts 0 to 15:
#: two frames stand a multiple of four bursts apart modulo this, and the
#: adapter's clock says how many sixteens lie between them.
PROBE_COUNTER = 16
#: How far from a 0x6B6 page 9 (every 0.36 s; 0.40 from release 16) its
#: scan's place is taken for a 0x6B4's: two of them lost in a row, no more.
SCAN_S = 0.8


def probe_ring(probe):
    """([(n, t, byte, age)] -- every pass the frames hold, once, n the
    pass's number counted on from the first frame's oldest, t the time of
    the pass by its frame's own clock (`PASS_S` back for each pass before
    the frame's), age the ms from the probe's conversion to the frame's
    pass (`m59tel.probe_age()` of the frame's place) --, the figures) of
    `read_probe()`'s rows.

    The burst counter b0 counts 0 to 15 (`PROBE_COUNTER`), so the passes
    from one frame to the next are its step modulo 16 and as many whole
    sixteens as the adapter's clock says. A frame **follows** the one
    before it when that is four and its first two bytes are that one's
    last two: its last four are new. A frame further on (`breaks`: one or
    more lost between) gives all six, and the passes between are missing
    -- n says how many. `torn` counts the frames four on whose two shared
    bytes differ -- a pass that came twice or not at all, or a frame
    filled while the one before waited: all six are taken, two pass
    numbers twice. (Read as an eight-bit counter until 21/12/2026: every
    turn of the counter, one frame in four, then started afresh and gave
    two passes twice -- 104-106 samples a second where the probe is
    converted 100 times.) **0x6B4 carries one sample** (a `...-tel9`
    image): a frame follows when it is the next burst's, and the age is
    None where no place is known (release 10)."""
    out, fig = [], {"frames": len(probe), "follow": 0, "breaks": 0, "torn": 0,
                    "missing": 0}
    if probe and len(probe[0].six) == 1:
        last, n = None, 0
        for r in probe:
            if last is not None:
                step = (r.counter - last.counter) % PROBE_COUNTER
                turns = round(((r.t - last.t) / PASS_S - step) / PROBE_COUNTER)
                step += PROBE_COUNTER * max(turns, 0)
                if step == 0:
                    step = PROBE_COUNTER
                n += step
                fig["follow" if step == 1 else "breaks"] += 1
                fig["missing"] += step - 1
            out.append((n, r.t, r.six[0], None if r.place is None else m59tel.probe_age(r.place)))
            last = r
        return out, fig
    last, n = None, m59tel.PROBE_N - 1
    for r in probe:
        new = m59tel.PROBE_N
        if last is not None:
            step = (r.counter - last.counter) % PROBE_COUNTER
            turns = round(((r.t - last.t) / PASS_S - step) / PROBE_COUNTER)
            step += PROBE_COUNTER * max(turns, 0)
            if step == 0:                       # the same count, a turn on
                step = PROBE_COUNTER
            n += step
            if step == 4 and r.six[:2] == last.six[4:]:
                new = 4
                fig["follow"] += 1
            elif step == 4:
                fig["torn"] += 1
            else:
                fig["breaks"] += 1
                fig["missing"] += max(step - m59tel.PROBE_N, 0)
        age = m59tel.probe_age(r.place)
        for j in range(m59tel.PROBE_N - new, m59tel.PROBE_N):
            back = m59tel.PROBE_N - 1 - j
            out.append((n - back, r.t - back * PASS_S, r.six[j], age))
        last = r
    return out, fig


def probe_samples(probe):
    """([(t, the probe's byte)] -- one for each pass, 100 a second --, the
    figures) of `read_probe()`'s rows: `probe_ring()`'s passes, each dated
    at its conversion -- the last converted `m59tel.probe_age()` of the
    frame's place before the frame's own time (the five before it are
    given that age too: the frame says the scan's place at its own pass
    alone). A sample of no known age (0x6B4 of release 10) is dated at its
    pass."""
    ring, fig = probe_ring(probe)
    return [(t - (age or 0) / 1000.0, v) for _, t, v, age in ring], fig


def report_probe(path, out=sys.stdout):
    """Prints what a capture holds of the front probe's frame; False
    without it."""
    frames = canlog.parse_file(path)
    probe = read_probe(path, frames)
    name = os.path.basename(path)
    if not probe:
        print(f"{name}: no 0x{CAN_ID4:03X} (the front probe at every conversion: "
              f"an image whose recipe ends in -tel7 or -tel8, the engine running) and no "
              f"0x{busframes.FAST:03X} (-tel9)", file=out)
        return False
    samples, fig = probe_samples(probe)
    span = probe[-1].t - probe[0].t
    if len(probe[0].six) == 1:
        volts = [m59tel.scaled("front", v) for _, v in samples]
        took = samples[-1][0] - samples[0][0]
        print(f"{name}: the front probe at every pass, 0x{busframes.FAST:03X} -- "
              f"{fig['frames']} frames over {span:.0f} s", file=out)
        print(f"  samples: {len(samples)}, {(len(samples) - 1) / took if took else 0:.0f} a "
              f"second of the 100 converted ({fig['missing']} passes lost with their frames); "
              f"mean {statistics.fmean(volts):.3f} V, {min(volts):.3f} to {max(volts):.3f}; "
              + ("the probe's age at the pass is not sent" if not any(r.place is not None for r in probe)
                 else "the probe's age at the pass, ms: " + ", ".join(
                     f"{a} {100 * c / len(probe):.0f} %" for a, c in sorted(collections.Counter(
                         m59tel.probe_age(r.place) for r in probe if r.place is not None).items()))),
              file=out)
        return True
    places = collections.Counter(r.place for r in probe)
    ages = collections.Counter(m59tel.probe_age(r.place) for r in probe)
    volts = [m59tel.scaled("front", v) for _, v in samples]
    print(f"{name}: the front probe at every conversion, 0x{CAN_ID4:03X} -- "
          f"{fig['frames']} frames over {span:.0f} s", file=out)
    n = fig["frames"]
    print(f"  a frame follows the one before (four bursts on, two samples "
          f"shared): {fig['follow']} of {n - 1} ({100 * fig['follow'] / max(n - 1, 1):.1f} %); "
          f"a frame or more lost between {fig['breaks']}, shared bytes apart "
          f"{fig['torn']}", file=out)
    took = samples[-1][0] - samples[0][0]
    print(f"  samples: {len(samples)}, {(len(samples) - 1) / took if took else 0:.0f} a second "
          f"of the 100 converted ({fig['missing']} passes lost with their frames); "
          f"mean {statistics.fmean(volts):.3f} V, {min(volts):.3f} to {max(volts):.3f}",
          file=out)
    print("  the A/D scan's place at the frame's pass (the entry converted next, "
          "of 30): " + ", ".join(f"{p} {100 * c / n:.0f} %"
                                 for p, c in places.most_common(6)), file=out)
    print("  the probe's age then, ms from its conversion: "
          + ", ".join(f"{a} {100 * c / n:.0f} %" for a, c in sorted(ages.items()))
          + ("  -- one age: the pass is locked to the scan"
             if len(ages) == 1 else ""), file=out)
    rows, _ = read(path, frames)
    page2 = [(r.t, r.counter, r.fields["front"]) for r in rows if r.page == 2]
    times = [x[0] for x in page2]
    held = same = 0
    for r in probe:
        i = bisect.bisect_left(times, r.t - 2 * PASS_S)
        for t, counter, front in page2[i:i + 4]:
            if counter == r.counter & 15 and abs(t - r.t) < 2 * PASS_S:
                held += 1
                same += front == r.six[-1]
                break
    if held:
        print(f"  against 0x6B0's page 2 of the same burst: the frame's last "
              f"sample is its front probe in {same} of {held} "
              f"({100 * same / held:.1f} %)", file=out)
    return True


# --- the frames as samples, for the tools written on VCDS's groups ----------

#: `sampled()`: a field older than this at a sample is not held (a frame
#: lost for a second, the ignition off); engine speed is 0x280's within
#: `SAMPLE_RPM_S`.
SAMPLE_STALE_S = 1.0
SAMPLE_RPM_S = 0.2


def is_capture(path):
    """A capture rather than a VCDS log: the tools that read either go by
    the name (a VCDS log is a `.csv`)."""
    return not path.lower().endswith(".csv")


def sampled(path, step, stale=SAMPLE_STALE_S, frames=None, both=None):
    """[(t, rpm, {field: raw})] every `step` seconds through a capture:
    every field of 0x6B0 and 0x6B1 as its last frame showed it (none older
    than `stale`), engine speed 0x280's last within `SAMPLE_RPM_S`; a
    moment with neither frame's field or no engine speed is left out.
    For the tools that read VCDS's groups and read a capture the same way
    (`knockscan.py`, `loadaxis.py`, `altfactor.py`, `weakcontext.py`;
    plan.md, *The tools off VCDS's logs*). `both`: `read_both()`'s
    answer, where the caller has it."""
    rows, bursts, second = both if both is not None else read_both(path, frames)
    merged = sorted(rows + second, key=lambda r: r.t)
    if not merged or not bursts:
        return []
    bt = [t for t, _ in bursts]
    last, out, i = {}, [], 0
    t = merged[0].t
    end = merged[-1].t
    while t <= end:
        while i < len(merged) and merged[i].t <= t:
            for k, v in merged[i].fields.items():
                last[k] = (merged[i].t, v)
            i += 1
        j = bisect.bisect_right(bt, t) - 1
        if j >= 0 and t - bt[j] <= SAMPLE_RPM_S:
            held = {k: v for k, (u, v) in last.items() if t - u <= stale}
            if held:
                out.append((round(t, 3), bursts[j][1], held))
        t += step
    return out


#: `vcds_log()`'s groups whose first field is the engine speed.
RPM_FIRST = ("001", "003", "004", "006", "055")


def _txt(x):
    return "" if x is None else f"{x:.6g}" if isinstance(x, float) else str(x)


@functools.lru_cache(maxsize=None)
def _registered(summary):
    """{size: [(name, sha256)]} of the fixtures summary.json registers."""
    import json
    try:
        with open(summary, encoding="utf-8") as fh:
            fixtures = json.load(fh).get("fixtures", {})
    except (OSError, ValueError):
        return {}
    out = collections.defaultdict(list)
    for name, entry in fixtures.items():
        try:
            out[int(entry["size"])].append((name, entry["sha256"]))
        except (KeyError, TypeError, ValueError):
            continue
    return dict(out)


@functools.lru_cache(maxsize=None)
def _identity(path, size, mtime, summary):
    import hashlib
    named = re.match(r"(\d+)_", os.path.basename(path))
    same_size = _registered(summary).get(size, ())
    if same_size:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
        for name, sha in same_size:
            if sha == h.hexdigest():
                cap = re.match(r"(\d+)_", name)
                return (cap.group(1) if cap else None,
                        f"its bytes, registered as {name}", True)
    if named:
        return named.group(1), "its name alone (not a registered fixture)", False
    return None, "not known (not a registered fixture, no ID in its name)", False


def capture_id(path, summary=None):
    """(the capture's ID or None, how it was found): by its bytes when
    they are a registered fixture's (size and SHA-256 in summary.json,
    whatever the file is called now), else the digits before the first
    '_' of its name -- `100_x_z1.txt` is 100, never 10 -- else None.
    `summary`: another summary.json than `SUMMARY`."""
    summary = SUMMARY if summary is None else summary
    st = os.stat(path)
    cap, how, _ = _identity(os.path.abspath(path), st.st_size, st.st_mtime_ns,
                            os.path.abspath(summary))
    return cap, how


@functools.lru_cache(maxsize=None)
def _status_version(path, size, mtime):
    with open(path, "rb") as fh:
        data = fh.read()
    at = data.find(b"t%03X8" % CAN_ID3)
    while at > 0 and data[at - 1:at] not in (b"\n", b"\r"):
        at = data.find(b"t%03X8" % CAN_ID3, at + 1)
    if at < 0:
        return None
    try:
        return int(data[at + 5:at + 7], 16) >> 4
    except ValueError:
        return None


_WARNED = set()


def telemetry(path, summary=None, warn=True):
    """(the version of the ECU's own frames a capture holds -- "tel",
    "tel2", "tel3", "tel4", "tel5", "tel6" -- or None, how it was found),
    from what the recording is, never from its name (the audit's A012.3):
    its own 0x6B2 (`...-tel5` on, its version nibble); a registered fixture by
    its bytes and `TELEMETRY`; the recorder's clock line from `CLOCKED`
    on. None for a capture before the frames, and for one that is none
    of these -- then, with `warn`, a line on stderr once, if it holds
    0x6B1."""
    summary = SUMMARY if summary is None else summary
    st = os.stat(path)
    key = (os.path.abspath(path), st.st_size, st.st_mtime_ns)
    v = _status_version(*key)
    if v is not None:
        return f"tel{v}", f"its own 0x{CAN_ID3:03X} (version {v})"
    cap, how, registered = _identity(*key, os.path.abspath(summary))
    if registered:
        n = int(cap) if cap and cap.isdigit() else -1
        known = [ver for first, ver in TELEMETRY if n >= int(first)]
        return (known[-1] if known else None), how
    when = canlog.host_clock(path)
    if when is not None and when.date().isoformat() >= CLOCKED[0]:
        return CLOCKED[1], f"the recorder's clock line ({when.date().isoformat()})"
    if warn and key not in _WARNED:
        _WARNED.add(key)
        with open(path, "rb") as fh:
            has2 = b"t%03X8" % CAN_ID2 in fh.read()
        if has2:
            print(f"{os.path.basename(path)}: the image's frames are not known "
                  f"(not a registered fixture, no 0x{CAN_ID3:03X}, no clock "
                  "line): 0x6B1's spark (003.4) left out", file=sys.stderr)
    return None, "not known (not a registered fixture, no 0x6B2, no clock line)"


def spark_as_vcds(path, summary=None):
    """Whether a capture's 0x6B1 b6 is 003.4 as VCDS shows it: from
    `...-tel4` on (`SPARK_AS_VCDS`), by `telemetry()`; not for `...-tel3`
    and not for a capture whose image is not known."""
    return telemetry(path, summary)[0] in SPARK_AS_VCDS


def fuel_status(path, frames=None):
    """[(t, status)] of every 0x6B2 in a capture, t as `read_both()`'s:
    `...-tel5`'s by `m59tel.status3`; `...-tel6`'s (b0's high nibble 6) by
    `status6`, its `four` as `bytes` too and `version` 6 (`status6_of`)."""
    if frames is None:
        frames = canlog.parse_file(path)
    if not frames or frames[0].ts_ms is None:
        return []
    t0 = frames[0].ts_ms
    return [((f.ts_ms - t0) / 1000.0, status_of(f.data)) for f in frames
            if f.can_id == CAN_ID3 and len(f.data) == 8]


def status_of(data):
    """One 0x6B2's status: format 6 (`...-tel6`) by `m59tel.status6`,
    with `version` 6 and `bytes` the four; any other by `status3`."""
    six = m59tel.status6(data)
    if six is None:
        return m59tel.status3(data)
    return dict(six, version=6, bytes=six["four"])


#: What two statuses of format 6 must share to say the same four ran: the
#: lock, the refused bit and the request's number may change between them
#: (the audit's tel6 brief: digits compared on these alone).
SAME6 = ("version", "source", "release", "four", "whole")


#: The releases a format 6 status names (its b1), each with its recipe
#: (ecu/tel_releases.json). **A release whose recipe ends in `-tel8`
#: trims the idle's four itself** (ecu/README.md, *The idle's bytes
#: trimmed by the ECU*): its source 0, IMAGE, carries the four the trim
#: has reached, which the ECU's maps take, and they move with the engine
#: running; a SET is taken with the engine running too.
RELEASES = os.path.join(HERE, "..", "ecu", "tel_releases.json")


@functools.lru_cache(maxsize=None)
def _trim_releases(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError:
        return frozenset()
    return frozenset(int(k) for k, e in data.items()
                     if e["recipe"].endswith(("-tel8", "-tel9")))


def trims(status, releases=None):
    """Whether a status is a trimming image's (`...-tel8`): format 6 and
    its release one of `RELEASES`' whose recipe ends in `-tel8` or `-tel9`.
    `releases`: another tel_releases.json."""
    return (status.get("version") == 6
            and status["release"] in _trim_releases(RELEASES if releases is None else releases))


def same_selection(a, b):
    """Whether two statuses say the same four: format 6 on `SAME6`,
    format 5 byte for byte."""
    if a.get("version") == 6 and b.get("version") == 6:
        return all(a[k] == b[k] for k in SAME6)
    return a == b


def used_four(s, trim=None):
    """The four in the firing order the ECU's maps use by this status, or
    None while they are the image's own: format 5 while active, its sum
    right and each byte in range; format 6 while TEMP or SAVED, its CRC
    right and each byte in range (the wrapper's own test, the CRC
    beside it) -- **and on a trimming image (`trim`; None: by the
    status's release, `trims()`) while IMAGE too**, the four the trim has
    reached."""
    lo, hi = m59tel.FUEL_LOW, m59tel.FUEL_HIGH
    if s.get("version") == 6:
        trim = trims(s) if trim is None else trim
        ok = s["source"] in (("IMAGE", "TEMP", "SAVED") if trim
                             else ("TEMP", "SAVED")) and s["whole"]
    else:
        ok = s["active"] and s["sum_ok"]
    return s["bytes"] if ok and all(lo <= v <= hi for v in s["bytes"]) else None


#: A start: 0x280's engine speed above nought after this long at nought
#: or unheard (a stall and a restart, a key cycle within one capture).
START_GAP_S = 2.0


def starts(bursts):
    """[t] of every start in [(t, rpm)]: the first speed above nought, and
    each after `START_GAP_S` at nought or with no 0x280 heard."""
    out, still = [], None
    last = None
    for t, rpm in bursts:
        if rpm > 0:
            if not out or (still is not None and t - still >= START_GAP_S) \
                    or (last is not None and t - last >= START_GAP_S):
                out.append(t)
            still = None
            last = t
        elif still is None:
            still = t
    return out


#: **A format 6 status is lost** when the engine has run this long with
#: no whole one heard (the audit's A017.2). The image sends one every 16
#: passes, 160 ms, with the engine running (ecu/README.md, *The idle's
#: four bytes saved*), and the adapter drops about one frame in
#: thirteen. Over the six captures that hold the frame (`98`-`103`,
#: releases 2 and 3: 75,703 intervals between two whole statuses with
#: the engine running) 91.6 % are one period and all the rest but one
#: are two to five -- the longest 0.80 s on `98` to `101`, 0.64 s on
#: `102` and `103` -- and **one is 1.92 s**, on `98` at 429.5 s (twelve
#: periods with the bus heard throughout: the ECU's doing, not the
#: adapter's, and not explained). 5 s is 31 periods: 2.6 times the
#: longest ever seen, six times the longest but that one, and a fifth
#: of the shortest window the trim can sum (256 engine cycles: 25.6 s
#: at its limit of 1,200 rpm, 38 s at 800) -- no step and its way back
#: fit inside a silence that is not called one.
STATUS_LOST_S = 5.0

#: Two 0x280 further apart than this are not the engine running between
#: them (the bus sends one every 10 ms; 52 ms the longest gap between
#: two in a running stretch of `98`-`103`): the key off, or the
#: recording's own gap -- no status is expected there, and none missed.
RUN_GAP_S = 1.0


def status_loss(times, bursts, limit=STATUS_LOST_S):
    """What the times of a capture's whole statuses (`times`, ascending)
    leave unheard, against the engine's running by 0x280 (`bursts`,
    [(t, rpm)]): (`lost`, `quiet`, `gap`).

    `lost`: [(a, b)] -- the engine ran for more than `limit` seconds
    with no status, from `a` (where that running began: the last status,
    or the start behind it) to `b` (the next status, or the capture's
    end). **What the ECU's maps used there is not known from the
    capture**: the status before it says nothing of it.

    `quiet`: [(a, b)] -- two statuses more than `limit` apart with the
    engine not running that long between them: stopped, or the bus
    silent (a key cycle, the recording's own gap). Expected; no loss.

    `gap`: the longest the engine ran between two whole statuses, in
    seconds (None: fewer than two with the engine running between)."""
    lost, quiet, gap = [], [], None
    i, n = 0, len(times)
    ran, since, last, prev = 0.0, None, None, None

    def heard(t):
        nonlocal ran, since, last, gap
        if ran > limit:
            lost.append((since, t))
        elif last is not None and t - last > limit:
            quiet.append((last, t))
        if last is not None and ran > 0 and (gap is None or ran > gap):
            gap = ran
        ran, since, last = 0.0, None, t

    for t, rpm in bursts:
        while i < n and times[i] <= t:
            heard(times[i])
            i += 1
        if prev is not None and prev[1] > 0 and rpm > 0 and t - prev[0] <= RUN_GAP_S:
            if since is None:
                since = prev[0] if last is None else max(prev[0], last)
            ran += t - max(prev[0], last if last is not None else prev[0])
        prev = (t, rpm)
    if ran > limit:
        lost.append((since, prev[0]))
    for t in times[i:]:
        if last is not None and t - last > limit:
            quiet.append((last, t))
        last = t
    return lost, quiet, gap


def four_through(seen, t0, t1, limit=STATUS_LOST_S):
    """The status in force from `t0` to `t1`, by `seen` -- [(t, status)]
    in time, the whole ones of format 6 (`fuel_status`): the last at or
    before `t0`, when every one to `t1` says its source and its four;
    None when they changed between the two, or none was heard by `t0`
    -- **or when no status was heard for more than `limit` seconds
    anywhere from the one in force at `t0` to `t1`** (the audit's
    A017.2: a status says nothing of a stretch it was not sent in; the
    stretch is one with the engine running, where one comes every
    160 ms). For a capture of a trimming image, whose four move with
    the engine running: a stretch is read on the four it was held on."""
    first = heard = None
    for t, s in seen:
        if t <= t0:
            first, heard = s, t
        elif t <= t1:
            if (first is None or t - heard > limit
                    or (s["source"], s["four"]) != (first["source"], first["four"])):
                return None
            heard = t
        else:
            break
    if first is None or t1 - heard > limit:
        return None
    return first


def held_spans(seen, t0, t1, limit=STATUS_LOST_S):
    """[(a, b, status)]: `t0`-`t1` -- a stretch with the engine running
    -- cut where the statuses `seen` change their source or their four,
    each span with the status in force through it; the stretch before
    the first status heard is left out, **and so is every stretch of
    more than `limit` seconds with no status heard** (the audit's
    A017.2): a span ends at the last status that bore it out and the
    next begins at the next one heard, whatever that says -- the four
    between the two are not known, and no row is read on them."""
    out, cur, a, heard = [], None, t0, None

    def close(b):
        if cur is not None and b > a:
            out.append((a, b, cur))

    for t, s in seen:
        if t <= t0:
            cur, heard = s, t
        elif t <= t1:
            if cur is not None and t - heard > limit:
                close(heard)                    # unheard since: not known
                cur = None
            if cur is None:
                cur, a = s, t
            elif (s["source"], s["four"]) != (cur["source"], cur["four"]):
                close(t)
                cur, a = s, t
            heard = t
        else:
            break
    if cur is not None:
        close(heard if t1 - heard > limit else t1)
    return out


def selection(path, frames=None, trim=None):
    """What the ECU's fuel factor used from the start on, on a `...-tel5`, `...-tel6`
    or `...-tel7` capture: the statuses 0x6B2 sent **before the first
    start** (`...-tel5` sends none once the crank turns) as `status_of`
    gives them, the last of them with t and `used` -- its four bytes in
    the firing order while the ECU's maps take them (`used_four`), None
    while the image's maps are read as they stand. None without 0x6B2.

    **`settled`** says the effective four are known for the run after the
    start (the audit's A013.1): a start seen, at least two statuses before
    it, the last two alike (`same_selection`: `ecufuel.py`'s own test of
    success) and of a version known, and one start in the capture or,
    on `...-tel6`, every later start borne out (below).
    `...-tel6` sends its status with the engine running too, locked: it
    is shown, never taken for the selection, and **one that says other
    four or another source than the start's** (a reset of the ECU while
    running drops a SET) unsettles the run (`changed` its time). **On
    `...-tel6` a capture with more than one start is one run** when
    every status in it is the first start's selection and at least one
    came after each later start (*the owner*, 21/12/2026, on `101`: the
    engine off at a petrol station and on again on the saved B; a key
    cycle would drop a SET, and the statuses would say so); on
    `...-tel5`, which says nothing once the crank turns, two starts
    still leave it unsettled. Otherwise `why` says what is missing, and
    `used` is None -- no selection is inferred from a status after the
    start alone. `before` / `after` count the statuses on
    each side of the first start. **A format 6 status whose CRC is not
    whole is no evidence either way** (the audit's A015.3): it is left
    out of everything here and counted in `invalid`, so it can neither
    settle a run nor bear out a later start; **a whole one with another
    release** than the start's unsettles the run as another source or
    other four do.

    **A format 6 status that stops coming is a loss, and unsettles the
    run** (the audit's A017.2): `lost` lists every stretch in which the
    engine ran for more than `STATUS_LOST_S` with no whole status
    (`status_loss()`), whatever the statuses round it say -- the image
    sends one every 160 ms with the engine running, and a silence is
    what an object 13 the ECU's own set-up cleared and the code did not
    take back looks like from outside, the maps still reading bytes
    nothing vouches for (A017.1). It is told apart from FALLBACK (the
    ECU's own word, `changed`) and from a status with its CRC wrong
    (`invalid`: heard, not read -- no evidence, so a stretch of those
    alone is lost too). **`quiet`** lists the gaps that are no loss --
    the engine stopped or the bus silent between two statuses, a key
    cycle -- and **`gap`** is the longest the engine ran between two
    whole statuses. Format 5 says nothing once the crank turns: none of
    the three is reckoned there.

    **On a trimming image (`...-tel8`; `trim`, None: by the release the
    start's status names, `trims()`) the four move with the engine
    running, and that unsettles nothing**: a step of the trim (IMAGE,
    other four), a SET taken with the engine running (TEMP) and the same
    over a later start are the image's own doing. `used` is then the four
    in force at the first start -- IMAGE's too, `used_four` -- and
    **`steps`** lists every change after it, [(t, source, four)]: a
    reader that wants one four for a stretch takes them from
    `four_through()` / `held_spans()`. **But the four before the start
    are not the run's there without a status from the running engine**
    (A017.2: fresh running evidence): a trimming image's capture with
    no whole status after its first start is not settled, however short.
    Another release, SAVED or FALLBACK
    appearing or leaving with the engine running, and a later start with
    no status after it still unsettle -- **a capture begun with the engine
    already turning** (`joined`; `107`, `110`-`114`: the SET sent to a
    running engine, the capture after it) has no status before the start
    and is read there from its first running status, the first two alike:
    the running status is what such an image is read on anyway, and
    everything above holds from it on; on `...-tel5` to `...-tel7` it stays
    unsettled -- **FALLBACK, locked, under the
    same release is the image's own word that it found its status's CRC
    broken** (release 5 on; the audit's A016.2), and `why` says so."""
    if frames is None:
        frames = canlog.parse_file(path)
    raw = fuel_status(path, frames)
    if not raw:
        return None
    seen = [(t, s) for t, s in raw if not (s.get("version") == 6 and not s["whole"])]
    invalid = len(raw) - len(seen)
    _, bursts, _ = read_both(path, frames)
    st = starts(bursts)
    start = st[0] if st else None
    before = [(t, s) for t, s in seen if start is not None and t < start]
    after = len(seen) - len(before)
    first = seen[0][1] if seen and not before else None
    joined = bool(first is not None and bursts and bursts[0][1] > 0
                  and first["version"] == 6
                  and (trims(first) if trim is None else trim))
    why = []
    if start is None:
        why.append("the engine not seen turning")
    elif not before and not joined:
        why.append("no status before the start")
    elif joined and len(seen) < 2:
        why.append("one status with the engine running")
    elif joined and not same_selection(seen[0][1], seen[1][1]):
        why.append("the first two statuses with the engine running differ")
    elif joined:
        pass
    elif len(before) < 2:
        why.append("one status before the start")
    elif not same_selection(before[-1][1], before[-2][1]):
        why.append("the last two statuses before the start differ")
    if not seen:
        why.append(f"no status with its CRC whole ({invalid} not)")
    t, s = seen[0] if joined else (before or seen or raw)[-1]
    if s["version"] not in (m59tel.STATUS >> 4, m59tel.STATUS6 >> 4):
        why.append(f"status version {s['version']}")
    changed = None
    trim = (s["version"] == 6 and trims(s)) if trim is None else bool(trim)
    steps = []
    if (before or joined) and s["version"] == 6 and trim:
        last = s
        for t2, s2 in seen[len(before) + joined:]:
            if s2["version"] != 6 or s2["release"] != s["release"] or (
                    s2["source"] != last["source"]
                    and {s2["source"], last["source"]} != {"IMAGE", "TEMP"}):
                changed = t2
                why.append(
                    f"the status turned FALLBACK with the engine running, from "
                    f"{t2:.2f} s: the ECU found its status's CRC broken and fell back "
                    f"to the image's four, the trim off (from release 5; ecu/README.md, "
                    f"*A status the code cannot vouch for*)"
                    if s2["version"] == 6 and s2["release"] == s["release"]
                    and s2["source"] == "FALLBACK" and s2["locked"] else
                    f"the status after the start says another release, or a "
                    f"source the running engine does not change to, from "
                    f"{t2:.2f} s (the ECU reset or rewritten?)")
                break
            if (s2["source"], s2["four"]) != (last["source"], last["four"]):
                steps.append((t2, s2["source"], s2["four"]))
            last = s2
    elif before and s["version"] == 6:
        for t2, s2 in seen[len(before):]:
            if (s2["version"] != 6 or s2["source"] != s["source"]
                    or s2["four"] != s["four"] or s2["release"] != s["release"]):
                changed = t2
                why.append(f"the status after the start says other four, "
                           f"another source or another release from {t2:.2f} s "
                           f"(the ECU reset or rewritten?)")
                break
    if len(st) > 1:
        # `...-tel6` says its four with the engine running too, so a later
        # start is read by the statuses after it (the owner, 21/12/2026:
        # `101`'s B, the engine off at a petrol station, is a valid run):
        # every status of the capture the first start's selection -- a key
        # cycle drops a SET and would show -- and one at least after each
        # later start. `...-tel5` sends none once the crank turns.
        unheard = [b for a, b in enumerate(st[1:], 1)
                   if not any(b < t2 < (st[a + 1] if a + 1 < len(st) else float("inf"))
                              for t2, _ in seen)]
        if s["version"] != 6 or not (before or joined):
            why.append(f"{len(st)} starts in the capture")
        elif unheard:
            why.append(f"{len(st)} starts in the capture, no status after the "
                       f"one at {unheard[0]:.2f} s")
    lost, quiet, gap = [], [], None
    if s["version"] == 6:
        lost, quiet, gap = status_loss([t2 for t2, _ in seen], bursts)
        if trim and before and not after:
            why.append("no status with the engine running (a trimming image moves "
                       "its four there: the four before the start are not the run's)")
        if lost:
            a, b = lost[0]
            why.append(f"0x{CAN_ID3:03X} LOST: no status with its CRC whole for "
                       f"{b - a:.1f} s of the engine running, from {a:.2f} s"
                       + (f" ({len(lost)} such stretches)" if len(lost) > 1 else "")
                       + " -- the four are not known through it")
    used = used_four(s, trim)
    settled = not why
    return dict(s, t=t, start=start, starts=len(st), before=len(before),
                after=after, invalid=invalid, settled=settled, why="; ".join(why), changed=changed,
                used=used if settled else None, trim=trim, steps=steps, joined=joined,
                lost=lost, quiet=quiet, gap=gap)


def report_selection(path, out=sys.stdout, frames=None):
    """One line for a capture's 0x6B2 (`...-tel5`, `...-tel6`): the four
    idle bytes the ECU's maps used from the start, by cylinder, and whose
    (on `...-tel6` the source, the release, the request processed last);
    or why that is not known; nothing for a capture without it. **On a
    format 6 capture a second line says how its status was heard with
    the engine running** -- the longest stretch between two whole ones,
    and the gaps of a key cycle apart -- **and a LOST line for every
    stretch the engine ran past `STATUS_LOST_S` without one** (the
    audit's A017.2; the run is then NOT KNOWN)."""
    if frames is None:
        frames = canlog.parse_file(path)
    s = selection(path, frames)
    if s is None:
        return
    four = " ".join(f"{c}={v}" for c, v in sorted(zip((1, 3, 4, 2), s["bytes"])))
    six = s["version"] == 6
    if not s["settled"]:
        whose = f"NOT KNOWN for the run: {s['why']} -- not read as a set"
    elif six and s["used"] is not None and s["source"] == "IMAGE":
        whose = "the ECU's own, the trim running (the image's four as it has moved them)"
    elif six and s["used"] is not None:
        whose = ("a SET's, for this key cycle" if s["source"] == "TEMP"
                 else "SAVED in the ECU") + (", the trim off" if s.get("trim") else "")
    elif six and s["source"] == "FALLBACK":
        whose = ("the image's own: FALLBACK -- the ECU's kept memory held a "
                 "record it could not vouch for")
    elif six and s["source"] == "IMAGE":
        whose = "the image's own (nothing set, nothing saved)"
    elif six:
        whose = "NOT USED: its CRC or a byte is wrong -- the maps read"
    elif s["used"] is not None:
        whose = f"request {s['accepted']}'s, accepted"
    elif not s["active"]:
        whose = "the image's own (no request accepted)"
    else:
        whose = "NOT USED: active but its sum or a byte is wrong -- the maps read"
    if six:
        whose += (f"; release {s['release']}, request {s['number']} processed last"
                  if s["number"] else f"; release {s['release']}, no request since the reset")
    print(f"  0x{CAN_ID3:03X}      {s['before']} statuses before the start"
          + (f", {s['after']} after it" if s["after"] else "")
          + (f" ({s['invalid']} more with the CRC wrong, not read)" if s["invalid"] else "")
          + (f", the last before it at {s['t']:.2f} s, the engine turning from "
             f"{s['start']:.2f} s" if s["start"] is not None and s["before"] else
             ", the capture begun with the engine turning" if s["joined"] else
             f", the engine turning from {s['start']:.2f} s"
             if s["start"] is not None else ", the engine not seen turning")
          + f"; the idle's four bytes {('through the run ' if s['joined'] else 'from the start ') if s['settled'] else 'last seen '}"
          + f"{four}: {whose}"
          + ((f"; request {s['number']} refused" if six else
              f"; request {s['taken']} refused") if s["rejected"] else ""), file=out)
    if six and (s["after"] or s["lost"] or s["quiet"]):
        print("             with the engine running: "
              + ("the longest stretch between two whole statuses "
                 f"{s['gap']:.2f} s" if s["gap"] is not None else
                 "no two whole statuses")
              + f" (one is sent every 0.16 s; lost past {STATUS_LOST_S:.0f} s)"
              + (", none lost" if not s["lost"] else "")
              + (f"; {len(s['quiet'])} longer with the engine stopped or the bus "
                 f"silent (a key cycle: none expected), the longest "
                 f"{max(b - a for a, b in s['quiet']):.1f} s" if s["quiet"] else ""),
              file=out)
    for a, b in s["lost"] if six else ():
        print(f"             LOST {a:9.2f}-{b:.2f} s: no status with its CRC whole "
              f"for {b - a:.1f} s of the engine running -- the four not known there",
              file=out)
    if s.get("trim") and s["settled"]:
        if not s["steps"]:
            print("             the trim: no step in the capture", file=out)
        last = s["used"]
        for t2, source, moved in s["steps"]:
            print(f"             {t2:9.2f} s  "
                  + " ".join(f"{c}={v}" for c, v in sorted(zip((1, 3, 4, 2), moved)))
                  + ("  the trim's step" if source == "IMAGE" and last is not None
                     and sorted(a - b for a, b in zip(moved, last)) == [-1, 0, 0, 1]
                     else f"  {'a SET' if source == 'TEMP' else 'the ECU own again'}"),
                  file=out)
            last = moved


def vcds_log(path, step=0.3, tel3=None):
    """{group: [(t, [field text, ...])]} -- the frames in the shape of
    `cutscan.read_vcds()`, one sample every `step` seconds (VCDS's own
    pace for one group), each field in VCDS's unit, '' where the frames
    carry none: 001 (the engine speed, -, the lambda controller, -), 003
    (the engine speed, the air, the throttle plate, the spark -- '' on a
    `...-tel3` capture, whose b6 is not 003.4: `TEL3`), 004 (the engine
    speed, the supply, -, the intake air), 006 (the engine speed, -, the
    intake air, the altitude factor), 020 (cylinders 1, 3, 4, 2's
    retard), 032 (the two adaptations), 033 (the lambda controller, the
    front probe), 036 (the rear probe), 055 (the engine speed, the idle
    regulator, the learnt idle air, -). `tel3`: True leaves 003.4 out
    (`...-tel3`'s b6 is another cell); None decides by what the
    recording is (`spark_as_vcds()`: left out unless `...-tel4` on is
    known), never by its name."""
    if tel3 is None:
        tel3 = not spark_as_vcds(path)
    sc, sc2 = m59tel.scaled, m59tel.scaled2
    out = {g: [] for g in ("001", "003", "004", "006", "020", "032", "033",
                           "036", "055")}

    def get(f, name, scale):
        return scale(name, f[name]) if name in f else None

    for t, rpm, f in sampled(path, step):
        lam = get(f, "lambda", sc)
        rows = {
            "001": (rpm, None, lam, None),
            "003": (rpm, get(f, "air", sc2), get(f, "plate", sc2),
                    None if tel3 else get(f, "spark", sc2)),
            "004": (rpm, get(f, "supply", sc2), None, get(f, "intake", sc2)),
            "006": (rpm, None, get(f, "intake", sc2),
                    None if "altitude" not in f else 100 * (f["altitude"] - 128) / 128),
            "020": tuple(get(f, f"retard{c}", sc) for c in (1, 3, 4, 2)),
            "032": (get(f, "adapt_add", sc), get(f, "adapt_mul", sc)),
            "033": (lam, get(f, "front", sc)),
            "036": (get(f, "rear", sc),),
            "055": (rpm, get(f, "idle_reg", sc2), get(f, "idle_learnt", sc2), None),
        }
        for g, vals in rows.items():
            own = vals[1:] if g in RPM_FIRST else vals
            if any(v is not None for v in own):
                out[g].append((t, [_txt(v) for v in vals]))
    return {g: v for g, v in out.items() if v}


# --- what was caught, and when it was sent --------------------------------

def caught(rows, bursts):
    """The adapter's catch: frames, lost (by the frame's counter), repeats
    (one burst's frame twice), gaps and their seconds, the 0x280 frames of
    the same span, and the frames of each page. On a `...-tel9` image by
    0x6B4, the frame of every pass."""
    rows = busframes.passes(rows)
    lost = repeats = gaps = 0
    gap_s = 0.0
    for a, b in zip(rows, rows[1:]):
        if b.t - a.t >= GAP_S:
            gaps += 1
            gap_s += b.t - a.t
            continue
        step = (b.counter - a.counter) % 16
        if step == 0:
            repeats += 1
        else:
            lost += step - 1
    beside = 0
    if rows:
        beside = (bisect.bisect_right(bursts, (rows[-1].t, float("inf")))
                  - bisect.bisect_left(bursts, (rows[0].t - 0.008,)))
    return dict(frames=len(rows), lost=lost, repeats=repeats, gaps=gaps,
                gap_s=gap_s, bursts=beside,
                pages=collections.Counter(r.page for r in rows))


def timing(rows, bursts):
    """(ms after the last 0x280 -> frames, ms before the next -> frames,
    page 0's times in the pass in ms). A frame with no burst within 20 ms
    on a side is left out of that side."""
    times = [t for t, _ in bursts]
    after, before = collections.Counter(), collections.Counter()
    for r in rows:
        k = bisect.bisect_right(times, r.t)
        if k and r.t - times[k - 1] < 0.02:
            after[round((r.t - times[k - 1]) * 1000)] += 1
        if k < len(times) and times[k] - r.t < 0.02:
            before[round((times[k] - r.t) * 1000)] += 1
    in_pass = [m59tel.scaled("pass", r.fields["pass"])
               for r in rows if "pass" in r.fields]
    return after, before, in_pass


# --- the cells ------------------------------------------------------------

def series(rows, name):
    """[(t, raw)] of one field, from the page that carries it."""
    return [(r.t, r.fields[name]) for r in rows if name in r.fields]


def evaluations(rows):
    """The roughness, one value an evaluation seen: ({cylinder: [(t,
    roughness in the threshold's unit)]}, evaluations the count's steps
    say were made between page 0's frames)."""
    out = {c: [] for c in CYLINDERS}
    made = 0
    if busframes.is_new(rows):
        for t, _, rough, step in evaluations_by_batch(rows):
            made += step
            for c, (t1, v) in rough.items():
                out[c].append((t1, m59tel.scaled(f"rough{c}", v)))
        return out, made
    batch = seen0 = seen1 = pair1 = None
    t0 = t1 = None                       # page 0's last frame; page 1's last taken
    for r in rows:
        if r.page == 0:
            b = r.fields["batch"]
            if t0 is not None and r.t - t0 < GAP_S:
                made += (b - batch) % BATCHES
            batch, t0 = b, r.t
            if seen0 != b:
                seen0 = b
                for c in (1, 3):
                    out[c].append((r.t, m59tel.scaled(f"rough{c}", r.fields[f"rough{c}"])))
        elif r.page == 1:
            pair = (r.fields["rough4"], r.fields["rough2"])
            if t0 is not None and r.t - t0 < FRESH_S:
                if seen1 == batch:
                    continue             # this evaluation's pair was taken
                seen1 = batch
                if pair == pair1 and r.t - t1 < FRESH_S:
                    continue             # the count stepped between the pages
            elif pair == pair1:
                continue                 # no count to go by: by the pair's change
            else:
                seen1 = None
            pair1, t1 = pair, r.t
            for c in (4, 2):
                out[c].append((r.t, m59tel.scaled(f"rough{c}", r.fields[f"rough{c}"])))
    return out, made


def evaluations_by_batch(rows):
    """A `...-tel9` capture's evaluations: [(t of its first frame, the
    count, {cylinder: (t, the raw roughness)}, how many the count says were
    made since the one before)]. 0x6B5 brings a cylinder a pass and the
    count with each, so one evaluation's four stand in the frames that show
    its count; above about 3,000 rpm the count turns before the four are
    through, and an evaluation has those it had time for."""
    out, last = [], None
    for r in rows:
        if r.page != busframes.CYL:
            continue
        b = r.fields["batch"]
        c = next(int(k[5:]) for k in r.fields if k.startswith("rough"))
        new = last is None or r.t - last[0] >= GAP_S or b != last[1]
        if new:
            step = 0 if last is None or r.t - last[0] >= GAP_S else (b - last[1]) % BATCHES
            out.append((r.t, b, {}, step))
        out[-1][2].setdefault(c, (r.t, r.fields[f"rough{c}"]))
        last = (r.t, b)
    return out


def rises(samples, cleared=False):
    """[(t, rise)] of a cell's samples [(t, value)]. A value under the one
    before: with `cleared` the cell was cleared and what it shows was
    counted since (a count); without, a fall and no rise (a retard)."""
    out = []
    for (_, a), (t, b) in zip(samples, samples[1:]):
        if b > a:
            out.append((t, b - a))
        elif b < a and cleared and b:
            out.append((t, b))
    return out


def misfires(rows):
    """{cylinder: [(t, misfires counted since the frame before)]}."""
    return {c: rises(series(rows, f"misf{c}"), cleared=True) for c in CYLINDERS}


def retards(rows):
    """{cylinder: ([(t, degCA)], [(t, the rise in degCA)])}: every sample
    of the knock control's retard and its rises, the knocks."""
    out = {}
    for c in CYLINDERS:
        s = series(rows, f"retard{c}")
        out[c] = ([(t, m59tel.scaled(f"retard{c}", v)) for t, v in s],
                  [(t, m59tel.scaled(f"retard{c}", v)) for t, v in rises(s)])
    return out


def band_learnt(rows):
    """Seconds at which page 0 first shows the crank wheel's band 1
    learnt; 0.0 if its first frame does, None if none does."""
    first = True
    for r in rows:
        if "band1" in r.fields:
            if r.fields["band1"]:
                return 0.0 if first else r.t
            first = False
    return None


def figures(rows, bursts):
    """Every figure of a stretch of rows, as the reports print them."""
    rough, made = evaluations(rows)
    lam = [m59tel.scaled("lambda", v) for _, v in series(rows, "lambda")]
    loads = [v for _, v in series(rows, "load")]
    counted = [v for _, v in series(rows, "counting")]
    ret = retards(rows)
    return dict(
        rpm=statistics.median(r for _, r in bursts) if bursts else None,
        load=statistics.median(loads) if loads else None,
        counting=sum(counted) / len(counted) if counted else None,
        rough={c: [v for _, v in rough[c]] for c in CYLINDERS},
        made=made,
        misf={c: sum(n for _, n in v) for c, v in misfires(rows).items()},
        retard={c: max((v for _, v in ret[c][0]), default=None) for c in CYLINDERS},
        knocks={c: len(ret[c][1]) for c in CYLINDERS},
        lam=lam,
        front=[m59tel.scaled("front", v) for _, v in series(rows, "front")],
        rear=[m59tel.scaled("rear", v) for _, v in series(rows, "rear")],
        altitude=[m59tel.scaled("altitude", v) for _, v in series(rows, "altitude")],
        add=[m59tel.scaled("adapt_add", v) for _, v in series(rows, "adapt_add")],
        mul=[m59tel.scaled("adapt_mul", v) for _, v in series(rows, "adapt_mul")],
    )


# --- against VCDS ---------------------------------------------------------

def vcds_counts(samples, field, to_counts):
    """[(t, counts)] of one field of a group's samples; a cell that does
    not read is left out."""
    out = []
    for t, cells in samples:
        try:
            out.append((t, to_counts(cells[field - 1])))
        except (ValueError, IndexError):
            continue
    return out


def frame_counts(rows, name, to_counts):
    return [(t, to_counts(v)) for t, v in series(rows, name)]


def agreement(samples, frame, offset, held, window=WINDOW_S, shift=0):
    """(agreeing, compared) of VCDS's `samples` moved by `offset` onto the
    frame's [(t, counts)]: a sample agrees with a value the frame showed
    within `window` of it (`held`), or lying between the smallest and the
    largest it showed, give or take its largest step between two frames
    there. A sample with no frame near is not compared.
    `shift` is added to the frame's counts (a scale's zero, tried when a
    field falls short)."""
    times = [t for t, _ in frame]
    ok = n = 0
    for t, v in samples:
        a = bisect.bisect_left(times, t + offset - window)
        b = bisect.bisect_right(times, t + offset + window)
        if a == b:
            continue
        near = [frame[k][1] + shift for k in range(a, b)]
        n += 1
        if held:
            ok += v in near
        else:                            # it may turn between two frames
            step = max([abs(q - p) for p, q in zip(near, near[1:])] + [1])
            ok += min(near) - step <= v <= max(near) + step
    return ok, n


def median_difference(samples, frame, offset):
    """The median of VCDS's counts less the frame's at the same moment
    (between its two frames either side, no more than 0.1 s apart); None
    with fewer than five such samples. For a cell that moves between two
    frames: a scale's zero that is off shows here, where the samples one
    by one still fall inside what the frame showed."""
    times = [t for t, _ in frame]
    diffs = []
    for t, v in samples:
        k = bisect.bisect_right(times, t + offset)
        if 0 < k < len(frame) and times[k] - times[k - 1] <= 0.1:
            (t0, v0), (t1, v1) = frame[k - 1], frame[k]
            diffs.append(v - (v0 + (v1 - v0) * (t + offset - t0) / (t1 - t0)))
    return statistics.median(diffs) if len(diffs) >= 5 else None


def _share(pairs, offset):
    """(the agreeing share of a log's fields at `offset`, the samples
    compared); (0.0, 0) unless half of every field's samples have a frame
    near."""
    ok = n = 0
    for samples, frame, held in pairs:
        a, b = agreement(samples, frame, offset, held)
        if b < len(samples) / 2:
            return 0.0, 0
        ok, n = ok + a, n + b
    return (ok / n if n else 0.0), n


def own_offset(pairs, span):
    """(offset, agreeing share) at which a log's own values agree best
    with the frame's, over a capture `span` seconds long; None with
    nothing that moves to go by. `pairs`: [(VCDS's samples, the frame's
    counts, held)] of its fields."""
    pairs = [p for p in pairs
             if p[1] and len({v for _, v in p[0]}) >= 3]
    if not pairs:
        return None
    n_grid = int(span / GRID_S) + 2
    j_hi = max(round(p[0][-1][0] / GRID_S) for p in pairs) + 1
    pad = j_hi + 1                       # a log may overhang either end
    fields = []
    for samples, frame, _ in pairs:
        times = [t for t, _ in frame]
        lo = [1 << 30] * (n_grid + 2 * pad)
        hi = [-(1 << 30)] * (n_grid + 2 * pad)
        for i in range(n_grid):
            a = bisect.bisect_left(times, i * GRID_S - WINDOW_S)
            b = bisect.bisect_right(times, i * GRID_S + WINDOW_S)
            if a < b:
                near = [frame[k][1] for k in range(a, b)]
                lo[i + pad], hi[i + pad] = min(near), max(near)
        take = samples[::max(1, len(samples) // SEARCH_SAMPLES)]
        fields.append((lo, hi, [round(t / GRID_S) + pad for t, _ in take],
                       [v for _, v in take]))
    scores = []
    for o in range(-j_hi, n_grid):
        score = 0
        for lo, hi, js, vs in fields:
            for j, v in zip(js, vs):
                low, high = lo[j + o], hi[j + o]
                if low <= v <= high:
                    score += 1
                elif low <= high:        # a frame there, and another value
                    score -= 1
        scores.append((score, o))
    scores.sort(reverse=True)
    tops = []
    for score, o in scores:
        if all(abs(o - q) * GRID_S >= 1.0 for q in tops):
            tops.append(o)
            if len(tops) == 5:
                break
    best = max((_share(pairs, o * GRID_S + k * 0.01), -abs(k), o * GRID_S + k * 0.01)
               for o in tops for k in range(-10, 11))
    (share, _), _, offset = best
    # the middle of the stretch of offsets that agree as well: a sample
    # agrees for as long as the window reaches its value
    edge = {}
    for way in (-1, 1):
        k = 0
        while k < 30 and _share(pairs, offset + way * (k + 1) * 0.01)[0] >= share - 0.01:
            k += 1
        edge[way] = offset + way * k * 0.01
    offset = round((edge[-1] + edge[1]) / 2, 2)
    share = _share(pairs, offset)[0]
    elsewhere = max(_share(pairs, offset + d)[0] for d in ELSEWHERE_S)
    if share - elsewhere < STANDS_OUT:
        return None                      # as good anywhere: it tells nothing
    return offset, share


def refined(pairs, offset, reach):
    """`offset` moved by up to `reach` seconds to where the log's fields
    agree best; as it was when nothing in the log tells."""
    steps = int(reach / 0.02)
    best = max((_share(pairs, offset + k * 0.02), -abs(k), offset + k * 0.02)
               for k in range(-steps, steps + 1))
    return best[2]


def set_logs(rows, bursts, logs, given=(), second=()):
    """Each VCDS log set on the capture: [(path, its groups, the seconds
    to add to its time or None, how)], `how` one of "given", "its own
    values (N % agree)", "its header's clock", "engine speed", or why not.
    `second`: the rows of 0x6B1, whose cells set a log as the first's do."""
    import cutscan
    import weakcontext
    span = max(rows[-1].t if rows else 0.0, bursts[-1][0] if bursts else 0.0)

    def clock(path):
        try:
            return weakcontext.header_clock(path)
        except (OSError, SystemExit):
            return None

    out, anchors = [], []
    for k, path in enumerate(logs):
        groups = cutscan.read_vcds(path)
        pairs = [(vcds_counts(groups[g], f, to_v),
                  frame_counts(second if is2 else rows, name, to_f), held)
                 for g, f, name, _, to_v, to_f, held, is2 in held_cells(bool(second))
                 if g in groups]
        pairs = [p for p in pairs if p[0] and p[1]]
        entry = [path, groups, None, "nothing in it sets it on the capture", pairs]
        if k < len(given) and given[k] is not None:
            entry[2:4] = given[k], "given"
        else:
            found = own_offset(pairs, span)
            if found and found[1] >= SET_BY_VALUES:
                entry[2:4] = found[0], f"its own values ({100 * found[1]:.0f} % agree)"
        if entry[2] is not None and clock(path) is not None:
            anchors.append((clock(path), entry[2]))
        out.append(entry)
    for e in out:                        # a driving log: by engine speed
        if e[2] is not None:
            continue
        rpm = sorted((t, float(cells[0])) for g in RPM_GROUPS
                     for t, cells in e[1].get(g, ())
                     if cells and cells[0].strip().isdigit())
        if rpm and max(r for _, r in rpm) - min(r for _, r in rpm) >= 500:
            try:
                e[2:4] = (refined(e[4], cutscan.align(rpm, bursts[::5]), 1.0),
                          "engine speed")
            except SystemExit:
                continue
            if clock(e[0]) is not None:
                anchors.append((clock(e[0]), e[2]))
    for e in out:                        # the rest: by the laptop's clock
        c = clock(e[0])
        if e[2] is None and anchors and c is not None:
            delta, off0 = min((((c - c0 + 43200) % 86400 - 43200, off0)
                               for c0, off0 in anchors), key=lambda x: abs(x[0]))
            e[2:4] = refined(e[4], off0 + delta, 2.0), "its header's clock"
    return [tuple(e[:4]) for e in out]


Compared = collections.namedtuple(
    "Compared", "group field what n share wide chance shift median agrees")


def against_vcds(rows, bursts, logs, given=(), second=()):
    """[(path, offset, how, [Compared])]: for each field of a log that the
    frame carries, the samples compared, the share that agrees, the share
    within `WIDE_S`, what chance gives (the same samples elsewhere in the
    log), the shift of the frame's counts that would make a held cell
    agree (or None), a moving cell's median difference in counts, and the
    verdict. `second`: the rows of 0x6B1, held to VCDS by `VCDS_CELLS2`."""
    out = []
    for path, groups, offset, how in set_logs(rows, bursts, logs, given, second):
        fields = []
        for g, f, name, what, to_v, to_f, held, is2 in held_cells(bool(second)):
            if g not in groups or offset is None:
                continue
            samples = vcds_counts(groups[g], f, to_v)
            frame = frame_counts(second if is2 else rows, name, to_f)
            ok, n = agreement(samples, frame, offset, held)
            if not n:
                continue
            wide_ok, wide_n = agreement(samples, frame, offset, held, WIDE_S)
            chance = [agreement(samples, frame, offset + d, held) for d in ELSEWHERE_S]
            chance = [a / b for a, b in chance if b >= n / 2]
            shift = median = None
            if held:
                if ok / n < AGREES:
                    tried = max((agreement(samples, frame, offset, held, shift=d)[0],
                                 -abs(d), d) for d in range(-8, 9) if d)
                    if tried[0] / n >= AGREES:
                        shift = tried[2]
            else:
                median = median_difference(samples, frame, offset)
            agrees = ok / n >= AGREES and (
                median is None or abs(median) <= MEDIAN_WITHIN.get(name, MEDIAN_COUNTS))
            fields.append(Compared(g, f, what, n, ok / n, wide_ok / wide_n,
                                   max(chance) if chance else None, shift,
                                   median, agrees))
        out.append((path, offset, how, fields))
    return out


def code_cylinder(what):
    """The cylinder a cell is by the ECU's code, from the tool's own name
    for it: "cylinder 3's retard", or a knock slot (slots 0-3 are
    cylinders 1, 3, 4, 2); None for a cell of no one cylinder."""
    m = re.search(r"cylinder (\d)", what)
    if m:
        return int(m.group(1))
    m = re.search(r"slot (\d)", what)
    return (1, 3, 4, 2)[int(m.group(1))] if m else None


def label_words(labels, group, field, what):
    """VCDS's label for a field in a line, or None without one -- the
    reader's own copy (`vcdslabels.py`), never the repository's. **Where
    it names another cylinder than the ECU's code, the line says so: the
    code is trusted.**"""
    label = labels.get((group, field)) if labels else None
    if label is None:
        return None
    text = f'"{vcdslabels.words(label)}"'
    by_code = code_cylinder(what)
    named = vcdslabels.disagrees(label, by_code)
    if named is not None:
        text += (f" -- the label names cylinder {named}; by the ECU's code "
                 f"it is cylinder {by_code}, and the code is trusted")
    return text


def report_labels(name, labels, where, second, out=sys.stdout):
    """VCDS's label for every field the frames carry, a line each."""
    print(f"{name}: VCDS's label for what the frame"
          + ("s carry" if second else " carries")
          + f" -- the reader's own copy, {where}", file=out)
    seen = set()
    for g, f, _, what, _, _, _, _ in sorted(held_cells(bool(second)),
                                            key=lambda c: (c[0], c[1])):
        text = label_words(labels, g, f, what)
        if text is None or (g, f) in seen:
            continue
        seen.add((g, f))
        print(f"  {g}.{f}  {what:30s} {text}", file=out)
    if not seen:
        print("  it holds none of them", file=out)


def report_vcds(name, rows, bursts, logs, given=(), out=sys.stdout, second=(),
                labels=None):
    """Prints the frame against the logs; True when every field compared
    agrees and every log could be set. `labels`: VCDS's label
    (`vcdslabels.load()`), its words under each field that has one."""
    if not rows:
        report(name, rows, bursts, out)
        return False
    good = True
    compared = 0
    for path, offset, how, fields in against_vcds(rows, bursts, logs, given, second):
        log = os.path.basename(path)
        if offset is None:
            print(f"{log}: NOT SET on the capture ({how}); give --offset", file=out)
            good = False
            continue
        print(f"{log}: capture = VCDS {offset:+.2f} s, by {how}", file=out)
        if not fields:
            print("  no field of it is in the frame, or no frame beside it", file=out)
        for c in fields:
            compared += 1
            line = (f"  {c.group}.{c.field}  {c.what:42s} {c.n:5d} samples  "
                    f"{100 * c.share:5.1f} % agree  (elsewhere in the log "
                    + ("-" if c.chance is None else f"{100 * c.chance:.0f} %") + ")  ")
            if c.median is not None:
                line += f"median {c.median:+.1f} counts  "
            if c.agrees:
                line += "agrees"
            else:
                good = False
                line += f"DISAGREES ({100 * c.wide:.0f} % within {WIDE_S} s"
                if c.shift is not None:
                    line += f"; agrees with the frame's counts {c.shift:+d}"
                line += ")"
            print(line, file=out)
            text = label_words(labels, c.group, c.field, c.what)
            if text:
                print(f"         the label: {text}", file=out)
    if not compared:
        good = False
    print(f"{name}: " + ("every field of VCDS's that the frame carries agrees"
                         if good else "NOT every field agrees -- see above"),
          file=out)
    return good


# --- against the readings without the frame -------------------------------

#: The ECU's cylinder counter -> the cylinder it names: the knock
#: control's slot is (counter - 2) mod 4, slots 0-3 cylinders 1, 3, 4, 2
#: (`ecu/README.md`, *Knock control*).
COUNTER_CYL = {c: (1, 3, 4, 2)[(c - 2) % 4] for c in range(4)}
FIRING = (1, 3, 4, 2)
#: `--bus`: a standing idle this long and more is read; the counter's
#: step holds when this share of a run's frames take it.
BUS_RUN_S = 60.0
STEP_HOLDS = 0.9
#: The counter steps to the next cylinder about 0.8 of the way through
#: the span `cylscan.py` dates a stroke by (`90`, `91`: every frame of
#: the step after it stands at 0.6 to 1.0 of the span, most at 0.8 to
#: 0.9; 19/12/2026), so the step is read on the frames in the span's
#: first `STEP_SPAN` alone -- over the whole span it holds for 87-88 %
#: of the frames, the rest a step on, which is timing and not a name.
STEP_SPAN = 0.7


def _mean(xs):
    return sum(xs) / len(xs) if xs else None


def names_against(runs, rows, deviation):
    """[dict] for each standing idle of `BUS_RUN_S` and more: t0, t1,
    named (the mark stands clear), dev (the mark's deviation by cylinder,
    or None), rough (the ECU's mean roughness by cylinder over the run),
    weakest and roughest, step (the firing-order step from the ECU's
    counter's cylinder to the mark's, the most frequent) and its share."""
    ev, _ = evaluations(rows)
    out = []
    for run in runs:
        t0, t1 = run.T[1], run.T[-1]
        if t1 - t0 < BUS_RUN_S:
            continue
        rough = {c: _mean([v for t, v in ev[c] if t0 <= t <= t1]) for c in CYLINDERS}
        dev = deviation(run) if run.named else None
        steps = collections.Counter()
        if run.named:
            for r in rows:
                if "cyl" not in r.fields or not t0 <= r.t <= t1:
                    continue
                i = bisect.bisect_right(run.T, r.t) - 1
                if i < 1 or i + 1 >= len(run.T):
                    continue
                if (r.t - run.T[i]) / (run.T[i + 1] - run.T[i]) > STEP_SPAN:
                    continue             # the counter may have turned already
                ecu = COUNTER_CYL[r.fields["cyl"]]
                steps[(FIRING.index(run.cyl(i)) - FIRING.index(ecu)) % 4] += 1
        step, share = None, None
        if steps:
            step, k = steps.most_common(1)[0]
            share = k / sum(steps.values())
        have = all(v is not None for v in rough.values())
        out.append(dict(
            t0=t0, t1=t1, named=run.named, dev=dev,
            rough=rough if have else None,
            weakest=min(dev, key=dev.get) if dev else None,
            roughest=max(rough, key=rough.get) if have else None,
            step=step, share=share))
    return out


def pulls_against(pulls, rows):
    """[(pull, {cylinder: the largest retard degCA}, knocks by cylinder)]
    for `knockbus.scan()`'s pulls, from the frame over the same seconds."""
    ret = retards(rows)
    out = []
    for p in pulls:
        top, knocks = {}, {}
        for c in CYLINDERS:
            samples, rises_ = ret[c]
            top[c] = max([v for t, v in samples if p.t0 - 0.1 <= t <= p.t1 + 0.1],
                         default=None)
            knocks[c] = sum(1 for t, _ in rises_ if p.t0 - 0.1 <= t <= p.t1 + 0.1)
        out.append((p, top, knocks))
    return out


def report_bus(path, out=sys.stdout):
    """Prints the frame against the mark's names and knockbus's pulls;
    False when the counter's step is not one step in a named run or
    differs between runs, or the capture has no frame."""
    import cylscan
    import knockbus
    frames = canlog.parse_file(path)
    rows, bursts = read(path, frames)
    name = os.path.basename(path)
    if not rows:
        report(name, rows, bursts, out)
        return False
    good = True
    data = cylscan.read(path, frames)
    named = names_against(cylscan.idle_runs(data), rows, cylscan.deviation)
    print(f"{name}: the names -- the camshaft's mark (cylscan.py) against the "
          f"ECU's own", file=out)
    if not named:
        print(f"  no standing idle of {BUS_RUN_S:.0f} s", file=out)
    steps = set()
    for n in named:
        line = f"  {n['t0']:7.0f} s {n['t1'] - n['t0']:5.0f} s  "
        if n["rough"]:
            line += "ECU roughness " + "  ".join(
                f"{c} {n['rough'][c]:+.2f}" for c in cylscan.SHOWN)
            line += f"  roughest {n['roughest']}"
        else:
            line += "ECU roughness: a cylinder unread"
        if not n["named"]:
            print(line + "  | the mark names nothing here", file=out)
            continue
        if n["dev"]:
            line += (f"  | mark " + "  ".join(f"{c} {n['dev'][c]:+.1f}" for c in cylscan.SHOWN)
                     + f"  weakest {n['weakest']}")
            if n["roughest"] is not None:
                line += "  same" if n["weakest"] == n["roughest"] else "  differ"
        if n["step"] is not None:
            line += (f"  | counter's step {n['step']} ({100 * n['share']:.0f} %)")
            if n["share"] < STEP_HOLDS:
                line += " NOT ONE STEP"
                good = False
            steps.add(n["step"])
        print(line, file=out)
    if len(steps) > 1:
        print(f"  the counter's step differs between runs: {sorted(steps)}", file=out)
        good = False
    pulls, _ = knockbus.scan(knockbus.read(path, frames))
    print(f"{name}: the pulls -- knockbus.py's b4 - b1 against the frame's "
          f"retards (degCA)", file=out)
    if not pulls:
        print("  no pull", file=out)
    for p, top, knocks in pulls_against(pulls, rows):
        shown = {c: v for c, v in top.items() if v is not None}
        line = (f"  {p.t0:7.1f}-{p.t1:7.1f} s  to {p.top:4.0f} rpm  bus {p.retard:2d} "
                f"bits {p.knocks} knocks  | frame ")
        if shown:
            line += "  ".join(f"{c} {shown[c]:4.1f}" for c in cylscan.SHOWN if c in shown)
            worst = max(shown, key=shown.get)
            line += (f"  largest on {worst}" if shown[worst] else "  none")
            line += "  knocks " + " ".join(f"{c}:{knocks[c]}" for c in cylscan.SHOWN)
        else:
            line += "no frame of page 2"
        print(line, file=out)
    print(f"{name}: " + ("the mark holds to the ECU's counter, one step in every run"
                         if good and steps else
                         "no named run to hold the mark to" if good else
                         "the mark does NOT hold to the ECU's counter -- see above"),
          file=out)
    return good


#: `--knocks`: a rise whose first step is given back within this is a
#: stored retard put back on entering a region, not a knock (`91`: a
#: knock's first step back after 1.69-2.38 s, the one value put back
#: after 0.52 s).
PUT_BACK_S = 1.0
RETARD_STEP = 0.75
#: One knock is one step of its slot's retard: 4 map steps under 2,520
#: rpm and from 5,000, 6 between (`ecu/README.md`, *Knock control*, *What
#: a knock costs*). A rise from nought of any other size is a region's
#: stored value put back whole (`103`, 22/12/2026: three knocks at 3,925
#: rpm in 5th, then their 10.5 degCA put back some twenty-five times in
#: three minutes, each held and so booked as a knock by `PUT_BACK_S`
#: alone; docs/engine-health/refuted.md D21).
KNOCK_STEPS = (3.0, 4.5)
#: The control works from this load `A6` (the same section); under it
#: the retard reads 0 whatever a slot holds, and what a slot holds comes
#: back as the load passes it. A rise from nought with the load under it
#: on a frame of page 0 inside `KNOCK_ON_S` before is that return, not a
#: knock -- which books a knock in the first `KNOCK_ON_S` over the gate
#: as a value put back too: the two cannot be told apart there.
KNOCK_LOAD = 50
KNOCK_ON_S = 0.4
#: Page 2 comes every 40 ms; where the adapter lost frames for this long
#: or longer a rise from nought of two steps is two knocks (`101` at
#: 408.7 s: 6.0 degCA over a gap of 0.34 s at 5,619 rpm) -- one rise here.
KNOCK_GAP_S = 0.12


def knocks(rows):
    """[(t, cylinder, degCA risen, 'knock' or 'put back')] for every rise
    of the four retards, in time's order.

    A knock: a rise of one step (`KNOCK_STEPS`; two over lost frames,
    `KNOCK_GAP_S`) from nought with the control already working
    (`KNOCK_LOAD`, `KNOCK_ON_S`), or a rise of a
    step or less -- a step cut at the limit -- on a retard already held;
    and none of it given back within `PUT_BACK_S`. Rows without the load
    (no frame of page 0) are judged on the size and the giving back
    alone."""
    out = []
    load = series(rows, "load")
    load_t = [t for t, _ in load]

    def working(t):
        a = bisect.bisect_left(load_t, t - KNOCK_ON_S)
        b = bisect.bisect_right(load_t, t)
        return all(v >= KNOCK_LOAD for _, v in load[a:b])

    for c, (samples, _) in retards(rows).items():
        for i in range(1, len(samples)):
            t, v = samples[i]
            before = samples[i - 1][1]
            rise = v - before
            if rise <= 0:
                continue
            sizes = KNOCK_STEPS
            if t - samples[i - 1][0] >= KNOCK_GAP_S:
                sizes += tuple(2 * step for step in KNOCK_STEPS)
            if before:
                kind = "knock" if rise <= max(KNOCK_STEPS) else "put back"
            elif rise not in sizes or not working(t):
                kind = "put back"
            else:
                kind = "knock"
            for t2, v2 in samples[i + 1:]:
                if v2 != v:
                    if t2 - t < PUT_BACK_S and v2 == v - RETARD_STEP:
                        kind = "put back"
                    break
            out.append((t, c, rise, kind))
    return sorted(out)


def own_counts(second, bursts=None):
    """The knock control's own counts and the camshaft's edge from 0x6B6's
    page 11 (release 19 on): {"cylinders": {cylinder: [knocks by the
    reference, by the level outright, stored retards put back]}, "over":
    {cylinder: the ignitions the ECU judged, all four cylinders', between
    that cylinder's first frame and its last -- what its counts are of},
    "judged": the ignitions judged from the page's first frame to its
    last, "frames", "edge": Counter of the edge's place with the engine
    turning, "edge_still": the same with it stopped (`bursts`, 0x280's
    [(t, rpm)]; without it every frame counts as turning), "learnt": the
    set of the places the ECU had learnt for it, degCA}, or None for a
    capture without the page. The ECU's counts turn over and are never
    set: each is the sum of its steps from one frame of a slot to the
    next, so what happened before the capture's first frame of a slot is
    not in it -- **and a cylinder's counts are of its own stretch alone**
    (the audit's A035.3: the page brings a slot a time, so the four begin
    and end at four moments; the ignitions judged from the first page to
    the last are more than any cylinder's counts cover)."""
    pages = [r for r in second if "knock_slot" in r.fields]
    if not pages:
        return None
    cyl = {c: [0, 0, 0] for c in CYLINDERS}
    over = {c: 0 for c in CYLINDERS}
    last, judged, was, at = {}, 0, None, {}
    times = [t for t, _ in bursts] if bursts else []
    edge, still = collections.Counter(), collections.Counter()
    for r in pages:
        f = r.fields
        now = (f["knock_ref"], f["knock_level"], f["knock_put"])
        c = f["knock_cylinder"]
        if was is not None:
            judged += (f["knock_judged"] - was) & 0xFFFF
        was = f["knock_judged"]
        if c in last:
            for k in range(3):
                cyl[c][k] += (now[k] - last[c][k]) & 0xFF
            over[c] += judged - at[c]
        last[c], at[c] = now, judged
        k = bisect.bisect_right(times, r.t) - 1
        turning = not bursts or (k >= 0 and r.t - times[k] < 1.0 and bursts[k][1] > 0)
        (edge if turning else still)[f["cam_edge"]] += 1
    return {"cylinders": cyl, "over": over, "judged": judged, "frames": len(pages),
            "edge": edge, "edge_still": still,
            "learnt": sorted({r.fields["cam_ref"] for r in pages})}


def report_own_counts(second, out=sys.stdout, found=None, bursts=None):
    """Prints `own_counts()`; `found`: `knocks()`'s reading of the retards,
    set beside it. **A rate only where every cylinder's counts have a
    stretch of their own**, and then of those stretches: a cylinder is a
    quarter of the ignitions judged in its."""
    own = own_counts(second, bursts)
    if own is None:
        return
    print(f"  the ECU's own counts of its decisions (0x6B6's page 11, {own['frames']} frames; what "
          f"the knock control decided, not what the engine did):", file=out)
    print("     cyl   by the reference   by the level   put back   of ignitions judged"
          + ("     the retard's rises read as knocks / as put back" if found is not None else ""), file=out)
    for c in CYLINDERS:
        r, lv, pb = own["cylinders"][c]
        beside = ""
        if found is not None:
            beside = (f"     {sum(1 for k in found if k[1] == c and k[3] == 'knock'):6d} / "
                      f"{sum(1 for k in found if k[1] == c and k[3] != 'knock')}")
        print(f"      {c}   {r:16d}   {lv:12d}   {pb:8d}   {own['over'][c]:19,d}{beside}", file=out)
    n = sum(v[0] + v[1] for v in own["cylinders"].values())
    covered = sum(own["over"].values()) / 4          # each cylinder's own ignitions in its stretch
    if not all(own["over"].values()):
        rate = ("; no rate: " + ", ".join(f"cylinder {c}" for c in CYLINDERS if not own["over"][c])
                + " came once or never, its counts cover nothing")
    elif n:
        rate = f", a knock decided in one of {covered / n:,.0f} of the ignitions the counts cover"
    else:
        rate = ", no knock decided"
    print(f"     {own['judged']:,} ignitions judged from the page's first frame to its last{rate}", file=out)
    words = lambda e: ", ".join(f"{v} in {n} frames" for v, n in sorted(e.items()))  # noqa: E731
    print("  the camshaft's edge on the crank wheel (half teeth behind the gap, 3 degCA each), the engine "
          "turning: " + (words(own["edge"]) or "no frame")
          + (f"; with it stopped {words(own['edge_still'])}" if own["edge_still"] else "")
          + f"; the place the ECU has learnt for it {' to '.join(str(x) for x in own['learnt'][::max(1, len(own['learnt']) - 1)])} degCA",
          file=out)
    print("     (the page holds the edge's last place and no word that an edge came: a place that "
          "repeats is the camshaft staying or the sensor silent, and the fault page says which)", file=out)


#: A rise of the retard may be heard so long after the page whose count has its knock (a
#: cylinder's retard comes every 40 ms), and so little before the page that did not have it yet.
HEARD_LATE, HEARD_EARLY = 0.1, 0.05
#: A silence of page 13 longer than this with another count behind it: how far the count went is
#: not known (it may have turned over, or the ECU begun anew), and it is taken up afresh.
HEARD_GAP = 2.6

#: One knock the ECU decided: `at` its number from the capture's first page on, decided after
#: `since` (the last page whose count had not got to it) and by `until` (the first whose had);
#: `rise` the time of its own rise of the retard, None where that is not certain.
Heard = collections.namedtuple("Heard", "at cylinder loud limit since until rise")


def _placed(windows, rises):
    """{index of a window: its rise}: `windows` [(from, to)] and `rises`, both in time's order,
    set on each other in order, as many as can be, and **only those that come out the same from
    either end** -- where there are more knocks than rises, or more rises, which is whose is not
    known, and is not said."""
    first, k = {}, 0
    for i, (a, b) in enumerate(windows):
        while k < len(rises) and rises[k] < a:
            k += 1
        if k < len(rises) and rises[k] <= b:
            first[i], k = rises[k], k + 1
    last, k = {}, len(rises) - 1
    for i in range(len(windows) - 1, -1, -1):
        a, b = windows[i]
        while k >= 0 and rises[k] > b:
            k -= 1
        if k >= 0 and rises[k] >= a:
            last[i], k = rises[k], k - 1
    return {i: t for i, t in first.items() if last.get(i) == t}


def _begun_anew(pages):
    """The indexes of the page-13 rows before which the ECU's count begins anew, or may have: a
    count that went back, one that went on over a silence -- and **a silence with the same count on
    both sides that no record carries over** (the audit's A036.5): only a record known before it and
    shown again behind it, the same in every byte, says that it is still the same count. Other
    knocks under a number already known, however many pages later, put the new beginning in the
    silences since that number was last shown that nothing carries over, else in all of them, or
    before that page where there was none. **A count at nought is empty only while it has not moved
    since its own beginning and no record has been shown**: one that turned over to nought is a count
    like any other (the audit's A036.5a), and the step back to a nought begun anew is none of its own (A036.5b)."""
    anew = set()
    while True:
        kept, gaps, open_, wrong, n, live = {}, [], set(), set(), 0, False
        for i, r in enumerate(pages):
            now = r.fields["heard_n"]
            step = (now - pages[i - 1].fields["heard_n"]) & 0xFF if i else 0
            quiet = i > 0 and r.t - pages[i - 1].t > HEARD_GAP
            shown = list(busframes.m59bus.heard(r.fields))
            if i in anew or step > 128 or (quiet and step):
                anew.add(i)
                wrong |= open_
                kept, gaps, open_, live = {}, [], set(), bool(now or shown)
            else:
                live = live or bool(now or step or shown)
                if quiet and live:
                    gaps.append(i)
                    open_.add(i)
            n += step
            for number, *x in shown:
                at = n - ((now - number) & 0xFF)
                if at in kept:
                    since = {g for g in gaps if g > kept[at][0]}
                    if kept[at][1] != x:
                        wrong |= since & open_ or since or {i}
                    else:
                        open_ -= since
                kept[at] = (i, x)
            if wrong:
                break
        wrong |= open_
        if not wrong:
            return anew
        anew |= wrong


def heard_knocks(second, found=()):
    """0x6B6's page 13 (release 20 on) knock by knock: ([Heard], [(since, until)] of every knock
    the count went on by whose record never came, the silences [(from, to)]), or None for a
    capture without the page. **The count says when a knock was decided, between two pages; the
    page that brings its record may be seconds later** (the audit's A036.5). A rise among `found`
    (`knocks()`'s) is a knock's only inside that stretch, in order, and only where no other
    reading of the two rows is as good; a record that never came may have been any cylinder's,
    so it is tried as this one's and as another's. A knock decided before the first page, or in
    a silence, is not in it -- **but its rise may come just behind, so it stands for one there**:
    no rise by the first page's time and `HEARD_LATE`, or in a silence, is anybody's for certain
    unless the count was at nought. What is a silence, `_begun_anew()` says."""
    pages = [r for r in second if "heard_n" in r.fields]
    if not pages:
        return None
    n = base = 0
    was, spans, got, silent, anew = None, {}, {}, [], _begun_anew(pages)
    before = []                        # (the number they stand before, from, to): knocks not known of
    for i, r in enumerate(pages):
        now = r.fields["heard_n"]
        shown = {number: x for number, *x in busframes.m59bus.heard(r.fields)}
        step = (now - was.fields["heard_n"]) & 0xFF if was is not None else 0
        if was is None:
            if now or shown:
                before.append((0, float("-inf"), r.t))
        elif i in anew:
            silent.append((was.t, r.t))
            base = n = n + 256
            before.append((n, was.t, r.t))
        elif was is not None:
            for _ in range(step):
                n += 1
                spans[n] = (was.t, r.t)
        was = r
        for number, (c, loud, limit) in shown.items():
            at = n - ((now - number) & 0xFF)
            if at > base:
                got.setdefault(at, (c, loud, limit))
    rise = {}
    for c in CYLINDERS:
        times = [k[0] for k in found if k[1] == c and k[3] == "knock"]
        ways = []
        for lost in (False, True):
            for unknown in (False, True):
                of = [(at, *spans[at]) for at in spans if (got[at][0] == c if at in got else lost)]
                for at, a, b in before if unknown else ():
                    of += [(at + 0.5, a, b)] * sum(a - HEARD_EARLY <= t <= b + HEARD_LATE for t in times)
                of.sort()
                placed = _placed([(a - HEARD_EARLY, b + HEARD_LATE) for _, a, b in of], times)
                ways.append({of[i][0]: t for i, t in placed.items()})
        rise.update({at: t for at, t in ways[0].items() if at in spans and all(w.get(at) == t for w in ways)})
    return ([Heard(at, *got[at], *spans[at], rise.get(at)) for at in sorted(got)],
            [spans[at] for at in sorted(spans) if at not in got], silent)


def loudness(second, found=()):
    """`heard_knocks()`'s records as [(when -- its own rise of the retard, else the first page
    whose count has it --, whether that is the rise's, the cylinder, how loud, what it was held
    to)], or None for a capture without the page."""
    heard = heard_knocks(second, found)
    if heard is None:
        return None
    return [(k.until if k.rise is None else k.rise, k.rise is not None, k.cylinder, k.loud, k.limit)
            for k in heard[0]]


def _rises(run, found):
    """How many of `found`'s knocks lie in the stretch `run` ([Heard]) was decided in."""
    return sum(1 for t, c, _, kind in found if c == run[0].cylinder and kind == "knock"
               and run[0].since - HEARD_EARLY <= t <= run[-1].until + HEARD_LATE)


def report_loudness(second, found=(), out=sys.stdout):
    """Prints `heard_knocks()`, those of one cylinder that follow each other within a second as
    one run: a knock whose own rise is known by that second, else the stretch it was decided in,
    and how many of a run have theirs."""
    heard = heard_knocks(second, found)
    if heard is None:
        return
    records, lost, silent = heard
    print(f"  how loud each was (0x6B6's page 13): the window's level over what the ECU held it to; the count went "
          f"on by {len(records) + len(lost)}, {len(records)} records came"
          + (f", {len(lost)} never did (between " + ", ".join(f"{a:.1f} and {b:.1f} s" for a, b in sorted(set(lost))) + ")"
             if lost else "")
          + "; a knock ends with the step later it brings, a sound that is none stays as loud", file=out)
    for a, b in silent:
        print(f"     no page from {a:.1f} to {b:.1f} s: what was decided in it is not known", file=out)
    runs = []
    for k in records:
        t = k.until if k.rise is None else k.rise
        if runs and runs[-1][1][-1].cylinder == k.cylinder and t - runs[-1][0] < 1.0:
            runs[-1][1].append(k)
            runs[-1][0] = t
        else:
            runs.append([t, [k]])
    for _, run in runs:
        k, own = run[0], sum(1 for x in run if x.rise is not None)
        when = f"{k.since:.1f}-{run[-1].until:.1f}" if own < len(run) else f"{k.rise:.1f}"
        print(f"{when:>15} s   {k.cylinder}   " + ", ".join(
            f"{x.loud / x.limit:.2f} ({x.loud} / {x.limit})" + ("" if x.limit < x.loud else " by the level outright")
            if x.limit else f"{x.loud} / 0" for x in run)
            + ("" if own == len(run) else f"   (decided in that stretch by the count, {_rises(run, found)} rises of the "
               f"retard in it; {own} of {len(run)} with one known for its own)"), file=out)


def report_knocks(path, out=sys.stdout):
    """Prints every knock with its cylinder, engine speed, load and gear,
    and the full-throttle seconds and knocks by the spark map's row and
    gear; False when the capture has no frame."""
    import knockbus
    import tipinscan
    frames = canlog.parse_file(path)
    rows, bursts = read(path, frames)
    name = os.path.basename(path)
    if not rows:
        report(name, rows, bursts, out)
        return False
    drive = knockbus.Drive(tipinscan.read(path, frames))
    found = knocks(rows)
    real = [k for k in found if k[3] == "knock"]
    load = series(rows, "load")
    load_t = [t for t, _ in load]
    placed, counts = knockbus.by_gear(drive, [k[0] for k in real])
    by_cyl = collections.Counter(c for _, c, _, _ in real)
    intake = [(r.t, m59tel.scaled2("intake", r.fields["intake"]))
              for r in read_both(path, frames)[2] if "intake" in r.fields]
    intake_t = [t for t, _ in intake]

    def air(t):
        if not intake:
            return None
        return intake[min(bisect.bisect_left(intake_t, t), len(intake) - 1)][1]
    print(f"{name}: the knock control by the ECU's own frame -- {len(real)} "
          f"knocks ({', '.join(f'cylinder {c} {by_cyl[c]}' for c in CYLINDERS)}); "
          f"stored values put back: {len(found) - len(real)}", file=out)
    print("          t   cyl  degCA    rpm   A6  gear  into the pull"
          + ("   intake air" if intake else ""), file=out)
    for t, c, rise, kind in found:
        rpm, gear, since = drive.at(t)
        i = min(bisect.bisect_left(load_t, t), len(load) - 1)
        if i and t - load_t[i - 1] < load_t[i] - t:
            i -= 1                       # the frame nearest in time
        a6 = load[i][1] if load else 0
        into = f"{since:6.1f} s" if since is not None else "  part throttle"
        print(f"{t:10.1f} s   {c}   +{rise:4.2f}  {rpm:5.0f}  {a6:3d}    {gear}  {into}"
              + (f"   {air(t):5.0f} C" if intake else "")
              + ("   put back" if kind != "knock" else ""), file=out)
    seconds = drive.seconds()
    print("  full throttle read: seconds, knocks on cylinders 1/2/3/4 "
          "(a 10 s where 40 s or more)", file=out)
    for b in knockbus.GEAR_BANDS:
        cells = []
        for g in knockbus.GEARS:
            sec = seconds.get((b, g), 0.0)
            here = collections.Counter(real[k][1] for k in counts.get((b, g), ()))
            n = sum(here.values())
            rate = f" ({n / sec * 10:.2f})" if sec >= 40.0 else ""
            cells.append(f"{g}: {sec:5.1f} s "
                         + "/".join(str(here[c]) for c in CYLINDERS) + rate)
        print(f"  {knockbus.band_name(knockbus.GEAR_BANDS, b):>20s}   "
              + "   ".join(cells), file=out)
    if intake:
        sec, kn = knocks_by_intake(drive, real, air)
        print(f"  by the intake air (0x6B1), full throttle at "
              f"{INTAKE_RPM[0]:,}-{INTAKE_RPM[1]:,} rpm: seconds, knocks "
              "(a 10 s where 40 s or more)", file=out)
        cells = []
        for i, lo in enumerate(INTAKE_BANDS):
            hi = INTAKE_BANDS[i + 1] if i + 1 < len(INTAKE_BANDS) else None
            what = (f"under {hi:.0f} C" if i == 0 else f"{lo:.0f}-{hi:.0f} C"
                    if hi is not None else f"{lo:.0f} C and over")
            rate = f" ({kn[i] / sec[i] * 10:.2f})" if sec[i] >= 40.0 else ""
            cells.append(f"{what}: {sec[i]:5.1f} s {kn[i]}{rate}")
        print("    " + "   ".join(cells), file=out)
    second = read_both(path, frames)[2]
    report_own_counts(second, out, found, bursts)
    report_loudness(second, found, out)
    return True


#: `--knocks`' table by the intake air: the bands' lower edges, degC (the
#: first holds everything under the second), and the engine speed it is
#: read on -- the stretch the knock stands on (`refuted.md` D21, *The knock by
#: the intake air*).
INTAKE_BANDS = (-50.0, 12.0, 20.0, 30.0)
INTAKE_RPM = (4800, 5900)


def knocks_by_intake(drive, real, air, bands=INTAKE_BANDS, rpm=INTAKE_RPM):
    """(seconds of full throttle, knocks) by the intake air's band, at
    `rpm`: `knockbus.Drive.seconds()`'s rule -- from `HOLD_FRAMES` after
    the plate opened -- with `air(t)` the intake air at a time; `real`
    the knocks `knocks()` found."""
    import knockbus

    def band(t):
        return bisect.bisect_right(bands, air(t)) - 1
    sec, kn = [0.0] * len(bands), [0] * len(bands)
    held = 0
    for a, r in zip(drive.rows, drive.rows[1:]):
        if r[2] < knockbus.PULL_THROTTLE:
            held = 0
            continue
        held += 1
        if held <= knockbus.HOLD_FRAMES or r[0] - a[0] > 0.1:
            continue
        if rpm[0] <= r[1] < rpm[1]:
            sec[max(band(r[0]), 0)] += r[0] - a[0]
    for t, _, _, _ in real:
        speed, _, since = drive.at(t)
        if since is not None and rpm[0] <= speed < rpm[1]:
            kn[max(band(t), 0)] += 1
    return sec, kn


# --- the lambda loop, update by update ------------------------------------

#: The front probe's switching threshold, `C816` against `0x71A9`
#: (`ecu/README.md`, *The lambda controller*): 125, 435 mV.
PROBE_THRESHOLD = 125
#: A step of the controller this many ramp steps and more between two
#: frames is a jump (the jump is 16 x the jump map's value, 53 ramp
#: steps at the idle).
JUMP_RAMPS = 12
#: The frames that carry the controller come 10 and 30 ms apart; two
#: further apart than this are not taken as neighbours.
LAMBDA_NEAR_S = 0.045
#: `--lambda`: a standing idle this long and more is read.
LAMBDA_RUN_S = 60.0
#: Fewer jumps a minute than this: the loop is not switching (open loop).
LOOP_JUMPS_MIN = 20


def _median(xs):
    return statistics.median(xs) if xs else None


def _detrended_sd(pts, span):
    """The sd of [(t, v)] less the mean within `span` either side, by
    prefix sums (weakcontext.detrended's measure on any rate)."""
    ts = [t for t, _ in pts]
    acc = [0.0]
    for _, v in pts:
        acc.append(acc[-1] + v)
    res = []
    for k, (t, v) in enumerate(pts):
        a, b = bisect.bisect_left(ts, t - span), bisect.bisect_right(ts, t + span)
        res.append(v - (acc[b] - acc[a]) / (b - a))
    return statistics.pstdev(res) if len(res) > 1 else None


def lambda_loop(rows, t0, t1, span=5.0, ring=None):
    """The lambda controller over [t0, t1], update by update, from the
    frame's full word on pages 2 and 3 (every 10 or 30 ms) and the front
    probe on page 2 (every 40 ms) -- or, with `ring` (`probe_samples()`'s
    [(t, byte)] of a capture with 0x6B3), the front probe at every
    conversion, 10 ms. A dict:

    ramp      the ramp's step in counts of `C802` (the commonest step
              between frames 10 ms apart), and `per_update_ms` the time
              one step takes: every pass, if the steps 30 ms apart are
              three ramps
    ramp_pct  the ramp in %/s
    jumps     [(t, counts)], each jump's size (the ramp of the same
              frames left in: a jump of 16 x 20 = 320 reads 308 to 332)
    halves    [(t, s, sign)] each half cycle between two jumps, sign +1
              where it ramps up (the probe read lean, the command richer)
    peaks     [(sign, %)] the controller just before each jump, from the
              run's median
    td        [s] the gas's time: the controller crossing the run's
              median on its ramp to the next jump
    lag       [(s, sign)] the probe's crossing to the jump: from the
              first frame of the last stretch on the new side (40 ms a
              frame: 0 to 0.04 is "at once"); None where the probe's last
              frame before the jump still stood on the old side. sign the
              jump's: +1 up (the probe read lean), -1 down
    lag10     with `ring` alone, [(s, sign)] the same at 10 ms, of the
              jumps seen between two frames one pass apart (`near`: the
              controller's word comes 10 and 30 ms apart, and a jump is
              dated to the later frame): from the first sample of the
              stretch on the new side that set the jump off -- **a
              stretch back on the old side just before the jump is
              stepped over**, the wait on the lean side runs on through
              it (`back`: {sign: such jumps}; one that ends before the
              jump is not told from the crossing, and the last stretch
              is read); None with no sample on the new side since the
              jump before
    mean, sd  the controller's median and detrended sd in %, and the
              front and rear probes' median in V, the share of the
              front's frames over the threshold
    """
    lam = [(r.t, r.fields["lambda"]) for r in rows
           if "lambda" in r.fields and t0 <= r.t <= t1]
    front = [(r.t, r.fields["front"]) for r in rows
             if "front" in r.fields and t0 <= r.t <= t1]
    rear = [m59tel.scaled("rear", r.fields["rear"]) for r in rows
            if "rear" in r.fields and t0 <= r.t <= t1]
    if len(lam) < 100:
        return None
    near = collections.Counter()
    far = collections.Counter()
    for (ta, a), (tb, b) in zip(lam, lam[1:]):
        if tb - ta < 0.015:
            near[abs(b - a)] += 1
        elif tb - ta < LAMBDA_NEAR_S:
            far[abs(b - a)] += 1
    ramp = max((k for k in near if k), key=lambda k: near[k], default=None)
    if not ramp:
        return None
    if busframes.is_new(rows):           # 0x6B4, every pass: three of them on
        far.clear()
        for (ta, a), (tb, b) in zip(lam, lam[3:]):
            if 0.025 < tb - ta < 0.035:
                far[abs(b - a)] += 1
    per_far = max((k for k in far if k), key=lambda k: far[k], default=None)
    pct = 100.0 / 0x8000
    jumps = []
    for (ta, a), (tb, b) in zip(lam, lam[1:]):
        if tb - ta < LAMBDA_NEAR_S and abs(b - a) >= JUMP_RAMPS * ramp:
            jumps.append((tb, b - a, a, tb - ta))
    mid = statistics.median(v for _, v in lam)
    halves, peaks, td, lag = [], [], [], []
    lag10, back = [], {+1: 0, -1: 0}
    ts = [t for t, _ in lam]
    fts = [t for t, _ in front]
    fine = [(t, v) for t, v in ring if t0 <= t <= t1] if ring else []
    rts = [t for t, _ in fine]
    for (ta, da, _, _), (tb, db, before, seen) in zip(jumps, jumps[1:]):
        sign = -1 if da > 0 else +1      # a jump up is followed by a ramp down
        halves.append((tb, tb - ta, -sign))
        peaks.append((-sign, (before - mid) * pct))
        # the ramp crosses the median: the last frame on the far side
        i0, i1 = bisect.bisect_left(ts, ta), bisect.bisect_left(ts, tb)
        cross = None
        for k in range(i0, i1):
            v = lam[k][1]
            if (v - mid) * (-sign) <= 0:  # still on the near side
                cross = lam[k][0]
        if cross is not None:
            td.append(tb - cross)
        # the probe: rich (over) before a jump down, lean before a jump
        # up -- the last stretch of its frames on that side before the
        # jump, back to where it began; a probe on the old side in its
        # last frame is a jump the frame does not show the crossing of
        rich = db < 0
        k = bisect.bisect_right(fts, tb + 0.005) - 1
        if k < 0 or (front[k][1] > PROBE_THRESHOLD) != rich:
            lag.append((None, -1 if rich else +1))
        else:
            while k > 0 and front[k - 1][0] > ta and (front[k - 1][1] > PROBE_THRESHOLD) == rich:
                k -= 1
            lag.append((tb - front[k][0], -1 if rich else +1))
        if fine and seen < 0.015:
            side = -1 if rich else +1
            k = bisect.bisect_right(rts, tb) - 1
            stepped = False
            while k >= 0 and fine[k][0] > ta and (fine[k][1] > PROBE_THRESHOLD) != rich:
                k -= 1
                stepped = True
            if k < 0 or fine[k][0] <= ta:
                lag10.append((None, side))
            else:
                while k > 0 and fine[k - 1][0] > ta \
                        and (fine[k - 1][1] > PROBE_THRESHOLD) == rich:
                    k -= 1
                lag10.append((tb - fine[k][0], side))
                back[side] += stepped
    over = sum(1 for _, v in front if v > PROBE_THRESHOLD)
    return dict(
        t0=t0, t1=t1, frames=len(lam), ramp=ramp, ramp_far=per_far,
        per_update_ms=(30.0 * ramp / per_far) if per_far else None,
        ramp_pct=ramp * pct * (1000.0 / ((30.0 * ramp / per_far) if per_far else 10.0)),
        jumps=[(t, d) for t, d, _, _ in jumps], halves=halves, peaks=peaks,
        td=td, lag=lag, lag10=lag10 if ring else None, back=back,
        mean=(mid - 0x8000) * pct,
        sd=_detrended_sd([(t, (v - 0x8000) * pct) for t, v in lam], span),
        front=_median([m59tel.scaled("front", v) for _, v in front]),
        over=over / len(front) if front else None,
        rear=_median(rear))


def _q(xs, q):
    return _quantile(sorted(xs), q) if xs else float("nan")


def report_lambda(path, out=sys.stdout, minutes=None):
    """Prints `lambda_loop()` for every standing idle of `LAMBDA_RUN_S`
    and more (cylscan.py's runs), whole and, with `minutes`, in pieces of
    that many minutes."""
    import cylscan
    frames = canlog.parse_file(path)
    rows, _ = read(path, frames)
    ring = probe_samples(read_probe(path, frames))[0] or None
    name = os.path.basename(path)
    runs = [(r.T[1], r.T[-1]) for r in cylscan.idle_runs(cylscan.read(path, frames))
            if r.T[-1] - r.T[1] >= LAMBDA_RUN_S]
    print(f"{name}: the lambda loop at every standing idle, from the frame "
          + ("(the controller and the front probe at every pass, 10 ms)" if busframes.is_new(rows)
             else "(the controller every 10/30 ms, the front probe every 40 ms"
             + (f" and, on 0x{CAN_ID4:03X}, at every conversion" if ring else "") + ")"),
          file=out)
    if not runs:
        print(f"  no standing idle of {LAMBDA_RUN_S:.0f} s", file=out)
    for a, b in runs:
        pieces = [(a, b)]
        if minutes and b - a > 60 * minutes * 1.5:
            n = int((b - a) // (60 * minutes))
            pieces += [(a + k * 60 * minutes, min(b, a + (k + 1) * 60 * minutes))
                       for k in range(n)]
        for k, (x, y) in enumerate(pieces):
            d = lambda_loop(rows, x, y, ring=ring)
            head = f"  {x:7.0f}-{y:7.0f} s" + ("" if k == 0 else "   piece")
            if d is None:
                print(head + "  too few frames", file=out)
                continue
            up = [s for _, s, g in d["halves"] if g > 0]
            down = [s for _, s, g in d["halves"] if g < 0]
            pu = [v for g, v in d["peaks"] if g > 0]
            pd = [v for g, v in d["peaks"] if g < 0]
            sizes = [abs(j) for _, j in d["jumps"]]
            per = (f"{d['per_update_ms']:.0f} ms" if d["per_update_ms"] else "?")
            lu = [v for v, g in d["lag"] if g > 0 and v is not None]
            ld = [v for v, g in d["lag"] if g < 0 and v is not None]
            nu = sum(1 for v, g in d["lag"] if g > 0 and v is None)
            nd = sum(1 for v, g in d["lag"] if g < 0 and v is None)
            rate = len(sizes) / max(y - x, 1e-9) * 60
            if rate < LOOP_JUMPS_MIN:
                print(f"{head}  the loop not switching: {len(sizes)} jumps "
                      f"({rate:.0f} a minute; a cold engine's open loop)", file=out)
                continue
            print(f"{head}  ramp {d['ramp']} counts an update, one every {per}"
                  f" ({d['ramp_pct']:.2f} %/s); jump {_q(sizes, .5) * 100 / 0x8000:.2f} %"
                  f" ({len(sizes)} jumps)", file=out)
            if True:  # noqa: SIM108 -- one block a piece
                print(f"           half cycle up {_q(up, .5):.2f} s ({_q(up, .25):.2f}-{_q(up, .75):.2f}),"
                      f" down {_q(down, .5):.2f} s ({_q(down, .25):.2f}-{_q(down, .75):.2f});"
                      f" period {_q(up, .5) + _q(down, .5):.2f} s", file=out)
                print(f"           peaks {_q(pu, .5):+.2f} / {_q(pd, .5):+.2f} % from the median;"
                      f" the gas's time {_q(d['td'], .5):.2f} s ({_q(d['td'], .25):.2f}-{_q(d['td'], .75):.2f});"
                      f" the probe's crossing to the jump: up {_q(lu, .5) * 1000:.0f} ms"
                      f" ({_q(lu, .25) * 1000:.0f}-{_q(lu, .75) * 1000:.0f}),"
                      f" down {_q(ld, .5) * 1000:.0f} ms ({_q(ld, .25) * 1000:.0f}-{_q(ld, .75) * 1000:.0f});"
                      f" no crossing seen {nu} up, {nd} down", file=out)
                print(f"           controller median {d['mean']:+.2f} %, detrended sd {d['sd']:.2f} %;"
                      f" front {d['front']:.3f} V, over 435 mV {100 * d['over']:.0f} %;"
                      f" rear {d['rear']:.3f} V", file=out)
                if d["lag10"]:
                    fu = [v for v, g in d["lag10"] if g > 0 and v is not None]
                    fd = [v for v, g in d["lag10"] if g < 0 and v is not None]
                    mu = sum(1 for v, g in d["lag10"] if g > 0 and v is None)
                    md = sum(1 for v, g in d["lag10"] if g < 0 and v is None)
                    print(f"           at every conversion, the {len(d['lag10'])} jumps seen within"
                          f" one pass: the probe's crossing to the jump up"
                          f" {_q(fu, .5) * 1000:.0f} ms ({_q(fu, .25) * 1000:.0f}-{_q(fu, .75) * 1000:.0f}),"
                          f" down {_q(fd, .5) * 1000:.0f} ms ({_q(fd, .25) * 1000:.0f}-{_q(fd, .75) * 1000:.0f});"
                          f" the probe back on the old side at the jump {d['back'][+1]} up,"
                          f" {d['back'][-1]} down; no crossing seen {mu} up, {md} down", file=out)


# --- reports --------------------------------------------------------------

# --- the second frame, 0x6B1 ------------------------------------------------

def paired(rows, second):
    """How many of 0x6B1's frames stand straight behind the 0x6B0 of their
    burst: the last 0x6B0 before it within `PAIR_S`, with its counter."""
    times = [r.t for r in rows]
    n = 0
    for r in second:
        k = bisect.bisect_right(times, r.t)
        n += bool(k and r.t - times[k - 1] <= PAIR_S
                  and rows[k - 1].counter == r.counter)
    return n


Record = collections.namedtuple("Record", "code state obd count")
Change = collections.namedtuple("Change", "t records index record since")
#: A step of the count the empty fault page carries (`clear_log()`).
Cleared = collections.namedtuple("Cleared", "t count since")
#: What the ECU stored at a filing: its entry's two cells, raw, and its
#: own running time in counts of six minutes.
Filing = collections.namedtuple("Filing", "a b time")
#: A record's other two parts: the entry's number, the first filing,
#: half seconds present, the last filing after the first (None: none).
#: A piece not read twice the same is None.
History = collections.namedtuple("History", "entry first present last")


#: VCDS's five-digit number for a P0 or P1 code, as the ECU's own reader
#: makes it (0x2C1AD): 0x4000, 0x400 more for a P1, and the three low
#: digits -- P0327 is 16711, P1240 17648. None for another code.
vag_number = faultwords.vag_number


#: The fault readings VCDS saved off this car (`vcds_log.py --faults`).
FAULT_READINGS = os.path.join(HERE, "..", "test", "fixtures", "vcds")


@functools.lru_cache(maxsize=None)
def vcds_texts(folder=FAULT_READINGS):
    """{VCDS's five-digit number: its own text for the code} from every
    saved fault reading (`*faults*.txt`: "17648 - ... (N34)"), the first
    in the files' order. **VCDS's label holds no fault text**, and a code
    VCDS never read off this car has none here either."""
    out = {}
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return out
    for name in names:
        if "faults" not in name or not name.endswith(".txt"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as f:
            for line in f:
                m = re.match(r"(\d{5}) - (.+?)\s*$", line)
                if m:
                    out.setdefault(int(m.group(1)), m.group(2))
    return out


def fault_words(codes, texts=None):
    """The lines that word `codes` (the ECU's, BCD): this project's own
    words (`faultwords.py`, every code the ECU can file), and VCDS's own
    text beside them where it has read the code off this car."""
    texts = vcds_texts() if texts is None else texts
    lines = []
    for code in sorted(set(codes)):
        vag = vag_number(code)
        said = faultwords.words(code)
        lines.append(f"    P{code:04X}" + (
            "  no number of VCDS's" if vag is None else
            f"  {vag}  " + (said or "no words for it (faultwords.py)")
            + (f"  -- VCDS: {texts[vag]}" if vag in texts else "")))
    return lines


def _fault_line(record, index, records):
    """`P1240 (VCDS 17648) injector of cylinder 4 (N33): open circuit --
    present, filed 7 times, record 1 of 1`: the fault page's record with
    VCDS's number and the code in words (`faultwords.py`)."""
    text = m59tel.fault_text({"faults": records, "fault_i": index,
                              "fault_code": record.code, "fault_state": record.state,
                              "fault_obd": record.obd, "fault_count": record.count})
    vag = vag_number(record.code)
    if vag is None:
        return text
    said = faultwords.words(record.code)
    return text.replace(",", f" (VCDS {vag})" + (f" {said} --" if said else ","), 1)


def fault_log(second):
    """Every change in what the fault page showed: [Change(t, records,
    index, record, since)] -- `index` None for the number of records
    itself (the first, a fault filed, the memory cleared), else the
    record (from 0) that appeared or changed. **Taken on the second
    frame running that says the same**: the ECU may file a fault while
    the page reads its record. **`t` is the first frame that showed it,
    `since` the last that showed what stood before** -- the fault page
    before it for the number of records, the record's own showing
    before for a record that changed: the ECU made the change between
    the two (it files a record whole inside one call, `0x033A0`, and
    the page reads the list at the next pass). `since` is None for what
    the capture found already there, which nothing in it dates, and for
    a record new to the list, which the number of records dates."""
    out = []
    count = seen_count = None            # agreed, and the last frame's
    t_count = since_count = last_page = None
    held, seen, shown = {}, {}, {}       # index -> Record agreed; (Record,
    #                                      first shown, the showing before); last shown
    for r in second:
        if r.page != 5 or r.fields["fault_part"] > 2:
            continue
        f = r.fields
        n = f["faults"]
        if n != seen_count:
            seen_count, t_count, since_count = n, r.t, last_page
        elif n != count:
            out.append(Change(t_count, n, None, None,
                              None if count is None else since_count))
            count = n
            for i in [i for i in held if i >= n]:
                del held[i]
            seen = {i: v for i, v in seen.items() if i < n}
            shown = {i: v for i, v in shown.items() if i < n}
        last_page = r.t
        if not n or f["fault_i"] >= n or f["fault_part"]:
            continue                     # the record's own part alone: `fault_history()`
        i = f["fault_i"]
        record = Record(f["fault_code"], f["fault_state"], f["fault_obd"],
                        f["fault_count"])
        if i in seen and seen[i][0] == record:
            if held.get(i) != record and count is not None and i < count:
                out.append(Change(seen[i][1], count, i, record,
                                  seen[i][2] if i in held else None))
                held[i] = record
        else:
            seen[i] = (record, r.t, shown.get(i))
        shown[i] = r.t
    return out


def clear_log(second):
    """Every step of the count the fault page carries while the memory is
    empty -- how often the ECU's own clearing has run on a frame from the
    bus since its CAN was set up, at the ignition's coming on (`m59tel.py`,
    `CLEARED`; ecu/README.md, *The fault memory cleared over CAN*):
    [Cleared(t, count, since)]. Taken on the second empty page running
    that says the same; `t` is the first that showed it, `since` the fault
    page before that one -- None for the count the capture found. A page
    with a record carries no count and says nothing here."""
    out = []
    count = seen = t_seen = since_seen = last = None
    for r in second:
        if r.page != 5:
            continue
        c = r.fields.get("cleared")
        if c is not None:
            if c != seen:
                seen, t_seen, since_seen = c, r.t, last
            elif c != count:
                out.append(Cleared(t_seen, c, None if count is None else since_seen))
                count = c
        last = r.t
    return out


def clear_lines(second):
    """`report_faults()`'s lines for `clear_log()`: none while the count
    stood at nought throughout."""
    log = clear_log(second)
    if not any(c.count for c in log):
        return []
    out = ["  cleared over CAN -- the count the empty page carries, how often "
           f"the ECU's own clearing ran on 0x{m59tel.CLEAR_ID:03X} since the "
           "ignition came on:"]
    before = None
    for c in log:
        if before is None:
            what = f"{c.count}  -- as the capture found it"
        elif c.count == (before + 1) & 0xFF:
            what = (f"{before} -> {c.count}  -- a clearing ran to its end, in the "
                    f"{c.t - c.since:.2f} s since {c.since:.2f} s")
        elif c.count < before:
            what = (f"{before} -> {c.count}  -- the ECU set its CAN up again "
                    "(the ignition off and on)")
        else:
            what = (f"{before} -> {c.count}  -- {c.count - before} clearings, in "
                    f"the {c.t - c.since:.2f} s since {c.since:.2f} s")
        out.append(f"  {c.t:10.2f} s  {what}")
        before = c.count
    return out


def fault_memory(second):
    """The memory as the fault page last showed it: (records or None with
    no fault page read twice, {index: Record})."""
    count, held = None, {}
    for c in fault_log(second):
        if c.index is None:
            count = c.records
            held = {i: v for i, v in held.items() if i < count}
        else:
            held[c.index] = c.record
    return count, held


#: A reading VCDS saved is held to what the fault page showed from this
#: many seconds before its file's clock -- VCDS reads the memory, then
#: `vcds_log.py` writes the file -- to this many after it (how closely a
#: log is set on the capture).
READING_WINDOW = (-45.0, 10.0)

Reading = collections.namedtuple("Reading", "path clock when unit codes")
#: `t` the reading's time in the capture, `vcds` its five-digit numbers,
#: `page` the codes of the records the page showed (the ECU's, BCD) or
#: None, `agrees` True, False or None for one that could not be held,
#: `why` then.
Held = collections.namedtuple("Held", "reading t vcds page agrees why")


def read_reading(path):
    """A fault reading `vcds_log.py` saved: Reading(path, its clock in
    seconds since midnight, "before" or "after", the unit, VCDS's
    five-digit numbers in its order); None for a file that is not one."""
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    m = re.match(r"\d{4}-\d\d-\d\d (\d\d):(\d\d):(\d\d)\s+unit (\w+), "
                 r"fault memory (\w+)", lines[0] if lines else "")
    if not m:
        return None
    h, mi, sec = (int(x) for x in m.group(1, 2, 3))
    found = (re.match(r"(\d{5}) - ", line) for line in lines[1:])
    return Reading(path, h * 3600 + mi * 60 + sec, m.group(5), m.group(4),
                   [int(x.group(1)) for x in found if x])


def readings_of(log):
    """The fault readings saved beside a VCDS log, before first: by the
    repository's names (`<log>-faults-before.txt`) and by `vcds_log.py`'s
    own on the laptop (`<log> faults-before.txt`)."""
    stem = os.path.splitext(log)[0]
    out = []
    for when in ("before", "after"):
        for sep in "- ":
            path = f"{stem}{sep}faults-{when}.txt"
            if os.path.exists(path):
                reading = read_reading(path)
                if reading is not None:
                    out.append(reading)
                break
    return out


def memories_between(second, t0, t1):
    """Every memory the fault page showed from t0 to t1, in order: [(the
    number of records, the codes of those read twice, sorted)] -- the one
    standing at t0, then each change up to t1. None when the capture
    holds no fault page in that time, [] when none had been read twice
    the same by t1."""
    pages = [r.t for r in second if r.page == 5]
    if not pages or t1 < pages[0] or t0 > pages[-1]:
        return None
    count, held, out = None, {}, []

    def now():
        return count, tuple(sorted(v.code for v in held.values()))

    for c in sorted(fault_log(second), key=lambda c: c.t):
        if c.t > t1:
            break
        if c.t > t0 and count is not None and not out:
            out.append(now())            # what stood at t0
        if c.index is None:
            count = c.records
            held = {i: v for i, v in held.items() if i < count}
        else:
            held[c.index] = c.record
        if c.t > t0:
            out.append(now())
    if not out and count is not None:
        out.append(now())
    return [m for k, m in enumerate(out) if not k or m != out[k - 1]]


def _same_memory(memory, numbers):
    """The page's memory is the one VCDS read: every record read, as many
    as VCDS names, each code VCDS's number."""
    count, codes = memory
    return (count == len(codes) == len(numbers)
            and sorted(vag_number(c) or 0 for c in codes) == sorted(numbers))


def faults_against_vcds(second, sets):
    """Every reading of the engine's fault memory VCDS saved beside the
    session's logs, held to the fault page: [Held]. `sets`: `set_logs()`'s
    -- a reading's place in the capture is its log's, by the two files'
    clocks. **It agrees when some memory the page showed in
    `READING_WINDOW` around it is the one VCDS names**: the same number
    of records, the same codes by VCDS's numbers."""
    import weakcontext
    out = []
    for path, _, offset, _ in sets:
        for reading in readings_of(path):
            if reading.unit != "01":
                continue
            if offset is None:
                out.append(Held(reading, None, reading.codes, None, None,
                                "its log is not set on the capture"))
                continue
            try:
                start = weakcontext.header_clock(path)
            except (OSError, SystemExit):
                out.append(Held(reading, None, reading.codes, None, None,
                                "its log has no clock in its header"))
                continue
            t = offset + ((reading.clock - start + 43200) % 86400 - 43200)
            memories = memories_between(second, t + READING_WINDOW[0],
                                        t + READING_WINDOW[1])
            if not memories:
                out.append(Held(reading, t, reading.codes, None, None,
                                "the capture holds no fault page then"
                                if memories is None else
                                "no fault page read twice the same by then"))
                continue
            same = [m for m in memories if _same_memory(m, reading.codes)]
            shown = same[0] if same else memories[-1]
            out.append(Held(reading, t, reading.codes, shown, bool(same), None))
    return out


def report_faults_vcds(second, sets, out=sys.stdout):
    """Prints every saved reading of VCDS's beside what the fault page
    showed then; True when one at least was held and every one held
    agrees."""
    held = faults_against_vcds(second, sets)
    print(f"  the fault page against VCDS's readings of the session (a "
          f"reading is held to what the page showed from "
          f"{-READING_WINDOW[0]:.0f} s before its file was written to "
          f"{READING_WINDOW[1]:.0f} s after):", file=out)
    if not held:
        print("    no fault reading saved beside these logs", file=out)
        return False
    for h in held:
        name = os.path.basename(h.reading.path)
        vcds = ("VCDS " + ", ".join(str(n) for n in sorted(h.vcds))
                if h.vcds else "VCDS no code")
        if h.agrees is None:
            print(f"    {name}: {vcds} -- not held: {h.why}", file=out)
            continue
        count, codes = h.page
        page = ("the page empty" if not count else "the page " + ", ".join(
            f"P{c:04X} ({vag_number(c) or 'no number of VCDS'})" for c in codes)
            + (f" and {count - len(codes)} not read twice"
               if len(codes) < count else ""))
        print(f"    {name}  at {h.t:.0f} s: {vcds} -- {page} -- "
              + ("agrees" if h.agrees else "DIFFERS"), file=out)
    compared = [h for h in held if h.agrees is not None]
    wrong = sum(1 for h in compared if not h.agrees)
    print("    " + ("no reading of VCDS's could be held to the page"
                    if not compared else
                    f"every reading held agrees ({len(compared)})" if not wrong
                    else f"{wrong} of {len(compared)} DIFFER"), file=out)
    return bool(compared) and not wrong


def fault_history(second):
    """What the fault page's two other parts showed of each record at the
    end: {index: History}. A part is taken when two showings running
    agree (the time present is the later one's); everything is dropped
    when the number of records changes, for a record the ECU erases
    moves those behind it."""
    first, last, present, seen = {}, {}, {}, {}
    count = None
    for r in second:
        if r.page != 5:
            continue
        f = r.fields
        if f["faults"] != count:
            count = f["faults"]
            first, last, present, seen = {}, {}, {}, {}
        part, i = f["fault_part"], f["fault_i"]
        if part not in (1, 2) or not count or i >= count:
            continue
        if part == 1:
            got = Filing(f["first_a"], f["first_b"], f["first_time"])
            if seen.get((i, 1)) == got:
                first[i], present[i] = got, f["present"]
        else:
            again = (f["last_a"], f["last_time"]) != (m59tel.NOT_AGAIN,
                                                     m59tel.NOT_AGAIN * 0x101)
            got = (f["fault_entry"],
                   Filing(f["last_a"], f["last_b"], f["last_time"]) if again else None)
            if seen.get((i, 2)) == got:
                last[i] = got
        seen[(i, part)] = got
    return {i: History(last[i][0] if i in last else None, first.get(i),
                       present.get(i), last[i][1] if i in last else None)
            for i in sorted(set(first) | set(last))}


def run_time(second):
    """The ECU's own running time as the capture's last frames showed it,
    in counts of six minutes; None without it."""
    for r in reversed(second):
        if "run_time" in r.fields:
            return r.fields["run_time"]
    return None


def _filing(filing, cells, now):
    """A filing in words: when by the ECU's running time, how long before
    the capture's end, and the two cells -- named with `cells`
    (`m59tel.record_cells()`), else raw."""
    text = f"at {filing.time / 10:.1f} h of the ECU's running"
    if now is not None and now >= filing.time:
        text += f", {(now - filing.time) / 10:.1f} h before the capture's end"
    if cells is None:
        return text + f"; cells {filing.a} and {filing.b}"
    named = [f"{c[1]} {c[3](v):,.0f}" + (f" {c[2]}" if c[2] else "")
             for c, v in zip(cells, (filing.a, filing.b)) if c is not None]
    return text + ("; " + ", ".join(named) if named else "")


def history_lines(second, image=None):
    """The report's lines for what the ECU stored with each record. A part
    of the page not shown twice alike is said to be not heard, so that it is
    not read as a fault never filed again or as cells at nought (the audit's
    A022.5)."""
    now = run_time(second)
    out = []
    for i, h in fault_history(second).items():
        cells = (m59tel.record_cells(h.entry, image)
                 if image is not None and h.entry is not None else None)
        line = f"  record {i + 1}" + ("" if h.entry is None else f", entry {h.entry:02X}")
        if h.first is not None:
            line += ": filed first " + _filing(h.first, cells, now)
            line += (f"; present {h.present / 2:.1f} s"
                     + (" or more" if h.present == 0xFF else ""))
        else:
            line += ": the first filing not heard"
        if h.entry is not None:
            line += ("; filed last " + _filing(h.last, cells, now) if h.last
                     else "; not filed again")
        else:
            line += "; whether filed again not heard"
        out.append(line)
    return out


class Freeze:
    """The ECU's freeze frames put together off the fault page, a frame at
    a time (a `...-tel9` image from release 14 on; `m59tel.fault_page9`) --
    **the one reader of them**, this tool's and the live page's (the
    audit's A023.2: two readers each kept a chunk read twice alike while
    the next was awaited, and so could show a slot the ECU never held).

    **A slot is taken when its sixteen bytes came whole and in their order
    twice running, the same.** It is dropped at once -- to be read twice
    again -- by an empty page, by a chunk that is not what the slot holds
    there (the ECU put another fault's frame in its place: its table is
    put in order anew at a confirmation, `ecu/README.md`, *The conditions
    at a fault*), by another number of slots or of records, and by a
    silence of `GAP_S` of the ECU (a key, a reset, the bus lost) or its
    clock running back. **The page alone unheard is no silence**: with the
    engine stopped the adapter missed it for 16.6 s on end on a live bus
    (release 14's first capture, 27/12/2026), and the slot shown went and
    came; so the ECU's other frames are told to `heard()`. A chunk out of its turn begins the slot again at
    its first.

    **What the page did not say is not nought** (A023.4): `thrown`, the
    trim's windows thrown away since the start, is on the empty page and
    behind a slot alone, so with a record in the list and no slot shown it
    is on the bus nowhere -- None then, and from the moment a record
    comes. `state()` tells an empty memory, slots held, none shown and not
    heard yet apart."""
    GAP_S = 3.0           # of the ECU's frames, any of them (`heard()`)
    ROUNDS = 2            # rounds of the record list with no slot behind it: none is shown

    def __init__(self):
        self.records = self.thrown = self.t = None
        self._drop()

    def _drop(self):
        self.whole, self.shown, self.part = {}, {}, {}
        self.held, self.rounds, self.seen = None, 0, False

    def heard(self, t):
        """Any frame of the ECU's at `t` seconds: a silence before it drops
        what was read."""
        if self.t is not None and not 0 <= t - self.t <= self.GAP_S:
            self.records = self.thrown = None
            self._drop()
        self.t = t

    def take(self, f, t=None):
        """One fault page's fields (`m59tel.decode2(..., freeze=True)`), at
        `t` seconds where the reader has a clock."""
        if t is not None:
            self.heard(t)
        n = f.get("faults", 0)
        if not n:                                  # the empty page: no record, no slot
            self._drop()
            self.records, self.held = 0, 0
            self.thrown = f.get("thrown", self.thrown)
            return
        if n != self.records:                      # a record came or went
            self._drop()
            self.records, self.thrown = n, None
        if "slot_bytes" not in f:
            if (f.get("fault_i"), f.get("fault_part")) == (0, 0):    # the list begins again
                self.rounds = 0 if self.seen else self.rounds + 1
                self.seen = False
            return
        self.seen, self.rounds = True, 0
        s, at, got = f["slot"], 5 * f["chunk"], tuple(f["slot_bytes"])
        if "slots" in f:
            self.thrown = f["thrown"]
            if f["slots"] != self.held:
                if self.held is not None:          # a slot came or went: those behind it moved
                    self.whole, self.shown = {}, {}
                    self.part = {k: v for k, v in self.part.items() if k == s}
                self.held = f["slots"]
        for known in (self.whole, self.shown):     # not what the slot held there: another's
            if s in known and tuple(known[s][at:at + len(got)]) != got:
                del known[s]
        part = self.part.pop(s, None)
        if at == 0:
            part = list(got)
        elif part is not None and len(part) == at:
            part += got
        else:                                      # out of its turn: begun again at chunk 0
            return
        if len(part) < m59tel.FREEZE_SIZE:
            self.part[s] = part
            return
        if self.shown.get(s) == bytes(part):
            self.whole[s] = bytes(part)
        self.shown[s] = bytes(part)

    def slots(self):
        """{slot: its sixteen bytes} of the slots read whole twice alike."""
        return {s: self.whole[s] for s in sorted(self.whole)
                if self.held is None or s < self.held}

    def state(self):
        """"unheard" -- no fault page yet, or not enough of it to say;
        "empty" -- the memory holds no record, and so no slot; "none" -- a
        record and no slot shown through `ROUNDS` rounds of the list (the
        ECU keeps a frame for a confirmed fault of some kinds alone);
        "pending" -- slots shown, not every one read whole twice alike;
        "read" -- every slot the ECU says it holds."""
        if self.records is None:
            return "unheard"
        if not self.records:
            return "empty"
        if self.held is None:
            return "none" if self.rounds >= self.ROUNDS else "unheard"
        return "read" if len(self.slots()) >= self.held else "pending"


def freeze_reader(second):
    """`Freeze` after a capture's fault pages (`read_both()`'s third)."""
    reader = Freeze()
    for r in second:
        reader.heard(r.t)
        if r.page == 5:
            reader.take(r.fields, r.t)
    return reader


def freeze_frames(second):
    """The freeze frames the fault page showed at the end (a `...-tel9`
    image from release 14 on): ({slot: its sixteen bytes}, how many slots
    the ECU says hold one, the trim's windows thrown away since the boot)
    -- by `Freeze`, the two figures None where the page did not say: the
    slots with no fault page heard or a record and no slot behind it, the
    windows with a record in the list and no slot's last frame (the count
    is on the empty page and there alone besides)."""
    reader = freeze_reader(second)
    return reader.slots(), reader.held, reader.thrown


def freeze_figures(slot):
    """A freeze frame's sixteen bytes as figures: the cells the generic
    reader's mode 01 reads, as they stood when the fault was filed. The
    engine speed is a quarter of a turn a minute a count, the coolant 0.75
    degC from -48, both trims a 128th either side of 128; the air is the
    air mass meter's word (`CD6E`), and the load `A6` reckoned from it and
    the engine speed as `busframes` reckons it (None under 200 rpm); the
    road speed's unit is not known here (the generic reader's cell,
    `D279`), given raw."""
    air, rpm = slot[4] | slot[5] << 8, (slot[12] | slot[13] << 8) / 4
    return {"entry": slot[0], "kind": slot[1], "confirmed": bool(slot[15] & 0x80),
            "rpm": rpm, "air": air,
            "load": air * busframes.LOAD_OF_AIR / rpm / 100 if rpm >= 200 else None,
            "coolant": slot[6] * m59tel.COOLANT_UNIT + m59tel.COOLANT_ZERO,
            "lambda": (slot[7] - 128) * 100 / 128, "adapt": (slot[8] - 128) * 100 / 128,
            "speed_raw": slot[14], "fuel_state": (slot[2], slot[3])}


def freeze_words(slot):
    """`freeze_figures()` in a line."""
    f = freeze_figures(slot)
    load = "" if f["load"] is None else f", a load of about {f['load']:.0f}"
    return (f"entry {f['entry']:02X}, kind {f['kind']:02X}"
            + (", confirmed" if f["confirmed"] else ", not confirmed")
            + f": {f['rpm']:,.0f} /min, the air {f['air']}{load}, the coolant "
            f"{f['coolant']:.0f} C, the lambda controller "
            f"{f['lambda']:+.1f} %, the adaptation {f['adapt']:+.1f} %, "
            f"the road speed {f['speed_raw']} raw, the fuel system's state "
            f"{f['fuel_state'][0]:02X} {f['fuel_state'][1]:02X}")


def freeze_lines(second):
    """`report_faults()`'s lines for the freeze frames: none on a capture
    whose fault page carries none (an image before release 14, or no fault
    with one)."""
    slots, held, thrown = freeze_frames(second)
    out = []
    if held:
        entries = {h.entry: i for i, h in fault_history(second).items() if h.entry is not None}
        out.append(f"  the conditions at a fault -- the ECU's own freeze frames, {held} of them "
                   "(kept for the generic reader, which shows the first alone; a slot is taken "
                   "when its four frames were each read twice alike):")
        for s in range(held):
            if s not in slots:
                out.append(f"    slot {s + 1}: not heard whole")
                continue
            rec = entries.get(slots[s][0])
            out.append(f"    slot {s + 1}" + ("" if rec is None else f" (record {rec + 1})")
                       + f": {freeze_words(slots[s])}")
    if thrown:
        out.append(f"  the trim threw {thrown} window{'s' if thrown != 1 else ''} away since the "
                   f"start: its sums did not fit their check"
                   + (" (255 or more)" if thrown == 0xFF else ""))
    return out


def _dated(c, bursts):
    """How a change is dated, for the report: the window the ECU made it
    in and the engine speed then."""
    if c.since is None:
        return ""
    text = f"  -- in the {c.t - c.since:.2f} s since {c.since:.2f} s"
    k = bisect.bisect_right(bursts, (c.t, float("inf")))
    if k and c.t - bursts[k - 1][0] < 0.1:
        text += f", {bursts[k - 1][1]:,.0f} /min"
    return text


def report_faults(name, second, out=sys.stdout, bursts=(), image=None, release=None):
    """Prints the fault memory by the fault page; False without one.
    `bursts`: `read_both()`'s, for the engine speed at each change.
    `image`: the ECU's original image, for the names of the two cells a
    record keeps from its filings. `release`: the image's, off 0x6B2: from
    14 on a count the page could not carry is said (the audit's A023.4)."""
    pages = sum(1 for r in second if r.page == 5)
    if not pages:
        print(f"{name}: no fault page -- no 0x{CAN_ID2:03X} and no 0x{busframes.REST:03X} in this "
              "capture (m59img.py, a recipe ending in -tel3 to -tel9)", file=out)
        return False
    log = fault_log(second)
    print(f"{name}: the fault memory by 0x{busframes.REST if busframes.is_new(second) else CAN_ID2:03X}'s fault page, "
          f"{pages:,} frames -- read only, as VCDS words a record "
          "(a record is taken when two frames running agree; a change is "
          "dated between the last frame that showed what stood before and "
          "the first that showed it)", file=out)
    first = True
    for c in log:
        if c.index is None:
            what = ("the memory is empty" if not c.records else
                    f"{c.records} record" + ("s" if c.records != 1 else ""))
            if first:
                what += "  -- as the capture found it, not dated"
            first = False
        else:
            what = _fault_line(c.record, c.index, c.records)
        print(f"  {c.t:10.2f} s  {what}{_dated(c, bursts)}", file=out)
    count, held = fault_memory(second)
    if count is None:
        print("  no fault page was read twice the same", file=out)
    elif count:
        print("  at the end: " + "; ".join(
            _fault_line(held[i], i, count).split(", record")[0]
            for i in sorted(held)) + (f" ({count - len(held)} not read twice)"
                                      if len(held) < count else ""), file=out)
    else:
        print("  at the end: empty", file=out)
    for line in clear_lines(second):
        print(line, file=out)
    ready = readiness.lines(second)
    if ready:
        print("  the ECU's own tests since the last clearing or write (readiness, VCDS 100.1; "
              "readiness.py):", file=out)
        for line in ready:
            print(f"    {line}", file=out)
    codes = [c.record.code for c in log if c.record is not None]
    if codes:
        print("  the codes in words (faultwords.py: this project's own, kept "
              "with the tool), and as VCDS worded the code when it read it off "
              "this car (the saved fault readings; its label holds no fault "
              "text):", file=out)
        for line in fault_words(codes):
            print(line, file=out)
    lines = history_lines(second, image)
    if lines:
        now = run_time(second)
        print("  what the ECU stored with each record -- its own running "
              "time, a count every six minutes"
              + ("" if now is None else f" ({now / 10:.1f} h at the capture's end)")
              + ", and two cells its entry names"
              + ("" if image is not None else
                 " (raw: --image ORIGINAL names them; for most the engine "
                 "speed at 40 /min a count, then the load or the coolant)")
              + ":", file=out)
        for line in lines:
            print(line, file=out)
    for line in freeze_lines(second):
        print(line, file=out)
    if (release or 0) >= m59tel.FREEZE_FROM and freeze_reader(second).thrown is None:
        print("  the trim's thrown windows: not on the bus here -- the page carries their count "
              "with no record in the list or behind a freeze frame alone; not shown to be nought",
              file=out)
    return True


#: The report's lines for 0x6B1: (the field, what it is, its format).
SECOND_LINES = (
    ("air", "the air (003.2)", ".2f"),
    ("load_raw", "the meter's load before the cap", "d"),
    ("cap", "the cap, D of the load field", "d"),
    ("plate", "the throttle plate (003.3)", ".1f"),
    ("spark", "the spark (003.4)", ".1f"),
    ("spark_all", "the spark before the retard", ".1f"),
    ("supply", "the supply (004.2)", ".2f"),
    ("intake", "the intake air (004.4)", ".1f"),
    ("idle_set", "the idle speed asked for (056.2)", "d"),
    ("idle_reg", "the idle regulator (055.2)", "+.2f"),
    ("idle_learnt", "the learnt idle air (055.3)", "+.2f"),
    ("misf_sum", "014.3's sum", "d"),
    ("rear_term", "the rear loop's integrator (037.3)", "+d"),
    ("knock_s0", "the knock sensor's level, slot 0 (026.1)", ".2f"),
    ("knock_s1", "slot 1 (026.2)", ".2f"),
    ("knock_s2", "slot 2 (026.3)", ".2f"),
    ("knock_s3", "slot 3 (026.4)", ".2f"),
    ("evap_duty", "the tank's venting valve (070.1)", ".1f"),
    ("evap_flow", "the venting's flow (070.3)", ".2f"),
    ("heat_front", "the front probe's heater (041.1)", ".1f"),
    ("heat_rear", "the rear probe's heater (041.3)", ".1f"),
    ("run_time", "the ECU's own running time", ".1f"),
)


def _unit(name):
    key = "knock" if name.startswith("knock_s") else name
    return m59tel.SCALE2[key][0] if key in m59tel.SCALE2 else ""


def _report_behind(name, rows, second, out):
    """0x6B1's catch and its place behind 0x6B0."""
    c = caught(second, [])
    print(f"{name}: 0x{CAN_ID2:03X}, the ECU's second frame", file=out)
    sent = c["frames"] + c["lost"]
    print(f"  frames     {c['frames']:,}, {100 * c['frames'] / len(rows):.1f} % of "
          f"0x{CAN_ID:03X}'s; {c['lost']:,} lost by the counter "
          f"({100 * c['lost'] / sent:.2f} %), {c['repeats']:,} sent twice; "
          f"{100 * paired(rows, second) / len(second):.1f} % straight behind "
          f"the 0x{CAN_ID:03X} of their burst", file=out)
    print("  pages      " + "  ".join(
        f"{p}: {c['pages'][p]:,}" for p in range(8)), file=out)


def _report_rest(name, rows, second, out):
    """0x6B5's and 0x6B6's catch against 0x6B4's, 0x6B6's by its pages,
    and the tuning's record as the ECU sent it."""
    fast = len(busframes.passes(rows))
    cyl = sum(1 for r in rows if r.page == busframes.CYL)
    pages = collections.Counter(0 if r.page == busframes.PAGE else r.page - busframes.PAGE
                                if r.page > busframes.PAGE else busframes.m59bus.FAULT_PAGE
                                for r in second if r.page not in (busframes.FAST, busframes.CYL))
    rest = sum(pages.values())
    print(f"{name}: 0x{busframes.CYL:03X}, a cylinder a pass, and 0x{busframes.REST:03X}, "
          "the rest, every second pass", file=out)
    print(f"  frames     {cyl:,} and {rest:,}: {100 * cyl / fast:.1f} % of "
          f"0x{busframes.FAST:03X}'s and {200 * rest / fast:.1f} % of every second one's", file=out)
    print(f"  0x{busframes.REST:03X}'s pages   " + "  ".join(
        f"{p}: {pages[p]:,}" for p in range(max(pages, default=0) + 1)), file=out)
    own = busframes.own_four(second)
    if own:
        print("  the image's own idle bytes, 1 / 2 / 3 / 4: "
              + "; then ".join(" / ".join(map(str, four)) for four in own), file=out)


def report_second(name, rows, second, out=sys.stdout):
    """The second frame's part of the report: its catch, its place behind
    0x6B0, each cell's range, the fault memory in a line. On a `...-tel9`
    capture the catch is 0x6B5's and 0x6B6's, and the tuning's record
    stands behind the cells."""
    if busframes.is_new(rows):
        _report_rest(name, rows, second, out)
    else:
        _report_behind(name, rows, second, out)
    for field, what, fmt in SECOND_LINES:
        v = [m59tel.scaled2(field, raw) for _, raw in series(second, field)]
        if not v:
            continue
        unit = _unit(field)
        unit = f" {unit}" if unit and unit != "counts" else ""
        print(f"  {what:42s} {format(v[0], fmt)}{unit} at the first frame, "
              f"{format(v[-1], fmt)} at the last, {format(min(v), fmt)} to "
              f"{format(max(v), fmt)}, median {format(statistics.median_low(v), fmt)}",
              file=out)
    count, held = fault_memory(second)
    changes = sum(1 for x in fault_log(second) if x.index is not None)
    if count is None:
        print("  the fault memory: no fault page read twice the same", file=out)
    else:
        print("  the fault memory at the end: " + (
            "; ".join(_fault_line(held[i], i, count).split(", record")[0]
                      for i in sorted(held)) if count else "empty")
              + f" ({changes} record" + ("" if changes == 1 else "s")
              + " filed or changed in the capture; --faults)", file=out)


#: `_derived()`'s fields and the binary digits VCDS shows of each.
DIGITS = {"idle_state": 3, "loop1": 2, "loop2": 2, "heat1": 1, "heat2": 1}


def report_dump_second(second, page=None, t0=None, t1=None, out=sys.stdout):
    """0x6B1's frames, a line each: a cell with a scale in VCDS's unit,
    a state byte in bits, the fault page as `m59tel.fault_text()` words it."""
    scales = m59tel.SCALE2
    for r in second:
        if page is not None and r.page != page:
            continue
        if (t0 is not None and r.t < t0) or (t1 is not None and r.t > t1):
            continue
        if r.page == 5:
            text = m59tel.fault_text(r.fields) or "the fault memory is empty"
        else:
            cells_ = []
            for field, raw in r.fields.items():
                key = "knock" if field.startswith("knock_s") else field
                if key in scales:
                    value = m59tel.scaled2(field, raw)
                    unit = scales[key][0]
                    cells_.append(f"{field} " + (f"{value:.2f}" if isinstance(value, float)
                                                 else f"{value}")
                                  + (f" {unit}" if unit and unit != "counts" else ""))
                elif field in DIGITS:
                    cells_.append(f"{field} {raw:0{DIGITS[field]}b}")
                elif field in ("since", "run_lo", "run_hi"):
                    cells_.append(f"{field} {raw}")
                else:
                    cells_.append(f"{field} {raw:08b}")
            text = "  ".join(cells_)
        print(f"{r.t:10.3f}  {r.counter:2d}  page {r.page}  {text}", file=out)


def _quantile(values, q):
    s = sorted(values)
    return s[min(len(s) - 1, int(q * len(s)))]


def _by_ms(counts):
    total = sum(counts.values())
    return "  ".join(f"{ms}: {100 * n / total:.1f} %"
                     for ms, n in sorted(counts.items()))


def report(name, rows, bursts, out=sys.stdout, second=(), labels=None,
           where=None):
    if not rows:
        print(f"{name}: no 0x{CAN_ID:03X} frame, nor 0x{busframes.FAST:03X} -- the ECU's image is not "
              "one that sends it (m59img.py, the recipes ending in -tel, "
              "-tel2 to -tel9), "
              "or the capture was filtered without it", file=out)
        return
    c = caught(rows, bursts)
    span = rows[-1].t - rows[0].t
    new = busframes.is_new(rows)
    print(f"{name}: 0x{busframes.FAST if new else CAN_ID:03X}, the ECU's own frame"
          + (" of every pass" if new else ""), file=out)
    line = f"  frames     {c['frames']:,} over {span:,.1f} s"
    if c["bursts"]:
        line += (f"; 0x280 in the same span {c['bursts']:,}: "
                 f"{100 * c['frames'] / c['bursts']:.1f} % caught")
    print(line, file=out)
    sent = c["frames"] + c["lost"]
    print(f"  counter    {c['lost']:,} lost by the frame's own count "
          f"({100 * c['lost'] / sent:.2f} %), {c['repeats']:,} sent twice, "
          f"{c['gaps']} gaps of {GAP_S} s or more ({c['gap_s']:,.1f} s)", file=out)
    if not new:
        print("  pages      " + "  ".join(f"{p}: {c['pages'][p]:,}" for p in range(4)),
              file=out)
    after, before, in_pass = timing(busframes.passes(rows), bursts)
    if after:
        print(f"  sent       ms after 0x280   {_by_ms(after)}", file=out)
        print(f"             ms before the next   {_by_ms(before)}", file=out)
    if in_pass:
        print(f"  in the pass  page 0's own clock: median "
              f"{statistics.median(in_pass):.1f} ms, 5 % to 95 % "
              f"{_quantile(in_pass, 0.05):.1f} to {_quantile(in_pass, 0.95):.1f}, "
              f"largest {max(in_pass):.1f}", file=out)
    f = figures(rows, bursts)
    learnt = band_learnt(rows)
    print("  band 1     " + ("not learnt in any frame" if learnt is None
                             else "learnt from the first frame" if learnt == 0.0
                             else f"learnt from {learnt:,.1f} s") + " (204.1)",
          file=out)
    if f["counting"] is not None:
        print(f"  counting   misfire detection in {100 * f['counting']:.0f} % "
              + ("of its frames" if new else "of page 0's frames") + " (014.4)", file=out)
    for key, what, fmt, unit in (("altitude", "altitude factor (006.4)", ".2f", ""),
                                 ("add", "032.1", "+.2f", " %"),
                                 ("mul", "032.2", "+.2f", " %")):
        if f[key]:
            v = f[key]
            print(f"  {what:24s} {v[0]:{fmt}}{unit} at the first frame, "
                  f"{v[-1]:{fmt}}{unit} at the last, "
                  f"{min(v):{fmt}} to {max(v):{fmt}}", file=out)
    if f["lam"]:
        print(f"  lambda controller        mean {statistics.fmean(f['lam']):+.2f} %, "
              f"{min(f['lam']):+.2f} to {max(f['lam']):+.2f} (033.1)", file=out)
    for key, what in (("front", "front probe (033.2)"), ("rear", "rear probe (036.1)")):
        if f[key]:
            print(f"  {what:24s} mean {statistics.fmean(f[key]):.3f} V, "
                  f"{min(f[key]):.3f} to {max(f[key]):.3f}", file=out)
    print("  cylinder                       1        2        3        4", file=out)

    def cells(what, fmt, values):
        print(f"  {what:26s}" + "".join(
            f"{'-':>9s}" if values[c] is None else f"{format(values[c], fmt):>9s}"
            for c in CYLINDERS), file=out)

    seen = min(len(f["rough"][c]) for c in CYLINDERS)
    cells("roughness, mean", "+.2f", {c: statistics.fmean(v) if v else None
                                      for c, v in f["rough"].items()})
    cells("roughness, largest", "+.2f", {c: max(v, default=None)
                                         for c, v in f["rough"].items()})
    cells("evaluations seen", ",d", {c: len(v) for c, v in f["rough"].items()})
    if f["made"]:
        print(f"    ({f['made']:,} made by the count's steps: "
              f"{100 * seen / f['made']:.0f} % seen)", file=out)
    cells("misfires counted", ",d", f["misf"])
    cells("retard, largest degCA", ".2f", f["retard"])
    cells("knocks (the retard's rises)", ",d", f["knocks"])
    if second:
        report_second(name, rows, second, out)
    if labels:
        report_labels(name, labels, where, second, out)


def report_minutes(name, rows, bursts, out=sys.stdout):
    if not rows:
        return report(name, rows, bursts, out)
    print(f"{name}: 0x{busframes.FAST if busframes.is_new(rows) else CAN_ID:03X} minute by "
          "minute, cylinders 1 2 3 4 -- "
          "caught: of 0x280's frames; count: misfire detection counting "
          "(014.4); knocks: the retard's rises", file=out)
    numbers = lambda width: " ".join(f"{c:>{width}d}" for c in CYLINDERS)  # noqa: E731
    print(f"  {'min':>3s} {'rpm':>6s} {'A6':>3s} {'caught':>6s} {'count':>5s} | "
          f"{'roughness, mean':<27s}  {'largest':<23s} | {'misfires':<15s} | "
          f"{'retard, degCA':<19s}  {'knocks':<11s} | {'lambda':>6s}  "
          f"{'front':>5s} {'rear':>5s}", file=out)
    print(f"  {'':3s} {'':6s} {'':3s} {'':6s} {'':5s} | "
          f"{numbers(6)}  {numbers(5)} | {numbers(3)} | {numbers(4)}  "
          f"{numbers(2)} | {'%':>6s}  {'V':>5s} {'V':>5s}", file=out)
    times = [t for t, _ in bursts]
    row_t = [r.t for r in rows]
    for m in range(int(rows[-1].t // 60) + 1):
        a, b = bisect.bisect_left(row_t, 60 * m), bisect.bisect_left(row_t, 60 * m + 60)
        if a == b:
            continue
        part = rows[a:b]
        beside = bursts[bisect.bisect_left(times, 60 * m):
                        bisect.bisect_left(times, 60 * m + 60)]
        f = figures(part, beside)

        def four(values, fmt, width):
            return " ".join(f"{'-':>{width}s}" if values[c] is None
                            else f"{format(values[c], fmt):>{width}s}"
                            for c in CYLINDERS)

        mean = {c: statistics.fmean(v) if v else None for c, v in f["rough"].items()}
        top = {c: max(v, default=None) for c, v in f["rough"].items()}
        share = (f"{100 * len(busframes.passes(part)) / len(beside):5.1f}%" if beside
                 else "     -")
        rpm = f"{f['rpm']:6.0f}" if f["rpm"] is not None else "     -"
        load = f"{f['load']:3.0f}" if f["load"] is not None else "  -"
        counting = (f"{100 * f['counting']:4.0f}%" if f["counting"] is not None
                    else "    -")
        lam = (f"{statistics.fmean(f['lam']):+6.2f}" if f["lam"] else "     -")
        front = f"{statistics.fmean(f['front']):.2f}" if f["front"] else "   -"
        rear = f"{statistics.fmean(f['rear']):.2f}" if f["rear"] else "   -"
        print(f"  {m:3d} {rpm} {load} {share} {counting} | "
              f"{four(mean, '+.2f', 6)}  {four(top, '+.1f', 5)} | "
              f"{four(f['misf'], 'd', 3)} | {four(f['retard'], '.1f', 4)}  "
              f"{four(f['knocks'], 'd', 2)} | {lam}  {front:>5s} {rear:>5s}", file=out)


def report_dump_raw(path, page=None, t0=None, t1=None, second=False, out=sys.stdout):
    """`--dump` of a `...-tel9` capture: every frame of 0x6B4 to 0x6B6 with
    its cells **as the ECU holds them**, nothing reckoned (*the owner*:
    ecu/frames.md). `page`: 0x6B6's that page alone; `second`: 0x6B6
    alone. False for a capture without them."""
    frames = canlog.parse_file(path)
    if not frames or not any(f.can_id == busframes.FAST for f in frames):
        return False
    start = frames[0].ts_ms
    for f in frames:
        if f.can_id not in busframes.IDS or len(f.data) != 8:
            continue
        t = (f.ts_ms - start) / 1000.0
        if (t0 is not None and t < t0) or (t1 is not None and t > t1):
            continue
        got = busframes.m59bus.decode(f.can_id, f.data)
        if got is None or ((second or page is not None) and f.can_id != busframes.REST):
            continue
        if page is not None and got["page"] != page:
            continue
        counter = got.pop("counter")
        where = f"page {got.pop('page')}  " if "page" in got else ""
        if got.get("faults") is not None:
            text = m59tel.fault_text(got) or "the fault memory is empty"
        else:
            text = "  ".join(f"{k} {v}" for k, v in got.items())
        print(f"{t:10.3f}  {counter:2d}  0x{f.can_id:03X}  {where}{text}", file=out)
    return True


def report_tuning(path, second, out=sys.stdout):
    """A `...-tel9` capture's tuning over CAN: each record the ECU showed,
    with its cells off nought (`ecu/m59tune.py`); nothing for another."""
    if not busframes.is_new(second):
        return
    status = fuel_status(path)
    release = next((s.get("release") for _, s in reversed(status) if s.get("whole")), None)
    if release is None:
        print("  the tuning  not read: no whole 0x6B2 names the release its sum is held to",
              file=out)
        return
    for t, r in busframes.tunings(second, release):
        print(f"  {t:10.2f} s  the tuning: {busframes.m59tune.words(r)}", file=out)


def report_trials(second, out=sys.stdout):
    """The idle's settings on an image that has them (release 12 on;
    `ecu/m59try.py`): each one that stood, and each order in one line, the
    time from its first page to its last with it; `abtest.py` reads what the
    engine did. Nothing where nought stood all through and none was kept."""
    if not busframes.is_new(second):
        return
    name, was, order = busframes.m59try.words, None, None
    for t, r in busframes.trials(second, heard=True):
        if r["runs"]:
            order = order or {"from": t, "blocks": {}}
            order["blocks"][r["block"]], order["to"] = r["setting"], t
            continue
        if order:
            print(f"  {order['from']:10.2f} s  settings against each other: "
                  f"{' and '.join(map(name, sorted(set(order['blocks'].values()))))}, {len(order['blocks'])} "
                  f"blocks to {order['to']:.2f} s, then: {r['ended']} (abtest.py reads them)", file=out)
            order = None
        if (r["setting"], r["kept"]) != was and (was or r["setting"] or r["kept"] is not None):
            print(f"  {t:10.2f} s  the idle's setting: {name(r['setting'])}; kept for every start: "
                  f"{busframes.m59try.kept_words(r['kept'])}", file=out)
        was = r["setting"], r["kept"]
    if order:
        print(f"  {order['from']:10.2f} s  settings against each other: "
              f"{' and '.join(map(name, sorted(set(order['blocks'].values()))))}, {len(order['blocks'])} "
              f"blocks to the capture's end (abtest.py reads them)", file=out)


def report_dump(rows, page=None, t0=None, t1=None, out=sys.stdout):
    for r in rows:
        if page is not None and r.page != page:
            continue
        if (t0 is not None and r.t < t0) or (t1 is not None and r.t > t1):
            continue
        cells = []
        for name, raw in r.fields.items():
            if name in ("batch", "cyl"):
                cells.append(f"{name} {raw}")
            elif name in ("counting", "band1"):
                cells.append(f"{name} {int(raw)}")
            else:
                key = name.rstrip("1234") if name[:-1] in m59tel.SCALE else name
                unit = m59tel.SCALE[key][0]
                value = m59tel.scaled(name, raw)
                text = (f"{value}" if not isinstance(value, float)
                        else f"{value:+.2f}" if key in SIGNED else f"{value:.2f}")
                cells.append(f"{name} {text}" + (f" {unit}" if unit and len(unit) < 6 else ""))
        print(f"{r.t:10.3f}  {r.counter:2d}  page {r.page}  " + "  ".join(cells),
              file=out)


def _hush():
    """Point the standard output at nothing, so that the interpreter's own
    flush at exit has no closed pipe to fail on."""
    try:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    except (OSError, ValueError, AttributeError):
        pass


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="The ECU's own frames, 0x6B0 and 0x6B1 (ecu/m59tel.py), "
                    "read from a capture: what the adapter caught, when the "
                    "frame was sent, its figures by cylinder, the second "
                    "frame's cells and the fault memory.")
    ap.add_argument("files", nargs="+", metavar="FILE", help="_z1 captures")
    ap.add_argument("--minutes", action="store_true",
                    help="minute by minute")
    ap.add_argument("--dump", action="store_true",
                    help="every frame, decoded")
    ap.add_argument("--second", action="store_true",
                    help="--dump: the second frame's, 0x6B1 (pages 0 to 7), or 0x6B6 alone")
    ap.add_argument("--page", type=int, choices=range(busframes.m59bus.LAST_PAGE + 1),
                    help="--dump: this page only (0 to 3; 0 to 7 with --second; "
                         "of a -tel9 capture 0x6B6's, 0 to 9, to 10 from release 16)")
    ap.add_argument("--faults", action="store_true",
                    help="the fault memory by 0x6B1's fault page: every "
                         "record and every change, and what the ECU stored "
                         "at each record's first and last filing; exit 1 "
                         "without the page")
    ap.add_argument("--image", metavar="ORIGINAL",
                    help="--faults: the ECU's original image (never in the "
                         "repository), for the names of the two cells a "
                         "record keeps from a filing")
    ap.add_argument("--labels", metavar="FILE",
                    help="VCDS's label for this ECU, the reader's own copy "
                         "(Ross-Tech's file, or the page of the owner's "
                         "private artifact; never in the repository): its "
                         "name and specification for each field, in the "
                         "report and under --vcds. Else $VCDS_LABELS, else "
                         "a VCDS install on this machine; without one "
                         "nothing changes (vcdslabels.py). Where the label "
                         "and the ECU's code disagree the code is trusted")
    ap.add_argument("--from", dest="t0", type=float, metavar="S",
                    help="--dump: from this second of the capture")
    ap.add_argument("--to", dest="t1", type=float, metavar="S",
                    help="--dump: to this second")
    ap.add_argument("--vcds", nargs="+", metavar="LOG", default=[],
                    help="VCDS logs beside the capture (one FILE): the frame "
                         "against their fields; exit 1 unless every one agrees. "
                         "With --faults: the fault readings saved beside the "
                         "logs (faults-before, faults-after) against the fault "
                         "page at the time of each; exit 1 unless every one "
                         "held agrees")
    ap.add_argument("--offset", nargs="+", type=float, metavar="S", default=[],
                    help="--vcds: seconds to add to each LOG's time for the "
                         "capture's, in their order; else each is set by its "
                         "own values, its header's clock or engine speed")
    ap.add_argument("--lambda", dest="lam", action="store_true",
                    help="the lambda loop at every standing idle, update by update")
    ap.add_argument("--pieces", type=float, metavar="MIN", default=None,
                    help="with --lambda: each long idle in pieces of MIN minutes too")
    ap.add_argument("--bus", action="store_true",
                    help="against the camshaft's mark (cylscan.py) and "
                         "knockbus.py's pulls; exit 1 unless the ECU's counter "
                         "takes one step from the mark's names in every run")
    ap.add_argument("--knocks", action="store_true",
                    help="every knock by cylinder, engine speed, load and "
                         "gear, and by the spark map's row; with 0x6B1 the "
                         "intake air at each, and the seconds and knocks by "
                         "its band; exit 1 without the frame")
    ap.add_argument("--probe", action="store_true",
                    help="the front probe at every conversion, 0x6B3 (an "
                         "image whose recipe ends in -tel7 or -tel8): the frames "
                         "that follow each other, the samples, the A/D "
                         "scan's place; exit 1 without the frame")
    a = ap.parse_args(argv)
    if a.second and not a.dump:
        ap.error("--second goes with --dump")
    labels, where = vcdslabels.load(a.labels)
    if a.faults:
        image = None
        if a.image:
            with open(a.image, "rb") as f:
                image = f.read()
        if a.vcds and len(a.files) != 1:
            ap.error("--vcds reads one capture")
        good = True
        for path in a.files:
            frames = canlog.parse_file(path)
            rows, bursts, second = read_both(path, frames)
            said = [s["release"] for _, s in fuel_status(path, frames) if s["whole"] and "release" in s]
            good &= report_faults(os.path.basename(path), second, out=sys.stdout, bursts=bursts,
                                  image=image, release=said[-1] if said else None)
            if a.vcds and good:
                good &= report_faults_vcds(
                    second, set_logs(rows, bursts, a.vcds, a.offset, second),
                    out=sys.stdout)
        return 0 if good else 1
    if a.knocks:
        good = True
        for path in a.files:
            good &= report_knocks(path, out=sys.stdout)
        return 0 if good else 1
    if a.probe:
        good = True
        for path in a.files:
            good &= report_probe(path, out=sys.stdout)
        return 0 if good else 1
    if a.lam:
        for path in a.files:
            report_lambda(path, out=sys.stdout, minutes=a.pieces)
        return 0
    if a.bus:
        good = True
        for path in a.files:
            good &= report_bus(path, out=sys.stdout)
        return 0 if good else 1
    if a.vcds:
        if len(a.files) != 1:
            ap.error("--vcds reads one capture")
        rows, bursts, second = read_both(a.files[0])
        good = report_vcds(os.path.basename(a.files[0]), rows, bursts, a.vcds,
                           a.offset, out=sys.stdout, second=second,
                           labels=labels)
        return 0 if good else 1
    found = False
    for path in a.files:
        rows, bursts, second = read_both(path)
        found |= bool(rows)
        name = os.path.basename(path)
        if a.dump:
            try:
                if report_dump_raw(path, a.page, a.t0, a.t1, a.second, out=sys.stdout):
                    pass
                elif a.second:
                    report_dump_second(second, a.page, a.t0, a.t1, out=sys.stdout)
                else:
                    report_dump(rows, a.page, a.t0, a.t1, out=sys.stdout)
                sys.stdout.flush()
            except OSError as e:
                # `--dump | head`: the reader went away. A broken pipe on
                # Linux, "invalid argument" on Windows (`89`'s session)
                if e.errno not in (errno.EPIPE, errno.EINVAL):
                    raise
                _hush()
                return 0
        elif a.minutes:
            report_minutes(name, rows, bursts, out=sys.stdout)
        else:
            report(name, rows, bursts, out=sys.stdout, second=second,
                   labels=labels, where=where)
            report_selection(path, out=sys.stdout)
            report_tuning(path, second, out=sys.stdout)
            report_trials(second, out=sys.stdout)
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
