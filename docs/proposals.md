# Proposals — what could be done next

**One list for the three repositories** (*the owner*, 18/12/2026): what
could be done next on the car, in the engine ECU, in the tools, in the
converter ([`canfuel`](https://github.com/PoJD/canfuel)) and on its board
([`kicad`](https://github.com/PoJD/kicad)). It replaces three files, each
kept in git as it last stood:

| was | what it held |
|---|---|
| [`docs/engine-health/roi-plan.md`](https://github.com/PoJD/aqyecu/blob/7657e02/docs/engine-health/roi-plan.md) | the next steps for S1 and S3 by what they cost against what they settle: the reviews of 10/12, 14/12 and 16/12 |
| canfuel's [`docs/firmware/ideas.md`](https://github.com/PoJD/canfuel/blob/696e748/docs/firmware/ideas.md) | ideas for extending the converter: built, declined and proposed |
| kicad's [`canfuel/docs/revision-b.md`](https://github.com/PoJD/kicad/blob/c54ff99/canfuel/docs/revision-b.md) | ideas for a board that does not exist: the hold-up supply, worked out from the datasheets |

**A proposal, never the plan.** [`engine-health/plan.md`](engine-health/plan.md)
stays the order of work on the car and holds only what the owner confirms;
[`engine-health/open.md`](engine-health/open.md) says where it stands and
[`engine-health/evidence.md`](engine-health/evidence.md) what that rests on.
**Nothing here is a step until he names it.** An item that is done leaves
this file for the document that describes it; one taken into `plan.md`
leaves it too; one declined moves to *Declined, settled or tried*, with the
reason, so that it is not proposed twice. A new idea — whichever repository
it is for — is written here and nowhere else.

**Marks**: *measured* — on this car's recordings; *general* — engine or
electronics knowledge; *reasoned* — an inference; *not checked* — said so.
**Every price and every probability is an estimate** (*reasoned*), not a
quote and not a measurement; the prices are parts and tools for work done
at home. A symptom or hypothesis by its number (S1, H13) is `open.md`'s.

---

## Where the work stands, and what holds it up — 28/12/2026

**The image in the ECU holds the symptom, not the cause**:
`…-air2-target2-closed-cut-cap-tooth-early-vent-warm-light-tel9`, release 15 (written 28/12:
release 14 with the trim's target by the ECU's counts), a fuel factor for each cylinder,
the ECU trimming the four
itself at a standing idle (*the owner*, 22/12: left running) with a
target for 1, 2 and 3, the released pedal's spark at the
main map's, the overrun's fuel cut held to a pedal let go and the load's
cap raised at the top row. Its frames
carry what a drive used to need VCDS for, and the converter's 9.1 (flashed 26/12, 9.0 since 25/12) shows
it and switches the trim and the
idle's new spark law. What makes cylinder 3 short is not named (the
ranking: `engine-health/open.md`, *The idle's candidates, ranked*);
release 7 (22/12) took the spark's step out at a light pedal and release 9
(23/12, `116`) the fuel cut at a held one, and with them the jerking there
(S12, closed 23/12); the jerk as the pedal is released stayed, and is closed as
accepted 27/12 (S31, `engine-health/refuted.md` D28).
**Release 10 was driven the night of 23–24/12**: the load's cap holds the
engine after an upshift no more (S32, closed for it 24/12; and 29/12 for the
lambda controller carried into a pull, which release 16 holds); **the fuel at part throttle was
found with it over CAN and kept, the spark at full throttle found and not
kept** (C23 and C32, done). **Release 11** (written 24/12, 03:38, `132` its first drive) has both
in the maps, the warm air's knock answered by the intake-air map, the trim's
centre at 131 / 127 / 136 / 134 with a step of two (was C39), the image's own four
and the scan's place sent. **Release 12** (written 25/12, about 03:14;
`133`–`135`): the same maps and a new law for the idle's spark, the crank's last tooth
taken into it, **which the car showed to be worth what the desk had said — the steps
from stroke to stroke 15 % smaller, `IdleHealth` 38.8 → 28.7 in one stop** (C42 to C44,
done: `ecu/README.md`, *The idle's settings, tried against each other*); its drive by
the protocol is read (25/12 late night, `136`–`138`: *Read on release 12's drive*, below).
**Release 13 was in the car until 27/12, 20:29** (written 26/12, 20:35; `139`–`142`: *Read on release 13's
drive*, below): what that drive asked for in one image. **Release 14 was in the car
from 27/12, 21:28, to 28/12, 00:55, and read** (*Release 14 ordered*, *Read on release
14's first evening*, below; its first write stopped at 20 %, and it was built anew the
same evening on the audit's A023.3). **Release 15 was in the car
28/12, 01:10 to 20:36** (the trim's target; *Read on release 15's first drive*, below), **release 16
from then to 29/12, 02:12** (*Read on release 16's first evening*, below), **and release 17
is since** (`engine-health/plan.md`, *Release 17*; the audit's A028 on it came after the
write: C76). **No
image is written before it has run whole at the desk and passed** (*the owner*,
23/12: `ecu/preflash.py`); the auditor, away from 23/12, is back since 27/12 (A019, on F15, and its
review of release 6 and C14, then its review of releases 7 to 13, A020, its follow-up A021, A022 on release 13's idle and the trim's boundaries and A023 on release 14, all answered: `engine-health/audit-responses.md`; C62 and E13 came of the second, nothing new of the third, **C63 to C66, F19 and F20 of A022** — a next image's, a reader's and the tools', none of them a reason to write; C62, C63 and C64 went into release 14 the same day, C66 not, C65 not yet). After
it comes the spring's session (`plan.md` Step 3).

**What holds the work up:**

1. **Nothing reads cylinder 3 with the intake on.** The bus carries one
   engine speed for every 180° of crank (canfuel's
   [`can-decoding.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/can-decoding.md),
   Trap 6), and the ECU's frame carries its roughness, not each tooth,
   so a stroke's compression and its burn cannot be told apart, nor the
   inlet valve from the exhaust valve; every reading that could name the
   cause sits behind the upper intake (*The review of 10/12*, below) —
   or is A1 and A2.
2. **Data come only when the laptop rides along.** An everyday drive
   leaves the display's photographs alone.
3. **The converter's program memory is full** (canfuel's `README.md`,
   its generated block) — E7.

**A1 and A2 — not now** (*the owner*, 18/12): they do not draw him for
the moment. The rest stands as proposed.

**Every symptom read anew, 27/12 night** (*the owner*: S1 and S3 first, the ECU's
part looked for again, with the simulators; `engine-health/evidence.md`, *Where it
stands*). **No new proposal for the ECU came of it**, and the reason is the finding:
what release 13 still counts at the warm idle comes at random, goes with nothing the
ECU does, and four fifths of it leaves with the electrical load on — **A8**, and the
tensioner's film in the plan, are the only steps here that bear on that count. *Looked
at and dropped, each for a reason in the same place*: the last tooth's law weaker (a
twentieth of the counts for a fifth of the calm), another four for the idle (a tenth),
a load the ECU could switch itself (it has none of any size: the fan is not its own,
the coils' charge and the probes' heaters are an ampere or two), and the roughness's
other trend, the median the code keeps beside the one it uses (a change of the
detection, which is no cure — *the owner*).

**The whole engine, not the idle alone** (*the owner*, 22/12: the aim is
this ECU brought to this engine over all of its running, and not
everything has to learn by itself — some things are simply changed in the
flash). The eleven drives on the ECU's frame were read by engine speed and
load for it (`engine-health/refuted.md` D21, *The whole range on the frame*;
S3, *Off the idle on the frame*; `engine-health/refuted.md` D22; `engine-health/lambda-adaptation.md`,
*The loop by engine speed and load*). **What the data carry, strongest
first**: the fuel maps from 1,480 rpm,
never fitted, and read by cylinder since 23/12 (C23 until then; found by
driving the night of 23–24/12); the trim's four
through a cold start (was C24); the knock at part throttle (was C26; E12); the
crank wheel's pair in the ECU's roughness (was C25);
the spark with the pedal released (taken into `plan.md` 22/12 night as
release 7; what it left was C30, closed 24/12). **What they do not carry**: a
misfire under load — there is none — and a fuel cell that would give 4
or 3 its two to four per cent back. F9 (done 28/12, `tools/enginemap.py`) keeps
the reading as a tool.

**C23, C25, C26 and C29 read together, the data and the code first**
(*the owner*, 22/12 evening: all four, the gate at which 014 counts
last — the counts off the idle may be the car's jerk — and a proposal
for him to approve; C24 not then). What the reading gave turned the
order round, and he took it up the same night: **C29 was taken into the plan** —
the ECU's closed-throttle flag turns on and off at a light held pedal
and steps the spark 11 to 15° with each turn; the image that takes the
step out is release 7, in the ECU since 22/12 night, S12 reopened on it (closed 23/12) and S31 added; **C26 and C23 with no
change to the ECU** (the knock at part throttle was three knocks and a
stored value — the rule that counts a knock was changed for it in
`ecuframe.py` and in the converter; the fuel factor runs at every
load, and nothing measured a cylinder's mixture off the idle then —
`tools/probedrive.py` does since 23/12); **C30,
what release 7 left, and C25's gate last**, each on what release 7's
drive showed (22/12 night, `115`; **C33, the fuel cut held to a pedal let go**, came of it and was taken into `plan.md` by him on 23/12; **C34**, the cut's end, is what its image leaves, **C35** what the counts at the switch were traced to; **C36**, the load's cap that holds the engine after an upshift, C3 read to its end, was taken into `plan.md` by him the same day, in release 10); **C31, a target of a cylinder's own for the trim**, read
and replayed the same night at his question, **taken by him into
release 7** and gone from this list (`ecu/README.md`, *The trim's
target*); **C28, the adaptations given where 032 stands**, reopened by
him the same night, read in the code and **closed by him again on what
it showed — the gain is small** (*Declined*, below). **Nothing more is built and nothing more enters `plan.md`
until he names it.**

**Section C cleared, 24/12** (*the owner*): C19, C24, C25, C26, C34, C35, C37
and C38 closed, with C39's wider reach and C30's time on the switch
(*Declined*, below). Left in it then: C20, C21, C30's column at load 22, C39's stop
begun on the centre and C41 (in the next image since 26/12); **C42 and C43 new the same day**, at his question
what could still calm the idle. **Late the same evening** (*the owner*, on the
day's reading): **C39's stop begun on the centre and C46 closed, C30's column at
load 22 dropped** — C30 is gone with it — (*Declined*, below); **C45's stand after
every write taken into `engine-health/plan.md`**, its byte not needed with it; C53
stays "not now"; the captured cold start C50 waited for came the next day (`136`) and closed it.

**The idle read whole, the same day** (*the owner*: more time on it, the idle now
and then at 30 and lower and still jumping to 60 and 70, and whatever else in the
engine's running is worth mending). What the recordings and the code gave is in
`engine-health/evidence.md` (S1, *The jumps to 60 and 70*, *The electrical load*; S3;
S30; S31) and `ecu/README.md` (five sections from *When the fuel is injected* on);
**what could be done about it is here**, each with its bytes. Strongest first:

- **C42**, the stabiliser's answer to the last tooth, the one change of the ECU's
  seen that reaches the largest share of the high readings, **and C43**, two
  settings against each other in one stop: **done, release 12, in the car since
  25/12 and read the same night** (`ecu/README.md`, *The idle's settings, tried
  against each other*; `engine-health/evidence.md` S1, *The last tooth read on the car*).
- **The ribbed belt's drive**, the first suspect and no more: a third of the
  scatter's variance goes within two seconds of the radiator fan coming on, on all
  four alike, and nothing of the ECU's was found to do that; read again 25/12, what
  goes is real motion that leaves no trace at the front probe (`engine-health/evidence.md`
  S1, *The electrical load*). Its tensioner's film is in the plan (*the owner*,
  24/12, `engine-health/plan.md`); **A8** is what could prove the drive — a calm idle
  without the belt — though not clear it.
- **C44**, one curve that takes a known part out of a drive's first stops: done, in
  release 12 as well. What every write does to those stops is the plan's since the
  same evening: one stand after every write (`engine-health/plan.md`, *After every
  write*; was C45; done on the car for the first time 25/12, `134`).
- **C20**, the injection's end, a few per cent at best and unknown: **taken into the
  plan by him 25/12**, tried with no write after release 12's drive and once more on
  release 13: ten teeth earlier nothing, thirty nothing with the four level — **closed**
  (*Declined, settled or tried*, below).
- C47 to C53 are small, uncertain, or only on top of something else; each says why. C57 is not a change to the
  engine: where the processor's time in a pass could be had back, for the day an image needs it. C58 neither: the
  last tooth's two constants of the wheel learnt by the image or set over CAN, for the day the crank's sensor is
  worked on. *(27/12: C47 and C49 are in release 14; C52, C53, C57 and C58 not taken — Declined, below.)*
- **Gone through and in order, nothing to change**: full throttle, the cruise, the
  injectors, the probes, the air path, the start and the warm-up
  (`engine-health/refuted.md` D21, *The whole range gone through*).

**Gone through again with release 12 driven, 25/12** (*the owner*: the result
being good, the research of 24 and 25/12 read again with the emulator and every
recording, for what in the ECU could still move the idle or the driving; and whether
the last tooth in the spark could help in driving, the misfires and the knock).

- **The twin called the law right, and for the right reason**: asked before the
  write, the steps −14 %, `IdleHealth` −27, the falls −42; the car in one stop −15.2 ±
  2.5, −26, −69, and a step's tie to the one before it +0.40 → +0.12 for the twin's
  +0.42 → +0.18. Its rules against release 12's own program on the emulator: the same
  steps (`ecu/README.md`, *The twin held to the car*). What it says of a rule of the
  idle can be taken at its ±.
- **The law is at its knee**: stronger brings a point or two and a roughness that
  scatters more, weaker gives three back (*Declined*, below). The cap and the law's
  shape: nothing.
- **What is left is not the spark's**: the steps stand at 2.47 rpm with the law and
  the trim, where what no forecast from the strokes before has is 2.4. The rest is
  each burn's own scatter and the part that goes with a load (A8).
- **The others, asked again beside the law**: C51 as it stood (the slow swing −20 %
  for −13, a rider); the stabiliser's curves halved or doubled, worse in the steps or
  in the swing; a higher target, 5 points of a hundred (tried, `refuted.md` D9). C47:
  `135` ended with the intake air at 60 °C and its last five minutes the calmest; no
  need seen. C48 (the plan's since 26/12) and C53 as they stand. **C20 is the one lever on the burn
  itself; release 12 tries it with no write, and it is in the plan.**
- **To watch, no change asked**: the trim under the law. The ECU's roughness scatters
  a fifth more and the four went to 131 / 130 / 135 / 132 on `135`; by the front probe
  the mixture inside the pairs came from 9 and 8 steps apart to 4 and 5 as the trim
  ran again, and 2's work from −7 % to −2. Where the four rest, and whether the trim's
  target (0.3 units for 1 and 3, set on the old law's roughness) still fits, was the
  protocol's stop's to say: at 128 / 131 / 137 / 132, 2 at its reach
  (`engine-health/plan.md`, *Release 13*).
- **Off the idle the law has nothing to take** (*Declined*, below;
  `engine-health/evidence.md` S3, *The misfires counted while driving*).

**Read on release 12's drive, 26/12** (`136`–`138`). *The owner*, the same day: **five
things go into the next image, whenever one is planned** — the trim's centre and its
reach (was C54), a quicker trim (was C48), the spark at 5,000 rpm a step back (was C55), a little fuel back to
cylinder 4 (was C41): `engine-health/plan.md`, *Release 13*. **No image is made for
them alone**, and none without his word. C50 closed by him (*Declined*, below). C21 may go
with them: his word is asked when the image is planned. C47, C49, C51, C52 and C53: no new need seen on the drive.

**The next image planned, 26/12 evening** (*the owner*: every proposal that makes sense
into it with those, the injection's end thirty teeth earlier as the image's own setting;
then his word on the set proposed). **Taken into `engine-health/plan.md`, *Release 13*,
release 13, and gone from this list**: the injection's end (6), **C21** (7), **C51 as a jump
of 8 in the map** (8), **C56 as a setting of the idle's trial, off by itself** (9). **Not in
it, each open as it stands**: **C47** (a summer's; no need seen at 60 °C on `135`), **C49**
(it moves the cells in which cylinder 4's fuel is to be read, and the released pedal's
spark earlier again, S31), **C52** (its model failed its one test), **C53** (no hang seen
with the idle air learnt).
**Built the same night and passed by the gate** (`../ecu/changelog.md`, *Release 13*),
with a tenth point of his from that night: **a RESTORE of the idle's kept setting**, so
that the converter asks for "the image's own" and is not rebuilt for an image's new
default — **canfuel's 9.1**, cut with it, which also has the display's 1 and 9.

**Read on release 13's drive, 26/12 night** (`139`–`142`; `engine-health/evidence.md` S1,
*Release 13's stop*, `refuted.md` D21, *Release 13's drive*). The three calmest stops on file, all
eight predictions as written; the trim inside its room. **Tried and closed**: the
injection's end (nothing with the four level) and the probe's threshold (0.08 % of
mixture at 550 mV) — *Declined, settled or tried*, below; **the injection's end closed
for a heat-soaked stop alone** (27/12, the audit's A020 K02.1: both orders ran warm;
cool air was read the night after, `145`: alike). **One thing the drive leaves, a proposal and no more**
(no image is planned; his word): **C60**, what a next image does with the earlier
injection and the trim's centre. The spark's row at 5,600 rpm in cold air, C59 until
27/12, is declined on his word after the night's pulls on the display (below). C47,
C49, C52 and C53: no new need seen. The converter's 9.1 was flashed the same night
and checked in the car 27/12 (*the owner*: its gestures tried, all in order).

**Release 14 ordered, 27/12** (*the owner*, on the list of every open proposal for the
ECU: a new image into the plan and begun at once). **Taken into
`engine-health/plan.md`, *Release 14*, and gone from this list**: **C47** (the idle's
spark given back on warm intake air), **C49** (the spark at a light load), **C60** (its
way (a): the earlier injection kept, the trim's centre moved to where the four rest
with it, at once; the order in cool air is made all the same, on
the image's first drive), **C62** and **C63**
(the trim's sums held to a check, its half-made window dropped where the idle's setting
changes), **C64** (the ECU's freeze frames on the fault page; an injector unplugged on
the first idle after the write files one). **Not taken** (*Declined*, below): C52, C53, C57, C58, C66.
**C65 not yet** (closed 28/12): it gives a captured drive nothing a capture has not. **Built the same
day and passed by the gate** (`../ecu/changelog.md`, *Release 14*), which gained a
check and had two put right on the way; **F21** came of that.

**Read on release 14's first evening, 27/12 night** (`143`–`145`;
`engine-health/evidence.md` S1, *Release 14's stops*, `refuted.md` D21, *Release 14's
drive*; `engine-health/plan.md`, *Release 14*, *Read*). Written at the second try; the
freeze frame filed and read; all eight figures of the warm stop as predicted. **Missed:
the trim's rest**, cylinder 2 on the range's floor in cool air — the rest goes with the
intake air. **The earlier injection in cool air: alike** (C60's question (b), closed;
*Declined, settled or tried*, below). **Release 15 ordered and built the same night**
(*the owner*): the trim's target by the ECU's counts, which was **C67** — taken into
`engine-health/plan.md`, *Release 15*, and gone from this list; the targets moved over
CAN and an alternating idle, asked for beside it, withdrawn by him the same night
(*Declined*). **New of that evening**: **C68** (the trim waiting out an arrival;
taken for release 16 on 28/12 and closed by him the same day on the desk's replay:
*Declined, settled or tried*),
**C69** (fuel for 2 and 3 at full throttle: his idea, with the reading against it;
in release 16 at his word, 28/12, widened by him that day to the knock's limit by
cylinder and the spark through the whole pull, which F15's step off the idle answered
the same day — **and closed by him on that answer: the fuel is not changed**;
*Declined, settled or tried*), **C72** (a spark of each cylinder's own, new of that
answer, found in the ECU's own code the same day; **built into release 16 at his word, with
its tuning over CAN**, and with it the common spark a step earlier at full load at
4,000 and 4,600 rpm: `engine-health/plan.md`, *Release 16*),
F22 (the target's replay as a tool: done 28/12, `lab/target.py`); F24 (the fan in `abtest.py` by both
rules together: done 28/12); **E12** corrected by what a pull's roughness
turned out to be.

**Read on release 15's first drive, 28/12 night** (`146`; `engine-health/evidence.md`
S1, *Release 15's stops*, *Other*, S32). The target met and all eight
figures of the warm stops as predicted; the counts not yet a verdict (two stops of
three). **Three things the drive brought that nobody had asked of it**: **P0422 on the
display after it**, the converter's test run behind half an hour of idling (**C70**,
the test's own figures on a frame: built into release 16 the same day and gone from
this list;
F23, done the same day; no symptom, the next drives waited for, and **a long idle waits
for the test after a write or a clearing** — *the owner*, 28/12, in
`engine-health/plan.md`); **a hesitation at a shift from 4th to 5th**, the lambda
controller carried lean into the pull (**S32 reopened for it** at his word; **C71**,
what the ECU could do about it, written at his asking and built into release 16 as
its variant B; `tipinscan.py` reads it now; read at the desk
the same day, F27, and **C73** left of it: the loop barred through a lift by one byte —
weighed against C71 B at the build, not taken, and declined on release 16's drives; **release 16 built anew the
same evening on the audit's A027.1**, the cylinders' step out of the pass that finds
the guard fallen — the common step's same order, found beside it (was C74),
is release 17's at his word: `engine-health/plan.md`, *Release 17*);
and three NO GOs of `firstlook.py` that were the tool's, mended the same day.

**Read on release 16's first evening, 28/12** (`147`–`154`; `engine-health/evidence.md` S1,
*Release 16's stop*, *Other*; `engine-health/refuted.md` D29, D21, *The spark by cylinder,
found over CAN*). The idle as predicted, no reopening of 41 carried lean (C73 declined for
it), P0422 not back and the converter's own figure far under its limit. **The spark by
cylinder found over CAN and kept, and into release 17 for good** (*the owner*, 29/12).
F2 read; the road's slope weighed from a phone (F15, `../lab/README.md`, *The road's slope
from a phone*). Release 15's target brought no fewer counts on its three stops.
**Nothing new for this list but what F15 has below.**

**Read at the desk, 28/12** (*the owner*: do the closed throttle's states in ordinary
driving spoil the two lambda cells, and send the idle's below nought?). **No** — the
flag is in neither cell's rule, and the captures from `90` bear the code out
(`engine-health/lambda-adaptation.md`, *Where each cell learns, and the closed
throttle's flag*). **No change of the ECU comes of it**; **F25** was new of it (the two
cells read as what the engine needs; done the same day), and C28, declined, has its note. **The ranking of
the idle cell's causes re-read on it the same day, at his word**: the standing negative
needs no fault at the idle, fuel from the oil stays first for the rich days of October
and November alone, and the need rises with hot running at the idle and the light
cruise alike, cause not known (`engine-health/lambda-adaptation.md`, *Ranked*, O11) —
which `changecheck.py`'s `map_need_idle` and `map_need_part` follow from drive to drive.

**Read against what is sold** (*the owner*, 22/12 night: the converter,
the display and the ECU's images held against the vent gauges, trip
computers, tuners' handhelds and dashes that are bought, for anything
plainly worth adding — the whole car's use, not the idle). *A survey of
the makers' manuals and pages, nothing tried*: P3's vent gauge,
CANchecked's own range, AWRON, FIS-Control and Polar FIS; ScanGauge,
UltraGauge, Banks' iDash and the phone apps; COBB's Accessport,
EcuTek's RaceROM, the JB4, APR's programs and the ME7 patches; the
dashes and the protections of the standalone ECUs. **None of them
carries what this car's frames do**: the nearest are a tuner's knock
monitors and Polar FIS's pages of retard and misfires by cylinder (for
later platforms) — the roughness, the lambda loop, the fault memory
with its times, a fuel factor of each cylinder's own and a trim are in
none. **What nearly every one has and this car has not** is plainer: a
warning that comes by itself, a trip set for the drive, a timed
acceleration, a record with no laptop in the car, an oil pressure, a
second map chosen from the seat, readiness in words. Each is an item
below, but for the warning, declined by the owner since —
**E6** (the drive's trip set and the times), **E8** (the oil pressure),
**D2** (the logger, by name), the spark and the fuel tuned over CAN (C32,
since in `plan.md`), and the readiness in words (done 28/12/2026:
`tools/readiness.py`). **Read and not proposed**: launch control, a
flat-shift limiter, a valet or anti-theft program and its PIN — nothing
for a cable throttle and 85 kW, and the car has its immobiliser; the
engine lamp as a knock or shift lamp — the display shows the retard,
and the lamp on 0x604 was declined (22/11); an idle speed set from the
seat (`refuted.md` D9); a rev limit by the coolant in the ECU — the
display's own colour says it with no image; the other units' fault memories from the
display — they are read on the K-line, a board that is closed (*G*);
a record of the engine's hours by speed and load kept in the ECU — no
RAM cell there can be shown free (`ecu/README.md`, *The design*), and
D2 carries more; anything that takes an emissions monitor out.

---

## A. Cylinder 3's cause, read with the intake on

*The owner*, 18/12/2026 evening: **not now** — these do not draw him for
the moment. They stay proposals. What the ECU's frame stands in for of
6r and of the harness checks, and what it does not: `plan.md` Part 2,
*The ECU's own frame, 0x6B0*.

### A1. The crank wheel's teeth, recorded on a sound card

*New 18/12.* It widens 6r (`open.md`, *Kept for later*: the scope on G28
and G40), which was to read the cam's phase alone.

- **What.** G28's signal, through a series resistance of 100 kΩ or more
  (*reasoned*: the tap must not load the signal the engine runs on) and a
  divider, into one channel of a stereo line input; recorded through a
  whole warm stop beside a capture. A new `tools/toothscan.py` times every
  tooth.
- **Why a sound card.** The LHT00SU1 under sigrok stops after about 0.19 s
  with its analog channel and 0.48 s with logic alone (*measured* at the
  desk, `tools/injscope.py`). At a warm idle the teeth come at about 800 a
  second (*general*: Motronic's 60 − 2 wheel; *not checked* on this car) —
  inside any sound card's band, and it records for an hour.
- **What it reads.** Some 58 speeds a revolution where the bus gives two.
  The slowing over the last degrees before a cylinder's top dead centre is
  its compression, what it has trapped; the gain after it is its burn. 3's
  compression falls in 1's expansion and 2's in 4's (the firing order 1, 3,
  4, 2), and close to top dead centre the compressing cylinder is nearly
  the only torque (*general*). **2 and 3 share a half of the wheel**
  (`evidence.md`, *The count that does not slip*), so 3 against 2 carries none
  of the wheel's own error.
- **What it settles.** H1's first form — a valve late onto its seat, the
  charge lost in the compression — against a charge that is all there at
  the spark and burns badly. Today that is *reasoned, not measured*
  (`evidence.md`, *How the ranking came about*, B1). **3 short in its compression by about its
  deficit, more in a swell**: charge lost, a valve or the rings.
  **Compression like 2's and the burn short**: dilution, deposit or fuel
  (H1's dilution form, H13, H4), which A2 and A3 part further. (21/12:
  fuel short at 3 is against by the front probe read by cylinder —
  `evidence.md` S1, *The mixture by cylinder, from the front probe*.)
- **Set on the capture by engine speed itself** — both record the same
  crank (*reasoned*); the camshaft's mark names the cylinders from the
  capture, so G40 is not needed and the second channel is free for A2.
- **Cost**: a USB sound card with a stereo line input and a few resistors,
  about 300–500 Kč; an evening for the tool; one session.
- **Which valve it does not say alone**: an inlet and an exhaust valve
  that leak both shorten the compression. A2, on the second channel of
  the same recording, is what parts them.
- **3 on its floor needs no write any more** (22/12): a SET over CAN
  gives the factory's split at the idle and switches the trim off (`100`,
  `113`: 3 at −8 %) — without its swell, which has not come since.
- ***Not checked***: G28's amplitude at idle and the threshold that reads
  it; where its wire is reached.

### A2. The manifold's pulses, on the second channel (was 0b)

*The review of 10/12, with the recording new 18/12.* The gauge is too slow
for one cylinder at 6.5 cycles a second; a pressure sender is not.

- **What.** A manifold-pressure sender from a breaker's yard (three pins:
  5 V from a power bank, earth, signal) or a piezo disc on a hose stub, on
  the tee where the vacuum gauge goes; its signal through a capacitor of
  about 10 µF and a divider into **the second channel of A1's recording**.
  The capture names every stroke; a new `tools/pulsescan.py` folds the
  signal by cylinder, on 3's floor and in a swell.
- **How it is read** (*general*, the pressure-pulse method of Pico's and
  Thompson's guides, `evidence.md`, *What the forums say*; *reasoned* for this
  car):
  - **3's pull smaller than the other three's, smaller still in a swell**
    — 3 is part-filled from the exhaust side: **the exhaust valve**.
  - **a pulse of pressure into the manifold at 3's compression or burn,
    growing in a swell** — **the inlet valve**.
  - **3's pull like the others' in both states** — the charge goes in and
    is lost or spoilt afterwards: the rings, the deposit, a liquid.
- The same pickup on the dipstick tube reads the rings (a pulse at 3's
  burn), at no further cost. No maker's figure exists for any of it; it is
  read as 3 against 1, 2 and 4 and as floor against swell.
- **Cost**: 200–500 Kč, an evening. **Chance it tells**: about 1 in 2. The
  independent review of 14/12 called it "one of the best ideas in the
  plan"; it is the one reading of 3's valves with nothing taken off.

### A3. The injectors' current at the fuse

*The independent review's proposal (14/12), with the recording new 18/12.*
One clamp round S232's feed carries all four injectors. It was set aside
for the LHT00SU1 alone: at 78 mV a step a 100 mV/A clamp gives one step
for 0.8 A. **Into the sound card the same clamp resolves it** (*reasoned*).
The four pulses of a cycle stand 180° apart and the capture names them:
each pulse's rise (the circuit's resistance), the needle's bump (when it
opens), its length, and a pulse that is missing — **3 against 2, through a
swell, on the factory's fuel**, the ranking's next reading for H4. A clamp
with an output is about 1,500–2,500 Kč; after A1 and A2. **21/12: the
front probe read by cylinder answered it for the floor** (`evidence.md` S1,
*The mixture by cylinder, from the front probe*) — fed alike, 3's gas is
not lean of 2's, so its fuel arrives; what the clamp would still read is
a pulse dropping out in a swell, and no swell has come since `75`.

### A5. The plenum looked into through the throttle (was 0c)

Nothing to buy, 10 minutes: the borescope through the open throttle, the
engine off, straight after a drive with pulls. A pool of oil or condensate
on the plenum's floor that one runner could sip is the one thing outside
the head that could make a sawtooth with the air and the fuel right
(*reasoned*; on 17/11 a brown liquid stood at the backs of inlet valves 2,
3 and 4, `evidence.md` H18). Against it: the lower manifold was washed that day
and the swell came back at once. Chance: low.

### A6. The coolant's CO₂ (was 0d)

500–900 Kč the kit, 15 minutes. H20, coolant into 3, was settled as very unlikely
27/12 (`engine-health/refuted.md` C44) and has never had it (C13): worth it only if the level falls or the
leak-down bubbles at the tank. A
clear test does not clear a small weep. Put back while the level holds
(the independent review, agreed).

### A8. The idle without the ribbed belt

*New 24/12; its first half, the tensioner's arm filmed while the loads are switched, went
into the plan the same day (*the owner*; `engine-health/plan.md`, *The ribbed belt's
tensioner, filmed*).* Not cylinder 3's, but read with the intake on and for nothing.
**The radiator fan coming on takes 13.7 ± 0.5 points off `IdleHealth` within two
seconds, all four cylinders alike, and going off gives them back within half a
second** (170 switchings; a second reader's 187 say the same; timed anew 25/12, *this
said within a second and as fast*). What in the load does it is *not known*: **by a
fresh reading of 25/12 a torque that is no burn's and goes with the alternator's
load, by elimination and not by proof**; the first suspect is the ribbed belt's
drive, loose while the alternator is lightly loaded (*reasoned*, and *modelled*; for
and against it: `engine-health/evidence.md` S1, *The electrical load*). The belt and the alternator are of 8/12, its tensioner is not, and
whether the alternator's pulley has a freewheel is not recorded. The same step was
there on the old belt and the old alternator: **if it is the drive, neither of those
two was it.**

- **The steering held near its stop**: a load on that belt which is no electrical one.
  It takes a captured warm stop and nothing else: neutral, the parking brake on, the
  lights, the blower and the A/C off; the wheel turned almost to its stop and held there
  **for ten seconds, no longer** (*general*: carmakers warn against holding a hydraulic
  steering at its stop), then let go; five times, a minute apart. `tools/loadstep.py
  CAPTURE --cycles` lists the holds among its steps, `--on` reads them.
  - *The scatter at about 0.85 or under, as with the fan*: a load as such does it, on
    the belt or on the engine; the electrics are out of it, and the belt off tells the
    two apart.
  - *About 1*: not the torque the engine is asked for, but something of the
    alternator's own: its rotor on its stretch of the belt, its pulley, its regulator.
  - *Between, 0.90 to 0.95*: nothing said. Five holds read are good to ± 0.04 (rehearsed
    on ten seconds each of the fan's own runs). **One the radiator fan runs into is not
    read**: made blindly, 37 in a hundred (rehearsed on five warm stops), three of five
    left as a rule. So each is begun when the fan has just gone off, or eight are made.
  - **Read again 25/12**: the charge is out already (`engine-health/evidence.md` S1), so it
    settles little that is still open — a calm would speak for the belt's tension, no
    calm for nothing new. Free, and last in worth.
- **The idle with that belt off**, captured, **three minutes and not one, the first
  of them after the restart left out** (25/12; *this said a minute*), the lights and
  the blower off. **Only "calm" is decisive**: the scatter at about what it is with
  the fan on (0.86 of the everyday, up to a tenth more for the inertia that is
  gone), the front probe answering a stroke as it does with the fan on, the steps
  paid back as they are then — it is then the belt's drive, or the alternator's own
  output. **"Rough" is not** (*this said no change clears the drive*): the engine's
  load falls by a quarter to a third without the belt, and a burn at so little charge
  may be rougher by itself. So it is right as the last test, not the first. The
  battery alone feeds the car then and the steering is without its pump; the water
  pump is the timing belt's (*general*, to be made sure of first). Which session it
  would ride on is his.
- **A thought beside it, not checked for this car: the alternator's small plug off**
  — no field — for three minutes, captured, through one run of the radiator fan. *If
  the rotor is thrown about by the crank*: the roughest idle of all, nothing pulling
  on the rotor, and the fan then changes nothing. *If the alternator's output swings*
  (its regulator): calm as with the fan on, and the fan changes nothing. *If something
  electrical acts on the burn*: the fan still calms. It is the one that would part
  those three should the film show nothing; a "rough" it shares with the charge's
  reading, which is out. **Not checked**: that this alternator stays without field
  with its plug off, and what the ECU and the cluster file then. Not a step, and not
  to be tried before that is known.
- **The alternator's pulley felt by hand while the belt is off**: one with a
  freewheel turns one way only.
- **What it would give**: with the loads on at all times the display would stand
  over 50 for 2.6 % of the warm time and not 26, over 60 for 0.8 and not 4
  (*modelled*, the recordings run again). **On release 13 the load takes more of
  what is left than on any image before it** (27/12 night, `140`–`142`, 45 runs of the
  fan): `IdleHealth` 23.6 → 15.4 and **the ECU's misfires 1.04 → 0.22 a minute of warm
  idle**, four fifths of them, at every supply, intake air and time stood
  (`engine-health/evidence.md` S3, *What is left at the idle on release 13*). So this is
  the one test left that bears on S3's count itself, and a cure of it would still
  leave some five counts in a stop of the protocol, not none. **Worth it if the film
  names the drive or leaves it open.**
- **A cure is read with `tools/loadstep.py`** on a captured warm stop of ten minutes
  and more, **the same loads on as before it**: the fan's step gone (the ratio 1, now
  0.83) *and* the scatter with the fan off come down to what it is with it on, 2.0 to
  2.4 rpm for 2.5 to 2.9. Another large load left on takes the step away as well and
  reads the same.

*Which of the three, and when, is his to decide.*

---

## B. The session with the upper intake off, and the repairs beyond it

*From the review of 10/12; unchanged 18/12.* **Stage 1 and the soak in the
spring remain the best return for cylinder 3 itself**; A1 and A2, read
before it, say which valve to look at first. **The soak is `plan.md` Step
3**, repair A (*the owner*, 10/12 evening, with no reading before it); the
readings below are what the same session could add, his to decide.

### Stage 1 — one session with the upper intake off, at home

About 1,500–3,000 Kč (a leak-down tester 900–1,800 Kč if none can be
borrowed, a small compressor with it; the upper intake's gasket), half a
day. It is the only way to the plugs, and through the plug holes to
everything that names the cause. In order:

1. **The drive and the stop first**: a drive with pulls, then a warm stop
   with the MFD in until 3 is **in a swell**; the engine switched off there
   (*agreed with the owner*, 12/11). Whether the swell outlasts the time
   the intake takes to come off is *not known*, so the intake comes off at
   once and cylinder 3 is read first.
2. **The plugs out in firing order, photographed** on their firing ends
   (8v): 3 beside the others — oily (H18), washed clean (H20, `engine-health/refuted.md` C44), sooted (a
   diluted or rich burn), or like the rest.
3. **The leak-down, 3 first and twice** (two turns apart), then 1, 2, 4:
   the loss in per cent and **where it hisses**. **At the lowest pressure
   the tester holds first** (*reasoned*, 14/12 night): a valve late onto
   its seat is pressed shut by several bar and would read tight.
4. **The borescope in 3 with each valve open** — the crank turned by hand
   until the inlet, then the exhaust valve stands off its seat: the seat's
   face and the valve's, which no frame of 19–20/10 shows for 3; then
   cylinder 2's the same way, for a sound one beside it.
5. **The soak** (`plan.md` Step 3), one cylinder at a time, 3 and 4 first.
6. **The leak-down on 3 again**, after the soak.

| the leak-down on 3 | reading | next, by return |
|---|---|---|
| hisses at the **throttle** | the inlet valve of 3 | the port soak and the reading after; if it stays, Stage 2 |
| hisses at the **tailpipe** | the exhaust valve of 3 | the chamber soak and the reading after; if it stays, Stage 2, or S1 closed as *acceptable, cause known* (*the owner*, 4/11: no head off) |
| hisses at the **oil filler**, more than 1, 2, 4 | 3's rings (H13's ring form) | the ring soak, and the EPR flush that rides with Step 3 |
| **bubbles** at the tank | the gasket or the head (H20, reopened by it; `engine-health/refuted.md` C44) | cause known; the owner's decision |
| **3 like the others** | the fault shows only running and hot, or it is the deposit's burn (H13) | the soak's capture decides; then a running pressure trace in 3 (*Further off*) |

### Stage 2 — only if Stage 1 names a valve and the soak does not hold

**The camshaft out, the head on** — about 1,500–4,000 Kč in parts and a
day (*general*): with the cam and the tappets out and the cylinder held on
air, **3's tappets renewed**, **its stem seals renewed**, the valve let
down a few millimetres onto the piston to **clean the stem and feel the
guide's play**, and turned and tapped on its seat to break a deposit
there. It reaches everything of H1's but a burnt or worn seat face, which
needs the head off.

### The repairs beyond it, with no reading first

*The owner's question* (10/12): the cheapest repairs aimed at 3's valves
if the readings are left out. **The chance each mends 3 is the review's
estimate**, read off its odds (*The review of 10/12*).

| | repair | parts and tools | time | reaches | chance it mends 3 |
|---|---|---|---|---|---|
| A | the soak, chamber and port (`plan.md` Step 3) | 500–1,000 Kč | half a day a cylinder | deposit on a seat or in the chamber | about 30–40 % |
| B | **the camshaft out, the head on** (Stage 2): all eight tappets, 3's (or all) stem seals, the stem cleaned, the guide's play felt | 2,000–4,500 Kč | a day to a weekend | a tappet, a stem dragging, oil down a stem | about 15–20 % more than A |
| C | **the head off**: all eight seats lapped or recut, the stem seals, the guides checked, the chambers and crowns cleaned | 6,000–10,000 Kč at home; 15,000–25,000 Kč at a garage | two weekends | every form of H1, a burnt seat face included, H13, H18, a head gasket (H20) | about 70–75 % |

- **B takes the timing belt off the camshaft's wheel** (*general*) — the
  belt renewed on 8/12 can go back on if it is marked first.
- **A and B together cost about half of C** and cover about half of the
  odds; **C alone** is the single repair most likely to mend 3, against the
  owner's leaning of 4/11 (no head off) — and less likely to be needed
  since the level states (10/12 evening): what C alone reaches, a burnt or
  worn seat face, is a fixed fault, which 3's half hour level on `58`
  weighs against.
- **Between A and B, a reading at a few hundred crowns**: a compression
  tester's hose with its valve core out, in 3's plug hole on a compressor's
  air — no per cent, but where it hisses says whether B or C can reach it.

### Further off

- **A running pressure trace in cylinder 3** (a WPS500X or a cheap 300-psi
  sender with a plug adapter; 1,500–6,000 Kč; the intake off and on
  twice): 3's valves and its residual gas while it swells — the best
  single reading there is, and the next step only if Stage 1 leaves 3 like
  the others. **A1 reads part of it with nothing taken off.**
- **The secondary ignition, lead 3 against lead 2** on one coil: a foil
  pickup on each lead reads the spark's length, shorter in a diluted or
  lean cylinder — it would say again that 3 burns badly, not why.

---

## C. The engine ECU — its code and its images

**What no image can do**: for a seat, a guide or a ring the software
only moves the margin — the fuel, the spark, the swing, the detection
gate already have. **A higher idle and a richer mean were tried or
settled** (`refuted.md` D9, C39; the mean by another lever is the next image's, `engine-health/plan.md`). And a mask has a price if the cause
is an exhaust valve that does not seat: it stays hot where it leaks
and can burn its seat in time (*general*), whatever the idle feels
like — the spring's session (`plan.md` Step 3, B) is what reads that.

### C75. Room in a pass — the tuning's part out of the passes that need none of it

New 29/12/2026, from release 17's build. **The processor is the budget at its limit**:
release 17's pass stands 0.02 ms under the gate's limit at 6,150 rpm and full throttle
(12.01 of 12.03) and 0.01 ms under it at 4,500 rpm at a light load (11.34 of 11.35),
where release 16 at nought stood 0.12 and 0.28 under. The limit is a margin of the
gate's own, 0.8 ms over the original's pass, and no reset or lost frame has been
traced to a long pass — but nothing more that runs with every pass fits under it.

- **What would give room**, cheapest first: the way into bank 9 for the cylinders'
  bytes left out under the cells' reach by one compare in bank 8 (under 3,000 rpm or
  a load of 110 the bytes are nought already: a flag in the tuning's room says so; 30
  bytes are free in bank 8) — at a light load it is taken in one pass of four for
  nothing; the tuning's CRC over its record every sixteenth pass spread over two; the
  trim's part looked at where the car moves (*What an image costs* in
  `../ecu/README.md` has each part's share).
- **What it is for**: any next thing in the ECU that runs with the pass. Not needed
  for release 17 as it is.
- **First**: `python3 ecu/preflash.py IMAGE ORIG --only "a pass in time" --only
  "speeds"` on a build with the compare, beside release 17's figures — at the desk, no
  drive. The phase of the measurement moves a figure by some 0.05 ms from build to
  build (a routine called in one pass of 8 read 12.00 ms, in one of 16 11.91), so a
  gain under 0.1 ms is not one.

### C76. The cylinders' spark at the edges — what the audit's A028 found in release 17

New 29/12/2026, from the review that came after the write
(`engine-health/audit-responses.md`, A028; `../ecu/README.md`, *Release 17*, *What one
pass of four leaves open*). **For the next image, if he orders one**; three changes of
our own code and three checks of the gate, nothing of a map:
- **the four bytes put to nought in the pass that finds their demand gone** — the load
  under 110 or the engine under 3,000 rpm with a step still standing in them —, so no
  spark is read on a stale step earlier (today up to three reads, some 30 ms after a
  fall from full load);
- **the guard sealed on what stands as well as on what is wanted**: a retard at 6 °CA
  found while any of the four still holds a step earlier trips it;
- **no call into bank 9 at once where it has nothing to do** — the guard fallen
  already, or no step earlier standing in the bytes —, which is what takes a pass with
  a retard held at the guard 1.00 ms over the original's (0.80 allowed);
- **the gate**: both edges of both fades at every moment of the four passes, the read
  at the ignition held to the demand at that load; a retard's pulse in each of the
  stale passes; the pass's time with a retard at the guard, held and as a pulse, on
  each slot.
Bank 8 has 30 bytes left: the first and third want a byte of state kept by bank 9
("a step earlier stands") and a test of it in `step`, some 20 bytes; C75 is the room
if that does not fit. **Until then** the way to have none of it is `ecutune.py --load
0`, the maps without the cylinders' four — at the price of what the four were found
for.

### C77. The learnt idle air's reset value at what this engine wants

*The owner*, 29/12/2026: could the value the idle's air starts from after a write be
nearer what the engine really needs, so that the learning has less far to go and the
speed hangs and swings less until it has; **analysis asked for, nothing ordered**. The
same byte was named on 24/12 beside C45 and left (*Declined, settled or tried*: "a
value nobody learnt"); six writes later it has been learnt six times over.

- **Where it is** (*read*, `../ecu/README.md`, *The learnt idle air*): the start-up
  that finds the kept memory lost loads `#8000` once (`0x0C40E`) and stores it to the
  working word `C4CE` (055.3), to the four kept cells it is copied from — `C4D2` and
  `C4D6` with the A/C off, `C4DA` and `C4DE` with it on — and to `CE9E`, where an idle
  began. **One byte, `0x0C410`, `80` → `78`, moves all six to −2,048 counts, −1.1 g/s:
  four of the ECU's own steps of 512**; the checksum's balance besides. No code, no
  room, nothing in a pass.
- **What the engine wants** (54 judged warm stops on `133` to `154`, six writes):
  the learnt word where it had settled **−1.04 to −1.55 g/s, median −1.30** (33
  stops); the air wanted 20 s into a stop −0.99 to −1.57 between its tenths, median
  −1.31. −1.1 is the least of what it settles at: **one step or none left to learn,
  for four to six**, and the surplus an arrival has to work off 0 to 0.45 g/s for 1.0
  to 1.5.
- **What it would give**: the first stops after a write like every other day's — the
  hang of 50 to 270 rpm and the swing of ± 20 to 27 rpm come of that surplus —; the
  air learnt at the first or second warm stop, so the stand of *After every write*
  down to one idle; a first drive after a write that can be read on its idle from its
  first stop; and on the road, where the regulator stands at nought and the
  positioner gives the learnt word alone, the same air behind a released pedal as on
  any other day.
- **Side effects, looked for**:
  - *The A/C*: with it on the code floors the working word at `8000` in every pass
    (`0x1DB0A`), so a cell begun at `7800` reads `8000` there as today. Nothing
    changes with the A/C on.
  - *Too little air in the place of too much, if the engine's want moves*: after work
    on the throttle body or the intake, or a leak mended, the engine may want nought
    again, and a fresh ECU would then arrive 1.1 g/s short where today it arrives
    right. The regulator adds 150 counts a second and the word learns up a step an
    idle, as it does down. **It is the state the ECU would be in after such a repair
    without any write**, the learnt word kept — no state the car cannot already
    reach; and −1.1 is the cautious end of the range for that reason.
  - *The cold start and loads*: the learnt word is not learnt cold but is used cold,
    every day at −1.0 to −1.55; a stop with the fan or a load on wants −0.5 to −0.8
    and is met by the regulator from −1.3 today. Nothing new.
  - *The battery off* resets the same way: the same gain there.
  - *The limits and the fault*: ± 5,120 counts about `8000`, absolute (`0x716A`,
    `0x716C`; the fault's check `0x1DB8B`): untouched.
  - *What can no longer be told*: 055.3 at exactly nought as the sign of a lost
    memory. `tools/idleair.py`, the live page and **the converter's Learn digit** take
    "the word on its reset value" for "not learnt": the tool takes a value by release
    in an hour; the converter (9.1) would call the air learnt from the first stop
    after a write, right within a step — or a converter for it, which he has not
    wanted for a default. `firstlook.py` and the gate hold the word at rest to
    nought: both by release.
- **Not tried**: nothing run at the desk. First, if it is ordered: the byte in a
  build, `m59loop.py` and the gate's idle beside the image before; then the first
  stops after its write beside release 17's.
- **Where it would go**: one more byte of the next image (C76's, if that is built);
  no image for it alone.

## D. A record of every drive

### D1. A stub in the loom for the USBtin

*New 18/12.* The USBtin goes on the display's connector, so a session has
the display or the capture, never both, and a capture never holds
0x600–0x607 (canfuel's `install.md`; `CLAUDE.md`, *Sessions at the car*).
A short two-wire stub off the CAN pair, ending in a plug for the USBtin,
gives both: the display stays on a captured drive, and the converter's own
frames are in the capture, where they can be held against
`tools/idledips.py` in the car and not only at the desk. A stub on a
500 kbps bus is kept short (*general*); nothing on the board changes — J1
and J2 are in parallel already. *Not checked*: why it was never done.

### D2. A logger that stays in the car

*New 18/12.* A small module that only listens — a microcontroller with a
CAN transceiver, an SD card and Wi-Fi, bought, not a board of this
project's — writing every frame in the USBtin's own format, so every tool
reads it as it reads a capture, and handing the files over from the garage.

- **What it gives**: every drive a capture. 3's swells over hundreds of
  stops in place of nineteen (`evidence.md` S1: nothing measured follows
  them); a slow or a lean full-throttle reopening with no "teď" (S32's); a hot day's pulls with no
  laptop; no photographs of the display (`tools/displaylog.py`).
- **No K-line needed**: 032, the misfires by cylinder and the fault
  memory are on the ECU's own frames (since 19/12; 0x6B4 to 0x6B6 since
  release 10), so
  writing the bus down is enough.
- *Not checked*: where it would sit and what powers it; its start-up time
  against the first frames of a cold start.
- **Candidates, read 22/12 night** (*the makers' pages; none tried*).
  **CSS Electronics' [CANedge2](https://www.csselectronics.com/products/can-bus-data-logger-wifi-canedge2)**
  is the one unit found that does all of it as bought: a mode that
  transmits nothing, every frame to its SD card from about a second
  after power (the maker's figure), the files pushed by itself over the
  garage's Wi-Fi to a server of one's own; about 480 EUR, closed
  firmware, files in MF4 — a small converter to the USBtin's text
  before the tools read them. **MeatPi's
  [WiCAN Pro](https://www.meatpi.com/products/wican-pro)**: about 90 USD,
  open firmware, listen-only, raw frames to its card as candump or ASC
  text — but its plug is an OBD-II one (wired to the CAN pair at D1's
  stub; *not checked*: whether this car's diagnostic socket carries the
  bus at all), by default it wakes on the charging voltage and not on
  the ignition, so the frames before the start are lost unless it is
  fed switched and kept awake, its files are fetched by hand from its
  own page, and its start-up time is not stated. **A Raspberry Pi with
  a CAN board** starts too slowly for a cold start's first frames
  unless it stays powered. *Not checked on any*: what it loses of the
  ECU's burst (F2).

---

## E. The converter

### E6. Figures a car shows today

*New 18/12, the second aim; read again 22/12 night with `mfd15` and
against what is sold.* With code (the memory: E7): **the drive's own
trip set** — distance, mean consumption, time and the fuel burnt
standing since the start, beside the tank's (0x600 and 0x602 count from
the fill alone; 0x609 keeps the drive's idle and knocks, nothing of its fuel):
the first set of every trip computer read, ScanGauge's current trip
beside its tank, UltraGauge's short trip, VW's own two memories
(*general*) — a frame, rows of the TRI and RAM; 0–100 and 80–120 km/h
times (the first perhaps the display's own: the manual names a Performance
Meter, a widget of a page set on Speed, §9.4, none of the seven views known;
*not checked* on firmware 4.112, and it would cost a page); mean speed; a
reminder of the oil-level check every 500 km (`open.md`, *Routine*) off
the odometer; and a watch on tyre pressure from the four wheel speeds
of 0x4A0. **Gone from here, 22/12**: the gear — the display's own
GearCalc since firmware 4.0's file, and off page 8 at his word (mfd15's
`docs/pages.md`); the warning on high revs with cold oil — declined with the
display's lamp, 25/12. Perhaps with no code at all, as rows of the TRI file on the
car's own frames: the A/C and its cut, the brake, lateral acceleration,
the steering angle, the injection time, the idle speed target (canfuel's
`can-decoding.md`, *The bus byte by byte*) — each at the price of a row
and a tile: the file's 63 rows and the eight pages are full (mfd15's
`docs/sensors.md`, *Overview*).

### E7. Program memory freed by what no longer watches anything

*New 18/12, the other way to the larger PIC (closed 21/12).* What is left to give back (the
start's watch and the stroke tracker left with version 3.0): 0x603's diagnostics, about 0.5 KB (*measured* 18/12 night on
canfuel `02e5e1a`, the map's function sizes; the owner still reads them,
18/12 night), and the fast arithmetic of canfuel's `optimisation.md` §4
and §5, 1,230 bytes (a build with plain `/` and `*`: 32,594 → 31,364 on
`02e5e1a`), which changes no figure — the divisors are exact — but costs
time: a division about 1,030 cycles against 300, a multiplication 850
against 140, so the 0x600 gather from about 3 to about 6.5 ms of its
25 ms slot and the worst pass up by about 4 ms (*reasoned*), against a
receive FIFO of 11.7 ms on the bus with the ECU's own frames (canfuel's
`timing.md`). The larger
PIC that would have made it moot is closed (21/12). **`FuelCntRaw` gives none**: it is a row of the TRI reading
0x480 itself, no byte of the firmware (canfuel's `install.md`, its check
of `FuelNow`).

### E8. Sensors on the display's own inputs — no change to the converter

*From canfuel's ideas, 22/11.* The MFD15 has six analog inputs, 0–5 V, ten
bits, and supplies the sensors from pin C6; each idea is a sensor and rows
in the TRI file.

- **A wideband lambda controller with an analog output.** The ECU's frames
  carry its two switching probes and its controller (on the display too),
  not the air-fuel ratio itself, which only this would read (S19). It
  needs a sensor boss in the exhaust.
- **A fuel pressure sender, 0–5 V, on the rail** (H7; 8u would gauge it
  once): live, whether it moves when the idle stumbles.
- **An oil pressure sender, 0–10 bar with a 0.5–4.5 V output, on a tee
  at the oil pressure switch** (*new 22/12 night*): the first figure
  every gauge sold for an older engine shows, and the one this car has
  nowhere — the bus carries the switch's state alone (canfuel's
  `can-decoding.md`, *The bus byte by byte*: 0x320 b0 bit 2, no byte a
  pressure). Hot oil at the idle and at 2,000 rpm on an engine of this
  age with hydraulic tappets, and the manual's own example of a warning
  armed by engine speed (§8.2.2: a second row over its value). **It bears on no open symptom by
  itself** (*reasoned*) — a health figure, read beside S22's tick and
  H1's tappet if either is taken up. *Not checked*: the thread and the
  room at the switch on this engine; VW's figures for the AQY.

Written as worth doing only if those questions were still open after the
timing belt; the belt is done (8/12), S19 is watched, H7 stands low in the
ranking.

### E12. The display off the idle — what the pages cannot say today

*New 22/12, from the whole range read on the frame and the day's two
drives on the display (`engine-health/refuted.md` D21, *The whole range on
the frame*; S3, *Off the idle on the frame*).* Three figures mislead or
are missing once the car moves; each needs program memory (E7).

- **Rough 1–4 while driving carry the crank wheel's pair**: 1 and 4 read
  over nought and 2 and 3 under with the fuel cut, a half to a unit and
  a half, so "4 the roughest, 2 never over nought" is partly the
  wheel's. **With the fuel on it is the other way round and grows as the
  square of the engine speed** (27/12, `engine-health/refuted.md` D21,
  *The roughness by cylinder in a pull is the crank wheel's*): 2 and 3
  some 4 units over nought and 1 and 4 as far under at 5,000 rpm with
  next to no load, 6 at 5,800 — so in a pull the page's four rows say
  nothing of a cylinder. What the wheel cannot make is **1 less 4 and
  3 less 2** — two figures of the converter's from the frame's four
  words; or the four rows held at a standing idle alone. **And whether
  the wheel's correction is learnt above its first band at all is not
  read in the code yet** — a reading, no image.
- **DrvMisf by where it fell**: standing against moving — **half done in the
  converter's 7.0** (23/12): DrvMisf every misfire of the drive, DrvMisfIdle
  those a minute of warm idle. Four counts in
  five are the idle's; the rest fall as the pedal is released, on 1 and
  4, and are no cylinder's failure.
- **The knock outside a pull**: `Knocks` counts them (7 on each drive of
  22/12) with no engine speed, load or cylinder kept — the largest
  retard outside a pull with its cylinder and the engine speed it came
  at, on page 5 beside the pull's. Without it only a capture says.

### E13. The four's status judged stale at once, not within the second

*New 27/12*, the audit's (R6 X01.1, X02.1, X01.2), read in 9.1's source. The converter
drops 0x6B2's four half a second after the last status — but looks at its age **once a
second**, before 0x607 (`decode_cyl_age()`, `main.c`). So with 0x6B2 gone and the other
frames coming, **Learn can say "trims" on a status up to about 0.9 s old**, and the
gestures' own condition (`compute_clear_step()`) can hold on one up to about 1.5 s old.

- **What it does today**: a request sent on a status a second old is still only his
  gesture's, the ECU judges it by itself and numbers it, and refuses what it must; the
  display is a second late once, at a loss of 0x6B2 that no capture has held for more
  than 1.3 s with the engine running. No harm found.
- **What it takes**: the same one call moved to the slot that comes round every 100 ms,
  before the gesture is looked at — no byte more of the full program memory (E7) — and
  a test in canfuel that loses 0x6B2 between 0x607 and Learn.
- **Beside it, a limit to know and not to mend** (X01.2): of 0x6B6's pages the
  converter keeps the last value of each while 0x6B4 comes, with no age of its own by
  page; a page lost alone would be shown old. The pages go round in 0.32 s and none was
  seen lost alone; an age for each costs memory the converter has not.
- **With the next converter made for something else.**

**The gesture that switches the ECU's trim and the four bytes on the
display** (were E10 and E11 here) **are in the car since 22/12/2026**:
canfuel's 6.0, its `frames.md`, *0x6B8 … switched by the brake* and
*CylConfig* — the ignition on, the engine stopped, the brake three times
within seven seconds: a FIX while the ECU trims, a RESTORE while it is
saved off; CylConfig a digit a cylinder, its step from the image's own four (5555 is
those; to 7.2 from B);
Learn's tens 2 while the trim runs (to 7.5 its units 1). **Both stay through a step of the
trim** (was E13 here) since the converter's 6.1, in the car since 23/12/2026
(canfuel's `changelog.md`; `frames.md`, *CylConfig*). The other way to a −1,
statuses missing for over 500 ms, stays: `ecu/README.md`, *A run's four are
known only while 0x6B2 is heard*.

**The idle's spark law on the display and its switch by the parking brake** (was
E15 here) **are built and in the car since 25/12/2026**: canfuel's 9.0, its
`frames.md`, *Learn* and *0x6B8 … the parking brake*, and mfd15's file with it;
checked there by the owner the same day. Learn is four digits, each
1 or 2 — band 1, the idle's air, the trim, the law —, and three pulls, the
ignition on and the engine stopped, turn the law off and back on. **Left out by
decision**: a fifth digit (a fault or readiness is nothing learnt), and the switch
at the standing idle, where the parking brake is used every day.

---

## F. The tools

**Taken into `engine-health/plan.md` 28/12/2026** (*the owner*), under their old
numbers: F2 beside release 16's write (**done**: the loss is the adapter's, and a filter
set in it takes 0x480 from a fifth of its frames to all of them — `engine-health/plan.md`,
*F2. The adapter with a filter set — read*), and F9, F10, F11, F14, F16, F19,
F20, F21 and F23 as a step of their own, **done the same day**. C68, C69 and C71 went there too,
as release 16 — **C69 closed the same day, C72 there in its place; C68 closed at the build, C70 taken with it** (release 16 is built: `engine-health/plan.md`, *Release 16*). **F15 was the plan's step 1 and that step is done** (28/12: the engine in
a pull and the knock as a rate, below); its text stays
here, where `lab/`'s files point at it. **F19 is done** (28/12: `tools/abtest.py`, *The
fan's seconds*), and **F24 behind it** (the same day: a second either rule finds is the
fan's; the six orders' verdicts the same). **F23 and F10 are done** (28/12:
`aftercapture.py` runs `catscan.py`, its figures a series in `changecheck.py`'s rows,
`cat_...`; the ECU's tests in words, `tools/readiness.py`, on the fault page, in
`ecuclear.py`'s listening and in the live page's header). **F9 is done** (28/12:
`tools/enginemap.py`, run by `aftercapture.py`; `changecheck.py`'s `map_...`). **F25 is done** (28/12: what the
engine needs of fuel over the image's, a part of `tools/enginemap.py` — the controller, the
part-load cell and the idle cell as one figure, at the idle and by the air off it, the venting
valve shut and open and the oil's hot minutes apart, every step of either cell where it was
made; two figures a drive in `changecheck.py`, `map_need_idle` and `map_need_part`, and
Adapt1 + Adapt2 in `displaylog.py compare`; the outside air is on no frame of the bus). **F20 is done**
(28/12: `tools/trimtrend.py`, `engine-health/trim-trend.csv` and `.svg`). **F16 is done**
(28/12, written anew from its text, the laptop's scratch script not brought: a message on
`tools/livepage.py`'s page counts by itself — `{stop 25}`, `{left 5}`, `{pulls 8}` in its
text —, and during an order `abtest.py`'s own reading stands under the blocks in the
spark's and the consumption's place; **not yet seen at the car**). **F21 is done**
(28/12: `ecu/m59shift.py`, the gate's upshift at a hundred moments of a second with the
desk's meter and model brought together, `ecu/README.md`, *An upshift at every moment* —
no image changes it, the original as often; what takes the model's load is the air mass
meter's own diagnosis, for 2.3 s, and the car has not done it in 12.6 hours of frames),
and left **F26** behind it, **done the same day**: the gate's upshift at the hundred
moments, the altitude factor at reset and learnt (`preflash.py`'s format 10, `ecu/README.md`,
*The gate before a write*). **F11 is done** (28/12: `ecu/m59replay.py`, a stretch of a
`-tel9` capture put on the board every 10 ms and the desk's own frames beside the car's,
`ecu/README.md`, *The ECU at the desk driven by a recording* — on `146` with release 15
the load to 0.3 and the cap to the count at part load, the spark to 1.6°, the lambda
controller to 1.4 %; the car's own lift not caught by the meter's diagnosis at any of 23
moments), and left **F27**, **done the same day**: the controller carried lean through a lift is the desk's too, at some
moments of the ECU's slow loop and not at most — `m59replay.py --slow N` runs a lift at N of them, and release 16's
C71 B is held to `146`'s own before the gate (`ecu/README.md`, *Who closes the loop, and when*). **F14 is done as far as
the recordings carry it warm and standing** (28/12: `tools/twinbeyond.py`,
`ecu/README.md`, *The engine past the warm idle* — the engine through a dab at the pedal
to 2,000 rpm, 104 → 56 rpm on a drive held out, three releases' programs back to their
idle 12 rpm over the car's lowest, −49 to +72), and what it left, the start and the cold (F28), is
closed by the owner the same day (*Declined, settled or tried*).

### F15. A learnt engine beside the fitted one — neural networks on the recordings

*New 25/12 (the owner: machine learning, or a small language model of his own, tried
on the simulator — for the learning of it more than for what it gives; the whole
drive, not the idle alone).* The idle's twin stays what it is: some forty figures of
mechanics fitted by regression, good to 5–10 % of the grade (`ecu/README.md`, *An
engine on its crank*). This is a second engine for the same ECU, learnt and not
reasoned, **set against the twin and against the car**.

**Its first three steps are done** (25/12, the owner's word the same day; `lab/README.md`):
the recordings as tables, a row a pass of the ECU; a network written by hand in
`numpy` — the air by the plate, the engine speed and the intake air on 41 weights,
2.3 % off on four captures it never saw where a map of 105 cells is 4.1 % off and a
quadratic regression 12 %; and **an engine with a memory** (a GRU of 32, 4,578 weights,
taught by PyTorch and run by `numpy`) that gives the air and the engine's own speed pass
after pass, judged let go for 30 s on those four captures: a calm idle held to 0.9 %,
the speed through a blip or an arrival 3.8 % off in the first second with its worst
tenth at 12 %, where "nothing changes" has 5.4 and 31. **And it learnt the regulator,
not the engine: asked for an earlier spark that nothing answers, it has the speed
fall**, by the ECU's own stabiliser read backwards.

**The fourth is done as far as a standstill** (26/12, on the owner's word of 25/12: the
first of its three ways; `lab/README.md`, *Step 4*): the crank's law written with the twin's
figures and a network of 42 weights for what the twin has not — the engine's losses
off the idle and cold, the work a mg gives there — **bounded to outside the twin's own
range, because left free it learnt the regulator again**. An earlier spark that nothing
answers now raises the speed, by the twin's own figures at the idle. On `134`'s five
standing touches of the accelerator, which no capture learnt from holds, the peak is
3 % off let go on the recording (step 3's cell 37 %). **Under release 12's own program
with only the foot given to it** (`lab/desk.py`) the fall is caught where the car's
is, and the peak is 3 % off with the mixture's part of the work taken as right and
14 % with the twin's law of it.

**The idle's burn by its conditions is done** (26/12, the owner's task of the day: a
calmer idle looked for by simulation; `lab/README.md`, *Step 5*): every warm standing half
turn of `120` to `138` as a row, 353,000 of them in 23 stops, and a network for how much
a half turn like this one scatters. **Given a day's conditions it learnt the days and
foretold a capture it had not seen worse than no network; asked only what moves inside
five minutes of a stop it is right on 13 to 16 of 17 captures left out** — and what it
knows is the mixture: 0.3 % richer for −9 ± 1 % of the weak strokes (on release 13's three
stops, recorded after its weights, no more than a line in the controller alone: *The
score*, below). The twin took it
at every burn (`idletwin.run()`'s `luck`) and a rule for the front probe's threshold;
what the search found is the loop's jump at 8 and the probe's threshold (C51 and C56 then; `engine-health/plan.md`, *Release 13*, 8 and 9, since that evening). The tank's venting does nothing to the
burn, a cylinder's own fuel cannot be read off the trim's own steps, and of the
injection's end the network cannot say what `abtest.py` can.

**The engine in gear, weighed by the car itself, is done as far as the road allows**
(26/12, the owner: why 69 s, go on with more, and the drive next; `lab/README.md`, *Step
6*): 6,365 s in gear with the clutch closed, the engine's torque off the car's own
acceleration. **At full throttle, 313 s no step was taught on, step 4's law is 143 Nm
where the road has 146** (the ECU's own figure 161, the twin's law 232). **Under full
throttle the road cannot check an engine**: at a held speed the driver gives more
uphill, and no frame carries the slope. Nor can a degree of spark be weighed: not off
the spark as it happens to stand, and not by alternation either (half a newton metre
against 0.1 m/s² of road). What follows is what is left.

**The engine in a pull and the knock as a rate are done** (28/12, *the owner*: the
network off the idle, so that C69 can be asked of it — and C69 widened by him the same
day to the knock control's retard by cylinder; `lab/README.md`, *Step 7*; `lab/pulls.py`,
`pull.py`, `knock.py`): every capture from `90` as rows of half a second in gear, 2,635 s
of pulls at full throttle. **The torque learnt on the road** (25 weights, the engine
speed and the intake air) is no better than step 4's written law or a curve between
nine points — the captures part by 4 to 9 Nm, the road's slope — but for the top, where
the law and the ECU's own figure miss a fall of 33 Nm inside one pull by 11 to 15; a
pull let go on it gains the car's speed within 8 % in 4 s on drives it never saw. **The
knock as a rate** (a line of seven numbers on 35 knocks, its doubt by the captures drawn
anew): cylinder 2 first, 3 one to two degrees of spark behind, 1 three to six, 4 never;
a degree × 1.5; 10 °C of intake air what 2° of spark are. **Held to `136` to `146` by
rules written first** (`lab/held-drive.json`): it counts right, by cylinder too, and
its conditions foretell a new drive no better than one rate a cylinder — a drive moves
the limit by three degrees, the charge among what does (read after the score). **The
fuel is not in the recordings**: one step, +3.1 % on 1 and 2, that left 2's knocks
where they were within a factor of two and its knock sensor's level 1.8 ± 2.6 % lower.
**He closed C69 on it — the fuel is not changed — and took a spark of each cylinder's
own into release 16** (C72: `engine-health/plan.md`, *Release 16*).

**Held to captures none of them saw, by rules written first** (27/12, the independent
audit's A019; `lab/README.md`, *Held to captures they never saw*; `lab/held.py`): the four
captures of the scores above were held out of every teaching and are what every choice
was made in view of, and capture by capture the lively figure is one drive's — the cell
5.8 % off on `134` where "nothing changes" has 35, and 23 % off on `132` where it has 15.
The weights are frozen by their digests, and `136`–`138` and `140`–`142`, recorded after
them, are scored beside the same rivals on the same passes by rules set down before the
score was read; a map given the intake air as well takes the air network's lead at the
idle from 3.9 against 2.3 % to 2.5 against 2.3. **A model taught again wants new captures
of its own**: the day steps 2 to 4 learn from `136` on, those are spent as a test.

**The score** (27/12, `lab/held.json`; `lab/README.md`, *The score*): **what held** — the
air's 41 weights, 2.2 % with every capture one voice, as good as a map of the same inputs
read between its points and no better (2.4 %; the rule was passed against a map of cells,
the fairer rival thought of after), and no gain from 353 weights; the cell in the first
five seconds of a lively pass (2.9 % for the 5.1 of "nothing changes", 6.4 for 29); the
hybrid at the peak of a touch it was not chosen on (2.9 % on `140`'s five; the untaught
law 3.6, the cell 32). **What did not** — the burn's network on release 13's three stops
(−0.09, +0.01, +0.01 thousandths of a nat a half turn where the left-out captures had
+0.35, +0.25, +0.26; a line of three numbers in the controller has more on all three):
`calm.py`'s rows that lean on it choose no setting, and are the line's from 28/12 (below); the cell at release 13's hot calm idle (6.2 and 8.3 % off for the 0.8 of
"nothing changes"; the written law 2.5 and 3.1); and step 3's 11 % in the lively passes
after five seconds, which one capture alone can speak for. **So, before a larger network
of the engine**: what it has to beat is written first, on these passes — the cell in the
first five seconds, the hybrid at a touch's peak, the law at a calm idle — and it is
scored on captures after its own weights (`lab/README.md`, *The next round*).

**The next round, and the closed loop on `140`** (28/12, `lab/held-next.json`;
`lab/README.md`, *The next round, scored*): the same weights on `143`–`146`, releases 14
and 15, by the rules the first score left. **The air does not hold against the fairer
rival** — a map of the same inputs read between its points has 2.1 % at the idle for the
network's 2.4, and is the lower on every capture. **The cell holds where it held, and is
found out where the stop is calm and long**: at a calm idle it gains from 5 to 30 s on
three captures of four (0.65 % for 0.78), and on `143`, wholly inside the intake air it
learnt, it is 21 % off for the 3.0 of "nothing changes" — S3, written for that, does not
hold. **The hybrid at a touch's peak holds** (ten touches, 2.6 %; the law alone 4.0, the
cell 30). **The burn's network is no better than the line again** (the weak strokes
+0.13 ± 0.05 thousandths of a nat a half turn, the line +0.12): by the rule written
before, `calm.py` asks the line from now on — its thirteen rows change by a seventh and
none changes its reading. **`140`'s five touches under release 13's own program**
(`desk.py touch IMAGE 140`, the owner's image at the desk): the peak 8.1 % off with the
burn learnt, 10.6 % with the twin's own engine, the lowest speed after 18 rpm under and
17 over the car's — the program catches the fall as the car did; the peak is a tenth
off on touches nothing was chosen on, where `134`'s had 3.4 %. **What the round after
is**: the same rules on the captures after `146`, until three have a voice in the lively
cells.

**What there is to learn from** (*measured*, `test/fixtures/summary.json`): 25.9
million frames of 0x280 in 135 captures, some 76 hours at `135`'s 94 caught a second;
with the ECU's first frame 28 captures and 3.7 million (11 h); with 0x6B4 to 0x6B6 —
the air, the plate, the spark, the front probe and the lambda controller every 10 ms —
19 captures and 1.6 million (4.8 h). One car, some twenty images, one winter.

**What a cloud session can run** (*measured* 25/12: four processors, 16 GB, no
graphics card; PyTorch's processor build installs, 223 MB; `numpy` is there). Training,
samples a second: a million for a small plain network (8-64-64-3), 335,000 for one
with a memory (a GRU of 64 over two seconds at 100 Hz) — every capture with the ECU's
frames in some ten seconds a pass —, 22,600 tokens for a transformer of 1.1 million
parameters (four layers, a context of 256), 5,600 for one of 5.4 million. No large
model and none fine-tuned: a small one from nothing, in runs of minutes to an hour in
the background.

**Where it goes**: the ECU's part stays the image's own program (`m59ecu.py`); the
network stands where `m59loop.py`'s engine does — given what the ECU orders (the
spark, the fuel) and what the driver and the road force (the plate, the speed in a
gear), it gives back what the sensors would (the air, the front probe, the crank's
acceleration). With F11's recording as the driver and the road that is a whole drive
at the desk, scored on what the car itself sent on drives the network never saw:
F11 and F14 by another way.

**The steps left, each of use by itself**:

4. *In the simulator, the rest of it* — the learnt engine stands under the image's
   program at a standstill, warm, with the mixture's part of the work taken as right.
   What a drive still wants, each of use by itself (*reasoned*):
   - *the mixture off the idle, and with it the front probe*: the first thing the
     program found — as the plate opens it injects for the air the meter reads, and on
     the twin's manifold of 11 litres ("twice what one can hold", `m59loop.py`) the
     cylinders have a third less for a quarter of a second; the twin's law of the work
     by the mixture, the idle's, gives no burn at lambda 0.6 to 0.7. The manifold's own
     volume shows in how fast the speed follows the meter in a touch, and **the front
     probe comes in here and not before**: on a recording the lambda controller gives
     its side away at 86 to 88 % of the passes, and only a loop closed on the model
     asks it for the mixture;
   - *a gear and a road* (F11, F14 by another way): the clutch as a torque the bus
     does not report — this car's has no switch on it — the road's load by the speed
     and the gear, and a recorded drive played to the program by its foot alone, the
     load, the spark, the lambda controller and 0x480's fuel beside the car's. The
     program takes some four seconds of the machine for one of the car's: `135`'s 44
     minutes in four pieces, about three quarters of an hour;
   - *the other two ways, as rivals and as the exam*: the network taught first on
     `m59loop.py`'s engine run on sparks and plates that nothing answers; and the car's
     own experiments — two of the idle's settings set against each other in one stop
     (`135`, and the drive of `136` to `138` since) are one engine under two rules, a change the
     speed did not ask for: what the model says of each against what `abtest.py` read;
   - *more to learn from*: the engine's own speed is over 1,200 rpm for 69 s of the
     2.5 hours learnt from and no capture among them holds a standing touch of the
     accelerator. Every write's stand has five (`plan.md`, *After every write*), and two
     minutes of touches and slow sweeps to 3,000 rpm are on `154` (158 to 365 s; not yet
     asked of the kept engine); `136` to `138` are half turns' tables
     (the idle's burn) and the two engines are not yet taught on them;
   - *the desk's engine cold*, and *the scatter of one burn and the next off the idle*
     (the twin's is the idle's);
   - *the road's slope* (26/12): what would make the car a scale under full throttle
     as well — **done from a phone's barometer and GPS** (28–29/12, `lab/slope.py`: the
     pulls 16.4 Nm apart on a level road, 6.6 with the slope and the wind); the
     coast-downs that give the road's own drag stay in the plan (`engine-health/plan.md`,
     *2. The coast-downs*), and `pull.py` taught on rows with the slope in them waits for
     captures of its own;
   - *the knock's rate, the next round* (28/12; the model itself is done, above):
     release 16's pulls are in (`148`–`154`: one cylinder's spark moved alone for the
     first time, 766 s, 31 knocks for 13.2 foretold — 1 and 4 knock far earlier than the
     line has them; `engine-health/refuted.md` D21). To do: score them by the rules
     already written (`lab/README.md`, *Step 7*), then the line's gaps between the
     cylinders taught anew on them and frozen; seconds over 6,000 rpm are still wanting,
     of which every capture together holds a minute.
5. *A small language model* — **done** (28/12, `lab/lm.py`; `lab/README.md`, *A small
   language model*): a transformer that foretells the next token, on this repository's
   own text (1.90 bits a character on the files left out, for 1.99 by counting five
   characters back) and on the warm idle, a half turn of the crank a token. It gives a distribution and
   draws from it, which a network trained on the mean error does not. **It foretells the
   next half turn better than anything counted or a line does** (0.11 nats a half turn
   over the nearest, on all of `144`–`146`), **and left to idle it idles rough, but not as
   the stop it was shown**: `IdleHealth` 26 to 27 whichever stop it goes on from, the mean
   of the stops it was taught, for the car's 21 to 25. By the rules written first neither
   the grade nor the falls are the car's. The blind score is the captures' after `146`.

**What it would not give** (*reasoned*): an answer on a rule never run that is better
than the twin's — a network knows what it was shown, and the twin's 5–10 % at the warm
idle stand beside 4 % between two drives on one image. **What it could**: the engine
off the idle without each mechanism reasoned (the arrivals, the starts, the cold), the
tail of the falls, which the twin has a quarter off, and a second opinion wherever
the two part on a drive left out.

**Where it lives**: `lab/`, `numpy` and PyTorch its alone; the tables and the
training outside the repository; only code, small weights and scores committed.
*Reasoned*: a day or two for what is left of 4 — the mixture off the idle by the front
probe, a gear and a road under it, a recorded drive played to the program — and a teaching
that takes `136`–`138` in, which wants new captures for its blind score. Nothing waits for it; what it asks of the car is in the plan.

### F29. The ECU's count of its flash writes — the build on the laptop

Ordered by the owner 29/12/2026 and **made the same night as far as the cloud
reaches**: the patch for `ecuflash` that logs the answers to `1A 95`, `1A 9B` and
`1A 9C`, built and its tests run, and `flash_m59.py` reading the counts at every
write and at a `probe` (`../ecu/README.md`, *The count of writes*). **What is left is
the laptop's**: the patched `ecuflash` built there beside the one in use, shown by
`check` and a `probe`, and `flash_m59.py`'s default moved to it — on the owner's word.
Until then every write says that the tool logged no answer, and a `probe` reads the
count with the build in use.

## G. A new board — closed 18/12/2026

**No revision B** (*the owner*, 18/12/2026, with the review): the board
stays as it was made, and kicad's `revision-b.md` is closed into this
section. The larger PIC (was E1, closed 21/12) was no board change. What a new board would carry **if one
is ever made for another reason**, by what it would give:

1. **The crank and cam sensors (G28, G40) read directly** (*from canfuel's
   ideas*): every tooth timed and the cam naming the cylinders, where
   0x605 has one speed per 180°. An input for an inductive sensor and one
   for a Hall sensor, a capture timer, and a tap that cannot load the
   signal the engine runs on. **Only after A1** has shown what such an
   input must take and whether the reading is worth having on every drive.
2. **A K-line transceiver** — little left for it: the ECU's frames carry
   what it was wanted for.
3. **A header for the USBtin** (D1).
4. **The transceiver's STBY on a pin** and **the hold-up supply, B1**: a
   Schottky in the 5 V feed, a bulk capacitor behind it and a sense line
   from the display's side to a spare pin, so that the trip's accumulators
   are written at the moment the ignition goes off. Today up to
   `PERSIST_INTERVAL_MS` of them is lost at every shutdown, about 0.17 %
   on `FuelAvg` and invisible on the display (canfuel's `src/persist.h`).
   Sized in the closed file from the datasheets: 16 mA at most (the PIC 6
   mA, DS39977C Table 31-5; the MCP2562 recessive 10 mA, DS20005167C) over
   96 ms (twelve bytes at D122's typical 4 ms, doubled) and 1.7 V down to
   the brown-out's 3.0 V — about 1000 µF, or 470 µF with the transceiver
   put to standby first. **Before any of it, how fast the MFD15's 5 V
   falls at ignition-off is measured**; and the inrush is set against the
   harness's 200 mA fuse. A completeness fix, not a fault fix.

---

## Declined, settled or tried — not to be proposed again

**Declined on release 16's drives, 29/12/2026, by the condition written for it**:

- **The lambda loop barred through a lift by the calibration** (was C73, of F27's
  reading): the load under which a released pedal bars the loop (`0x71F7`, 22) raised to
  255 — at the desk the loop then closed at none of sixteen moments of `146`'s felt
  lift. Weighed against the controller's hold (C71 B) at release 16's build and not
  taken: the hold acts with the plate wide open from 4,200 rpm and nowhere else, this
  byte on every released pedal above 1,160 rpm at any load — S12's ground, a roll in
  gear with the A/C on —, where the mixture with the loop open was not read. **What was
  to bring it back was a reopening still LEAN on release 16's drives: none in 41**
  (`147`–`154`). One found later (`tipinscan.py`), above 4,200 rpm or under it, would.
  `../ecu/README.md`, *Who closes the loop, and when*.

**Closed by the owner, 28/12/2026**:

- **The trim waiting out an arrival** (was C68: the first window after the car comes to
  a stand thrown away, or its step held to one; taken for release 16 and closed by him
  at its build: "if it brought nothing at the desk, close it"). **Replayed on every
  stand of 40 s and more of releases 13 to 15** (`140`, `144`, `146`; eight stands, the
  first window moved the four in six; six judged on the rest the trim then reached,
  240 s and more, no order): the steps the four stand off that rest after the first
  window, summed over the four, a stand's mean — **4.34 as driven, 5.62 with the step
  held to one, 6.79 with the window thrown away**. In none of the six was the first
  step the wrong way on balance; the swing on `146` at 3,184 s was the second and third
  windows', which neither form touches, and `144`'s three steps the wrong way at the
  drive's end are the one stand in eight they would have helped. A short stop keeps
  what the first window gives it.
- **The twin's engine at a start and in the cold** (was F28, what F14 left): the
  friction, the burn and the fuel's film fitted by the coolant, and a start and a cold
  stand run by an image's program on them. A day's work of use only when a change of
  the cold idle is taken up, and none is; the film and the friction move together in
  the cold, so none of its figures would be a reading. `tools/twinbeyond.py` stays
  warm and standing.
- **Fuel for two cylinders at full throttle, the spark given back for it** (was C69, his
  idea of 27/12 night; taken into release 16 on 28/12 and closed the same day, once
  the pulls had been asked as a model): **the fuel at full throttle is not changed.**
  The one step of it on file (+3.1 % on 1 and 2, release 9) left cylinder 2's knocks
  where they were within a factor of two (× 0.85, 0.44 to 1.67) and its knock
  sensor's level 1.8 ± 2.6 % lower; the cell's whole reach over CAN, 5.5 %, is one to
  two steps of spark on its cylinder at the kindest reading, where cylinder 1 has
  four to fifteen in hand and 4 has never knocked; the roughness that began it is the
  crank wheel's. A measurement of it over CAN on cylinder 2 alone was offered and not
  taken. What the question became — the four brought to their limit together — is
  the spark's: C72, in release 16 (`engine-health/plan.md`).
  `engine-health/refuted.md` D21, *The roughness by cylinder in a pull is the crank
  wheel's*, *The knock as a rate, by cylinder*; `../lab/README.md`, *Step 7*.
- **The conditions at each counted misfire, kept by the ECU** (was C65, new 27/12): four
  to seven records of eight bytes in the kept RAM, read by the next capture. On a
  captured drive it gives nothing the capture has not; its one gain was the drives
  without the laptop. "Not yet" on 27/12, closed 28/12.

**Withdrawn by the owner, 27/12/2026 night**, asked for beside release 15 and dropped
the same night:

- **The trim's four targets moved over CAN** — a request beside the idle's settings.
  The target stays the recipe's four words: "left hardcoded; with more recordings in
  time it can be verified again the same way". A change of it is an image.
- **An idle that alternates between two targets by itself**, as the settings' orders
  alternate. Two fours held against each other would switch the trim off, and the
  trim's following of the stop is part of what would be compared; targets alternated
  inside the trim would have to show a few per cent of counts that come twice a
  minute, with the four lagging each change by a window or two — at the noise's limit
  (*his* word). `engine-health/plan.md`, *Release 15*.

**Tried and closed, 27/12/2026 night**:

- **The earlier injection for a stop's cool minutes** (C60's question (b); `145`): the
  image's own `tooth48+early30` against `tooth48`, the stop begun at 13.5 °C of intake
  — alike under 30 °C (+2.1 ± 2.9 of `IdleHealth` over 16 pairs), alike at 30 to 45 °C
  and over the whole order. With the heat-soaked orders (`138`, `141`) it earns
  nothing anywhere read. It stays the image's own setting: an image made to take it
  out would be worth as little. `engine-health/evidence.md` S1, *Release 14's stops*.

**Not taken into release 14 by the owner, 27/12/2026** — each was waiting for "an image
made for something else", that image was ordered, and his word on these five was no;
back only on his word:

- **The air let go more slowly as the pedal is released** (was C52, new 24/12; the
  dashpot `0xB036` one and a half times as slow) — for S31's kick at a release, closed
  as accepted the same day; its model had failed the one test it was put to (release
  7's spark: 15 % less foretold, 19 % more measured), and the engine would hang in
  every change of gear. `engine-health/refuted.md` D28.
- **The stabiliser on from the moment it is armed** (was C53, new 24/12; `0x2140A` `0B`
  → `00`, `0x7215` `FF` → `5A`) — the swing of an idle that hangs over its target from
  ± 35 rpm to 7–10 at the desk; the stand after every write takes the hang itself
  away, and rolling in gear at 780 to 900 rpm it would be on where it is not today.
  `ecu/README.md`, *An engine on its crank*.
- **Time back in a pass at speed** (was C57, new 26/12) — flash, RAM and the bus have
  room; the main loop's time above some 4,500 rpm has little (release 13 0.16 to 0.20 ms
  under what the gate lets a pass be, about a hundred instructions). *Where our 0.29 ms
  of a pass went at 6,150 rpm* (release 13 at the desk): the frames 0.14, the idle's
  four with their requests and 0x6B2 0.06, the trim 0.04, the tuning 0.03, the idle's
  settings 0.02. *What could give some back*: the trim's and the settings' parts left
  with one test off the idle (0.05), the requests heard only with the car standing,
  0x6B5 or 0x6B6 with fewer passes above 4,500 rpm; or the limit itself, 0.8 ms over the
  original's being the gate's own figure and not one the engine has shown. **Not taken**:
  release 14 passes with nothing new in a pass at speed (`ecu/README.md`, *What an image
  costs*); for an image that does not pass, and then on his word.
- **The wheel's two constants without a write** (was C58, new 26/12, at his question
  whether the last tooth's law could take the wheel's error from what the ECU learns
  itself) — the law takes off +23.75 rpm at cylinders 1 and 4 and −4.0 at 2 and 3
  (`ecu/m59try.py`, `WHEEL`). The ECU's own learning does not hold them: it learns a
  factor for each half turn's time, the law needs one tooth's against that half turn
  (*reasoned*). In their place the image could learn them at a warm standing idle (a
  slow mean in four bytes of the kept RAM, held to a few rpm) or take them over CAN and
  keep them. **Worth nothing measured**: every reading has stood within 2 rpm of the two
  built in (36 warm stops), `aftercapture.py` reads them on every capture, the law is
  one request from off, and a learner is one more thing that can go wrong by itself.
  For the day the crank's sensor or its sender wheel is worked on, one new image with
  the two read anew does as well.
- **What held the idle's timed spark, counted** (was C66, new 27/12, the audit's A022
  rank 6: two counts on a page of 0x6B6) — `abtest.py` holds an order's first block to
  the law's formula and says STOP where the spark is not the formula's; a clipping that
  mattered would show there.

**Declined by the owner, 27/12/2026** (after a night's pulls with the MFD in):

- **The spark at 5,600 rpm a step back in cold air** (was C59, new 26/12 from release
  13's drive: the main map's row at 5,600 rpm one step later from a load of 130, or
  the correction's cell over CAN, `ecutune.py --cell "full 5600=-1"`) — at
  5,300–5,900 rpm in air under 12 °C `136` and `140` have 8 knocks in 82 s, about one
  a 10 s for his limit of 0.3, all on 2 and 3; but they are three pulls' in all, and
  `140`'s two are one pull's last seconds (the audit's A020 K04.1). **The night after,
  an hour of long pulls in 5th nearly to the limiter gave Knocks 4 on the display —
  none in the first two pulls, then cylinder 3 once in each — and the knock as it
  stands is acceptable to him**; he goes on watching it there, the knock control
  holding it 3 °CA at a time and back within seconds. Back only on his word, or on a
  captured drive that reads like `136` (17 in 175 s). `engine-health/refuted.md` D21,
  *Release 13's drive*, *The night's pulls on the display*.

**Tried on the car and closed, 26/12/2026 night** (`141`, `142`, release 13):

- **The idle's injection ended earlier** (was C20; `early10`, `early30`) — ten teeth
  nothing (`137`, +0.7 ± 2.2 % of the steps), thirty a hint while cylinder 2 ran lean
  (`138`, −3.1 ± 3.4 %) and nothing with the four level (`141`, −0.6 ± 4.6 %, at 48 to
  63 °C of intake air); together under the 3 % the plan's rule asked. **Closed for a
  heat-soaked stop, and in cool air too** (the audit's A020 K02.1; `145`, 27/12 night:
  alike under 30 °C, above). It names no deposit either: 3 and 4 gain nothing.
  Release 13 runs thirty teeth by itself all the same; what a next image does with it
  is C60. `engine-health/evidence.md` S1, *The injection's end closed*.
- **The front probe taken for rich from a higher voltage at the idle** (was C56;
  `rich500`, `rich550`) — 550 mV for 435 made the idle 0.08 ± 0.13 % richer and nothing
  else (`142`); the desk's 0.42 % was its model probe's. A tenth of a per cent buys no
  weak stroke that a stop can show, and a threshold over 550 mV is over this probe's
  plateau. The settings stay in the image, off. `engine-health/evidence.md` S1, *The probe's
  threshold tried*.

**Closed by the owner, 26/12/2026**:

- **The cold start's first half minute** (was C50; the heating's extra idle air halved,
  `0x0A51E`, `0x0A512`, `0x0A536`, or the air regulator three times as quick over its
  target, `0x8111`–`0x811D`) — an ordinary cold start is no rough one (`136`, 17 °C, the
  learnt air kept: the grade 53, 75 and 70 in its first three tens of seconds, where the
  starts after a write had 80 to 150; `engine-health/evidence.md` S1, *The first half minute of
  a cold start*). The bytes and what each was reckoned to give: this file at
  [`3864a8b`](https://github.com/PoJD/aqyecu/blob/3864a8b/docs/proposals.md). Also not to be
  proposed: the timed spark kept off in the heating (`0x7216`; refuted as the cause) and
  the heating half as long.
- **098 asked for over CAN** (was C61; entered 26/12 as a second C59, the number
  being taken) — the throttle body's basic setting as a request on 0x6B8: one call of
  the routine 098 itself calls (`LCALL 05156`, from the loop before the start; at the
  desk the complete adaptation, "ADP OK" 3.1 s after it), its state in three bytes of a
  page, a tool beside `ecuclear.py`. **He had meant it for the write alone, and a write
  does not need it**: the adaptation's eight values are in the ECU's EEPROM, which a
  write leaves alone, and the ECU takes them back by itself (`ecu/README.md`, *The
  throttle body's adaptation, and what a write does to it*). What the plan holds in
  its place: no 098 after a write, and the first ignition-on after one left alone until
  the positioner is quiet (`engine-health/plan.md`, *After every write*). After work on
  the throttle body 098 stays VCDS's.
- **The instruments' "no communication" after a write, cleared without VCDS or kept
  from arising** (was F18; entered 26/12 as a second F17) — 01314, sporadic, in the
  instruments (17) and at times the gateway (19), left by the ECU's silence on the bus for as
  long as the write lasts. **Not over CAN**: those two are asked on the K-line alone
  (KWP1281; *general*), and the engine ECU clears its own memory only. A tool of our own
  speaking KWP1281 through the black cable would do it without VCDS — the first thing
  here to write to a unit other than the engine's; the laptop sending the ECU's frames
  through the USBtin while it is silent would keep the entry from arising — a made-up
  engine on the bus. **Neither: they are left alone** (his own first choice: a sporadic
  entry that does not come back the unit drops by itself in time — *general*, some 40
  to 50 key cycles or drives on VW's units of these years, not checked on this car), or
  cleared by VCDS when he chooses — **and no session asks about them after a write any
  more** (*the owner*, the same day; `engine-health/plan.md`, *After every write*). They
  light nothing and bear
  on no reading; an 01314 read later is held to the writes' dates in `ecu/changelog.md`.

**Closed by the owner, 24/12/2026, late evening** (his answers on the day's reading):

- **The idle's trim: each stop begun on the centre** (was C39; the centre and the
  step of two are in release 11, `ecu/README.md`, *Release 11*, the wider reach was
  closed earlier the same day, below) — each stop begun on the centre instead of the
  last stop's end. The replay of the night of 23–24/12 gave a little for it (0.50 for
  0.58 of a unit); **run again on 241 minutes of the warm stops since `102`, it gives
  nothing**: the mean 0.06 ± 0.09 of a point worse, the time over 60 0.1 ± 0.4 of a
  point less, for half as many steps again. What a stop wants stands 1.3 steps rms
  from the centre and 1.7 from the last stop's end, but the trim has caught either
  up within a minute. Not worth the code.
- **The idle's spark three degrees earlier** (was C46: `0x0B85F`–`0x0B86E`, the
  released pedal's table to 1,280 rpm, 48 / 47 / 47 / 47 → 52 / 51 / 51 / 51, and its
  twin `0x0B88A`–`0x0B8A1` four up as well) — **declined**. By sixteen images of the
  spark the scatter falls 2.2 ± 0.4 % a degree, the burn itself worth about 1: scatter
  −5 ± 2 %, the grade −4 ± 2 points, the idle's fuel −6 %; but the slow swing +15 to
  +20 % at the least, since the stabiliser's grip goes. **Asked of the idle's twin**
  (`tools/idletwin.py`): alone the steps −3 % and **the slow swing +77**; **beside C42
  it takes from it** — the steps −10 % for −14, the swing +67 for −13, the last
  tooth's degree being worth less there as well. He declined ten and twelve steps
  for the swing on 16/12. Not worth it, alone or with C42.
- **The closed-throttle spark's column at load 22 raised too** (was C30's last step:
  the released pedal's table from 1,800 rpm the main map's throughout, the flag
  switching nothing in the spark above the idle's rows; C30's first step, the second
  column moved from load 30 to 26, is in release 7, and a time on the switch was
  closed earlier the same day, below) — **dropped. A softer spark with the pedal let
  go was refuted for S31**: release 7's raise did not soften the release — a
  driveline model fitted to 338 releases said ×0.85 at the gentle lifts, the wheels
  gave ×1.19 ± 0.03, and he felt the same (`engine-health/refuted.md` D28, S31) — so the same
  model's gain for this column is not to be believed; and with the clutch in the
  speed would fall by 317, 298 or 239 rpm in 0.4 s for a third, half or all of the
  raise, where it falls 366 now (*modelled*): the engine would hang in the changes.
  The held pedal, which C30 was for, is answered by releases 7 and 9
  (`engine-health/refuted.md` D19). **C30 is gone from the list with it.**

**Settled the same evening**: **the learnt idle air free to settle in one stop** (was
C45). **Its stand after every write is in `engine-health/plan.md`** (*After every
write*; *the owner*, 24/12/2026) — about five minutes warm, the accelerator touched
five times. **Its byte is not needed with it**: `0x716F` `82` → `8A`, 512 → 2,560
counts an idle (55 % of the way after a warm stop of one minute and 86 % after two,
*reasoned*, not run at the desk; *or* the reset itself, `0x0C40E`'s `#8000` →
`#7700`, a value nobody learnt). It had a place on an image only if the stand was
not done after every write; one odd idle, a stop with a load left on, could teach
it five times as far wrong; and it gives nothing at all on a car that is not
written any more.

**Closed by the owner, 24/12/2026, section C gone through** (each as it stood,
with its figures: [this file at 9dfa373](https://github.com/PoJD/aqyecu/blob/9dfa373/docs/proposals.md)):

- **The coil's charge at the idle** (was C19) — a low chance: the coil, the
  leads and the plugs are new and moved nothing, so the spark's energy is not
  short by a fault.
- **The trim on a warm engine alone, its four kept through a cold start** (was
  C24) — release 11's centre and its step of two bring a stop level sooner;
  what was left of the question, C39, was closed the same evening (above).
- **The crank wheel's pair in the ECU's roughness** (was C25: misfire
  detection's load gate raised off the idle, the figures sent less the wheel's
  term) — read: the ECU handles the wheel as designed, the gate would silence
  counts he does not feel, and the trim's target at the wheel's term gave
  nothing in the replay (`ecu/README.md`, *Misfire detection*;
  `engine-health/refuted.md` D21, *The pair's term*). The display's side is E12.
- **The knock at part throttle** (was C26) — read: no cell of the map knocks;
  `103`'s 28 were three knocks and one stored value. The threshold for cylinder
  2's slot (`0xA0B5`, to 174 at 2,760–4,280 rpm) was an option for a second such
  spell.
- **The fuel back at a pedal taken up again under the switch** (was C34) — he
  felt none of the seven such cuts on `116`.
- **A smaller swing of the lambda loop at a light load** (was C35) — `116`
  weakened it, three of nine counts at the lean end for 13 of 18, and nothing
  he feels is tied to them.
- **The spark at full throttle by cylinder** (was C37, his own idea) — 1 to 2 %
  of torque in warm air, not measurable on the bus, for a change in the ECU's
  most time-bound code; and 1, to which it would give spark back, knocked on
  `130` and twice on `132`.
- **The ECU stepping the spark by its own knocks, and a numbered set for a tank
  of 95** (was C38) — much code for a spark already found by driving; he drives
  on 100.
- **The trim's reach from 4 steps to 6** (was C39's second half) — closed 24/12 as
  having little left with release 11's centre; **opened again by him 25/12
  and taken into the next image 26/12** (`engine-health/plan.md`, *Release 13*).
- **A time on the closed throttle's switch** (was C30's second half) — a patch in
  the factory's own routine that would delay the fuel's cut and the catch of
  the idle too; release 9 reached its aim, the held pedal, another way.

- **The last tooth's law made stronger or weaker** (`tooth64`, `tooth32`; 25/12,
  asked of the twin once the car had borne it out) — at 32 / 48 / 64 / 80 µs a rpm the
  steps −11 / −14 / −16 / −16 % and `IdleHealth` −21 / −27 / −30 / −31, while the turn
  of the speed, which the ECU's roughness and its misfire counts are made of, grows by
  +1 / +3 / +5 / +8 %. A point or two is under what an order of 25 minutes tells apart
  (± 2.5 %). Both settings stay in release 12 for the day a reason comes.
  **Asked again 27/12 with the ECU's own formula** (`engine-health/evidence.md` S3, *What
  is left at the idle on release 13*; that "turn of the speed" stood in for the
  roughness and read it a quarter of its size): at 32 / 48 / 64 µs a rpm the
  roughness's scatter + 8 / + 13 / + 19 % and the evaluations four units over a
  cylinder's mean × 1.19 / 1.25 / 1.27 of release 11's. A weaker law gives back a
  twentieth of the counts for a fifth of the calm: **still no reason to try either.**
- **The last tooth's law off the idle — for the misfires and the knock in driving**
  (*the owner's* question, 25/12). *The misfires*: of 148 counted with the car moving
  on 46 captures, 110 came within a second of the closed throttle's flag turning, 87 %
  on 1 and 4, eight under the 1,024 rpm the law works to (`engine-health/evidence.md` S3,
  *The misfires counted while driving*). The law makes no burn; it gives the next
  strokes more after a weak one, and in gear the speed is the car's: the steps a third
  of the idle's share and slow. *The knock*: the law gives spark to a slowing crank and
  a knock wants it taken; no tooth's speed tells a knock before the sensor does, which
  the ECU answers a cylinder at a time, with a quick part for a tip-in and a memory by
  region (`ecu/README.md`, *Knock control*); at full throttle the spark is set by angle
  off single teeth already, 3 to 11° after the ECU's own best, where a step is 0.1–0.6 %
  of torque (`sparkmap.py best`) — nothing for a law to work with, and the wrong way.
  **What the driving's own symptoms want is elsewhere**: the kick at a release is the
  driveline's play (S31, C52), the steady pedal's counts are 4's fuel at a light load
  (was C41, in release 13 since 26/12: `plan.md`, *Release 13*), the knock in warm air the intake-air map's (answered on `136`).

**Looked at and dropped at the desk, 24/12/2026** — none was ever in the car, and
none is worth finding again:

- **The fuel drawn back less as the pedal closes** (the wall film's part of the
  transient, `0xB4FC`–`FD` 147 160 → 86 86, `0xB51C`–`1D` 58 74 → 32 32) against the
  stroke lost there — it does what it is meant to, and the mixture is not what loses
  the stroke (`engine-health/evidence.md` S3, *A stroke lost at a quick closing*).
- **The lambda loop closed sooner after the overrun's cut** (`0x71F4`, 200 × 10 ms) — no
  gain shown, and the first half second still holds the cut's air.
- **The spark's damping of the driveline used over 2,200 rpm** (`0x6D1F` 55, `0x6D20` 24,
  the bounds) — at the load of a release a step of spark is worth too little.
- **The idle air regulator's bytes at the warm stop**, the switched-off part on the
  speed's change included (`0x0A31B`) — the air comes ten to twenty strokes late
  (`ecu/README.md`, *The idle's spark stabiliser and its air regulator*). What it does
  over the target after an arrival is the stand's after every write
  (`engine-health/plan.md`; was C45).
- **The stabiliser on today's speed in another shape** — a dead band, the mean of four
  strokes, no rounding, the change over a whole turn: each a trade of the steps for the
  slow swing, or worse in both (C42).

**Closed before**:

- **The two adaptations given where 032 stands** (was C28: the fuel's
  two constants in the image brought to the cells, so that 032 rests
  nearer nought) — **closed by the owner, 22/12 night, for the second
  time and on the code read for it: the gain is small.** Proposed
  22/12, closed the same day (nought is not the goal), reopened that
  night with the question what it would really do, and answered
  (`ecu/README.md`, *The adaptations — learnt, applied, limited,
  reset*; `engine-health/lambda-adaptation.md`, *What 032 is, and how
  it learns*): **once the cells are learnt it moves no fuel anywhere**;
  **the idle is not touched even unlearnt** — the idle cell only takes
  back the part-load cell, the two together +1.0 % at the warm idle (44
  spans on 15 captures); **what a reset costs is the first drive's open
  loop** — the full-throttle pulls 2 to 5 % leaner than the learnt
  engine's (`97`, `98`, `107`), which the protocol takes by putting the
  pulls after a quarter of an hour of part load; **no limit is near** —
  the ECU's own faults stand at ±22.7 % (part load, P1128 / P1127) and
  ±17.2 % (the idle, P0171 / P0172), VW's ±10 is the workshop's
  reading. The two forms it could have taken: the reset writing the
  learnt pair (about +6.3 / −5.5; only the first drive after a reset
  changes, the relearn from nought lost as a reading), or the cells'
  zero moved (the same for the engine, and the faults move with the
  zero — P0171 at a real +11.7 % for +17.2, P0172 at −22.7 for −17.2 —
  with 032 reading a healthy 0 / 0 to anyone who does not know of the
  shift, and the injection's constant not traced to every consumer).
  **Added 28/12, with its verdict left as it is** (the two cells read
  against the closed throttle's flag, `engine-health/lambda-adaptation.md`,
  *Where each cell learns*): "moves no fuel anywhere" holds with the loop
  closed, and there is one place it does not reach — the idle cell's
  term still takes 0.2 to 0.6 of its per cent at 4.7 to 14 g/s of air,
  which the loop gives back there (+1.8 % at a released pedal) and is
  short while the loop is open, the second after an overrun's cut and
  the cold minute; and about a point of each cell is the other's echo.
  The one change that would end that is this item's idle half — the
  idle's four some 3 % down, 524 to about 508, which puts cylinder 2
  under the trim's floor of 124 — and what it would buy is a point of
  032 and some 2 % of fuel in those open seconds: **still small, not
  proposed again.**
- **mfd15's `odss.py` checking that the display's values make sense** (was
  F13, a few minutes of 24/12) — dropped by the owner: the script sees the
  configuration alone, not a value (oDSS shows those on its paid Live Log).
  He looks at the pages himself after every flash (canfuel's `CLAUDE.md`).
- **The display's own warnings, its lamp and its pop-up** (was E14) — declined by
  the owner, 25/12: he had tried it and it disturbs a great deal. **What he keeps is
  the colour of the figure itself**: OilTemp yellow from 110 °C (115 before; he has been
  over 110 once and wants to see it in time to ease off), the coolant from 105 — in
  mfd15's file, on the display since 25/12 with the converter's 9.0. The two that needed the engine speed as
  a condition went with it: *cold oil and high revs* — of the 135 captures one has
  the oil under 60 °C over 3,500 rpm, 9 s of `19` (*measured* 25/12) — and *the
  supply under 13 V with the engine running*, which the cluster's lamp has.
- **A ring of the last drives in the converter's EEPROM, read out over CAN** (was
  D3) — closed by the owner, 25/12. A logger in the car (D2) would carry the same
  and more.
- **The slow full-throttle reopenings counted by the converter** (was E5) — closed
  by the owner, 25/12: S32, which it would have counted, is gone since release 10
  (`engine-health/refuted.md` D20), and `tools/tipinscan.py` reads it off a capture.
- **The display's shift light** (was part of E14) — declined by the
  owner, 22/12: he had turned it off because it disturbed him. The rev
  LEDs he has on stay as they are.
- **The engine lamp on 0x604** — declined by the owner, 22/11: the cluster
  shows the lamp, and it stays lit until the memory is cleared.
- **`IdleHealth` on another scale** — it stays (*the owner*, 8/11,
  canfuel's `can-decoding.md`, question 11; again 18/12, with the review).
  It mixes 3's part, the crank wheel's alternation (about an eighth, not
  combustion) and the common part, and a steady pattern between the
  cylinders lifts it; but every capture since 24/9 is read on it.
- **A revision B of the board** — closed 18/12 (*G*).
- **A PIC18F26K80 in the same socket** (was E1: 64 K of program memory
  for 32 K, the same pins, nothing on the board) — closed by the owner,
  21/12: not ordered after all, put off. What needs program memory
  takes it from E7 or from what 5.0 left (about 1.1 KB).
- **An ECU-side gesture before a `…-tel6` SAVE or RESTORE** (was C13,
  from the audit's tel6 brief §2.2) — declined by the owner, 20/12: the
  persistent requests stay on his word, `--confirm` and `--persistent`,
  with the ECU's lock, limits and CRC (`audit-responses.md`, tel6.4).
- **VCDS's own fault texts, read from its installation** (was F5) —
  declined by the owner, 19/12: the tools' own English words for the
  codes (`tools/faultwords.py`, kept with the tool) are enough, and
  the VCDS installation is not looked into.
- **014 over CAN from the ECU as it stands** — settled as not possible
  (canfuel's `refuted.md` B13); the ECU's own frame 0x6B0 carries it since 19/12.
- **0x605 by pair** (`Cyl14`, `Cyl23`, `PairNamed`; 15/12) — superseded by
  the camshaft's mark (18/12).
- **The cranking speed by cylinder from the bus** — tried, not readable:
  3's slot −3 ± 7 rpm over 44 starts (`evidence.md` S1).
- **A richer idle bias** (`refuted.md` C39) and **a higher idle**
  (`refuted.md` D9).
- **A trim that steps on the weak strokes, not the mean roughness**, and
  its variant with a target of each cylinder's own (was C22) — closed by
  the owner, 22/12: the trim stays as it is; **a target at the crank
  wheel's term, and the roughness sent less it**, replayed the same day
  and left by him too (was C25, above). The ECU's count is the tail
  of a cylinder's mean roughness, so a rule on the counts would settle
  within a step of the rule that runs; the four's count is the same on
  the base, on B and trimmed, and a second trimmed stop did not take 3
  down (`engine-health/evidence.md` S1, *The four together, set by set*, *The
  trim on the car*; S3, *A count, stroke by stroke*).
- **The sets of the idle's bytes again, in the other order** (was C11,
  from the audit's A013.3) — made redundant 22/12: no fixed sets are
  compared any more, the ECU trims the four itself.
- **A spark of each cylinder's own at the idle** (was C17) — made
  redundant 22/12: what was left of it lifted cylinder 3's mean, which
  the trim now does by fuel; the spark series had left 3 where it was
  (`refuted.md` C37).
- **The six resistances at the ECU's plug** (was A7, 6n reshaped) — made
  redundant: the front probe read by cylinder has 3's fuel arriving
  (`evidence.md` S1, *The mixture by cylinder, from the front probe*), and
  no reading asks for a raised resistance in 3's branch.
- **The altitude factor taken out of the idle air, the two throttle
  bodies on the bench, the original body back for a drive** (were C4, C5,
  C6) — closed by the owner, 22/12: the model fitted to the new body is
  in the ECU and nothing has shown the factor in the idle's figures
  (`refuted.md` C46, H23).
- **The vacuum gauge filmed through a swell** (was A4) — closed by the
  owner, 22/12: no swell has come since the fuel maps, so there is
  nothing for it to catch.
- **Which change of 14–17/12 took the swell** (was C12) — closed by the
  owner, 22/12: a write and a captured evening for each change, for a
  question about a swell that is gone.
- **For S1 and S3 the reviews would not spend on** (*the owner decides;
  `plan.md` is unchanged*): 6n as a reading for the idle, 8u the rail's gauge, 8af the supply's cables, 8ag the
  breather, 8e's checks, H2's leak, H8's throttle — none can pick a
  cylinder; more cleaner in the tank or another hydrogen clean — five
  tries, nothing kept (`evidence.md` H13).

**Built** — what was proposed here and is in the converter is
canfuel's
[`changelog.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/changelog.md)
and [`frames.md`](https://github.com/PoJD/canfuel/blob/main/docs/firmware/frames.md);
in the ECU, `ecu/README.md`.

---

## The reviews behind this list


### The review of 10/12 — cylinder 3 is inside the engine

*The owner's request* (10/12): an independent read of everything so far,
and the next steps ordered only by what they cost against what they
settle. The aim is S1 and S3, and S3 closes when cylinder 3 stops
misfiring — so it is about cylinder 3.

**What mending 3 would and would not give** (*measured* on `58`, where 3
stood level for 32 minutes): **the grade** from 61–67 to about 36–42 — the
common part stays, as the frequent small shudders of a calm stop; **014**
from 3–5 misfires a minute to about 0.3, **not by itself the zero of *When
S3 closes***. All of 3's deficit has to go, the floor with the swells: 014
counts about one a minute on the floor too.

1. **Cylinder 3's part is inside the engine — in the head, at one of 3's
   two valves, most likely.** Everything that can be moved off the
   cylinder has been moved or renewed and 3 stayed 3: three sets of plugs
   and of leads, the coil, both sets of injectors and the swap of 17/11,
   the lower gasket, the meter, the map, the purge, the belt, every earth.
2. **Not fuel short on 3, by measurement**: when 3 came up from −14…−19 %
   to level within a minute on `58`, and through `65`'s swell and its
   fall, the lambda controller's mean stayed within a few tenths of a per
   cent, where fuel short by that much on one cylinder moves it by about
   3 %. *The independent review of 14/12 disagrees*: that assumes 3's lost
   work is lost fuel in proportion, which is not measured — H4 went up to
   third in the ranking on it, and A3 is its reading.
3. **The decisive readings all sit behind the upper intake** — the plugs,
   the leak-down, the borescope with 3's valves open, any soak aimed at 3.
   So the return is highest for one well-prepared session with the upper
   intake off (*B*), and before it only what costs next to nothing (*A*).
4. **The common part is most likely this engine's own** (H0): about
   2.3–2.4 rpm rms, 7 % of a stroke, ordinary cycle-to-cycle variation for
   a two-valve port-injected engine at an unloaded 780 rpm (*general*:
   Heywood, §9.4.1), moved by nothing since 24/9. **No more money on it for
   S1 and S3's sake.**

**The review's odds for what makes cylinder 3 short** (*reasoned*; an
order, not a calibrated probability — the independent review, 14/12):

| cause | odds | named by |
|---|---|---|
| a valve of 3 that does not close cleanly — deposit on a seat, a lump at the inlet seat's edge, a stem dragging in its guide (H1 with H13; S18 of 18/10 its extreme) | about 72 % (65 until 10/12 evening) | the leak-down; the borescope with the valve open; A1, A2 |
| a tappet of 3 holding its valve off (H1's lifter form) | about 8 % | the leak-down, then VW's tappet check |
| chamber or ring-groove deposit on 3 with the valves tight (H13) | about 6 % (10) | the leak-down at the oil filler; the soak's before and after |
| oil down one stem or guide of 3 (H18, its one-valve form) | about 3 % (5) | plug 3 beside the others; the borescope |
| coolant into 3 (H20, settled 27/12) | about 2 % (3) | A6; bubbles at the tank in the leak-down |
| injector 3's wire or driver (H4) | 2 % at most (*disputed*, item 2) | A3 |
| something not on the list | about 7 % | — |

**Re-read 10/12 evening** (*agreed with the owner*; `evidence.md` S1, *What
the level states tell apart*): 3 runs level for about two minutes after
every swell's fall and once for 32 minutes (`58`), 014 agreeing. A fixed
fault cannot, so the forms that move gain — a deposit at a seat's edge, a
stem that drags and frees — and the fixed ones lose. Floor and swell are
one mechanism.

**The closures read again** (10/12): the review agrees with every entry of
`refuted.md`. Three it keeps in mind: **A4** (12 bar on all four) excludes
only a gross loss; **D10** (S18, 3 out cold with a tick at camshaft rate)
is the strongest single sign that a valve of 3 has hung before; **A15**
settled the breather as a leak of air, never as a carrier of liquid into
the plenum — A5 looks, at no cost.

### The review of 16/12 — after the fuel maps, and the altitude factor

*The owner's request* (16/12): everything since the fuel maps read again;
the aim first of all that no cylinder misfires.

**What the fuel maps' days hold up to** (`evidence.md` S1, each image's
*read*):

- **Held**: extra fuel on 3 takes its swells away (three images, three
  stops); the cylinder the factor leaves out goes weak; the weak strokes
  of 2 and 3 sit in the lambda loop's lean half, 2.5–3.8 to one.
- **The factor moves fuel between cylinders, it adds none at the idle**
  (*reasoned* from 032): the loop takes the image's mean back. One value
  and a mask cannot feed all four — a map for each cylinder, taken into
  the plan, written and driven 20/12 (`engine-health/evidence.md` S1,
  *`cyl2860` read*).
- **The cause is where it was**: the images treat the margin; what holds 3
  under the others is read only with the intake off (*B*) — or by A1 and
  A2.

**The altitude factor, traced** (`refuted.md` C46 (H23); `ecu/README.md`): the
meter's "low state" was the ECU's cap on the load; the factor that moves
the cap is learnt from the meter against a throttle model and stood at
0.60–0.78 since the throttle body of 2/10. **The meter is sound.** Its one
path into the warm idle is the idle air — a path in the code, not an
effect in the data. **Since the model's fit** (17/12, `85`): 006.4 −1.6 %,
every pull high; whether the factor now stands still is read on 006 at a
session's start and end. C4, C5 and C6 were what was left of it (closed 22/12).
