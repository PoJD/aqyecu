#!/usr/bin/env python3
"""After one step of the tuning over CAN: go on, go back, or done.

Written 23/12/2026 at the owner's word: the fuel off the idle and the spark
at full throttle are found by driving, a step at a time (`ecutune.py`, an
image ending in -tel9), and **each step is to be read on the laptop at once**
-- not the whole drive by the protocol, that one alone. Seconds a capture;
it sends nothing and reads one still being written.

    python tools/tunestep.py ROUND1 ROUND2 ... [--release N] [--lang cs]

**The captures of one search, all of them, in the order they were made**:
what stood in the ECU is taken from 0x6B6 by the second, and everything read
with a cell at the same step is read together. The last record of the last
capture is what stands *now*, and the verdicts are for it. A capture without
0x6B6 is read as the correction at nought.

**The fuel, at part throttle** (`fuel C part`). The front probe's ripple
once an engine cycle, over what one step makes of it there (`probedrive.py`'s
way to the probe, `LAW`, and what a step of 2 less 3 makes over one of 1 less
4, `PAIR`), is how far cylinder 1 stands from 4 and 2 from 3, in steps of the
factor, 1/128: **0 is level**. Read on the windows at
`FUEL_RPM` and `FUEL_LOAD`, where the `part` cells act whole, with the loop
at work and the engine steady. The error is a jackknife over pieces of
`PIECE_S`, never taken under `FUEL_ERR`, what one drive differs from another
(`102`-`116`, the maps as they were: -0.9 to -0.3 and -0.1 to +1.0 about
their mean). A step is worth asking for only where the contrast stands
further from level than half of one and its error together; with an error
over `FUEL_SURE` it says nothing yet, and over `FUEL_LEVEL` never *done*.
**What the search of 23-24/12 taught it** (`120`-`130`, `refuted.md` D21): to
then `LAW` had one gain for the two contrasts, a quarter too large for 1 less
4, and said -3.8 where the cylinders stood 6.7 steps apart; both are now read
from the sizes of the ripple over seven states of the four. **The phase still
turns from one capture to another** -- by 21 to 38 degrees on `121`-`123`,
half of it at most the age of the probe's sample, which -tel9 does not send --
and a contrast far from level then lends the other up to two and a half
steps: near level the reading holds whatever the turn, far from it STOP is to
be expected and is right.
**STOP**: the contrast did not move as it was asked to (by more than a step,
`FUEL_MISS` errors where that is more) -- the scale is wrong, nothing further
is named, the cloud reads it first. **What it cannot
see**: the pair 1 and 4 against 2 and 3, and the four together, which the
lambda loop sets.

**The spark, at full throttle** (`full RPM`). The knock control's rises
(`ecuframe.knocks()`) and the seconds of full throttle, by the stretches of
engine speed `knockbus.py --gears` has and by the step that stood there. The
owner's limit is `KNOCK_RATE`; `KNOCK_S` is the time that reads it.
**Only the seconds that say something of the step are counted**: in 4th and 5th
(`READ_GEARS`; the owner, 23/12: in 3rd it hardly knocks -- in air under 20 C
at 4,800-5,900 rpm on `91`-`101` 0.2 a 10 s against 0.45 and 0.53, and in 4th
one knock in the first five seconds of the pulls' 99 against twelve in the 196
after), where the step that acts is the row's own or one short of it (between
two rows it runs in a line), and with the retards heard. **A knock is counted
wherever added spark acted**, any gear, the pedal to the floor or not: the
count is held to the time's rule from the safe side.
* over it: **go back** a step, and that stretch is done there. Two knocks
  are over it whatever the time;
* `CLEAN_S` without a knock, or `KNOCK_S` within the limit: **go on**;
* a step whose next one was over, or the last the ECU takes: **done**, once
  it has `KNOCK_S` of its own.
At nought a stretch goes on as it is: 251 s of full throttle at 3,000-5,300
rpm on `102`-`116`, none. The rows at 5,600 and 6,200 rpm are watched and
never raised (three knocks in 109 s there at nought); a knock over the limit
at 5,300-5,900 sends the row at 5,000 back, which reaches to 5,600. The row
at 3,000 is left: four steps bring 0.4 % there. **What a step brings is not
read here**, no figure of a drive is that fine: `ecu/sparkmap.py best` has it
by the ECU's own maps, 0.3 to 0.5 % at 4,000-5,000 rpm and less past the
fourth. **A step read in cold air is not read in warm**: the knock rises
steeply with the intake air (`refuted.md` D21, *The knock by the intake air*).
The ECU's map of the spark by that air takes the rise off at 5,000 rpm and
nothing at 4,000, and the correction lies on top of it. **The last line says
whether the steps that stand may be kept**: each raised row read for `KNOCK_S`
within the limit, no guard fallen on it, and from `WARM_C` `WARM_S` over the
rows together, `WARM_EACH` on each, without a knock; the first thing missing is
named. Twenty seconds without a knock shut out, at 95 %, a rate over 1.5 a 10
s, not 0.3: what is found is held to by the ECU's own knock control and looked
at again in summer. **Where the ECU's
guard fell** (0x6B6: a cylinder's retard at 6
degCA with spark added) no added spark acted from then to the key's end: those
seconds are read as nought's, and **the stretch the engine was in then is over,
whatever brought the retard there** -- a knock counted, two between two
frames, or the value two knocks had left stored, put back.

**Each cylinder's own spark, at full load** (`cyl C`, release 16 on;
`plan.md`, *C72*). One cylinder at a time, `CYL_ORDER` -- 4, which has never
knocked, then 1; 2 and 3 stay the map's and are read only where their cell is
off nought. The seconds are full throttle at `CYL_RPM` in `READ_GEARS`, the
retards heard, the cylinder's step acting whole or one short of it, **and
with the common spark's cells as they stand now**: a common step moved
begins a cylinder's seconds anew. **Its knocks are its own**, counted
wherever its added spark acted and anywhere in the stretch at full throttle.
* `CYL_S` without a knock of its own: **go on**, one step earlier;
* **at its first knock `CYL_BACK` steps back, and done** there -- a
  cylinder's figure is two steps short of where it first knocked, not its
  limit (a cylinder that knocks as 3 does today knocks once in 160 s at
  5,600 rpm: no evening tells one step from the next);
* at the last step the ECU takes, `CYL_TOP_S` without one and it stands;
* **STOP** where the four cylinders together are over `KNOCK_RATE` in the
  stretch at what stands now, or the guard has fallen: nothing more is asked.
A step later than nought is left as it is.

**On an image whose own four are that search's end** (release 17: its
default set, `m59img.own_tune()`; `plan.md`, *Release 17*) **no step earlier
is named**, a cylinder's or the common spark's -- a stretch at nought reads
DONE, the image's own. All four cylinders are read where they stand, each on
`FOUND_S` of full throttle in the same stretch:
* `FOUND_KNOCKS` knocks of its own at `FOUND_KNOCKS` a `FOUND_S` and more --
  a cylinder that knocks again and again: **go back**, one step, then a KEEP;
* the four together over `KNOCK_RATE` on `FOUND_S` and more: the cylinder
  with the most of its own goes back, of two alike the one standing earlier;
* under `FOUND_S`: not enough yet; then it stands.
The last line: nothing to keep while the image's own stand; a record with a
step taken back and nothing earlier than the image's may be kept as soon as
no step back is still asked for.

**Each step it names is a request of its own, on the owner's word for that
one** (CLAUDE.md): this prints the cell and its value, `ecutune.py` asks.

`--law FILE...` prints `LAW` anew from captures whose maps feed more than
one contrast (`probedrive.fit()`, with `PAIR` as it stands): where a drive at
a known four does not read as those did.
"""
import argparse
import bisect
import collections
import concurrent.futures
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import busframes  # noqa: E402
import canlog  # noqa: E402
import ecuframe  # noqa: E402
import knockbus  # noqa: E402
import m59tel  # noqa: E402
import probedrive  # noqa: E402
import tipinscan  # noqa: E402
from busframes import m59tune  # noqa: E402
import m59img  # noqa: E402  (ecu/ is on the path from busframes)

#: (a step's ripple of 1 less 4, volts; the probe's lag; the way). The way is
#: `probedrive.fit()`'s on `102`, `103`, `107`, `109`, `115` and `116` with the
#: lag in the middle; the gain is `120`-`130`'s (24/12/2026): the ripple's
#: *size* in the seven states of the four that stood for 180 s and more, which
#: no age of the probe's sample changes, its phase that of `120`, `124` and
#: `125`. 1.55 mV a step at 2,350 rpm and A6 57. The engine's own part by it:
#: 1 less 4 -3.7, 2 less 3 +0.1 (one gain for both, fitted on the older
#: captures alone, had said -0.7 and +0.6).
LAW = (0.0015139 - 0.0040916j, 0.020, (14.0, 0.008125, 1.15625))
#: What a step of 2 less 3 makes over a step of 1 less 4, beside the quarter
#: turn between them: 1.30 times, 20 degrees on.
PAIR = 1.2237 + 0.4405j
LAW_LAG = 0.020
FUEL_RPM = (2000, 2700)
FUEL_LOAD = (40, 75)
PIECE_S = 30.0
FUEL_S = 180.0                    # steady seconds that read a contrast
FUEL_ERR = 0.3                    # steps: from one drive to another
FUEL_SURE = 0.7                   # an error over this says nothing of half a step
FUEL_LEVEL = 0.5                  # and over this never that it is level
FUEL_MISS = 1.5                   # errors a move may miss what was asked by, or a step
FUEL_MORE_S = 60.0                # then so much more is asked for
#: (the contrast, its two cylinders)
PAIRS = ((1, 4), (2, 3))

KNOCK_RATE = 0.03                 # a second: 0.3 a 10 s of full throttle
KNOCK_S = 60.0                    # a last step's: 40 left 6 searches in 10 within the limit, 60 leaves 8
CLEAN_S = 20.0
READ_GEARS = (4, 5)               # the seconds; a knock counts in any
HEARD_S = 0.5                     # no retard caught for so long: nothing is known
GUARD_DEG = m59tune.GUARD * 0.75
WARM_C, WARM_S, WARM_EACH = 20.0, 20.0, 5.0      # the intake air, and the seconds wanted in it
#: the stretches (`knockbus.GEAR_BANDS`) and the spark's rows that rule them
ROWS = {3000: (4000,), 4300: (4600,), 4800: (5000,), 5300: (), 5900: ()}
WATCHED = 5300                    # over the limit here: the row at 5,000 back
NAMES = m59tune.cell_names()
CYL_RPM = (4300, 5900)            # where a cylinder's own spark is searched
CYL_S, CYL_TOP_S = 40.0, 100.0    # without a knock of its own: go on; at the last step: it stands
CYL_BACK = 2                      # steps back from its first knock
CYL_ORDER = (4, 1)                # searched in this order; 2 and 3 stay the map's
FOUND_S = 100.0                   # on an image whose own four are a search's end (release 17: its
FOUND_KNOCKS = 3                  # default set; plan.md, *Release 17*) a step is read on so many
#                                   seconds: so many knocks of a cylinder's own in them, or the four
#                                   together over the limit on them, take one cylinder a step back --
#                                   and no step earlier is ever named
FULL_CELLS = len(m59tune.SPARK_FULL_RPM)

TEXT = {
    "en": {
        "head": "{n} captures, release {r}. Now: {w}",
        "old": "no 0x6B6, read as the correction at nought",
        "kind": {"DEFAULT": "the image's own", "TEMP": "until the ignition goes off",
                 "KEPT": "kept over the key", "FAULT": "at nought after a fault"},
        "nought": "every cell at nought",
        "lost": "{f}: the tuning's record is not seen whole for release {r} -- what stood "
                "is not known, nothing is read (--release N?)",
        "fuel": "Fuel at part throttle, {a:,}-{b:,} rpm at A6 {c}-{d}: how far the "
                "first stands from the second, steps of 0.78 % (+ the richer, 0 level)",
        "fcols": "  part 1/2/3/4        s    1 less 4       2 less 3",
        "now": "  <- now", "none": "  nothing steady there yet",
        "pair": "  {a} less {b}: {v}",
        "spark": "Spark at full throttle: seconds and knocks at each step",
        "scols": "  rpm            step      s   knocks 1/2/3/4   a 10 s   of it at {w:.0f} C and over",
        "go": "GO ON", "back": "GO BACK", "done": "DONE", "more": "NOT ENOUGH YET",
        "stop": "STOP", "f_stop": "{d:+.1f} read where {w:+d} was asked: nothing more asked for, "
                                  "the cloud reads it first",
        "s_more": "{s:.0f} s more", "s_last": "the next step was over; {s:.0f} s more before it is the last",
        "s_over": "over 0.3 knocks a 10 s", "s_fell": "the guard fell here", "s_top": "the last step the ECU takes",
        "s_next": "the next step was over", "s_clean": "within the limit",
        "s_nought": "nought is known",
        "f_level": "level within half a step and the error", "f_off": "{r:+.1f} steps off",
        "f_worse": "it stood nearer at {c:+d}", "f_same": "the next step reads no better",
        "f_limit": "the cells are at their limit",
        "did": "  the last change of {a} less {b}: {d:+.1f} read, {w:+d} asked",
        "fell": "THE GUARD FELL at {t:.0f} s of {f}, {rpm} rpm: no added spark from then on.",
        "fell_now": "Two more pulls through there first, nothing is added now: they use up what the "
                    "knock control has stored. Then the ignition off and on, and from what stands "
                    "after it, a step a request: {c}",
        "again": "  with the ignition off these are gone; the way back up, a step a request: {c}",
        "keep_ok": "THE SPARK AS IT STANDS MAY BE KEPT: {s:.0f} s of it in air of {w:.0f} C and over, no knock",
        "keep_no": "NOT TO BE KEPT YET: {x}",
        "k_over": "{b} rpm is over the limit", "k_more": "{b} rpm has {s:.0f} s of {n:.0f} at its step",
        "k_hot": "it knocked in air of {w:.0f} C and over at {b} rpm",
        "k_warm": "{s:.0f} s of {n:.0f} in air of {w:.0f} C and over{b}, pulls straight after a long "
                  "stop at the idle",
        "k_at": " at {b} rpm",
        "off": "  not counted: {s:.0f} s of full throttle (2nd or 3rd gear, on the way to the step, or no retard caught); "
               "knocks with no spark added there: {n}; stored retards put back at full throttle: {p}",
        "ask": "To ask him for, each on his word: {c}",
        "nothing": "Nothing to ask for: {w}",
        "all_done": "everything read is done", "drive": "drive on at this step",
        "cyl": "Each cylinder's own spark at full load, {a:,}-{b:,} rpm in 4th and 5th: seconds and its own "
               "knocks at each step (the common spark as it stands now)",
        "ccols": "  cylinder  step      s   its knocks",
        "c_clean": "{s:.0f} s without a knock of its own", "c_nought": "nought is known",
        "c_more": "{s:.0f} s more",
        "c_knock": "it knocked at {k:+d}: {n} steps back from there",
        "c_two": "{n} steps short of its first knock, at {k:+d}",
        "c_own": "it knocks at nought: it stays the map's",
        "c_top": "the last step the ECU takes, {s:.0f} s without a knock",
        "c_wait": "cylinder {c} first", "c_later": "later than nought: left as it is",
        "c_four": "the four together over 0.3 knocks a 10 s at {a:,}-{b:,} rpm ({n} in {s:.0f} s): "
                  "nothing more asked for, the cloud reads it first",
        "c_fell": "the guard has fallen: no step earlier acts until the next key",
        "c_again": "{n} knocks of its own in {s:.0f} s: one step back, then a KEEP",
        "c_most": "the four together over 0.3 knocks a 10 s ({n} in {s:.0f} s), the most of them its own: "
                  "one step back, then a KEEP",
        "c_stands": "it stands: {s:.0f} s, {n} of its own knocks",
        "c_sofar": "{s:.0f} s more ({n} of its own knocks so far)",
        "c_floor": "{n} knocks of its own in {s:.0f} s, and the ECU takes no step later",
        "s_found": "the image's own, found on release 16: no step earlier is asked for",
        "found": "(the image's own four, cylinders 1 / 2 / 3 / 4: {f}; a step is read on {s:.0f} s, and none "
                 "earlier is named)",
        "found_same": "The image's own spark stands: nothing to keep.",
        "keep_back": "WHAT STANDS MAY BE KEPT: nothing in it is earlier than the image's own",
        "k_back": "a step back is still to be asked for",
        "k_fell": "the guard has fallen", "k_cyl": "cylinder {c}'s own step is not done",
        "keep_cyl": "THE SPARK AS IT STANDS MAY BE KEPT: each cylinder's own step is done",
        "keep_and": "; each cylinder's own step is done",
    },
    "cs": {
        "head": "Záznamů {n}, verze {r}. Teď: {w}",
        "old": "bez 0x6B6, čteno jako korekce na nule",
        "kind": {"DEFAULT": "vlastní obrazu", "TEMP": "do vypnutí zapalování",
                 "KEPT": "uloženo přes klíč", "FAULT": "po chybě na nule"},
        "nought": "všechny buňky na nule",
        "lost": "{f}: záznam ladění není pro verzi {r} celý -- co v řídicí jednotce stálo, se "
                "neví a nic se nečte (--release N?)",
        "fuel": "Palivo na částečný plyn, {a:,}-{b:,} ot. při zátěži {c}-{d}: o kolik stojí "
                "první proti druhému, kroky po 0,78 % (+ je bohatší, 0 srovnáno)",
        "fcols": "  part 1/2/3/4        s    1 proti 4      2 proti 3",
        "now": "  <- teď", "none": "  zatím tu není nic ustáleného",
        "pair": "  {a} proti {b}: {v}",
        "spark": "Předstih na plný plyn: sekundy a klepnutí v každém kroku",
        "scols": "  otáčky         krok      s   klepnutí 1/2/3/4  za 10 s  z toho při {w:.0f} °C a víc",
        "go": "DÁL", "back": "VRÁTIT", "done": "HOTOVO", "more": "ZATÍM MÁLO",
        "stop": "STOP", "f_stop": "čteno {d:+.1f}, žádáno {w:+d}: nic dalšího nežádat, nejdřív to "
                                  "přečte cloud",
        "s_more": "ještě {s:.0f} s", "s_last": "další krok byl přes; než bude poslední, ještě {s:.0f} s",
        "s_over": "přes 0,3 klepnutí za 10 s", "s_fell": "tady zabrala pojistka", "s_top": "poslední krok, který řídicí jednotka vezme",
        "s_next": "další krok byl přes", "s_clean": "v mezích",
        "s_nought": "nula je známá",
        "f_level": "srovnáno na půl kroku a chybu", "f_off": "{r:+.1f} kroku vedle",
        "f_worse": "blíž to bylo při {c:+d}", "f_same": "další krok nečte lépe",
        "f_limit": "buňky jsou na mezi",
        "did": "  poslední změna {a} proti {b}: čteno {d:+.1f}, žádáno {w:+d}",
        "fell": "POJISTKA ZABRALA v {t:.0f} s záznamu {f}, {rpm} ot.: přidaný předstih od té chvíle nepůsobí.",
        "fell_now": "Nejdřív ještě dva tahy přes ty otáčky, nic se teď nepřidává: vyčerpají, co si "
                    "řízení klepání uložilo. Pak vypnout a zapnout zapalování a od toho, co po něm "
                    "stojí, po kroku: {c}",
        "again": "  po vypnutí zapalování jsou pryč; zpátky nahoru po kroku: {c}",
        "keep_ok": "PŘEDSTIH, JAK STOJÍ, SE MŮŽE ULOŽIT: {s:.0f} s ve vzduchu {w:.0f} °C a víc bez klepnutí",
        "keep_no": "ZATÍM NEUKLÁDAT: {x}",
        "k_over": "{b} ot. je přes mez", "k_more": "{b} ot. má na svém kroku {s:.0f} s ze {n:.0f}",
        "k_hot": "ve vzduchu {w:.0f} °C a víc klepl na {b} ot.",
        "k_warm": "{s:.0f} s ze {n:.0f} ve vzduchu {w:.0f} °C a víc{b}, tahy hned po delším stání "
                  "na volnoběh",
        "k_at": " na {b} ot.",
        "off": "  nepočítáno: {s:.0f} s plného plynu (dvojka a trojka, cestou ke kroku, nebo bez zachyceného retardu); klepnutí "
               "tam, kde se nic nepřidávalo: {n}; uložený retard vrácený na plný plyn: {p}",
        "ask": "Vyžádat, každé na jeho slovo: {c}",
        "nothing": "Nic k vyžádání: {w}",
        "all_done": "všechno čtené je hotové", "drive": "v tomhle kroku jezdit dál",
        "cyl": "Vlastní předstih každého válce při plné zátěži, {a:,}-{b:,} ot. na čtyřku a pětku: sekundy a "
               "jeho vlastní klepnutí v každém kroku (společný předstih tak, jak stojí teď)",
        "ccols": "  válec     krok      s   jeho klepnutí",
        "c_clean": "{s:.0f} s bez vlastního klepnutí", "c_nought": "nula je známá",
        "c_more": "ještě {s:.0f} s",
        "c_knock": "klepl na {k:+d}: odtud {n} kroky zpět",
        "c_two": "{n} kroky pod prvním klepnutím, které přišlo na {k:+d}",
        "c_own": "klepe na nule: zůstává na mapě",
        "c_top": "poslední krok, který jednotka bere, {s:.0f} s bez klepnutí",
        "c_wait": "nejdřív válec {c}", "c_later": "později než nula: nechává se",
        "c_four": "všechny čtyři dohromady přes 0,3 klepnutí za 10 s na {a:,}-{b:,} ot. ({n} za {s:.0f} s): "
                  "nic dalšího se nežádá, nejdřív to přečte cloud",
        "c_fell": "pojistka spadla: do dalšího klíče nepůsobí žádný krok dřív",
        "c_again": "{n} vlastní klepnutí za {s:.0f} s: o krok zpět, potom KEEP",
        "c_most": "všechny čtyři dohromady přes 0,3 klepnutí za 10 s ({n} za {s:.0f} s), nejvíc jich má on: "
                  "o krok zpět, potom KEEP",
        "c_stands": "stojí: {s:.0f} s, vlastních klepnutí {n}",
        "c_sofar": "ještě {s:.0f} s (vlastních klepnutí zatím {n})",
        "c_floor": "{n} vlastní klepnutí za {s:.0f} s a pozdější krok už jednotka nebere",
        "s_found": "vlastní obrazu, nalezeno na verzi 16: žádný krok dřív se nežádá",
        "found": "(vlastní čtveřice obrazu, válce 1 / 2 / 3 / 4: {f}; krok se čte na {s:.0f} s a žádný "
                 "dřívější se nejmenuje)",
        "found_same": "Stojí vlastní předstih obrazu: není co ukládat.",
        "keep_back": "CO STOJÍ, SE MŮŽE ULOŽIT: nic v tom není dřív než vlastní předstih obrazu",
        "k_back": "ještě je potřeba vyžádat krok zpět",
        "k_fell": "pojistka spadla", "k_cyl": "vlastní krok válce {c} není hotový",
        "keep_cyl": "PŘEDSTIH, JAK STOJÍ, SE MŮŽE ULOŽIT: vlastní krok každého válce je hotový",
        "keep_and": "; vlastní krok každého válce je hotový",
    },
}

#: One capture: its name, the release (None: not known), `spans` [(from,
#: the 22 cells, the guard fell)], `kind` the last record's (None: no 0x6B6), `fuel` [(t, n,
#: d x |T|^2 as `piece()` adds them)], `pull` {(stretch, its step's cells,
#: warm): s}, `knock` [(t, cylinder, stretch or None, its cells, warm)],
#: `fall` (t, rpm, stretch) of the guard's fall or None, `left` the seconds of
#: full throttle not counted, `back` the stored retards put back in them, `cyl`
#: `cyl_of()`'s three on an image with a spark of each cylinder's own (None before it).
Round = collections.namedtuple("Round", "name release spans kind fuel pull knock fall left back cyl",
                               defaults=(None, 0.0, 0, None))
Verdict = collections.namedtuple("Verdict", "word why asks")


# --- one capture ------------------------------------------------------------

def spans_of(second, records):
    """[(from, cells, fell)]: what stood, by the second, of
    `busframes.tunings()`'s records. Nought where the capture is of an image
    without them; [] where they are there and none is whole -- the release
    is not the one that made them, and what stood is not known."""
    out = [(t, tuple(r["cells"]), r["fell"]) for t, r in records if r["whole"]]
    return out if out or records or busframes.is_new(second) else [
        (0.0, (0,) * m59tune.CELLS, False)]


def at(spans, t):
    """(the cells, fell) at second t; the first span reaches back."""
    i = max(bisect.bisect_right([s[0] for s in spans], t) - 1, 0)
    return spans[i][1], spans[i][2]


def rows_at(cells, fell, stretch):
    """The steps that acted on a stretch: its rows' cells, and for the
    watched one the row at 5,000's; a fallen guard adds nothing."""
    rows = ROWS[stretch] or ((5000,) if stretch == WATCHED else ())
    got = (cells[m59tune.cell_of("full", r)] for r in rows)
    return tuple(min(v, 0) if fell else v for v in got)


def stretch_of(rpm):
    b = bisect.bisect_right(knockbus.GEAR_BANDS, rpm) - 1
    return knockbus.GEAR_BANDS[b] if b >= 0 else None


def as_ripple(z, pair=PAIR):
    """(1 less 4) + i (2 less 3), steps, as the ripple they make over a step
    of 1 less 4's."""
    return z.real + 1j * pair * z.imag


def as_steps(z, pair=PAIR):
    """`as_ripple()` taken back."""
    return complex(z.real + pair.imag / pair.real * z.imag, z.imag / pair.real)


def fuel_of(windows, law=LAW):
    """[(t, n, d)] of the windows the `part` cells act on whole: a window's
    ripple over a step's own there; added up, n / d is (1 less 4) + i (2
    less 3), steps from level."""
    g, lag, way = law
    out = []
    for w in windows:
        if (FUEL_RPM[0] <= w.rpm < FUEL_RPM[1] and FUEL_LOAD[0] <= w.load < FUEL_LOAD[1]):
            t = probedrive.way(w.rpm, w.load, lag, *way) * g
            n, d = w.sums
            out.append((w.t, as_steps(n * t.conjugate()), d * abs(t) ** 2))
    return out


def acting(cells, fell, rpm, load):
    """The step the ECU adds there, by its own rule."""
    return m59tune.spark_step(cells, int(rpm / m59tune.RPM), int(load), fell)


def pulls_of(drive, spans, air, load, heard):
    """({(stretch, its cells, warm): seconds of full throttle}, the seconds
    left out), by `knockbus.Drive.seconds()`'s rule: in `READ_GEARS`, **each
    of the four cylinders' retards heard within `HEARD_S`** (`fresh()`),
    and where a row is raised with its step acting or one short of it."""
    out, left = collections.Counter(), 0.0
    held = 0
    for a, r in zip(drive.rows, drive.rows[1:]):
        if r[2] < knockbus.PULL_THROTTLE:
            held = 0
            continue
        held += 1
        b = stretch_of(r[1])
        if held <= knockbus.HOLD_FRAMES or r[0] - a[0] > 0.1 or b is None:
            continue
        cells, fell = at(spans, r[0])
        key = rows_at(cells, fell, b)
        if (knockbus.gear_of(r[1], r[7]) not in READ_GEARS
                or not fresh(heard, r[0])
                or ROWS[b] and max(key) > 0
                and acting(cells, fell, r[1], load(r[0])) < max(key) - 1):
            left += r[0] - a[0]
            continue
        out[b, key, air(r[0]) >= WARM_C] += r[0] - a[0]
    return out, left


def before(times, t, none):
    """The last of `times` up to second t."""
    i = bisect.bisect_right(times, t)
    return times[i - 1] if i else none


def fresh(heard, t):
    """Whether every one of the four cylinders' retards was caught within
    `HEARD_S` of second t: `heard` the four's sample times, by cylinder. A
    second in which one of them was not heard is no second without its
    knock, and none for the four together either (the audit's A027.3: to
    28/12/2026 the four's times were pooled, and a cylinder whose retard
    never came was given its seconds by the other three's)."""
    return len(heard) == 4 and all(t - before(h, t, -math.inf) <= HEARD_S for h in heard)


def placed(cells, fell, rpm, load):
    """The stretch a knock is laid to: its own -- or, where its row has
    nothing added and a neighbour's added spark acts, the nearest one's."""
    b = stretch_of(rpm)
    if acting(cells, fell, rpm, load) > 0 and (b is None or max(rows_at(cells, False, b), default=0) <= 0):
        up = [x for x in ROWS if ROWS[x] and max(rows_at(cells, False, x)) > 0]
        return min(up, key=lambda x: abs(ROWS[x][0] - rpm), default=b)
    return b


def fall_of(spans, retard, drive, load):
    """(t, rpm, stretch) of the guard's fall: where a cylinder's retard came
    to `GUARD_DEG` within the two seconds before the record says so, else
    where the record does; None without one."""
    said, cells = next(((t, c) for t, c, f in spans if f), (None, None))
    if said is None:
        return None
    up = [t for samples in retard for (_, u), (t, v) in zip(samples, samples[1:])
          if u < GUARD_DEG <= v and said - 2.0 <= t <= said + 0.1]
    t = max(up, default=said)
    rpm = drive.at(t)[0]
    b = placed(cells, False, rpm, load(t))
    return t, rpm, min(max(b or 0, min(ROWS)), WATCHED)


def cyl_state(cells, fell):
    """(the four cylinders' own steps, 1 to 4, the common spark's cells at
    full throttle) that acted: a fallen guard adds nothing earlier."""
    lim = (lambda v: min(v, 0)) if fell else (lambda v: v)
    return (tuple(lim(cells[m59tune.cell_of("cyl", c)]) for c in (1, 2, 3, 4)),
            tuple(lim(v) for v in cells[:FULL_CELLS]))


def cyl_of(drive, spans, load, heard, knocks):
    """A capture read for each cylinder's own spark: ({(cylinder, its step,
    the common cells): seconds}, {the same: its knocks}, {`cyl_state()`:
    [seconds, the four's knocks]}). The seconds by `pulls_of()`'s rule at
    `CYL_RPM` -- every cylinder's retard heard, its own among them --; a
    cylinder's where its step acts whole or one short of it.
    `knocks` [(t, cylinder)], the real ones: a cylinder's own wherever its
    added spark acted, and in the stretch at full throttle; the four's in
    the stretch at full throttle."""
    secs, own, four = collections.Counter(), collections.Counter(), {}
    held = 0
    for a, r in zip(drive.rows, drive.rows[1:]):
        if r[2] < knockbus.PULL_THROTTLE:
            held = 0
            continue
        held += 1
        if (held <= knockbus.HOLD_FRAMES or r[0] - a[0] > 0.1 or not CYL_RPM[0] <= r[1] < CYL_RPM[1]
                or knockbus.gear_of(r[1], r[7]) not in READ_GEARS
                or not fresh(heard, r[0])):
            continue
        cells, fell = at(spans, r[0])
        state, d = cyl_state(cells, fell), r[0] - a[0]
        four.setdefault(state, [0.0, 0])[0] += d
        for c in (1, 2, 3, 4):
            step = state[0][c - 1]
            if step <= 0 or m59tune.cyl_step(cells, c, int(r[1] / m59tune.RPM), int(load(r[0])), fell) >= step - 1:
                secs[c, step, state[1]] += d
    for t, c in knocks:
        rpm, _, since = drive.at(t)
        cells, _ = at(spans, t)
        fell = any(f and s < t - 0.5 for s, _, f in spans)
        state = cyl_state(cells, fell)
        there = since is not None and CYL_RPM[0] <= rpm < CYL_RPM[1]
        if there:
            four.setdefault(state, [0.0, 0])[1] += 1
        if there or m59tune.cyl_step(cells, c, int(rpm / m59tune.RPM), int(load(t)), fell) > 0:
            own[c, state[0][c - 1], state[1]] += 1
    return dict(secs), dict(own), four


def cyl_states(rounds):
    """`cyl_of()`'s three of every capture together; None where none has
    a spark of each cylinder's own."""
    got = [r.cyl for r in rounds if r.cyl is not None]
    if not got:
        return None
    secs, own, four = collections.Counter(), collections.Counter(), {}
    for s, o, f in got:
        secs.update(s)
        own.update(o)
        for k, (a, b) in f.items():
            x = four.setdefault(k, [0.0, 0])
            x[0], x[1] = x[0] + a, x[1] + b
    return secs, own, four


def judge_cyl(c, step, full, secs, own, tx):
    """The verdict on cylinder `c` standing at `step` with the common cells
    `full`; its `asks` the step to ask for, or None."""
    s = secs.get((c, step, full), 0.0)
    hit = sorted(k for (cc, k, f), n in own.items() if cc == c and f == full and n and k > 0)
    if step < 0:
        return Verdict("done", tx["c_later"], None)
    if hit:
        goal = max(hit[0] - CYL_BACK, 0)
        if step > goal:
            return Verdict("back", tx["c_knock"].format(k=hit[0], n=CYL_BACK), step - 1)
        if step == goal:
            return Verdict("done", tx["c_two"].format(k=hit[0], n=CYL_BACK), None)
        return Verdict("go", tx["c_two"].format(k=hit[0], n=CYL_BACK), step + 1)
    if not step:
        if own.get((c, 0, full)):
            return Verdict("done", tx["c_own"], None)
        return Verdict("go", tx["c_nought"], 1)
    if step >= m59tune.SPARK_MOST:
        return (Verdict("done", tx["c_top"].format(s=s), None) if s >= CYL_TOP_S
                else Verdict("more", tx["c_more"].format(s=CYL_TOP_S - s), None))
    if s >= CYL_S:
        return Verdict("go", tx["c_clean"].format(s=s), step + 1)
    return Verdict("more", tx["c_more"].format(s=CYL_S - s), None)


def judge_found(c, step, full, secs, own, tx):
    """The verdict on cylinder `c` standing at `step` on an image whose own
    four are a search's end (`found_of()`): `FOUND_KNOCKS` of its own knocks
    at `FOUND_KNOCKS` a `FOUND_S` and more -- "a cylinder that knocks again
    and again" -- take it one step back; under `FOUND_S` more is asked for;
    then it stands. Never a step earlier."""
    s, n = secs.get((c, step, full), 0.0), own.get((c, step, full), 0)
    if n >= FOUND_KNOCKS and n * FOUND_S >= FOUND_KNOCKS * s:
        if step - 1 < m59tune.limits(m59tune.cell_of("cyl", c))[0]:
            return Verdict("stop", tx["c_floor"].format(n=n, s=s), None)
        return Verdict("back", tx["c_again"].format(n=n, s=s), step - 1)
    if s < FOUND_S:
        return Verdict("more", tx["c_sofar"].format(s=FOUND_S - s, n=n), None)
    return Verdict("done", tx["c_stands"].format(s=s, n=n), None)


def found_of(release):
    """The four cylinders' own steps, 1 to 4, of an image whose tuning
    begins on a numbered set of its own (release 17: what the search on
    release 16 found); None for any other."""
    own = m59img.own_tune(release) if release is not None else None
    if not own or not own[0]:
        return None
    return tuple(own[1][m59tune.cell_of("cyl", c)] for c in (1, 2, 3, 4))


def judge_cyls(cells, fell, states, tx, found=None):
    """{cylinder: Verdict} for what stands: those of `CYL_ORDER` in their
    turn, and any other whose cell is off nought. STOP for all of them
    where the four together are over the limit at this state, or the guard
    has fallen -- for a cylinder's step or for the common one (the audit's
    A027.4: with the common step alone added and the guard fallen cylinder
    4 was still told GO ON).

    `found` (`found_of()`): the image's own four are a search's end. All
    four are read by `judge_found()`; where the four together are over the
    limit on `FOUND_S` and more, the cylinder with the most knocks of its
    own -- of two alike the one standing earlier -- goes one step back."""
    secs, own, four = states
    steps, full = cyl_state(cells, False)
    s, n = four.get((steps, full), (0.0, 0))
    out = {}
    if found is not None:
        for c in (1, 2, 3, 4):
            out[c] = (Verdict("stop", tx["c_fell"], None) if fell
                      else judge_found(c, steps[c - 1], full, secs, own, tx))
        if not fell and n > KNOCK_RATE * max(s, FOUND_S) and not any(v.word == "back" for v in out.values()):
            c = max((1, 2, 3, 4), key=lambda c: (own.get((c, steps[c - 1], full), 0), steps[c - 1], -c))
            if steps[c - 1] - 1 >= m59tune.limits(m59tune.cell_of("cyl", c))[0]:
                out[c] = Verdict("back", tx["c_most"].format(n=n, s=s), steps[c - 1] - 1)
        return out
    for c in sorted(set(CYL_ORDER) | {c for c in (1, 2, 3, 4) if steps[c - 1]}, key=lambda c: (
            CYL_ORDER.index(c) if c in CYL_ORDER else len(CYL_ORDER), c)):
        if fell:                              # whichever step it fell for, the common one included
            v = Verdict("stop", tx["c_fell"], None)
        elif max(steps) > 0 and over(n, s):
            v = Verdict("stop", tx["c_four"].format(a=CYL_RPM[0], b=CYL_RPM[1], n=n, s=s), None)
        else:
            v = judge_cyl(c, steps[c - 1], full, secs, own, tx)
            first = next((x for x in CYL_ORDER if x in out and out[x].word != "done"), None)
            if v.word == "go" and c in CYL_ORDER and first is not None:
                v = Verdict("more", tx["c_wait"].format(c=first), None)
        out[c] = v
    return out


def read(path, release=None):
    """One capture's `Round`."""
    frames = canlog.parse_file(path)
    rows, bursts, second = both = ecuframe.read_both(path, frames)
    if release is None:
        release = next((s["release"] for _, s in reversed(ecuframe.fuel_status(path, frames))
                        if s["whole"]), None)
    records = busframes.tunings(second, release or 0)
    spans = spans_of(second, records)
    if not spans:
        return Round(os.path.basename(path), release, [], None, [], {}, [])
    intake = [(r.t, m59tel.scaled2("intake", r.fields["intake"]))
              for r in second if "intake" in r.fields]
    at_t = [t for t, _ in intake]

    def air(t):
        return intake[min(bisect.bisect_left(at_t, t), len(at_t) - 1)][1] if intake else -99.0
    a6 = ecuframe.series(rows, "load") if rows else []
    a6_t = [t for t, _ in a6]

    def load(t):
        return a6[max(bisect.bisect_right(a6_t, t) - 1, 0)][1] if a6 else 0
    by_cyl = ecuframe.retards(rows) if rows else {}
    retard = [s for s, _ in by_cyl.values()]
    drive = knockbus.Drive(tipinscan.read(path, frames))
    knock, back = [], 0
    for t, c, _, kind in ecuframe.knocks(rows) if rows else ():
        rpm, _, since = drive.at(t)
        if kind != "knock":
            back += since is not None
            continue
        # the record of a guard that fell on this knock may be there already
        cells, _ = at(spans, t)
        fell = any(f and s < t - 0.5 for s, _, f in spans)
        b = (placed(cells, fell, rpm, load(t))
             if since is not None or acting(cells, fell, rpm, load(t)) > 0 else None)
        knock.append((t, c, b, None if b is None else rows_at(cells, fell, b),
                      air(t) >= WARM_C))
    heard = [sorted(t for t, _ in by_cyl[c][0]) if c in by_cyl else [] for c in (1, 2, 3, 4)]
    pull, left = pulls_of(drive, spans, air, load, heard)
    cyl = None
    if release is not None and release >= m59tune.CYL_FROM:
        cyl = cyl_of(drive, spans, load, heard,
                     [(t, c) for t, c, _, kind in (ecuframe.knocks(rows) if rows else ()) if kind == "knock"])
    return Round(os.path.basename(path), release, spans,
                 records[-1][1]["kind"] if records else None,
                 fuel_of(probedrive.read(path, frames, both)),
                 pull, knock, fall_of(spans, retard, drive, load), left, back, cyl)


# --- the fuel ---------------------------------------------------------------

def reading(windows):
    """(seconds, (1 less 4) + i (2 less 3), the two errors) of `fuel_of()`'s
    windows together; the errors infinite under three pieces."""
    size = int(round(PIECE_S / probedrive.WINDOW_S))
    pieces = [(sum(w[1] for w in p), sum(w[2] for w in p))
              for p in (windows[i:i + size] for i in range(0, len(windows), size))]
    n, d = sum(p[0] for p in pieces), sum(p[1] for p in pieces)
    k = len(pieces)
    if k < 3:
        return len(windows) * probedrive.WINDOW_S, n / d, (math.inf, math.inf)
    left = [(n - a) / (d - b) for a, b in pieces]
    mean = sum(left) / k
    return (len(windows) * probedrive.WINDOW_S, n / d,
            tuple(max(FUEL_ERR, math.sqrt((k - 1) / k * sum(part(z - mean) ** 2 for z in left)))
                  for part in (lambda z: z.real, lambda z: z.imag)))


def part_cells(cells):
    return tuple(cells[m59tune.cell_of("fuel", c, "part")] for c in (1, 2, 3, 4))


def fuel_states(rounds):
    """{the four `part` steps: the windows read with them}, in the order
    they first stood."""
    out = {}
    for r in rounds:
        for w in r.fuel:
            out.setdefault(part_cells(at(r.spans, w[0])[0]), []).append(w)
    return out


def by_contrast(states, k):
    """{the contrast's step: (s, steps from level, error)}: every state that
    has it, read together."""
    a, b = PAIRS[k]
    got = {}
    for four, wins in states.items():
        got.setdefault(four[a - 1] - four[b - 1], []).extend(wins)
    out = {}
    for c, wins in got.items():
        s, z, e = reading(wins)
        out[c] = (s, z.imag if k else z.real, e[k])
    return out


def read_enough(r):
    """Whether `by_contrast()`'s reading says anything of half a step."""
    return r[0] >= FUEL_S and r[2] <= FUEL_SURE


def shifted(four, k, by):
    """The cells to ask for that move contrast `k` by `by` steps (at most
    two), one step of one cylinder each and the four's sum kept near
    nought: ({cylinder: its new step}, how far it got)."""
    a, b = PAIRS[k]
    up, down = (a, b) if by > 0 else (b, a)
    lo, hi = m59tune.FUEL_PART
    now, new = dict(enumerate(four, 1)), {}
    for _ in range(min(abs(by), 2)):
        total = sum({**now, **new}.values())
        order = [(up, 1), (down, -1)] if total <= 0 else [(down, -1), (up, 1)]
        for c, d in order:
            if c not in new and lo <= now[c] + d <= hi:
                new[c] = now[c] + d
                break
    return new, len(new) * (1 if by > 0 else -1)


def judge_fuel(four, reads, k, tx):
    """The verdict on contrast `k` with `four` standing."""
    a, b = PAIRS[k]
    c = four[a - 1] - four[b - 1]
    s, rest, err = reads.get(c, (0.0, 0.0, math.inf))
    if not read_enough((s, rest, err)):
        return Verdict("more", tx["s_more"].format(
            s=FUEL_S - s if s < FUEL_S else FUEL_MORE_S), {})
    known = {x: r for x, r in reads.items() if read_enough(r)}
    for x, (_, was, e) in known.items():
        if abs((rest - was) - (c - x)) > max(1.0, FUEL_MISS * math.hypot(err, e)):
            return Verdict("stop", tx["f_stop"].format(d=rest - was, w=c - x), {})
    best = min(known, key=lambda x: abs(known[x][1]))
    if abs(rest) > abs(known[best][1]) + err:
        asks, _ = shifted(four, k, best - c)
        return Verdict("back", tx["f_worse"].format(c=best), asks)
    if abs(rest) <= 0.5 + err:
        if err > FUEL_LEVEL:
            return Verdict("more", tx["s_more"].format(s=FUEL_MORE_S), {})
        return Verdict("done", tx["f_level"], {})
    by = -int(math.copysign(max(1, round(abs(rest))), rest))
    asks, got = shifted(four, k, by)
    if not got:
        return Verdict("done", tx["f_limit"], {})
    if c + got in known:
        return Verdict("done", tx["f_same"], {})
    return Verdict("go", tx["f_off"].format(r=rest), asks)


# --- the spark --------------------------------------------------------------

def over(knocks, seconds):
    """Whether so many knocks are over the owner's limit, the time under
    `KNOCK_S` taken as that."""
    return knocks > KNOCK_RATE * max(seconds, KNOCK_S)


def spark_states(rounds):
    """{stretch: {its cells: [seconds, Counter(knocks by cylinder), warm
    seconds, warm knocks, forced over]}}."""
    out = {b: {} for b in ROWS}

    def of(b, cells):
        return out[b].setdefault(cells, [0.0, collections.Counter(), 0.0, 0, False])
    for r in rounds:
        for (b, cells, warm), s in r.pull.items():
            of(b, cells)[0] += s
            of(b, cells)[2] += s if warm else 0.0
        for _, c, b, cells, warm in r.knock:
            if b is not None:
                of(b, cells)[1][c] += 1
                of(b, cells)[3] += warm
        if r.fall:
            stood = next(c for _, c, f in r.spans if f)
            of(r.fall[2], rows_at(stood, False, r.fall[2]))[4] = True
    return out


def judge_spark(cells, reads, tx):
    """The verdict on a stretch whose rows stand at `cells`."""
    s, by, _, _, forced = reads.get(cells, (0.0, {}, 0.0, 0, False))
    n = sum(by.values())
    up = tuple(v + 1 for v in cells)
    bad = {x for x, r in reads.items() if r[4] or over(sum(r[1].values()), r[0])}
    if cells in bad:
        return Verdict("back", tx["s_fell" if forced else "s_over"], tuple(v - 1 for v in cells))
    last = any(all(b >= u for b, u in zip(x, up)) for x in bad)
    if last or max(up) > m59tune.SPARK_MOST:
        if s < KNOCK_S and any(cells):
            why = "s_last" if last else "s_more"
            return Verdict("more", tx[why].format(s=KNOCK_S - s), None)
        return Verdict("done", tx["s_next" if last else "s_top"], None)
    if not any(cells):
        return Verdict("go", tx["s_nought"], up)
    if s >= KNOCK_S or (not n and s >= CLEAN_S):
        return Verdict("go", tx["s_clean"], up)
    return Verdict("more", tx["s_more"].format(s=(KNOCK_S if n else CLEAN_S) - s), None)


# --- the report -------------------------------------------------------------

def _steps(v):
    return "/".join(f"{x:+d}" if x else "0" for x in v)


def report(rounds, lang="en", fuel=True, spark=True, out=sys.stdout):
    """Prints the reading; returns {what: Verdict}, or None where what
    stood is not known in one of the captures."""
    tx = TEXT[lang]
    num = (lambda x: x.replace(",", " ").replace(".", ",")) if lang == "cs" else (lambda x: x)

    def say(line):
        print(line, file=out)
    lost = [r for r in rounds if not r.spans]
    for r in lost:
        say(tx["lost"].format(f=r.name, r="?" if r.release is None else r.release))
    if lost:
        return None
    last = rounds[-1]
    cells = last.spans[-1][1]
    say(tx["head"].format(n=len(rounds), r=last.release if last.release is not None else "?",
                          w=tx["old"] if last.kind is None else
                          (", ".join(f"{n} {v:+d}" for n, v in zip(m59tune.cell_names(last.release), cells) if v)
                           or tx["nought"]) + f" ({tx['kind'][last.kind]})"))
    got, asks = {}, []
    found = found_of(last.release)
    if fuel:
        states, four = fuel_states(rounds), part_cells(cells)
        head = tx["fuel"].format(a=FUEL_RPM[0], b=FUEL_RPM[1], c=FUEL_LOAD[0], d=FUEL_LOAD[1])
        say(head.replace(f"{FUEL_RPM[0]:,}-{FUEL_RPM[1]:,}",
                         num(f"{FUEL_RPM[0]:,}-{FUEL_RPM[1]:,}")))
        if states:
            say(tx["fcols"])
        else:
            say(tx["none"])
        for k, wins in states.items():
            s, z, e = reading(wins)
            both = "   ".join(num(f"{v:+5.1f} +-{x:.1f}") if x < math.inf else num(f"{v:+5.1f}      ")
                              for v, x in zip((z.real, z.imag), e))
            say(f"  {_steps(k):<16s} {s:5.0f}   {both}{tx['now'] if k == four else ''}")
        for k, (a, b) in enumerate(PAIRS):
            reads = by_contrast(states, k)
            v = judge_fuel(four, reads, k, tx)
            got[a, b] = v
            say(tx["pair"].format(a=a, b=b, v=f"{tx[v.word]} -- {num(v.why)}"))
            c = four[a - 1] - four[b - 1]
            others = [x for x in reads if x != c and read_enough(reads[x])]
            if others and c in reads and read_enough(reads[c]):
                say(num(tx["did"].format(a=a, b=b, d=reads[c][1] - reads[others[-1]][1],
                                         w=c - others[-1])))
            asks += [f"fuel {cyl} part={step}" for cyl, step in sorted(v.asks.items())]
        if any(got[p].word == "stop" for p in PAIRS):     # the scale is one: neither pair moves
            asks = []
    if spark:
        reads = spark_states(rounds)
        say(tx["spark"])
        say(tx["scols"].format(w=WARM_C))
        fell_now = last.spans[-1][2]
        for b in ROWS:
            now = rows_at(cells, False, b)
            for key in sorted(set(reads[b]) | {now}):
                s, by, warm, hot, _ = reads[b].get(key, (0.0, {}, 0.0, 0, False))
                n = sum(by.values())
                rate = f"{10 * n / s:.2f}" if s >= KNOCK_S else ""
                say(num(f"  {knockbus.band_name(knockbus.GEAR_BANDS, b).replace(' rpm', ''):<14s}")
                    + f" {_steps(key[:1]) if len(set(key)) < 2 else _steps(key):<6s}{s:6.0f}   "
                    + f"{'/'.join(str(by.get(c, 0)) for c in (1, 2, 3, 4)):<15s}  "
                    + f"{num(rate):<6s}   {warm:4.0f} s  {hot}"
                    + (tx["now"] if key == now and ROWS[b] else ""))
            if not ROWS[b]:
                continue
            v = judge_spark(now, reads[b], tx)
            if b == 4800 and v.word != "back":        # the row at 5,000 reaches to 5,600
                w = reads[WATCHED].get(now)
                if w and any(now) and (w[4] or over(sum(w[1].values()), w[0])):
                    v = Verdict("back", tx["s_over"] + num(" (5,300-5,900)"),
                                tuple(x - 1 for x in now))
            if found is not None and v.word == "go":   # the search is over: no step earlier is named
                v = Verdict("done", tx["s_found"], None)
            got[b] = v
            say(f"      {tx[v.word]} -- {num(v.why)}")
            if v.asks and not fell_now:
                asks += [f"full {r}={x}" for r, x in zip(ROWS[b], v.asks)]
        say(tx["off"].format(n=sum(1 for r in rounds for k in r.knock if k[2] is None),
                             s=sum(r.left for r in rounds), p=sum(r.back for r in rounds)))
        for r in rounds:
            if r.fall:
                say(tx["fell"].format(t=r.fall[0], f=r.name, rpm=num(f"{r.fall[1]:,.0f}")))
        up = {n: v for n, v in zip(NAMES, cells) if n.startswith("full") and v}
        if fell_now:
            for b in (x for x in ROWS if ROWS[x]):
                for r, x in zip(ROWS[b], got[b].asks or ()):
                    if got[b].word == "back":
                        up[f"full {r}"] = x
            say(tx["fell_now"].format(c=way_up(up) or tx["nought"]))
        elif last.kind == "TEMP" and up:
            say(tx["again"].format(c=way_up(up)))
        states, own = cyl_states(rounds), None
        if states is not None:
            steps, full = cyl_state(cells, False)
            say(num(tx["cyl"].format(a=CYL_RPM[0], b=CYL_RPM[1])))
            if found is not None:
                say(tx["found"].format(f=" / ".join(f"{v:+d}" for v in found), s=FOUND_S))
            say(tx["ccols"])
            verdicts = judge_cyls(cells, fell_now, states, tx, found)
            for c, v in verdicts.items():
                for k in sorted({k for (cc, k, f) in set(states[0]) | set(states[1]) if cc == c and f == full}
                                | {steps[c - 1]}):
                    say(f"  {c:<9d} {_steps((k,)):<6s}{states[0].get((c, k, full), 0.0):6.0f}   "
                        f"{states[1].get((c, k, full), 0)}" + (tx["now"] if k == steps[c - 1] else ""))
                got["cyl", c] = v
                say(f"      {tx[v.word]} -- {num(v.why)}")
                if v.asks is not None:
                    asks.append(f"cyl {c}={v.asks}")
            if max(steps) > 0:                # said in the one last line, with the common spark
                own = (next((c for c, v in verdicts.items() if steps[c - 1] > 0 and v.word != "done"), None),)
    if spark and last.spans[-1][2] and not asks:
        pass                                 # two pulls and the key come first: said above
    elif asks:
        say(tx["ask"].format(c="; ".join(f'--cell "{a}"' for a in asks)))
    else:
        say(tx["nothing"].format(w=tx["all_done" if all(v.word == "done" for v in got.values())
                                      else "drive"]))
    if spark:
        line = (keep(cells, reads, got, tx, num, fell_now, own) if found is None
                else keep_found(cells, m59img.own_tune(last.release)[1], reads, got, tx, num, fell_now, own))
        if line:
            say(line)
    return got


def keep_found(cells, image, reads, got, tx, num, fell, own):
    """`keep()`'s line on an image whose own four are a search's end:
    nothing to keep while the image's own cells stand; a record with a
    step taken back and none earlier than the image's may be kept as soon
    as no step back is still asked for (plan.md, *Release 17*: "one step
    back over CAN and a KEEP"); one with anything earlier than the image's
    is a search again, and `keep()`'s rule."""
    if tuple(cells) == tuple(image):
        return tx["found_same"]
    if fell:
        return tx["keep_no"].format(x=tx["k_fell"])
    if any(v.word in ("back", "stop") for v in got.values()):
        return tx["keep_no"].format(x=tx["k_back"])
    spark = set(range(FULL_CELLS)) | {m59tune.cell_of("cyl", c) for c in (1, 2, 3, 4)}
    if any(cells[i] > image[i] for i in spark):
        return keep(cells, reads, got, tx, num, fell, own)
    return tx["keep_back"]


def way_up(cells):
    """`full 4000 1, 2, 3; ...`: the requests that bring nought there."""
    return "; ".join(f"{n} " + ", ".join(f"{x * (1 if v > 0 else -1):+d}"
                                         for x in range(1, abs(v) + 1))
                     for n, v in cells.items() if v)


def keep(cells, reads, got, tx, num, fell=False, own=None):
    """The last line: whether the added spark that stands may be kept, or
    the first thing it lacks; None with none added. **One line for the
    whole record** (the audit's A027.4: a KEEP stores all 22 cells, and to
    28/12/2026 the common spark's line could say "may be kept" under the
    cylinders' "not yet"): the common spark's rows and each cylinder's own
    step together, and never with the guard fallen. `own`: None where no
    cylinder's step earlier stands, else (the first cylinder not done, or
    None,)."""
    up = {b: rows_at(cells, False, b) for b in ROWS if ROWS[b]}
    up = {b: k for b, k in up.items() if max(k) > 0}
    if not up and own is None:
        return None
    no = lambda x: tx["keep_no"].format(x=x)  # noqa: E731
    if fell:
        return no(tx["k_fell"])
    name = {b: num(knockbus.band_name(knockbus.GEAR_BANDS, b).replace(" rpm", "")) for b in up}
    at_step = {b: reads[b].get(k, [0.0, {}, 0.0, 0, False]) for b, k in up.items()}
    for b in up:
        if got[b].word == "back":
            return no(tx["k_over"].format(b=name[b]))
    for b, x in at_step.items():
        if x[3]:
            return no(tx["k_hot"].format(b=name[b], w=WARM_C))
    for b, x in at_step.items():
        if x[0] < KNOCK_S:
            return no(tx["k_more"].format(b=name[b], s=x[0], n=KNOCK_S))
    for b, x in at_step.items():
        if x[2] < WARM_EACH:
            return no(tx["k_warm"].format(s=x[2], n=WARM_EACH, w=WARM_C,
                                          b=tx["k_at"].format(b=name[b])))
    s = sum(x[2] for x in at_step.values())
    if up and s < WARM_S:
        return no(tx["k_warm"].format(s=s, n=WARM_S, w=WARM_C, b=""))
    if own is not None and own[0] is not None:
        return no(tx["k_cyl"].format(c=own[0]))
    if not up:
        return tx["keep_cyl"]
    return tx["keep_ok"].format(s=s, w=WARM_C) + (tx["keep_and"] if own is not None else "")


def law(paths, out=sys.stdout):
    maps = probedrive.maps_of(probedrive.RECIPE)
    wins = [w for p in paths for w in probedrive.read(p)]
    cells = [(rpm, load, as_ripple(x), n, d)
             for rpm, load, x, n, d in probedrive.cells_of(wins, maps)]
    g, own, way, _ = probedrive.fit(cells, LAW_LAG)
    own = as_steps(own)
    print(f"LAW = ({g.real:.7f} {g.imag:+.7f}j, {LAW_LAG}, "
          f"({', '.join(f'{x:.6g}' for x in way)})); the engine's own part 1 less 4 "
          f"{own.real:+.1f}, 2 less 3 {own.imag:+.1f}; {len(wins) * probedrive.WINDOW_S:.0f} s",
          file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+", metavar="CAPTURE",
                    help="the search's _z1 captures, in the order they were made")
    ap.add_argument("--release", type=int, help="the image's number (default: 0x6B2's)")
    ap.add_argument("--fuel", action="store_true", help="the fuel alone")
    ap.add_argument("--spark", action="store_true", help="the spark alone")
    ap.add_argument("--lang", choices=sorted(TEXT), default="en")
    ap.add_argument("--law", action="store_true",
                    help="the way to the probe fitted anew on these captures, and nothing else")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.law:
        law(args.files)
        return 0
    rel = [args.release] * len(args.files)
    if len(args.files) == 1:
        rounds = [read(args.files[0], args.release)]
    else:
        with concurrent.futures.ProcessPoolExecutor(min(4, len(args.files))) as ex:
            rounds = list(ex.map(read, args.files, rel))
    both = args.fuel == args.spark
    got = report(rounds, args.lang, args.fuel or both, args.spark or both)
    return 0 if got is not None else 1


if __name__ == "__main__":
    sys.exit(main())
